#!/usr/bin/env python3
"""Current named subordinate bodies of Monemvasia and Sparta."""

import argparse
from collections import Counter
from html.parser import HTMLParser
import html
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.request import Request, urlopen

PARENT = "gr-monemvasia"
CHECKED = "2026-11-28"
PARISH_SOURCE = "https://immspartis.gr/gnorimia/enories/"
MONASTERY_SOURCE = "https://immspartis.gr/gnorimia/ierai-monai/"
LEGAL_SOURCE = "https://ecclesiagreece.gr/greek/press/ekklisia/2015_ioulios.pdf"
LEDGER = Path(__file__).resolve().parent / "directory_candidates" / "monemvasia_country.json"

PARISH_DATA = r"""1|Ευαγγ. Θεοτόκου|Σπάρτη
1|Αγ. Νικόλαος|Σπάρτη
1|Αγ. Νίκων|Σπάρτη
1|Αγ. Σπυρίδων|Σπάρτη
1|Αγ. Τριάς|Αγ. Ιωάννης
1|Αγ. Ειρήνη|Αγ. Ειρήνη Μαγούλας
1|Αγ. Ειρήνη|Αγ. Ειρήνη Βάρσοβας
1|Αγ. Παρασκευή|Αμύκλες
1|Κοιμ. Θεοτόκου|Αμύκλες
1|Μεταμόρφωση|Αμύκλες
1|Αγ. Νικόλαος|Αναβρυτή
1|Αγ. Κυριακή|Αφυσσού
1|Αγ. Γεώργιος|Γούναρι
1|Αγ. Γεώργιος|Δαφνί
1|Αγ. Νικόλαος|Καλογωνιά
1|Αγ. Δημήτριος|Καλύβια
1|Αγ. Κων/νος|Καραβάς
1|Προφ. Ηλίας|Λευκόχωμα
1|Αγ. Ταξιάρχες|Λογγάστρα
1|Κοιμ. Θεοτόκου|Μαγούλα
1|Αγ. Γεώργιος|Μυστράς
1|Αγ. Νικόλαος|Παρόρι
1|Αγ. Θεόδωροι|Πικουλιάνικα
1|Υπαπ. Κυρίου|Πλατάνα
1|Ζωοδ. Πηγή|Ριβιώτισσα
1|Αγ. Νικόλαος|Σκούρα
1|Αγ. Νικόλαος|Σουστιάνοι
1|Αγ. Νικόλαος|Συκαράκι
1|Αγ. Τριάς|Τραπεζοντή
1|Αγ. Θεόδωροι|Τρύπη
1|Αγ. Δημήτριος|Τσεραμιό
1|Κοιμ. Θεοτόκου|Χρύσαφα
2|Γεν. Θεοτόκου|Καστόρειο
2|Αγ. Δημήτριος|Αγ. Κων/νος
2|Αγ. Ιωάννης Πρόδρομος|Αγόριανη
2|Αγ. Γεώργιος|Αλευρού
2|Αγ. Νικόλαος|Βεργαδέικα
2|Εισ. Θεοτόκου|Βορδόνια
2|Αγ. Αθανάσιος|Γεωργίτσι
2|Υπαπ. Κυρίου|Γεωργίτσι
2|Αγ. Βαρβάρα|Καστρί
2|Αγ. Νικόλαος|Κυπαρίσσι
2|Προφ. Ηλίας|Λογκανίκος
2|Αγ. Δημήτριος|Παρδάλι
2|Αγ. Κων/νος|Πελλάνα
2|Αγ. Γεώργιος|Περιβόλια
3|Αγ. Τριάς|Σκάλα
3|Άγ. Ταξιάρχαι|Άγ. Ταξιάρχες
3|Ευαγγ. Θεοτόκου|Γράμμουσα
3|Αγ. Νικόλαος|Κροκεές
3|Αγ. Ταξιάρχαι|Λάγιο
3|Αγ. Δημήτριος|Λεήμωνας
3|Αγ. Γεώργιος|Πανηγυρίστρα
3|Υπαπ. Κυρίου|Περιστέρι
3|Αγ. Δημήτριος|Στεφανιά
4|Αγ. Νεκτάριος|Βλαχιώτη
4|Αγ. Ιωάννης Θεολόγος|Αγ. Ιωάννης
4|Αγ. Παντελεήμων|Αστέρι
4|Κοιμ. Θεοτόκου|Γούβες
4|Αγ. Δημήτριος|Γλυκόβρυση
4|Κοιμ. Θεοτόκου|Έλος
4|Αγ. Ανάργυροι|Μακρυνάρα
4|Αγ. Γεώργιος|Μυρτέα
5|Γεν. Χριστού|Μολάοι
5|Ευαγγ. Θεοτόκου|Αγγελώνα
5|Αγ. Δημήτριος|Αγ. Δημήτριος
5|Κοιμ. Θεοτόκου|Απιδέα
5|Αναλ. Χριστού|Ελαία
5|Κοιμ. Θεοτόκου|Γέρακας
5|Κοιμ. Θεοτόκου|Κρεμαστή
5|Αγ. Γεώργιος|Κουπιά
5|Κοιμ. Θεοτόκου|Κυπαρίσσι
5|Προφ. Ηλίας|Λαμπόκαμπος
5|Μεταμ. Σωτήρος|Μεταμόρφωση
5|Αγ. Ταξιάρχαι|Νιάτα
5|Αγ. Δημήτριος|Πάκια
5|Ζωοδ. Πηγή|Ρηχέα
5|Αγ. Δημήτριος|Συκέα
5|Τρεις Ιεράρχαι|Χάρακας
6|Αγ. Γεώργιος|Ασωπός
6|Αγ. Δημήτριος|Παπαδιάνικα
6|Κοιμ Θεοτόκου|Φοινίκι
7|Ελκόμενος Χριστός|Μονεμβασία
7|Αγ. Δημήτριος|Αγ. Δημήτριος Μονεμβασίας
7|Αγ. Ιωανννης Θεολόγος|Αγ. Ιωάννης Μονεμβασίας
7|Αγ. Νικόλαος|Αγ. Νικόλαος Μονεμβασίας
7|Προφ. Ηλίας|Βελλιές
7|Αγ. Κων/νος|Νόμια
8|Αγ. Χαράλαμπος|Ελίκα
8|Παναγ. Μυρτιδιώτισσα|Δαιμονιά
8|Εισ. Θεοτόκου|Κουλέντια
8|Κοιμ. Θεοτόκου|Λιρά
8|Αγ. Τριας|Τάλαντα
9|Αγ. Τριας|Νεάπολη
9|Αγ. Απόστολοι|Αγ. Απόστολοι
9|Αγ. Γεώργιος|Αγ. Γεώργιος
9|Αγ. Νικόλαος|Αγ. Νικόλαος
9|Παναγ. Μυρτιδιώτισσα|Βελανίδια
9|Αγ. Σπυρίδων|Ελαφόνησος
9|Αγ. Δημήτριος|Κάμπος
9|Αγ. Κωνσταντίνος|Καστανιά
9|Αγ. Χαράλαμπος|Λάχι
9|Υπαπ. Κυρίου|Μεσοχώρι
9|Αγ. Αθανάσιος|Παντάνασσα
9|Ευαγγ. Θεοτόκου|Φαρακλό
10|Αγ. Τριας|Ξηροκάμπι
10|Μεταμ. Σωτήρος|Ανθοχώρι
10|Αγ. Δημήτριος|Αρκασάδες
10|Αγ. Γεώργιος|Ανώγεια
10|Αγ. Ιωάννης Πρόδρομος|Βασιλάκι
10|Απ. Πέτρος & Πάυλος|Βασιλική
10|Αγ. Γεώργιος|Γοράνοι
10|Αγ. Γεώργιος|Καμίνια
10|Αγ. Γεώργιος|Λιαντίνα
10|Κοιμ. Θεοτόκου|Παλαιοπαναγιά
10|Αγ. Γεώργιος|Πολοβίτσα
10|Κοιμ. Θεοτόκου|Ποταμιά
10|Κοιμ. Θεοτόκου|Σπαρτιά
11|Κοιμ. Θεοτόκου|Γεράκι
11|Αγ. Ανάργυροι|Αγ. Ανάργυροι
11|Ζωοδόχος Πηγή|Αγριάνοι
11|Κοίμηση Θεοτόκου|Αλεποχώρι
11|Κοίμηση Θεοτόκου|Βρονταμάς
11|Εισόδια Θεοτόκου|Γκοριτσά
11|Κοίμηση Θεοτόκου|Ζαραφώνα
11|Εισόδια Θεοτόκου|Καλλονή
11|Ευαγγελισμός Θεοτόκου|Καρύτσα
11|ΖωοδόχοςΠηγή|Κεφαλάς
12|Γεν. Θεοτόκου|Βρέσθενα
12|Κοίμηση Θεοτόκου|Βαμβακού
12|Αγ. Δημήτριος|Βαρβίτσα
12|Αγ. Γεώργιος|Βασσαράς
12|Αγ. Ταξιάρχαι|Βουτιάνοι
12|Αγ. Ιωάννης|Θεολόγος
12|Αγ. Δημήτριος|Καλύβια Σελλασίας
12|Αγ. Ανδρέας|Καρυές
12|Αγ. Δημήτριος|Κλαδάς
12|Αγ. Νικόλαος|Κοκκινόρραχη
12|Προφ. Ηλίας|Κονιδίτσα
12|Κοιμ. Θεοτόκου|Πολύδροσο
12|Αγία Τριάδα|Σελλασία"""

