#!/usr/bin/env python3
"""Validate the current Phokis parish and monastery catalogue.

    python tools/directory_phokis_country.py --check
    python tools/directory_phokis_country.py --check-live
    python tools/directory_phokis_country.py --dump
"""

import argparse
from collections import Counter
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
PARENT = "gr-phokis"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "tools" / "directory_candidates" / "phokis_country.json"
ADMIN = "https://www.imfokid.gr/2015/11/blog-post_4.html"
CHURCH_OF_GREECE = (
    "https://www.ecclesiagreece.gr/ecclesiajoomla/index.php/el/"
    "metropoleis/phokidos"
)
MONASTIC_ROSTER = "https://www.imfokid.gr/2020/01/blog-post_1.html"
KOUTSOURIOTISSA_CONTACT = "https://www.imfokid.gr/2020/05/blog-post.html"
KOUTSOURIOTISSA_CURRENT = "https://www.imfokid.gr/2026/08/blog-post_23.html"
KOUTSOURIOTISSA_SITE_NOTICE = (
    "https://www.imfokid.gr/2025/12/blog-post_18.html"
)
GALAXIDI = "https://www.imfokid.gr/2026/11/blog-post.html"
TRANSFER = (
    "https://ecclesiagreece.gr/ecclesiajoomla/index.php/el/iera-synodos/"
    "deltia-typou/synelthe-epi-diemero-pempte-24-kai-paraskeue-25-"
    "augoustou-2023-e-diarkes-iera-synodos"
)
NEKTARIOS_SITE = "https://www.agiosnektarios-monastery.gr/"
NEKTARIOS_CONTACT = "https://www.agiosnektarios-monastery.gr/contacts/"
AUGUSTINE_SITE = "https://gerontasnektarios.gr/"
AUGUSTINE_CONTACT = "https://gerontasnektarios.gr/contact"
PANTANASSA_SITE = "https://impantanassagravias.blogspot.com/"
PANTANASSA_DETAIL = (
    "https://impantanassagravias.blogspot.com/p/to-site.html"
)
FORBIDDEN = "\u2013\u2014\u2018\u2019\u201c\u201d"


