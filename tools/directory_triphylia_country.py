#!/usr/bin/env python3
"""Validate the Triphylia and Olympia directory source module.

    python tools/directory_triphylia_country.py --check
    python tools/directory_triphylia_country.py --check-live
    python tools/directory_triphylia_country.py --dump

The 2019 Church of Greece regulation is the exhaustive authority for its 159
parishes and one shrine. The current Church of Greece metropolis page is the
bounded authority for six monasteries and four hesychasteria. Unnamed
auxiliary sites and historical-only monastery leads remain in the candidate
ledger.
"""

import argparse
from collections import Counter
import hashlib
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import urlparse
from urllib.request import Request, urlopen


CHECKED = "2026-11-28"
PARENT = "gr-triphylia"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = (
    ROOT / "tools" / "directory_candidates" / "triphylia_country.json"
)
REGULATION = (
    "https://ecclesiagreece.gr/greek/press/ekklisia/"
    "2019_avgoustos_septembrios.pdf"
)
READABLE_REGULATION = (
    "https://www.e-nomothesia.gr/kat-ekklesia-thriskeia/"
    "kanonismoi-ieras-sunodou/kanonismos-ieras-sunodou-ekklesias-"
    "1525-1241-2019.html"
)
RECOGNITION = (
    "https://ecclesiagreece.gr/greek/press/ekklisia/"
    "2015_avgoustos_septembrios.pdf"
)
CATHEDRAL = (
    "https://www.ecclesiagreece.gr/greek/press/ekklisia/material/"
    "1996_05_8.pdf"
)
CATHEDRAL_TEXT = (
    "https://r.jina.ai/http://www.ecclesiagreece.gr/greek/press/"
    "ekklisia/material/1996_05_8.pdf"
)
CHURCH_OF_GREECE = (
    "https://www.ecclesiagreece.gr/ecclesiajoomla/index.php/el/"
    "metropoleis/triphylias-kai-olympias"
)
KATSIMIKADA_RULES = (
    "https://ecclesiagreece.gr/greek/press/ekklisia/2007_februarios.pdf"
)
SEPETOU_RULES = (
    "https://www.ecclesiagreece.gr/greek/press/ekklisia/material/"
    "praxeis_1992_11_17.pdf"
)
HISTORICAL_DISSOLUTIONS = (
    "https://www.ecclesiagreece.gr/greek/press/theologia/material/"
    "2015_3_13_GLIATAS.pdf"
)
HISTORICAL_MERGERS = (
    "https://www.ecclesiagreece.gr/greek/press/ekklisia/material/"
    "1928_09_35_36.pdf"
)
SECONDARY_STATISTICS = (
    "https://www.hellenicaworld.com/Greece/Religion/gr/"
    "IeraMitropolisTrifyliasKaiOlympias.html"
)
FORBIDDEN = "\u2013\u2014\u2018\u2019\u201c\u201d"
PDF_SHA256 = {
    REGULATION:
        "bf23ea36a72851153a51c080e59f778b0a445a65722565e38ec9c605ba3dab21",
    RECOGNITION:
        "4281ad8e90319fad19828839244946720d24566dc6a7b36734003643a133e3d0",
    CATHEDRAL:
        "a90ec2bedb4729a9c961d295e5581f4236f68a61a3ba109ea26fd30f9836a7b6",
    KATSIMIKADA_RULES:
        "289cdb449b8bbfd571d32f84775214d4b2f8d08729dcda23a1d11145a13b7957",
    SEPETOU_RULES:
        "e0df8df4a068b41ba1c91ad5fe054833994e26ba6739ea9fbe6b2c8eb44460b6",
}


