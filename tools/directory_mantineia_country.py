#!/usr/bin/env python3
"""Current named subordinate bodies of Mantineia and Kynouria."""

import argparse
from collections import Counter
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.request import Request, urlopen

PARENT = "gr-mantineia"
CHECKED = "2026-11-27"
DISTRICTS = "https://www.immk.org/arhieratikesperifereies/"
ADMIN = "https://www.immk.org/dioikisi/"
MOURA = ("https://www.immk.org/"
         "i-eorti-ton-pammegiston-taxiarchon-kai-i-epanaleitourgia-"
         "tis-istorikis-ieras-monis-mouras-palaiochoriou/")
LEDGER = Path(__file__).resolve().parent / "directory_candidates" / "mantineia_country.json"

# The district page uses continuation rows under the preceding locality.
# Phone and fax strings are preserved exactly; clergy names are omitted.
PARISHES = json.loads(r'''[
 [
  1,
  "Τρίπολη",
  "Άγ. Βασίλειος",
  [
   "2710-222.286"
  ],
  [
   "2710-235.388"
  ]
 ],
 [
  1,
  "Τρίπολη",
  "Άγ. Αικατερίνη",
  [
   "2710-243.143",
   "2710-241.890"
  ],
  []
 ],
 [
  1,
  "Τρίπολη",
  "Άγ. Βαρβάρα",
  [
   "2710-223.102"
  ],
  [
   "2710-221.737"
  ]
 ],
 [
  1,
  "Τρίπολη",
  "Άγ. Δημήτριος",
  [
   "2710-222.693",
   "2710-225.932"
  ],
  []
 ],
 [
  1,
  "Τρίπολη",
  "Γεν. Θεοτόκου (Παναγία Γιάτρισσα)",
  [
   "2710-231.067"
  ],
  []
 ],
 [
  1,
  "Τρίπολη",
  "Μεταμ. Σωτήρος",
  [
   "2710-237.918"
  ],
  []
 ],
 [
  1,
  "Τρίπολη",
  "Παμμ. Ταξιάρχαι",
  [
   "2710-223.087"
  ],
  []
 ],
 [
  1,
  "Τρίπολη",
  "Προφ. Ηλίας",
  [
   "2710-222.120"
  ],
  []
 ],
 [
  1,
  "Τρίπολη",
  "Άγ. Ραφαήλ",
  [
   "6974.014.021"
  ],
  []
 ],
 [
  1,
  "Τρίπολη",
  "Άγ. Τρύφων",
  [
   "2710-224.485"
  ],
  []
 ],
 [
  1,
  "Άγ. Βαρβάρα",
  "Άγ. Βαρβάρα",
  [],
  []
 ],
 [
  1,
  "Άγ. Βασίλειος",
  "Άγ. Βασίλειος",
  [],
  []
 ],
 [
  1,
  "Άγ. Γεώργιος",
  "Άγ. Γεώργιος",
  [],
  []
 ],
 [
  1,
  "Άγ. Κων/νος",
  "Άγ. Κων/νος",
  [
   "6973.290.964"
  ],
  []
 ],
 [
  1,
  "Άγ. Νικόλαος (Καστρί)",
  "Άγ. Νικόλαος",
  [
   "27920-22.444"
  ],
  []
 ],
 [
  1,
  "Άγ. Σοφία",
  "Άγ. Σοφία",
  [
   "2710-486.410"
  ],
  []
 ],
 [
  1,
  "Άγ. Σώστης",
  "Ζωοδ. Πηγή",
  [],
  []
 ],
 [
  1,
  "Αγιωργήτικα",
  "Άγ. Γεώργιος",
  [],
  []
 ],
 [
  1,
  "Αγριακώνα",
  "Αγ. Τριάδα",
  [],
  []
 ],
 [
  1,
  "Αετοχώρι",
  "Άγ. Νικόλαος",
  [],
  []
 ],
 [
  1,
  "Αθήναιο",
  "Αγ. Τριάδα",
  [],
  []
 ],
 [
  1,
  "Άκρα",
  "Άγ. Ιωάννης",
  [],
  []
 ],
 [
  1,
  "Αλέα",
  "Άγ. Νικόλαος",
  [],
  []
 ],
 [
  1,
  "Αλεποχώρι",
  "Άγ. Γεώργιος",
  [
   "6976.489.600"
  ],
  []
 ],
 [
  1,
  "Αλωνίσταινα",
  "Αγ. Παρασκευή",
  [],
  []
 ],
 [
  1,
  "Αμπελάκι - Λιανού",
  "Άγ. Νικόλαος",
  [],
  []
 ],
 [
  1,
  "Αραχαμήτες",
  "Άγ. Δημήτριος",
  [],
  []
 ],
 [
  1,
  "Αρκουδόρεμα",
  "Κοίμηση Θεοτόκου",
  [],
  []
 ],
 [
  1,
  "Ασέα",
  "Άγ. Νικόλαος",
  [
   "6977.746.516"
  ],
  []
 ],
 [
  1,
  "Βαθειά",
  "Αγ. Τριάδα",
  [],
  []
 ],
 [
  1,
  "Βαλτέτσι",
  "Κοίμηση Θεοτόκου",
  [],
  []
 ],
 [
  1,
  "Βλαχοκερασιά",
  "Κοίμηση Θεοτόκου",
  [
   "6906.756.172"
  ],
  []
 ],
 [
  1,
  "Βουνό",
  "Άγ. Αθανάσιος",
  [],
  []
 ],
 [
  1,
  "Βούρβουρα",
  "Άγ. Δημήτριος",
  [
   "27920-31.465"
  ],
  []
 ],
 [
  1,
  "Γαρέα",
  "Κοίμηση Θεοτόκου",
  [],
  []
 ],
 [
  1,
  "Δαβιές",
  "Άγ. Νικόλαος",
  [],
  []
 ],
 [
  1,
  "Δάφνη (Κουτρουμπούχι - Μανιάτη)",
  "Προφ. Ηλίας",
  [],
  []
 ],
 [
  1,
  "Δεμήρι",
  "Άγ. Γεώργιος",
  [],
  []
 ],
 [
  1,
  "Δόριζα",
  "Τίμ. Πρόδρομος",
  [],
  []
 ],
 [
  1,
  "Ελαιοχώρι",
  "Άγ. Γεώργιος",
  [
   "6989.827.708"
  ],
  []
 ],
 [
  1,
  "Έλατος",
  "Άγ. Δημήτριος",
  [
   "2710-411.778"
  ],
  []
 ],
 [
  1,
  "Επισκοπή",
  "Κοίμηση Θεοτόκου",
  [],
  []
 ],
 [
  1,
  "Εύανδρος",
  "Κοίμηση Θεοτόκου",
  [],
  []
 ],
 [
  1,
  "Ζευγολατιό",
  "Αγ. Τριάδα",
  [
   "2710-572.650"
  ],
  []
 ],
 [
  1,
  "Θάνα",
  "Κοίμηση Θεοτόκου",
  [
   "6948.055.283"
  ],
  []
 ],
 [
  1,
  "Καλτεζές",
  "Άγ. Δημήτριος",
  [
   "6995.628.751"
  ],
  []
 ],
 [
  1,
  "Καμάρι",
  "Άγ. Αθανάσιος",
  [],
  []
 ],
 [
  1,
  "Κάνδαλος",
  "Άγ. Δημήτριος",
  [
   "2710-556.547"
  ],
  []
 ],
 [
  1,
  "Καράτουλα",
  "Τίμ. Πρόδρομος",
  [],
  []
 ],
 [
  1,
  "Κερασέα",
  "Άγ. Παντελεήμων",
  [],
  []
 ],
 [
  1,
  "Κερασίτσα",
  "Ευαγγ. Θεοτόκου",
  [
   "2710-226.243"
  ],
  []
 ],
 [
  1,
  "Κεραστάρι",
  "Κοίμηση Θεοτόκου",
  [],
  []
 ],
 [
  1,
  "Κολλίνες",
  "Γεν. Θεοτόκου",
  [
   "2710-331.462"
  ],
  []
 ],
 [
  1,
  "Λιθοβούνια",
  "Άγ. Γεώργιος",
  [
   "2710-572.298"
  ],
  []
 ],
 [
  1,
  "Λυκόχια",
  "Άγ. Νικόλαος",
  [],
  []
 ],
 [
  1,
  "Λυμποβίσι",
  "Τίμ. Προδρόμου",
  [],
  []
 ],
 [
  1,
  "Μαγούλα",
  "Άγ. Νικόλαος",
  [],
  []
 ],
 [
  1,
  "Μαίναλον",
  "Άγ. Δημήτριος",
  [
   "6976.865.767"
  ],
  []
 ],
 [
  1,
  "Μάκρη",
  "Έγερσις Λαζάρου",
  [
   "2710-242.167"
  ],
  []
 ],
 [
  1,
  "Μάναρι",
  "Άγ. Δημήτριος",
  [],
  []
 ],
 [
  1,
  "Μανθυρέα",
  "Άγ. Νικόλαος",
  [],
  []
 ],
 [
  1,
  "Μανταΐικα",
  "Προφ. Ηλίας",
  [],
  []
 ],
 [
  1,
  "Μαρμαριά",
  "Άγ. Αθανάσιος",
  [],
  []
 ],
 [
  1,
  "Μαυρίκι",
  "Άγ. Γεώργιος",
  [],
  []
 ],
 [
  1,
  "Μαυρογιάννη",
  "Τίμ. Πρόδρομος",
  [
   "6989.610.471"
  ],
  []
 ],
 [
  1,
  "Μερκοβούνιον",
  "Νεομ. Δημήτριος",
  [
   "2710-231.735"
  ],
  []
 ],
 [
  1,
  "Μεσορράχη",
  "Κοίμ. Θεοτόκου",
  [
   "6945.040.181"
  ],
  []
 ],
 [
  1,
  "Νέα Χώρα",
  "Κοίμ. Θεοτόκου",
  [],
  []
 ],
 [
  1,
  "Νεοχώριον",
  "Κοίμ. Θεοτόκου",
  [
   "2710-235.381"
  ],
  []
 ],
 [
  1,
  "Παλιόχουνη",
  "Ανάληψις Χριστού",
  [],
  []
 ],
 [
  1,
  "Παλλάντιον",
  "Άγ. Γεώργιος",
  [],
  []
 ],
 [
  1,
  "Πάπαρι",
  "Άγ. Νικόλαος",
  [],
  []
 ],
 [
  1,
  "Παρθένιον",
  "Άγ. Γεώργιος",
  [
   "2710-224.871"
  ],
  []
 ],
 [
  1,
  "Παρόριον",
  "Ευαγγ. Θεοτόκου",
  [],
  []
 ],
 [
  1,
  "Πέλαγος",
  "Ευαγγ. Μάρκος",
  [],
  []
 ],
 [
  1,
  "Περδικόβρυση",
  "Κοίμ. Θεοτόκου",
  [
   "2710-236.023"
  ],
  []
 ],
 [
  1,
  "Περθώριον",
  "Τίμ. Πρόδρομος",
  [],
  []
 ],
 [
  1,
  "Περπατάριον",
  "Κοίμ. Θεοτόκου",
  [
   "6973.590.024"
  ],
  []
 ],
 [
  1,
  "Πηγαδάκια",
  "Κοίμ. Θεοτόκου",
  [],
  []
 ],
 [
  1,
  "Πλατάνα",
  "Υπαπ. Σωτήρος",
  [],
  []
 ],
 [
  1,
  "Πιάνα",
  "Άγ. Γεώργιος",
  [],
  []
 ],
 [
  1,
  "Ρίζες",
  "Άγ. Αθανάσιος",
  [
   "2710-544.477"
  ],
  []
 ],
 [
  1,
  "Ροεινόν",
  "Άγ. Γεώργιος",
  [],
  []
 ],
 [
  1,
  "Σβωλαίικα",
  "Άγ. Αθανάσιος",
  [],
  []
 ],
 [
  1,
  "Σκοπή",
  "Άγ. Νικόλαος",
  [
   "2710-411.540"
  ],
  []
 ],
 [
  1,
  "Συλλίμνα",
  "Ευαγγ. Θεοτόκου",
  [],
  []
 ],
 [
  1,
  "Στάδιον",
  "Άγ. Δημήτριος",
  [
   "2710-544.894"
  ],
  []
 ],
 [
  1,
  "Στενόν",
  "Κοίμ. Θεοτόκου",
  [
   "6983.514.234"
  ],
  []
 ],
 [
  1,
  "Στόλος",
  "Ζωοδ. Πηγή",
  [],
  []
 ],
 [
  1,
  "Στρίγκου",
  "Άγ. Δημήτριος",
  [],
  []
 ],
 [
  1,
  "Τζίβα",
  "Άγ. Κων/νος",
  [
   "698.7261.463"
  ],
  []
 ],
 [
  1,
  "Τσελεπάκου",
  "Κοίμ. Θεοτόκου",
  [
   "6984.695.006"
  ],
  []
 ],
 [
  1,
  "Χρυσοβίτσιον",
  "Κοίμ. Θεοτόκου",
  [
   "2710-431.183"
  ],
  []
 ],
 [
  1,
  "Ψηλή Βρύση",
  "Άγ. Κων/νος",
  [
   "6978.912.656"
  ],
  []
 ],
 [
  1,
  "Ωριά",
  "Άγ. Γεώργιος",
  [],
  []
 ],
 [
  2,
  "Αρτεμίσιον",
  "Άγ. Κων/νος",
  [
   "2710-227.607"
  ],
  []
 ],
 [
  2,
  "Βλαχέρνα",
  "Άγ. Αθανάσιος",
  [
   "6977.073.002"
  ],
  []
 ],
 [
  2,
  "Δάρα",
  "Άγ. Δημήτριος",
  [
   "6934.905937"
  ],
  []
 ],
 [
  2,
  "Κανδήλα",
  "Γέν. Χριστού",
  [
   "27960-31.456"
  ],
  []
 ],
 [
  2,
  "Κανδήλα",
  "Παμμ. Ταξιάρχαι",
  [
   "6976.266.763"
  ],
  []
 ],
 [
  2,
  "Καρδαράς",
  "Άγ. Νικόλαος",
  [],
  []
 ],
 [
  2,
  "Κάψια",
  "Άγ. Νικόλαος",
  [
   "6907.395.148"
  ],
  []
 ],
 [
  2,
  "Κώμη",
  "Άγ. Δημήτριος",
  [],
  []
 ],
 [
  2,
  "Λεβίδιον",
  "Τίμ. Πρόδρομος",
  [
   "6949.464.421"
  ],
  []
 ],
 [
  2,
  "Λεβίδιον",
  "Άγ. Γεώργιος",
  [
   "6976.704.510"
  ],
  []
 ],
 [
  2,
  "Λεβίδιον",
  "Παμμ. Ταξιάρχαι",
  [
   "6977.231.846"
  ],
  []
 ],
 [
  2,
  "Λίμνη",
  "Κοίμ. Θεοτόκου",
  [],
  []
 ],
 [
  2,
  "Λουκά",
  "Άγ. Χρυσόστομος",
  [
   "2710-411.224"
  ],
  []
 ],
 [
  2,
  "Μηλιά",
  "Άγ. Νικόλαος",
  [],
  []
 ],
 [
  2,
  "Νεστάνη",
  "Ευαγγ. Θεοτόκου",
  [
   "2710-237.850"
  ],
  []
 ],
 [
  2,
  "Παλαιόπυργος",
  "Κοίμ. Θεοτόκου",
  [
   "6979.773.129"
  ],
  []
 ],
 [
  2,
  "Πικέρνιον",
  "Άγ. Γεώργιος",
  [
   "2710-238.530"
  ],
  []
 ],
 [
  2,
  "Ρούσιον Καλπάκιον",
  "Άγ. Κων/νος",
  [],
  []
 ],
 [
  2,
  "Σάγκα",
  "Άγ. Αντώνιος",
  [],
  []
 ],
 [
  2,
  "Σημειάδες",
  "Μεταμ. Σωτήρος",
  [
   "2710-411.247"
  ],
  []
 ],
 [
  2,
  "Χωτούσα",
  "Άγ. Χαράλαμπος",
  [
   "6908.737.704"
  ],
  []
 ],
 [
  3,
  "Άγ. Πέτρος",
  "Άγ. Απόστολοι",
  [],
  []
 ],
 [
  3,
  "Άγ. Πέτρος",
  "Γεν. Θεοτόκου",
  [
   "27550-22.697"
  ],
  []
 ],
 [
  3,
  "Άστρος",
  "Άγ. Νικόλαος",
  [
   "6976.504.171"
  ],
  []
 ],
 [
  3,
  "Άστρος",
  "Άγ. Παύλος",
  [
   "27550-23.900"
  ],
  []
 ],
 [
  3,
  "Άστρος Παράλιον",
  "Άγ. Βασίλειος",
  [
   "6978.595.024"
  ],
  []
 ],
 [
  3,
  "Άγ. Ανδρέας",
  "Άγ. Κων/νος",
  [
   "27550-31.318"
  ],
  []
 ],
 [
  3,
  "Βέρβενα",
  "Τίμ. Πρόδρομος",
  [
   "2710-226.969"
  ],
  []
 ],
 [
  3,
  "Δολιανά",
  "Άγ. Γεώργιος",
  [
   "2710-544.798"
  ],
  []
 ],
 [
  3,
  "Καστάνιτσα",
  "Μεταμόρφωσις",
  [
   "6984.140.010"
  ],
  []
 ],
 [
  3,
  "Κάτω Βέρβαινα",
  "Άγ. Ανάργυροι",
  [
   "27550-23.979"
  ],
  []
 ],
 [
  3,
  "Κορακοβούνιον",
  "Άγ. Βασίλειος",
  [],
  []
 ],
 [
  3,
  "Κούτρουφα",
  "Άγ. Γεώργιος",
  [
   "27550-31.332",
   "27550-51.104"
  ],
  []
 ],
 [
  3,
  "Μελιγού",
  "Τίμ. Πρόδρομος",
  [
   "27550-23.125"
  ],
  []
 ],
 [
  3,
  "Ξηροπήγαδο",
  "Ευαγγ. Θεοτόκου",
  [
   "27550-31.739"
  ],
  []
 ],
 [
  3,
  "Πλάτανος",
  "Άγ. Άννα",
  [
   "27550-61.625"
  ],
  []
 ],
 [
  3,
  "Πραστός",
  "Παμμ. Ταξιάρχαι",
  [
   "27570-31860"
  ],
  []
 ],
 [
  3,
  "Προσήλια",
  "Τρεις Ιεράρχαι",
  [
   "6947.280.309"
  ],
  []
 ],
 [
  3,
  "Σίταινα",
  "Παμμ. Ταξιάρχαι",
  [
   "27550-31.480"
  ],
  []
 ],
 [
  3,
  "Χάραδρος",
  "Προφ. Ηλίας",
  [],
  []
 ],
 [
  4,
  "Λεωνίδιον",
  "Ευαγγ. Θεοτόκου",
  [
   "27570-22.468"
  ],
  []
 ],
 [
  4,
  "Λεωνίδιον",
  "Άγ. Αικατερίνη",
  [
   "6950.553.755"
  ],
  []
 ],
 [
  4,
  "Λεωνίδιον",
  "Άγ. Κυριακή",
  [
   "27570-23.087"
  ],
  []
 ],
 [
  4,
  "Λεωνίδιον",
  "Τίμ. Πρόδρομος",
  [
   "27570-22.378"
  ],
  []
 ],
 [
  4,
  "Λεωνίδιον",
  "Τρεις Ιεράρχαι",
  [
   "27570-23.745"
  ],
  []
 ],
 [
  4,
  "Άγ. Βασίλειος",
  "Ζωοδ. Πηγή",
  [],
  []
 ],
 [
  4,
  "Αμυγδαλιά",
  "Άγ. Τριάς",
  [],
  []
 ],
 [
  4,
  "Κοσμάς",
  "Άγ. Ανάργυροι",
  [
   "27570-23.087"
  ],
  []
 ],
 [
  4,
  "Κουνουπιά",
  "Κοίμ. Θεοτόκου",
  [],
  []
 ],
 [
  4,
  "Μαρί",
  "Άγ. Νικόλαος",
  [],
  []
 ],
 [
  4,
  "Νεοχώριον ή Βλυσιδιά",
  "Ζωοδ. Πηγή",
  [],
  []
 ],
 [
  4,
  "Παλαιοχώριον",
  "Κοίμ. Θεοτόκου",
  [],
  []
 ],
 [
  4,
  "Πελετά",
  "Άγ. Απόστολοι",
  [],
  []
 ],
 [
  4,
  "Πέρα Μέλανα",
  "Κοίμ. Θεοτόκου",
  [
   "6949.714.911"
  ],
  []
 ],
 [
  4,
  "Πηγαδίον",
  "Άγ. Γεώργιος",
  [
   "27570-31.047"
  ],
  []
 ],
 [
  4,
  "Πλατανάκιον",
  "Γεν. Θεοτόκου",
  [],
  []
 ],
 [
  4,
  "Πούλιθρα",
  "Γεν. Χριστού",
  [
   "6937.459.872"
  ],
  []
 ],
 [
  4,
  "Πραγματευτή",
  "Άγ. Τριάς",
  [
   "27570-61.323"
  ],
  []
 ],
 [
  4,
  "Τυρός",
  "Τίμ. Πρόδρομος",
  [
   "6971.840.289"
  ],
  []
 ],
 [
  4,
  "Σαπουνακαίικα",
  "Άγ. Κων/νος",
  [
   "6934.791.377"
  ],
  []
 ],
 [
  4,
  "Τσιτάλια",
  "Άγ. Γεώργιος",
  [],
  []
 ],
 [
  4,
  "Χούνη",
  "Άγ. Παντελεήμων",
  [],
  []
 ]
]''')
MONASTERIES = json.loads(r'''[
 [
  "Ι. Μ. Αγίου Νικολάου Βαρσών Μαντινείας",
  "Νεοχώριον Μαντινείας",
  "Τ.Θ. 66, Τ.Κ. 221 00, Νεοχώριον Μαντινείας",
  [
   "2710-411.778",
   "6985.607.957"
  ]
 ],
 [
  "Ι. Μ. Αγίου Νικολάου Καρυάς Κυνουρίας",
  "Άγ. Ανδρέας Κυνουρίας",
  "Τ.Κ. 220 06, Άγ. Ανδρέας Κυνουρίας",
  [
   "27570-31.860"
  ]
 ],
 [
  "Ι. Μ. Τιμίου Προδρόμου Καστρίου Κυνουρίας",
  "Καστρί Κυνουρίας",
  "Τ.Κ. 220 13, Καστρί Κυνουρίας",
  [
   "27920-22.290"
  ]
 ],
 [
  "Ι. Μ. Κοιμήσεως Θεοτόκου Εορτακουστής (Αρτοκωστάς)",
  "Άγιος Ανδρέας",
  "Τ.Κ. 220 06, Άγιος Ανδρέας",
  [
   "27550-52.630"
  ]
 ],
 [
  "Ι. Μ. Υπεραγίας Θεοτόκου Γοργοεπηκόου",
  "Νεστάνη Μαντινείας",
  "Τ.Κ. 220 05, Νεστάνη Μαντινείας",
  [
   "2710-561.209"
  ]
 ],
 [
  "Ι. Μ. Αγίου Νικολάου Καλτεζών Μαντινείας",
  "Καλτέζαι",
  "Τ.Κ. 220 27, Καλτέζαι",
  [
   "27910-23.535"
  ]
 ],
 [
  "Ι. Μ. Υπεραγίας Θεοτόκου Επάνω Χρέπας",
  "Περθώριον Μαντινείας",
  "Τ.Κ. 221 00, Περθώριον Μαντινείας",
  [
   "2710-223.498"
  ]
 ],
 [
  "Ι. Μ. Μεταμορφώσεως Σωτήρος Λουκούς",
  "Άστρος Κυνουρίας",
  "Τ.Κ. 220 01, Άστρος Κυνουρίας",
  [
   "27550-41.260"
  ]
 ],
 [
  "Ι. Μ. Κοιμήσεως Θεοτόκου Μαλεβής",
  "Άγ. Πέτρος Κυνουρίας",
  "Τ.Κ. 220 09, Άγ. Πέτρος Κυνουρίας",
  [
   "27920-22.630"
  ]
 ],
 [
  "Ι. Μ. Αγίου Νικολάου Σίντζας",
  "Λεωνίδιον Κυνουρίας",
  "Τ.Κ. 223 00, Λεωνίδιον Κυνουρίας",
  [
   "27570-22.224"
  ]
 ],
 [
  "Ι. Μ. Κοιμήσεως Θεοτόκου Ελώνης",
  "Λεωνίδιον Κυνουρίας",
  "Τ.Κ. 223 00, Λεωνίδιον Κυνουρίας",
  [
   "27570-22.297"
  ]
 ],
 [
  "Ι. Μ. Κοιμήσεως Θεοτόκου Κανδήλας",
  "Κανδήλα Μαντινείας",
  "Τ.Κ. 220 04, Κανδήλα Μαντινείας",
  [
   "27960-31.233",
   "27960-31.288"
  ]
 ],
 [
  "Ι. Μ. Κοιμήσεως Θεοτόκου Παλαιοπαναγιάς Κυνουρίας",
  "",
  "Τ.Κ. 220 01",
  [
   "27550-22.176"
  ]
 ],
 [
  "Ιερά Μονή Μουράς Παλαιοχωρίου",
  "Παλαιοχώριον",
  "",
  ""
 ]
]''')
METOCHIA = json.loads(r'''[
 [
  "Ευαγγ. Θεοτόκου της Ι.Μ. Αρτοκωστάς",
  "27550-31.269"
 ],
 [
  "Αγ. Χαραλάμπους της Ι.Μ. Κανδήλας",
  "27960-31.288"
 ],
 [
  "Αγ. Χαραλάμπους της Ι.Μ. Μαλεβής",
  ""
 ],
 [
  "Αγ. Ειρήνης της Ι.Μ. Καλτεζών",
  ""
 ],
 [
  "Αναλήψεως Κυρίου της Ι.Μ. Λουκούς",
  ""
 ],
 [
  "Αγ. Χαραλάμπους της Ι.Μ. Σίντζας",
  "27570-22.457"
 ],
 [
  "Εισοδίων Θεοτόκου της Ι.Μ. Ελώνης",
  "27570-22.201"
 ],
 [
  "Αγ. Γεωργίου της Ι.Μ. Παλαιοπαναγιάς",
  "27550-22.049"
 ],
 [
  "Αγ. Αποστόλων Καστράκι",
  ""
 ],
 [
  "Αγ. Γεωργίου της Ι.Μ. Αγ. Νικολάου Καρυάς",
  "27570-41.560"
 ],
 [
  "Αγ. Νικολάου Ζόγκας της Ι.Μ. Νεστάνης",
  ""
 ]
]''')

