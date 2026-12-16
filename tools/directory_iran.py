#!/usr/bin/env python3
"""Current canonical Eastern Orthodox worship bodies in Iran.

Current competent Church sources establish three Moscow Patriarchate bodies
and one Greek body served by the Ecumenical Patriarchate. Historical Russian
sites, a cemetery-only church, and non-Byzantine bodies remain in the
companion evidence ledger. This module writes no shared directory data.

    python tools/directory_iran.py --check
    python tools/directory_iran.py --check --check-live
    python tools/directory_iran.py --dump
"""

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen


CHECKED = "2026-11-28"
REVIEWED = "2026-12-16"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "tools" / "directory_candidates" / "iran.json"
PUBLIC_INDEX = ROOT / "data" / "directory.v1.json"
COUNTRIES = {"IR"}

RU_CALENDAR = "https://calendar.rop.ru/index.php?inc=12"
RU_TEHRAN = "https://mospat.ru/en/news/94146/"
RU_TEHRAN_CURRENT = (
    "https://www.prav-church.ae/news/"
    "v-islamskoy-respublike-iran-v-nikolaevskom-sobore-v-tegerane-"
    "proshla-voskresnaya-liturgiya_-2025/"
)
RU_ANZALI = "https://mospat.ru/en/news/94166/"
RU_ANZALI_2025 = "https://mospat.ru/ru/news/93214/"
RU_ANZALI_HISTORY = (
    "https://www.prav-church.ae/news/"
    "24-sentyabrya-2019-g_-bogosluzhenie-a-svyato_nikolaevskom-"
    "molitvennom-dome-v-g_-enzeli_-iran/"
)
RU_MORVARID = (
    "https://www.prav-church.ae/news/"
    "paskhalnye-bogosluzhenie-v-islamskoy-respublike-iran_-2025/"
)
RU_MORVARID_HISTORY = (
    "https://www.prav-church.ae/news/"
    "pravoslavnye-bogosluzheniya-v-irane2016/"
)
RU_IRAN_CONTACT = "https://prav-church.ae/parish-in-iran/"
RU_SUPERVISOR_CONTACT = "https://prav-church.ae/contacts/"
RU_CEMETERY = "https://mospat.ru/en/news/91150/"
RU_HISTORY = "https://mospat.ru/en/news/51158/"

EP_GREEK_COMMUNITY = (
    "https://www.mfa.gr/missionsabroad/iran/bilateral-relations/"
    "cultural-relations-and-greek-community.html"
)
EP_ANNUNCIATION = (
    "https://greek.vema.com.au/2026/02/07/"
    "oi-agnostoi-kryptochristianoi-tou-iran/"
)
EP_ANNUNCIATION_EN = (
    "https://orthodoxtimes.com/irans-hidden-crypto-christian-community/"
)
GREEK_CONTACT_GUIDE = (
    "https://acci.gr/wp-content/uploads/2022/02/"
    "EtisiaEkthesiIran2019ir_F1628574369.pdf"
)

ANTIOCH_TERRITORY = (
    "https://antiochpatriarchate.org/ar/page/"
    "%D8%A8%D9%8A%D8%A7%D9%86-%D8%B5%D8%A7%D8%AF%D8%B1-%D8%B9%D9%86-"
    "%D8%A3%D9%85%D8%A7%D9%86%D8%A9-%D8%B3%D8%B1-"
    "%D8%A7%D9%84%D9%85%D8%AC%D9%85%D8%B9-"
    "%D8%A7%D9%84%D8%A3%D9%86%D8%B7%D8%A7%D9%83%D9%8A-"
    "%D8%A7%D9%84%D9%85%D9%82%D8%AF-%D8%B3/473/"
)
ANTIOCH_GUIDE = (
    "https://antiochpatriarchate.org/wp-content/uploads/2026/10/"
    "Dalil-2025.pdf"
)
ANTIOCH_DIOCESE = "https://gocarch.info/"


def body(row_id, parent, rank, name, local, seat, dedication, sources,
         address, emails=None, phones=None, contact_sources=None):
    row = {
        "id": row_id,
        "parent": parent,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "IR",
        "dedication": dedication,
        "address": address,
        "checked": CHECKED,
        "sources": sources,
    }
    if emails:
        row["emails"] = emails
    if phones:
        row["phones"] = phones
    if emails or phones:
        row["contact_checked"] = CHECKED
        row["contact_sources"] = list(contact_sources or sources)
    return row


