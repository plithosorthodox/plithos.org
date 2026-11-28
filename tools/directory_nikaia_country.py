#!/usr/bin/env python3
"""Current named bodies of the Metropolis of Nikaia."""

import argparse
from collections import Counter
import html
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote
from urllib.request import Request, urlopen


PARENT = "gr-nikaia"
CHECKED = "2026-11-28"
REGULATION = (
    "https://ecclesiagreece.gr/greek/press/ekklisia/"
    "2019_avgoustos_septembrios.pdf"
)
REGULATION_MIRROR = (
    "https://www.e-nomothesia.gr/kat-ekklesia-thriskeia/"
    "kanonismoi-ieras-sunodou/"
    "kanonismos-ieras-sunodou-ekklesias-1559-1183-2019.html"
)
GAZETTE = (
    "https://www.patt.gov.gr/wp-content/uploads/2015/09/"
    "%CE%91%CF%80%CE%BF%CF%86.-267-%CE%A6%CE%95%CE%9A.pdf"
)
CATHEDRAL = (
    "https://ecclesiagreece.gr/greek/press/efimerios/"
    "efimerios_2008_ioulios.pdf"
)
CURRENT = (
    "https://ecclesiagreece.gr/ecclesiajoomla/index.php/el/"
    "metropoleis/nikaias"
)
OSIA_XENI = "https://linktr.ee/osiaxeni"
LEDGER = (
    Path(__file__).resolve().parent /
    "directory_candidates" / "nikaia_country.json"
)
FORBIDDEN = "\u2013\u2014\u2018\u2019\u201c\u201d"


def parish(row_id, local, name, seat, dedication, address=None,
           founded=None, phones=None, emails=None, site=None,
           contact_source=None, cathedral=False):
    sources = [REGULATION]
    if address or founded:
        sources.append(GAZETTE)
    if cathedral:
        sources.append(CATHEDRAL)
    if site == OSIA_XENI:
        sources.append(OSIA_XENI)
    row = {
        "id": row_id, "parent": PARENT, "kind": "parish",
        "rank": "Metropolitan Cathedral" if cathedral else "Parish Church",
        "name": name, "local": local, "seat": seat, "country": "GR",
        "dedication": dedication, "sources": sources,
        "cite": list(sources), "checked": CHECKED,
    }
    if address:
        row["address"] = [address]
    if founded:
        row["founded"] = founded
    if phones:
        row["phones"] = list(phones)
    if emails:
        row["emails"] = list(emails)
    if site:
        row["site"] = site
    if phones or emails or site:
        row["contact_sources"] = [contact_source or CURRENT]
        row["contact_checked"] = CHECKED
    return row