TRANSLIT = str.maketrans({
    "Α":"A","Β":"V","Γ":"G","Δ":"D","Ε":"E","Ζ":"Z","Η":"I","Θ":"Th","Ι":"I",
    "Κ":"K","Λ":"L","Μ":"M","Ν":"N","Ξ":"X","Ο":"O","Π":"P","Ρ":"R","Σ":"S",
    "Τ":"T","Υ":"Y","Φ":"F","Χ":"Ch","Ψ":"Ps","Ω":"O",
    "α":"a","β":"v","γ":"g","δ":"d","ε":"e","ζ":"z","η":"i","θ":"th","ι":"i",
    "κ":"k","λ":"l","μ":"m","ν":"n","ξ":"x","ο":"o","π":"p","ρ":"r","σ":"s",
    "ς":"s","τ":"t","υ":"y","φ":"f","χ":"ch","ψ":"ps","ω":"o",
})

DEDICATIONS = {
    "Άγ. Γεώργιος": "Saint George", "Άγ. Νικόλαος": "Saint Nicholas",
    "Κοίμ. Θεοτόκου": "Dormition of the Theotokos",
    "Κοίμηση Θεοτόκου": "Dormition of the Theotokos",
    "Άγ. Δημήτριος": "Saint Demetrius", "Τίμ. Πρόδρομος": "Saint John the Forerunner",
    "Τίμ. Προδρόμου": "Saint John the Forerunner",
    "Άγ. Κων/νος": "Saint Constantine", "Άγ. Αθανάσιος": "Saint Athanasius",
    "Ευαγγ. Θεοτόκου": "Annunciation of the Theotokos",
    "Παμμ. Ταξιάρχαι": "Holy Archangels", "Άγ. Βασίλειος": "Saint Basil",
    "Προφ. Ηλίας": "Prophet Elijah", "Ζωοδ. Πηγή": "Life-Giving Spring",
    "Αγ. Τριάδα": "Holy Trinity", "Άγ. Τριάς": "Holy Trinity",
    "Γεν. Θεοτόκου": "Nativity of the Theotokos",
    "Γεν. Θεοτόκου (Παναγία Γιάτρισσα)": "Nativity of the Theotokos (Panagia Giatrissa)",
    "Άγ. Αικατερίνη": "Saint Catherine", "Άγ. Βαρβάρα": "Saint Barbara",
    "Μεταμ. Σωτήρος": "Transfiguration of the Saviour",
    "Άγ. Παντελεήμων": "Saint Panteleimon", "Άγ. Απόστολοι": "Holy Apostles",
    "Άγ. Ανάργυροι": "Holy Unmercenaries", "Τρεις Ιεράρχαι": "Three Holy Hierarchs",
    "Άγ. Ραφαήλ": "Saint Raphael", "Άγ. Τρύφων": "Saint Tryphon",
    "Άγ. Σοφία": "Saint Sophia", "Άγ. Ιωάννης": "Saint John",
    "Αγ. Παρασκευή": "Saint Paraskevi", "Έγερσις Λαζάρου": "Raising of Lazarus",
    "Νεομ. Δημήτριος": "New Martyr Demetrius", "Ανάληψις Χριστού": "Ascension of Christ",
    "Ευαγγ. Μάρκος": "Evangelist Mark", "Υπαπ. Σωτήρος": "Meeting of the Saviour",
    "Γέν. Χριστού": "Nativity of Christ", "Γεν. Χριστού": "Nativity of Christ",
    "Άγ. Χρυσόστομος": "Saint John Chrysostom", "Άγ. Αντώνιος": "Saint Anthony",
    "Άγ. Χαράλαμπος": "Saint Charalambos", "Άγ. Παύλος": "Saint Paul",
    "Μεταμόρφωσις": "Transfiguration", "Άγ. Άννα": "Saint Anna",
    "Άγ. Κυριακή": "Saint Kyriaki",
}

