#!/usr/bin/env python3
"""Validate the current Thebes, Livadeia, and Aulis directory branch.

The 2019 Church of Greece regulation fixes the parish and shrine baseline.
The current diocesan telephone directories control current names, phones,
additional churches, and the active monastic roster.

    python tools/directory_thebes_country.py --check
"""

import argparse
import concurrent.futures
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIRECTORY = ROOT / "data" / "directory.v1.json"
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" / "thebes_country.json"
)
PARENT = "gr-thebes"
CHECKED = "2026-11-28"
ADMIN = (
    "https://ecclesiagreece.gr/greek/press/ekklisia/2020_january.pdf"
)
PARISH_CONTACT = "https://www.imtl.gr/?page_id=3660"
MONASTIC_CONTACT = "https://www.imtl.gr/?page_id=3907"
PARISH_READER = "https://r.jina.ai/http://www.imtl.gr/?page_id=3660"
MONASTIC_READER = "https://r.jina.ai/http://www.imtl.gr/?page_id=3907"
ADMIN_SHA256 = (
    "f9b6d27c601e41c39469c94114855eb898b43cf1c132379d9e28f96f3f78c074"
)
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"


# sequence|Greek seat|Greek dedication|English dedication|source class|rank|phones
PARISH_DATA = r"""
001|Λιβαδειά|Εισοδίων της Θεοτόκου|Entrance of the Theotokos|parish|Metropolitan Cathedral|+30 22610 28660
002|Λιβαδειά|Αγίου Γεωργίου|Saint George|parish|Parish Church|+30 22610 28535
003|Λιβαδειά|Αγίου Νικολάου|Saint Nicholas|parish|Parish Church|+30 22610 28508
004|Λιβαδειά|Αγίου Παντελεήμονος|Saint Panteleimon|parish|Parish Church|+30 22610 29433
005|Λιβαδειά|Ευαγγελισμού της Θεοτόκου|Annunciation of the Theotokos|parish|Parish Church|+30 22610 28068
006|Λιβαδειά|Αγίας Παρασκευής|Saint Paraskevi|parish|Parish Church|+30 22610 22833
007|Αγία Άννα|Οσίου Σεραφείμ|Venerable Seraphim|parish|Parish Church|
008|Άγιος Ανδρέας|Αγίου Ανδρέου|Saint Andrew|parish|Parish Church|
009|Άγιος Βλάσιος|Μεταμορφώσεως του Σωτήρος|Transfiguration of the Savior|parish|Parish Church|
010|Άγιος Γεώργιος|Αγίου Γεωργίου|Saint George|parish|Parish Church|+30 22610 43234
011|Άγιος Δημήτριος|Αγίου Δημητρίου|Saint Demetrius|parish|Parish Church|+30 22610 97396
012|Άγιος Θωμάς|Γενεσίου της Θεοτόκου|Nativity of the Theotokos|parish|Parish Church|+30 22620 37151
013|Άγιος Σπυρίδων|Αγίου Σπυρίδωνος|Saint Spyridon|parish|Parish Church|+30 22610 32911
014|Αγία Τριάδα|Αγίας Τριάδος|Holy Trinity|parish|Parish Church|+30 22610 94094
015|Ακόντιο|Τιμίου Προδρόμου|Saint John the Forerunner|parish|Parish Church|
016|Ακραίφνιο|Αγίου Γεωργίου|Saint George|parish|Parish Church|+30 22680 31292
017|Αλίαρτος|Αγίων Κωνσταντίνου και Ελένης|Saints Constantine and Helen|parish|Parish Church|+30 22680 22868
018|Αλίαρτος|Αγίου Χαραλάμπους|Saint Charalambos|parish|Parish Church|+30 22680 23777
019|Αλαλκομεναί|Αγίου Νικολάου|Saint Nicholas|parish|Parish Church|
020|Αλυκή|Υπαπαντής του Κυρίου|Presentation of the Lord|parish|Parish Church|
021|Αμπελοχώρι|Αναλήψεως του Κυρίου|Ascension of the Lord|parish|Parish Church|+30 22620 28198
022|Ανάληψη|Αναλήψεως του Κυρίου|Ascension of the Lord|parish|Parish Church|+30 22610 25355
023|Αράχωβα|Εισοδίων της Θεοτόκου|Entrance of the Theotokos|parish|Parish Church|+30 22670 31208
024|Αράχωβα|Αγίου Γεωργίου|Saint George|parish|Parish Church|+30 22670 31241
025|Άρμα|Αγίου Αθανασίου|Saint Athanasius|parish|Parish Church|+30 22620 71212
026|Άσκρη|Κοιμήσεως της Θεοτόκου|Dormition of the Theotokos|parish|Parish Church|+30 22620 67646
027|Άσπρα Σπίτια (Παραλία Διστόμου)|Αναλήψεως του Κυρίου|Ascension of the Lord|parish|Parish Church|+30 22670 43077
028|Ασωπία|Αγίου Δημητρίου|Saint Demetrius|parish|Parish Church|+30 22620 95252 ext. 213
029|Βάγια|Αγίας Τριάδος|Holy Trinity|parish|Parish Church|+30 22620 61266
030|Βάγια|Αγίου Αθανασίου|Saint Athanasius|parish|Parish Church|+30 69561 14128
031|Βαθύ|Αγίου Ιωάννου Καλυβίτου|Saint John Kalybites|parish|Parish Church|+30 22210 32777
032|Βαθύ|Αγίου Χριστοφόρου|Saint Christopher|parish|Parish Church|+30 22210 74109
033|Δαύλεια|Αγίων Αναργύρων|Holy Unmercenaries|parish|Parish Church|+30 22610 52292
034|Δαύλεια|Προφήτου Ηλιού|Prophet Elijah|parish|Parish Church|+30 22610 52100
035|Δάφνη|Παμμεγίστων Ταξιαρχών|Holy Archangels|parish|Parish Church|
036|Δήλεσι-Πλάκα Δηλεσίου|Μεταμορφώσεως του Σωτήρος|Transfiguration of the Savior|parish|Parish Church|
037|Δήλεσι-Πλάκα Δηλεσίου|Ζωοδόχου Πηγής|Life-giving Spring|parish|Parish Church|
038|Διόνυσος|Οσίου Σεραφείμ|Venerable Seraphim|parish|Parish Church|
039|Δίστομον|Αγίου Νικολάου|Saint Nicholas|parish|Parish Church|+30 22670 22688
040|Δομβραίνα|Αγίου Νικολάου|Saint Nicholas|parish|Parish Church|+30 22640 22110
041|Δροσιά|Αγίου Γεωργίου|Saint George|parish|Parish Church|+30 22210 98235
042|Δροσιά|Μεταμορφώσεως του Σωτήρος|Transfiguration of the Savior|parish|Parish Church|+30 22210 98129
043|Ελεών|Αγίου Γεωργίου|Saint George|parish|Parish Church|+30 22620 71459
044|Ελικών|Αγίου Νικολάου|Saint Nicholas|parish|Parish Church|
045|Ελλοπία|Αγίας Παρασκευής|Saint Paraskevi|parish|Parish Church|
046|Ευαγγελίστρια|Κοιμήσεως της Θεοτόκου|Dormition of the Theotokos|parish|Parish Church|
047|Θεσπιές|Αγίου Δημητρίου|Saint Demetrius|parish|Parish Church|+30 22620 65848
048|Θήβα|Αγίων Θεοδώρων|Holy Theodores|parish|Parish Church|+30 22620 27768
049|Θήβα|Αγίου Αθανασίου|Saint Athanasius|parish|Parish Church|+30 22620 29520
050|Θήβα|Αγίου Γεωργίου|Saint George|parish|Parish Church|+30 22620 27791
051|Θήβα|Αγίου Δημητρίου (Μεγάλη Παναγία)|Saint Demetrius, Great Panagia|parish|Parish Church|+30 22620 27663
052|Θήβα|Αγίων Κωνσταντίνου και Ελένης|Saints Constantine and Helen|parish|Parish Church|+30 22620 29625
053|Θήβα|Κοιμήσεως της Θεοτόκου|Dormition of the Theotokos|parish|Metropolitan Church|+30 22620 29573
054|Θήβα|Αγίων Νικολάου και Ρούφου|Saints Nicholas and Rufus|parish|Parish Church|+30 22620 26139
055|Θήβα|Αγίων Πέτρου και Παύλου|Saints Peter and Paul|parish|Parish Church|
056|Θήβα|Αγίου Νικολάου του Νέου (Τάχι)|Saint Nicholas the New of Tachi|parish|Parish Church|+30 22620 24282
057|Θίσβη|Αγίου Χαραλάμπους|Saint Charalambos|parish|Parish Church|+30 22640 22239
058|Θούριον|Ευαγγελισμού της Θεοτόκου|Annunciation of the Theotokos|parish|Parish Church|
059|Καλλιθέα|Αγίου Γεωργίου|Saint George|parish|Parish Church|+30 22620 94331
060|Καλοχώρι|Αγίων Κωνσταντίνου και Ελένης|Saints Constantine and Helen|parish|Parish Church|+30 22210 31752
061|Παντείχι|Αγίου Γεωργίου|Saint George|parish|Parish Church|+30 22210 31508
062|Καπαρέλλι|Αγίου Παντελεήμονος|Saint Panteleimon|parish|Parish Church|+30 22620 85416
063|Καρυά|Κοιμήσεως της Θεοτόκου|Dormition of the Theotokos|parish|Parish Church|+30 22610 33565
064|Κάστρο|Προφήτου Ηλιού|Prophet Elijah|parish|Parish Church|+30 69422 04758
065|Κλειδί|Αγίου Ιωάννου Θεολόγου|Saint John the Theologian|parish|Parish Church|+30 22620 37043
066|Κόκκινο|Αγίας Τριάδος|Holy Trinity|parish|Parish Church|+30 22680 31705
067|Κορώνεια|Αγίου Νικολάου|Saint Nicholas|parish|Parish Church|+30 22610 98253
068|Κυριάκι|Τιμίου Προδρόμου|Saint John the Forerunner|parish|Parish Church|+30 22670 51117
069|Λαφύστι|Αγίου Νικολάου|Saint Nicholas|parish|Parish Church|
070|Λεοντάρι|Προφήτου Ηλιού|Prophet Elijah|parish|Parish Church|
071|Λεύκτρα|Μεταμορφώσεως του Σωτήρος|Transfiguration of the Savior|parish|Parish Church|+30 22620 91177
072|Λουκίσια|Αγίου Αθανασίου|Saint Athanasius|parish|Parish Church|+30 22210 96149
073|Λούτσι|Αγίου Ιωάννου Χρυσοστόμου|Saint John Chrysostom|parish|Parish Church|+30 22610 91165
074|Μάζι|Αγίων Κωνσταντίνου και Ελένης|Saints Constantine and Helen|parish|Parish Church|+30 22680 23145
075|Μαυρόγεια|Γενεσίου της Θεοτόκου|Nativity of the Theotokos|parish|Parish Church|
076|Μαυρομμάτι|Ευαγγελισμού της Θεοτόκου|Annunciation of the Theotokos|parish|Parish Church|+30 22620 67793
077|Μαυρονέρι|Αγίου Γεωργίου|Saint George|parish|Parish Church|+30 22610 52178
078|Μελισσοχώρι|Αγίας Τριάδος|Holy Trinity|parish|Parish Church|+30 22620 98156
079|Μουρίκι|Αγίου Αθανασίου|Saint Athanasius|parish|Parish Church|
080|Νέο Κόκκινο|Αγίου Ιωάννου|Saint John the Forerunner|parish|Parish Church|
081|Νεοχωράκι|Αγίας Κυριακής|Saint Kyriaki|parish|Parish Church|+30 22620 94155
082|Νεοχώρι|Κοιμήσεως της Θεοτόκου|Dormition of the Theotokos|parish|Parish Church|
083|Ξηρονομή|Γενεσίου της Θεοτόκου|Nativity of the Theotokos|parish|Parish Church|+30 22640 41077
084|Οινόφυτα|Αγίου Σπυρίδωνος|Saint Spyridon|parish|Parish Church|+30 22620 94155
085|Ορχομενός|Κοιμήσεως της Θεοτόκου (Παναγία Σκριπού)|Dormition of the Theotokos, Panagia Skripou|parish|Parish Church|+30 22610 32211,+30 22610 33593
086|Ορχομενός|Ευαγγελιστού Λουκά|Evangelist Luke|parish|Parish Church|+30 22610 33597
087|Οινόη|Αναλήψεως του Κυρίου|Ascension of the Lord|parish|Parish Church|+30 22620 58967
088|Παραλία Αυλίδος|Αγίου Δημητρίου|Saint Demetrius|parish|Parish Church|+30 22210 32932
089|Παραλία Αυλίδος|Αγίας Σκέπης|Protection of the Theotokos|parish|Parish Church|
090|Παραλία Αυλίδος|Αγίας Κυριακής|Saint Kyriaki|parish|Parish Church|+30 22210 38523
091|Παύλος|Αγίου Αθανασίου|Saint Athanasius|parish|Parish Church|+30 22610 91237
092|Πλαταιές|Αγίου Νικολάου|Saint Nicholas|parish|Parish Church|
093|Πέρα Χωριό|Αγίου Γεωργίου|Saint George|parish|Parish Church|+30 22610 29958
094|Πέτρα|Αγίων Πέτρου και Παύλου|Saints Peter and Paul|parish|Parish Church|
095|Πάνακτος|Αγίου Παντελεήμονος|Saint Panteleimon|parish|Parish Church|
096|Πλατανάκι|Αγίας Παρασκευής|Saint Paraskevi|parish|Parish Church|+30 22620 96338
097|Πρόδρομος|Τιμίου Προδρόμου|Saint John the Forerunner|parish|Parish Church|+30 69783 85157
098|Προσήλιον|Αγίου Αθανασίου|Saint Athanasius|parish|Parish Church|
099|Πύλη|Κοιμήσεως της Θεοτόκου|Dormition of the Theotokos|parish|Parish Church|+30 22630 31719
100|Πύργος|Αγίας Τριάδος|Holy Trinity|parish|Parish Church|
101|Ρωμέικο|Αγίου Δημητρίου|Saint Demetrius|parish|Parish Church|+30 22610 80631
102|Σκούρτα|Κοιμήσεως της Θεοτόκου|Dormition of the Theotokos|parish|Parish Church|+30 22630 31195
103|Στείρι|Κοιμήσεως της Θεοτόκου|Dormition of the Theotokos|parish|Parish Church|
104|Στεφάνη|Αγίας Τριάδος|Holy Trinity|parish|Parish Church|
105|Σχηματάρι|Παμμεγίστων Ταξιαρχών|Holy Archangels|parish|Parish Church|+30 22620 59421
106|Σωληνάρι|Μεταμορφώσεως του Σωτήρος|Transfiguration of the Savior|parish|Parish Church|+30 22680 51334
107|Τανάγρα|Αγίου Αντωνίου|Saint Anthony|parish|Parish Church|+30 22620 55230
108|Τσουκαλάδες|Αγίας Παρασκευής|Saint Paraskevi|parish|Parish Church|+30 22610 21204
109|Ύπατο|Αγίων Κωνσταντίνου και Ελένης|Saints Constantine and Helen|parish|Parish Church|+30 22620 71662
110|Υψηλάντης|Κοιμήσεως της Θεοτόκου|Dormition of the Theotokos|parish|Parish Church|
111|Φάρος|Ευαγγελισμού της Θεοτόκου|Annunciation of the Theotokos|parish|Parish Church|+30 22210 32601
112|Χαιρώνεια|Κοιμήσεως της Θεοτόκου|Dormition of the Theotokos|parish|Parish Church|+30 22610 95623
113|Αγία Παρασκευή|Αγίων Κωνσταντίνου και Ελένης|Saints Constantine and Helen|church|Church|
114|Θήβα|Ευαγγελιστού Λουκά|Evangelist Luke|shrine|Shrine|+30 22620 28647
115|Λιβαδειά|Αγίου Ρηγίνου|Saint Reginus|shrine|Shrine|+30 22610 80088
"""