ROWS = [
    parish(
        "gr-nikaia-nikaia-saint-nicholas",
        "Ιερός Ναός Αγίου Νικολάου Νικαίας",
        "Saint Nicholas Metropolitan Cathedral, Nikaia", "Nikaia",
        "Saint Nicholas", "Παναγή Τσαλδάρη 58",
        "1933", cathedral=True),
    parish(
        "gr-nikaia-nikaia-venerable-xenia",
        "Ιερός Ναός Οσίας Ξένης Νικαίας",
        "Venerable Xenia Parish Church, Nikaia", "Nikaia",
        "Venerable Xenia", "Κύπρου 52", "1939",
        phones=["+30 210 4913880"], emails=["inosxenis@gmail.com"],
        site=OSIA_XENI, contact_source=OSIA_XENI),
    parish(
        "gr-nikaia-nikaia-saint-george",
        "Ιερός Ναός Αγίου Γεωργίου Νικαίας",
        "Saint George Parish Church, Nikaia", "Nikaia", "Saint George",
        "Γρεβενών και Προύσης", "1925"),
    parish(
        "gr-nikaia-nikaia-holy-apostles",
        "Ιερός Ναός Αγίων Αποστόλων Νικαίας",
        "Holy Apostles Parish Church, Nikaia", "Nikaia", "Holy Apostles",
        "Ηφαίστου και Νέστορος", "1934"),
    parish(
        "gr-nikaia-nikaia-holy-trinity",
        "Ιερός Ναός Αγίας Τριάδος Νικαίας",
        "Holy Trinity Parish Church, Nikaia", "Nikaia", "Holy Trinity",
        "Τερψιθέας και Όθωνος", "1932"),
    parish(
        "gr-nikaia-nikaia-nativity-theotokos",
        "Ιερός Ναός Γενεσίου της Θεοτόκου Νικαίας",
        "Nativity of the Theotokos Parish Church, Nikaia", "Nikaia",
        "Nativity of the Theotokos", "Καραϊσκάκη 1", "1934"),
    parish(
        "gr-nikaia-nikaia-annunciation",
        "Ιερός Ναός Ευαγγελιστρίας Νικαίας",
        "Annunciation of the Theotokos Parish Church, Nikaia", "Nikaia",
        "Annunciation of the Theotokos"),
    parish(
        "gr-nikaia-nikaia-dormition",
        "Ιερός Ναός Κοιμήσεως της Θεοτόκου Νικαίας",
        "Dormition of the Theotokos Parish Church, Nikaia", "Nikaia",
        "Dormition of the Theotokos"),
    parish(
        "gr-nikaia-nikaia-three-hierarchs",
        "Ιερός Ναός Τριών Ιεραρχών Νικαίας",
        "Three Holy Hierarchs Parish Church, Nikaia", "Nikaia",
        "Three Holy Hierarchs"),
    parish(
        "gr-nikaia-nikaia-saint-john-chrysostom",
        "Ιερός Ναός Αγίου Ιωάννου Χρυσοστόμου Νικαίας",
        "Saint John Chrysostom Parish Church, Nikaia", "Nikaia",
        "Saint John Chrysostom"),
    parish(
        "gr-nikaia-nikaia-saint-christopher",
        "Ιερός Ναός Αγίου Χριστοφόρου Νικαίας",
        "Saint Christopher Parish Church, Nikaia", "Nikaia",
        "Saint Christopher"),
    parish(
        "gr-nikaia-keratsini-saint-george",
        "Ιερός Ναός Αγίου Γεωργίου Κερατσινίου",
        "Saint George Parish Church, Keratsini", "Keratsini",
        "Saint George", "Καισαρείας και Κρήνης", "1914"),
    parish(
        "gr-nikaia-keratsini-panagia-blachernae",
        "Ιερός Ναός Παναγίας Βλαχερνών Κερατσινίου",
        "Panagia of Blachernae Parish Church, Keratsini", "Keratsini",
        "Panagia of Blachernae", "Πλατεία Βλαχερνών",
        "1938"),
    parish(
        "gr-nikaia-keratsini-saint-panteleimon",
        "Ιερός Ναός Αγίου Παντελεήμονος Κερατσινίου",
        "Saint Panteleimon Parish Church, Keratsini", "Keratsini",
        "Saint Panteleimon"),
    parish(
        "gr-nikaia-keratsini-saint-euthymius",
        "Ιερός Ναός Αγίου Ευθυμίου Κερατσινίου",
        "Saint Euthymius Parish Church, Keratsini", "Keratsini",
        "Saint Euthymius", "Βύρωνος 77", "1933"),
    parish(
        "gr-nikaia-keratsini-saint-anthony",
        "Ιερός Ναός Αγίου Αντωνίου Κερατσινίου",
        "Saint Anthony Parish Church, Keratsini", "Keratsini",
        "Saint Anthony"),
    parish(
        "gr-nikaia-perama-saint-nicholas",
        "Ιερός Ναός Αγίου Νικολάου Περάματος",
        "Saint Nicholas Parish Church, Perama", "Perama", "Saint Nicholas"),
    parish(
        "gr-nikaia-perama-saint-george",
        "Ιερός Ναός Αγίου Γεωργίου Περάματος",
        "Saint George Parish Church, Perama", "Perama", "Saint George",
        "Λεωφόρος Δημοκρατίας 26", "1927"),
    parish(
        "gr-nikaia-perama-panagia-giatrissa",
        "Ιερός Ναός Παναγίας Γιάτρισσας Περάματος",
        "Panagia Giatrissa Parish Church, Perama", "Perama",
        "Panagia Giatrissa"),
    parish(
        "gr-nikaia-perama-prophet-elijah",
        "Ιερός Ναός Προφήτου Ηλιού Περάματος",
        "Prophet Elijah Parish Church, Perama", "Perama", "Prophet Elijah"),
    parish(
        "gr-nikaia-perama-transfiguration",
        "Ιερός Ναός Θείας Μεταμορφώσεως του Κυρίου Περάματος",
        "Transfiguration of the Lord Parish Church, Perama", "Perama",
        "Transfiguration of the Lord",
        "Λεωφόρος Δημοκρατίας 433", "1945"),
    parish(
        "gr-nikaia-perama-saint-paraskevi",
        "Ιερός Ναός Αγίας Παρασκευής Περάματος",
        "Saint Paraskevi Parish Church, Perama", "Perama", "Saint Paraskevi"),
    parish(
        "gr-nikaia-aigaleo-holy-cross",
        "Ιερός Ναός Υψώσεως Τιμίου Σταυρού Αιγάλεω",
        "Exaltation of the Holy Cross Parish Church, Aigaleo", "Aigaleo",
        "Exaltation of the Holy Cross", "Νικολάου Πλαστήρα 2", "1935"),
    parish(
        "gr-nikaia-aigaleo-saint-spyridon",
        "Ιερός Ναός Αγίου Σπυρίδωνος Αιγάλεω",
        "Saint Spyridon Parish Church, Aigaleo", "Aigaleo", "Saint Spyridon",
        "Θηβών και Παλαιάς Καβάλας", "1935"),
    parish(
        "gr-nikaia-aigaleo-saints-constantine-helen",
        "Ιερός Ναός Αγίων Κωνσταντίνου και Ελένης Αιγάλεω",
        "Saints Constantine and Helen Parish Church, Aigaleo", "Aigaleo",
        "Saints Constantine and Helen", "Παναγοπούλου 6",
        "1963"),
    parish(
        "gr-nikaia-aigaleo-annunciation",
        "Ιερός Ναός Ευαγγελισμού της Θεοτόκου Αιγάλεω",
        "Annunciation of the Theotokos Parish Church, Aigaleo", "Aigaleo",
        "Annunciation of the Theotokos", "Τέρμα Παπαναστασίου",
        "1976"),
    parish(
        "gr-nikaia-aigaleo-saint-catherine",
        "Ιερός Ναός Αγίας Αικατερίνης Αιγάλεω",
        "Saint Catherine Parish Church, Aigaleo", "Aigaleo", "Saint Catherine"),
    parish(
        "gr-nikaia-aigaleo-holy-trinity",
        "Ιερός Ναός Αγίας Τριάδος Αιγάλεω",
        "Holy Trinity Parish Church, Aigaleo", "Aigaleo", "Holy Trinity"),
    parish(
        "gr-nikaia-chaidari-dormition",
        "Ιερός Ναός Κοιμήσεως της Θεοτόκου Χαϊδαρίου",
        "Dormition of the Theotokos Parish Church, Chaidari", "Chaidari",
        "Dormition of the Theotokos"),
    parish(
        "gr-nikaia-chaidari-saint-paraskevi",
        "Ιερός Ναός Αγίας Παρασκευής Χαϊδαρίου",
        "Saint Paraskevi Parish Church, Chaidari", "Chaidari", "Saint Paraskevi"),
    parish(
        "gr-nikaia-chaidari-saint-marina",
        "Ιερός Ναός Αγίας Μαρίνης Χαϊδαρίου",
        "Saint Marina Parish Church, Chaidari", "Chaidari", "Saint Marina"),
    parish(
        "gr-nikaia-chaidari-saint-nectarios",
        "Ιερός Ναός Αγίου Νεκταρίου Χαϊδαρίου",
        "Saint Nectarios Parish Church, Chaidari", "Chaidari", "Saint Nectarios"),
    parish(
        "gr-nikaia-chaidari-saint-andrew",
        "Ιερός Ναός Αγίου Ανδρέα Χαϊδαρίου",
        "Saint Andrew Parish Church, Chaidari", "Chaidari", "Saint Andrew"),
    parish(
        "gr-nikaia-chaidari-saint-christopher",
        "Ιερός Ναός Αγίου Χριστοφόρου Χαϊδαρίου",
        "Saint Christopher Parish Church, Chaidari", "Chaidari",
        "Saint Christopher"),
    parish(
        "gr-nikaia-agia-varvara-panagia-eleousa",
        "Ιερός Ναός Παναγίας Ελεούσης Αγίας Βαρβάρας",
        "Panagia Eleousa Parish Church, Agia Varvara", "Agia Varvara",
        "Panagia Eleousa"),
    parish(
        "gr-nikaia-agia-varvara-prophet-elijah",
        "Ιερός Ναός Προφήτου Ηλιού Αγίας Βαρβάρας",
        "Prophet Elijah Parish Church, Agia Varvara", "Agia Varvara",
        "Prophet Elijah"),
    parish(
        "gr-nikaia-korydallos-saint-george",
        "Ιερός Ναός Αγίου Γεωργίου Κορυδαλλού",
        "Saint George Parish Church, Korydallos", "Korydallos", "Saint George",
        "Αγίου Γεωργίου και Ρούσβελτ", "1935"),
    parish(
        "gr-nikaia-korydallos-archangels",
        "Ιερός Ναός Παμμεγίστων Ταξιαρχών Κορυδαλλού",
        "Holy Archangels Parish Church, Korydallos", "Korydallos",
        "Holy Archangels", "Αιγαίου και Κολοκοτρώνη",
        "1953"),
    parish(
        "gr-nikaia-korydallos-saint-stylianos",
        "Ιερός Ναός Αγίου Στυλιανού Κορυδαλλού",
        "Saint Stylianos Parish Church, Korydallos", "Korydallos",
        "Saint Stylianos"),
    parish(
        "gr-nikaia-korydallos-saint-demetrius",
        "Ιερός Ναός Αγίου Δημητρίου Κορυδαλλού",
        "Saint Demetrius Parish Church, Korydallos", "Korydallos",
        "Saint Demetrius"),
    {
        "id": "gr-nikaia-perama-holy-fathers-monastery",
        "parent": PARENT, "kind": "monastery", "rank": "Monastery",
        "name": "Holy Fathers Monastery, Perama",
        "local": "Ιερά Μονή Αγίων Πατέρων Περάματος", "seat": "Perama",
        "country": "GR", "dedication": "Holy Fathers",
        "phones": ["+30 210 4311960"], "sources": [CURRENT],
        "cite": [CURRENT], "checked": CHECKED,
        "contact_sources": [CURRENT], "contact_checked": CHECKED,
    },
    {
        "id": "gr-nikaia-skaramangas-dormition-convent",
        "parent": PARENT, "kind": "monastery", "rank": "Convent",
        "name": "Dormition of the Theotokos Convent, Skaramangas",
        "local": "Ιερά Μονή Κοιμήσεως Θεοτόκου Σκαραμαγκά",
        "seat": "Skaramangas", "country": "GR",
        "dedication": "Dormition of the Theotokos",
        "phones": ["+30 210 5575183"], "sources": [CURRENT],
        "cite": [CURRENT], "checked": CHECKED,
        "contact_sources": [CURRENT], "contact_checked": CHECKED,
    },
]


ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}