# sequence | exact source locality | exact source dedication | source class
# The local forms retain the regulation's abbreviations. Only obvious OCR
# corruption in the readable transcription is reconciled against the official
# page images.
PARISH_DATA = r"""
001|Κυπαρισσία|Ἅγ. Ἀθανάσιος|cathedral
002|Κυπαρισσία|Εὐαγγ. τῆς Θεοτόκου|parish
003|Κυπαρισσία|Εἰσόδ. τῆς Θεοτόκου|parish
004|Κυπαρισσία|Ἅγ. Τριάς|parish
005|Ἀρμένιοι|Ἅγ. Πάντες|parish
006|Βρύσες|Κοίμ. τῆς Θεοτόκου|parish
007|Μεμί|Ἅγ. Γεράσιμος|parish
008|Μουργιατάδα|Ζωοδ. Πηγή|parish
009|Μύρου|Προφήτης Ἠλίας|parish
010|Ξηρόκαμπος|Ἅγ. Κων/νος καί Ἑλένη|parish
011|Ράχες|Ἅγ. Γεώργιος|parish
012|Περδικονέριον|Ἅγ. Ἰ. Θεολόγος|parish
013|Σπηλιά|Κοίμ. τῆς Θεοτόκου|parish
014|Στασιό|Παμμ. Ταξιάρχαι|parish
015|Τερψιθέα|Ἀνάληψις τοῦ Κυρίου|parish
016|Φαρακλάδα|Εἰσόδ. τῆς Θεοτόκου|parish
017|Φιλιατρά|Τίμ. Πρόδρομος|parish
018|Φιλιατρά|Ἅγ. Ἀθανάσιος|parish
019|Φιλιατρά|Ἅγ. Νικόλαος|parish
020|Φιλιατρά|Εἰσόδ. τῆς Θεοτόκου|parish
021|Ἐξοχικόν|Ἅγ. Ἰωάννης|parish
022|Πλάτη|Γεν. τῆς Θεοτόκου|parish
023|Χαλαζώνιον|Ἅγ. Γεώργιος|parish
024|Χριστιάνοι|Μετ. τοῦ Σωτῆρος|parish
025|Γαργαλιάνοι|Ἅγιοι Πάντες|parish
026|Γαργαλιάνοι|Ἅγιος Σπυρίδων|parish
027|Γαργαλιάνοι|Γεν. τῆς Θεοτόκου|parish
028|Ἀμπελόφυτον|Ἅγ. Τριάς|parish
029|Βάλτα|Ἅγ. Παντελεήμων|parish
030|Λεύκη|Ἅγ. Κων/νος καί Ἑλένη|parish
031|Μάραθος|Μετ. τοῦ Σωτῆρος|parish
032|Μεταξάδα|Ἅγ. Ἀθανάσιος|parish
033|Μουζάκιον|Ἅγ. Τριάς|parish
034|Παιδεμένον|Ἅγ. Παρασκευή|parish
035|Πύργος|Γεν. τῆς Θεοτόκου|parish
036|Φλόκα|Ἅγ. Νεομ. Δημήτριος|parish
037|Χώρα|Ἅγ. Γεώργιος|parish
038|Χώρα|Ἅγ. Ἀπόστολοι|parish
039|Χώρα|Ἅγ. Νικόλαος|parish
040|Ἀγαλιανή|Προφήτης Ἠλίας|parish
041|Αὐλώνα|Ἅγ. Γεώργιος|parish
042|Βανάδα|Ἅγ. Τριάς|parish
043|Ἐλαία|Μετ. τοῦ Σωτῆρος|parish
044|Κάκκαβα|Ἀνάληψις τοῦ Κυρίου|parish
045|Καλογερέσιον|Κοίμ. τῆς Θεοτόκου|parish
046|Καλονερόν|Ἅγ. Γεώργιος|parish
047|Καρυαί|Ἅγ. Γεώργιος|parish
048|Λυκουδέσιον|Ἅγ. Νικόλαος|parish
049|Πλατάνια|Τίμ. Πρόδρομος|parish
050|Πρόδρομος|Τίμ. Πρόδρομος|parish
051|Ραυτόπουλον|Ἅγ. Νικόλαος|parish
052|Ροδιά|Ἅγ. Γεώργιος|parish
053|Σελλά|Ἅγ. Τριάς|parish
054|Σιδηρόκαστρον|Ἅγ. Νικόλαος|parish
055|Τρυπήλα|Ἅγ. Ἰ. Θεολόγος|parish
056|Κοπανάκιον|Ἅγ. Γεώργιος|parish
057|Κοπανάκιον|Τίμ. Πρόδρομος|parish
058|Ἅγ. Γεώργιος|Ἅγ. Γεώργιος|parish
059|Ἀετός|Ἅγ. Δημήτριος|parish
060|Ἀγριλιά|Ἅγ. Νικόλαος|parish
061|Ἀμφιθέα|Ἅγ. Βασίλειος|parish
062|Ἄνω Δώριον|Ἅγ. Τριάς|parish
063|Ἀρτίκιον|Ἅγ. Δημήτριος|parish
064|Βασιλικόν|Ἅγ. Τριάς|parish
065|Γλυκορρίζιον|Κοίμ. τῆς Θεοτόκου|parish
066|Δώριον|Ἅγ. Κων/νος καί Ἑλένη|parish
067|Καμάριον|Κοίμ. τῆς Θεοτόκου|parish
068|Κεφαλόβρυσις|Ἅγ. Νικόλαος|parish
069|Κόκλα|Ἅγ. Κων/νος καί Ἑλένη|parish
070|Κρυονέριον|Ἅγ. Γεώργιος|parish
071|Κούβελα|Ἅγ. Τριάς|parish
072|Μάλθη|Ἅγ. Γεώργιος|parish
073|Μοναστήριον|Ἅγ. Ἀπόστολοι|parish
074|Πολυθέα|Γεν. τῆς Θεοτόκου|parish
075|Ριζοχώριον|Ἅγ. Τριάς|parish
076|Σύρριζον|Κοίμ. τῆς Θεοτόκου|parish
077|Σιτοχώριον|Κοίμ. τῆς Θεοτόκου|parish
078|Χαλκιά|Κοίμ. τῆς Θεοτόκου|parish
079|Χρυσοχώριον|Ἅγ. Δημήτριος|parish
080|Ψάρι|Ἅγ. Τριάς|parish
081|Ἅγ. Σώστης|Ἅγ. Πέτρος|parish
082|Ἀμπελιώνα|Ἅγ. Νικόλαος|parish
083|Κακαλέτριον|Ἅγ. Βαρβάρα|parish
084|Νέδα|Ἅγ. Νικόλαος|parish
085|Πέτρα|Μετ. τοῦ Σωτῆρος|parish
086|Σκληρόν|Ἅγ. Γεώργιος|parish
087|Στάσιμον|Κοίμ. τῆς Θεοτόκου|parish
088|Ζαχάρω|Ἅγ. Σπυρίδων|parish
089|Ἅγ. Ἠλίας|Προφ. Ἠλίας|parish
090|Ἀνήλιον|Ἅγ. Ἰ. Χρυσόστομος|parish
091|Ἀρήνη|Ἅγ. Ἀθανάσιος|parish
092|Γιαννιτσοχώριον|Ἅγ. Γεώργιος|parish
093|Θολόν|Ἅγ. Δημήτριος|parish
094|Κακόβατος|Ἅγ. Θεόδωρος|parish
095|Καλίδονα|Ἅγ. Γεώργιος|parish
096|Κουμουθέκρα|Γεν. τῆς Θεοτόκου|parish
097|Μάκιστος|Τίμ. Πρόδρομος|parish
098|Μηλέα|Ἅγ. Γεώργιος|parish
099|Μίνθη|Ἅγ. Νικόλαος|parish
100|Νεοχώριον|Ἅγ. Παύλος|parish
101|Ξηροχώριον|Ἅγ. Ἰωάννης|parish
102|Νεοχώριον - Ξηροχωρίου|Ἅγ. Κων/νος καί Ἑλένη|parish
103|Πρασιδάκιον|Ἅγ. Νικόλαος|parish
104|Ροδινά|Ἅγ. Γεώργιος|parish
105|Σμέρνα|Ἅγ. Γεώργιος|parish
106|Σχίνοι|Τίμ. Πρόδρομος|parish
107|Χρυσοχώριον|Ἅγ. Γεώργιος|parish
108|Κρέστενα|Ἅγ. Γεώργιος|parish
109|Κρέστενα|Κοίμ. τῆς Θεοτόκου|parish
110|Ἀγρίδιον|Εἰσόδ. τῆς Θεοτόκου|parish
111|Ἀλφειούσα|Παμμ. Ταξιάρχαι|parish
112|Ἀνεμοχώριον|Ἅγ. Γεώργιος|parish
113|Ἄνω Σαμικόν|Ἅγ. Κων/νος καί Ἑλένη|parish
114|Βρίνα|Ἅγ. Ἰ. Θεολόγος|parish
115|Γρύλλος|Ἅγ. Γεώργιος|parish
116|Γραίκα|Ἅγ. Παρασκευή|parish
117|Διάσελλα|Ἅγ. Γεώργιος|parish
118|Ἐπιτάλιον|Ἅγ. Νικόλαος|parish
119|Ἐπιτάλιον|Ἅγ. Χαράλαμπος|parish
120|Κάτω Σαμικόν|Ἅγ. Βαρβάρα|parish
121|Καλλίκωμον|Ἅγ. Ἀνάργυροι|parish
122|Καλυβάκια|Κοίμ. τῆς Θεοτόκου|parish
123|Κρουνοί|Ἅγ. Παντελεήμων|parish
124|Μακρύσια|Εἰσόδ. τῆς Θεοτόκου|parish
125|Νέα Σκυλουντία|Ἅγ. Τριάς|parish
126|Πλατιάνα|Κοίμ. τῆς Θεοτόκου|parish
127|Πλουτοχώριον|Ἅγ. Δημήτριος|parish
128|Ράχες Ὀλυμπίας|Ἅγ. Ἀπόστολοι|parish
129|Σκυλουντία|Ἅγ. Γεώργιος|parish
130|Φρίξα|Ἅγ. Γεώργιος|parish
131|Τρυπητή|Ἅγ. Γεώργιος|parish
132|Ἀνδρίτσαινα|Ἅγ. Νικόλαος|parish
133|Ἀλιφείρα|Ἅγ. Δημήτριος|parish
134|Ἀμυγδαλιές|Τίμ. Πρόδρομος|parish
135|Βρεστόν|Τίμ. Πρόδρομος|parish
136|Δαφνούλα|Ἅγ. Γεώργιος|parish
137|Δραγώγιον|Ἅγ. Δημήτριος|parish
138|Ἐπανοχώριον|Ἅγ. Γεώργιος|parish
139|Θεισόα|Εἰσόδ. τῆς Θεοτόκου|parish
140|Καλλιθέα|Κοίμ. τῆς Θεοτόκου|parish
141|Κράνα|Ἅγ. Νικόλαος|parish
142|Κουφόπουλον|Γεν. τῆς Θεοτόκου|parish
143|Μάτεσι|Κοίμ. τῆς Θεοτόκου|parish
144|Μαχαλάς|Ἅγ. Γεώργιος|parish
145|Μυρώνεια|Ἅγ. Νικόλαος|parish
146|Ράφτη|Ἅγ. Ἰωάννης|parish
147|Ρόβια|Γεν. τῆς Θεοτόκου|parish
148|Σέκουλα|Κοίμ. τῆς Θεοτόκου|parish
149|Φανάριον|Γεν. τῆς Θεοτόκου|parish
150|Ἄνω Φιγαλία|Κοίμ. τῆς Θεοτόκου|parish
151|Νέα Φιγαλία|Ἅγ. Νικόλαος|parish
152|Κρυονέριον|Τίμ. Πρόδρομος|parish
153|Λέπρεον|Ἅγ. Γεώργιος|parish
154|Λυνίσταινα|Κοίμ. τῆς Θεοτόκου|parish
155|Περιβόλια|Ἅγ. Δημήτριος|parish
156|Πετράλωνα|Γεν. τῆς Θεοτόκου|parish
157|Ταξιάρχαι|Κοίμ. τῆς Θεοτόκου|parish
158|Στάσιμον|Κοίμ. τῆς Θεοτόκου|parish
159|Φασκομηλιά|Κοίμ. τῆς Θεοτόκου|parish
160|Ἀγρίλι|Ἱερόν Προσκύνημα Κοιμήσεως τῆς Θεοτόκου|shrine
"""


