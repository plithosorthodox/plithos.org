#!/usr/bin/env python3
"""Current canonical bodies in the southern Indian Ocean and nearby states.

Current official records establish one exact worship body in Mauritius. The
other countries and territories remain territorial scope, visiting worship,
an organization still being formed, or bodies without a current renewal.

    python tools/directory_southern_indian_ocean.py --check
    python tools/directory_southern_indian_ocean.py --check --check-live
    python tools/directory_southern_indian_ocean.py --dump
"""

import argparse
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "southern_indian_ocean.json"
)
COUNTRIES = {"KM", "LS", "MU", "NA", "RE", "SC", "SZ", "YT"}

RU_SOUTH = (
    "https://exarchate-africa.ru/en/dioceses_cat/"
    "south-african-diocese/"
)
RU_MAURITIUS = (
    "https://exarchate-africa.ru/en/news/"
    "on-the-16th-sunday-after-pentecost-the-patriarchal-exarch-of-africa-"
    "celebrated-the-liturgy-at-the-church-of-the-transfiguration-in-the-"
    "capital-of-mauritius/"
)
RU_SEYCHELLES = (
    "https://exarchate-africa.ru/en/news/"
    "series-of-meetings-held-in-the-republic-of-the-seychelles-to-"
    "coordinate-church-life/"
)
AX_GOOD_HOPE = (
    "https://www.patriarchateofalexandria.com/archdioceses/"
    "holy-archdiocese-of-the-cape-of-good-hope/?lang=en"
)
AX_MADAGASCAR = (
    "https://www.patriarchateofalexandria.com/archdioceses/"
    "holy-archdiocese-of-antananarivo-and-north-madagascar/?lang=en"
)


ROWS = {
    "ru-south-africa": [
        {
            "id": "mu-ru-port-louis-transfiguration",
            "parent": "ru-south-africa",
            "kind": "parish",
            "rank": "Parish",
            "name": "Parish of the Transfiguration of the Lord in Port Louis",
            "local": "Приход Преображения Господня",
            "seat": "Port Louis",
            "country": "MU",
            "dedication": "The Transfiguration of the Lord",
            "address": ["RFHG+632, Port Louis, Mauritius"],
            "emails": ["dimitrymatienko@gmail.com", "otecdmitrii@icloud.com"],
            "phones": ["+7 977 550 29 91"],
            "checked": CHECKED,
            "contact_checked": CHECKED,
            "sources": [RU_SOUTH, RU_MAURITIUS],
            "contact_sources": [RU_SOUTH],
        },
    ],
}

ROWS['ax-guinea'] = [{   'id': 're-ax-nativity-theotokos-orthodox-brotherhood',
    'parent': 'ax-guinea',
    'kind': 'parish',
    'rank': 'Community',
    'name': 'Orthodox Brotherhood of the Nativity of the Mother of God in Réunion',
    'local': 'Fraternité Orthodoxe - La Nativité de la Mère de Dieu - La Réunion',
    'seat': 'Saint-Denis',
    'locality': 'Saint-Denis',
    'country': 'RE',
    'site': 'https://www.orthodoxie-reunion.com/',
    'checked': '2026-12-16',
    'sources': [   'https://www.orthodoxie-reunion.com/',
                   'https://orthodoxie.com/premiere-ordination-presbyterale-a-la-reunion/',
                   'https://orthodoxie.com/annuaire/saint-denis-la-reunion-394'],
    'phones': ['+262 692 07 77 20'],
    'contact_checked': '2026-12-16',
    'contact_sources': ['https://orthodoxie.com/annuaire/saint-denis-la-reunion-394'],
    'dedication': 'The Nativity of the Mother of God'}]


ROWS["ax-irinopolis"] = [{'id': 'sc-ax-machabee-saint-dimitrios',
  'parent': 'ax-irinopolis',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Dimitrios Orthodox Parish in Machabée',
  'local': 'Saint Dimitrios Church',
  'seat': 'Machabée',
  'locality': 'Machabée, Glacis',
  'country': 'SC',
  'dedication': 'Saint Dimitrios',
  'sources': ['https://www.patriarchateofalexandria.com/archdioceses/holy-archdiocese-of-irinopolis/?lang=en',
              'https://www.nation.sc/articles/30218/christ-is-risen-orthodox-easter-celebrated-in-seychelles',
              'https://mission.rs/orthodoxy-in-seychelles-an-answered-prayer/'],
  'checked': '2026-12-16'}]

ALL_ROWS = [row for rows in ROWS.values() for row in rows]
ENGLISH_NAMES = {row["id"]: row["name"] for row in ALL_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ALL_ROWS}
EXPECTED = {"ax-guinea": 1, "ru-south-africa": 1, "ax-irinopolis": 1}
EXPECTED_SUMMARY = {
    "by_country": {
        "MU": 1,
        "RE": 1,
        "SC": 1
    },
    "by_parent": {
        "ax-guinea": 1,
        "ax-irinopolis": 1,
        "ru-south-africa": 1
    },
    "total": 3,
    "contact_bodies": 2,
    "email_bodies": 1,
    "phone_bodies": 2,
    "public_email_values": 2,
    "public_phone_values": 2,
    "body_owned_sites": 1,
    "address_bodies": 1
}
FORBIDDEN = ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")
LIVE_SOURCES = [RU_SOUTH, RU_MAURITIUS, RU_SEYCHELLES,
                AX_GOOD_HOPE, AX_MADAGASCAR]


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
    date.fromisoformat(row["checked"])
    if not row_id or not re.fullmatch(r"[a-z0-9-]+", row_id):
        raise ValueError("%s is not a stable ASCII id" % row_id)
    if row.get("country") not in COUNTRIES:
        raise ValueError("%s has an unexpected country" % row_id)
    if row.get("kind") != "parish" or row.get("rank") not in {"Parish", "Community"}:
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
        print("directory southern Indian Ocean: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("Southern Indian Ocean: current bodies in Mauritius, Réunion and Seychelles. "
          "Comoros, Lesotho, Namibia, Eswatini and Mayotte remain in the audit ledger.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