# sequence|Greek seat|Greek dedication|English dedication|rank|phones
MONASTIC_DATA = r"""
001|Αλίαρτος|Αγίου Γεωργίου|Saint George|Monastery|+30 22680 22789
002|Ασωπία|Προφήτου Ηλιού (Τσάτσαρι)|Prophet Elijah of Tsatsari|Monastery|+30 69723 03073
003|Δομβραίνα|Μακαριωτίσσης|Panagia Makariotissa|Monastery|+30 22640 22237
004|Διόνυσος|Αγίου Νικολάου Καμπιών|Saint Nicholas of Kampia|Monastery|+30 69831 10411
005|Ζάλτσα|Αγίων Θεοδώρων|Holy Theodores|Monastery|
006|Κορώνεια|Κοιμήσεως της Θεοτόκου Κορωνείας|Dormition of the Theotokos of Koroneia|Monastery|
007|Λαφύστι|Τιμίου Προδρόμου|Saint John the Forerunner|Monastery|+30 22610 80752
008|Πρόδρομος|Οσίου Σεραφείμ|Venerable Seraphim|Monastery|+30 69757 89129
009|Στείρι|Οσίου Λουκά|Venerable Luke|Monastery|+30 22670 22228,+30 22670 21305
010|Ύπατο|Μεταμορφώσεως του Σωτήρος (Σαγμάτα)|Transfiguration of the Savior of Sagmatas|Monastery|+30 22610 97122,+30 22610 97156
011|Ασωπία|Γενεσίου της Θεοτόκου - Προστασίας των Χριστιανών|Nativity of the Theotokos and Protection of Christians|Convent|+30 22620 95462
012|Ακραίφνιο-Κόκκινο|Γενεθλίου της Θεοτόκου Πελαγίας|Nativity of the Theotokos of Pelagia|Convent|+30 22610 35135
013|Ανάληψη|Αγίου Νικολάου Μπισμπαρδάκι|Saint Nicholas Bismbardaki|Convent|
014|Βάγια|Τιμίου Σταυρού|Precious Cross|Convent|+30 22620 62265
015|Βάγια|Αγίου Ιωάννου του Θεολόγου (Μαζαράκι)|Saint John the Theologian of Mazaraki|Convent|+30 22620 61572
016|Δαύλεια|Ιερουσαλήμ|Jerusalem|Convent|+30 22610 52230
017|Ευαγγελίστρια|Ευαγγελισμού της Θεοτόκου|Annunciation of the Theotokos|Convent|+30 22680 22332
018|Κορώνεια|Αγίας Παρασκευής|Saint Paraskevi|Convent|+30 22610 43292
019|Νεοχωράκι Θηβών|Αγίας Παρασκευής|Saint Paraskevi|Convent|+30 22620 25488
020|Πάνακτος|Αγίων Νηπίων|Holy Innocents|Convent|+30 22630 51580
021|Πλαταιές|Αγίας Τριάδος|Holy Trinity|Convent|+30 22620 98841,+30 22620 98842
022|Υψηλάντης|Αγίου Νικολάου|Saint Nicholas|Convent|+30 22680 51201
023|Χαιρώνεια|Παναγίας του Μύρου (Λυκούρεση)|Panagia of Myron of Lykouresi|Convent|+30 22610 95235
024|Άγιος Γεώργιος|Αγίας Σκέπης - Αγίων Αναργύρων|Protection of the Theotokos and Holy Unmercenaries|Convent|
025|Νεοχώρι|Ζωοδόχου Πηγής|Life-giving Spring|Convent|+30 22620 65441
026|Θήβα|Αγίου Νεκταρίου|Saint Nectarios|Hesychasterion|+30 22620 94482
027|Κλειδί Σχηματαρίου|Η Μήτηρ του Ηγαπημένου|Mother of the Beloved|Hesychasterion|+30 22620 37470
028|Σκούρτα|Αναλήψεως Κυρίου|Ascension of the Lord|Hesychasterion|+30 22620 58731,+30 22620 58732
"""