DEDICATIONS = {
    "Γεν. τῆς Θεοτόκου": "Nativity of the Theotokos",
    "Εἰσόδ. τῆς Θεοτόκου": "Entry of the Theotokos into the Temple",
    "Εὐαγγ. τῆς Θεοτόκου": "Annunciation of the Theotokos",
    "Ζωοδ. Πηγή": "Life-Giving Spring",
    "Κοίμ. τῆς Θεοτόκου": "Dormition of the Theotokos",
    "Μετ. τοῦ Σωτῆρος": "Transfiguration of the Savior",
    "Παμμ. Ταξιάρχαι": "Holy Archangels",
    "Προφ. Ἠλίας": "Prophet Elias",
    "Προφήτης Ἠλίας": "Prophet Elias",
    "Τίμ. Πρόδρομος": "Holy Forerunner",
    "Ἀνάληψις τοῦ Κυρίου": "Ascension of the Lord",
    "Ἅγ. Βαρβάρα": "Saint Barbara",
    "Ἅγ. Βασίλειος": "Saint Basil",
    "Ἅγ. Γεράσιμος": "Saint Gerasimos",
    "Ἅγ. Γεώργιος": "Saint George",
    "Ἅγ. Δημήτριος": "Saint Demetrios",
    "Ἅγ. Θεόδωρος": "Saint Theodore",
    "Ἅγ. Κων/νος καί Ἑλένη": "Saints Constantine and Helen",
    "Ἅγ. Νεομ. Δημήτριος": "Neomartyr Saint Demetrios",
    "Ἅγ. Νικόλαος": "Saint Nicholas",
    "Ἅγ. Παντελεήμων": "Saint Panteleimon",
    "Ἅγ. Παρασκευή": "Saint Paraskevi",
    "Ἅγ. Παύλος": "Saint Paul",
    "Ἅγ. Πάντες": "All Saints",
    "Ἅγ. Πέτρος": "Saint Peter",
    "Ἅγ. Σπυρίδων": "Saint Spyridon",
    "Ἅγ. Τριάς": "Holy Trinity",
    "Ἅγ. Χαράλαμπος": "Saint Charalambos",
    "Ἅγ. Ἀθανάσιος": "Saint Athanasius",
    "Ἅγ. Ἀνάργυροι": "Holy Unmercenaries",
    "Ἅγ. Ἀπόστολοι": "Holy Apostles",
    "Ἅγ. Ἰ. Θεολόγος": "Saint John the Theologian",
    "Ἅγ. Ἰ. Χρυσόστομος": "Saint John Chrysostom",
    "Ἅγ. Ἰωάννης": "Saint John",
    "Ἅγιοι Πάντες": "All Saints",
    "Ἅγιος Σπυρίδων": "Saint Spyridon",
    "Ἱερόν Προσκύνημα Κοιμήσεως τῆς Θεοτόκου":
        "Dormition of the Theotokos",
}


