#!/usr/bin/env python3
"""Current named bodies of the Metropolis of Thera, Amorgos and the Islands."""

import argparse
from collections import Counter
import html
import json
from pathlib import Path
import re
import sys
from urllib.request import Request, urlopen


PARENT = "gr-thera"
CHECKED = "2026-11-28"
REGULATION = (
    "https://ecclesiagreece.gr/greek/press/ekklisia/2019_iounios.pdf"
)
RECOGNITION = (
    "https://ecclesiagreece.gr/greek/press/"
    "ekklisia/2015_avgoustos_septembrios.pdf"
)
OFFICIAL = "https://imthiras.gr/"
MONASTERIES = (
    "https://imthiras.gr/category/"
    "%CE%BC%CE%BF%CE%BD%CE%AD%CF%82/"
)
KARTERADOS = "https://karterados.gr/"
KALAMIOTISSA = (
    "https://imthiras.gr/%CE%B7-%CE%B1%CE%BD%CE%AC%CF%86%CE%B7-"
    "%CF%84%CE%AF%CE%BC%CE%B7%CF%83%CE%B5-%CF%84%CE%B7%CE%BD-"
    "%CF%80%CE%B1%CE%BD%CE%B1%CE%B3%CE%AF%CE%B1-%CF%84%CE%B7%CE%BD-"
    "%CE%BA%CE%B1%CE%BB%CE%B1%CE%BC%CE%B9%CF%8E/"
)
LEDGER = (
    Path(__file__).resolve().parent /
    "directory_candidates" / "thera_country.json"
)
FORBIDDEN = "\u2013\u2014\u2018\u2019\u201c\u201d"