def summary():
    ranks = Counter(row["rank"] for row in ROWS)
    return {
        PARENT: len(ROWS), "total": len(ROWS),
        "parishes": sum(row["kind"] == "parish" for row in ROWS),
        "monasteries": sum(row["kind"] == "monastery" for row in ROWS),
        "metropolitan_cathedrals": ranks["Metropolitan Cathedral"],
        "phone_bodies": sum(bool(row.get("phones")) for row in ROWS),
        "phone_values": sum(len(row.get("phones", [])) for row in ROWS),
        "email_bodies": sum(bool(row.get("emails")) for row in ROWS),
        "body_owned_sites": sum(bool(row.get("site")) for row in ROWS),
        "address_bodies": sum(bool(row.get("address")) for row in ROWS),
        "founded_bodies": sum(bool(row.get("founded")) for row in ROWS),
    }


def build():
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("parent") != PARENT or
            ledger.get("checked") != CHECKED or
            ledger.get("published_summary") != summary()):
        raise ValueError("candidate ledger header or summary drifted")
    if len(ROWS) != 42 or len({row["id"] for row in ROWS}) != 42:
        raise ValueError("Nikaia row total or IDs drifted")
    expected_ranks = {
        "Metropolitan Cathedral": 1, "Parish Church": 39,
        "Monastery": 1, "Convent": 1,
    }
    if Counter(row["rank"] for row in ROWS) != expected_ranks:
        raise ValueError("Nikaia rank totals drifted")
    expected_seats = {
        "Nikaia": 11, "Keratsini": 5, "Perama": 7, "Aigaleo": 6,
        "Chaidari": 6, "Agia Varvara": 2, "Korydallos": 4,
        "Skaramangas": 1,
    }
    if Counter(row["seat"] for row in ROWS) != expected_seats:
        raise ValueError("Nikaia municipality totals drifted")
    public_ids = set()
    index = json.loads(
        (Path(__file__).resolve().parent.parent / "data" / "directory.v1.json")
        .read_text(encoding="utf-8"))
    public_ids.update(row.get("id") for row in index.get("rows", []))
    if PARENT not in public_ids:
        raise ValueError("Nikaia parent is absent from the public directory")
    for row in ROWS:
        row_id = row.get("id")
        if not row_id.startswith("gr-nikaia-") or row_id in public_ids:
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
        text = json.dumps(row, ensure_ascii=False)
        if any(character in text for character in FORBIDDEN):
            raise ValueError("%s carries forbidden punctuation" % row_id)
    candidates = ledger.get("candidates") or []
    candidate_ids = [row.get("candidate_id") for row in candidates]
    if len(candidate_ids) != len(set(candidate_ids)) or len(candidates) < 4:
        raise ValueError("Nikaia candidate ledger is incomplete")
    return {
        PARENT: {"v": 1, "parent": PARENT, "country": "GR", "rows": ROWS}
    }