SEAT_OVERRIDES = {
    "Κυπαρισσία": "Kyparissia",
    "Περδικονέριον": "Perdikoneri",
    "Χριστιάνοι": "Christianoi",
    "Γαργαλιάνοι": "Gargalianoi",
    "Ἀμπελόφυτον": "Ampelofyto",
    "Καλονερόν": "Kalo Nero",
    "Σιδηρόκαστρον": "Sidirokastro",
    "Κοπανάκιον": "Kopanaki",
    "Ἅγ. Γεώργιος": "Agios Georgios",
    "Ἄνω Δώριον": "Ano Dorio",
    "Γλυκορρίζιον": "Glykorrizi",
    "Κεφαλόβρυσις": "Kefalovrysi",
    "Μοναστήριον": "Monastiri",
    "Ἅγ. Σώστης": "Agios Sostis",
    "Ζαχάρω": "Zacharo",
    "Ἅγ. Ἠλίας": "Agios Ilias",
    "Γιαννιτσοχώριον": "Giannitsochori",
    "Νεοχώριον - Ξηροχωρίου": "Neochori-Xirochoriou",
    "Κρέστενα": "Krestena",
    "Ἐπιτάλιον": "Epitalio",
    "Ράχες Ὀλυμπίας": "Raches, Olympia",
    "Ἀνδρίτσαινα": "Andritsaina",
    "Ἄνω Φιγαλία": "Ano Figalia",
    "Νέα Φιγαλία": "Nea Figalia",
}