PARISH_DATA = r"""
fira-presentation|Ὑπαπαντῆς τοῦ Κυρίου|Presentation of the Lord|Φηρά|Fira|Metropolitan Cathedral|before 1871|old
akrotiri-theodosia|Ἁγίας Θεοδοσίας|Saint Theodosia|Ἀκρωτήρι|Akrotiri|Parish Church|before 1871|old
vothon-holy-trinity|Ἁγίας Τριάδος|Holy Trinity|Βόθων|Vothon|Parish Church|before 1871|old
emporeio-annunciation|Εὐαγγελισμοῦ τῆς Θεοτόκου|Annunciation of the Theotokos|Ἐμπορεῖο|Emporeio|Parish Church|1614|old
vourvoulos-eustratios|Ἁγίου Εὐστρατίου|Saint Eustratios|Βουρβούλος|Vourvoulos|Parish Church|before 1871|old
exo-gonia-charalambos|Ἁγίου Χαραλάμπους|Saint Charalambos|Ἔξω Γωνιά|Exo Gonia|Parish Church|before 1871|old
imerovigli-entry|Εἰσοδίων τῆς Θεοτόκου|Entry of the Theotokos into the Temple|Ἡμεροβίγλι|Imerovigli|Parish Church|before 1871|old
kamari-myrtidiotissa|Παναγίας Μυρτιδιωτίσσης|Panagia Myrtidiotissa|Καμάρι|Kamari|Parish Church|2015|new
karterados-ascension|Ἀναλήψεως τοῦ Κυρίου|Ascension of the Lord|Καρτεράδος|Karterados|Parish Church|before 1871|old
kontochori-eustathios|Ἁγίου Εὐσταθίου|Saint Eustathios|Κοντοχώρι|Kontochori|Parish Church|before 1871|old
megalochori-entry|Εἰσοδίων τῆς Θεοτόκου|Entry of the Theotokos into the Temple|Μεγαλοχώρι|Megalochori|Parish Church|before 1871|old
messaria-demetrios|Ἁγίου Δημητρίου|Saint Demetrios|Μεσαριά|Messaria|Parish Church|before 1871|old
oia-akathist|Παναγίας τοῦ Ἀκαθίστου|Panagia of the Akathist Hymn|Οἴα|Oia|Parish Church|before 1871|old
oia-george|Ἁγίου Γεωργίου|Saint George|Οἴα|Oia|Parish Church|before 1871|old
pyrgos-entry|Εἰσοδίων τῆς Θεοτόκου|Entry of the Theotokos into the Temple|Πύργος|Pyrgos, Thera|Parish Church|before 1871|old
firostefani-gerasimos|Ἁγίου Γερασίμου|Saint Gerasimos|Φηροστεφάνι|Firostefani|Parish Church|before 1871|old
mesa-gonia-holy-trinity|Ἁγίας Τριάδος|Holy Trinity|Μέσα Γωνιά|Mesa Gonia|Parish Church|before 1871|old
ios-annunciation|Εὐαγγελισμοῦ τῆς Θεοτόκου|Annunciation of the Theotokos|Ἴος|Ios|Parish Church|before 1871|old
ios-entry|Εἰσοδίων τῆς Θεοτόκου|Entry of the Theotokos into the Temple|Ἴος|Ios|Parish Church|before 1871|old
anafi-nicholas|Ἁγίου Νικολάου|Saint Nicholas|Ἀνάφη|Anafi|Parish Church|before 1871|old
therasia-constantine-helen|Ἁγίων Κωνσταντίνου καί Ἑλένης|Saints Constantine and Helen|Μανωλάς Θηρασίας|Manolas, Therasia|Parish Church|before 1871|old
therasia-demetrios|Ἁγίου Δημητρίου|Saint Demetrios|Ποταμιά Θηρασίας|Potamia, Therasia|Parish Church|before 1871|old
amorgos-dormition|Κοιμήσεως τῆς Θεοτόκου|Dormition of the Theotokos|Χώρα Ἀμοργοῦ|Chora, Amorgos|Parish Church|before 1871|old
arkesini-onouphrios|Ἁγίου Ὀνουφρίου|Saint Onouphrios|Ἀρκεσίνη|Arkesini|Parish Church|before 1871|old
vroutsis-spyridon|Ἁγίου Σπυρίδωνος|Saint Spyridon|Βρούτσης|Vroutsis|Parish Church|before 1871|old
tholaria-unmercenaries|Ἁγίων Ἀναργύρων|Holy Unmercenaries|Θολάρια|Tholaria|Parish Church|before 1871|old
katapola-george|Ἁγίου Γεωργίου|Saint George|Κατάπολα|Katapola|Parish Church|before 1871|old
lagkada-sophia|Ἁγίας Σοφίας|Saint Sophia|Λαγκάδα|Lagkada, Amorgos|Parish Church|before 1871|old
potamos-ascension|Ἀναλήψεως τοῦ Σωτῆρος|Ascension of the Savior|Ποταμός|Potamos, Amorgos|Parish Church|before 1871|old
koufonisia-george|Ἁγίου Γεωργίου|Saint George|Κουφονήσια|Koufonisia|Parish Church|before 1871|old
irakleia-entry|Εἰσοδίων τῆς Θεοτόκου|Entry of the Theotokos into the Temple|Ἡρακλειά|Irakleia|Parish Church|before 1871|old
schinoussa-entry|Εἰσοδίων τῆς Θεοτόκου|Entry of the Theotokos into the Temple|Σχοινούσα|Schinoussa|Parish Church|before 1871|old
donousa-holy-cross|Τιμίου Σταυροῦ|Holy Cross|Δονούσα|Donousa|Parish Church|before 1871|old
"""


def parish_from_line(line):
    (slug, local_dedication, dedication, local_seat, seat, rank, founded,
     source_key) = line.split("|", 7)
    sources = [REGULATION]
    if source_key == "old":
        sources.insert(0, RECOGNITION)
    local_rank = "Ἱερός Μητροπολιτικός Ναός" if rank == "Metropolitan Cathedral" else "Ἱερός Ενοριακός Ναός"
    row = {
        "id": "gr-thera-" + slug,
        "parent": PARENT,
        "kind": "parish",
        "rank": rank,
        "name": "%s %s, %s" % (dedication, rank, seat),
        "local": "%s %s %s" % (local_rank, local_dedication, local_seat),
        "seat": seat,
        "country": "GR",
        "dedication": dedication,
        "founded": founded,
        "sources": sources,
        "cite": list(sources),
        "checked": CHECKED,
    }
    if slug == "karterados-ascension":
        row["site"] = KARTERADOS
        row["emails"] = ["pkglykogalousa@gmail.com"]
        row["contact_sources"] = [KARTERADOS]
        row["contact_checked"] = CHECKED
    return row