RUSSIAN_CONTACT_SOURCES = [
    RU_CALENDAR,
    RU_IRAN_CONTACT,
    RU_SUPERVISOR_CONTACT,
]
RUSSIAN_EMAILS = ["rus-church-iran@mail.ru"]
RUSSIAN_CLERGY_PHONES = ["+98 938 262 9061", "+971 50 787 0612"]

ROWS = {
    "russia": [
        body(
            "ir-ru-tehran-saint-nicholas-cathedral",
            "russia",
            "Cathedral",
            "Cathedral of Saint Nicholas the Wonderworker in Tehran",
            "Свято-Николаевский собор в Тегеране",
            "Tehran",
            "Saint Nicholas the Wonderworker",
            [RU_TEHRAN, RU_TEHRAN_CURRENT, RU_CALENDAR],
            ["Shahid Mofateh 129", "15717 Tehran, Iran"],
            RUSSIAN_EMAILS,
            ["+98 21 8830 1057"] + RUSSIAN_CLERGY_PHONES,
            RUSSIAN_CONTACT_SOURCES,
        ),
        body(
            "ir-ru-bandar-anzali-saint-nicholas-prayer-house",
            "russia",
            "Prayer House",
            "Saint Nicholas Prayer House in Bandar-e Anzali",
            "Свято-Николаевский молитвенный дом в Энзели",
            "Bandar-e Anzali",
            "Saint Nicholas the Wonderworker",
            [RU_ANZALI, RU_ANZALI_2025, RU_ANZALI_HISTORY],
            ["Bandar-e Anzali", "Gilan Province, Iran"],
            RUSSIAN_EMAILS,
            RUSSIAN_CLERGY_PHONES,
            RUSSIAN_CONTACT_SOURCES,
        ),
        body(
            "ir-ru-morvarid-kazan-icon-house-church",
            "russia",
            "House Church",
            "House Church of the Kazan Icon of the Mother of God in Morvarid",
            "домовый храм Казанской иконы Божией Матери в посёлке Морварид",
            "Morvarid",
            "Kazan Icon of the Mother of God",
            [RU_MORVARID, RU_MORVARID_HISTORY],
            ["Morvarid settlement", "Bushehr Province, Iran"],
            RUSSIAN_EMAILS,
            RUSSIAN_CLERGY_PHONES,
            RUSSIAN_CONTACT_SOURCES,
        ),
    ],
    "constantinople": [
        body(
            "ir-ep-tehran-annunciation-theotokos",
            "constantinople",
            "Church",
            "Church of the Annunciation of the Theotokos in Tehran",
            "Ιερός Ναός Ευαγγελισμού της Θεοτόκου στην Τεχεράνη",
            "Tehran",
            "Annunciation of the Theotokos",
            [EP_GREEK_COMMUNITY, EP_ANNUNCIATION, GREEK_CONTACT_GUIDE],
            ["Mofatteh Street", "Tehran, Iran"],
            phones=["+98 21 8882 6764"],
            contact_sources=[GREEK_CONTACT_GUIDE],
        ),
    ],
}

PARISH_REVIEW = {'ir-ru-tehran-saint-nicholas-cathedral': {'sources': ['https://prav-church.ae/parish-in-iran/',
                                                       'https://mospat.ru/ru/news/94180/',
                                                       'https://patriarchia.ru/en/document/118908'],
                                           'checked': '2026-12-16'},
 'ir-ru-bandar-anzali-saint-nicholas-prayer-house': {'sources': ['https://mospat.ru/ru/news/94166/',
                                                                 'https://mospat.ru/ru/news/93214/',
                                                                 'https://prav-church.ae/parish-in-iran/'],
                                                     'checked': '2026-12-16'},
 'ir-ru-morvarid-kazan-icon-house-church': {'sources': ['https://www.prav-church.ae/news/paskhalnye-bogosluzhenie-v-islamskoy-respublike-iran_-2025/',
                                                        'https://prav-church.ae/parish-in-iran/'],
                                            'checked': '2026-12-16'}}