MONASTERY_NAMES = [
    "Saint Nicholas Monastery of Varses", "Saint Nicholas Monastery of Karya",
    "Saint John the Forerunner Monastery of Kastri", "Dormition Monastery of Eortakousti (Artokosta)",
    "Monastery of the Theotokos Gorgoepikoos", "Saint Nicholas Monastery of Kaltezes",
    "Monastery of the Theotokos at Epano Chrepa", "Transfiguration Monastery of Loukou",
    "Dormition Monastery of Malevi", "Saint Nicholas Monastery of Sintza",
    "Dormition Monastery of Eloni", "Dormition Monastery of Kandila",
    "Dormition Monastery of Palaiopanagia", "Monastery of Moura at Palaiochori",
]
METOCHION_NAMES = [
    "Annunciation Metochion of Artokosta Monastery", "Saint Charalambos Metochion of Kandila Monastery",
    "Saint Charalambos Metochion of Malevi Monastery", "Saint Irene Metochion of Kaltezes Monastery",
    "Ascension Metochion of Loukou Monastery", "Saint Charalambos Metochion of Sintza Monastery",
    "Entry of the Theotokos Metochion of Eloni Monastery", "Saint George Metochion of Palaiopanagia Monastery",
    "Holy Apostles Metochion at Kastraki", "Saint George Metochion of Saint Nicholas Monastery of Karya",
    "Saint Nicholas Metochion at Zonga of Nestani Monastery",
]
PLACES = {"Τρίπολη": "Tripoli", "Άγ. Βαρβάρα": "Agia Varvara",
          "Άγ. Βασίλειος": "Agios Vasileios", "Άγ. Γεώργιος": "Agios Georgios",
          "Άγ. Κων/νος": "Agios Konstantinos", "Άγ. Νικόλαος (Καστρί)": "Agios Nikolaos (Kastri)",
          "Άγ. Σοφία": "Agia Sofia", "Άγ. Σώστης": "Agios Sostis",
          "Άγ. Πέτρος": "Agios Petros", "Άγ. Ανδρέας": "Agios Andreas",
          "Άγ. Ανδρέας Κυνουρίας": "Agios Andreas, Kynouria",
          "Άγ. Πέτρος Κυνουρίας": "Agios Petros, Kynouria",
          "Λεωνίδιον Κυνουρίας": "Leonidio, Kynouria",
          "Νεοχώριον Μαντινείας": "Neochori, Mantineia",
          "Περθώριον Μαντινείας": "Perthori, Mantineia",
          "Καστρί Κυνουρίας": "Kastri, Kynouria",
          "Άστρος Κυνουρίας": "Astros, Kynouria",
          "Κανδήλα Μαντινείας": "Kandila, Mantineia"}