ROWS = [
    parish_from_line(line) for line in PARISH_DATA.strip().splitlines()
]


def body(slug, local, name, seat, dedication, rank, kind, sources,
         founded=None):
    row = {
        "id": "gr-thera-" + slug,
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
    if founded:
        row["founded"] = founded
    return row


ROWS.extend([
    body(
        "panagia-episkopi-shrine",
        "Ιερό Προσκύνημα Παναγίας Επισκοπής Μέσα Γωνιάς",
        "Panagia Episkopi Shrine, Mesa Gonia", "Mesa Gonia",
        "Panagia Episkopi", "Shrine", "parish", [REGULATION]),
    body(
        "holy-cross-perissa-shrine",
        "Ιερό Προσκύνημα Τιμίου Σταυρού Περίσσης",
        "Holy Cross Shrine, Perissa", "Perissa", "Holy Cross",
        "Shrine", "parish", [REGULATION]),
    body(
        "saint-nicholas-imerovigli-monastery",
        "Ιερά Μονή Αγίου Νικολάου Ημεροβιγλίου",
        "Saint Nicholas Monastery, Imerovigli", "Imerovigli",
        "Saint Nicholas", "Monastery", "monastery",
        [RECOGNITION, MONASTERIES], "1651"),
    body(
        "hozoviotissa-monastery",
        "Ιερά Μονή Παναγίας Χοζοβιωτίσσης Αμοργού",
        "Panagia Hozoviotissa Monastery, Amorgos", "Chora, Amorgos",
        "Panagia Hozoviotissa", "Monastery", "monastery",
        [RECOGNITION, MONASTERIES], "1088"),
    body(
        "prophet-elijah-monastery",
        "Ιερά Μονή Προφήτου Ηλιού Θήρας",
        "Prophet Elijah Monastery, Thera", "Pyrgos, Thera",
        "Prophet Elijah", "Monastery", "monastery",
        [RECOGNITION, MONASTERIES], "1711"),
    body(
        "panagia-kalamiotissa-metochion",
        "Ιερά Μονή Παναγίας Καλαμιωτίσσης Ανάφης",
        "Panagia Kalamiotissa Monastery Metochion, Anafi", "Anafi",
        "Panagia Kalamiotissa", "Monastery Metochion", "monastery",
        [KALAMIOTISSA]),
])


ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}


def summary():
    ranks = Counter(row["rank"] for row in ROWS)
    return {
        PARENT: len(ROWS),
        "total": len(ROWS),
        "parishes": sum(row["rank"] in (
            "Metropolitan Cathedral", "Parish Church") for row in ROWS),
        "shrines": ranks["Shrine"],
        "monasteries": ranks["Monastery"],
        "monastic_metochia": ranks["Monastery Metochion"],
        "phone_bodies": sum(bool(row.get("phones")) for row in ROWS),
        "phone_values": sum(len(row.get("phones", [])) for row in ROWS),
        "email_bodies": sum(bool(row.get("emails")) for row in ROWS),
        "body_owned_sites": sum(bool(row.get("site")) for row in ROWS),
        "address_bodies": sum(bool(row.get("address")) for row in ROWS),
        "rank_counts": dict(sorted(ranks.items())),
    }


