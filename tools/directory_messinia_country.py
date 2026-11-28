#!/usr/bin/env python3
"""Validate exact current Messinia bodies from official sources.

This module stays independent of the shared directory aggregator until its
regional tranche is integrated.

    python tools/directory_messinia_country.py --check
    python tools/directory_messinia_country.py --check-live
    python tools/directory_messinia_country.py --dump
"""

import argparse
from collections import Counter
import hashlib
import html
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import urlparse
from urllib.request import Request, urlopen


CHECKED = "2026-11-28"
PARENT = "gr-messinia"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" / "messinia_country.json"
)
PUBLIC_DIRECTORY = ROOT / "data" / "directory.v1.json"

LEGAL_ROSTER_2015 = (
    "https://ecclesiagreece.gr/greek/press/ekklisia/2015_ioulios.pdf"
)
LEGAL_ROSTER_2015_SHA256 = (
    "5895c342527249e4a6bae90c91d20ffd194ed69c2f4661fb145ec1da09743c76"
)
CURRENT_PARISH_ROSTER = (
    "https://ia37rg02wpsa01.blob.core.windows.net/fek/02/2018/"
    "20180204752.pdf"
)
CURRENT_PARISH_ROSTER_SHA256 = (
    "8802e146672a34578225c134a1bc57057540126212ad8aa14cd139d9aaf1d7ad"
)
CHURCH_PROFILE = (
    "https://www.ecclesiagreece.gr/ecclesiajoomla/index.php/el/"
    "metropoleis/messenias"
)
CATHEDRAL_SOURCE = (
    "https://ecclesiagreece.gr/ecclesiajoomla/index.php/el/"
    "archiepiskopos/archiepiskopos-ieronymos/menymata/"
    "kerygma-makariotatou-archiepiskopou-athenon-pases-ellados-"
    "k-ieronymou-sto-metropolitiko-nao-ypapantes-kalamatas"
)
TAXIARCHES_SITE = "https://taxiarxeskalamata.gr/"