def romanize(value):
    text = unicodedata.normalize("NFD", value)
    return "".join(c for c in text if unicodedata.category(c) != "Mn").translate(TRANSLIT)

def place(value):
    return PLACES.get(value, romanize(value).replace("oy", "ou").replace("OY", "OU"))

def make_row(number, rank, local, seat, sources, phones=None, faxes=None, address=None, name=None):
    row = {
        "id": "gr-mantineia-%03d" % number,
        "parent": PARENT,
        "kind": "parish" if rank == "Parish Church" else "monastery",
        "rank": rank,
        "name": name,
        "local": local,
        "country": "GR",
        "sources": sources,
        "cite": list(sources),
        "checked": CHECKED,
    }
    if seat:
        row["seat"] = place(seat)
    if address:
        row["address"] = [address]
    if phones:
        row["phones"] = phones
    if faxes:
        row["faxes"] = faxes
    if phones or faxes:
        row["contact_sources"] = [sources[0]]
        row["contact_checked"] = CHECKED
    return row

def make_rows():
    result = []
    for district, seat, title, phones, faxes in PARISHES:
        local = seat + " - " + title
        result.append(make_row(len(result) + 1, "Parish Church", local, seat,
                               [DISTRICTS], phones, faxes,
                               name=DEDICATIONS[title] + " Parish Church, " + place(seat)))
    for (local, seat, address, phones), name in zip(MONASTERIES, MONASTERY_NAMES):
        source = MOURA if local.startswith("Ιερά Μονή Μουράς") else ADMIN
        result.append(make_row(len(result) + 1, "Monastery", local, seat,
                               [source], phones or None, address=address, name=name))
    for (local, phone), name in zip(METOCHIA, METOCHION_NAMES):
        result.append(make_row(len(result) + 1, "Metochion", local, "", [ADMIN],
                               [phone] if phone else None, name=name))
    return result