_rows_by_id = {row["id"]: row for rows in ROWS.values() for row in rows}
if PARISH_REVIEW.keys() - _rows_by_id.keys():
    raise ValueError("Iran parish review references unknown locations")
for _id, _update in PARISH_REVIEW.items():
    _rows_by_id[_id].update(_update)

ROWS["russia"].append({'id': 'ir-ru-tehran-doulab-holy-trinity-chapel',
 'parent': 'ir-ru-tehran-saint-nicholas-cathedral',
 'country': 'IR',
 'kind': 'parish',
 'rank': 'Cemetery Chapel',
 'seat': 'Tehran',
 'name': 'Holy Trinity Church at the Russian Orthodox Cemetery in Doulab',
 'local': 'Храм Святой Троицы на русском православном кладбище в Тегеране',
 'dedication': 'The Holy Trinity',
 'address': ['Doulab Christian Cemetery, Pasdaran-e Gomnam Avenue', 'Doulab, Tehran, Iran'],
 'sources': ['https://mospat.ru/ru/news/91407/',
             'https://prav-church.ae/news/liturgiya-v-tegerane_-iran_-na-prazdnik-svyatoy-troitsy_-2024/',
             'https://dspace.nplg.gov.ge/bitstream/1234/387910/1/Axlo_Agmosavleti_Da_Saqartvelo_2020_N12.pdf#page=166'],
 'checked': '2026-12-16',
 'address_source': 'https://dspace.nplg.gov.ge/bitstream/1234/387910/1/Axlo_Agmosavleti_Da_Saqartvelo_2020_N12.pdf#page=166'})


ALL_SOURCE_ROWS = [item for rows in ROWS.values() for item in rows]
ENGLISH_NAMES = {item["id"]: item["name"] for item in ALL_SOURCE_ROWS}
ENGLISH_SEATS = {item["seat"]: item["seat"] for item in ALL_SOURCE_ROWS}
EXPECTED = {"constantinople": 1, "russia": 4}
EXPECTED_SUMMARY = {'by_country': {'IR': 5},
 'by_parent': {'constantinople': 1, 'ir-ru-tehran-saint-nicholas-cathedral': 1, 'russia': 3},
 'by_rank': {'Cathedral': 1,
             'Cemetery Chapel': 1,
             'Church': 1,
             'House Church': 1,
             'Prayer House': 1},
 'total': 5,
 'contact_bodies': 4,
 'email_bodies': 3,
 'phone_bodies': 4,
 'public_email_values': 3,
 'public_phone_values': 8,
 'body_owned_sites': 0,
 'address_bodies': 5}
ALLOWED_RANKS = {"Cathedral", "Cemetery Chapel", "Church", "House Church", "Prayer House"}
FORBIDDEN = (
    "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd",
)


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def bounded_https(values, label):
    items = list(values or [])
    if not items or len(items) > 3:
        raise ValueError("%s must cite one to three sources" % label)
    if len(items) != len(set(items)):
        raise ValueError("%s carries duplicate sources" % label)
    if not all(isinstance(url, str) and url.startswith("https://")
               for url in items):
        raise ValueError("%s carries a non-HTTPS source" % label)
    return items


def normalized(values):
    text = unicodedata.normalize("NFKD", " ".join(values)).casefold()
    return "".join(character for character in text if character.isalnum())