SEAT_OVERRIDES = {
    "Λιβαδειά": "Livadeia",
    "Θήβα": "Thebes",
    "Άσπρα Σπίτια (Παραλία Διστόμου)": "Aspra Spitia",
    "Δήλεσι-Πλάκα Δηλεσίου": "Dilesi-Plaka Dilesiou",
    "Παραλία Αυλίδος": "Paralia Aulidos",
    "Νεοχωράκι Θηβών": "Neochoraki, Thebes",
    "Κλειδί Σχηματαρίου": "Kleidi, Schimatari",
}


def parse_table(text, width, label):
    result = []
    for number, line in enumerate(text.strip().splitlines(), 1):
        parts = [part.strip() for part in line.split("|")]
        if len(parts) != width:
            raise ValueError("%s row %d has %d fields" % (
                label, number, len(parts)))
        result.append(parts)
    return result


def plain(value):
    return "".join(
        character for character in unicodedata.normalize("NFD", value)
        if unicodedata.category(character) != "Mn"
    )


def transliterate(value):
    if value in SEAT_OVERRIDES:
        return SEAT_OVERRIDES[value]
    value = plain(value).lower()
    for source, target in (
            ("γγ", "ng"), ("γκ", "gk"), ("μπ", "mp"),
            ("ντ", "nt"), ("ου", "ou"), ("αι", "ai"),
            ("ει", "ei"), ("οι", "oi"), ("τσ", "ts"),
            ("τζ", "tz"), ("αυ", "av"), ("ευ", "ev")):
        value = value.replace(source, target)
    letters = {
        "α": "a", "β": "v", "γ": "g", "δ": "d", "ε": "e",
        "ζ": "z", "η": "i", "θ": "th", "ι": "i", "κ": "k",
        "λ": "l", "μ": "m", "ν": "n", "ξ": "x", "ο": "o",
        "π": "p", "ρ": "r", "σ": "s", "ς": "s", "τ": "t",
        "υ": "y", "φ": "f", "χ": "ch", "ψ": "ps", "ω": "o",
    }
    value = "".join(letters.get(character, character) for character in value)
    return " ".join(word[:1].upper() + word[1:] for word in value.split())