# sequence | source seat | exact source church name | public telephone values |
# rank. The current official administrative page contains exactly 107 parish
# churches. Its two former Fthiotida parishes are no longer present.
PARISH_DATA = r"""
001|Ἄμφισσα|Μητροπολιτικός Ἱερός Ναός Εὐαγγελισμοῦ τῆς Θεοτόκου|2265072107,2634044282,2265022778,6949119065|Metropolitan Cathedral
002|Ἄμφισσα|Ἱερός Ναός Ἁγίου Ἀθανασίου|2265029517,6985828670,6937436281|Parish Church
003|Ἄμφισσα|Ἱερός Ναός Ἁγίου Νικολάου|2265072092,6932344707|Parish Church
004|Ἁγία Εὐθυμία|Ἱερός Νάος Γενεσίου τῆς Θεοτόκου|6989868286|Parish Church
005|Ἅγιος Γεώργιος|Ἱερός Ναός Ἁγίου Γεωργίου||Parish Church
006|Ἅγ. Κωνσταντίνος|Ἱερός Ναός Ἁγίου Νικολάου||Parish Church
007|Ἀντίκυρα|Ἱερός Ναός Ἁγίου Νικολάου|2267041712,6944433925|Parish Church
008|Βουνιχώρα|Ἱερός Ναός Ἁγίου Νικολάου|6974438727|Parish Church
009|Γαλαξείδι|Ἱερός Ναός Ἁγίας Παρασκευῆς||Parish Church
010|Γαλαξείδι|Ἱερός Ναός Ἁγίου Νικολάου||Parish Church
011|Γαλαξείδι|Ἱερός Ναός Ἁγίου Ἰωάννου τοῦ Προδρόμου|2265041167,6909428076|Parish Church
012|Δελφοί|Ἱερός Ναός Ἁγίου Νικολάου||Parish Church
013|Δεσφίνα|Ἱερός Ναός Ἁγίου Δημητρίου|2265051338,6974641656|Parish Church
014|Δεσφίνα|Ἱερός Ναός Κοιμήσεως τῆς Θεοτόκου|2265051269,6938645012|Parish Church
015|Δεσφίνα|Ἱερός Ναός Ἁγίου Χαραλάμπους||Parish Church
016|Δροσοχώρι|Ἱερός Ναός Ἁγίας Παρασκευῆς||Parish Church
017|Ἐλαιῶνας|Ἱερός Ναός Ἁγίου Βασιλείου|6977068483|Parish Church
018|Ἰτέα|Ἱερός Ναός Μεταμορφώσεως τοῦ Σωτήρος|2265072210,6939469558|Parish Church
019|Ἰτέα|Ἱερός Ναός Εὐαγγελισμοῦ τῆς Θεοτόκου|6930998651|Parish Church
020|Ἰτέα|Ἱερός Ναός Ἁγίου Χαραλάμπους|2265034682,6972966978|Parish Church
021|Κίρρα|Ἱερός Ναός Κοιμήσεως τῆς Θεοτόκου|2265033371,6980908011|Parish Church
022|Μακρινή|Ἱερός Ναός Ὑπαπαντῆς τοῦ Σωτῆρος||Parish Church
023|Πέντε Ὄρια|Ἱερός Ναός Ἁγίου Ἀθανασίου|2634044282|Parish Church
024|Προσήλιο|Ἱερός Ναός Ἁγίας Παρασκευῆς||Parish Church
025|Σερνικάκι|Ἱερός Ναός Ἁγίου Δημητρίου|2265023665,2265771130,6982102848|Parish Church
026|Τριταία|Ἱερός Ναός Ζωοδόχου Πηγῆς||Parish Church
027|Χρισσό|Ἱερός Ναός Εὐαγγελισμός τῆς Θεοτόκου||Parish Church
028|Χρισσό|Ἱερός Ναός Ἁγίου Νικολάου|2265028843,6946019409|Parish Church
029|Ἄβορος|Ἱερός Ναός Κοιμήσεως τῆς Θεοτόκου|6984164287|Parish Church
030|Ἅγιοι Πάντες|Ἱερός Ναός Ἁγίων Πάντων||Parish Church
031|Ἀλποχώρι|Ἱερός Ναός Ἁγίου Νικολάου||Parish Church
032|Ἀμυγδαλιᾶ|Ἱερός Ναός Ἁγίου Βασιλείου|2266051305,6947904355|Parish Church
033|Ἀρτοτίνα|Ἱερός Ναός Ἁγίου Γεωργίου||Parish Church
034|Βραΐλα|Ἱερός Ναός Κοιμήσεως τῆς Θεοτόκου||Parish Church
035|Γλυφάδα|Ἱερός Ναός Κοιμήσεως τῆς Θεοτόκου|6974864140|Parish Church
036|Γρηγορήτικα|Ἱερός Ναός Ἁγίου Γρηγορίου||Parish Church
037|Δάφνος|Ἱερός Ναός Ἁγίου Νικολάου|2634044282|Parish Church
038|Δαφνοχώρι|Ἱερός Ναός Ἁγίου Νικολάου||Parish Church
039|Διακόπι|Ἱερός Ναός Ἁγίου Δημητρίου|2266052733,6979296236|Parish Church
040|Διχώρι|Ἱερός Ναός Κοιμήσεως τῆς Θεοτόκου||Parish Church
041|Δροσᾶτο|Ἱερός Ναός Εὐαγγελιστοῦ Λουκᾶ|2634051382,6945153661|Parish Church
042|Δωρικό|Ἱερός Ναός Ἁγίας Παρασκευῆς|6972606929|Parish Church
043|Ἐλαία|Ἱερός Ναός Ἁγίου Εὐθυμίου||Parish Church
044|Ἐρατεινή|Ἱερός Ναός Ἁγίου Ἰωάννου τοῦ Θεολόγου|2634091797,2266031141,6972130919|Parish Church
045|Εὐπάλιο|Ἱερός Ναός Ἁγίου Γεωργίου|6974793137,6973736424|Parish Church
046|Ζοριάνο|Ἱερός Ναός Ἁγίου Νικολάου|2634044282|Parish Church
047|Καλλιθέα|Ἱερός Ναός Ἁγίας Παρασκευῆς|2266031174,6987414991|Parish Church
048|Κάλλιο|Ἱερός Ναός Εὐαγγελισμοῦ τῆς Θεοτόκου||Parish Church
049|Κάμπος|Ἱερός Ναός Κοιμήσεως τῆς Θεοτόκου|2634044282|Parish Church
050|Καροῦτες|Ἱερός Ναός Ἁγίου Νικολάου|6947124116|Parish Church
051|Καστράκι|Ἱερός Ναός Ἁγίου Γεωργίου|6944790710|Parish Church
052|Κερασιά|Ἱερός Ναός Ἁγίου Γεωργίου|2266051987,6944259942|Parish Church
053|Κλῆμα Εὐπαλίου|Ἱερός Ναός Ἁγίου Γεωργίου|2634052604,6972260055|Parish Church
054|Κόκκινος|Ἱερός Ναός Κοιμήσεως τῆς Θεοτόκου|2634044282|Parish Church
055|Κονιᾶκος|Ἱερός Ναός Ἁγίου Γεωργίου||Parish Church
056|Κουπάκι|Ἱερός Ναός Ἁγίου Γεωργίου|2634044282|Parish Church
057|Κουπλαῖοι|Ἱερός Ναός Ἁγίου Δημητρίου|2634044282|Parish Church
058|Κριάτσι|Ἱερός Ναός Ἁγίου Νικολάου||Parish Church
059|Κροκύλειο|Ἱερός Ναός Ἁγίου Γεωργίου|6984151578|Parish Church
060|Λεύκα|Ἱερός Ναός Ἁγίου Κωνσταντίνου||Parish Church
061|Λευκαδίτι|Ἱερός Ναός Ἁγίου Κωνσταντίνου||Parish Church
062|Λιδωρίκι|Ἱερός Ναός Ζωοδόχου Πηγῆς|6976032235|Parish Church
063|Μαλάματα|Ἱερός Ναός Ἁγίου Πολυκάρπου|2634071168,6948603745|Parish Church
064|Μαλανδρίνο|Ἱερός Ναός Ἁγίου Ἰωάννου τοῦ Προδρόμου|2265022665|Parish Church
065|Μανάγουλη|Ἱερός Ναός Ἁγίου Κωνσταντίνου||Parish Church
066|Μαραθιᾶς|Ἱερός Ναός Ἀπόδ. Κοιμήσεως τῆς Θεοτόκου|2634091722,6979463329|Parish Church
067|Μηλέα|Ἱερός Ναός Ἁγίου Χαραλάμπους||Parish Church
068|Μοναστηράκι|Ἱερός Ναός Εὐαγγελιστοῦ Μάρκου|6998475623|Parish Church
069|Παλαιοξάρι|Ἱερός Ναός Εἰσοδίων τῆς Θεοτόκου||Parish Church
070|Πάνορμος|Ἱερός Ναός Ἁγίου Βασιλείου|6978505518|Parish Church
071|Παραλία Σεργούλας|Ἱερός Ναός Ἁγίας Σοφίας|6945367749|Parish Church
072|Πενταγιοί|Ἱερός Ναός Παμμεγίστων Ταξιαρχῶν|2634044282|Parish Church
073|Πεντάπολη|Ἱερός Ναός Ἁγίας Σοφίας|2266023002,2266031571,6945104226|Parish Church
074|Περιβόλι|Ἱερός Ναός Ἁγίας Τριάδος||Parish Church
075|Περιθειώτισσα|Ἱερός Ναός Ἁγίου Δημητρίου|2634044282|Parish Church
076|Ποτιδάνεια|Ἱερός Ναός Κοιμήσεως τῆς Θεοτόκου|6976996471|Parish Church
077|Πύργος|Ἱερός Ναός Ἁγίου Δημητρίου||Parish Church
078|Σεργούλα|Ἱερός Ναός Ἁγίου Ἰωάννου||Parish Church
079|Σκαλούλα|Ἱερός Ναός Ἁγίου Γεωργίου||Parish Church
080|Στύλια|Ἱερός Ναός Ἁγίου Νικολάου||Parish Church
081|Συκιά|Ἱερός Ναός Ἁγίας Παρασκευῆς||Parish Church
082|Σώταινα|Ἱερός Ναός Ἁγίου Γεωργίου||Parish Church
083|Τείχιο|Ἱερός Ναός Κοιμήσεως τῆς Θεοτόκου|2634044282|Parish Church
084|Τολοφῶνας|Ἱερός Ναός Ἁγίου Ἰωάννου τοῦ Προδρόμου||Parish Church
085|Τριζόνια|Ἱερός Ναός Ἁγίου Γεωργίου||Parish Church
086|Τρίκορφο|Ἱερός Ναός Ἁγίων Ἀποστόλων Πέτρου καί Παύλου||Parish Church
087|Τρίστενο|Ἱερός Ναός Μεταμορφώσεως τοῦ Σωτῆρος||Parish Church
088|Φιλοθέη|Ἱερός Ναός Ἁγίου Γεωργίου|2634044282|Parish Church
089|Ὑψηλό Χωριό|Ἱερός Ναός Ἁγίου Γεωργίου||Parish Church
090|Ἀθανάσιος Διᾶκος|Ἱερός Ναός Μεταμορφώσεως τοῦ Σωτῆρος||Parish Church
091|Ἀποστολιᾶ|Ἱερός Ναός Ἁγίων Ἀποστόλων||Parish Church
092|Βάργιανη|Ἱερός Ναός Ἁγίας Παρασκευῆς||Parish Church
093|Γραβιᾶ|Ἱερός Ναός Ἁγίου Ἀθανασίου|2265091440,6987300211|Parish Church
094|Ἑπτάλοφος|Ἱερός Ναός Ἁγίου Νικολάου|6945255327|Parish Church
095|Καλοσκοπή|Ἱερός Ναός Ἁγίου Γεωργίου||Parish Church
096|Καστέλλια|Ἱερός Ναός Εὐαγγελισμός τῆς Θεοτόκου|2265092056,6976820790|Parish Church
097|Καστριώτισσα|Ἱερός Ναός Κοιμήσεως τῆς Θεοτόκου|2231032143,6972843907|Parish Church
098|Λιλαία|Ἱερός Ναός Εὐαγγελισμός τῆς Θεοτόκου||Parish Church
099|Μαριολάτα|Ἱερός Ναός Κοιμήσεως τῆς Θεοτόκου|6972426001|Parish Church
100|Μαυρολιθάρι|Ἱερός Ναός Ἁγίου Νικολάου|2231028164,6942840561|Parish Church
101|Μουσουνίτσα|Ἱερός Ναός Κοιμήσεως τῆς Θεοτόκου||Parish Church
102|Οἰνοχώρι|Ἱερός Ναός Ἁγίας Αἰκατερίνης||Parish Church
103|Πανουργιᾶ|Ἱερός Ναός Παμμεγίστων Ταξιαρχῶν||Parish Church
104|Πολύδροσο|Ἱερός Ναός Κοιμήσεως τῆς Θεοτόκου|6972985221|Parish Church
105|Πυρρά|Ἱερός Ναός Κοιμήσεως τῆς Θεοτόκου||Parish Church
106|Σκλῆθρο|Ἱερός Ναός Ἁγίου Γεωργίου|2231098112,6987981779|Parish Church
107|Στρώμη|Ἱερός Ναός Ἁγίου Νικολάου|6943613981,6988341796|Parish Church
"""


