#!/usr/bin/env python3
"""Current canonical bodies in four remaining Southeast Asian states.

Current official rosters establish one named body in Myanmar and one in
Timor-Leste. Brunei remains territorial scope without an exact named body.
Papua New Guinea has current pastoral activity and Orthodox faithful, but no
competent current source names a separately organized worship body.

    python tools/directory_southeast_asia_remaining.py --check
    python tools/directory_southeast_asia_remaining.py --dump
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
    "southeast_asia_remaining.json"
)
COUNTRIES = {"BN", "MM", "PG", "TL"}

EXARCHATE_MAP = "https://exarchate.asia/en/karta-prihodov/"
MYANMAR_CURRENT = (
    "https://exarchate.asia/2026/09/01/"
    "nastoyatel-hrama-preobrazheniya-gospodnya-v-yangone-prinyal-"
    "uchastie-v-meropriyatii-po-sluchayu-dnya-znanij/"
)
MYANMAR_WORSHIP = (
    "https://exarchate.asia/2026/03/21/"
    "v-myanme-vpervye-soversheno-tainstvo-soborovaniya/"
)
OMSGSA_TIMOR = "https://omsgsa.org/parishes-indonesia"
OMSGSA_SCOPE = "https://omsgsa.org/about-us"


ROWS = {
    "ru-thailand": [
        {
            "id": "mm-ru-yangon-transfiguration",
            "parent": "ru-thailand",
            "kind": "parish",
            "rank": "Parish",
            "name": "Parish of the Transfiguration of the Lord in Yangon",
            "local": "Приход Преображения Господня в Янгоне",
            "seat": "Yangon",
            "country": "MM",
            "dedication": "The Transfiguration of the Lord",
            "address": ["Yangon, Myanmar"],
            "phones": ["+7 915 300 34 08"],
            "checked": CHECKED,
            "contact_checked": CHECKED,
            "sources": [EXARCHATE_MAP, MYANMAR_CURRENT, MYANMAR_WORSHIP],
            "contact_sources": [EXARCHATE_MAP],
        },
    ],
    "ep-singapore": [
        {
            "id": "tl-ep-dili-apostle-andrew",
            "parent": "ep-singapore",
            "kind": "parish",
            "rank": "Orthodox Community",
            "name": "Orthodox Community of the Apostle Andrew in Dili",
            "local": "Orthodox Community Apostle Andreas",
            "seat": "Dili",
            "country": "TL",
            "dedication": "The Holy Apostle Andrew",
            "address": ["Bebonuk, Dili, Timor-Leste"],
            "emails": ["office@omsgsa.org"],
            "phones": ["+65 9015 3735"],
            "checked": CHECKED,
            "contact_checked": CHECKED,
            "sources": [OMSGSA_TIMOR],
            "contact_sources": [OMSGSA_SCOPE],
        },
    ],
}

CONTACT_REVIEW = {'mm-ru-yangon-transfiguration': {'address': ['No. 63/A, Nat Mouk Yeik Thar Lane 1, Nat Mouk '
                                              'Road',
                                              'Bahan Township, Yangon, Myanmar'],
                                  'phones': ['+79153003408'],
                                  'emails': ['morozivanich@yandex.ru'],
                                  'languages': ['Church Slavonic'],
                                  'contact_sources': ['https://dioceseofthailand.org/%D0%BC%D1%8C%D0%B0%D0%BD%D0%BC%D0%B0/',
                                                      'https://exarchate.asia/karta-prihodov/'],
                                  'contact_checked': '2026-12-16',
                                  'sources': ['https://dioceseofthailand.org/%D0%BC%D1%8C%D0%B0%D0%BD%D0%BC%D0%B0/',
                                              'https://exarchate.asia/karta-prihodov/',
                                              'https://exarchate.asia/2026/09/01/nastoyatel-hrama-preobrazheniya-gospodnya-v-yangone-prinyal-uchastie-v-meropriyatii-po-sluchayu-dnya-znanij/'],
                                  'checked': '2026-12-16'},
 'tl-ep-dili-apostle-andrew': {'emails': ['marcelinodcarvalho@gmail.com'],
                               'phones': [],
                               'contact_sources': ['https://omsgsa.org/parishes-indonesia',
                                                   'https://www.omsgsa.org/wp-content/uploads/2020/04/Horos-May-2021-English.pdf#page=25'],
                               'contact_checked': '2026-12-16',
                               'checked': '2026-12-16',
                               'sources': ['https://omsgsa.org/parishes-indonesia',
                                           'https://www.omsgsa.org/wp-content/uploads/2020/04/Horos-May-2021-English.pdf#page=25']}}

for row in [item for branch in ROWS.values() for item in branch]:
    row.update(CONTACT_REVIEW.get(row["id"], {}))


ALL_ROWS = [row for rows in ROWS.values() for row in rows]
ENGLISH_NAMES = {row["id"]: row["name"] for row in ALL_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ALL_ROWS}
EXPECTED = {"ep-singapore": 1, "ru-thailand": 1}
EXPECTED_SUMMARY = {'by_country': {'MM': 1, 'TL': 1},
 'by_parent': {'ep-singapore': 1, 'ru-thailand': 1},
 'total': 2,
 'contact_bodies': 2,
 'email_bodies': 2,
 'phone_bodies': 1,
 'public_email_values': 2,
 'public_phone_values': 1,
 'body_owned_sites': 0,
 'address_bodies': 2}
ALLOWED_RANKS = {"Orthodox Community", "Parish"}
FORBIDDEN = ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")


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
    row = {key: value for key, value in source.items()
           if value not in (None, "", [])}
    row_id = row.get("id")
    if row.get("checked") not in {CHECKED, "2026-12-16"}:
        raise ValueError("%s has the wrong checked date" % row_id)
    if not row_id or not re.fullmatch(r"[a-z0-9-]+", row_id):
        raise ValueError("%s is not a stable ASCII id" % row_id)
    if row.get("country") not in COUNTRIES:
        raise ValueError("%s has an unexpected country" % row_id)
    if row.get("kind") != "parish" or row.get("rank") not in ALLOWED_RANKS:
        raise ValueError("%s has an unsupported type" % row_id)
    for key in ("name", "local", "seat", "dedication"):
        if not row.get(key):
            raise ValueError("%s lacks %s" % (row_id, key))
    row["sources"] = bounded_https(row.get("sources"), row_id)
    row["cite"] = list(row["sources"])
    for key in ("address", "emails", "phones"):
        if row.get(key) and (
                not isinstance(row[key], list) or
                not all(isinstance(value, str) and value.strip()
                        for value in row[key])):
            raise ValueError("%s has invalid %s" % (row_id, key))
    if row.get("emails") or row.get("phones"):
        if row.get("contact_checked") != row["checked"]:
            raise ValueError("%s lacks a current contact check" % row_id)
        row["contact_sources"] = bounded_https(
            row.get("contact_sources"), "%s contact" % row_id)
    rendered = json.dumps(row, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("%s carries forbidden punctuation" % row_id)
    return row


def summary(rows):
    return {
        "by_country": dict(sorted(Counter(row["country"] for row in rows).items())),
        "by_parent": dict(sorted(Counter(row["parent"] for row in rows).items())),
        "total": len(rows),
        "contact_bodies": sum(bool(row.get("emails") or row.get("phones"))
                              for row in rows),
        "email_bodies": sum(bool(row.get("emails")) for row in rows),
        "phone_bodies": sum(bool(row.get("phones")) for row in rows),
        "public_email_values": sum(len(row.get("emails") or []) for row in rows),
        "public_phone_values": sum(len(row.get("phones") or []) for row in rows),
        "body_owned_sites": sum(bool(row.get("site")) for row in rows),
        "address_bodies": sum(bool(row.get("address")) for row in rows),
    }


def build():
    payloads = {}
    seen = set(ROWS)
    all_rows = []
    for parent, source_rows in ROWS.items():
        rows = []
        countries = set()
        for source in source_rows:
            row = clean(source)
            row_id = row["id"]
            if row_id in seen:
                raise ValueError("duplicate row id: %s" % row_id)
            if row.get("parent") != parent:
                raise ValueError("%s belongs to the wrong parent" % row_id)
            seen.add(row_id)
            countries.add(row["country"])
            rows.append(row)
            all_rows.append(row)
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
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if ledger.get("checked") != CHECKED:
        raise ValueError("candidate ledger has the wrong checked date")
    if ledger.get("published_summary") != EXPECTED_SUMMARY:
        raise ValueError("candidate ledger summary is out of sync")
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
        print("directory remaining Southeast Asia: %s" % exc,
              file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("Remaining Southeast Asia: 2 current bodies in Myanmar and "
          "Timor-Leste; Brunei and Papua New Guinea audited without an "
          "exact current named body")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