EXTRA_DATA = r"""Institutional Chapel|Αγ. Ανάργυροι (Γηροκομείου)|Holy Unmercenaries Institutional Chapel at the Sparta Elderly Home|Σπάρτη
Institutional Chapel|Αγ. Παντελεήμων (Ασύλου Ανιάτων)|Saint Panteleimon Institutional Chapel at the Asylum for the Incurably Ill|Μαγούλα
Institutional Chapel|Αγ. Ευστάθιος (Γηροκομείου)|Saint Eustathios Institutional Chapel at the Molaoi Elderly Home|Μολάοι
Institutional Chapel|Αγ. Αθανάσιος (Γηροκομείου)|Saint Athanasius Institutional Chapel at the Neapoli Elderly Home|Νεάπολη
Institutional Chapel|Αγ.Παϊσιος(Γηροκομείου)|Saint Paisios Institutional Chapel at the Elika Elderly Home|Ελίκα
Institutional Chapel|Αγ. Προκόπιος (Κατασκηνώσεων)|Saint Procopius Chapel at the Palaiokastro Camps|Παλαιόκαστρο
Institutional Chapel|Προφήτης Ηλίας (Κατασκηνώσεων)|Prophet Elijah Chapel at the Taygeti Camps|Ταϋγέτη
Pilgrimage Church|Αγ. Νεκτάριος|Saint Nectarios Pilgrimage Church, Sykea|Συκέα
Pilgrimage Church|Αγ. Βασίλειος|Saint Basil Pilgrimage Church, Sparta|Σπάρτη
Military Chapel|Αγ. Ταξιάρχαι|Holy Archangels Military Chapel at KEEM|Κ.Ε.Ε.Μ."""

