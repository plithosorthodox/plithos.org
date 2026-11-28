#!/usr/bin/env python3
"""Current canonical Eastern Orthodox worship bodies in Antarctica.

Current national Antarctic program records and competent Church sources
establish four physical Orthodox worship bodies. The evidence ledger records
the broader canonical audit and exclusions. This module writes no shared
directory data.

    python tools/directory_antarctica.py --check
    python tools/directory_antarctica.py --check --check-live
    python tools/directory_antarctica.py --dump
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
ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "tools" / "directory_candidates" / "antarctica.json"
PUBLIC_INDEX = ROOT / "data" / "directory.v1.json"
COUNTRIES = {"AQ"}

RU_STATION = "https://antarctica.aari.ru/map/"
RU_CHURCH = "https://mospat.ru/ru/news/49724/"
RU_BASE = (
    "https://www.aari.ru/ekspeditsii/rossiyskaya-antarkticheskaya-"
    "ekspeditsiya-%28rae%29/bellinsgauzen"
)
RU_CONTACT = "https://aari.ru/contacts"

BG_FACILITIES = (
    "https://bgantarcticbase.com/en/base/equipment-and-facilities/"
)
BG_BASE = "https://bgantarcticbase.com/en/the-bulgarian-antarctic-base/"
BG_TWO_CHAPELS = (
    "https://www.bta.bg/en/news/culture/1064738-icon-painter-ganka-"
    "pavlova-brings-new-icons-inspired-by-boyana-church-to-bulgari"
)
BG_CONTACT = "https://bgantarcticbase.com/en/contact-us/"

UA_THIRTY = "https://uac.gov.ua/vernadskomu-30/"
UA_INFRASTRUCTURE = "https://uac.gov.ua/vernadsky-station/infrastructure/"
UA_STATION = "https://uac.gov.ua/en/vernadsky-station-en/"
UA_OCU = "https://uac.gov.ua/kopiyu-tomosu-povezut-v-antarktidu/"

def body(row_id, parent, rank, name, local, seat, address, sources,
         emails, phones=None, contact_sources=None, founded=None):
    row = {
        "id": row_id,
        "parent": parent,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "AQ",
        "address": address,
        "emails": emails,
        "checked": CHECKED,
        "contact_checked": CHECKED,
        "sources": sources,
        "contact_sources": list(contact_sources or sources),
    }
    if phones:
        row["phones"] = phones
    if founded:
        row["founded"] = founded
    return row


ROWS = {
    "russia": [
        body(
            "aq-ru-bellingshausen-holy-trinity",
            "russia",
            "Church",
            "Holy Trinity Church at Bellingshausen Station",
            "Храм Святой Троицы на станции Беллинсгаузен",
            "Bellingshausen Station",
            [
                "Bellingshausen Station",
                "King George Island, South Shetland Islands, Antarctica",
            ],
            [RU_STATION, RU_CHURCH, RU_BASE],
            ["aaricoop@aari.ru"],
            ["+7 812 337 3114"],
            [RU_CONTACT],
            ["The church has operated at Bellingshausen Station since 2004."],
        ),
    ],
    "bulgaria": [
        body(
            "aq-bg-st-kliment-old-saint-john-rila",
            "bulgaria",
            "Chapel",
            "Old Saint John of Rila Chapel at St. Kliment Ohridski Base",
            "Старият параклис \"Св. Иван Рилски\" в Българската антарктическа база \"Св. Климент Охридски\"",
            "St. Kliment Ohridski Base",
            [
                "St. Kliment Ohridski Base",
                "Livingston Island, South Shetland Islands, Antarctica",
            ],
            [BG_FACILITIES, BG_BASE, BG_TWO_CHAPELS],
            ["info@bgantarcticbase.com"],
            contact_sources=[BG_CONTACT],
            founded=["The original chapel was built and consecrated in 2003."],
        ),
        body(
            "aq-bg-st-kliment-new-saint-john-rila",
            "bulgaria",
            "Chapel",
            "New Saint John of Rila Chapel at St. Kliment Ohridski Base",
            "Новият параклис \"Св. Иван Рилски\" в Българската антарктическа база \"Св. Климент Охридски\"",
            "St. Kliment Ohridski Base",
            [
                "St. Kliment Ohridski Base",
                "Livingston Island, South Shetland Islands, Antarctica",
            ],
            [BG_FACILITIES, BG_BASE, BG_TWO_CHAPELS],
            ["info@bgantarcticbase.com"],
            contact_sources=[BG_CONTACT],
            founded=["The new chapel was built in 2011-2012."],
        ),
    ],
    "ukraine-ocu": [
        body(
            "aq-ocu-vernadsky-saint-volodymyr",
            "ukraine-ocu",
            "Chapel",
            "Saint Volodymyr Chapel at Akademik Vernadsky Station",
            "Каплиця святого рівноапостольного князя Володимира на станції \"Академік Вернадський\"",
            "Akademik Vernadsky Station",
            [
                "Akademik Vernadsky Station",
                "Galindez Island, Argentine Islands, Antarctica",
            ],
            [UA_THIRTY, UA_INFRASTRUCTURE, UA_STATION],
            ["uac@uac.gov.ua"],
            ["+380 44 246 3880"],
            [UA_STATION],
            [
                "The chapel was built in 2011.",
                "It has belonged to the Orthodox Church of Ukraine since 2019.",
            ],
        ),
    ],
}

ALL_ROWS = [item for rows in ROWS.values() for item in rows]
ENGLISH_NAMES = {item["id"]: item["name"] for item in ALL_ROWS}
ENGLISH_SEATS = {item["seat"]: item["seat"] for item in ALL_ROWS}
EXPECTED = {"bulgaria": 2, "russia": 1, "ukraine-ocu": 1}
EXPECTED_SUMMARY = {
    "by_country": {"AQ": 4},
    "by_parent": {"bulgaria": 2, "russia": 1, "ukraine-ocu": 1},
    "by_rank": {"Chapel": 3, "Church": 1},
    "total": 4,
    "contact_bodies": 4,
    "email_bodies": 4,
    "phone_bodies": 2,
    "public_email_values": 4,
    "public_phone_values": 2,
    "body_owned_sites": 0,
    "address_bodies": 4,
}
FORBIDDEN = (
    "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd",
)
LIVE_EXPECTATIONS = {
    RU_STATION: ["церковь Святой Троицы", "2004"],
    RU_CHURCH: ["Патриаршее подворье", "Пресвятой Троицы"],
    BG_FACILITIES: ["original chapel", "built and consecrated in 2003"],
    BG_TWO_CHAPELS: ["currently two chapels", "St John of Rila"],
    UA_THIRTY: ["Каплицю Святого Володимира", "належить до ПЦУ"],
    UA_STATION: ["St. Vladimir", "uac@uac.gov.ua"],
}


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def bounded_https(values, label):
    items = list(values or [])
    if not items or len(items) > 3 or len(items) != len(set(items)):
        raise ValueError("%s must cite one to three distinct sources" % label)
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
    if item.get("checked") != CHECKED:
        raise ValueError("%s has the wrong checked date" % row_id)
    if not row_id or not re.fullmatch(r"[a-z0-9-]+", row_id):
        raise ValueError("%s is not a stable ASCII id" % row_id)
    if item.get("country") not in COUNTRIES:
        raise ValueError("%s has an unexpected country" % row_id)
    if item.get("kind") != "parish" or item.get("rank") not in {
            "Chapel", "Church"}:
        raise ValueError("%s has an unsupported type" % row_id)
    for key in ("name", "local", "seat"):
        if not item.get(key):
            raise ValueError("%s lacks %s" % (row_id, key))
    item["sources"] = bounded_https(item.get("sources"), row_id)
    item["cite"] = list(item["sources"])
    for key in ("address", "founded", "emails", "phones"):
        if item.get(key) and (
                not isinstance(item[key], list) or
                not all(isinstance(value, str) and value.strip()
                        for value in item[key])):
            raise ValueError("%s has invalid %s" % (row_id, key))
    emails = item.get("emails") or []
    if len(emails) != len({value.casefold() for value in emails}) or any(
            not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value)
            for value in emails):
        raise ValueError("%s has invalid or duplicate email" % row_id)
    phones = item.get("phones") or []
    if len(phones) != len(set(phones)) or any(
            len(re.sub(r"\D", "", value)) < 8 for value in phones):
        raise ValueError("%s has invalid or duplicate phone" % row_id)
    if not emails and not phones:
        raise ValueError("%s lacks a public contact channel" % row_id)
    if item.get("contact_checked") != CHECKED:
        raise ValueError("%s lacks a current contact check" % row_id)
    item["contact_sources"] = bounded_https(
        item.get("contact_sources"), "%s contact" % row_id)
    if item.get("site"):
        raise ValueError("%s incorrectly treats an operator site as its own" %
                         row_id)
    rendered = json.dumps(item, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("%s carries forbidden punctuation or encoding" % row_id)
    return item


def summary(rows):
    return {
        "by_country": dict(sorted(Counter(
            item["country"] for item in rows).items())),
        "by_parent": dict(sorted(Counter(
            item["parent"] for item in rows).items())),
        "by_rank": dict(sorted(Counter(
            item["rank"] for item in rows).items())),
        "total": len(rows),
        "contact_bodies": sum(bool(item.get("emails") or item.get("phones"))
                              for item in rows),
        "email_bodies": sum(bool(item.get("emails")) for item in rows),
        "phone_bodies": sum(bool(item.get("phones")) for item in rows),
        "public_email_values": sum(len(item.get("emails") or [])
                                   for item in rows),
        "public_phone_values": sum(len(item.get("phones") or [])
                                   for item in rows),
        "body_owned_sites": sum(bool(item.get("site")) for item in rows),
        "address_bodies": sum(bool(item.get("address")) for item in rows),
    }


def check_ledger():
    ledger = load_json(LEDGER)
    if (ledger.get("v") != 1 or ledger.get("checked") != CHECKED or
            ledger.get("countries") != ["AQ"]):
        raise ValueError("Antarctica candidate ledger header is stale")
    if ledger.get("published_summary") != EXPECTED_SUMMARY:
        raise ValueError("Antarctica candidate ledger summary is stale")
    published = ledger.get("published_bodies") or []
    audits = ledger.get("official_jurisdiction_audit") or []
    exclusions = ledger.get("exclusions") or []
    if len(published) != 4 or len(audits) != 4 or len(exclusions) != 2:
        raise ValueError("Antarctica evidence ledger is incomplete")
    if {entry.get("body_id") for entry in published} != {
            item["id"] for item in ALL_ROWS}:
        raise ValueError("Antarctica published-body ledger is stale")
    for entry in published + audits + exclusions:
        bounded_https(entry.get("sources"),
                      entry.get("body_id") or
                      entry.get("jurisdiction") or
                      entry.get("name") or "ledger entry")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("Antarctica ledger carries forbidden punctuation")


def validate_public_parents_and_collisions(rows):
    public = load_json(PUBLIC_INDEX)
    parent_ids = {item.get("id") for item in public.get("rows") or []}
    missing = set(ROWS) - parent_ids
    if missing:
        raise ValueError("unknown public parents: %s" %
                         ", ".join(sorted(missing)))
    proposed = {item["id"]: item for item in rows}
    for parent in ROWS:
        path = ROOT / "data" / "directory" / (parent + ".v1.json")
        if not path.exists():
            continue
        payload = load_json(path)
        for item in payload.get("rows") or []:
            if item.get("id") in proposed and item != proposed[item["id"]]:
                raise ValueError("public row differs for %s" % item["id"])
            if (item.get("id") not in proposed and
                    item.get("country") == "AQ" and
                    (item.get("name") in {row["name"] for row in rows} or
                     normalized(item.get("address") or []) in {
                         normalized(row.get("address") or []) for row in rows
                     })):
                raise ValueError("possible Antarctica collision: %s" %
                                 item.get("id"))


def build():
    payloads = {}
    seen = set(ROWS)
    all_rows = []
    for parent, source_rows in ROWS.items():
        rows = []
        for source in source_rows:
            item = clean(source)
            row_id = item["id"]
            if row_id in seen:
                raise ValueError("duplicate row id: %s" % row_id)
            if item.get("parent") != parent:
                raise ValueError("%s belongs to the wrong parent" % row_id)
            seen.add(row_id)
            rows.append(item)
            all_rows.append(item)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s must publish %d rows" %
                             (parent, EXPECTED[parent]))
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "country": "AQ",
            "rows": rows,
        }
    if summary(all_rows) != EXPECTED_SUMMARY:
        raise ValueError("Antarctica summary is stale")
    check_ledger()
    validate_public_parents_and_collisions(all_rows)
    return payloads


def live_check():
    for url, needles in LIVE_EXPECTATIONS.items():
        request = Request(url, headers={"User-Agent": "Mozilla/5.0 Plithos directory audit"})
        with urlopen(request, timeout=35) as response:
            text = response.read().decode("utf-8", "replace")
        folded = text.casefold()
        if not all(needle.casefold() in folded for needle in needles):
            raise ValueError("live source changed: %s" % url)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    parser.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    if not (args.check or args.dump):
        parser.error("choose --check or --dump")
    try:
        payloads = build()
        if args.check_live:
            live_check()
    except (OSError, ValueError) as exc:
        print("Antarctica directory: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2))
    else:
        print("Antarctica directory check passed: 4 bodies, 3 parents, "
              "4 emails, 2 phones")
        if args.check_live:
            print("Antarctica live checks passed: %d current sources" %
                  len(LIVE_EXPECTATIONS))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