def transliterate(value):
    if value in SEAT_OVERRIDES:
        return SEAT_OVERRIDES[value]
    text = "".join(
        character for character in unicodedata.normalize("NFD", value)
        if unicodedata.category(character) != "Mn"
    ).lower()
    for source, replacement in (
            ("αυ", "av"), ("ευ", "ev"), ("ου", "ou"),
            ("αι", "ai"), ("ει", "ei"), ("οι", "oi"),
            ("γγ", "ng"), ("γκ", "gk"),
            ("τσ", "ts"), ("τζ", "tz")):
        text = text.replace(source, replacement)
    letters = {
        "α": "a", "β": "v", "γ": "g", "δ": "d", "ε": "e",
        "ζ": "z", "η": "i", "θ": "th", "ι": "i", "κ": "k",
        "λ": "l", "μ": "m", "ν": "n", "ξ": "x", "ο": "o",
        "π": "p", "ρ": "r", "σ": "s", "ς": "s", "τ": "t",
        "υ": "y", "φ": "f", "χ": "ch", "ψ": "ps", "ω": "o",
    }
    text = "".join(letters.get(character, character) for character in text)
    return " ".join(word[:1].upper() + word[1:] for word in text.split())


def parish_row(line):
    sequence, local_seat, local_dedication, source_class = line.split("|", 3)
    seat = transliterate(local_seat)
    dedication = DEDICATIONS[local_dedication]
    if source_class == "cathedral":
        rank = "Metropolitan Cathedral"
        local_rank = "Ἱερός Μητροπολιτικός Ναός"
        name = "%s Metropolitan Cathedral, %s" % (dedication, seat)
        sources = [REGULATION, RECOGNITION, CATHEDRAL]
    elif source_class == "shrine":
        rank = "Shrine"
        local_rank = ""
        name = "%s Shrine, %s" % (dedication, seat)
        sources = [REGULATION]
    else:
        rank = "Parish Church"
        local_rank = "Ἱερός Ενοριακός Ναός"
        name = "%s Parish Church in %s" % (dedication, seat)
        sources = [REGULATION, RECOGNITION]
    local = local_dedication
    if local_rank:
        local = "%s %s %s" % (local_rank, local_dedication, local_seat)
    else:
        local = "%s %s" % (local_dedication, local_seat)
    return {
        "id": "gr-triphylia-regulation-" + sequence,
        "parent": PARENT,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "GR",
        "dedication": dedication,
        "address": [local_seat],
        "sources": sources,
        "cite": list(sources),
        "checked": CHECKED,
    }


ROWS = [parish_row(line) for line in PARISH_DATA.strip().splitlines()]


def body(row_id, rank, local, name, seat, dedication, phones, sources,
         local_address):
    row = {
        "id": row_id,
        "parent": PARENT,
        "kind": "monastery",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "GR",
        "dedication": dedication,
        "address": [local_address],
        "phones": list(phones),
        "sources": list(sources),
        "cite": list(sources),
        "checked": CHECKED,
        "contact_sources": [CHURCH_OF_GREECE],
        "contact_checked": CHECKED,
    }
    return row


ROWS.extend([
    body(
        "gr-triphylia-katsimikada-nativity-monastery", "Monastery",
        "Ἱερά Ἀνδρώα Μονή Γενεσίου τῆς Θεοτόκου Κατσιμικάδας",
        "Nativity of the Theotokos Katsimikada Monastery", "Katsimikada",
        "Nativity of the Theotokos", ["2761022568"],
        [CHURCH_OF_GREECE, KATSIMIKADA_RULES], "Κατσιμικάδα"),
    body(
        "gr-triphylia-proti-dormition-monastery", "Monastery",
        "Ἱερά Ἀνδρώα Μονή Κοιμήσεως τῆς Θεοτόκου Νήσου Πρώτης",
        "Dormition of the Theotokos Monastery, Proti Island",
        "Proti Island", "Dormition of the Theotokos", ["2763061346"],
        [CHURCH_OF_GREECE], "Νῆσος Πρώτη"),
    body(
        "gr-triphylia-pyrgos-forerunner-monastery", "Monastery",
        "Ἱερά Γυναικεία Μονή Γενεσίου Τιμίου Προδρόμου Πύργου Τριφυλίας",
        "Nativity of the Holy Forerunner Monastery, Pyrgos",
        "Pyrgos, Triphylia", "Nativity of the Holy Forerunner",
        ["2763041230"], [CHURCH_OF_GREECE], "Πύργος Τριφυλίας"),
    body(
        "gr-triphylia-epitalio-life-giving-spring-monastery", "Monastery",
        "Ἱερά Γυναικεία Μονή Ζωοδόχου Πηγῆς Ἐπιταλίου Ὀλυμπίας",
        "Life-Giving Spring Monastery, Epitalio", "Epitalio, Olympia",
        "Life-Giving Spring", ["2621071218"], [CHURCH_OF_GREECE],
        "Ἐπιτάλιο Ὀλυμπίας"),
    body(
        "gr-triphylia-makrysia-prophet-elias-monastery", "Monastery",
        "Ἱερά Γυναικεία Μονή Προφήτου Ἠλιοῦ Μακρυσίων Ὀλυμπίας",
        "Prophet Elias Monastery, Makrysia", "Makrysia, Olympia",
        "Prophet Elias", ["2625022380"], [CHURCH_OF_GREECE],
        "Μακρύσια Ὀλυμπίας"),
    body(
        "gr-triphylia-sepetou-dormition-monastery", "Monastery",
        "Ἱερά Γυναικεία Μονή Κοιμήσεως τῆς Θεοτόκου Σεπετοῦ",
        "Dormition of the Theotokos Sepetou Monastery",
        "Amygdalies, Olympia", "Dormition of the Theotokos",
        ["2626041205"], [CHURCH_OF_GREECE, SEPETOU_RULES],
        "Ἀμυγδαλιές Ὀλυμπίας"),
    body(
        "gr-triphylia-krestena-forerunner-hesychasterion",
        "Hesychasterion",
        "Ἱερό Ἀνδρώο Ἡσυχαστήριο Γενεσίου Τιμίου Προδρόμου Κρεστένων",
        "Nativity of the Holy Forerunner Hesychasterion, Krestena",
        "Krestena", "Nativity of the Holy Forerunner", ["2625023431"],
        [CHURCH_OF_GREECE], "Κρέστενα"),
    body(
        "gr-triphylia-holy-trinity-olympia-hesychasterion",
        "Hesychasterion", "Ἱερό Γυναικεῖο Ἡσυχαστήριο Ἁγίας Τριάδος Ὀλυμπίας",
        "Holy Trinity Hesychasterion, Olympia", "Olympia", "Holy Trinity",
        ["2625022395"], [CHURCH_OF_GREECE], "Ὀλυμπία"),
    body(
        "gr-triphylia-varypompi-transfiguration-hesychasterion",
        "Hesychasterion",
        "Ἱερό Γυναικεῖο Ἡσυχαστήριο Μεταμορφώσεως τοῦ Σωτῆρος Βαρυπόμπης Τριφυλίας",
        "Transfiguration of the Savior Hesychasterion, Varypompi",
        "Varypompi, Triphylia", "Transfiguration of the Savior",
        ["2765041370"], [CHURCH_OF_GREECE], "Βαρυπόμπη Τριφυλίας"),
    body(
        "gr-triphylia-makrysia-paraskevi-hesychasterion",
        "Hesychasterion",
        "Ἱερό Γυναικεῖο Ἡσυχαστήριο Ἁγίας Παρασκευῆς Μακρυσίων Ὀλυμπίας",
        "Saint Paraskevi Hesychasterion, Makrysia", "Makrysia, Olympia",
        "Saint Paraskevi", ["2625023089"], [CHURCH_OF_GREECE],
        "Μακρύσια Ὀλυμπίας"),
])


ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}