# Dedication | locality. These 213 rows reproduce the complete 2015
# recognition roster in its printed order.
PARISH_ROWS_2015 = r"""
Ἀναπαντῆς τοῦ Κυρίου|Καλαμάτας
Ἁγίου Ἰωάννου τοῦ Προδρόμου|Καλαμάτας
Ἁγίου Νικολάου|Καλαμάτας
Ἁγίου Γεωργίου|Καλαμάτας
Παμμεγίστων Ταξιαρχῶν|Καλαμάτας
Ἀναλήψεως τοῦ Κυρίου|Καλαμάτας
Ἁγίων Κωνσταντίνου καί Ἑλένης|Καλαμάτας
Ἁγίου Δημητρίου Κοκορογιάννη|Καλαμάτας
Γενεθλίου τῆς Θεοτόκου|Φαρᾶ Καλαμάτας
Ἁγίου Νικολάου|Ἀβραμιοῦ
Ἁγίου Φλώρου|Ἅγιος Φλώρος
Ἁγίου Νικολάου τοῦ Νέου|Ἀγριλιά
Κοιμήσεως τῆς Θεοτόκου|Ἀγριλόβουνου
Ἁγίου Ἰωάννου τοῦ Προδρόμου|Ἄγριλος
Ἁγίου Ἀθανασίου|Ἀδριανή
Ἁγίου Λουκᾶ|Ἀετοφωλιά
Ἁγίας Μαρίνης|Αἰθία
Ἁγίας Εἰρήνης|Αἴπεια
Ἁγίου Δημητρίου|Ἀκριτοχώριον
Εἰσοδίων τῆς Θεοτόκου|Ἀλαγονία
Ἁγίας Παρασκευῆς|Ἀλώνια
Ἁγίου Ἀθανασίου|Ἄμμος
Ἁγίων Κωνσταντίνου καί Ἑλένης|Ἀμπελόκηποι
Ὑπαπαντῆς τοῦ Κυρίου|Ἄμφεια
Κοιμήσεως τῆς Θεοτόκου|Ἀμφιθέα
Ἁγίου Γεωργίου|Ἀνάληψις
Ὑπαπαντῆς τοῦ Κυρίου|Ἀνδάνεια
Ἁγίων Κωνσταντίνου καί Ἑλένης|Ἀνδρούσα
Ἁγίου Ἰωάννου τοῦ Προδρόμου|Ἀνεμόμυλος
Ἁγίου Ἰωάννου τοῦ Προδρόμου|Ἀνθεία
Εὐαγγελισμοῦ τῆς Θεοτόκου|Ἀνθούσα
Εὐαγγελισμοῦ τῆς Θεοτόκου|Ἀντικαλάμου
Ἁγίου Δημητρίου|Ἀριοχώριον
Κοιμήσεως τῆς Θεοτόκου|Ἄρις
Ἁγίων Κωνσταντίνου καί Ἑλένης|Ἀριστοδήμειον
Ἁγίου Ἰωάννου τοῦ Θεολόγου|Ἀρισομένης
Ὑπαπαντῆς τοῦ Κυρίου|Ἀρτεμισία
Ἁγίων Θεοδώρων|Ἀρφαρά
Μεταμορφώσεως τοῦ Σωτῆρος|Ἀσίνης
Ζωοδόχου Πηγῆς|Ἀσπροπουλιά
Παμμεγίστων Ταξιαρχῶν|Ἀσπροχώμα
Ἁγίου Γεωργίου|Ἀχλαδοχώριον
Ἁγίου Ἀθανασίου|Βαλύρα
Μεταμορφώσεως τοῦ Σωτῆρος|Βαρακές
Ἁγίας Κυριακῆς|Βασιλάδα
Ἁγίου Βασιλείου|Βασιλίσιον
Ἁγίου Βασιλείου|Βελανιδιά
Ἁγίου Ἰωάννου τοῦ Προδρόμου|Βελανιδιές
Ἁγίου Νικολάου τοῦ Νέου|Βελίκα
Κοιμήσεως τῆς Θεοτόκου|Βλάσση
Κοιμήσεως τῆς Θεοτόκου|Βλαχόπουλου
Εὐαγγελισμοῦ τῆς Θεοτόκου|Βουναριά
Ἁγίου Βασιλείου|Βούταινα
Ἁγίου Νικολάου|Βρωμοβρυσεῖς
Ἁγίας Μαρίνης|Γλυφάδα
Κοιμήσεως τῆς Θεοτόκου|Δάρα
Αγίας Παρασκευής|Δασοχωρίου
Αγίου Δημητρίου|Δάφνη
Ευαγγελισμού της Θεοτόκου|Δεσύλλα
Αγίου Παντελεήμονος|Διαβολιτσίου
Αγίου Σπυρίδωνος|Διοδίων
Αγίου Γεωργίου|Δραΐνα
Αγίου Νεκταρίου|Δρακόνερίου
Αγίας Τριάδος|Δροσιά
Κοιμήσεως της Θεοτόκου|Ελαιοχωρίων
Αγίου Βασιλείου|Ελληνοεκκλησιά
Κοιμήσεως της Θεοτόκου|Εύα
Προφήτου Ηλιού|Ευαγγελισμός
Κοιμήσεως της Θεοτόκου|Ζερμπίσια
Γενεθλίου της Θεοτόκου|Ζευγολατιόν
Αγίας Τριάδος|Ηλέκτρα
Αγίων Θεοδώρων|Θουρία
Αγίου Αθανασίου|Θουρία
Αγίου Ιωάννου του Προδρόμου|Ίκλαινα
Γενεθλίου της Θεοτόκου|Καινούργιο Χωριό
Αγίου Βασιλείου|Κακόρρευμα
Αγίας Αικατερίνης|Καμαρά
Κοιμήσεως της Θεοτόκου|Καδήμι
Ἁγίου Ἰωάννου τοῦ Προδρόμου|Καλλιθέα
Ἁγίου Νικολάου|Καλλιθέα
Ἁγίου Δημητρίου|Καλλιρρόη
Ἁγίου Ἰωάννου τοῦ Προδρόμου|Καλοβρύση
Ἁγίας Τριάδος|Καλογερορράχεως
Ἁγίου Νικολάου|Καλοχωρίου
Ὑπαπαντῆς τοῦ Χριστοῦ|Καλαβίων
Προφήτου Ἠλιοῦ|Καπλανίου
Εἰσοδίων τῆς Θεοτόκου|Καρβελίου
Κοιμήσεως τῆς Θεοτόκου|Καρνάσιον
Ζωοδόχου Πηγῆς|Καρποφόρα
Ἁγίου Ἰωάννου τοῦ Προδρόμου|Καρτερόλιον
Ἁγίου Ἀθανασίου|Καστάνια
Ἁγίων Θεοδώρων|Κατσαρού
Ἁγίου Ἀθανασίου|Κεντρικόν
Ἁγίου Νικολάου|Κεφαλληνού
Γενεθλίου της Θεοτόκου|Κεφαλοβρύσου
Ἁγίας Παρασκευῆς|Κήπου
Ἁγίου Γεωργίου|Κογχυλίου
Ἁγίων Πάντων|Κόκκινου
Ἁγίου Βασιλείου|Κόμποι
Κοιμήσεως τῆς Θεοτόκου|Κορυφάσιον
Ἁγίου Χαραλάμπους|Κορυφασίου
Ἁγίου Δημητρίου|Κορώνης
Ἁγίου Νικολάου|Κορώνης
Γενεθλίου της Θεοτόκου|Νέα Κορώνη
Ἁγίου Ἀθανασίου|Κουκουναρά
Ἁγίου Νικολάου|Κουκουράχη
Ζωοδόχου Πηγῆς|Κουρτάκιον
Κοιμήσεως τῆς Θεοτόκου|Κουτήφαρι
Κοιμήσεως τῆς Θεοτόκου|Κρεμμύδια
Ἁγίου Ἰωάννου τοῦ Προδρόμου|Κυνηγοῦ Ἀριστομένους
Γενεθλίου της Θεοτόκου|Κυνηγοῦ Πυλίας
Ἁγίων Κωνσταντίνου καί Ἑλένης|Κωνσταντίνοι
Παμμεγίστων Ταξιαρχῶν|Λαδά
Ἁγίου Γεωργίου|Λάμπαινα
Ἁγίου Γεωργίου|Λαχανάδα
Κοιμήσεως τῆς Θεοτόκου|Λέικα
Ἁγίου Ἰωάννου τοῦ Χρυσοστόμου|Λευκοχώρα
Ἁγίου Νικολάου|Λογγά
Ἁγίου Ἰωάννου τοῦ Προδρόμου|Λουτρόν
Κοιμήσεως τῆς Θεοτόκου|Λυκίσσα
Ἁγίων Ἀποστόλων|Λυκότραφον
Ἁγίου Δημητρίου|Μαγγανιακόν
Ἁγίου Ἰωάννου τοῦ Προδρόμου|Μαγούλα
Ἁγίας Τριάδος|Μάδαινα
Γενεθλίου τῆς Θεοτόκου|Μαθία
Εἰσοδίων τῆς Θεοτόκου|Μάτια
Ἁγίου Γεωργίου|Μάνδρι
Προφήτου Ἠλίου|Μάνεσι
Ἁγίου Γρηγορίου|Μανιάκι
Ἁγίου Νικολάου|Μαργέλιον
Ἁγίου Νικολάου|Μαντζάριον
Ἁγίου Δημητρίου|Μαυρομμάτιον Ἰθώμης
Ἁγίου Δημητρίου|Μαυρομμάτιον Παμίσου
Ἁγίου Νικολάου|Μεθώνη
Ἁγίου Ἰωάννου τοῦ Προδρόμου|Μελιγαλάς
Ἁγίου Νικολάου|Ἄνω Μελπεια
Εὐαγγελισμοῦ τῆς Θεοτόκου|Κάτω Μελπεια
Ἁγίου Δημητρίου|Μερόπη
Κοιμήσεως τῆς Θεοτόκου|Μερόπη
Ἁγίας Τριάδος|Μεσοποτάμου
Κοιμήσεως τῆς Θεοτόκου|Μεσοχωρίου
Ἁγίου Ἰωάννου τοῦ Προδρόμου|Μεσσήνης
Ἁγίου Δημητρίου|Μεσσήνης
Ἁγίου Τριῶν Ἱεραρχῶν|Μεσσήνης
Ἁγίων Πάντων|Μεταμόρφωσις
Ἁγίου Γεωργίου|Δυτική Μηλίτσα
Κοιμήσεως τῆς Θεοτόκου|Ἀνατολική Μηλίτσα
Ἁγίου Σπυρίδωνος|Μηλιάτη
Ἁγίας Βαρβάρας|Μικρομάνη
Ἁγίου Γεωργίου|Μίλα
Ἁγίου Δημητρίου|Μοσχοχωρίου
Ἁγίου Γεωργίου|Μυρσινοχωρίου
Ἁγίου Γεωργίου|Μυρτοποταμιά
Ἁγίας Αἰκατερίνης|Νέδουσα
Κοιμήσεως τῆς Θεοτόκου|Νεοχώριον Ἀριστομένους
Παμμεγίστων Ταξιαρχῶν|Νεοχώριον Εὔας
Ἁγίων Ἀποστόλων|Νεοχώριον Ἰθώμης
Ἁγίου Γεωργίου|Νερόμυλος
Ἁγίας Τριάδος|Οἰχαλία
Εἰσοδίων τῆς Θεοτόκου|Παλαιοκάστρον
Προφήτου Ἠλιοῦ|Πανυπέριον
Κοιμήσεως τῆς Θεοτόκου|Παπαφλέσσα
Ἁγίων Ἀναργύρων|Παπουλίων
Κοιμήσεως τῆς Θεοτόκου|Παραπούγγιον
Ἁγίου Δημητρίου|Πελεκανάδα
Ζωοδόχου Πηγῆς|Περδικοβρύσεως
Ἁγίου Νικολάου|Πεταλιδίου
Ἁγίου Γεωργίου|Πετραδώνων
Κοιμήσεως τῆς Θεοτόκου|Πετριάδες
Ἁγίου Νικολάου|Πεταρίτσιου
Ἁγίου Δημητρίου|Πεύκον
Ἁγίας Βαρβάρας|Πηγαί
Ἁγίου Γεωργίου|Πήδασος
Ἁγίων Κωνσταντίνου καί Ἑλένης|Πήδημα
Κοιμήσεως τῆς Θεοτόκου|Πηγαδίστρα
Ἁγίου Ἰωάννου τοῦ Προδρόμου|Πειρίτσα
Κοιμήσεως τῆς Θεοτόκου|Πλατανοβρύσεως
Ἁγίων Θεοδώρων|Πάτανος
Κοιμήσεως τῆς Θεοτόκου|Πατέος
Κοιμήσεως τῆς Θεοτόκου|Πολιανή
Ἁγίου Βασιλείου|Πολίχνη
Ἁγίου Δημητρίου|Πολυλόφου
Κοιμήσεως τῆς Θεοτόκου|Πύλα
Κοιμήσεως τῆς Θεοτόκου|Πύλος
Κοιμήσεως τῆς Θεοτόκου|Ρευματιά
Ἁγίας Τριάδος|Ρωμανού
Ἁγίων Κωνσταντίνου καί Ἑλένης|Σιάμου
Ἁγίου Νικολάου|Σκάλα
Ἁγίου Δημητρίου|Σολάκιον
Κοιμήσεως τῆς Θεοτόκου|Σπερχογεία
Ἁγίου Νικολάου|Σπητάλιον
Ὑπαπαντῆς τοῦ Χριστοῦ|Σταματινού
Ἁγίου Γεωργίου|Στενυκλάρου
Ἁγίων Κωνσταντίνου καί Ἑλένης|Στενωσιά
Γενεθλίου τῆς Θεοτόκου|Στέρνα
Κοιμήσεως τῆς Θεοτόκου|Στεφρίον
Ἁγίας Σοφίας|Σωτηναρίου
Ἁγίου Νικολάου|Τρίκορφον
Ἁγίου Γεωργίου|Τριόδος
Ἁγίου Γεωργίου|Τσουκαλαίικα
Ἁγίων Κωνσταντίνου καί Ἑλένης|Ὕαμεια
Ἁγίου Δημητρίου|Φαλάνθη
Ἁγίου Γεωργίου|Φίδια
Ἁγίου Ἀθανασίου|Φοινίκη
Ἁγίου Γεωργίου|Χανδρινού
Ἁγίου Γεωργίου|Χαρακοπιού
Ἁγίου Δημητρίου|Χαραυγή
Ἁγίου Ἰωάννου τοῦ Θεολόγου|Χατζή
Ὑπαπαντῆς τοῦ Χριστοῦ|Χορεύτρα
Ἁγίου Ἰωάννου τοῦ Προδρόμου|Χριστοφιλέικα
Ἁγίου Γεωργίου|Χρυσοκελαριά
Παναγίας Μυρτιδιωτίσσης|Χωματάδας
Ἁγίου Διονυσίου|Χωματερόν
"""