ROWS = make_rows()
ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS if row.get("seat")}

def build():
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if ledger["checked"] != CHECKED or ledger["published_summary"] != summary():
        raise ValueError("candidate ledger summary or date drifted")
    ids = set()
    for row in ROWS:
        if row["id"] in ids or row["parent"] != PARENT:
            raise ValueError("duplicate ID or wrong parent")
        ids.add(row["id"])
        if not row["local"] or not row["sources"] or row["cite"] != row["sources"]:
            raise ValueError("missing identity provenance")
        if any(not re.fullmatch(r"[0-9. -]+", p) for p in row.get("phones", []) + row.get("faxes", [])):
            raise ValueError("invalid published telephone string")
        if (row.get("phones") or row.get("faxes")) and not row.get("contact_sources"):
            raise ValueError("missing contact provenance")
    if len(PARISHES) != 157 or Counter(x[0] for x in PARISHES) != {1: 95, 2: 21, 3: 19, 4: 22}:
        raise ValueError("parish roster drifted")
    if len(MONASTERIES) != 14 or len(METOCHIA) != 11:
        raise ValueError("monastery or metochion roster drifted")
    if len(MONASTERY_NAMES) != 14 or len(METOCHION_NAMES) != 11 or any(not r.get("name") for r in ROWS):
        raise ValueError("English name coverage drifted")
    counts = summary()
    if (counts["phone_bodies"], counts["public_phone_values"],
            counts["fax_bodies"], counts["public_fax_values"],
            counts["address_bodies"]) != (105, 110, 2, 2, 13):
        raise ValueError("contact or address totals drifted")
    return {PARENT: {"v": 1, "parent": PARENT, "country": "GR", "rows": ROWS}}