MONASTIC = [
    ("Monastery", "Ιερά Μονή Αγίων Τεσσαράκοντα Μαρτύρων", "Holy Forty Martyrs Monastery", "", ["27310-26780"], "Τ.Κ. 23100", "Έτος Ιδρύσεως 1600"),
    ("Monastery", "Ιερά Μονή Αγίων Αναργύρων Πάρνωνος", "Holy Unmercenaries Monastery of Parnonas", "Πάρνωνος", ["27310-73225"], "Τ.Θ.74 - Τ.Κ. 23100", "Έτος Ιδρύσεως 13ος αι."),
    ("Monastery", "Ιερά Μονή Ζωοδόχου Πηγής Γόλας", "Life-Giving Spring Monastery of Gola", "Γόλα", ["27310-75298"], "Τ.Θ.74 - Τ.Κ. 23054", "Έτος Ιδρύσεως 1632"),
    ("Monastery", "Ιερά Μονή Ευαγγελιστού Ιωάννου του Θεολόγου Χάρακα", "Monastery of Saint John the Theologian at Charakas", "Χάρακας", [], "Τ.Κ. 23068.", "Έτος Επανασυστάσεως 2020"),
    ("Monastery", "Ιερά Μονή Οσίου Θωμά του εν Μαλεώ", "Monastery of Venerable Thomas of Malea", "Μαλεώ", [], "", "Έτος Ιδρύσεως 1997"),
    ("Monastery", "Ιερά Μονή Κοιμήσεως Θεοτόκου Ζερμπίτσης", "Dormition of the Theotokos Monastery of Zerbitsa", "Ζερμπίτσης", ["27310-35091"], "Τ.Κ. 23054", "Έτος Ιδρύσεως 1639"),
    ("Monastery", "Ιερά Μονή Ζωοδόχου Πηγής Καστρίου", "Life-Giving Spring Monastery of Kastri", "Καστρί", ["27310-57238"], "Τ.Κ. 23059", "Έτος Ιδρύσεως 17ος αι."),
    ("Monastery", "Ιερά Μονή Ευαγγελισμού Θεοτόκου Ιέρακος", "Annunciation of the Theotokos Monastery of Geraki", "Γεράκι", ["6949373510"], "Τ.Κ. 23068", "Έτος Ιδρύσεως 19ος αι."),
    ("Metochion", "Ιερά Μονή Παναγίας Φανερωμένης", "Panagia Faneromeni Metochion", "", ["27310-21781"], "Τ.Κ. 23100", "Έτος Ιδρύσεως 19ος αι."),
    ("Monastery", "Ι. Μονή Αγίου Ιωάννου Χρυσάφων (Συντζάφι)", "Saint John Monastery of Chrysafoi (Syntzafi)", "Χρύσαφα", [], "", ""),
    ("Monastery", "Ι. Μονή Βρεσθενίτισσας", "Panagia Vresthenitissa Monastery", "Βρέσθενα", [], "", ""),
    ("Monastery", "Ι. Μονή Ζωοδόχου Πηγής Ταϋγέτης", "Life-Giving Spring Monastery of Taygeti", "Ταϋγέτη", [], "", ""),
    ("Monastery", "Ι. Μονή Κούμπαρη", "Panagia Eleousa Koumpari Monastery", "Κούμπαρη", [], "", ""),
    ("Monastery", "Ι. Μονή Προφήτου Ηλιού Γεωργιτσίου", "Prophet Elijah Monastery of Georgitsi", "Γεωργίτσι", [], "", ""),
    ("Monastery", "Ι. Μονή Ρεματιανής", "Panagia Rematiani Monastery", "Ρεματιανή", [], "", ""),
]