def fetch(url, content_type):
    request = Request(
        quote(url, safe=":/%?=&"),
        headers={"User-Agent": "Mozilla/5.0 Plithos directory source audit"},
    )
    with urlopen(request, timeout=60) as response:
        actual = (response.headers.get("Content-Type") or "").lower()
        if content_type not in actual:
            raise ValueError("source returned the wrong type: " + url)
        body = response.read()
    if len(body) < 10000:
        raise ValueError("source response is unexpectedly short: " + url)
    return body


def plain(body):
    text = body.decode("utf-8", "replace")
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text)).split())


def check_live():
    regulation = plain(fetch(REGULATION_MIRROR, "html"))
    current = plain(fetch(CURRENT, "html"))
    fetch(REGULATION, "pdf")
    fetch(GAZETTE, "pdf")
    fetch(CATHEDRAL, "pdf")
    osia = plain(fetch(OSIA_XENI, "html"))
    for marker in (
            "Συνολικός αριθμός Ενοριών: 40", "ΝΙΚΑΙΑ", "ΚΕΡΑΤΣΙΝΙ",
            "ΠΕΡΑΜΑ", "ΑΙΓΑΛΕΩ", "ΧΑΪΔΑΡΙ", "ΑΓΙΑ ΒΑΡΒΑΡΑ",
            "ΚΟΡΥΔΑΛΛΟΣ"):
        if marker not in regulation:
            raise ValueError("live regulation changed: " + marker)
    for row in ROWS[-2:]:
        marker = row["local"].replace("Ιερά Μονή ", "")
        marker = marker.replace(" Περάματος", " στο Πέραμα")
        if marker not in current:
            raise ValueError("current monastery listing changed: " + row["local"])
    for row in ROWS:
        if CURRENT not in row.get("contact_sources", []):
            continue
        digits = re.sub(r"\D", "", current)
        for phone in row.get("phones", []):
            if re.sub(r"\D", "", phone)[2:] not in digits:
                raise ValueError("current telephone changed: " + row["local"])
    if ("inosxenis@gmail.com" not in osia or
            "2104913880" not in re.sub(r"\D", "", osia)):
        raise ValueError("Venerable Xenia contact changed")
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
            print("Nikaia live checks passed across %d authority pages" % count)
        print(json.dumps(data if args.dump else summary(),
                         ensure_ascii=False, indent=2))
    except Exception as exc:
        print("Nikaia check failed: %s" % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