EXPECTED_TOTAL = 170
EXPECTED_KINDS = {"monastery": 10, "parish": 160}
EXPECTED_RANKS = {
    "Hesychasterion": 4,
    "Metropolitan Cathedral": 1,
    "Monastery": 6,
    "Parish Church": 158,
    "Shrine": 1,
}
EXPECTED_CONTACT_BODIES = 10
EXPECTED_PHONE_BODIES = 10
EXPECTED_PHONE_VALUES = 10
EXPECTED_EMAIL_BODIES = 0
EXPECTED_EMAIL_VALUES = 0
EXPECTED_SITE_BODIES = 0
EXPECTED_ADDRESS_BODIES = 170
SOURCE_SIGNATURE_EXCEPTIONS = {
    frozenset((
        "gr-triphylia-regulation-087",
        "gr-triphylia-regulation-158",
    )),
}


def summary():
    return {
        PARENT: len(ROWS),
        "total": len(ROWS),
        "official_regulation_rows": 160,
        "official_parishes": 159,
        "official_shrines": 1,
        "current_monastic_bodies": 10,
        "contact_bodies": sum(bool(
            row.get("phones") or row.get("emails") or row.get("site")
        ) for row in ROWS),
        "phone_bodies": sum(bool(row.get("phones")) for row in ROWS),
        "phone_values": sum(len(row.get("phones", [])) for row in ROWS),
        "email_bodies": sum(bool(row.get("emails")) for row in ROWS),
        "email_values": sum(len(row.get("emails", [])) for row in ROWS),
        "body_owned_sites": sum(bool(row.get("site")) for row in ROWS),
        "address_bodies": sum(bool(row.get("address")) for row in ROWS),
        "kind_counts": dict(sorted(Counter(
            row["kind"] for row in ROWS).items())),
        "rank_counts": dict(sorted(Counter(
            row["rank"] for row in ROWS).items())),
    }


def validate_ledger():
    data = json.loads(LEDGER.read_text(encoding="utf-8"))
    if (data.get("v") != 1 or data.get("parent") != PARENT or
            data.get("country") != "GR" or
            data.get("checked") != CHECKED or
            data.get("published_summary") != summary()):
        raise ValueError("Triphylia candidate ledger header or summary drifted")
    for key in ("candidates", "source_reconciliations", "exclusions"):
        if not isinstance(data.get(key), list) or not data[key]:
            raise ValueError("Triphylia candidate ledger lacks %s" % key)
    candidate_ids = set()
    for candidate in data["candidates"]:
        candidate_id = candidate.get("candidate_id")
        if not candidate_id or candidate_id in candidate_ids:
            raise ValueError("Triphylia candidate id drifted")
        candidate_ids.add(candidate_id)
        if (candidate.get("parent") != PARENT or
                candidate.get("country") != "GR" or
                candidate.get("status") not in ("held", "excluded") or
                not candidate.get("reason") or not candidate.get("sources")):
            raise ValueError("Triphylia candidate record drifted: %s" %
                             candidate_id)
    if any(character in json.dumps(data, ensure_ascii=False)
           for character in FORBIDDEN):
        raise ValueError("Triphylia candidate ledger has forbidden punctuation")