# Eleven parishes separately present in the current 2018 official roster and
# absent from the 213-row recognition list above.
LATER_PARISHES = [
    ("Ἁγίου Δημητρίου Ἀρκαδίου", "Καλαμάτα"),
    ("Ἁγίου Χρυσοστόμου", "Καλαμάτα"),
    ("Ἀναστάσεως τοῦ Χριστοῦ", "Καλαμάτα"),
    ("Ἁγίας Τριάδος", "Καλαμάτα"),
    ("Ἁγίας Αἰκατερίνης", "Καλαμάτα"),
    ("Ἁγίων Θεοδώρων", "Ἅγιοι Θεόδωροι"),
    ("Ἁγίου Γεωργίου", "Ἀρσινόη"),
    ("Ἁγίων Κωνσταντίνου καί Ἑλένης", "Γιάλοβα"),
    ("Ἁγίου Ἀθανασίου", "Ἐλαιόφυτον"),
    ("Κοιμήσεως τῆς Θεοτόκου", "Φοινικοῦντα"),
    ("Ἁγίου Ἀνδρέου", "Λογγά"),
]


MONASTERIES = [
    {
        "local": (
            "Ἱερά Μονή Κοιμήσεως τῆς Θεοτόκου "
            "Βουλκάνου Μελιγαλά"
        ),
        "name": "Dormition of the Theotokos Monastery at Voulkano",
        "seat": "Voulkano",
        "phones": ["2724042458"],
        "recognized_2015": True,
    },
    {
        "local": (
            "Ἱερά Μονή Ἁγίων Κωνσταντίνου καί Ἑλένης "
            "Καλογραιῶν Καλαμάτας"
        ),
        "name": "Saints Constantine and Helen Convent in Kalamata",
        "seat": "Kalamata",
        "phones": ["2721022856"],
        "address": ["Μυστρά 12", "24100 Καλαμάτα"],
        "recognized_2015": True,
    },
    {
        "local": "Ἱερά Μονή Κοιμήσεως τῆς Θεοτόκου Δημιόβης",
        "name": "Dormition of the Theotokos Monastery at Dimiova",
        "seat": "Dimiova",
        "phones": ["2721023115"],
    },
    {
        "local": "Ἱερά Μονή Ζωοδόχου Πηγῆς Βελανιδιάς",
        "name": "Life-giving Spring Monastery at Velanidia",
        "seat": "Velanidia",
        "phones": ["2721023150"],
        "recognized_2015": True,
    },
    {
        "local": (
            "Ἱερά Μονή Κοιμήσεως τῆς Θεοτόκου καί "
            "Ζωοδόχου Πηγῆς Ἑλληνικῶν"
        ),
        "name": (
            "Dormition of the Theotokos and Life-giving Spring "
            "Monastery at Ellinika"
        ),
        "seat": "Ellinika",
        "phones": ["2721032902"],
        "recognized_2015": True,
    },
    {
        "local": (
            "Ἱερά Μονή Γενεσίου τοῦ Τιμίου Προδρόμου Γαρδικίου"
        ),
        "name": "Nativity of Saint John the Forerunner Monastery at Gardiki",
        "seat": "Gardiki",
        "phones": ["2721032786"],
    },
    {
        "local": "Ἱερά Μονή Κοιμήσεως τῆς Θεοτόκου Χρυσοκελλαριάς",
        "name": "Dormition of the Theotokos Monastery at Chrysokellaria",
        "seat": "Chrysokellaria",
        "recognized_2015": True,
    },
    {
        "local": "Ἱερά Μονή Προφήτου Ἠλιοῦ",
        "name": "Prophet Elijah Monastery in Messinia",
        "seat": "Messinia",
        "phones": ["2721052323"],
    },
    {
        "local": "Ἱερά Μονή Προφήτου Ἰωήλ Καλαμάτας",
        "name": "Prophet Joel Monastery in Kalamata",
        "seat": "Kalamata",
        "phones": ["2721052323"],
    },
]