def slug(value):
    value = transliterate(value).lower()
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value or "body"


def phone_values(value):
    return [part.strip() for part in value.split(",") if part.strip()]


def parish_name(dedication, rank, seat):
    if rank == "Metropolitan Cathedral":
        return "%s Metropolitan Cathedral in %s" % (dedication, seat)
    if rank == "Metropolitan Church":
        return "%s Metropolitan Church in %s" % (dedication, seat)
    if rank == "Parish Church":
        return "%s Parish Church in %s" % (dedication, seat)
    return "%s %s in %s" % (dedication, rank, seat)


def parish_local(dedication, rank, seat):
    if rank in ("Metropolitan Cathedral", "Metropolitan Church"):
        prefix = "Ιερός Μητροπολιτικός Ναός"
    elif rank == "Shrine":
        prefix = "Ιερό Προσκύνημα"
    else:
        prefix = "Ιερός Ναός"
    return "%s %s %s" % (prefix, dedication, seat)


def build_rows():
    rows = []
    for (sequence, local_seat, local_dedication, dedication,
         source_class, rank, phones_text) in parse_table(
            PARISH_DATA, 7, "parish"):
        number = int(sequence)
        seat = transliterate(local_seat)
        sources = [PARISH_CONTACT]
        if source_class != "church":
            sources.insert(0, ADMIN)
        row = {
            "id": "gr-thebes-%s-%s-%s" % (
                sequence, slug(seat), slug(dedication)),
            "parent": PARENT,
            "kind": "parish",
            "rank": rank,
            "name": parish_name(dedication, rank, seat),
            "local": parish_local(local_dedication, rank, local_seat),
            "seat": seat,
            "country": "GR",
            "dedication": dedication,
            "address": [local_seat, "Βοιωτία, Ελλάδα"],
            "sources": sources,
            "cite": list(sources),
            "checked": CHECKED,
        }
        phones = phone_values(phones_text)
        if phones:
            row["phones"] = phones
            row["contact_sources"] = [PARISH_CONTACT]
            row["contact_checked"] = CHECKED
        rows.append(row)
        if number != len(rows):
            raise ValueError("parish sequence is not contiguous")
    for (sequence, local_seat, local_dedication, dedication,
         rank, phones_text) in parse_table(MONASTIC_DATA, 6, "monastic"):
        seat = transliterate(local_seat)
        row = {
            "id": "gr-thebes-monastic-%s-%s-%s" % (
                sequence, slug(seat), slug(dedication)),
            "parent": PARENT,
            "kind": "monastery",
            "rank": rank,
            "name": "%s %s in %s" % (dedication, rank, seat),
            "local": "Ιερά Μονή %s %s" % (
                local_dedication, local_seat),
            "seat": seat,
            "country": "GR",
            "dedication": dedication,
            "address": [local_seat, "Βοιωτία, Ελλάδα"],
            "sources": [MONASTIC_CONTACT],
            "cite": [MONASTIC_CONTACT],
            "checked": CHECKED,
        }
        if rank == "Hesychasterion":
            row["local"] = "Ιερό Ησυχαστήριο %s %s" % (
                local_dedication, local_seat)
        phones = phone_values(phones_text)
        if phones:
            row["phones"] = phones
            row["contact_sources"] = [MONASTIC_CONTACT]
            row["contact_checked"] = CHECKED
        rows.append(row)
    return rows