def build():
    ids = set()
    signatures = {}
    signature_exceptions = set()
    allowed_hosts = {
        "ecclesiagreece.gr", "www.ecclesiagreece.gr",
        "www.e-nomothesia.gr",
    }
    for row in ROWS:
        row_id = row["id"]
        if row_id in ids or not row_id.startswith("gr-triphylia-"):
            raise ValueError("duplicate or invalid Triphylia id: %s" % row_id)
        if row["parent"] != PARENT or row["country"] != "GR":
            raise ValueError("%s carries the wrong parent or country" % row_id)
        if row["kind"] not in ("parish", "monastery"):
            raise ValueError("%s carries an unsupported kind" % row_id)
        for field in (
                "name", "local", "seat", "rank", "address", "sources",
                "cite"):
            if not row.get(field):
                raise ValueError("%s lacks %s" % (row_id, field))
        if row["cite"] != row["sources"] or row["checked"] != CHECKED:
            raise ValueError("%s provenance drifted" % row_id)
        for source in row["sources"]:
            parsed = urlparse(source)
            if parsed.scheme != "https" or parsed.netloc not in allowed_hosts:
                raise ValueError("%s carries an unapproved source" % row_id)
        for phone in row.get("phones", []):
            if not re.fullmatch(r"[0-9]{10}", phone):
                raise ValueError("%s carries malformed phone %s" %
                                 (row_id, phone))
        for email in row.get("emails", []):
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                raise ValueError("%s carries malformed email %s" %
                                 (row_id, email))
        has_contact = bool(row.get("phones") or row.get("emails"))
        if has_contact:
            if (not row.get("contact_sources") or
                    row.get("contact_checked") != CHECKED or
                    not set(row["contact_sources"]).issubset(row["sources"])):
                raise ValueError("%s has unbounded contact data" % row_id)
        elif row.get("contact_sources") or row.get("contact_checked"):
            raise ValueError("%s has contact metadata without a contact" % row_id)
        if any(character in json.dumps(row, ensure_ascii=False)
               for character in FORBIDDEN):
            raise ValueError("%s contains forbidden punctuation" % row_id)
        signature = (row["local"].casefold(), row["seat"].casefold(),
                     row["rank"])
        prior = signatures.get(signature)
        if prior:
            pair = frozenset((prior, row_id))
            if pair not in SOURCE_SIGNATURE_EXCEPTIONS:
                raise ValueError("duplicate Triphylia signature: %s" % row_id)
            signature_exceptions.add(pair)
        else:
            signatures[signature] = row_id
        ids.add(row_id)
    if signature_exceptions != SOURCE_SIGNATURE_EXCEPTIONS:
        raise ValueError("Triphylia source signature exception drifted")
    if len(ROWS) != EXPECTED_TOTAL or len(ids) != EXPECTED_TOTAL:
        raise ValueError("Triphylia row total drifted")
    if Counter(row["kind"] for row in ROWS) != EXPECTED_KINDS:
        raise ValueError("Triphylia kind totals drifted")
    if Counter(row["rank"] for row in ROWS) != EXPECTED_RANKS:
        raise ValueError("Triphylia rank totals drifted")
    coverage = (
        sum(bool(row.get("phones") or row.get("emails") or row.get("site"))
            for row in ROWS),
        sum(bool(row.get("phones")) for row in ROWS),
        sum(len(row.get("phones", [])) for row in ROWS),
        sum(bool(row.get("emails")) for row in ROWS),
        sum(len(row.get("emails", [])) for row in ROWS),
        sum(bool(row.get("site")) for row in ROWS),
        sum(bool(row.get("address")) for row in ROWS),
    )
    expected_coverage = (
        EXPECTED_CONTACT_BODIES, EXPECTED_PHONE_BODIES,
        EXPECTED_PHONE_VALUES, EXPECTED_EMAIL_BODIES,
        EXPECTED_EMAIL_VALUES, EXPECTED_SITE_BODIES,
        EXPECTED_ADDRESS_BODIES,
    )
    if coverage != expected_coverage:
        raise ValueError("Triphylia contact coverage drifted: %r" % (coverage,))
    if set(ENGLISH_NAMES) != ids or len(ENGLISH_NAMES) != EXPECTED_TOTAL:
        raise ValueError("Triphylia English name coverage drifted")
    if set(ENGLISH_SEATS) != {row["seat"] for row in ROWS}:
        raise ValueError("Triphylia English seat coverage drifted")
    public = json.loads(
        (ROOT / "data" / "directory.v1.json").read_text(encoding="utf-8")
    )
    public_rows = public.get("rows", [])
    public_ids = {row.get("id") for row in public_rows}
    if PARENT not in public_ids:
        raise ValueError("Triphylia parent is absent from the public directory")
    collisions = sorted(ids & public_ids)
    if collisions:
        raise ValueError("Triphylia IDs collide with public rows: %s" %
                         ", ".join(collisions))
    validate_ledger()
    return {
        PARENT: {
            "v": 1,
            "parent": PARENT,
            "country": "GR",
            "rows": [dict(row) for row in ROWS],
        }
    }


class TableParser(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self)
        self.tables = []
        self.table = None
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.table = []
        elif tag == "tr" and self.table is not None:
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []
        elif tag == "br" and self.cell is not None:
            self.cell.append(" ")

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            value = unicodedata.normalize(
                "NFC", html.unescape("".join(self.cell)))
            self.row.append(re.sub(r"\s+", " ", value).strip())
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.table.append(self.row)
            self.row = None
        elif tag == "table" and self.table is not None:
            self.tables.append(self.table)
            self.table = None


