#!/usr/bin/env python3
"""Validate the Trikki, Gardiki, and Pyli directory source module.

    python tools/directory_trikki_country.py --check
    python tools/directory_trikki_country.py --check-live
    python tools/directory_trikki_country.py --dump

The 2020 Church of Greece regulation is the exhaustive authority for 128
parishes and three shrines. Current Church of Greece and diocesan sources
identify 15 additional monastic worship bodies. Open-ended chapel references
and uncertain historical monastery identities remain in the candidate ledger.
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
PARENT = "gr-trikki"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "tools" / "directory_candidates" / "trikki_country.json"
REGULATION = (
    "https://ecclesiagreece.gr/greek/press/ekklisia/2020_martios.pdf"
)
READABLE_GAZETTE = (
    "https://www.dikaio.ai/prod-assets/fek/2020/02/01308.pdf"
)
RENAMING = (
    "https://ecclesiagreece.gr/greek/press/ekklisia/2021_decembrios.pdf"
)
CHURCH_OF_GREECE = (
    "https://www.ecclesiagreece.gr/ecclesiajoomla/index.php/el/metropoleis/"
    "trikkes-gardikiou-kai-pyles"
)
PARISH_CONTACTS = "https://imtks.gr/index.php/el/mitropoli/aaaa"
PARISH_CONTACT_PDF = (
    "https://www.imtks.gr/images/stories/pdf/2021/07122021.pdf"
)
KORMPOVO_IDENTITY = (
    "https://imtks.gr/images/stories/pdf/2020/17112020.pdf"
)
CATHEDRAL = (
    "https://imtks.gr/index.php/el/epikairotita/"
    "ypodoxi-ieras-kai-thavmatourgoy-eikonos-panagias-xozoviotissis-"
    "ston-iero-mitropolitiko-nao-agiou-nikolaou-trikalon"
)
NECTARIOS = (
    "https://www.imtks.gr/index.php/el/panigyreis-ieron-naon/"
    "panigyris-ieroy-naoy-agiou-nektariou-trikalon-2026"
)
EPISKEPSEOS_SITE = "https://www.panagiaepiskepsi.gr/"

AGIA_KYRIAKI = (
    "https://imtks.gr/index.php/el/panigyreis-ieron-naon/"
    "panigyris-ieras-monis-agias-kyriakis-neraidas-2026"
)
AGIA_PARASKEVI = (
    "https://imtks.gr/index.php/el/panigyreis-ieron-naon/"
    "panigyris-ieras-monis-agias-paraskevis-neraidoxoriou-trikalon-2026"
)
DOUSIKO = (
    "https://imtks.gr/index.php/el/panigyreis-ieron-naon/"
    "panigyris-ieras-monis-agiou-vissarionos-dousikou-2026"
)
GRIZANO = (
    "https://imtks.gr/index.php/el/panigyreis-ieron-naon/"
    "panigyris-ieras-monis-agiou-dimitriou-grizanou-trikalon-2026"
)
ZARKO = (
    "https://imtks.gr/index.php/el/panigyreis-ieron-naon/"
    "panigyris-ieras-monis-agiou-ioannou-tou-theologou-zarkou-"
    "trikalon-2026a"
)
PROKOPIOS = (
    "https://imtks.gr/index.php/el/panigyreis-ieron-naon/"
    "panigyris-ieras-monis-agiou-prokopiou-pylis-2026"
)
ORFANOU = (
    "https://imtks.gr/index.php/el/panigyreis-ieron-naon/"
    "panigyris-ieras-monis-genesiou-theotokou-orfanoy-oixalias-"
    "trikalon-2026"
)
PANAGITSA = (
    "https://imtks.gr/index.php/el/panigyreis-ieron-naon/"
    "panigyris-ieras-monis-zoodoxou-pigis-panagitsis-trikalon-2026"
)
GARDIKI = (
    "https://imtks.gr/index.php/el/panigyreis-ieron-naon/"
    "panigyris-ieras-monis-koimiseos-tis-theotokou-gardikiou-2026"
)
GKOURA = (
    "https://imtks.gr/index.php/el/panigyreis-ieron-naon/"
    "panigyris-ieras-monis-koimiseos-tis-theotokou-goyras-2026"
)
RIZOMA = (
    "https://imtks.gr/index.php/el/panigyreis-ieron-naon/"
    "panigyris-ieras-monis-koimiseos-tis-theotokou-rizomatos-2026"
)
PRODROMOS = (
    "https://imtks.gr/index.php/el/panigyreis-ieron-naon/"
    "panigyris-ieras-monis-timiou-prodromou-xoriou-prodromos-"
    "trikalon-8-2026"
)
KORMPOVO = (
    "https://imtks.gr/index.php/el/panigyreis-ieron-naon/"
    "panigyris-ieras-monis-koimiseos-tis-theotokou-kormpovou"
)
DESI = (
    "https://www.imtks.gr/index.php/el/nea/"
    "ieres-panigyreis-se-mones-stin-poli-kai-xoria-ton-trikalon-"
    "apo-1-eos-12-iouniou-2026"
)
FORBIDDEN = "\u2013\u2014\u2018\u2019\u201c\u201d"
PDF_SHA256 = {
    REGULATION:
        "22ef8882478c8d1cfee81c6f0620c73f3c49cbc83bda384d0a0a20f34a9ba7a8",
    READABLE_GAZETTE:
        "fbd071583c36929ca2238f3f150c0db0b8318ddc7e12f188f1ce229211e151f6",
    RENAMING:
        "6e4c6a8ca8561ae61fd755468d24cc2a6187f40699d204942e33b80b13a1f14c",
    PARISH_CONTACT_PDF:
        "4c35cd7222ac7eb4709bad6cb7a235a7b1c38fc6e56696eeef18fcf044d3b7ce",
    KORMPOVO_IDENTITY:
        "cc57d2f05c312cf9a22cba9205e9ec4be91a86f9c88505b52129dcd53d1d89f7",
}


# sequence | exact source locality | exact source dedication | source class
PARISH_DATA = r"""
001|Τρίκαλα|Αγίας Μαρίνης|parish
002|Τρίκαλα|Αγίας Παρασκευής|parish
003|Τρίκαλα|Αγίου Αθανασίου Μπάρας|parish
004|Τρίκαλα|Αγίου Κοσμά Αιτωλού|parish
005|Τρίκαλα|Αγίου Κωνσταντίνου|parish
006|Τρίκαλα|Αγίου Νικολάου|cathedral
007|Τρίκαλα|Αγίου Νικολάου εκ Μετσόβου|parish
008|Τρίκαλα|Αγίου Νεκταρίου|parish
009|Τρίκαλα|Ζωοδόχου Πηγής|parish
010|Τρίκαλα|Παναγίας Επισκέψεως|parish
011|Τρίκαλα|Παναγίας Φανερωμένης|parish
012|Αγία Κυριακή|Αγίας Κυριακής|parish
013|Αγία Μονή|Αγίου Αθανασίου|parish
014|Αγία Παρασκευή|Αγίας Παρασκευής|parish
015|Άγιος Βησσαρίων|Αγίας Τριάδος|parish
016|Άγιος Νικόλαος|Αγίου Νικολάου|parish
017|Άγιος Προκόπιος|Αγίας Παρασκευής|parish
018|Αγρελιά|Αγίου Δημητρίου|parish
019|Αετός|Αγίας Παρασκευής|parish
020|Αθαμανία|Αγίας Παρασκευής|parish
021|Αμπελάκια|Αγίου Γεωργίου|parish
022|Ανταλλάξιμα|Αποστόλου Θωμά|parish
023|Απόστολοι|Αγίων Αποστόλων|parish
024|Αρδάνι|Αγίου Νικολάου|parish
025|Αρματωλικό|Αγίου Γεωργίου|parish
026|Αχλαδοχώρι|Κοιμήσεως Θεοτόκου|parish
027|Βαθύρρευμα|Αγίων Πάντων|parish
028|Βαλκάνο|Γεννήσεως Θεοτόκου|parish
029|Βαλομάνδρι|Αγίων Αναργύρων|parish
030|Βαλτινό|Αγίου Αθανασίου|parish
031|Βροντερό|Αγίου Γεωργίου|parish
032|Γαρδικάκι|Αγίου Γρηγορίου του Θεολόγου|parish
033|Γαρδίκι|Κοιμήσεως Θεοτόκου|parish
034|Γενέσι|Κοιμήσεως Θεοτόκου|parish
035|Γεωργανάδες|Αγίου Δημητρίου|parish
036|Γκολφάρι|Αγίας Παρασκευής|parish
037|Γλύνος|Αγίου Γεωργίου|parish
038|Γόμφοι|Αγίου Νικολάου|parish
039|Γοργογύρι|Γεννήσεως Θεοτόκου|parish
040|Γριζάνο|Αγίου Γεωργίου|parish
041|Δενδροχώρι|Γεννήσεως Θεοτόκου|parish
042|Δέση|Προφήτου Ηλιού|parish
043|Διαλεκτό|Κοιμήσεως Θεοτόκου|parish
044|Διάσελλο|Αγίου Κωνσταντίνου|parish
045|Διπόταμος|Αγίου Χριστοφόρου|parish
046|Δροσερό|Κοιμήσεως Θεοτόκου|parish
047|Δροσοχώρι|Αγίων Αποστόλων|parish
048|Ελάτη|Κοιμήσεως Θεοτόκου|parish
049|Ελευθεροχώρι|Αγίου Κωνσταντίνου|parish
050|Ελληνόκαστρο|Κοιμήσεως Θεοτόκου|parish
051|Ζάρκο|Κοιμήσεως Θεοτόκου|parish
052|Ζηλευτή|Αγίου Αθανασίου|parish
053|Καλόγηροι|Αγίου Νικολάου|parish
054|Καλονέρι|Αγίων Αποστόλων|parish
055|Καρυές|Αγίου Αθανασίου|parish
056|Κάτω Ελάτη|Αγίου Κωνσταντίνου|parish
057|Κεραμίδι|Αγίου Χαραλάμπους|parish
058|Κηπάκι|Αγίου Αθανασίου|parish
059|Κλοκωτός|Κοιμήσεως Θεοτόκου|parish
060|Κορυφή|Αγίου Γεωργίου|parish
061|Κοτρώνι|Γεννήσεως Θεοτόκου|parish
062|Κουμαριά|Κοιμήσεως Θεοτόκου|parish
063|Κρήνη|Αγίων Θεοδώρων|parish
064|Κρηνίτσα|Αγίου Κωνσταντίνου|parish
065|Λαγγαδιά|Κοιμήσεως Θεοτόκου|parish
066|Λαφίνα|Μεταμορφώσεως Σωτήρος|parish
067|Λειβαδοχώρι|Αγίων Αποστόλων|parish
068|Λεπτοκαρυά|Αγίου Νικολάου|parish
069|Λιλή|Αγίων Αναργύρων|parish
070|Λιόπρασο|Αγίας Φανερωμένης|parish
071|Λογγάκι|Αγίου Αθανασίου|parish
072|Λόγγος|Αγίου Αθανασίου|parish
073|Λυγαριά|Αγίου Χριστοφόρου|parish
074|Μεγ. Καλύβια|Αγίου Νικολάου|parish
075|Μεγ. Κεφαλόβρυσο|Αγίου Κωνσταντίνου|parish
076|Μεγαλοχώρι|Αγίου Αθανασίου|parish
077|Μεγάρχη|Αναλήψεως Σωτήρος|parish
078|Μεσοχώρα|Κοιμήσεως Θεοτόκου|parish
079|Μικ. Κεφαλόβρυσο|Αγίου Γεωργίου|parish
080|Μοσχόφυτο|Αγίας Τριάδος|parish
081|Μουριά|Τιμίων Ταξιαρχών|parish
082|Μυρόφυλλο|Αγίου Νικολάου|parish
083|Νέα Πεύκη|Κοιμήσεως Θεοτόκου|parish
084|Νεράιδα|Αγίου Γεωργίου|parish
085|Νεραϊδοχώρι|Αγίου Νικολάου|parish
086|Νομή|Αγίας Παρασκευής|parish
087|Ξυλοπάροικο|Αγίας Παρασκευής|parish
088|Οιχαλία|Αγίου Νικολάου|parish
089|Παλαιοκαρυά|Αγίου Νικολάου|parish
090|Παλαιομονάστηρο|Αγίων Αποστόλων|parish
091|Παλαιόπυργος|Αγίων Αποστόλων|parish
092|Παναγίτσα|Αγίου Δημητρίου|parish
093|Παραπόταμος|Αγίου Αντωνίου|parish
094|Πατουλιά|Αγίου Γεωργίου|parish
095|Παχτούρι|Αγίου Νικολάου|parish
096|Περδικορράχη|Αγίου Αθανασίου|parish
097|Περτούλι|Μεταμορφώσεως Σωτήρος|parish
098|Πετρόπορος|Αγίου Αθανασίου|parish
099|Πετρωτό|Αγίου Αθανασίου|parish
100|Πετροχώρι|Αγίας Φανερωμένης|parish
101|Πηγή|Αγίων Θεοδώρων|parish
102|Πηνειάς|Κοιμήσεως Θεοτόκου|parish
103|Πιαλεία|Αγίου Γεωργίου|parish
104|Πλάτανος|Αγίου Νικολάου|parish
105|Πολυνέρι|Αγίου Νικολάου|parish
106|Πρίνος|Αγίων Πάντων|parish
107|Πρόδρομος|Αγίων Αποστόλων|parish
108|Πύλη|Αγίου Νικολάου|parish
109|Πυργετός|Αγίου Αθανασίου|parish
110|Πύργος|Αγίου Γεωργίου|parish
111|Πύρρα|Αγίας Παρασκευής|parish
112|Ράξα|Αγίου Αθανασίου|parish
113|Ριζαριό|Αγίου Χαραλάμπους|parish
114|Ρίζωμα|Αγίου Αθανασίου|parish
115|Ρόγγια|Ευαγγελισμού Θεοτόκου|parish
116|Σεισμόπληκτα|Αγίου Οικουμενίου|parish
117|Σερβωτά|Αγίων Αποστόλων|parish
118|Στουρναρέϊκα|Αγίας Παρασκευής|parish
119|Σωτήρα|Μεταμορφώσεως Σωτήρος|parish
120|Ταξιάρχες|Τιμίων Ταξιαρχών|parish
121|Φανερωμένη|Αγίας Φανερωμένης|parish
122|Φαρκαδόνα|Αγίων Αποστόλων|parish
123|Φήκη|Αγίου Νικολάου|parish
124|Φιλύρα|Αγίου Δημητρίου|parish
125|Φλαμούλι|Αγίας Παρασκευής|parish
126|Φωτάδα|Αγίου Ευθυμίου|parish
127|Χαϊδεμένη|Αγίου Οικουμενίου|parish
128|Χρυσαυγή|Αγίας Μαρίνης|parish
129|Τρίκαλα|Αγίων Αναργύρων|shrine
130|Τρίκαλα|Αγίου Βησσαρίωνος|shrine
131|Τρίκαλα|Αγίου Στεφάνου|shrine
"""


DEDICATIONS = {
    "Αγίας Κυριακής": "Saint Kyriaki",
    "Αγίας Μαρίνης": "Saint Marina",
    "Αγίας Παρασκευής": "Saint Paraskevi",
    "Αγίας Τριάδος": "Holy Trinity",
    "Αγίας Φανερωμένης": "Panagia Faneromeni",
    "Αγίου Αθανασίου": "Saint Athanasius",
    "Αγίου Αθανασίου Μπάρας": "Saint Athanasius of Bara",
    "Αγίου Αντωνίου": "Saint Anthony",
    "Αγίου Βησσαρίωνος": "Saint Vissarion",
    "Αγίου Γεωργίου": "Saint George",
    "Αγίου Γρηγορίου του Θεολόγου": "Saint Gregory the Theologian",
    "Αγίου Δημητρίου": "Saint Demetrios",
    "Αγίου Ευθυμίου": "Saint Euthymius",
    "Αγίου Κοσμά Αιτωλού": "Saint Kosmas the Aetolian",
    "Αγίου Κωνσταντίνου": "Saint Constantine",
    "Αγίου Νεκταρίου": "Saint Nectarios",
    "Αγίου Νικολάου": "Saint Nicholas",
    "Αγίου Νικολάου εκ Μετσόβου": "Saint Nicholas of Metsovo",
    "Αγίου Οικουμενίου": "Saint Oikoumenios",
    "Αγίου Στεφάνου": "Saint Stephen",
    "Αγίου Χαραλάμπους": "Saint Charalambos",
    "Αγίου Χριστοφόρου": "Saint Christopher",
    "Αγίων Αναργύρων": "Holy Unmercenaries",
    "Αγίων Αποστόλων": "Holy Apostles",
    "Αγίων Θεοδώρων": "Holy Theodores",
    "Αγίων Πάντων": "All Saints",
    "Αναλήψεως Σωτήρος": "Ascension of the Savior",
    "Αποστόλου Θωμά": "Apostle Thomas",
    "Γεννήσεως Θεοτόκου": "Nativity of the Theotokos",
    "Ευαγγελισμού Θεοτόκου": "Annunciation of the Theotokos",
    "Ζωοδόχου Πηγής": "Life-Giving Spring",
    "Κοιμήσεως Θεοτόκου": "Dormition of the Theotokos",
    "Μεταμορφώσεως Σωτήρος": "Transfiguration of the Savior",
    "Παναγίας Επισκέψεως": "Panagia Episkepsis",
    "Παναγίας Φανερωμένης": "Panagia Faneromeni",
    "Προφήτου Ηλιού": "Prophet Elias",
    "Τιμίων Ταξιαρχών": "Holy Archangels",
}


SEAT_OVERRIDES = {
    "Μεγ. Καλύβια": "Megala Kalyvia",
    "Μεγ. Κεφαλόβρυσο": "Megalo Kefalovryso",
    "Μικ. Κεφαλόβρυσο": "Mikro Kefalovryso",
    "Οιχαλία": "Oichalia",
    "Στουρναρέϊκα": "Stournareika",
    "Τρίκαλα": "Trikala",
}


CONTACTS = {
    "002": {
        "phones": ["2431027902"],
        "address": "Βαρούσι, Τρίκαλα",
        "sources": [PARISH_CONTACT_PDF],
    },
    "003": {
        "phones": ["2431026549"],
        "address": "Κονδύλη και Σολωμού γωνία, Τρίκαλα",
        "sources": [PARISH_CONTACT_PDF],
    },
    "005": {
        "phones": ["2431028005"],
        "address": "Καρδίτσης 3, Τρίκαλα",
        "sources": [PARISH_CONTACT_PDF, CHURCH_OF_GREECE],
    },
    "007": {
        "phones": ["2431026290"],
        "sources": [CHURCH_OF_GREECE],
    },
    "008": {
        "phones": ["2431031454"],
        "sources": [NECTARIOS],
    },
    "010": {
        "phones": ["2431033671"],
        "address": "Πλατεία Αγίας Επισκέψεως, Τρίκαλα",
        "site": EPISKEPSEOS_SITE,
        "sources": [PARISH_CONTACT_PDF, EPISKEPSEOS_SITE],
    },
    "011": {
        "phones": ["2431028003"],
        "address": "Τέρμα 25ης Μαρτίου, Τρίκαλα",
        "sources": [PARISH_CONTACT_PDF, CHURCH_OF_GREECE],
    },
    "013": {
        "phones": ["2431027805"],
        "address": "Πύλης 45, Τρίκαλα",
        "sources": [PARISH_CONTACT_PDF, CHURCH_OF_GREECE],
    },
    "109": {
        "phones": ["2431075975"],
        "address": "Πυργετός Τρικάλων",
        "sources": [PARISH_CONTACT_PDF],
    },
}


def transliterate(value):
    if value in SEAT_OVERRIDES:
        return SEAT_OVERRIDES[value]
    text = "".join(
        character for character in unicodedata.normalize("NFD", value)
        if unicodedata.category(character) != "Mn"
    ).lower()
    for source, replacement in (
            ("αι", "ai"), ("ει", "ei"), ("οι", "oi"),
            ("ου", "ou"), ("αυ", "av"), ("ευ", "ev"),
            ("γγ", "ng"), ("γκ", "gk"), ("τσ", "ts"),
            ("τζ", "tz")):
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
    sources = [REGULATION, RENAMING]
    if source_class == "cathedral":
        rank = "Metropolitan Cathedral"
        local_rank = "Ιερός Μητροπολιτικός Ναός"
        name = "%s Metropolitan Cathedral, %s" % (dedication, seat)
        sources.append(CATHEDRAL)
    elif source_class == "shrine":
        rank = "Shrine"
        local_rank = "Ιερό Προσκύνημα"
        name = "%s Shrine, %s" % (dedication, seat)
    else:
        rank = "Parish Church"
        local_rank = "Ιερός Ενοριακός Ναός"
        name = "%s Parish Church in %s" % (dedication, seat)
    contact = CONTACTS.get(sequence, {})
    for source in contact.get("sources", []):
        if source not in sources:
            sources.append(source)
    if len(sources) > 3 and RENAMING in sources:
        sources.remove(RENAMING)
    row = {
        "id": "gr-trikki-regulation-" + sequence,
        "parent": PARENT,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": "%s %s %s" % (
            local_rank, local_dedication, local_seat),
        "seat": seat,
        "country": "GR",
        "dedication": dedication,
        "address": [contact.get("address", local_seat)],
        "sources": sources,
        "cite": list(sources),
        "checked": CHECKED,
    }
    if contact.get("phones"):
        row["phones"] = list(contact["phones"])
    if contact.get("site"):
        row["site"] = contact["site"]
    if contact:
        row["contact_sources"] = list(contact["sources"])
        row["contact_checked"] = CHECKED
    return row


ROWS = [parish_row(line) for line in PARISH_DATA.strip().splitlines()]


def monastery(row_id, rank, local, name, seat, dedication, sources,
              local_address, phones=()):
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
        "sources": list(sources),
        "cite": list(sources),
        "checked": CHECKED,
    }
    if phones:
        row["phones"] = list(phones)
        row["contact_sources"] = [CHURCH_OF_GREECE]
        row["contact_checked"] = CHECKED
    return row


ROWS.extend([
    monastery(
        "gr-trikki-neraida-kyriaki-monastery", "Monastery",
        "Ιερά Μονή Αγίας Κυριακής Νεράιδας",
        "Saint Kyriaki Monastery, Neraida", "Neraida", "Saint Kyriaki",
        [AGIA_KYRIAKI], "Νεράιδα"),
    monastery(
        "gr-trikki-neraidochori-paraskevi-monastery", "Monastery",
        "Ιερά Μονή Αγίας Παρασκευής Νεραϊδοχωρίου",
        "Saint Paraskevi Monastery, Neraidochori", "Neraidochori",
        "Saint Paraskevi", [AGIA_PARASKEVI], "Νεραϊδοχώρι"),
    monastery(
        "gr-trikki-dousiko-vissarion-monastery", "Monastery",
        "Ιερά Μονή Αγίου Βησσαρίωνος Δουσίκου",
        "Saint Vissarion Dousiko Monastery", "Dousiko, Pyli",
        "Saint Vissarion", [CHURCH_OF_GREECE, DOUSIKO],
        "Δούσικο, Πύλη", ["2434022420"]),
    monastery(
        "gr-trikki-grizano-demetrios-monastery", "Monastery",
        "Ιερά Μονή Αγίου Δημητρίου Γριζάνου",
        "Saint Demetrios Monastery, Grizano", "Grizano",
        "Saint Demetrios", [GRIZANO], "Γριζάνο"),
    monastery(
        "gr-trikki-zarko-theologian-monastery", "Monastery",
        "Ιερά Μονή Αγίου Ιωάννου του Θεολόγου Ζάρκου",
        "Saint John the Theologian Monastery, Zarko", "Zarko",
        "Saint John the Theologian", [CHURCH_OF_GREECE, ZARKO],
        "Ζάρκο", ["2433041600"]),
    monastery(
        "gr-trikki-pyli-prokopios-monastery", "Monastery",
        "Ιερά Μονή Αγίου Προκοπίου Πύλης",
        "Saint Prokopios Monastery, Pyli", "Agios Prokopios, Pyli",
        "Saint Prokopios", [PROKOPIOS], "Άγιος Προκόπιος, Πύλη"),
    monastery(
        "gr-trikki-oichalia-orfanou-nativity-monastery", "Monastery",
        "Ιερά Μονή Γενεσίου Θεοτόκου Ορφανού Οιχαλίας",
        "Nativity of the Theotokos Orfanou Monastery, Oichalia",
        "Orfano, Oichalia", "Nativity of the Theotokos", [ORFANOU],
        "Ορφανό, Οιχαλία"),
    monastery(
        "gr-trikki-panagitsa-life-giving-spring-monastery", "Monastery",
        "Ιερά Μονή Ζωοδόχου Πηγής Παναγίτσης",
        "Life-Giving Spring Monastery, Panagitsa", "Panagitsa",
        "Life-Giving Spring", [PANAGITSA], "Παναγίτσα"),
    monastery(
        "gr-trikki-gardiki-dormition-monastery", "Monastery",
        "Ιερά Μονή Κοιμήσεως της Θεοτόκου Γαρδικίου",
        "Dormition of the Theotokos Monastery, Gardiki", "Gardiki",
        "Dormition of the Theotokos", [GARDIKI], "Γαρδίκι"),
    monastery(
        "gr-trikki-gkoura-dormition-monastery", "Monastery",
        "Ιερά Μονή Κοιμήσεως της Θεοτόκου Γκούρας",
        "Dormition of the Theotokos Gkoura Monastery", "Gkoura, Pyli",
        "Dormition of the Theotokos", [CHURCH_OF_GREECE, GKOURA],
        "Γκούρα, Πύλη", ["2434022423"]),
    monastery(
        "gr-trikki-rizoma-dormition-monastery", "Monastery",
        "Ιερά Μονή Κοιμήσεως της Θεοτόκου Ριζώματος",
        "Dormition of the Theotokos Monastery, Rizoma", "Rizoma",
        "Dormition of the Theotokos", [RIZOMA], "Ρίζωμα"),
    monastery(
        "gr-trikki-prodromos-forerunner-monastery", "Monastery",
        "Ιερά Μονή Τιμίου Προδρόμου Προδρόμου",
        "Holy Forerunner Monastery, Prodromos", "Prodromos",
        "Holy Forerunner", [PRODROMOS], "Πρόδρομος"),
    monastery(
        "gr-trikki-kormpovo-dormition-monastery", "Monastery",
        "Ιερά Μονή Κοιμήσεως της Θεοτόκου Κορμπόβου",
        "Dormition of the Theotokos Kormpovo Monastery",
        "Kormpovo, Langadia", "Dormition of the Theotokos",
        [CHURCH_OF_GREECE, KORMPOVO, KORMPOVO_IDENTITY],
        "Κόρμποβο, Λαγγαδιά"),
    monastery(
        "gr-trikki-desi-holy-trinity-monastery", "Monastery",
        "Ιερά Μονή Αγίας Τριάδος Δέσης",
        "Holy Trinity Monastery, Desi", "Desi", "Holy Trinity",
        [DESI], "Δέση"),
    monastery(
        "gr-trikki-vrontero-george-hesychasterion", "Hesychasterion",
        "Ιερό Ησυχαστήριο Αγίου Γεωργίου Βροντερού",
        "Saint George Hesychasterion, Vrontero", "Vrontero",
        "Saint George", [CHURCH_OF_GREECE], "Βροντερό"),
])


ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}

EXPECTED_TOTAL = 146
EXPECTED_KINDS = {"monastery": 15, "parish": 131}
EXPECTED_RANKS = {
    "Hesychasterion": 1,
    "Metropolitan Cathedral": 1,
    "Monastery": 14,
    "Parish Church": 127,
    "Shrine": 3,
}
EXPECTED_CONTACT_BODIES = 12
EXPECTED_PHONE_BODIES = 12
EXPECTED_PHONE_VALUES = 12
EXPECTED_EMAIL_BODIES = 0
EXPECTED_EMAIL_VALUES = 0
EXPECTED_SITE_BODIES = 1
EXPECTED_ADDRESS_BODIES = 146


def summary():
    return {
        PARENT: len(ROWS),
        "total": len(ROWS),
        "official_regulation_rows": 131,
        "official_parishes": 128,
        "official_shrines": 3,
        "current_monastic_bodies": 15,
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
        raise ValueError("Trikki candidate ledger header or summary drifted")
    for key in ("candidates", "source_reconciliations", "exclusions"):
        if not isinstance(data.get(key), list) or not data[key]:
            raise ValueError("Trikki candidate ledger lacks %s" % key)
    candidate_ids = set()
    for candidate in data["candidates"]:
        candidate_id = candidate.get("candidate_id")
        if not candidate_id or candidate_id in candidate_ids:
            raise ValueError("Trikki candidate id drifted")
        candidate_ids.add(candidate_id)
        if (candidate.get("parent") != PARENT or
                candidate.get("country") != "GR" or
                candidate.get("status") not in ("held", "excluded") or
                not candidate.get("reason") or not candidate.get("sources")):
            raise ValueError("Trikki candidate record drifted: %s" %
                             candidate_id)
    if any(character in json.dumps(data, ensure_ascii=False)
           for character in FORBIDDEN):
        raise ValueError("Trikki candidate ledger has forbidden punctuation")


def build():
    ids = set()
    signatures = set()
    allowed_hosts = {
        "ecclesiagreece.gr", "www.ecclesiagreece.gr",
        "imtks.gr", "www.imtks.gr",
        "panagiaepiskepsi.gr", "www.panagiaepiskepsi.gr",
    }
    for row in ROWS:
        row_id = row["id"]
        if row_id in ids or not row_id.startswith("gr-trikki-"):
            raise ValueError("duplicate or invalid Trikki id: %s" % row_id)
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
        if len(row["sources"]) > 3:
            raise ValueError("%s carries more than three sources" % row_id)
        for phone in row.get("phones", []):
            if not re.fullmatch(r"[0-9]{10}", phone):
                raise ValueError("%s carries malformed phone %s" %
                                 (row_id, phone))
        for email in row.get("emails", []):
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                raise ValueError("%s carries malformed email %s" %
                                 (row_id, email))
        if row.get("site"):
            site = urlparse(row["site"])
            if site.scheme != "https" or site.netloc not in allowed_hosts:
                raise ValueError("%s carries an unapproved body site" % row_id)
        has_contact = bool(
            row.get("phones") or row.get("emails") or row.get("site"))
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
        signature = (
            row["local"].casefold(), row["seat"].casefold(), row["rank"])
        if signature in signatures:
            raise ValueError("duplicate Trikki signature: %s" % row_id)
        signatures.add(signature)
        ids.add(row_id)
    if len(ROWS) != EXPECTED_TOTAL or len(ids) != EXPECTED_TOTAL:
        raise ValueError("Trikki row total drifted")
    if Counter(row["kind"] for row in ROWS) != EXPECTED_KINDS:
        raise ValueError("Trikki kind totals drifted")
    if Counter(row["rank"] for row in ROWS) != EXPECTED_RANKS:
        raise ValueError("Trikki rank totals drifted")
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
        raise ValueError("Trikki contact coverage drifted: %r" % (coverage,))
    if set(ENGLISH_NAMES) != ids or len(ENGLISH_NAMES) != EXPECTED_TOTAL:
        raise ValueError("Trikki English name coverage drifted")
    if set(ENGLISH_SEATS) != {row["seat"] for row in ROWS}:
        raise ValueError("Trikki English seat coverage drifted")
    public = json.loads(
        (ROOT / "data" / "directory.v1.json").read_text(encoding="utf-8")
    )
    public_ids = {row.get("id") for row in public.get("rows", [])}
    if PARENT not in public_ids:
        raise ValueError("Trikki parent is absent from the public directory")
    collisions = sorted(ids & public_ids)
    if collisions:
        raise ValueError("Trikki IDs collide with public rows: %s" %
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


def check_markers(url, markers, label):
    content_type, payload = fetch_source(url)
    if "html" not in content_type:
        raise ValueError(label + " returned a non-HTML response")
    text = visible_text(payload)
    for marker in markers:
        if marker not in text:
            raise ValueError("%s marker drifted: %s" % (label, marker))


MONASTIC_MARKERS = {
    AGIA_KYRIAKI: ("Ιεράς Μονής Αγίας Κυριακής Νεράιδας",),
    AGIA_PARASKEVI: ("Ιεράς Μονής Αγίας Παρασκευής Νεραϊδοχωρίου",),
    DOUSIKO: ("Ιεράς Μονής Αγίου Βησσαρίωνος Δουσίκου",),
    GRIZANO: ("Ιεράς Μονής Αγίου Δημητρίου Γριζάνου",),
    ZARKO: ("Ιεράς Μονής Αγίου Ιωάννου του Θεολόγου Ζάρκου",),
    PROKOPIOS: ("Ιεράς Μονής Αγίου Προκοπίου Πύλης",),
    ORFANOU: ("Ιεράς Μονής Γενεσίου Θεοτόκου Ορφανού",),
    PANAGITSA: ("Ιεράς Μονής Ζωοδόχου Πηγής Παναγίτσης",),
    GARDIKI: ("Ιεράς Μονής Κοιμήσεως της Θεοτόκου Γαρδικίου",),
    GKOURA: ("Ιεράς Μονής Κοιμήσεως της Θεοτόκου Γκούρας",),
    RIZOMA: ("Ιεράς Μονής Κοιμήσεως της Θεοτόκου Ριζώματος",),
    PRODROMOS: ("Ιερά Μονή Τιμίου Προδρόμου χωρίου Πρόδρομος",),
    KORMPOVO: ("Ιεράς Μονής Κοιμήσεως της Θεοτόκου Κορμπόβου",),
    DESI: ("Ιερά Μονή Αγίας Τριάδος Δέσης",),
}


def check_live_sources():
    assert_pdf_hash(REGULATION, "official 2020 regulation issue")
    assert_pdf_hash(READABLE_GAZETTE, "readable Government Gazette mirror")
    assert_pdf_hash(RENAMING, "official 2021 renaming issue")
    assert_pdf_hash(PARISH_CONTACT_PDF, "official diocesan contact bulletin")
    assert_pdf_hash(KORMPOVO_IDENTITY, "official Kormpovo identity bulletin")
    check_markers(CHURCH_OF_GREECE, (
        "Αγ. Βησσαρίωνος Δουσίκου", "24340-22420",
        "Κοιμήσεως Θεοτόκου Λαγκαδιάς", "24310-777778",
        "Κοιμήσεως Θεοτόκου Γκούρας Πύλης", "24340-22423",
        "Αγ. Ιωάννη Θεολόγου Ζάρκου", "24330-41600",
        "Αγ. Γεωργίου Βροντερού",
    ), "current Church of Greece page")
    check_markers(CATHEDRAL, (
        "Ιερό Μητροπολιτικό Ναό Αγίου Νικολάου Τρικάλων",
    ), "current cathedral notice")
    check_markers(NECTARIOS, (
        "Ιερού Ναού Αγίου Νεκταρίου Τρικάλων", "24310-31454",
    ), "current Saint Nectarios notice")
    check_markers(EPISKEPSEOS_SITE, (
        "Ιερός Ναός Παναγίας Επισκέψεως Τρικάλων",
    ), "Panagia Episkepsis body site")
    for url, markers in MONASTIC_MARKERS.items():
        check_markers(url, markers, "current monastic notice")
    return 23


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
        print("Trikki live checks passed across %d authority sources" %
              source_count)
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print(
            "Trikki: %d current worship bodies; %d official phone routes" %
            (EXPECTED_TOTAL, EXPECTED_PHONE_VALUES)
        )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Trikki: %s" % exc, file=sys.stderr)
        raise SystemExit(1)