DEDICATIONS = {
    "Ευαγγ. Θεοτόκου": "Annunciation of the Theotokos", "Αγ. Νικόλαος": "Saint Nicholas",
    "Αγ. Νίκων": "Saint Nikon", "Αγ. Σπυρίδων": "Saint Spyridon",
    "Αγ. Τριάς": "Holy Trinity", "Αγ. Τριας": "Holy Trinity", "Αγία Τριάδα": "Holy Trinity",
    "Αγ. Ειρήνη": "Saint Irene", "Αγ. Παρασκευή": "Saint Paraskevi",
    "Κοιμ. Θεοτόκου": "Dormition of the Theotokos", "Κοιμ Θεοτόκου": "Dormition of the Theotokos",
    "Κοίμηση Θεοτόκου": "Dormition of the Theotokos", "Μεταμόρφωση": "Transfiguration of the Saviour",
    "Μεταμ. Σωτήρος": "Transfiguration of the Saviour", "Αγ. Κυριακή": "Saint Kyriaki",
    "Αγ. Γεώργιος": "Saint George", "Αγ. Δημήτριος": "Saint Demetrius",
    "Αγ. Κων/νος": "Saint Constantine", "Αγ. Κωνσταντίνος": "Saint Constantine",
    "Προφ. Ηλίας": "Prophet Elijah", "Αγ. Ταξιάρχες": "Holy Archangels",
    "Αγ. Ταξιάρχαι": "Holy Archangels", "Άγ. Ταξιάρχαι": "Holy Archangels",
    "Υπαπ. Κυρίου": "Meeting of the Lord", "Ζωοδ. Πηγή": "Life-Giving Spring",
    "Ζωοδόχος Πηγή": "Life-Giving Spring", "ΖωοδόχοςΠηγή": "Life-Giving Spring",
    "Αγ. Θεόδωροι": "Holy Theodores", "Γεν. Θεοτόκου": "Nativity of the Theotokos",
    "Αγ. Ιωάννης Πρόδρομος": "Saint John the Forerunner", "Αγ. Ιωάννης Θεολόγος": "Saint John the Theologian",
    "Αγ. Ιωανννης Θεολόγος": "Saint John the Theologian", "Αγ. Ιωάννης": "Saint John",
    "Αγ. Βαρβάρα": "Saint Barbara", "Αγ. Αθανάσιος": "Saint Athanasius",
    "Αγ. Ανάργυροι": "Holy Unmercenaries", "Γεν. Χριστού": "Nativity of Christ",
    "Αναλ. Χριστού": "Ascension of Christ", "Τρεις Ιεράρχαι": "Three Holy Hierarchs",
    "Ελκόμενος Χριστός": "Christ Elkomenos", "Παναγ. Μυρτιδιώτισσα": "Panagia Myrtidiotissa",
    "Εισ. Θεοτόκου": "Entry of the Theotokos", "Εισόδια Θεοτόκου": "Entry of the Theotokos",
    "Ευαγγελισμός Θεοτόκου": "Annunciation of the Theotokos", "Αγ. Απόστολοι": "Holy Apostles",
    "Απ. Πέτρος & Πάυλος": "Apostles Peter and Paul", "Αγ. Νεκτάριος": "Saint Nectarios",
    "Αγ. Παντελεήμων": "Saint Panteleimon", "Αγ. Χαράλαμπος": "Saint Charalambos",
    "Αγ. Ανδρέας": "Saint Andrew",
}
TRANSLIT = str.maketrans({
    "Α":"A","Β":"V","Γ":"G","Δ":"D","Ε":"E","Ζ":"Z","Η":"I","Θ":"Th","Ι":"I","Κ":"K","Λ":"L","Μ":"M","Ν":"N","Ξ":"X","Ο":"O","Π":"P","Ρ":"R","Σ":"S","Τ":"T","Υ":"Y","Φ":"F","Χ":"Ch","Ψ":"Ps","Ω":"O",
    "α":"a","β":"v","γ":"g","δ":"d","ε":"e","ζ":"z","η":"i","θ":"th","ι":"i","κ":"k","λ":"l","μ":"m","ν":"n","ξ":"x","ο":"o","π":"p","ρ":"r","σ":"s","ς":"s","τ":"t","υ":"y","φ":"f","χ":"ch","ψ":"ps","ω":"o",
})
PLACES = {
    "Σπάρτη": "Sparta", "Αγ. Ιωάννης": "Agios Ioannis", "Αγ. Ειρήνη Μαγούλας": "Agia Irini Magoulas",
    "Αγ. Ειρήνη Βάρσοβας": "Agia Irini Varsovas", "Αγ. Κων/νος": "Agios Konstantinos",
    "Άγ. Ταξιάρχες": "Agioi Taxiarches", "Αγ. Ανάργυροι": "Agioi Anargyroi",
    "Αγ. Δημήτριος": "Agios Dimitrios",
    "Αγ. Απόστολοι": "Agioi Apostoloi", "Αγ. Γεώργιος": "Agios Georgios",
    "Αγ. Νικόλαος": "Agios Nikolaos", "Αγ. Δημήτριος Μονεμβασίας": "Agios Dimitrios, Monemvasia",
    "Αγ. Ιωάννης Μονεμβασίας": "Agios Ioannis, Monemvasia", "Αγ. Νικόλαος Μονεμβασίας": "Agios Nikolaos, Monemvasia",
    "Κ.Ε.Ε.Μ.": "KEEM", "Πάρνωνος": "Parnonas", "Γόλα": "Gola", "Χάρακας": "Charakas",
    "Μαλεώ": "Malea", "Ζερμπίτσης": "Zerbitsa", "Καστρί": "Kastri", "Γεράκι": "Geraki",
    "Χρύσαφα": "Chrysafoi", "Βρέσθενα": "Vresthena", "Ταϋγέτη": "Taygeti",
    "Κούμπαρη": "Koumpari", "Γεωργίτσι": "Georgitsi", "Ρεματιανή": "Rematiani",
    "Λευκόχωμα": "Lefkochoma", "Γκοριτσά": "Goritsa",
}