DEDICATIONS = {
    "Γενεσίου τῆς Θεοτόκου": "Nativity of the Theotokos",
    "Εἰσοδίων τῆς Θεοτόκου": "Entry of the Theotokos into the Temple",
    "Εὐαγγελισμοῦ τῆς Θεοτόκου": "Annunciation of the Theotokos",
    "Εὐαγγελισμός τῆς Θεοτόκου": "Annunciation of the Theotokos",
    "Εὐαγγελιστοῦ Λουκᾶ": "Saint Luke the Evangelist",
    "Εὐαγγελιστοῦ Μάρκου": "Saint Mark the Evangelist",
    "Ζωοδόχου Πηγῆς": "Life-Giving Spring",
    "Κοιμήσεως τῆς Θεοτόκου": "Dormition of the Theotokos",
    "Μεταμορφώσεως τοῦ Σωτήρος": "Transfiguration of the Savior",
    "Μεταμορφώσεως τοῦ Σωτῆρος": "Transfiguration of the Savior",
    "Παμμεγίστων Ταξιαρχῶν": "Holy Archangels",
    "Ἀπόδ. Κοιμήσεως τῆς Θεοτόκου": "Apodosis of the Dormition of the Theotokos",
    "Ἁγίας Αἰκατερίνης": "Saint Catherine",
    "Ἁγίας Παρασκευῆς": "Saint Paraskevi",
    "Ἁγίας Σοφίας": "Saint Sophia",
    "Ἁγίας Τριάδος": "Holy Trinity",
    "Ἁγίου Βασιλείου": "Saint Basil",
    "Ἁγίου Γεωργίου": "Saint George",
    "Ἁγίου Γρηγορίου": "Saint Gregory",
    "Ἁγίου Δημητρίου": "Saint Demetrius",
    "Ἁγίου Εὐθυμίου": "Saint Euthymius",
    "Ἁγίου Κωνσταντίνου": "Saint Constantine",
    "Ἁγίου Νικολάου": "Saint Nicholas",
    "Ἁγίου Πολυκάρπου": "Saint Polycarp",
    "Ἁγίου Χαραλάμπους": "Saint Charalambos",
    "Ἁγίου Ἀθανασίου": "Saint Athanasius",
    "Ἁγίου Ἰωάννου": "Saint John",
    "Ἁγίου Ἰωάννου τοῦ Θεολόγου": "Saint John the Theologian",
    "Ἁγίου Ἰωάννου τοῦ Προδρόμου": "Saint John the Forerunner",
    "Ἁγίων Πάντων": "All Saints",
    "Ἁγίων Ἀποστόλων": "Holy Apostles",
    "Ἁγίων Ἀποστόλων Πέτρου καί Παύλου": "Saints Peter and Paul",
    "Ὑπαπαντῆς τοῦ Σωτῆρος": "Meeting of the Lord",
}