def clean(source):
    item = {key: value for key, value in source.items()
            if value not in (None, "", [])}
    row_id = item.get("id")
    if item.get("checked") not in {CHECKED, REVIEWED}:
        raise ValueError("%s has the wrong checked date" % row_id)
    if not row_id or not re.fullmatch(r"[a-z0-9-]+", row_id):
        raise ValueError("%s is not a stable ASCII id" % row_id)
    if item.get("country") not in COUNTRIES:
        raise ValueError("%s has an unexpected country" % row_id)
    if item.get("kind") != "parish" or item.get("rank") not in ALLOWED_RANKS:
        raise ValueError("%s has an unsupported kind or rank" % row_id)
    for key in ("name", "local", "seat", "dedication"):
        if not item.get(key):
            raise ValueError("%s lacks %s" % (row_id, key))
    item["sources"] = bounded_https(item.get("sources"), row_id)
    item["cite"] = list(item["sources"])

    address = item.get("address") or []
    if (not isinstance(address, list) or not address or
            not all(isinstance(value, str) and value.strip()
                    for value in address)):
        raise ValueError("%s has an invalid address" % row_id)
    emails = item.get("emails") or []
    if len(emails) != len({value.casefold() for value in emails}) or any(
            not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value)
            for value in emails):
        raise ValueError("%s has an invalid or duplicate email" % row_id)
    phones = item.get("phones") or []
    if len(phones) != len(set(phones)) or any(
            len(re.sub(r"\D", "", value)) < 8 for value in phones):
        raise ValueError("%s has an invalid or duplicate phone" % row_id)
    if emails or phones:
        if item.get("contact_checked") not in {CHECKED, REVIEWED}:
            raise ValueError("%s lacks a current contact check" % row_id)
        item["contact_sources"] = bounded_https(
            item.get("contact_sources"), "%s contact" % row_id)
    elif item.get("contact_sources") or item.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" % row_id)
    if item.get("site"):
        raise ValueError("%s incorrectly treats a higher-level source as a body site" %
                         row_id)
    rendered = json.dumps(item, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("%s carries forbidden punctuation or encoding" % row_id)
    return item


def summary(rows):
    return {
        "by_country": dict(sorted(Counter(item["country"] for item in rows).items())),
        "by_parent": dict(sorted(Counter(item["parent"] for item in rows).items())),
        "by_rank": dict(sorted(Counter(item["rank"] for item in rows).items())),
        "total": len(rows),
        "contact_bodies": sum(bool(item.get("emails") or item.get("phones"))
                              for item in rows),
        "email_bodies": sum(bool(item.get("emails")) for item in rows),
        "phone_bodies": sum(bool(item.get("phones")) for item in rows),
        "public_email_values": sum(len(item.get("emails") or []) for item in rows),
        "public_phone_values": sum(len(item.get("phones") or []) for item in rows),
        "body_owned_sites": sum(bool(item.get("site")) for item in rows),
        "address_bodies": sum(bool(item.get("address")) for item in rows),
    }


def validate_public_parents_and_collisions(rows, check_published=False):
    public = load_json(PUBLIC_INDEX)
    parent_ids = {item.get("id") for item in public.get("rows") or []}
    missing = set(ROWS) - parent_ids
    if missing:
        raise ValueError("unknown public parents: %s" % ", ".join(sorted(missing)))

    proposed_by_id = {item["id"]: item for item in rows}
    proposed_ids = set(proposed_by_id)
    proposed_names = {item["name"].casefold(): item["id"] for item in rows}
    proposed_addresses = {
        normalized(item["address"]): item["id"] for item in rows
    }
    published_ids = set()
    for parent in ROWS:
        branch = ROOT / "data" / "directory" / (parent + ".v1.json")
        if not branch.exists():
            continue
        existing = load_json(branch)
        if existing.get("parent") != parent:
            raise ValueError("public %s branch has the wrong parent" % parent)
        for item in existing.get("rows") or []:
            if item.get("id") in proposed_ids:
                published_ids.add(item["id"])
                if check_published and item != proposed_by_id[item["id"]]:
                    raise ValueError("published row differs: %s" % item.get("id"))
                continue
            name = str(item.get("name") or "").casefold()
            if name and name in proposed_names:
                raise ValueError("public name collision: %s and %s" %
                                 (item.get("id"), proposed_names[name]))
            address = item.get("address") or []
            key = normalized(address) if isinstance(address, list) else ""
            if key and key in proposed_addresses:
                raise ValueError("public address collision: %s and %s" %
                                 (item.get("id"), proposed_addresses[key]))
    if check_published and proposed_ids - published_ids:
        raise ValueError("missing published rows: %s" % ", ".join(
            sorted(proposed_ids - published_ids)))


def check_ledger(rows):
    ledger = load_json(LEDGER)
    if (ledger.get("v") != 1 or ledger.get("country") != "IR" or
            ledger.get("countries") != ["IR"] or
            ledger.get("checked") != CHECKED):
        raise ValueError("Iran candidate ledger header is stale")
    if ledger.get("published_summary") != EXPECTED_SUMMARY:
        raise ValueError("Iran candidate ledger summary is out of sync")
    published = ledger.get("published_bodies") or []
    candidates = ledger.get("candidates") or []
    exclusions = ledger.get("exclusions") or []
    audits = ledger.get("official_jurisdiction_audit") or []
    reconciliation = ledger.get("reconciliation") or []
    if (len(published) != 5 or len(candidates) != 2 or
            len(exclusions) != 2 or len(audits) != 5 or
            len(reconciliation) != 2):
        raise ValueError("Iran ledger section counts are stale")
    body_ids = [item.get("body_id") for item in published]
    if set(body_ids) != {item["id"] for item in rows} or len(body_ids) != len(set(body_ids)):
        raise ValueError("Iran published body ledger is out of sync")
    candidate_ids = [item.get("candidate_id") for item in candidates]
    if (any(not value for value in candidate_ids) or
            len(candidate_ids) != len(set(candidate_ids))):
        raise ValueError("Iran candidate ids are missing or duplicated")
    for entry in published + candidates + exclusions + audits + reconciliation:
        label = (entry.get("body_id") or entry.get("candidate_id") or
                 entry.get("name") or entry.get("jurisdiction") or
                 entry.get("issue") or "ledger entry")
        bounded_https(entry.get("sources"), label)
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("Iran candidate ledger carries forbidden punctuation")


def build():
    if set(ROWS) != set(EXPECTED):
        raise ValueError("Iran parent assertions are out of sync")
    payloads = {}
    all_rows = []
    seen_ids = set()
    seen_names = {}
    seen_locals = {}
    seen_addresses = {}
    for parent, source_rows in ROWS.items():
        rows = []
        branch_ids = {parent}
        for source in source_rows:
            item = clean(source)
            row_id = item["id"]
            if row_id in seen_ids:
                raise ValueError("duplicate row id: %s" % row_id)
            if item.get("parent") not in branch_ids:
                raise ValueError("%s belongs to the wrong parent" % row_id)
            name_key = item["name"].casefold()
            local_key = item["local"].casefold()
            address_key = normalized(item["address"])
            for label, key, seen in (
                    ("name", name_key, seen_names),
                    ("local name", local_key, seen_locals),
                    ("address", address_key, seen_addresses)):
                if key in seen:
                    raise ValueError("duplicate %s: %s and %s" %
                                     (label, seen[key], row_id))
                seen[key] = row_id
            seen_ids.add(row_id)
            branch_ids.add(row_id)
            rows.append(item)
            all_rows.append(item)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s must publish exactly %d rows" %
                             (parent, EXPECTED[parent]))
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "country": "IR",
            "rows": rows,
        }
    observed = summary(all_rows)
    if observed != EXPECTED_SUMMARY:
        raise ValueError("Iran summary mismatch: %s" % observed)
    if set(ENGLISH_NAMES) != seen_ids:
        raise ValueError("Iran English name map is out of sync")
    if set(ENGLISH_SEATS) != {item["seat"] for item in all_rows}:
        raise ValueError("Iran English seat map is out of sync")
    validate_public_parents_and_collisions(all_rows)
    check_ledger(all_rows)
    return payloads


LIVE_CHECKS = {
    RU_TEHRAN: "St. Nicholas Cathedral of the Moscow Patriarchate",
    RU_TEHRAN_CURRENT: "Свято-Николаевском соборе в Тегеране",
    RU_ANZALI: "St. Nicholas prayer house",
    RU_MORVARID: "посёлке Морварид",
    RU_SUPERVISOR_CONTACT: "+ 971 50 787 0612",
    EP_ANNUNCIATION_EN: "Church of the Annunciation",
}


def check_live():
    for url, marker in LIVE_CHECKS.items():
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8", "replace")
        if marker.casefold() not in body.casefold():
            raise ValueError("%s lacks live marker %r" % (url, marker))
    return len(LIVE_CHECKS)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        if args.check:
            validate_public_parents_and_collisions(
                [row for branch in payloads.values() for row in branch["rows"]],
                check_published=True)
        live = check_live() if args.check_live else 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Iran: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("Iran: 5 sourced locations under Moscow and Constantinople, "
          "including the Doulab cemetery chapel")
    if args.check_live:
        print("Iran live checks passed: %d current sources" % live)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