def slug(value):
    value = unicodedata.normalize("NFKD", value).encode(
        "ascii", "ignore"
    ).decode("ascii").lower()
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value or "body"


def unicase(value):
    value = unicodedata.normalize("NFD", value).casefold()
    return "".join(
        char for char in value if unicodedata.category(char) != "Mn"
    )


DEDICATION_EN = {
    "αγιας αικατερινης": "Saint Catherine",
    "αγιας βαρβαρας": "Saint Barbara",
    "αγιας ειρηνης": "Saint Irene",
    "αγιας κυριακης": "Saint Kyriake",
    "αγιας μαρινης": "Saint Marina",
    "αγιας παρασκευης": "Saint Paraskevi",
    "αγιας σοφιας": "Saint Sophia",
    "αγιας τριαδος": "Holy Trinity",
    "αγιου αθανασιου": "Saint Athanasius",
    "αγιου ανδρεου": "Saint Andrew",
    "αγιου βασιλειου": "Saint Basil",
    "αγιου γεωργιου": "Saint George",
    "αγιου γρηγοριου": "Saint Gregory",
    "αγιου δημητριου": "Saint Demetrius",
    "αγιου δημητριου αρκαδιου": "Saint Demetrius of Arcadia",
    "αγιου δημητριου κοκορογιαννη": "Saint Demetrius Kokorogianni",
    "αγιου διονυσιου": "Saint Dionysius",
    "αγιου ιωαννου του θεολογου": "Saint John the Theologian",
    "αγιου ιωαννου του προδρομου": "Saint John the Forerunner",
    "αγιου ιωαννου του χρυσοστομου": "Saint John Chrysostom",
    "αγιου λουκα": "Saint Luke",
    "αγιου νεκταριου": "Saint Nectarios",
    "αγιου νικολαου": "Saint Nicholas",
    "αγιου νικολαου του νεου": "Saint Nicholas the New",
    "αγιου παντελεημονος": "Saint Panteleimon",
    "αγιου σπυριδωνος": "Saint Spyridon",
    "αγιου τριων ιεραρχων": "Three Holy Hierarchs",
    "αγιου φλωρου": "Saint Florus",
    "αγιου χαραλαμπους": "Saint Charalambos",
    "αγιου χρυσοστομου": "Saint John Chrysostom",
    "αγιων αναργυρων": "Holy Unmercenaries",
    "αγιων αποστολων": "Holy Apostles",
    "αγιων θεοδωρων": "Holy Theodores",
    "αγιων κωνσταντινου και ελενης": "Saints Constantine and Helen",
    "αγιων παντων": "All Saints",
    "αναληψεως του κυριου": "Ascension of the Lord",
    "αναπαντης του κυριου": "Presentation of the Lord",
    "αναστασεως του χριστου": "Resurrection of Christ",
    "γενεθλιου της θεοτοκου": "Nativity of the Theotokos",
    "εισοδιων της θεοτοκου": "Entry of the Theotokos into the Temple",
    "ευαγγελισμου της θεοτοκου": "Annunciation of the Theotokos",
    "ζωοδοχου πηγης": "Life-giving Spring",
    "κοιμησεως της θεοτοκου": "Dormition of the Theotokos",
    "μεταμορφωσεως του σωτηρος": "Transfiguration of the Savior",
    "παμμεγιστων ταξιαρχων": "Holy Archangels",
    "παναγιας μυρτιδιωτισσης": "Panagia Myrtidiotissa",
    "προφητου ηλιου": "Prophet Elijah",
    "υπαπαντης του κυριου": "Presentation of the Lord",
    "υπαπαντης του χριστου": "Presentation of Christ",
}
DEDICATION_EN = {
    unicase(key): value for key, value in DEDICATION_EN.items()
}