def romanize(value):
    text = unicodedata.normalize("NFD", value)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    for old, new in (("ου", "ou"), ("ΟΥ", "OU"), ("Ου", "Ou"), ("αι", "ai"),
                     ("ει", "ei"), ("οι", "oi"), ("αυ", "av"), ("ευ", "ev")):
        text = text.replace(old, new)
    return text.translate(TRANSLIT)

def place(value):
    return PLACES.get(value, romanize(value))

def parsed_parishes():
    return [(int(region), dedication, seat)
            for region, dedication, seat in
            (line.split("|") for line in PARISH_DATA.splitlines())]

PARISHES = parsed_parishes()

def make_row(number, rank, name, local, seat="", sources=None, phones=None, address=None, founded=None):
    sources = sources or [PARISH_SOURCE]
    row = {"id": "gr-monemvasia-%03d" % number, "parent": PARENT,
           "kind": "monastery" if rank in ("Monastery", "Metochion") else "parish",
           "rank": rank, "name": name, "local": local, "country": "GR",
           "sources": list(sources), "cite": list(sources), "checked": CHECKED}
    if seat: row["seat"] = place(seat)
    if phones:
        row["phones"] = list(phones)
        row["contact_sources"] = [sources[0]]
        row["contact_checked"] = CHECKED
    if address: row["address"] = [address]
    if founded: row["founded"] = [founded]
    return row