ROWS = build_rows()
ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}


def validate_url(value, label):
    if not isinstance(value, str) or not value.startswith("https://"):
        raise ValueError("%s carries a non-HTTPS URL" % label)


def clean(source):
    item = dict(source)
    for key in ("sources", "cite", "address", "phones",
                "contact_sources"):
        if key in item:
            item[key] = list(item[key])
    for source_url in item.get("sources") or []:
        validate_url(source_url, item.get("id"))
    if not item.get("sources") or len(item["sources"]) > 3:
        raise ValueError("%s must carry one to three sources" % item.get("id"))
    if item.get("cite") != item.get("sources"):
        raise ValueError("%s citations drifted from sources" % item.get("id"))
    phones = item.get("phones") or []
    if len(phones) != len(set(phones)):
        raise ValueError("%s repeats a phone value" % item.get("id"))
    if phones:
        if item.get("contact_sources") not in (
                [PARISH_CONTACT], [MONASTIC_CONTACT]):
            raise ValueError("%s lacks contact provenance" % item.get("id"))
        if item.get("contact_checked") != CHECKED:
            raise ValueError("%s contact date drifted" % item.get("id"))
    text = json.dumps(item, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("%s carries forbidden punctuation" % item.get("id"))
    return item


def validate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("countries") != ["GR"] or
            ledger.get("parent") != PARENT or
            ledger.get("checked") != CHECKED):
        raise ValueError("Thebes candidate ledger header drifted")
    expected = {
        PARENT: 143,
        "total": 143,
        "regulated_parishes": 112,
        "current_additional_churches": 1,
        "shrines": 2,
        "monasteries": 10,
        "convents": 15,
        "hesychasteria": 3,
        "parish_kind_rows": 115,
        "monastery_kind_rows": 28,
        "contact_bodies": 108,
        "phone_bodies": 108,
        "public_phone_values": 113,
        "email_bodies": 0,
        "body_owned_sites": 0,
        "address_bodies": 143,
    }
    if ledger.get("published_summary") != expected:
        raise ValueError("Thebes candidate ledger summary drifted")
    if ledger.get("held_summary") != {
            "candidate_records": 3,
            "exact_named_held_bodies": 3,
            "unbounded_groups": 0,
    }:
        raise ValueError("Thebes held summary drifted")
    if len(ledger.get("candidates") or []) != 3:
        raise ValueError("Thebes held candidates drifted")
    for field in ("sources", "candidates", "decisions"):
        entries = ledger.get(field) or []
        for entry in entries:
            urls = entry.get("sources") or []
            if not urls or len(urls) > 3:
                raise ValueError("Thebes ledger entry lacks one to three sources")
            for url in urls:
                validate_url(url, "Thebes ledger")
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("Thebes ledger carries forbidden punctuation")


