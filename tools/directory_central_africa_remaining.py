#!/usr/bin/env python3
"""Current exact bodies in the remaining Cameroon archdiocesan territory.

Cameroon itself is already published by ``directory_cameroon``. Current
official records establish one exact body in the Central African Republic
and two in Equatorial Guinea. Chad and Sao Tome and Principe were audited,
but exact publishable bodies were not established there.

    python tools/directory_central_africa_remaining.py --check
    python tools/directory_central_africa_remaining.py --check --check-live
    python tools/directory_central_africa_remaining.py --dump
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
    "central_africa_remaining.json"
)
COUNTRIES = {"CF", "GQ"}

RU_NORTH = (
    "https://exarchate-africa.ru/en/dioceses_cat/"
    "diocese-of-north-africa/"
)
RU_CAR_CURRENT = (
    "https://exarchate-africa.ru/novosti/"
    "na-prihode-apostola-andreya-v-czar-sostoyalos-tainstvo-kreshheniya/"
)
RU_CHAD_CURRENT = (
    "https://exarchate-africa.ru/en/news/"
    "180-residents-of-cameroon-and-chad-received-the-sacrament-of-baptism/"
)
RU_SOUTH = (
    "https://exarchate-africa.ru/en/dioceses_cat/"
    "south-african-diocese/"
)
RU_GQ_CURRENT = (
    "https://exarchate-africa.ru/fotoalbomy/"
    "ierej-georgij-maksimov-sovershil-poezdku-v-ekvatorialnuyu-gvineyu-2/"
)
RU_CONTACT = "https://exarchate-africa.ru/en/our-contacts/"
RU_CONTACT_PT = "https://exarchate-africa.ru/pt/contatos/"
AX_CAMEROON = (
    "https://www.patriarchateofalexandria.com/archdioceses/"
    "holy-archdiocese-of-cameroon/?lang=en"
)
AX_CHAD_OLD = (
    "https://www.patriarchateofalexandria.com/"
    "details-regarding-the-orthodox-mission-in-the-cameroon/"
    "?lang=en&print=print"
)


def row(row_id, parent, country, rank, name, local, seat, sources,
        emails, phones=None, contact_sources=None):
    return {
        "id": row_id,
        "parent": parent,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": country,
        "address": [seat],
        "emails": emails,
        "phones": phones or [],
        "checked": CHECKED,
        "contact_checked": CHECKED,
        "sources": sources,
        "contact_sources": contact_sources or sources,
    }


ROWS = {
    "ru-north-africa": [
        row(
            "cf-ru-bimbo-apostle-andrew",
            "ru-north-africa",
            "CF",
            "Parish",
            "Parish of the Apostle Andrew in Bimbo",
            "Приход апостола Андрея в Бимбо",
            "Bimbo",
            [RU_NORTH, RU_CAR_CURRENT],
            ["voyemawaregissaintclaire@gmail.com"],
            contact_sources=[RU_NORTH],
        ),
    ],
    "ru-south-africa": [
        row(
            "gq-ru-malabo-protection-theotokos",
            "ru-south-africa",
            "GQ",
            "Parish",
            "Protection of the Most Holy Theotokos Parish in Malabo",
            "Покровский приход в Малабо",
            "Malabo",
            [RU_GQ_CURRENT, RU_SOUTH],
            [
                "afr.exarchate@mpatriarchia.ru",
                "exarchate.mp@yandex.ru",
                "exarchate-site@yandex.ru",
            ],
            ["+7 495 980 54 20"],
            [RU_CONTACT, RU_CONTACT_PT],
        ),
        row(
            "gq-ru-bata-sergius-radonezh",
            "ru-south-africa",
            "GQ",
            "Community",
            "Community of Saint Sergius of Radonezh in Bata",
            "Община преподобного Сергия Радонежского в Бате",
            "Bata",
            [RU_GQ_CURRENT, RU_SOUTH],
            [
                "afr.exarchate@mpatriarchia.ru",
                "exarchate.mp@yandex.ru",
                "exarchate-site@yandex.ru",
            ],
            ["+7 495 980 54 20"],
            [RU_CONTACT, RU_CONTACT_PT],
        ),
    ],
}

ALL_ROWS = [item for rows in ROWS.values() for item in rows]
ENGLISH_NAMES = {item["id"]: item["name"] for item in ALL_ROWS}
ENGLISH_SEATS = {item["seat"]: item["seat"] for item in ALL_ROWS}
EXPECTED = {"ru-north-africa": 1, "ru-south-africa": 2}
EXPECTED_SUMMARY = {
    "by_country": {"CF": 1, "GQ": 2},
    "by_parent": {"ru-north-africa": 1, "ru-south-africa": 2},
    "by_rank": {"Community": 1, "Parish": 2},
    "total": 3,
    "contact_bodies": 3,
    "email_bodies": 3,
    "phone_bodies": 2,
    "public_email_values": 7,
    "public_phone_values": 2,
    "body_owned_sites": 0,
    "address_bodies": 3,
}
ALLOWED_RANKS = {"Community", "Parish"}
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
    if emails or phones:
        if item.get("contact_checked") != CHECKED:
            raise ValueError("%s lacks a current contact check" % row_id)
        item["contact_sources"] = bounded_https(
            item.get("contact_sources"), "%s contact" % row_id)
    if item.get("site"):
        raise ValueError("%s incorrectly treats a higher-level source as a body site" % row_id)
    rendered = json.dumps(item, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("%s carries forbidden punctuation" % row_id)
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


def check_ledger():
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("checked") != CHECKED or
            ledger.get("countries") != ["CF", "CM", "GQ", "ST", "TD"]):
        raise ValueError("candidate ledger header is stale")
    if ledger.get("published_summary") != EXPECTED_SUMMARY:
        raise ValueError("candidate ledger summary is out of sync")
    if ledger.get("zero_exact_body_countries") != ["ST", "TD"]:
        raise ValueError("zero-body audit is out of sync")
    candidates = ledger.get("candidates") or []
    audits = ledger.get("official_jurisdiction_audit") or []
    if len(candidates) != 8 or len(audits) != 5:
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


LIVE_CHECKS = {
    RU_NORTH: "voyemawaregissaintclaire@gmail.com",
    RU_CAR_CURRENT: "приходе апостола Андрея",
    RU_CHAD_CURRENT: "city of Guén",
    RU_SOUTH: "Republic of Equatorial Guinea",
    RU_GQ_CURRENT: "Покровском приходе в Малабо",
    RU_CONTACT: "afr.exarchate@mpatriarchia.ru",
    RU_CONTACT_PT: "+7 495 980 54 20",
    AX_CAMEROON: "St Thomas and Principe",
    AX_CHAD_OLD: "St Efstratios",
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
        print("directory remaining central Africa: %s" % exc,
              file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("Remaining central Africa: 3 current exact bodies in the Central "
          "African Republic and Equatorial Guinea; Chad and Sao Tome and "
          "Principe audited without an exact publishable body")
    if args.check_live:
        print("Central Africa live checks passed: %d current sources" % live)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
