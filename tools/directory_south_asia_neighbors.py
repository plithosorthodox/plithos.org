#!/usr/bin/env python3
"""Current canonical Eastern Orthodox bodies in South Asia outside India.

This module covers Pakistan and Sri Lanka, plus exact-body audits for
Bangladesh, Nepal, Afghanistan, and the Maldives. Territorial responsibility
alone is not emitted as a worship body. Current Church rosters and reports
control publication; older missions and proposed churches remain in the
companion ledger when their present status is not established.

    python tools/directory_south_asia_neighbors.py --check
    python tools/directory_south_asia_neighbors.py --dump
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
    "south_asia_neighbors.json"
)
COUNTRIES = {"AF", "BD", "LK", "MV", "NP", "PK"}

OMSGSA_PAKISTAN = (
    "https://omsgsa.org/metropolis-of-singapore-01/pakistan"
)
OMSGSA_SCOPE = "https://omsgsa.org/about-us"
PAKISTAN_MISSION = "https://orthodoxpakistan.org/"
PAKISTAN_CONTACT = (
    "https://orthodoxpakistan.org/three-tests-and-a-wedding/"
)

MP_ISLAMABAD_CURRENT = "https://mospat.ru/en/news/94639/"
MP_ISLAMABAD_HISTORY = "https://mospat.ru/en/news/49038/"
MP_LAHORE = "https://mospat.ru/en/news/91603/"
MP_PAKISTAN_EASTER = "https://mospat.ru/ru/news/93135/"
MP_FAISALABAD = "https://mospat.ru/ru/news/93891/"
MP_ISLAMABAD_NATIVITY = "https://sinmis.ru/38388-2/"

ROCOR_PAKISTAN_CURRENT = "https://www.eadiocese.org/news_230316_1"
ROCOR_PAKISTAN_SYNOD = (
    "https://www.synod.com/synod/eng2023/20230123_print_ensynod.html"
)
ROCOR_PAKISTAN_DIRECTORY = (
    "https://www.holytrinitypublications.com/media/"
    "Gratis_ROCOR_Directory-2023_v1.pdf"
)
ROCOR_PAKISTAN_SITE = "https://archangelmichaelmission.wordpress.com/"
ROCOR_PAKISTAN_CONTACT = (
    "https://archangelmichaelmission.wordpress.com/parishes/"
)

SRI_LANKA_HISTORY = (
    "https://sinmis.ru/vozvrashhenie-na-czejlon-o-missii-russkoj-"
    "pravoslavnoj-czerkvi/"
)
SRI_LANKA_2026 = (
    "https://sinmis.ru/zamestitel-predsedatelya-smo-po-vneshnej-missii-"
    "sovershil-sedmuyu-ekspedicziyu-na-shri-lanku-vo-vremya-kotoroj-byl-"
    "ustanovlen-pervyj-poklonnyj-krest/"
)
SRI_LANKA_APRIL_2026 = (
    "https://sinmis.ru/sostoyalas-vosmaya-missionerskaya-ekspedicziya-"
    "sinodalnogo-missionerskogo-otdela-v-shri-lanku/"
)
SRI_LANKA_STUDENTS_2026 = (
    "https://sinmis.ru/dvoe-prihozhan-pravoslavnoj-obshhiny-na-shri-"
    "lanke-pribyli-na-uchyobu-v-moskovskuyu-duhovnuyu-akademiyu/"
)


def body(row_id, parent, country, name, local, seat, rank, sources,
         dedication=None, address=None, site=None, emails=None, phones=None,
         contact_sources=None):
    row = {
        "id": row_id,
        "parent": parent,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": country,
        "checked": CHECKED,
        "sources": sources,
    }
    if dedication:
        row["dedication"] = dedication
    if address:
        row["address"] = address
    if site:
        row["site"] = site
    if emails:
        row["emails"] = emails
    if phones:
        row["phones"] = phones
    if emails or phones:
        row["contact_checked"] = CHECKED
        row["contact_sources"] = list(contact_sources or sources)
    return row


ROCOR_CONTACT = {
    "emails": ["fr.joseph.rocpk@gmail.com", "farooqjp@yahoo.com"],
    "phones": ["+92 321 659 9752"],
    "contact_sources": [ROCOR_PAKISTAN_DIRECTORY, ROCOR_PAKISTAN_CONTACT],
}


ROWS = {
    "ep-singapore": [
        body(
            "pk-ep-wazirabad-annunciation", "ep-singapore", "PK",
            "Annunciation of the Theotokos Orthodox Parish in Wazirabad",
            "Annunciation of Theotokos", "Wazirabad", "Parish",
            [OMSGSA_PAKISTAN, PAKISTAN_MISSION, PAKISTAN_CONTACT],
            "Annunciation of the Theotokos",
            ["Wazirabad, Gujranwala District, Punjab, Pakistan"],
            PAKISTAN_MISSION, ["info@orthodoxpakistan.org"],
            contact_sources=[PAKISTAN_CONTACT],
        ),
    ],
    "russia": [
        body(
            "pk-ru-islamabad-protection-embassy", "russia", "PK",
            "Protection of the Most Holy Theotokos Church at the Russian "
            "Embassy in Islamabad",
            "Храм Покрова Пресвятой Богородицы при Посольстве России в "
            "Исламабаде",
            "Islamabad", "Embassy Church",
            [MP_ISLAMABAD_CURRENT, MP_ISLAMABAD_HISTORY],
            "Protection of the Most Holy Theotokos",
            ["Embassy of the Russian Federation, Islamabad, Pakistan"],
        ),
        body(
            "pk-ru-islamabad-nativity-theotokos", "russia", "PK",
            "Nativity of the Most Holy Theotokos Parish in Islamabad",
            "Храм Рождества Пресвятой Богородицы в Исламабаде",
            "Islamabad", "Parish", [MP_ISLAMABAD_NATIVITY],
            "Nativity of the Most Holy Theotokos",
        ),
        body(
            "pk-ru-lahore-peter-paul", "russia", "PK",
            "Holy Apostles Peter and Paul Church in Lahore",
            "Храм святых апостолов Петра и Павла в Лахоре",
            "Lahore", "Church", [MP_LAHORE, MP_PAKISTAN_EASTER],
            "Holy Apostles Peter and Paul",
        ),
        body(
            "pk-ru-faisalabad-saint-nicholas", "russia", "PK",
            "Saint Nicholas the Wonderworker Orthodox Community in "
            "Faisalabad",
            "Православная община святителя Николая Чудотворца в "
            "Фейсалабаде",
            "Faisalabad", "Orthodox Community",
            [MP_FAISALABAD, MP_PAKISTAN_EASTER],
            "Saint Nicholas the Wonderworker",
        ),
        body(
            "pk-ru-hyderabad-community", "russia", "PK",
            "Russian Orthodox Community in Hyderabad",
            "Русская православная община в Хайдарабаде",
            "Hyderabad", "Worship Community", [MP_PAKISTAN_EASTER],
        ),
        body(
            "lk-ru-mission", "russia", "LK",
            "Russian Orthodox Mission in Sri Lanka",
            "Миссия Русской Православной Церкви на Шри-Ланке",
            "Kurunegala", "Mission",
            [SRI_LANKA_HISTORY, SRI_LANKA_2026, SRI_LANKA_APRIL_2026],
        ),
        body(
            "lk-ru-kurunegala-nicholas-ii", "lk-ru-mission", "LK",
            "Holy Tsar-Martyr Nicholas II Orthodox Community in "
            "Kurunegala",
            "Православная община во имя святого царя-страстотерпца "
            "Николая II в Курунегале",
            "Kurunegala", "Orthodox Community",
            [SRI_LANKA_APRIL_2026, SRI_LANKA_STUDENTS_2026],
            "Holy Tsar-Martyr Nicholas II",
        ),
        body(
            "lk-ru-melsiripura-community", "lk-ru-mission", "LK",
            "Orthodox Community in Melsiripura",
            "Православная община в Мелсирипуре", "Melsiripura",
            "Orthodox Community", [SRI_LANKA_HISTORY],
        ),
        body(
            "lk-ru-kegalle-community", "lk-ru-mission", "LK",
            "Orthodox Community in Kegalle",
            "Православная община в Кегалле", "Kegalle",
            "Orthodox Community", [SRI_LANKA_2026, SRI_LANKA_APRIL_2026],
        ),
        body(
            "lk-ru-kotapola-community", "lk-ru-mission", "LK",
            "Orthodox Community in Kotapola",
            "Православная община в Котаполе", "Kotapola",
            "Orthodox Community", [SRI_LANKA_APRIL_2026],
        ),
        body(
            "lk-ru-south-coast-community", "lk-ru-mission", "LK",
            "Russian-Speaking Orthodox Community of the South Coast of "
            "Sri Lanka",
            "Русскоязычная православная община Южного побережья "
            "Шри-Ланки",
            "Unawatuna", "Worship Community",
            [SRI_LANKA_2026, SRI_LANKA_HISTORY],
        ),
        body(
            "lk-ru-colombo-community", "lk-ru-mission", "LK",
            "Russian Orthodox Community in Colombo",
            "Русская православная община в Коломбо", "Colombo",
            "Worship Community", [SRI_LANKA_2026, SRI_LANKA_HISTORY],
        ),
    ],
    "ru-australia-and-new-zealand-rocor": [
        body(
            "pk-rocor-sargodha-saint-michael",
            "ru-australia-and-new-zealand-rocor", "PK",
            "Saint Michael the Archangel Orthodox Mission in Sargodha",
            "St. Michael the Archangel Orthodox Mission, Pakistan",
            "Sargodha", "Mission Parish",
            [ROCOR_PAKISTAN_CURRENT, ROCOR_PAKISTAN_SYNOD,
             ROCOR_PAKISTAN_DIRECTORY],
            "Saint Michael the Archangel",
            ["P.O. Box 140 G.P.O.", "Sargodha, Punjab, Pakistan"],
            ROCOR_PAKISTAN_SITE, **ROCOR_CONTACT,
        ),
        body(
            "pk-rocor-faisalabad-saint-john",
            "ru-australia-and-new-zealand-rocor", "PK",
            "Saint John of Shanghai and San Francisco Mission Station in "
            "Faisalabad",
            "St. John of Shanghai and San Francisco Mission Station",
            "Faisalabad", "Mission Station", [ROCOR_PAKISTAN_CURRENT],
            "Saint John of Shanghai and San Francisco", **ROCOR_CONTACT,
        ),
        body(
            "pk-rocor-sargodha-saint-innocent",
            "ru-australia-and-new-zealand-rocor", "PK",
            "Saint Innocent of Moscow Mission Station in Sargodha",
            "St. Innocent of Moscow Mission Station", "Sargodha",
            "Mission Station", [ROCOR_PAKISTAN_CURRENT],
            "Saint Innocent of Moscow", **ROCOR_CONTACT,
        ),
        body(
            "pk-rocor-fatehpur-saint-nicholas-japan",
            "ru-australia-and-new-zealand-rocor", "PK",
            "Saint Nicholas of Japan Mission Station in Fatehpur",
            "St. Nicholas of Japan Mission Station", "Fatehpur",
            "Mission Station", [ROCOR_PAKISTAN_CURRENT],
            "Saint Nicholas of Japan", **ROCOR_CONTACT,
        ),
    ],
}

ALL_ROWS = [row for rows in ROWS.values() for row in rows]
ENGLISH_NAMES = {row["id"]: row["name"] for row in ALL_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ALL_ROWS}

EXPECTED = {
    "ep-singapore": 1,
    "russia": 12,
    "ru-australia-and-new-zealand-rocor": 4,
}
EXPECTED_SUMMARY = {
    "by_country": {"LK": 7, "PK": 10},
    "by_parent": {
        "ep-singapore": 1,
        "lk-ru-mission": 6,
        "ru-australia-and-new-zealand-rocor": 4,
        "russia": 6,
    },
    "total": 17,
    "contact_bodies": 5,
    "email_bodies": 5,
    "phone_bodies": 4,
    "public_email_values": 9,
    "public_phone_values": 4,
    "body_owned_sites": 2,
    "address_bodies": 3,
}
ALLOWED_RANKS = {
    "Church", "Embassy Church", "Mission", "Mission Parish",
    "Mission Station", "Orthodox Community", "Parish",
    "Worship Community",
}
FORBIDDEN = (
    "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd",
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
    row = {key: value for key, value in source.items()
           if value not in (None, "", [])}
    row_id = row.get("id")
    if row.get("checked") != CHECKED:
        raise ValueError("%s has the wrong checked date" % row_id)
    if not row_id or not re.fullmatch(r"[a-z0-9-]+", row_id):
        raise ValueError("%s is not a stable ASCII id" % row_id)
    if row.get("country") not in COUNTRIES:
        raise ValueError("%s has an unexpected country" % row_id)
    if row.get("kind") != "parish" or row.get("rank") not in ALLOWED_RANKS:
        raise ValueError("%s has an unsupported type" % row_id)
    if not row.get("name") or not row.get("local") or not row.get("seat"):
        raise ValueError("%s lacks reader-facing identity" % row_id)
    row["sources"] = bounded_https(row.get("sources"), row_id)
    row["cite"] = list(row["sources"])
    if row.get("site") and not str(row["site"]).startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % row_id)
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
        branch_seen = {parent}
        countries = set()
        for source in source_rows:
            row = clean(source)
            row_id = row["id"]
            if row_id in seen:
                raise ValueError("duplicate row id: %s" % row_id)
            if row.get("parent") not in branch_seen:
                raise ValueError("%s hangs off unknown parent %r" %
                                 (row_id, row.get("parent")))
            seen.add(row_id)
            branch_seen.add(row_id)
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
        print("directory South Asia neighbors: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("South Asia neighbors: 17 current bodies in Pakistan and Sri Lanka; "
          "4 neighboring countries audited without an exact current body")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