def make_rows():
    rows = []
    for region, dedication, seat in PARISHES:
        rows.append(make_row(len(rows) + 1, "Parish Church",
                             DEDICATIONS[dedication] + " Parish Church, " + place(seat),
                             dedication + " - " + seat, seat))
    for line in EXTRA_DATA.splitlines():
        rank, local, name, seat = line.split("|")
        rows.append(make_row(len(rows) + 1, rank, name, local + " - " + seat, seat))
    for rank, local, name, seat, phones, address, founded in MONASTIC:
        rows.append(make_row(len(rows) + 1, rank, name, local, seat,
                             [MONASTERY_SOURCE], phones, address, founded))
    return rows

ROWS = make_rows()
ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS if row.get("seat")}

def summary():
    ranks = Counter(row["rank"] for row in ROWS)
    return {PARENT: len(ROWS), "total": len(ROWS), "parish_churches": ranks["Parish Church"],
            "institutional_chapels": ranks["Institutional Chapel"],
            "pilgrimage_churches": ranks["Pilgrimage Church"], "military_chapels": ranks["Military Chapel"],
            "monasteries": ranks["Monastery"], "metochia": ranks["Metochion"],
            "phone_bodies": sum(bool(row.get("phones")) for row in ROWS),
            "public_phone_values": sum(len(row.get("phones", [])) for row in ROWS),
            "email_bodies": 0, "public_email_values": 0, "body_owned_sites": 0,
            "contact_bodies": sum(bool(row.get("phones")) for row in ROWS),
            "address_bodies": sum(bool(row.get("address")) for row in ROWS)}

def build():
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if ledger["checked"] != CHECKED or ledger["published_summary"] != summary():
        raise ValueError("candidate ledger summary or date drifted")
    if Counter(region for region, _, _ in PARISHES) != {1:32, 2:14, 3:9, 4:8, 5:16, 6:3, 7:6, 8:5, 9:12, 10:13, 11:10, 12:13}:
        raise ValueError("parish district roster drifted")
    if len(ROWS) != 166 or len(set(row["id"] for row in ROWS)) != len(ROWS):
        raise ValueError("row total or stable IDs drifted")
    if any(not row.get("local") or not row.get("name") for row in ROWS):
        raise ValueError("missing local or English identity")
    if any(row["cite"] != row["sources"] for row in ROWS):
        raise ValueError("citation drifted from sources")
    expected = {"Parish Church":141, "Institutional Chapel":7, "Pilgrimage Church":2,
                "Military Chapel":1, "Monastery":14, "Metochion":1}
    if Counter(row["rank"] for row in ROWS) != expected:
        raise ValueError("rank totals drifted")
    if (summary()["phone_bodies"], summary()["public_phone_values"], summary()["address_bodies"]) != (7, 7, 8):
        raise ValueError("contact or address totals drifted")
    return {PARENT: {"v": 1, "parent": PARENT, "country": "GR", "rows": ROWS}}

