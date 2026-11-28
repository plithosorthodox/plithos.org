#!/usr/bin/env python3
"""Current Orthodox bodies in Guernsey, Jersey, and the Isle of Man.

Current official archdiocesan rosters establish one Ecumenical Patriarchate
community in Guernsey, one Ecumenical Patriarchate community in Jersey, and
Romanian Orthodox missions in Jersey and the Isle of Man.

    python tools/directory_crown_dependencies.py --check
    python tools/directory_crown_dependencies.py --dump
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "crown_dependencies.json"
)
COUNTRIES = {"GG", "IM", "JE"}

EP_CHANNEL_ISLANDS = (
    "https://www.thyateira.org.uk/category/"
    "archdiocese/communities/channel-islands/"
)
EP_GUERNSEY = (
    "https://www.thyateira.org.uk/archdiocese/"
    "communities/guernsey/"
)
EP_JERSEY = (
    "https://www.thyateira.org.uk/archdiocese/"
    "communities/jersey/"
)
RO_GREAT_BRITAIN = "https://roarch.org.uk/parishes-england/"
RO_PATRIARCHATE = (
    "https://patriarhia.ro/en/organization-of-the-romanian-orthodox-church/"
    "metropolises/romanian-orthodox-metropolis-of-western-and-southern-europe/"
)
ANTIOCH_BRITISH_ISLES = (
    "https://www.antiochian-orthodox.com/parish-directory"
)
SOUROZH = "https://www.sourozh.org/parishes-eng"
ROCOR = (
    "https://orthodox-europe.org/wp-content/uploads/2025/12/"
    "2026-Diocese-of-GB-and-W-Europe-Directory-PDF.pdf"
)
SERBIAN = "https://eparhija.uk/parohije/"


ROWS = {
    "ep-thyateira": [
        {
            "id": "gg-ep-guernsey-all-saints-community",
            "parent": "ep-thyateira",
            "kind": "parish",
            "rank": "Community",
            "name": "Orthodox Community of All Saints in Guernsey",
            "local": "Orthodox Community of All Saints",
            "seat": "Guernsey",
            "country": "GG",
            "phones": ["+44 1481 730712"],
            "checked": CHECKED,
            "contact_checked": CHECKED,
            "sources": [EP_GUERNSEY, EP_CHANNEL_ISLANDS],
            "contact_sources": [EP_GUERNSEY],
        },
        {
            "id": "je-ep-saint-helier-simon-andrew-philon-community",
            "parent": "ep-thyateira",
            "kind": "parish",
            "rank": "Community",
            "name": (
                "Orthodox Community of Saints Simon, Andrew the Apostle, "
                "and Philon in Jersey"
            ),
            "local": (
                "Orthodox Community of Ss. Simon, Andrew the Apostle and "
                "Philon"
            ),
            "seat": "Saint Helier",
            "country": "JE",
            "address": [
                "St Simon's Anglican Church",
                "Great Union Road",
                "St Helier, Jersey JE2 3BW",
            ],
            "emails": ["ginasocrates@yahoo.co.uk"],
            "phones": ["+44 1534 744687"],
            "checked": CHECKED,
            "contact_checked": CHECKED,
            "sources": [EP_JERSEY, EP_CHANNEL_ISLANDS],
            "contact_sources": [EP_JERSEY],
        },
    ],
    "ro-great-britain": [
        {
            "id": "im-ro-douglas-john-baptist-mission",
            "parent": "ro-great-britain",
            "kind": "parish",
            "rank": "Mission",
            "name": (
                "Mission of the Nativity of Saint John the Baptist, the "
                "Forerunner, in Douglas"
            ),
            "local": (
                "Mission Nativity of St. John the Baptist, the Forerunner"
            ),
            "seat": "Douglas",
            "country": "IM",
            "address": [
                "St George's Church",
                "Upper Church Street",
                "Douglas, Isle of Man IM1 1EE",
            ],
            "emails": [
                "bisericaisleofman@gmail.com",
                "fr.ciprianbadin@parohiapreston.org.uk",
            ],
            "phones": ["+44 7895 600157"],
            "checked": CHECKED,
            "contact_checked": CHECKED,
            "sources": [RO_GREAT_BRITAIN, RO_PATRIARCHATE],
            "contact_sources": [RO_GREAT_BRITAIN],
        },
        {
            "id": "je-ro-saint-saviour-mission",
            "parent": "ro-great-britain",
            "kind": "parish",
            "rank": "Mission",
            "name": "Romanian Orthodox Mission on Jersey Island",
            "local": "Jersey Island Orthodox Mission",
            "seat": "Saint Saviour",
            "country": "JE",
            "address": [
                "St Luke's Church",
                "La Route du Fort",
                "St Saviour, Jersey JE2 7PA",
            ],
            "emails": ["neluvasilica@gmail.com"],
            "phones": ["+44 7518 529068"],
            "checked": CHECKED,
            "contact_checked": CHECKED,
            "sources": [RO_GREAT_BRITAIN, RO_PATRIARCHATE],
            "contact_sources": [RO_GREAT_BRITAIN],
        },
    ],
}

ALL_ROWS = [item for rows in ROWS.values() for item in rows]
ENGLISH_NAMES = {item["id"]: item["name"] for item in ALL_ROWS}
ENGLISH_SEATS = {item["seat"]: item["seat"] for item in ALL_ROWS}
EXPECTED = {"ep-thyateira": 2, "ro-great-britain": 2}
EXPECTED_SUMMARY = {
    "by_country": {"GG": 1, "IM": 1, "JE": 2},
    "by_parent": {"ep-thyateira": 2, "ro-great-britain": 2},
    "by_rank": {"Community": 2, "Mission": 2},
    "total": 4,
    "contact_bodies": 4,
    "email_bodies": 3,
    "phone_bodies": 4,
    "public_email_values": 4,
    "public_phone_values": 4,
    "body_owned_sites": 0,
    "address_bodies": 3,
}
ALLOWED_RANKS = {"Community", "Mission"}
FORBIDDEN = (
    "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd"
)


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
    if item.get("kind") != "parish" or item.get("rank") not in ALLOWED_RANKS:
        raise ValueError("%s has an unsupported type" % row_id)
    for key in ("name", "local", "seat"):
        if not item.get(key):
            raise ValueError("%s lacks %s" % (row_id, key))
    item["sources"] = bounded_https(item.get("sources"), row_id)
    item["cite"] = list(item["sources"])
    for key in ("address", "emails", "phones"):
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
    if item.get("contact_checked") != CHECKED:
        raise ValueError("%s lacks a current contact check" % row_id)
    item["contact_sources"] = bounded_https(
        item.get("contact_sources"), "%s contact" % row_id)
    if item.get("site"):
        raise ValueError(
            "%s incorrectly treats a higher-level source as a body site" %
            row_id
        )
    rendered = json.dumps(item, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("%s carries forbidden punctuation" % row_id)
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
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("checked") != CHECKED or
            ledger.get("countries") != ["GG", "IM", "JE"]):
        raise ValueError("candidate ledger header is stale")
    if ledger.get("published_summary") != EXPECTED_SUMMARY:
        raise ValueError("candidate ledger summary is out of sync")
    candidates = ledger.get("candidates") or []
    audits = ledger.get("official_jurisdiction_audit") or []
    if len(candidates) != 4 or len(audits) != 6:
        raise ValueError("candidate or jurisdiction audit count is stale")
    ids = [entry.get("candidate_id") for entry in candidates]
    if len(ids) != len(set(ids)) or any(not value for value in ids):
        raise ValueError("candidate ids are missing or duplicated")
    for entry in candidates + audits:
        bounded_https(entry.get("sources"), entry.get("candidate_id") or
                      entry.get("jurisdiction") or "ledger entry")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("candidate ledger carries forbidden punctuation")


def build():
    payloads = {}
    seen = set(ROWS)
    all_rows = []
    for parent, source_rows in ROWS.items():
        rows = []
        countries = set()
        for source in source_rows:
            item = clean(source)
            row_id = item["id"]
            if row_id in seen:
                raise ValueError("duplicate row id: %s" % row_id)
            if item.get("parent") != parent:
                raise ValueError("%s belongs to the wrong parent" % row_id)
            seen.add(row_id)
            countries.add(item["country"])
            rows.append(item)
            all_rows.append(item)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s must publish %d rows" %
                             (parent, EXPECTED[parent]))
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "countries": sorted(countries),
            "rows": rows,
        }
    observed = summary(all_rows)
    if observed != EXPECTED_SUMMARY:
        raise ValueError("summary mismatch: %s" % observed)
    if set(ENGLISH_NAMES) != {item["id"] for item in all_rows}:
        raise ValueError("English name map is out of sync")
    check_ledger()
    return payloads


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Crown Dependencies: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("Crown Dependencies: 4 current exact bodies in Guernsey, Jersey, "
          "and the Isle of Man")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