SEAT_OVERRIDES = {
    "Ἄμφισσα": "Amfissa",
    "Ἁγία Εὐθυμία": "Agia Efthymia",
    "Ἅγ. Κωνσταντίνος": "Agios Konstantinos",
    "Γαλαξείδι": "Galaxidi",
    "Δελφοί": "Delphi",
    "Ἐρατεινή": "Eratini",
    "Εὐπάλιο": "Efpalio",
    "Κλῆμα Εὐπαλίου": "Klima Efpalio",
    "Κροκύλειο": "Krokylio",
    "Λεύκα": "Lefka",
    "Λευκαδίτι": "Lefkaditi",
    "Μαραθιᾶς": "Marathias",
    "Παλαιοξάρι": "Palaioxari",
    "Τείχιο": "Tichio",
    "Ὑψηλό Χωριό": "Ypsilo Chorio",
    "Ἀθανάσιος Διᾶκος": "Athanasios Diakos",
    "Ἑπτάλοφος": "Eptalofos",
    "Οἰνοχώρι": "Oinochori",
    "Σκλῆθρο": "Sklithro",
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
    sequence, local_seat, local, phones, rank = line.split("|", 4)
    dedication_local = re.sub(
        r"^(?:Μητροπολιτικός )?Ἱερός (?:Ναός|Νάος) ", "", local
    )
    dedication = DEDICATIONS[dedication_local]
    seat = transliterate(local_seat)
    if rank == "Metropolitan Cathedral":
        name = "%s Metropolitan Cathedral, %s" % (dedication, seat)
    else:
        name = "%s Parish Church in %s" % (dedication, seat)
    row = {
        "id": "gr-phokis-parish-" + sequence,
        "parent": PARENT,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "GR",
        "dedication": dedication,
        "sources": [ADMIN],
        "cite": [ADMIN],
        "checked": CHECKED,
    }
    if phones:
        row["phones"] = phones.split(",")
        row["contact_sources"] = [ADMIN]
        row["contact_checked"] = CHECKED
    return row


ROWS = [
    parish_row(line) for line in PARISH_DATA.strip().splitlines()
]


def body(row_id, kind, rank, local, name, seat, dedication, sources,
         phones=None, emails=None, site=None, address=None,
         contact_sources=None):
    row = {
        "id": row_id,
        "parent": PARENT,
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "GR",
        "dedication": dedication,
        "sources": list(sources),
        "cite": list(sources),
        "checked": CHECKED,
    }
    if phones:
        row["phones"] = list(phones)
    if emails:
        row["emails"] = list(emails)
    if site:
        row["site"] = site
    if address:
        row["address"] = list(address)
    if phones or emails:
        row["contact_sources"] = list(contact_sources or sources)
        row["contact_checked"] = CHECKED
    return row


ROWS.extend([
    body(
        "gr-phokis-prophet-elias-parnassos-monastery",
        "monastery", "Monastery",
        "Ιερά Μονή Προφήτου Ηλιού Παρνασσίδος",
        "Prophet Elias of Parnassos Monastery", "Delphi",
        "Prophet Elias", [MONASTIC_ROSTER, CHURCH_OF_GREECE],
        phones=["2265035002"], contact_sources=[CHURCH_OF_GREECE]),
    body(
        "gr-phokis-forerunner-desfina-monastery",
        "monastery", "Monastery",
        "Ιερά Μονή Τιμίου Προδρόμου Δεσφίνας",
        "Holy Forerunner Monastery, Desfina", "Desfina",
        "Holy Forerunner", [MONASTIC_ROSTER, CHURCH_OF_GREECE],
        phones=["2265051698"], contact_sources=[CHURCH_OF_GREECE]),
    body(
        "gr-phokis-saint-george-kallithea-monastery",
        "monastery", "Monastery",
        "Ιερά Μονή Αγίου Γεωργίου Καλλιθέας",
        "Saint George Monastery, Kallithea", "Kallithea, Phokis",
        "Saint George", [MONASTIC_ROSTER]),
    body(
        "gr-phokis-varnakova-monastery",
        "monastery", "Monastery",
        "Ιερά Μονή Κοιμήσεως της Θεοτόκου Βαρνακόβης",
        "Dormition of the Theotokos Varnakova Monastery", "Varnakova",
        "Dormition of the Theotokos",
        [MONASTIC_ROSTER, CHURCH_OF_GREECE],
        phones=["2634051030"], contact_sources=[CHURCH_OF_GREECE]),
    body(
        "gr-phokis-nektarios-fanourios-hesychasterion",
        "monastery", "Hesychasterion",
        "Ιερό Ησυχαστήριο Αγίων Νεκταρίου και Φανουρίου Δωρίδος",
        "Saints Nektarios and Fanourios Hesychasterion, Trikorfo",
        "Trikorfo, Dorida", "Saints Nektarios and Fanourios",
        [MONASTIC_ROSTER, NEKTARIOS_SITE, NEKTARIOS_CONTACT],
        phones=["2634044391"],
        emails=["info@agiosnektarios-monastery.gr", "agnektar@otenet.gr"],
        site=NEKTARIOS_SITE,
        address=["Trikorfo, Phokis 33056, Greece"],
        contact_sources=[NEKTARIOS_CONTACT]),
    body(
        "gr-phokis-augustine-seraphim-monastery",
        "monastery", "Monastery",
        "Ιερά Μονή Αγίων Αυγουστίνου και Σεραφείμ του Σάρωφ Τρικόρφου",
        "Saint Augustine of Hippo and Saint Seraphim of Sarov Monastery, "
        "Trikorfo", "Trikorfo, Dorida",
        "Saint Augustine of Hippo and Saint Seraphim of Sarov",
        [MONASTIC_ROSTER, AUGUSTINE_SITE, AUGUSTINE_CONTACT],
        phones=["2634044282", "2634044381"],
        emails=["info@freemonks.gr"], site=AUGUSTINE_SITE,
        address=["Trikorfo, Phokis 33056, Greece"],
        contact_sources=[AUGUSTINE_CONTACT]),
    body(
        "gr-phokis-koutsouriotissa-monastery",
        "monastery", "Monastery",
        "Ιερά Μονή Αποδόσεως Κοιμήσεως της Θεοτόκου Κουτσουριωτίσσης",
        "Apodosis of the Dormition of the Theotokos Koutsouriotissa "
        "Monastery", "Amygdalia, Dorida",
        "Apodosis of the Dormition of the Theotokos",
        [MONASTIC_ROSTER, KOUTSOURIOTISSA_CURRENT,
         KOUTSOURIOTISSA_CONTACT],
        phones=["2266022533"],
        contact_sources=[KOUTSOURIOTISSA_CONTACT]),
    body(
        "gr-phokis-pantanassa-gravia-monastery",
        "monastery", "Monastery",
        "Ιερά Μονή Παναγίας Παντανάσσης Γραβιάς",
        "Panagia Pantanassa Monastery, Gravia", "Gravia",
        "Panagia Pantanassa",
        [MONASTIC_ROSTER, PANTANASSA_DETAIL, PANTANASSA_SITE],
        site=PANTANASSA_SITE),
    body(
        "gr-phokis-transfiguration-galaxidi-historic-monastery",
        "parish", "Historic Monastery Church",
        "Ιερά Μονή Μεταμορφώσεως του Σωτήρος Γαλαξειδίου",
        "Transfiguration of the Savior Historic Monastery Church, "
        "Galaxidi", "Galaxidi", "Transfiguration of the Savior",
        [GALAXIDI, CHURCH_OF_GREECE], phones=["2265041934"],
        contact_sources=[CHURCH_OF_GREECE]),
])


ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}