def romanize(value):
    value = unicase(value)
    for source, replacement in (
            ("ου", "ou"), ("αι", "ai"), ("ει", "ei"), ("οι", "oi"),
            ("αυ", "av"), ("ευ", "ev"), ("γγ", "ng"), ("γκ", "gk"),
            ("μπ", "b"), ("ντ", "d")):
        value = value.replace(source, replacement)
    table = str.maketrans({
        "α": "a", "β": "v", "γ": "g", "δ": "d", "ε": "e",
        "ζ": "z", "η": "i", "θ": "th", "ι": "i", "κ": "k",
        "λ": "l", "μ": "m", "ν": "n", "ξ": "x", "ο": "o",
        "π": "p", "ρ": "r", "σ": "s", "ς": "s", "τ": "t",
        "υ": "y", "φ": "f", "χ": "ch", "ψ": "ps", "ω": "o",
    })
    return " ".join(
        word.translate(table).capitalize() for word in value.split()
    )


def parse_parish_rows():
    rows = []
    for number, raw in enumerate(PARISH_ROWS_2015.strip().splitlines(), 1):
        dedication, locality = raw.split("|", 1)
        rows.append((number, dedication, locality, True))
    if len(rows) != 213:
        raise ValueError("expected 213 parishes in the 2015 recognition roster")
    for dedication, locality in LATER_PARISHES:
        rows.append((len(rows) + 1, dedication, locality, False))
    if len(rows) != 224:
        raise ValueError("expected 224 enumerated parishes in the 2018 roster")
    return rows