def build():
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("parent") != PARENT or
            ledger.get("country") != "GR" or
            ledger.get("checked") != CHECKED or
            ledger.get("published_summary") != summary()):
        raise ValueError("candidate ledger header or summary drifted")
    if len(ROWS) != 39 or len({row["id"] for row in ROWS}) != 39:
        raise ValueError("Thera row total or IDs drifted")
    expected_ranks = {
        "Metropolitan Cathedral": 1,
        "Monastery": 3,
        "Monastery Metochion": 1,
        "Parish Church": 32,
        "Shrine": 2,
    }
    if Counter(row["rank"] for row in ROWS) != expected_ranks:
        raise ValueError("Thera rank totals drifted")
    public = json.loads(
        (Path(__file__).resolve().parent.parent / "data" / "directory.v1.json")
        .read_text(encoding="utf-8"))
    public_ids = {row.get("id") for row in public.get("rows", [])}
    if PARENT not in public_ids:
        raise ValueError("Thera parent is absent from the public directory")
    for row in ROWS:
        row_id = row.get("id")
        if not row_id.startswith("gr-thera-") or row_id in public_ids:
            raise ValueError("invalid or colliding row ID: %s" % row_id)
        for field in ("name", "local", "seat", "country", "rank", "kind"):
            if not row.get(field):
                raise ValueError("%s lacks %s" % (row_id, field))
        if row.get("country") != "GR" or row.get("parent") != PARENT:
            raise ValueError("%s is grouped incorrectly" % row_id)
        sources = row.get("sources") or []
        if (row.get("cite") != sources or not sources or len(sources) > 3 or
                not all(url.startswith("https://") for url in sources)):
            raise ValueError("%s has invalid provenance" % row_id)
        has_contact = bool(
            row.get("phones") or row.get("emails") or row.get("site"))
        if has_contact:
            if (not row.get("contact_sources") or
                    row.get("contact_checked") != CHECKED):
                raise ValueError("%s has an unbounded contact" % row_id)
        elif row.get("contact_sources") or row.get("contact_checked"):
            raise ValueError("%s has contact metadata without a contact" % row_id)
        if any(character in json.dumps(row, ensure_ascii=False)
               for character in FORBIDDEN):
            raise ValueError("%s carries forbidden punctuation" % row_id)
    candidates = ledger.get("candidates") or []
    candidate_ids = [row.get("candidate_id") for row in candidates]
    if len(candidate_ids) != len(set(candidate_ids)) or len(candidates) < 4:
        raise ValueError("Thera candidate ledger is incomplete")
    return {
        PARENT: {"v": 1, "parent": PARENT, "country": "GR", "rows": ROWS}
    }


def fetch(url, expected_type):
    request = Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 Plithos directory source audit"},
    )
    with urlopen(request, timeout=60) as response:
        content_type = (response.headers.get("Content-Type") or "").lower()
        if expected_type not in content_type:
            raise ValueError("source returned the wrong type: " + url)
        body = response.read()
    if len(body) < 10000:
        raise ValueError("source response is unexpectedly short: " + url)
    return body


def plain(body):
    value = body.decode("utf-8", "replace")
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", value)).split())


def check_live():
    fetch(REGULATION, "pdf")
    fetch(RECOGNITION, "pdf")
    pages = {
        OFFICIAL: plain(fetch(OFFICIAL, "html")),
        MONASTERIES: plain(fetch(MONASTERIES, "html")),
        KARTERADOS: plain(fetch(KARTERADOS, "html")),
        KALAMIOTISSA: plain(fetch(KALAMIOTISSA, "html")),
    }
    markers = {
        OFFICIAL: ("ΘΗΡΑΣ", "ΑΜΟΡΓΟΥ"),
        MONASTERIES: ("ΜΟΝΕΣ", "Χοζοβιωτίσσης", "Νικολάου"),
        KARTERADOS: ("Καρτεράδο", "Γλυκογαλούσα"),
        KALAMIOTISSA: ("Καλαμιώτισσα", "Μετόχι", "Προφήτου Ηλιού"),
    }
    for url, expected in markers.items():
        if not all(marker in pages[url] for marker in expected):
            raise ValueError("live authority page changed: " + url)
    return 6


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    parser.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        data = build()
        if args.check_live:
            count = check_live()
            print("Thera live checks passed across %d authority sources" % count)
        print(json.dumps(data if args.dump else summary(),
                         ensure_ascii=False, indent=2))
    except Exception as exc:
        print("Thera check failed: %s" % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