def summary():
    return {
        PARENT: len(ROWS),
        "total": len(ROWS),
        "parish_churches": len(PARISHES),
        "monasteries": len(MONASTERIES),
        "metochia": len(METOCHIA),
        "phone_bodies": sum(bool(r.get("phones")) for r in ROWS),
        "public_phone_values": sum(len(r.get("phones", [])) for r in ROWS),
        "fax_bodies": sum(bool(r.get("faxes")) for r in ROWS),
        "public_fax_values": sum(len(r.get("faxes", [])) for r in ROWS),
        "email_bodies": 0,
        "public_email_values": 0,
        "body_owned_sites": 0,
        "contact_bodies": sum(bool(r.get("phones") or r.get("faxes")) for r in ROWS),
        "address_bodies": sum(bool(r.get("address")) for r in ROWS),
    }

class Paragraphs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.current = None
        self.items = []

    def handle_starttag(self, tag, attrs):
        if tag == "div" and "entry-content" in dict(attrs).get("class", ""):
            self.depth = 1
        elif self.depth and tag == "div":
            self.depth += 1
        if self.depth and tag == "p":
            self.current = []
        elif self.current is not None and tag == "br":
            self.current.append(" | ")

    def handle_data(self, data):
        if self.current is not None:
            self.current.append(data)

    def handle_endtag(self, tag):
        if tag == "p" and self.current is not None:
            value = " ".join("".join(self.current).split())
            if value:
                self.items.append(value)
            self.current = None
        if self.depth and tag == "div":
            self.depth -= 1