def build_rows():
    rows = []
    seen = set()
    for number, dedication, locality, recognized_2015 in parse_parish_rows():
        signature = (unicase(dedication), unicase(locality))
        if signature in seen:
            raise ValueError("duplicate parish signature: %r" % (signature,))
        seen.add(signature)
        english_dedication = DEDICATION_EN.get(unicase(dedication))
        if not english_dedication:
            raise ValueError("untranslated dedication: %s" % dedication)
        seat = romanize(locality)
        name = "%s Parish Church in %s" % (english_dedication, seat)
        local = "Ἐνοριακός Ἱερός Ναός %s %s" % (dedication, locality)
        rank = "Parish Church"
        sources = [CURRENT_PARISH_ROSTER]
        if recognized_2015:
            sources.insert(0, LEGAL_ROSTER_2015)
        if number == 1:
            rank = "Metropolitan Cathedral"
            name = (
                "Presentation of Christ Metropolitan Cathedral "
                "in Kalamata"
            )
            local = (
                "Ἱερός Μητροπολιτικός Ναός Ὑπαπαντῆς "
                "τοῦ Χριστοῦ Καλαμάτας"
            )
            sources.append(CATHEDRAL_SOURCE)
            seat = "Kalamata"
        item = {
            "id": "gr-messinia-%03d-%s" % (number, slug(name)),
            "parent": PARENT,
            "kind": "parish",
            "rank": rank,
            "name": name,
            "local": local,
            "seat": seat,
            "country": "GR",
            "sources": sources,
        }
        if number == 5:
            item.update({
                "name": "Holy Archangels Parish Church in Kalamata",
                "local": (
                    "Ἐνοριακός Ἱερός Ναός Παμμεγίστων "
                    "Ταξιαρχῶν Καλαμάτας"
                ),
                "seat": "Kalamata",
                "phones": ["2721080435"],
                "emails": ["contact@taxiarxeskalamata.gr"],
                "address": ["Πλατεία Ταξιαρχών", "24100 Καλαμάτα"],
                "site": TAXIARCHES_SITE,
                "contact_sources": [TAXIARCHES_SITE],
                "contact_checked": CHECKED,
            })
            item["sources"].append(TAXIARCHES_SITE)
        rows.append(item)

    for detail in MONASTERIES:
        number = len(rows) + 1
        sources = [CHURCH_PROFILE]
        if detail.get("recognized_2015"):
            sources.insert(0, LEGAL_ROSTER_2015)
        item = {
            "id": "gr-messinia-%03d-%s" % (number, slug(detail["name"])),
            "parent": PARENT,
            "kind": "monastery",
            "rank": "Monastery",
            "name": detail["name"],
            "local": detail["local"],
            "seat": detail["seat"],
            "country": "GR",
            "sources": sources,
        }
        for field in ("phones", "address"):
            if detail.get(field):
                item[field] = detail[field]
        if detail.get("phones"):
            item["contact_sources"] = [CHURCH_PROFILE]
            item["contact_checked"] = CHECKED
        rows.append(item)
    return rows


ROWS = build_rows()
ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {
    row["seat"]: row["seat"] for row in ROWS if row.get("seat")
}


EXPECTED_TOTAL = 233
EXPECTED_OWNER_COUNTS = {PARENT: 233}
EXPECTED_KINDS = {"monastery": 9, "parish": 224}
EXPECTED_RANKS = {
    "Metropolitan Cathedral": 1,
    "Monastery": 9,
    "Parish Church": 223,
}
EXPECTED_CONTACT_BODIES = 9
EXPECTED_PHONE_BODIES = 9
EXPECTED_PHONE_VALUES = 9
EXPECTED_EMAIL_BODIES = 1
EXPECTED_EMAIL_VALUES = 1
EXPECTED_SITE_BODIES = 1
EXPECTED_ADDRESS_BODIES = 2
EXISTING_PARENTS = {PARENT}
ALLOWED_HOSTS = {
    "ecclesiagreece.gr",
    "www.ecclesiagreece.gr",
    "ia37rg02wpsa01.blob.core.windows.net",
    "taxiarxeskalamata.gr",
    "www.taxiarxeskalamata.gr",
}
FORBIDDEN_PUNCTUATION = re.compile(
    r"[\u2013\u2014\u2015\u2018\u2019\u201c\u201d\ufffd]"
)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^\d{10}$")


def walk_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from walk_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from walk_strings(item)


def validate_url(value, label):
    parsed = urlparse(value)
    if parsed.scheme != "https" or parsed.netloc.casefold() not in ALLOWED_HOSTS:
        raise ValueError("%s has a non-competent URL: %s" % (label, value))


def clean(source):
    item = {
        key: value for key, value in source.items()
        if value not in (None, "", [])
    }
    item.setdefault("checked", CHECKED)
    sources = list(item.get("sources") or [])
    if not sources or len(sources) > 3:
        raise ValueError("%s must carry one to three sources" % item.get("id"))
    for source_url in sources:
        validate_url(source_url, item.get("id"))
    item["sources"] = sources
    item["cite"] = list(sources)
    contact_sources = list(item.get("contact_sources") or [])
    if contact_sources:
        for source_url in contact_sources:
            validate_url(source_url, item.get("id"))
            if source_url not in sources:
                raise ValueError("contact source is outside identity sources")
        if item.get("contact_checked") != CHECKED:
            raise ValueError("%s lacks a current contact check" % item.get("id"))
    if item.get("phones") or item.get("emails"):
        if not contact_sources:
            raise ValueError("%s lacks contact provenance" % item.get("id"))
    if item.get("site"):
        validate_url(item["site"], item.get("id"))
        if item["site"] not in sources:
            raise ValueError("%s site lacks source provenance" % item.get("id"))
    return item


