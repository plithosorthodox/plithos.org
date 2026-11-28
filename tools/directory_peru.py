#!/usr/bin/env python3
"""Validated current Eastern Orthodox directory fragments for Peru.

Only bodies supported by a competent current Church source are emitted.
Overlapping historical jurisdiction claims and unverified leads remain in the
companion candidate ledger.

    python tools/directory_peru.py --check
    python tools/directory_peru.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "peru.json"

ANTIOCH_PARISHES = "https://www.chileortodoxo.cl/parroquias.html"
ANTIOCH_BODY = "https://www.facebook.com/iglesia.ortodoxa.peru"

EP_BUENOS_AIRES = (
    "https://ec-patr.org/entities/iera-mitropoli-mpoyenos-aires/"
)

SERBIAN_DIOCESE = "https://www.iglesiaortodoxaserbiasca.org/diocesis"
SERBIAN_DIRECTORY = (
    "https://www.iglesiaortodoxaserbiasca.org/_files/ugd/"
    "e8757a_bcd3fd85dc81441196589a1b3065f8bd.pdf"
)

MOSCOW_ROSTER = "https://southamerica.cerkov.ru/xramy-eparxii/"
MOSCOW_BODY = "https://santamatrona.com/churches/stMatrona"

ROMANIAN_FORMATION = (
    "https://www.mitropolia.us/index.php/en/1970-sounds-of-faith-and-"
    "romanian-tradition-the-tour-of-the-psaltic-choir-saint-inochentie-"
    "of-probota-in-latin-america-mexico-peru-ecuador-2"
)
ROMANIAN_CONGRESS = (
    "https://mitropolia.us/index.php/en/2086-the-86th-congress-of-the-"
    "romanian-orthodox-archdiocese-of-the-united-states-of-america-"
    "convenes-in-philadelphia"
)


def body(row_id, parent, name, local, seat, rank, sources, address=None,
         site=None, emails=None, phones=None, kind="parish"):
    row = {
        "id": row_id,
        "parent": parent,
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "PE",
        "checked": CHECKED,
        "sources": sources,
    }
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
        row["contact_sources"] = sources
    return row


ANTIOCH_ROWS = [
    body(
        "pe-an-lima-holy-trinity", "an-santiago",
        "Holy Trinity Orthodox Church in Lima",
        "Iglesia Ortodoxa Santísima Trinidad", "Lima", "Church",
        [ANTIOCH_PARISHES, ANTIOCH_BODY],
        ["Avenida de la Marina 401, Pueblo Libre", "Lima, Peru"],
        site=ANTIOCH_BODY,
        emails=["iglesia_ortodoxa_santisima_trinidad@outlook.com"],
        phones=["+51 1 461 0606", "+56 9 8153 6236"],
    ),
]


SERBIAN_ROWS = [
    body(
        "pe-sr-lima-archangel-michael", "sr-buenos-aires",
        "Archangel Michael Orthodox Parish in Lima",
        "Parroquia Ortodoxa de San Miguel Arcángel", "Lima", "Parish",
        [SERBIAN_DIRECTORY, SERBIAN_DIOCESE],
        emails=["o.rafail@gmail.com"], phones=["+593 97 867 8022"],
    ),
    body(
        "pe-sr-cusco-holy-trinity", "sr-buenos-aires",
        "Holy Trinity Orthodox Parish in Cusco",
        "Parroquia Ortodoxa de la Santísima Trinidad", "Cusco", "Parish",
        [SERBIAN_DIRECTORY, SERBIAN_DIOCESE],
        ["Urbanización Túpac Amaru F-1-5, Vía Expresa San Sebastián",
         "Cusco, Peru"],
        emails=["o.rafail@gmail.com"],
        phones=["+51 933 196 232", "+593 97 867 8022"],
    ),
    body(
        "pe-sr-ayacucho-consoler-afflicted", "sr-buenos-aires",
        "Mother of God, Consoler of the Afflicted Orthodox Monastery in "
        "Ayacucho",
        "Monasterio Ortodoxo de la Madre de Dios, Consoladora de los "
        "Afligidos", "Ayacucho", "Monastery",
        [SERBIAN_DIRECTORY, SERBIAN_DIOCESE],
        ["Avenida Yanama km 0.009, Carmen Alto", "Ayacucho, Peru"],
        emails=["o.rafail@gmail.com"], phones=["+593 97 867 8022"],
        kind="monastery",
    ),
]


MOSCOW_ROWS = [
    body(
        "pe-ru-lima-matrona-moscow", "ru-argentina-and-south-america",
        "Saint Matrona of Moscow Parish in Lima",
        "Приход во имя святой блаженной Матроны Московской в Лиме",
        "Lima", "Parish", [MOSCOW_ROSTER, MOSCOW_BODY],
        site=MOSCOW_BODY, emails=["innokentiy.karpov@inbox.ru"],
        phones=["+51 980 970 347"],
    ),
]


ROMANIAN_ROWS = [
    body(
        "pe-ro-lima-parascheva", "romanian-americas",
        "Saint Parascheva Romanian Orthodox Church in Lima",
        "Biserica Ortodoxă Română Sfânta Parascheva", "Lima", "Parish",
        [ROMANIAN_FORMATION, ROMANIAN_CONGRESS],
    ),
]


ROWS = {
    "an-santiago": ANTIOCH_ROWS,
    "sr-buenos-aires": SERBIAN_ROWS,
    "ru-argentina-and-south-america": MOSCOW_ROWS,
    "romanian-americas": ROMANIAN_ROWS,
}
EXPECTED = {
    "an-santiago": 1,
    "sr-buenos-aires": 3,
    "ru-argentina-and-south-america": 1,
    "romanian-americas": 1,
}
EXPECTED_TOTAL = 6
ALLOWED_KINDS = {"parish", "monastery"}
ALLOWED_RANKS = {"Church", "Parish", "Monastery"}

ALL_SOURCE_ROWS = sum(ROWS.values(), [])
ENGLISH_NAMES = {row["id"]: row["name"] for row in ALL_SOURCE_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ALL_SOURCE_ROWS}


def clean(source):
    row = {key: value for key, value in source.items()
           if value not in (None, "", [])}
    row.setdefault("checked", CHECKED)
    sources = list(row.get("sources") or [])
    if not sources or len(sources) > 3:
        raise ValueError("%s must cite one to three sources" % row.get("id"))
    if not all(str(url).startswith("https://") for url in sources):
        raise ValueError("%s carries a non-HTTPS source" % row.get("id"))
    row["sources"] = sources
    row["cite"] = list(sources)
    if row.get("site") and not row["site"].startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % row.get("id"))

    emails = list(row.get("emails") or [])
    phones = list(row.get("phones") or [])
    if len(emails) != len(set(value.lower() for value in emails)):
        raise ValueError("%s carries duplicate emails" % row.get("id"))
    if any("@" not in value or value != value.strip() for value in emails):
        raise ValueError("%s carries an invalid email" % row.get("id"))
    if len(phones) != len(set(phones)) or any(not value.strip() for value in phones):
        raise ValueError("%s carries an invalid phone" % row.get("id"))
    if emails or phones:
        contact_sources = list(row.get("contact_sources") or [])
        if not contact_sources or len(contact_sources) > 3:
            raise ValueError("%s lacks bounded contact sources" % row.get("id"))
        if not set(contact_sources).issubset(set(sources)):
            raise ValueError("%s has contact sources outside its sources" % row.get("id"))
        if row.get("contact_checked") != CHECKED:
            raise ValueError("%s has an undated contact" % row.get("id"))
    elif row.get("contact_sources") or row.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" % row.get("id"))
    return row


def validate_rows(source_rows, parent, all_seen, all_names, all_addresses):
    rows = []
    for source in source_rows:
        row = clean(source)
        row_id = row.get("id")
        if not row_id or row_id in all_seen:
            raise ValueError("duplicate or missing id: %s" % row_id)
        if not re.fullmatch(r"[a-z0-9-]+", row_id):
            raise ValueError("%s is not a stable ASCII id" % row_id)
        if row.get("parent") != parent or row.get("country") != "PE":
            raise ValueError("%s belongs to the wrong parent or country" % row_id)
        if (row.get("kind") not in ALLOWED_KINDS or
                row.get("rank") not in ALLOWED_RANKS):
            raise ValueError("%s has an unsupported kind or rank" % row_id)
        if not all(row.get(key) for key in ("name", "local", "seat")):
            raise ValueError("%s lacks a usable name, local name, or seat" % row_id)
        name_key = row["name"].casefold()
        if name_key in all_names:
            raise ValueError("duplicate reader-facing name: %s and %s" %
                             (all_names[name_key], row_id))
        address = row.get("address") or []
        if address and (not isinstance(address, list) or
                        not all(isinstance(value, str) for value in address)):
            raise ValueError("%s has an invalid address" % row_id)
        address_key = "|".join(value.casefold().strip() for value in address)
        if address_key and address_key in all_addresses:
            raise ValueError("duplicate address: %s and %s" %
                             (all_addresses[address_key], row_id))
        rendered = json.dumps(row, ensure_ascii=False)
        if any(mark in rendered for mark in
               ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")):
            raise ValueError("%s has forbidden punctuation or encoding" % row_id)
        all_seen.add(row_id)
        all_names[name_key] = row_id
        if address_key:
            all_addresses[address_key] = row_id
        rows.append(row)
    return rows


def build():
    all_seen = set(ROWS)
    all_names = {}
    all_addresses = {}
    payloads = {}
    for parent, source_rows in ROWS.items():
        rows = validate_rows(source_rows, parent, all_seen, all_names, all_addresses)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s count changed: %d" % (parent, len(rows)))
        payloads[parent] = {
            "v": 1, "parent": parent, "country": "PE", "rows": rows,
        }
    row_ids = {row["id"] for payload in payloads.values()
               for row in payload["rows"]}
    if sum(len(payload["rows"]) for payload in payloads.values()) != EXPECTED_TOTAL:
        raise ValueError("Peru branch total must remain %d" % EXPECTED_TOTAL)
    if set(ENGLISH_NAMES) != row_ids or len(ENGLISH_NAMES) != EXPECTED_TOTAL:
        raise ValueError("Peru English name map is out of sync")
    if set(ENGLISH_SEATS) != {row["seat"] for row in ALL_SOURCE_ROWS}:
        raise ValueError("Peru English seat map is out of sync")
    return payloads


def validate_candidate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("country") != "PE" or
            ledger.get("checked") != CHECKED):
        raise ValueError("Peru candidate ledger header is stale")
    summary = ledger.get("published_summary") or {}
    expected = dict(EXPECTED)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if summary != expected:
        raise ValueError("Peru candidate ledger total is out of sync")
    for key in ("candidates", "exclusions", "official_jurisdiction_audit"):
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Peru candidate ledger lacks %s" % key)
        for item in ledger[key]:
            sources = item.get("sources") or []
            if not sources or len(sources) > 3:
                raise ValueError("Peru ledger item must cite one to three sources")
            if not all(str(url).startswith("https://") for url in sources):
                raise ValueError("Peru ledger item carries a non-HTTPS source")
    ids = [item.get("candidate_id") for item in ledger["candidates"]]
    if any(not value or not re.fullmatch(r"[a-z0-9-]+", value) for value in ids):
        raise ValueError("Peru candidate ledger carries an invalid id")
    if len(ids) != len(set(ids)):
        raise ValueError("Peru candidate ledger has duplicate ids")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in
           ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")):
        raise ValueError("Peru candidate ledger has forbidden punctuation")
    return ledger


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        validate_candidate_ledger()
    except (OSError, ValueError) as exc:
        print("directory Peru: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        rows = [row for payload in payloads.values() for row in payload["rows"]]
        with_email = sum(1 for row in rows if row.get("emails"))
        with_phone = sum(1 for row in rows if row.get("phones"))
        print("Peru: %d current unique worship bodies across %d branches; "
              "%d with email and %d with phone" %
              (len(rows), len(payloads), with_email, with_phone))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