EXPECTED_KINDS = {"monastery": 8, "parish": 108}
EXPECTED_RANKS = {
    "Hesychasterion": 1,
    "Historic Monastery Church": 1,
    "Metropolitan Cathedral": 1,
    "Monastery": 7,
    "Parish Church": 106,
}
EXPECTED_TOTAL = 116
EXPECTED_CONTACT_BODIES = 67
EXPECTED_PHONE_BODIES = 66
EXPECTED_PHONE_VALUES = 102
EXPECTED_EMAIL_BODIES = 2
EXPECTED_EMAIL_VALUES = 3
EXPECTED_SITE_BODIES = 3
EXPECTED_ADDRESS_BODIES = 2


def summary():
    return {
        PARENT: len(ROWS),
        "total": len(ROWS),
        "parish_churches": sum(
            row["rank"] in ("Metropolitan Cathedral", "Parish Church")
            for row in ROWS),
        "monastic_bodies": sum(row["kind"] == "monastery" for row in ROWS),
        "historic_monastery_churches": sum(
            row["rank"] == "Historic Monastery Church" for row in ROWS),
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
        raise ValueError("Phokis candidate ledger header or summary drifted")
    for key in ("candidates", "source_reconciliations", "exclusions"):
        if not isinstance(data.get(key), list) or not data[key]:
            raise ValueError("Phokis candidate ledger lacks %s" % key)
    candidate_ids = set()
    for candidate in data["candidates"]:
        candidate_id = candidate.get("candidate_id")
        if not candidate_id or candidate_id in candidate_ids:
            raise ValueError("Phokis candidate id drifted")
        candidate_ids.add(candidate_id)
        if (candidate.get("parent") != PARENT or
                candidate.get("country") != "GR" or
                candidate.get("status") not in ("held", "excluded") or
                not candidate.get("reason") or not candidate.get("sources")):
            raise ValueError("Phokis candidate record drifted: %s" %
                             candidate_id)
    if any(character in json.dumps(data, ensure_ascii=False)
           for character in FORBIDDEN):
        raise ValueError("Phokis candidate ledger has forbidden punctuation")


def build():
    ids = set()
    signatures = set()
    allowed_hosts = {
        "www.imfokid.gr", "www.ecclesiagreece.gr", "ecclesiagreece.gr",
        "www.agiosnektarios-monastery.gr", "gerontasnektarios.gr",
        "impantanassagravias.blogspot.com",
    }
    for row in ROWS:
        row_id = row["id"]
        if row_id in ids or not row_id.startswith("gr-phokis-"):
            raise ValueError("duplicate or invalid Phokis id: %s" % row_id)
        if row["parent"] != PARENT or row["country"] != "GR":
            raise ValueError("%s carries the wrong parent or country" % row_id)
        if row["kind"] not in ("parish", "monastery"):
            raise ValueError("%s carries an unsupported kind" % row_id)
        for field in ("name", "local", "seat", "rank", "sources", "cite"):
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
        signature = (row["name"].casefold(), row["seat"].casefold(), row["rank"])
        if signature in signatures:
            raise ValueError("duplicate Phokis signature: %s" % row_id)
        signatures.add(signature)
        ids.add(row_id)
    if len(ROWS) != EXPECTED_TOTAL or len(ids) != EXPECTED_TOTAL:
        raise ValueError("Phokis row total drifted")
    if Counter(row["kind"] for row in ROWS) != EXPECTED_KINDS:
        raise ValueError("Phokis kind totals drifted")
    if Counter(row["rank"] for row in ROWS) != EXPECTED_RANKS:
        raise ValueError("Phokis rank totals drifted")
    expected_coverage = (
        EXPECTED_CONTACT_BODIES, EXPECTED_PHONE_BODIES,
        EXPECTED_PHONE_VALUES, EXPECTED_EMAIL_BODIES,
        EXPECTED_EMAIL_VALUES, EXPECTED_SITE_BODIES,
        EXPECTED_ADDRESS_BODIES,
    )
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
    if coverage != expected_coverage:
        raise ValueError("Phokis contact coverage drifted: %r" % (coverage,))
    if set(ENGLISH_NAMES) != ids or len(ENGLISH_NAMES) != EXPECTED_TOTAL:
        raise ValueError("Phokis English name coverage drifted")
    if set(ENGLISH_SEATS) != {row["seat"] for row in ROWS}:
        raise ValueError("Phokis English seat coverage drifted")
    validate_ledger()
    return {
        PARENT: {
            "v": 1,
            "parent": PARENT,
            "country": "GR",
            "rows": [dict(row) for row in ROWS],
        }
    }


class AdminBodyParser(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self)
        self.in_body = False
        self.depth = 0
        self.in_paragraph = False
        self.buffer = []
        self.paragraphs = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "div" and values.get("id", "").startswith("post-body-"):
            self.in_body = True
            self.depth = 1
            return
        if self.in_body:
            if tag == "div":
                self.depth += 1
            if tag in ("p", "h1", "h2", "h3", "h4", "li"):
                self.in_paragraph = True
                self.buffer = []
            elif tag == "br" and self.in_paragraph:
                self.buffer.append(" ")

    def handle_endtag(self, tag):
        if not self.in_body:
            return
        if tag in ("p", "h1", "h2", "h3", "h4", "li") and self.in_paragraph:
            value = unicodedata.normalize("NFC", html.unescape(
                "".join(self.buffer))).replace("\xa0", " ")
            value = re.sub(r"\s+", " ", value).strip()
            if value:
                self.paragraphs.append(value)
            self.in_paragraph = False
            self.buffer = []
        if tag == "div":
            self.depth -= 1
            if self.depth == 0:
                self.in_body = False

    def handle_data(self, data):
        if self.in_body and self.in_paragraph:
            self.buffer.append(data)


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
    value = html.unescape(re.sub(r"<[^>]+>", " ", value))
    return re.sub(r"\s+", " ", value).strip()


def check_markers(url, markers):
    content_type, payload = fetch_source(url)
    if "html" not in content_type:
        raise ValueError("source returned a non-HTML response: " + url)
    text = visible_text(payload)
    for marker in markers:
        if marker not in text:
            raise ValueError("source marker drifted at %s: %s" % (url, marker))
    return payload


def check_live_sources():
    content_type, payload = fetch_source(ADMIN)
    if "html" not in content_type:
        raise ValueError("official parish roster returned a non-HTML response")
    parser = AdminBodyParser()
    parser.feed(payload.decode("utf-8", "replace"))
    church_pattern = re.compile(
        r"^(?:Μητροπολιτικός )?Ἱερός (?:Ναός|Νάος) ")
    clergy_prefixes = (
        "Κενή", "Πρεσβ", "Πρωτοπρ", "Πρωτοσύγκελλος", "Ἀρχιμ",
        "Αρχιμ", "Ιεροδ", "Γενικός", "Ἱερομ", "Τηλ", "Ἀρχιερατικός",
    )
    live_pairs = []
    local_seat = None
    for value in parser.paragraphs:
        if "ΑΡΧΙΕΡΑΤΙΚΗ ΠΕΡΙΦΕΡΕΙΑ" in value:
            local_seat = None
        elif church_pattern.match(value):
            live_pairs.append((local_seat, value))
        elif not value.startswith(clergy_prefixes):
            local_seat = value
    expected_pairs = [
        tuple(line.split("|", 3)[1:3])
        for line in PARISH_DATA.strip().splitlines()
    ]
    if len(live_pairs) != 107:
        raise ValueError("official parish roster expected 107 churches, found %d" %
                         len(live_pairs))
    if live_pairs != expected_pairs:
        raise ValueError("official parish roster seat or church order drifted")
    complete_text = " ".join(parser.paragraphs)
    for row in ROWS[:107]:
        if any(phone not in complete_text for phone in row.get("phones", [])):
            raise ValueError("official parish contact drifted: " + row["id"])
    if ("Μπράλλος" in complete_text or "Παλαιοχώρι" in complete_text or
            "Σκλῆθρο" not in complete_text):
        raise ValueError("official parish transfer reconciliation drifted")
    check_markers(CHURCH_OF_GREECE, (
        "Φωκίδος", "Τιμίου Προδρόμου Δεσφίνας", "Προφ. Ηλιού Παρνασσίδος",
        "Βαρνακόβης", "Μεταμορφώσεως Σωτήρος Γαλαξειδίου"))
    check_markers(MONASTIC_ROSTER, (
        "Προφήτου Ηλιού Παρνασσίδος", "Τιμίου Προδρόμου Δεσφίνας",
        "Αγίου Γεωργίου Καλλιθέας", "Κοιμήσεως της Θεοτόκου Βαρνακόβης",
        "Αγίων Νεκταρίου και Φανουρίου", "Αγίων Αυγουστίνου και Σεραφείμ",
        "Κουτσουριωτίσσης", "Παναγίας Παντανάσσης Γραβιάς"))
    check_markers(KOUTSOURIOTISSA_CONTACT, ("22660 22533",))
    check_markers(KOUTSOURIOTISSA_CURRENT, ("ανδρώα", "Κουτσουριώτισσας"))
    check_markers(KOUTSOURIOTISSA_SITE_NOTICE, (
        "δεν ανήκει ούτε εκπροσωπεί", "Κουτσουριωτίσσης"))
    check_markers(GALAXIDI, (
        "Μεταμορφώσεως του Σωτήρος Γαλαξειδίου",
        "να βρεθεί μια καλή αδελφότητα"))
    check_markers(TRANSFER, ("Μπράλου", "Παλαιοχωρίου", "Φθιώτιδος"))
    check_markers(NEKTARIOS_CONTACT, (
        "26340 44391", "info@agiosnektarios-monastery.gr",
        "agnektar@otenet.gr"))
    check_markers(PANTANASSA_DETAIL, (
        "Παναγίας Παντάνασσας", "Ἱερὰ Μητρόπολη Φωκίδος"))
    return 10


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
        print("Phokis live checks passed across %d authority sources" %
              source_count)
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print(
            "Phokis: %d current worship bodies; %d carry public telephone "
            "routes" % (EXPECTED_TOTAL, EXPECTED_PHONE_BODIES)
        )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Phokis: %s" % exc, file=sys.stderr)
        raise SystemExit(1)