def validate_public_collisions(rows):
    public = json.loads(PUBLIC_DIRECTORY.read_text(encoding="utf-8"))
    root_rows = public.get("rows") or []
    root_ids = {row.get("id") for row in root_rows}
    if PARENT not in root_ids:
        raise ValueError("the Thebes parent is absent from the directory")
    row_ids = {row["id"] for row in rows}
    collisions = sorted(row_ids & root_ids)
    if collisions:
        raise ValueError("Thebes ids collide with root rows: %r" % collisions)
    expected_spec = {
        "url": "/data/directory/gr-thebes.v1.json",
        "count": len(rows),
        "country": "GR",
    }
    published_spec = (public.get("branches") or {}).get(PARENT)
    if published_spec is not None and published_spec != expected_spec:
        raise ValueError("the indexed Thebes branch differs from this module")
    branch_path = ROOT / "data" / "directory" / "gr-thebes.v1.json"
    if branch_path.exists():
        existing = json.loads(branch_path.read_text(encoding="utf-8"))
        expected = {
            "v": 1,
            "parent": PARENT,
            "rows": rows,
            "country": "GR",
        }
        if existing != expected:
            raise ValueError("the existing Thebes branch differs from this module")


def build():
    result = [clean(row) for row in ROWS]
    ids = [row["id"] for row in result]
    if len(result) != 143 or len(ids) != len(set(ids)):
        raise ValueError("Thebes must publish 143 unique bodies")
    if Counter(row["kind"] for row in result) != {
            "parish": 115, "monastery": 28}:
        raise ValueError("Thebes body-kind counts drifted")
    expected_ranks = {
        "Metropolitan Cathedral": 1,
        "Metropolitan Church": 1,
        "Parish Church": 110,
        "Church": 1,
        "Shrine": 2,
        "Monastery": 10,
        "Convent": 15,
        "Hesychasterion": 3,
    }
    if Counter(row["rank"] for row in result) != expected_ranks:
        raise ValueError("Thebes rank counts drifted")
    phone_bodies = sum(bool(row.get("phones")) for row in result)
    phone_values_count = sum(len(row.get("phones") or []) for row in result)
    if phone_bodies != 108 or phone_values_count != 113:
        raise ValueError("Thebes phone coverage drifted")
    if sum(bool(row.get("address")) for row in result) != 143:
        raise ValueError("Thebes locality coverage drifted")
    validate_ledger()
    validate_public_collisions(result)
    return {PARENT: {
        "v": 1,
        "parent": PARENT,
        "rows": result,
        "country": "GR",
    }}


