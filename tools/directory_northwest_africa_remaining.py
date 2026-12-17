#!/usr/bin/env python3
"""Current canonical bodies in Morocco and the western Maghreb.

Current sources name three churches and two hosted sites in Morocco and
embassy chapels in Algeria and Mauritania. Western Sahara remains in the
candidate ledger.

    python tools/directory_northwest_africa_remaining.py --check
    python tools/directory_northwest_africa_remaining.py --check --check-live
    python tools/directory_northwest_africa_remaining.py --dump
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
    "northwest_africa_remaining.json"
)
COUNTRIES = {"DZ", "EH", "MA", "MR"}

RU_ROSTER = (
    "https://exarchate-africa.ru/en/dioceses_cat/"
    "diocese-of-north-africa/"
)
RU_COMMUNITY = (
    "https://exarchate-africa.ru/en/news/"
    "the-rector-and-parishioners-of-russian-orthodox-church-communities-"
    "in-morocco-took-part-in-the-20th-national-conference-of-compatriots/"
)
ORTHODOX_MA = "https://orthodox.ma/"
ROCOR_DORMITION = "https://directory.synod.com/listing/224/holy-dormition-church/"
AX_CARTHAGE = (
    "https://www.patriarchateofalexandria.com/archdioceses/"
    "holy-archdiocese-of-carthage/?lang=en"
)
AX_MAURITANIA = (
    "https://www.patriarchateofalexandria.com/"
    "resurrection-of-orthodoxy-in-the-islamic-republic-of-mauritania/"
    "?lang=en"
)
RU_MAURITANIA_CHAPEL = (
    "https://exarchate-africa.ru/novosti/"
    "osvyashhena-chasovnya-na-territorii-posolstva-rossii-v-mavritanii/"
)
RU_MAURITANIA_LITURGY = (
    "https://exarchate-africa.ru/fr/actualite/"
    "liturgie-divine-celebree-dans-la-capitale-de-la-mauritanie/"
)
RU_MAURITANIA_ADDRESS = (
    "https://www.kdmid.ru/docs/mauritania/russian-consular-offices/"
)


def row(row_id, parent, rank, name, local, seat, address, sources,
        emails, phones, contact_sources, site=None):
    return {
        "id": row_id,
        "parent": parent,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "MA",
        "address": address,
        "emails": emails,
        "phones": phones,
        "site": site,
        "checked": CHECKED,
        "contact_checked": CHECKED,
        "sources": sources,
        "contact_sources": contact_sources,
    }


ROWS = {
    "ax-carthage": [
        row(
            "ma-ax-casablanca-annunciation",
            "ax-carthage",
            "Church",
            "Church of the Annunciation of the Theotokos in Casablanca",
            "Ιερός Ναός Ευαγγελισμού της Θεοτόκου της Καζαμπλάνκας",
            "Casablanca",
            ["Rue Hatim Assam", "Casablanca, Morocco"],
            [AX_CARTHAGE, ORTHODOX_MA],
            ["melkal70@gmail.com"],
            ["+212 661 087 582"],
            [AX_CARTHAGE, ORTHODOX_MA],
            site="https://www.facebook.com/eglise.grecque.casa",
        ),
    ],
    "ru-north-africa": [
        row(
            "ma-ru-rabat-resurrection",
            "ru-north-africa",
            "Church",
            "Church of the Resurrection of Christ in Rabat",
            "Храм Воскресения Христова в Рабате",
            "Rabat",
            ["Eglise russe", "Place Bab Tamesna", "10050 Rabat, Morocco"],
            [RU_ROSTER, ORTHODOX_MA, RU_COMMUNITY],
            ["rabat@orthodox.ma"],
            ["+212 808 584 295"],
            [RU_ROSTER, ORTHODOX_MA],
            site=ORTHODOX_MA,
        ),
        row(
            "ma-ru-casablanca-dormition",
            "ru-north-africa",
            "Church",
            "Church of the Dormition of the Most Holy Theotokos in Casablanca",
            "Храм Успения Пресвятой Богородицы в Касабланке",
            "Casablanca",
            ["Eglise russe", "13 Rue de Blida", "20000 Casablanca, Morocco"],
            [RU_ROSTER, ORTHODOX_MA, ROCOR_DORMITION],
            ["casa@orthodox.ma", "rabat@orthodox.ma"],
            ["+212 618 184 545"],
            [RU_ROSTER, ORTHODOX_MA, ROCOR_DORMITION],
            site=ORTHODOX_MA,
        ),
    ],
}

OUTREACH_CHECKED = "2026-12-16"
OUTREACH = [{'id': 'ma-ru-agadir-sainte-anne-worship-site',
  'parent': 'ma-ru-rabat-resurrection',
  'country': 'MA',
  'kind': 'parish',
  'rank': 'Recurring Worship Site',
  'name': 'Russian Orthodox Worship Site in Agadir',
  'local': 'Православные богослужения в Агадире',
  'seat': 'Agadir',
  'address': ['Sainte-Anne Church', '115 Rue de Marrakech', 'Agadir, Morocco'],
  'sources': ['https://t.me/orthodoxma/1562?embed=1',
              'https://exarchate-africa.ru/novosti/pashalnye-bogosluzheniya-soversheny-v-marrakeshe-i-agadire-korolevstvo-marokko/',
              'https://dioceserabat.org/les-paroisses/'],
  'checked': '2026-12-16'},
 {'id': 'ma-ru-marrakech-saints-martyrs-worship-site',
  'parent': 'ma-ru-rabat-resurrection',
  'country': 'MA',
  'kind': 'parish',
  'rank': 'Recurring Worship Site',
  'name': 'Russian Orthodox Worship Site in Marrakech',
  'local': 'Православные богослужения в Марракеше',
  'seat': 'Marrakech',
  'address': ['Saints Martyrs Church premises', 'Rue El Imam Ali, Guéliz', '40020 Marrakech, Morocco'],
  'sources': ['https://t.me/orthodoxma/1562?embed=1',
              'https://exarchate-africa.ru/novosti/pashalnye-bogosluzheniya-soversheny-v-marrakeshe-i-agadire-korolevstvo-marokko/',
              'https://dioceserabat.org/les-paroisses/'],
  'checked': '2026-12-16'}]
ROWS["ru-north-africa"].extend(OUTREACH)
for _item in ROWS["ru-north-africa"]:
    if _item["id"] == "ma-ru-casablanca-dormition":
        _item["site"] = "https://www.facebook.com/eglise.russe.casa"

ROWS["ax-carthage"].append({'id': 'dz-ax-algiers-holy-trinity-embassy-chapel',
 'parent': 'ax-carthage',
 'country': 'DZ',
 'kind': 'parish',
 'rank': 'Chapel',
 'name': 'Holy Trinity Chapel at the Greek Embassy in Algiers',
 'local': 'Ιερό Παρεκκλήσιο της Αγίας Τριάδος στην Ελληνική Πρεσβεία στο Αλγέρι',
 'seat': 'Algiers',
 'address': ['Greek Embassy, 60 Boulevard Colonel Bougara', '16030 El Biar, Algiers, Algeria'],
 'sources': ['https://www.romfea.gr/patriarxeia-ts/patriarxeio-alexandreias/74371-o-karthagenis-meletios-se-algeria-kai-maroko',
             'https://www.patriarchateofalexandria.com/archdioceses/iera-mitropoli-karthagenis/',
             'https://www.mfa.gr/en/missions/algeria/'],
 'checked': '2026-12-16'})

ROWS["ru-north-africa"].append({
    "id": "mr-ru-nouakchott-embassy-chapel",
    "parent": "ru-north-africa",
    "country": "MR",
    "kind": "parish",
    "rank": "Chapel",
    "name": "Russian Orthodox Chapel at the Russian Embassy in Nouakchott",
    "local": "Часовня при посольстве России в Нуакшоте",
    "seat": "Nouakchott",
    "address": ["Russian Embassy, Rue Mamadou Konate", "Nouakchott, Mauritania"],
    "sources": [RU_MAURITANIA_CHAPEL, RU_MAURITANIA_LITURGY, RU_MAURITANIA_ADDRESS],
    "checked": OUTREACH_CHECKED,
})

ALL_ROWS = [item for rows in ROWS.values() for item in rows]
ENGLISH_NAMES = {item["id"]: item["name"] for item in ALL_ROWS}
ENGLISH_SEATS = {item["seat"]: item["seat"] for item in ALL_ROWS}
EXPECTED = {"ax-carthage": 2, "ru-north-africa": 5}
EXPECTED_SUMMARY = {'by_country': {'MA': 5, 'DZ': 1, 'MR': 1},
 'by_parent': {'ax-carthage': 2, 'ma-ru-rabat-resurrection': 2, 'ru-north-africa': 3},
 'by_rank': {'Church': 3, 'Recurring Worship Site': 2, 'Chapel': 2},
 'total': 7,
 'contact_bodies': 3,
 'email_bodies': 3,
 'phone_bodies': 3,
 'public_email_values': 4,
 'public_phone_values': 3,
 'body_owned_sites': 3,
 'address_bodies': 7}
FORBIDDEN = ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")
LIVE_SOURCES = [RU_ROSTER, RU_COMMUNITY, ORTHODOX_MA,
                ROCOR_DORMITION, AX_CARTHAGE, AX_MAURITANIA,
                RU_MAURITANIA_CHAPEL, RU_MAURITANIA_LITURGY,
                RU_MAURITANIA_ADDRESS]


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
    if not row_id or not re.fullmatch(r"[a-z0-9-]+", row_id):
        raise ValueError("%s is not a stable ASCII id" % row_id)
    if item.get("country") not in COUNTRIES:
        raise ValueError("%s has an unexpected country" % row_id)
    is_outreach = item.get("parent") == "ma-ru-rabat-resurrection"
    is_embassy_chapel = row_id in {
        "dz-ax-algiers-holy-trinity-embassy-chapel",
        "mr-ru-nouakchott-embassy-chapel",
    }
    expected_rank = "Chapel" if is_embassy_chapel else ("Recurring Worship Site" if is_outreach else "Church")
    listed_contact = not (is_outreach or is_embassy_chapel)
    expected_check = CHECKED if listed_contact else OUTREACH_CHECKED
    if item.get("kind") != "parish" or item.get("rank") != expected_rank:
        raise ValueError("%s has an unsupported type" % row_id)
    if item.get("checked") != expected_check:
        raise ValueError("%s has the wrong checked date" % row_id)
    for key in ("name", "local", "seat"):
        if not item.get(key):
            raise ValueError("%s lacks %s" % (row_id, key))
    item["sources"] = bounded_https(item.get("sources"), row_id)
    item["cite"] = list(item["sources"])
    required_fields = ("address", "emails", "phones") if listed_contact else ("address",)
    for key in required_fields:
        if not isinstance(item.get(key), list) or not item[key] or not all(
                isinstance(value, str) and value.strip()
                for value in item[key]):
            raise ValueError("%s has invalid %s" % (row_id, key))
    if listed_contact:
        if item.get("contact_checked") != CHECKED:
            raise ValueError("%s lacks a current contact check" % row_id)
        item["contact_sources"] = bounded_https(
            item.get("contact_sources"), "%s contact" % row_id)
        if not str(item.get("site", "")).startswith("https://"):
            raise ValueError("%s lacks a secure body site" % row_id)
    rendered = json.dumps(item, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("%s carries forbidden punctuation" % row_id)
    return item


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
            item = clean(source)
            row_id = item["id"]
            if row_id in seen:
                raise ValueError("duplicate row id: %s" % row_id)
            allowed_parents = {parent}
            if parent == "ru-north-africa" and "ma-ru-rabat-resurrection" in seen:
                allowed_parents.add("ma-ru-rabat-resurrection")
            if item.get("parent") not in allowed_parents:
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
        print("directory northwest Africa: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("Northwest Africa: five locations in Morocco and one chapel each "
          "in Algeria and Mauritania")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