def validate_public_collisions(rows):
    row_ids = {row["id"] for row in rows}
    public = json.loads(PUBLIC_DIRECTORY.read_text(encoding="utf-8"))
    root_rows = public.get("rows") or []
    root_ids = {row.get("id") for row in root_rows}
    if PARENT not in root_ids:
        raise ValueError("the Messinia parent is absent from the public directory")
    collisions = sorted(row_ids & root_ids)
    if collisions:
        raise ValueError("Messinia ids collide with public rows: %r" % collisions)
    expected_spec = {
        "url": "/data/directory/gr-messinia.v1.json",
        "count": len(rows),
        "country": "GR",
    }
    published_spec = (public.get("branches") or {}).get(PARENT)
    if published_spec is not None and published_spec != expected_spec:
        raise ValueError("the indexed Messinia branch differs from this module")
    branch_path = ROOT / "data" / "directory" / (PARENT + ".v1.json")
    if branch_path.exists():
        existing = json.loads(branch_path.read_text(encoding="utf-8"))
        expected = {
            "v": 1,
            "parent": PARENT,
            "rows": rows,
            "country": "GR",
        }
        if existing != expected:
            raise ValueError("the existing Messinia branch differs from this module")


def validate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if ledger.get("v") != 1 or ledger.get("countries") != ["GR"]:
        raise ValueError("Messinia candidate ledger metadata drifted")
    if ledger.get("checked") != CHECKED:
        raise ValueError("Messinia candidate ledger date drifted")
    expected_summary = {
        PARENT: 233,
        "total": 233,
        "recognized_parishes_2015": 213,
        "additional_enumerated_parishes_2018": 11,
        "current_parishes": 224,
        "printed_parish_total_2018": 223,
        "current_monasteries": 9,
        "contact_bodies": 9,
        "phone_bodies": 9,
        "public_phone_values": 9,
        "email_bodies": 1,
        "public_email_values": 1,
        "body_owned_sites": 1,
        "address_bodies": 2,
    }
    if ledger.get("published_summary") != expected_summary:
        raise ValueError("Messinia candidate ledger summary drifted")
    held_summary = ledger.get("held_summary") or {}
    if held_summary != {
            "candidate_records": 5,
            "exact_named_held_bodies": 10,
            "unbounded_candidate_groups": 3}:
        raise ValueError("Messinia held summary drifted")
    candidates = ledger.get("candidates")
    if not isinstance(candidates, list) or len(candidates) != 5:
        raise ValueError("Messinia candidate ledger must hold five records")
    if any(item.get("status") != "held" for item in candidates):
        raise ValueError("Messinia candidate records must remain held")
    if sum(item.get("held_count", 0) for item in candidates) != 10:
        raise ValueError("Messinia exact held body count drifted")
    if sum(bool(item.get("unbounded")) for item in candidates) != 3:
        raise ValueError("Messinia unbounded held group count drifted")
    for text in walk_strings(ledger):
        if FORBIDDEN_PUNCTUATION.search(text):
            raise ValueError("Messinia candidate ledger has forbidden punctuation")


def build():
    result = []
    ids = set()
    signatures = {}
    owner_counts = Counter()
    kind_counts = Counter()
    rank_counts = Counter()
    for source in ROWS:
        item = clean(source)
        row_id = item.get("id")
        parent = item.get("parent")
        if not row_id or row_id in ids:
            raise ValueError("duplicate or missing Messinia row id")
        if parent not in EXISTING_PARENTS:
            raise ValueError("%s has unknown parent %s" % (row_id, parent))
        if item.get("country") != "GR":
            raise ValueError("%s lacks the GR country code" % row_id)
        for field in ("kind", "rank", "name", "local", "seat"):
            if not item.get(field):
                raise ValueError("%s lacks %s" % (row_id, field))
        if not any("\u0370" <= char <= "\u03ff" for char in item["local"]):
            raise ValueError("%s lacks a Greek source name" % row_id)
        if any(FORBIDDEN_PUNCTUATION.search(text)
               for text in walk_strings(item)):
            raise ValueError("%s contains forbidden punctuation" % row_id)
        for email in item.get("emails") or []:
            if not EMAIL_RE.match(email):
                raise ValueError("%s carries an invalid email" % row_id)
        for phone in item.get("phones") or []:
            if not PHONE_RE.match(phone):
                raise ValueError("%s carries an invalid Greek phone" % row_id)
        signature = (parent, unicase(item["local"]), unicase(item["seat"]))
        if signature in signatures:
            raise ValueError("%s duplicates %s after normalization" % (
                row_id, signatures[signature]))
        signatures[signature] = row_id
        ids.add(row_id)
        owner_counts[parent] += 1
        kind_counts[item["kind"]] += 1
        rank_counts[item["rank"]] += 1
        result.append(item)
    if len(result) != EXPECTED_TOTAL:
        raise ValueError("expected %d bodies, found %d" % (
            EXPECTED_TOTAL, len(result)))
    if set(ENGLISH_NAMES) != ids or len(ENGLISH_NAMES) != EXPECTED_TOTAL:
        raise ValueError("Messinia English name coverage drifted")
    if set(ENGLISH_SEATS) != {
            item["seat"] for item in result if item.get("seat")}:
        raise ValueError("Messinia English seat coverage drifted")
    if dict(sorted(owner_counts.items())) != EXPECTED_OWNER_COUNTS:
        raise ValueError("Messinia parent totals drifted")
    if dict(sorted(kind_counts.items())) != EXPECTED_KINDS:
        raise ValueError("Messinia kind totals drifted")
    if dict(sorted(rank_counts.items())) != EXPECTED_RANKS:
        raise ValueError("Messinia rank totals drifted: %r" %
                         dict(sorted(rank_counts.items())))
    coverage = (
        sum(bool(item.get("phones") or item.get("emails") or item.get("site"))
            for item in result),
        sum(bool(item.get("phones")) for item in result),
        sum(len(item.get("phones") or []) for item in result),
        sum(bool(item.get("emails")) for item in result),
        sum(len(item.get("emails") or []) for item in result),
        sum(bool(item.get("site")) for item in result),
        sum(bool(item.get("address")) for item in result),
    )
    expected_coverage = (
        EXPECTED_CONTACT_BODIES, EXPECTED_PHONE_BODIES,
        EXPECTED_PHONE_VALUES, EXPECTED_EMAIL_BODIES,
        EXPECTED_EMAIL_VALUES, EXPECTED_SITE_BODIES,
        EXPECTED_ADDRESS_BODIES,
    )
    if coverage != expected_coverage:
        raise ValueError("Messinia contact coverage drifted: %r" % (coverage,))
    validate_public_collisions(result)
    validate_ledger()
    return {
        PARENT: {
            "v": 1,
            "parent": PARENT,
            "country": "GR",
            "rows": result,
        }
    }


