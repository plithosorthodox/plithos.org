#!/usr/bin/env python3
"""Current canonical bodies in the Guinea archdiocesan territory.

Current direct church reporting establishes three worship bodies in Sierra
Leone and a hosted Orthodox worship site in Conakry. Other countries remain
territorial scope or visiting services.

    python tools/directory_guinea_archdiocese_territory.py --check
    python tools/directory_guinea_archdiocese_territory.py --check --check-live
    python tools/directory_guinea_archdiocese_territory.py --dump
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path


CHECKED = "2026-11-28"
CONAKRY_CHECKED = "2026-12-16"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "guinea_archdiocese_territory.json"
)
COUNTRIES = {"CV", "GM", "GN", "GW", "LR", "SL", "SN"}

AX_GUINEA = (
    "https://www.patriarchateofalexandria.com/archdioceses/"
    "holy-archdiocese-of-guinea/?lang=en"
)
SIERRA_CURRENT = (
    "https://orthodoxmission.org.gr/2024/04/our-mission-in-sierra-leone/"
)
P4K_MISSION = "https://www.paradise4kids.org/reverend-themis-orthodox-mission"
P4K_ABOUT = "https://www.paradise4kids.org/about-us"
P4K_CONTACT = "https://www.paradise4kids.org/contact"
CONAKRY_WORSHIP = (
    "https://exarchate-africa.ru/novosti/soversheny-bogosluzheniya-v-stenah-"
    "russkih-domov-czentra-narodnoj-diplomatii-v-mozambike-i-gvinee/"
)
CONAKRY_VISIT = (
    "https://exarchate-africa.ru/novosti/v-gvinee-otkrylas-fotovystavka-mir-"
    "russkogo-pravoslaviya-i-proshla-prezentacziya-pravoslavnogo-izdaniya-"
    "evangeliya-na-franczuzskom/"
)


def row(row_id, rank, name, local, seat, address, dedication):
    return {
        "id": row_id,
        "parent": "ax-guinea",
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "SL",
        "dedication": dedication,
        "address": address,
        "emails": ["p4k.global@gmail.com", "grathinon@patalex.gr"],
        "phones": ["+61 411 739 379", "+30 210 8828610"],
        "checked": CHECKED,
        "contact_checked": CHECKED,
        "sources": [SIERRA_CURRENT, P4K_MISSION, P4K_ABOUT],
        "contact_sources": [P4K_CONTACT, AX_GUINEA],
    }


ROWS = {
    "ax-guinea": [
        row(
            "sl-ax-freetown-saint-eleftherios-cathedral",
            "Cathedral",
            "Saint Eleftherios Cathedral in Freetown",
            "St. Eleftherios Cathedral",
            "Freetown",
            ["Central Freetown, Sierra Leone"],
            "Saint Eleftherios",
        ),
        row(
            "sl-ax-freetown-saints-constantine-helen",
            "Church",
            "Church of Saints Constantine and Helen in Tower Hill",
            "Church of Saints Constantine and Helen",
            "Tower Hill, Freetown",
            ["Tower Hill", "Freetown, Sierra Leone"],
            "Saints Constantine and Helen",
        ),
        row(
            "sl-ax-kroo-bay-annunciation-worship-site",
            "Recurring Worship Site",
            "Annunciation of the Theotokos Worship Site at Kroo Bay",
            "Holy Annunciation Orthodox Christian School Worship Site",
            "Kroo Bay, Freetown",
            ["Kroo Bay", "Freetown, Sierra Leone"],
            "The Annunciation of the Theotokos",
        ),
    ],
    "ru-north-africa": [
        {
            "id": "gn-ru-conakry-russian-house",
            "parent": "ru-north-africa",
            "kind": "parish",
            "rank": "Recurring Worship Site",
            "name": "Orthodox Worship at the Russian House in Conakry",
            "local": "Maison russe de Conakry (offices orthodoxes)",
            "seat": "Conakry",
            "country": "GN",
            "address": [
                "Maison russe du Centre de diplomatie publique",
                "Conakry, Guinea",
            ],
            "checked": CONAKRY_CHECKED,
            "sources": [CONAKRY_WORSHIP, CONAKRY_VISIT],
        },
    ],
}

ALL_ROWS = [item for rows in ROWS.values() for item in rows]
ENGLISH_NAMES = {item["id"]: item["name"] for item in ALL_ROWS}
ENGLISH_SEATS = {item["seat"]: item["seat"] for item in ALL_ROWS}
EXPECTED = {"ax-guinea": 3, "ru-north-africa": 1}
EXPECTED_SUMMARY = {
    "by_country": {"GN": 1, "SL": 3},
    "by_parent": {"ax-guinea": 3, "ru-north-africa": 1},
    "total": 4,
    "contact_bodies": 3,
    "email_bodies": 3,
    "phone_bodies": 3,
    "public_email_values": 6,
    "public_phone_values": 6,
    "body_owned_sites": 0,
    "address_bodies": 4,
}
ALLOWED_RANKS = {"Cathedral", "Church", "Recurring Worship Site"}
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
    item = {key: value for key, value in source.items()
            if value not in (None, "", [])}
    row_id = item.get("id")
    is_conakry_host = row_id == "gn-ru-conakry-russian-house"
    if item.get("checked") != (CONAKRY_CHECKED if is_conakry_host else CHECKED):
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
    if not is_conakry_host and not item.get("dedication"):
        raise ValueError("%s lacks dedication" % row_id)
    item["sources"] = bounded_https(item.get("sources"), row_id)
    item["cite"] = list(item["sources"])
    required_lists = ("address",) if is_conakry_host else ("address", "emails", "phones")
    for key in required_lists:
        if (not isinstance(item.get(key), list) or
                not item[key] or
                not all(isinstance(value, str) and value.strip()
                        for value in item[key])):
            raise ValueError("%s has invalid %s" % (row_id, key))
    if is_conakry_host:
        if any(item.get(field) for field in ("site", "emails", "phones", "contact_sources")):
            raise ValueError("%s has a hosted venue contact without church evidence" % row_id)
    else:
        if item.get("contact_checked") != CHECKED:
            raise ValueError("%s lacks a current contact check" % row_id)
        item["contact_sources"] = bounded_https(
            item.get("contact_sources"), "%s contact" % row_id)
    rendered = json.dumps(item, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("%s carries forbidden punctuation" % row_id)
    return item


def summary(rows):
    return {
        "by_country": dict(sorted(Counter(item["country"] for item in rows).items())),
        "by_parent": dict(sorted(Counter(item["parent"] for item in rows).items())),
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


def public_state(parent):
    root_ids = set()
    root = json.loads((ROOT / "data" / "directory.v1.json").read_text(
        encoding="utf-8"))
    root_ids.update(item["id"] for item in root.get("rows", []))
    if parent not in root_ids:
        raise ValueError("unknown parent id: %s" % parent)
    other_ids = set(root_ids)
    published = {}
    for path in (ROOT / "data" / "directory").glob("*.json"):
        payload = json.loads(path.read_text(encoding="utf-8"))
        rows = payload.get("rows", [])
        if path.name == parent + ".v1.json":
            published = {item["id"]: item for item in rows}
        else:
            other_ids.update(item["id"] for item in rows)
    return other_ids, published


def build():
    payloads = {}
    seen = set(ROWS)
    all_rows = []
    for parent, source_rows in ROWS.items():
        rows = []
        countries = set()
        existing, published = public_state(parent)
        for source in source_rows:
            item = clean(source)
            row_id = item["id"]
            if row_id in seen or row_id in existing:
                raise ValueError("duplicate row id: %s" % row_id)
            if row_id in published and published[row_id] != item:
                raise ValueError("%s conflicts with its published row" % row_id)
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
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("checked") != CONAKRY_CHECKED or
            set(ledger.get("countries") or []) != COUNTRIES):
        raise ValueError("candidate ledger header is stale")
    if ledger.get("published_summary") != EXPECTED_SUMMARY:
        raise ValueError("candidate ledger summary is out of sync")
    candidates = ledger.get("candidates") or []
    audits = ledger.get("official_jurisdiction_audit") or []
    if len(candidates) != 5:
        raise ValueError("candidate ledger hold count is stale")
    if len(audits) != 4:
        raise ValueError("jurisdiction audit count is stale")
    candidate_ids = [item.get("candidate_id") for item in candidates]
    if (len(candidate_ids) != len(set(candidate_ids)) or
            not all(re.fullmatch(r"[a-z0-9-]+", value or "")
                    for value in candidate_ids)):
        raise ValueError("candidate ledger ids are invalid or duplicated")
    for entry in candidates + audits:
        if not entry.get("reason") and not entry.get("result"):
            raise ValueError("ledger entry lacks a reason or result")
        bounded_https(entry.get("sources"),
                      entry.get("candidate_id") or entry.get("jurisdiction"))
    rendered_ledger = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered_ledger for mark in FORBIDDEN):
        raise ValueError("candidate ledger carries forbidden punctuation")
    return payloads


def fetch_text(url):
    request = urllib.request.Request(
        url, headers={"User-Agent": "Plithos directory verification/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", "replace")


def check_live():
    probes = {
        AX_GUINEA: "Sierra Leone",
        SIERRA_CURRENT: "St. Eleftherios Cathedral",
        P4K_ABOUT: "4 churches",
        P4K_CONTACT: "p4k.global@gmail.com",
        "https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/":
            "There are currently 63 parishes",
        "https://exarchate-africa.ru/en/news/on-the-second-sunday-of-easter-"
        "metropolitan-constantine-celebrates-the-divine-liturgy-in-senegal-"
        "for-the-first-time/": "Russian Embassy in Dakar",
        CONAKRY_WORSHIP: "появилось место для молитвенного общения",
    }
    for url, marker in probes.items():
        try:
            text = fetch_text(url)
        except (OSError, urllib.error.URLError) as exc:
            raise ValueError("live source failed: %s (%s)" % (url, exc))
        if marker not in text:
            raise ValueError("%s lacks live marker %r" % (url, marker))
    return len(probes)


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        live = check_live() if args.check_live else 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Guinea territory: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("Guinea archdiocesan territory: 3 current bodies in Sierra Leone "
          "and 1 hosted worship site in Guinea; "
          "Cape Verde, Gambia, Guinea-Bissau, Liberia, and Senegal "
          "audited without an exact current named body")
    if args.check_live:
        print("Guinea territory live checks passed: %d current sources" % live)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
