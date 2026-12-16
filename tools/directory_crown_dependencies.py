#!/usr/bin/env python3
"""Current Orthodox bodies in Guernsey, Jersey, and the Isle of Man.

Current official archdiocesan rosters establish one Ecumenical Patriarchate
community in Guernsey, one Ecumenical Patriarchate community in Jersey, and
Romanian Orthodox missions in Jersey and the Isle of Man, and a
Sourozh parish in the Isle of Man.

    python tools/directory_crown_dependencies.py --check
    python tools/directory_crown_dependencies.py --dump
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


CHECKED = "2026-12-16"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "crown_dependencies.json"
)
COUNTRIES = {"GG", "IM", "JE"}

ROWS = {'ep-thyateira': [{'id': 'gg-ep-guernsey-all-saints-community',
                   'parent': 'ep-thyateira',
                   'kind': 'parish',
                   'rank': 'Community',
                   'name': 'Orthodox Community of All Saints in Guernsey',
                   'local': 'Ἑλληνορθόδοξος Κοινότης Ἁγίων Πάντων',
                   'seat': 'Saint Peter Port',
                   'country': 'GG',
                   'phones': ['+44 1481 730712', '+44 7911 720447'],
                   'checked': '2026-12-16',
                   'contact_checked': '2026-12-16',
                   'sources': ['https://www.thyateira.org.uk/archdiocese/communities/guernsey/',
                               'https://ec-patr.org/entities/iera-arxiepiskopi-thyateiron-megalis-vretanias/',
                               'https://holytrinityoxford.org.uk/wp-content/uploads/2024/10/CommunityBulletin89.pdf'],
                   'contact_sources': ['https://www.thyateira.org.uk/archdiocese/communities/guernsey/',
                                       'https://ec-patr.org/entities/iera-arxiepiskopi-thyateiron-megalis-vretanias/'],
                   'emails': ['wolseyx@me.com']},
                  {'id': 'je-ep-saint-helier-simon-andrew-philon-community',
                   'parent': 'ep-thyateira',
                   'kind': 'parish',
                   'rank': 'Community',
                   'name': 'Orthodox Community of Saints Simon, Andrew the Apostle, and '
                           'Philon in Jersey',
                   'local': 'Ἑλληνορθόδοξος Κοινότης Ἁγίων Σίμωνος, Ἀνδρέου Ἀποστόλου καί '
                            'Φίλωνος',
                   'seat': 'Saint Helier',
                   'country': 'JE',
                   'emails': ['ginasocrates@yahoo.co.uk'],
                   'phones': ['+44 1534 744687'],
                   'checked': '2026-12-16',
                   'contact_checked': '2026-12-16',
                   'sources': ['https://www.thyateira.org.uk/archdiocese/communities/jersey/',
                               'https://ec-patr.org/entities/iera-arxiepiskopi-thyateiron-megalis-vretanias/',
                               'https://jerseyeveningpost.com/news/2023/10/17/disused-st-helier-church-on-the-market-with-guide-price-of-11-million/'],
                   'contact_sources': ['https://www.thyateira.org.uk/archdiocese/communities/jersey/',
                                       'https://ec-patr.org/entities/iera-arxiepiskopi-thyateiron-megalis-vretanias/']}],
 'ro-great-britain': [{'id': 'im-ro-douglas-john-baptist-mission',
                       'parent': 'ro-great-britain',
                       'kind': 'parish',
                       'rank': 'Mission',
                       'name': 'Mission of the Nativity of Saint John the Baptist, the '
                               'Forerunner, in Douglas',
                       'local': 'Mission Nativity of St. John the Baptist, the Forerunner',
                       'seat': 'Douglas',
                       'country': 'IM',
                       'address': ["St George's Church",
                                   'Upper Church Street',
                                   'Douglas, Isle of Man IM1 1EE'],
                       'emails': ['bisericaisleofman@gmail.com',
                                  'fr.ciprianbadin@parohiapreston.org.uk'],
                       'phones': ['+44 7895 600157'],
                       'checked': '2026-12-16',
                       'contact_checked': '2026-12-16',
                       'sources': ['https://roarch.org.uk/north-deanery/',
                                   'https://roarch.org.uk/parishes-england/',
                                   'https://patriarhia.ro/en/organization-of-the-romanian-orthodox-church/metropolises/romanian-orthodox-metropolis-of-western-and-southern-europe/'],
                       'contact_sources': ['https://roarch.org.uk/north-deanery/']},
                      {'id': 'je-ro-saint-saviour-mission',
                       'parent': 'ro-great-britain',
                       'kind': 'parish',
                       'rank': 'Mission',
                       'name': 'Romanian Orthodox Mission on Jersey Island',
                       'local': 'Jersey Island Orthodox Mission',
                       'seat': 'Saint Saviour',
                       'country': 'JE',
                       'address': ["St Luke's Church",
                                   'La Route du Fort',
                                   'St Saviour, Jersey JE2 7PA'],
                       'emails': ['neluvasilica@gmail.com'],
                       'phones': ['+44 7518 529068'],
                       'checked': '2026-12-16',
                       'contact_checked': '2026-12-16',
                       'sources': ['https://roarch.org.uk/ro/protopopiatul-londrei-si-al-angliei-de-est/',
                                   'https://roarch.org.uk/parishes-england/',
                                   'https://patriarhia.ro/en/organization-of-the-romanian-orthodox-church/metropolises/romanian-orthodox-metropolis-of-western-and-southern-europe/'],
                       'contact_sources': ['https://roarch.org.uk/ro/protopopiatul-londrei-si-al-angliei-de-est/']}],
 'ru-sourozh': [{'id': 'im-sourozh-douglas-royal-passion-bearers',
                 'parent': 'ru-sourozh',
                 'kind': 'parish',
                 'rank': 'Parish',
                 'name': 'Parish of the Royal Passion-Bearers',
                 'local': 'Приход святых Царственных страстотерпцев',
                 'country': 'IM',
                 'seat': 'Douglas',
                 'address': ["St Matthew's Church",
                             'North Quay, Ridgeway Street',
                             'Douglas',
                             'IM1 1EL'],
                 'founded': '2008',
                 'sources': ['https://www.sourozh.org/parishes-eng/',
                             'https://www.achurchnearyou.com/church/17674/find-us/',
                             'https://www.sourozh.org/maineng/2010/10/16/the-first-baptism-took-place-on-the-isle-of-man.html'],
                 'checked': '2026-12-16',
                 'phones': ['07624 430967'],
                 'emails': ['i.r.stone@mcb.net'],
                 'contact_sources': ['https://www.sourozh.org/parishes-eng/'],
                 'contact_checked': '2026-12-16'}]}

ALL_ROWS = [item for rows in ROWS.values() for item in rows]
ENGLISH_NAMES = {item["id"]: item["name"] for item in ALL_ROWS}
ENGLISH_SEATS = {item["seat"]: item["seat"] for item in ALL_ROWS}
EXPECTED = {'ep-thyateira': 2, 'ro-great-britain': 2, 'ru-sourozh': 1}
EXPECTED_SUMMARY = {'by_country': {'GG': 1, 'IM': 2, 'JE': 2},
 'by_parent': {'ep-thyateira': 2, 'ro-great-britain': 2, 'ru-sourozh': 1},
 'by_rank': {'Community': 2, 'Mission': 2, 'Parish': 1},
 'total': 5,
 'contact_bodies': 5,
 'email_bodies': 5,
 'phone_bodies': 5,
 'public_email_values': 6,
 'public_phone_values': 6,
 'body_owned_sites': 0,
 'address_bodies': 3}
ALLOWED_RANKS = {"Community", "Mission", "Parish"}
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
    if len(candidates) != 5 or len(audits) != 6:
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
    print("Crown Dependencies: 5 current bodies in Guernsey, Jersey, "
          "and the Isle of Man")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
