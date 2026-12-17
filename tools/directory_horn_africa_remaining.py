#!/usr/bin/env python3
"""Current canonical Eastern Orthodox bodies in the Horn of Africa.

Current Alexandrian records establish two exact Greek community churches in
Eritrea. Djibouti, Somalia, and Somaliland have no exact body that survives a
current competent-source check. Ethiopia's existing package remains separate.

    python tools/directory_horn_africa_remaining.py --check
    python tools/directory_horn_africa_remaining.py --check --check-live
    python tools/directory_horn_africa_remaining.py --dump
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "horn_africa_remaining.json"
)
COUNTRIES = {"DJ", "ER", "SO"}

AX_AKSUM = (
    "https://www.patriarchateofalexandria.com/archdioceses/"
    "holy-archdiocese-of-aksum/?lang=en"
)
ER_ASMARA = (
    "https://orthodoxtimes.com/"
    "the-greek-orthodox-church-of-eritrea-rose-from-the-ashes/"
)
ER_KEREN = (
    "https://orthodoxtimes.com/"
    "divine-liturgy-after-40-years-in-keren-eritrea/"
)
DJ_COMMUNITY = (
    "https://orthodoxtimes.com/"
    "the-president-of-the-greek-community-of-djibouti-fell-asleep-in-the-lord/"
)
RU_NORTH = (
    "https://exarchate-africa.ru/en/dioceses_cat/"
    "diocese-of-north-africa/"
)

AX_EMAILS = ["Metropolitanpetros@gmail.com"]
AX_PHONES = ["+251 11 112 26459", "+27 82 566 4032"]


def ax_row(row_id, rank, name, local, seat, dedication, report):
    return {
        "id": row_id,
        "parent": "ax-aksum",
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "ER",
        "dedication": dedication,
        "address": [seat, "Eritrea"],
        "emails": list(AX_EMAILS),
        "phones": list(AX_PHONES),
        "checked": CHECKED,
        "contact_checked": CHECKED,
        "sources": [AX_AKSUM, report],
        "contact_sources": [AX_AKSUM],
    }


ROWS = {
    "ax-aksum": [
        ax_row(
            "er-ax-asmara-annunciation-theotokos",
            "Community Church",
            "Community Church of the Annunciation of the Theotokos in Asmara",
            "Community Church of Evangelistria Virgin Mary",
            "Asmara",
            "The Annunciation of the Theotokos",
            ER_ASMARA,
        ),
        ax_row(
            "er-ax-keren-john-baptist",
            "Church",
            "Church of the Holy Forerunner and John the Baptist in Keren",
            "Holy Church of the Holy Forerunner and John the Baptist",
            "Keren",
            "The Holy Forerunner and John the Baptist",
            ER_KEREN,
        ),
    ],
}

VENUE_REVIEW = {'er-ax-asmara-annunciation-theotokos': {'address': ['Selam Street', 'Asmara, Eritrea'],
                                         'sources': ['https://www.patriarchateofalexandria.com/archdioceses/iera-mitropoli-axomis/',
                                                     'https://orthodoxtimes.com/the-greek-orthodox-church-of-eritrea-rose-from-the-ashes/',
                                                     'https://whc.unesco.org/document/155767#page=63'],
                                         'checked': '2026-12-16'},
 'er-ax-keren-john-baptist': {'address': ['Near the large mosque', 'Keren, Eritrea'],
                              'sources': ['https://www.patriarchateofalexandria.com/archdioceses/iera-mitropoli-axomis/',
                                          'https://orthodoxtimes.com/divine-liturgy-after-40-years-in-keren-eritrea/',
                                          'https://shabait.com/amp/2019/01/22/keren-home-of-art-deco-buildings-part-ii/'],
                              'checked': '2026-12-16'}}
for _row in ROWS["ax-aksum"]:
    _row.update(VENUE_REVIEW[_row["id"]])

ALL_ROWS = [row for rows in ROWS.values() for row in rows]
ENGLISH_NAMES = {row["id"]: row["name"] for row in ALL_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ALL_ROWS}
EXPECTED = {"ax-aksum": 2}
EXPECTED_SUMMARY = {
    "by_country": {"ER": 2},
    "by_parent": {"ax-aksum": 2},
    "by_rank": {"Church": 1, "Community Church": 1},
    "total": 2,
    "contact_bodies": 2,
    "email_bodies": 2,
    "phone_bodies": 2,
    "public_email_values": 2,
    "public_phone_values": 4,
    "body_owned_sites": 0,
    "address_bodies": 2,
}
ALLOWED_RANKS = {"Church", "Community Church"}
FORBIDDEN = ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")
LIVE_SOURCES = [AX_AKSUM, ER_ASMARA, ER_KEREN, DJ_COMMUNITY, RU_NORTH]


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
    if row.get("checked") != VENUE_REVIEW.get(row_id, {}).get("checked", CHECKED):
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
        if row.get("contact_checked") != CHECKED:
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
        "by_rank": dict(sorted(Counter(row["rank"] for row in rows).items())),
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


def check_live():
    for url in LIVE_SOURCES:
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=30) as response:
            if response.status != 200:
                raise ValueError("live source returned %s: %s" %
                                 (response.status, url))
            content_type = response.headers.get("Content-Type", "").lower()
            if "html" not in content_type:
                raise ValueError("live source is not HTML: %s" % url)


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        if args.check_live:
            check_live()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Horn of Africa: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("Horn of Africa: 2 current exact bodies in Eritrea; Djibouti, "
          "Somalia, and Somaliland audited without another exact current "
          "Eastern Orthodox body")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
