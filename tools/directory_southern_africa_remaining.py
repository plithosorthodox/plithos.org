#!/usr/bin/env python3
"""Current exact bodies in Angola, Gabon, and Mozambique.

Current official diocesan and parish records establish one named body in
Angola, one in Gabon, and six in Mozambique. Older, aggregate-only, and
unnamed bodies remain in the companion evidence ledger.

    python tools/directory_southern_africa_remaining.py --check
    python tools/directory_southern_africa_remaining.py --dump
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


CHECKED = "2026-11-28"
FOLLOWUP_CHECKED = "2026-12-16"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "southern_africa_remaining.json"
)
COUNTRIES = {"AO", "GA", "MZ"}

RU_SOUTH = (
    "https://exarchate-africa.ru/en/dioceses_cat/"
    "south-african-diocese/"
)
ANGOLA_CURRENT = (
    "https://exarchate-africa.ru/en/news/"
    "the-patriarchal-exarch-of-africa-met-with-the-minister-of-culture-"
    "of-angola/"
)
GABON_CURRENT = "https://mospat.ru/fr/news/94294/"
GABON_ROSTER = "https://exarchate-africa.ru/dioceses_cat/yuzhno-afrikanskaya-eparhiya/"
GABON_ADMIN_AREAS = "https://interieur.gouv.ga/decoupage-administratif/"
MZ_MAPUTO = (
    "https://exarchate-africa.ru/en/news/"
    "patriarchal-exarch-of-africa-concludes-his-visit-to-the-republic-"
    "of-malawi/"
)
MZ_CATHERINE = (
    "https://exarchate-africa.ru/novosti/"
    "prazdnik-vozdvizheniya-kresta-gospodnya-otmetili-na-prihode-"
    "velikomucheniczy-ekateriny-v-mozambike/"
)
MZ_ZAMBEZIA = (
    "https://exarchate-africa.ru/novosti/"
    "v-mozambike-krestilis-shest-mestnyh-zhitelej/"
)
MZ_NICHOLAS = (
    "https://exarchate-africa.ru/novosti/"
    "na-nikolskom-prihode-na-severe-mozambika-krestilis-22-mestnyh-"
    "zhitelya/"
)
MZ_NIASSA = (
    "https://exarchate-africa.ru/novosti/"
    "v-nedelyu-2-yu-po-pyatidesyatnicze-na-severe-mozambika-kreshheny-"
    "38-chelovek/"
)
MZ_THOMAS = (
    "https://exarchate-africa.ru/novosti/"
    "v-mozambike-kreshheny-eshhe-26-chelovek/"
)
MZ_MARY = (
    "https://exarchate-africa.ru/novosti/"
    "45-chelovek-kreshheny-v-s-chilema-v-mozambike/"
)


def row(row_id, rank, name, local, seat, country, sources, email):
    return {
        "id": row_id,
        "parent": "ru-south-africa",
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": country,
        "address": [seat],
        "emails": [email],
        "checked": CHECKED,
        "contact_checked": CHECKED,
        "sources": sources,
        "contact_sources": [RU_SOUTH],
    }


ROWS = {
    "ru-south-africa": [
        row(
            "ao-ru-luanda-blessed-augustine",
            "Parish",
            "Parish of Blessed Augustine in Luanda",
            "Приход блаженного Августина в Луанде",
            "Luanda",
            "AO",
            [RU_SOUTH, ANGOLA_CURRENT],
            "seraphimcristiano6@gmail.com",
        ),
        dict(row(
            "ga-ru-ntoum-theotokos-sign",
            "Parish",
            "Parish of the Icon of the Most Holy Theotokos The Sign in Ntoum",
            "Paroisse Notre-Dame-du-Signe à Ntoum",
            "Ntoum",
            "GA",
            [GABON_CURRENT, GABON_ROSTER, GABON_ADMIN_AREAS],
            "ebelebeleathanase@gmail.com",
        ), address=["Ntoum, Komo-Mondah, Estuaire, Gabon"], checked=FOLLOWUP_CHECKED,
            contact_sources=[GABON_ROSTER], contact_checked=FOLLOWUP_CHECKED),
        row(
            "mz-ru-maputo-life-giving-trinity",
            "Parish",
            "Parish of the Life-Giving Trinity in Maputo",
            "Приход Живоначальной Троицы в Мапуту",
            "Maputo",
            "MZ",
            [RU_SOUTH, MZ_MAPUTO],
            "vascositoe54@gmail.com",
        ),
        row(
            "mz-ru-makolokoto-catherine",
            "Parish",
            "Parish of the Great Martyr Catherine in Makolokoto",
            "Приход великомученицы Екатерины в Маколокото",
            "Makolokoto, Zambezia Province",
            "MZ",
            [MZ_CATHERINE, MZ_ZAMBEZIA],
            "vascositoe54@gmail.com",
        ),
        row(
            "mz-ru-mulikela-nicholas",
            "Church Under Construction",
            "Parish of Saint Nicholas the Wonderworker in Mulikela",
            "Приход святителя Николая Чудотворца в Муликиле",
            "Mulikela, Zambezia Province",
            "MZ",
            [MZ_NICHOLAS, MZ_ZAMBEZIA],
            "vascositoe54@gmail.com",
        ),
        row(
            "mz-ru-niassa-nativity-john-baptist",
            "Parish",
            "Parish of the Nativity of Saint John the Baptist in Niassa Province",
            "Приход Рождества Иоанна Предтечи в провинции Ниасса",
            "Niassa Province",
            "MZ",
            [MZ_NIASSA],
            "vascositoe54@gmail.com",
        ),
        row(
            "mz-ru-muluma-thomas",
            "Parish",
            "Parish of the Apostle Thomas in Muluma",
            "Приход апостола Фомы в Мулуме",
            "Muluma, Niassa Province",
            "MZ",
            [MZ_THOMAS],
            "vascositoe54@gmail.com",
        ),
        row(
            "mz-ru-chilema-mary-egypt",
            "Parish",
            "Parish of Saint Mary of Egypt in Chilema",
            "Приход преподобной Марии Египетской в Чилеме",
            "Chilema, Niassa Province",
            "MZ",
            [MZ_MARY],
            "vascositoe54@gmail.com",
        ),
    ],
}

ALL_ROWS = [item for rows in ROWS.values() for item in rows]
ENGLISH_NAMES = {item["id"]: item["name"] for item in ALL_ROWS}
ENGLISH_SEATS = {item["seat"]: item["seat"] for item in ALL_ROWS}
EXPECTED = {"ru-south-africa": 8}
EXPECTED_SUMMARY = {
    "by_country": {"AO": 1, "GA": 1, "MZ": 6},
    "by_parent": {"ru-south-africa": 8},
    "total": 8,
    "contact_bodies": 8,
    "email_bodies": 8,
    "phone_bodies": 0,
    "public_email_values": 8,
    "public_phone_values": 0,
    "body_owned_sites": 0,
    "address_bodies": 8,
}
ALLOWED_RANKS = {"Church Under Construction", "Parish"}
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
    if item.get("checked") not in {CHECKED, FOLLOWUP_CHECKED}:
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
    if item.get("emails") or item.get("phones"):
        if item.get("contact_checked") != item.get("checked"):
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
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if ledger.get("checked") != FOLLOWUP_CHECKED:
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
        print("directory remaining southern Africa: %s" % exc,
              file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("Remaining southern Africa: 8 current bodies in Angola, Gabon, "
          "and Mozambique")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