def normalize_source_text(value):
    value = html.unescape(re.sub(r"<[^>]+>", " ", value))
    value = value.replace("\u00a0", " ")
    value = unicodedata.normalize("NFD", value)
    value = "".join(
        char for char in value if unicodedata.category(char) != "Mn"
    )
    return re.sub(r"\s+", " ", value).strip().casefold()


def fetch_source(url):
    request = Request(url, headers={
        "User-Agent": "Mozilla/5.0 Plithos directory source audit",
        "Connection": "close",
    })
    with urlopen(request, timeout=60) as response:
        if response.status >= 400:
            raise ValueError("%s returned HTTP %s" % (url, response.status))
        return (
            response.headers.get("Content-Type", "").lower(),
            response.read(),
        )


def assert_html_markers(url, markers, label):
    content_type, payload = fetch_source(url)
    if "html" not in content_type:
        raise ValueError("%s returned a non-HTML response" % label)
    text = normalize_source_text(payload.decode("utf-8", "replace"))
    for marker in markers:
        if normalize_source_text(marker) not in text:
            raise ValueError("%s source marker drifted: %s" % (label, marker))


def assert_pdf_hash(url, expected_hash, label):
    content_type, payload = fetch_source(url)
    accepted_types = ("application/pdf", "application/octet-stream")
    if (not any(kind in content_type for kind in accepted_types)
            or not payload.startswith(b"%PDF")):
        raise ValueError("%s is not a valid PDF" % label)
    if hashlib.sha256(payload).hexdigest() != expected_hash:
        raise ValueError("%s content drifted" % label)


def check_live_sources():
    assert_pdf_hash(
        LEGAL_ROSTER_2015, LEGAL_ROSTER_2015_SHA256,
        "2015 parish and monastery recognition roster")
    assert_pdf_hash(
        CURRENT_PARISH_ROSTER, CURRENT_PARISH_ROSTER_SHA256,
        "2018 current parish roster")
    assert_html_markers(CHURCH_PROFILE, (
        "Ανδρική Μονή",
        "Κοιμήσεως Βουλκάνου",
        "Αγ. Κωνσταντίνου και Ελένης",
        "Κοιμήσεως Θεοτόκου, Δημιόβη",
        "Ζωοδόχου Πηγής Βελανιδιάς",
        "Κοιμήσεως και Ζωοδόχου Πηγής",
        "Γενεσίου Τιμ. Προδρόμου Γαρδικίου",
        "Κοιμήσεως Θεοτόκου Χρυσοκελλαριάς",
        "Προφήτου Ηλιού",
        "Ιερά Μονή Προφήτου Ιωήλ",
        "27240-42458", "27210-22856", "27210-23115",
        "27210-23150", "27210-32902", "27210-32786",
        "27210-52323",
    ), "current Church of Greece Messinia profile")
    assert_html_markers(CATHEDRAL_SOURCE, (
        "Μητροπολιτικό Ναό Υπαπαντής Καλαμάτας",
    ), "current cathedral source")
    assert_html_markers(TAXIARCHES_SITE, (
        "Ενοριακός Ιερός Ναός Παμμεγίστων Ταξιαρχών Καλαμάτας",
        "Ιερά Μητρόπολη Μεσσηνίας",
        "contact@taxiarxeskalamata.gr",
        "27210 80435",
        "Πλατεία Ταξιαρχών, Καλαμάτα",
    ), "Holy Archangels parish site")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    parser.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    payload = build()
    if args.check_live:
        check_live_sources()
    if args.dump:
        json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    elif args.check or args.check_live:
        rows = payload[PARENT]["rows"]
        print(
            "Messinia directory check passed: "
            "%d rows, %d contact bodies, %d held exact bodies" % (
                len(rows),
                sum(bool(row.get("phones") or row.get("emails")
                         or row.get("site")) for row in rows),
                10,
            )
        )
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