def fetch(url, accept):
    request = Request(url, headers={
        "User-Agent": "Mozilla/5.0 Plithos directory verification",
        "Accept": accept,
    })
    with urlopen(request, timeout=60) as response:
        return response.read(), response.headers.get("Content-Type", "")


def check_live():
    payload, content_type = fetch(ADMIN, "application/pdf")
    if "pdf" not in content_type.lower() or hashlib.sha256(
            payload).hexdigest() != ADMIN_SHA256:
        raise ValueError("the Church of Greece regulation changed")
    expectations = {
        PARISH_READER: (
            "Τηλέφωνα Ιερών Ναών", "ΑΓΙΑ ΑΝΝΑ", "ΧΑΙΡΩΝΕΙΑ"),
        MONASTIC_READER: (
            "Τηλέφωνα Ιερών Μονών", "ΑΓΙΟΥ ΝΕΚΤΑΡΙΟΥ", "ΣΚΟΥΡΤΑ"),
    }

    def inspect(item):
        url, markers = item
        page, _ = fetch(url, "text/plain,text/markdown,text/html")
        text = page.decode("utf-8", "replace")
        for marker in markers:
            if marker not in text:
                raise ValueError("%s lacks marker %r" % (url, marker))
        return url

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        checked = list(pool.map(inspect, sorted(expectations.items())))
    return 1 + len(checked)


def summary(contributions):
    rows = contributions[PARENT]["rows"]
    return {
        "worship_bodies": len(rows),
        "parish_kind": sum(row["kind"] == "parish" for row in rows),
        "monastery_kind": sum(row["kind"] == "monastery" for row in rows),
        "with_phone": sum(bool(row.get("phones")) for row in rows),
        "phone_values": sum(len(row.get("phones") or []) for row in rows),
        "with_address": sum(bool(row.get("address")) for row in rows),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        contributions = build()
        live_count = check_live() if args.check_live else 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("Thebes directory check failed: %s" % exc, file=sys.stderr)
        return 1
    result = summary(contributions)
    if args.json:
        print(json.dumps({"summary": result, "contributions": contributions},
                         ensure_ascii=False, indent=2))
    else:
        print(
            "Thebes, Livadeia, and Aulis: %d bodies; %d parish-kind; "
            "%d monastic; %d carry phones with %d public values" % (
                result["worship_bodies"], result["parish_kind"],
                result["monastery_kind"], result["with_phone"],
                result["phone_values"])
        )
        if args.check_live:
            print("Thebes live checks passed: %d source documents" % live_count)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