def fetch_source(url):
    request = Request(url, headers={
        "User-Agent": "Mozilla/5.0 Plithos directory source audit",
        "Connection": "close",
    })
    with urlopen(request, timeout=90) as response:
        if response.status >= 400:
            raise ValueError("%s returned HTTP %s" % (url, response.status))
        return response.headers.get("Content-Type", "").lower(), response.read()


def visible_text(payload):
    value = payload.decode("utf-8", "replace")
    value = re.sub(r"<script[\s\S]*?</script>", " ", value,
                   flags=re.IGNORECASE)
    value = re.sub(r"<style[\s\S]*?</style>", " ", value,
                   flags=re.IGNORECASE)
    value = html.unescape(re.sub(r"<[^>]+>", " ", value))
    return re.sub(r"\s+", " ", value).strip()


def assert_pdf_hash(url, label):
    content_type, payload = fetch_source(url)
    if ("pdf" not in content_type or not payload.startswith(b"%PDF") or
            hashlib.sha256(payload).hexdigest() != PDF_SHA256[url]):
        raise ValueError(label + " PDF content drifted")
    return payload


def check_live_sources():
    assert_pdf_hash(REGULATION, "official 2019 regulation")
    assert_pdf_hash(RECOGNITION, "official 2015 recognition record")
    assert_pdf_hash(CATHEDRAL, "official 1996 Cathedral designation")
    assert_pdf_hash(KATSIMIKADA_RULES, "Katsimikada monastery rules")
    assert_pdf_hash(SEPETOU_RULES, "Sepetou monastery rules")
    content_type, payload = fetch_source(READABLE_REGULATION)
    if "html" not in content_type:
        raise ValueError("readable regulation returned a non-HTML response")
    parser = TableParser()
    parser.feed(payload.decode("utf-8", "replace"))
    tables = [table for table in parser.tables if len(table) >= 160]
    if len(tables) != 1:
        raise ValueError("regulation table count drifted")
    data_rows = tables[0][3:]
    logical_rows = [row for row in data_rows if len(row) in (5, 7)]
    shrines = [row for row in logical_rows if any(
        "Ιερόν Προσκύνημα" in cell for cell in row)]
    if len(logical_rows) != 160 or len(shrines) != 1:
        raise ValueError(
            "regulation expected 159 parishes and one shrine, found %d and %d" %
            (len(logical_rows) - len(shrines), len(shrines)))
    stasimon_rows = [row for row in logical_rows if (
        len(row) == 7 and row[0] == "Στάσιμον"
    )]
    if (len(stasimon_rows) != 2 or
            sorted(row[1] for row in stasimon_rows) != ["20", "50"]):
        raise ValueError("regulation Stasimon source collision drifted")
    text = visible_text(payload)
    for marker in (
            "1525/1241/2019", "Κυπαρισσία", "Φασκομηλιά",
            "Ιερόν Προσκύνημα Κοιμήσεως της Θεοτόκου"):
        if marker not in text:
            raise ValueError("regulation marker drifted: " + marker)
    content_type, payload = fetch_source(CHURCH_OF_GREECE)
    if "html" not in content_type:
        raise ValueError("Church of Greece page returned a non-HTML response")
    text = visible_text(payload)
    monastic_markers = (
        "Γενεσίον Θεοτόκου Κατσιμικάδας", "27610-22568",
        "Κοιμήσεως Θεοτόκου Νήσου Πρώτης", "27630-61346",
        "Γενέσιον Τ. Προδρόμου Πύργου Τριφυλίας", "27630-41230",
        "Ζωοδόχου Πηγής, Επιτάλιο Ολυμπίας", "26210-71218",
        "Προφήτου Ηλιού Μακρύσια Ολυμπίας", "26250-22380",
        "Κοιμήσεως Θεοτόκου Σεπετού", "26260-41205",
        "Γενεσίου Προδρόμου Κρεστένων", "26250-23431",
        "Αγ. Τριάδος Ολυμπίας", "26250-22395",
        "Μεταμορφώσεως Σωτήρος Βαρυπόμπης Τριφυλίας", "27650-41370",
        "Αγ. Παρασκευής, Μακρυσία Ολυμπίας", "26250-23089",
    )
    for marker in monastic_markers:
        if marker not in text:
            raise ValueError("current monastic marker drifted: " + marker)
    content_type, payload = fetch_source(CATHEDRAL_TEXT)
    if "text" not in content_type:
        raise ValueError("cathedral authority returned a non-text response")
    cathedral_text = payload.decode("utf-8", "replace")
    for marker in (
            "Αθανασίου Χριστιανουπόλεως",
            "ΚΑΘΕΔΡΙΚΟΝ Ναόν"):
        if marker not in cathedral_text:
            raise ValueError("cathedral authority marker drifted: " + marker)
    return 6


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--check-live", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    payloads = build()
    if args.check_live:
        source_count = check_live_sources()
        print("Triphylia live checks passed across %d authority sources" %
              source_count)
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print(
            "Triphylia: %d current worship bodies; %d official phone routes" %
            (EXPECTED_TOTAL, EXPECTED_PHONE_VALUES)
        )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Triphylia: %s" % exc, file=sys.stderr)
        raise SystemExit(1)