class OfficialTables(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_h3=False; self.heading_parts=[]; self.heading=""; self.in_table=False
        self.in_row=False; self.in_cell=False; self.cell_parts=[]; self.row=[]; self.rows=[]
    def handle_starttag(self, tag, attrs):
        if tag=="h3": self.in_h3=True; self.heading_parts=[]
        if tag=="table": self.in_table=True
        if self.in_table and tag=="tr": self.in_row=True; self.row=[]
        if self.in_row and tag=="td": self.in_cell=True; self.cell_parts=[]
    def handle_data(self, data):
        if self.in_h3: self.heading_parts.append(data)
        if self.in_cell: self.cell_parts.append(data)
    def handle_endtag(self, tag):
        if tag=="h3" and self.in_h3:
            self.heading=" ".join("".join(self.heading_parts).split()); self.in_h3=False
        if tag=="td" and self.in_cell:
            self.row.append(" ".join("".join(self.cell_parts).split())); self.in_cell=False
        if tag=="tr" and self.in_row:
            if any(self.row): self.rows.append((self.heading, self.row))
            self.in_row=False
        if tag=="table": self.in_table=False

def fetch_text(url):
    request = Request(url, headers={"User-Agent":"Mozilla/5.0 Plithos directory source audit"})
    with urlopen(request, timeout=60) as response:
        if "html" not in response.headers.get("Content-Type", "").lower():
            raise ValueError("source did not return HTML: " + url)
        return response.read().decode("utf-8", "replace")

def live_parishes(page):
    parser=OfficialTables(); parser.feed(page)
    region_names=["Α’","Β’","Γ’","Δ’","Ε’","ΣΤ’","Ζ’","Η’","Θ’","Ι’","ΙΑ’","ΙΒ’"]
    result=[]
    for heading,row in parser.rows:
        if ("ΑΡΧΙΕΡΑΤΙΚΗ ΠΕΡΙΦΕΡΕΙΑ" not in heading or len(row)<2
                or row[0] in ("ΙΕΡΟΙ ΝΑΟΙ","ΙΕΡΟΣ ΝΑΟΣ") or not row[0] or not row[1]):
            continue
        result.append((region_names.index(heading.split()[0])+1,row[0],row[1]))
    return result

def check_live():
    parish_page=fetch_text(PARISH_SOURCE)
    if live_parishes(parish_page)!=PARISHES:
        raise ValueError("live parish district tables changed")
    normalized=" ".join(html.unescape(re.sub(r"<[^>]+>"," ",parish_page)).split())
    for line in EXTRA_DATA.splitlines():
        _rank,local,_name,seat=line.split("|")
        if local not in normalized or seat not in normalized:
            raise ValueError("live extra church changed: " + local)
    monastery_page=fetch_text(MONASTERY_SOURCE)
    monastery_text=" ".join(html.unescape(re.sub(r"<[^>]+>"," ",monastery_page)).split())
    for _rank,local,_name,_seat,phones,_address,founded in MONASTIC:
        if local not in monastery_text:
            raise ValueError("live monastic identity changed: " + local)
        for phone in phones:
            if phone not in monastery_text:
                raise ValueError("live monastery telephone changed: " + phone)
        if founded and founded not in monastery_text:
            raise ValueError("live monastery founding text changed: " + founded)
    return len(PARISHES),len(MONASTIC)

def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--check",action="store_true")
    parser.add_argument("--dump",action="store_true"); parser.add_argument("--check-live",action="store_true")
    args=parser.parse_args()
    try:
        data=build()
        if args.check_live:
            parishes,monastic=check_live()
            print("Monemvasia live checks passed: %d parish rows, %d monastic rows, and current extra churches" % (parishes,monastic))
        print(json.dumps(data if args.dump else summary(),ensure_ascii=False,indent=2))
    except Exception as exc:
        print("Monemvasia check failed: %s" % exc,file=sys.stderr); return 1
    return 0

if __name__=="__main__":
    raise SystemExit(main())