def fetch_text(url):
    request = Request(url, headers={"User-Agent": "Mozilla/5.0 Plithos directory source audit"})
    with urlopen(request, timeout=60) as response:
        if "html" not in response.headers.get("Content-Type", "").lower():
            raise ValueError("source did not return HTML: " + url)
        return response.read().decode("utf-8", "replace")

def check_live():
    district_html = fetch_text(DISTRICTS)
    parser = Paragraphs()
    parser.feed(district_html)
    entries = []
    region = 0
    for line in parser.items:
        if re.match(r"\dη ΑΡΧΙΕΡΑΤΙΚΗ", line):
            region += 1
        elif (region and not line.startswith(("Αρχιερατικός", "ΠΟΛΗ", "Επικοινωνία"))):
            entries.append((region, line))
    if Counter(region for region, _ in entries) != {1: 95, 2: 21, 3: 19, 4: 22}:
        raise ValueError("live district paragraph counts changed")
    for (region, line), (expected_region, seat, title, phones, faxes) in zip(entries, PARISHES):
        if region != expected_region or title not in line:
            raise ValueError("live district identity changed: " + title)
        for number in phones + faxes:
            if number not in line:
                raise ValueError("live district contact changed: " + number)
    for url, markers in (
        (ADMIN, ["Ενοριακοί Ιεροί Ναοί: 152"] +
         [row[0] for row in MONASTERIES[:-1]] + [row[0] for row in METOCHIA]),
        (MOURA, ["Μονής Μουράς", "επαναλειτουργία", "μοναστικ"]),
    ):
        text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fetch_text(url))).split())
        for marker in markers:
            if marker.casefold() not in text.casefold():
                raise ValueError("live source lacks marker: " + marker)
    return len(entries)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--dump", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    args = parser.parse_args()
    try:
        data = build()
        if args.check_live:
            print("Mantineia live checks passed: %d district rows and 3 official pages" % check_live())
        print(json.dumps(data if args.dump else summary(), ensure_ascii=False, indent=2))
    except Exception as exc:
        print("Mantineia check failed: %s" % exc, file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
