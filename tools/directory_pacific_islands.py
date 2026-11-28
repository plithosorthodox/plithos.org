#!/usr/bin/env python3
"""Current canonical Eastern Orthodox bodies in Fiji, Tonga, and Samoa.

The Holy Metropolis of New Zealand publishes the exact current churches and
chapels in Fiji and Tonga. Samoa remains in its canonical territory and has a
mission team, but its current official roster names no separately organized
worship body there.

    python tools/directory_pacific_islands.py --check
    python tools/directory_pacific_islands.py --dump
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "tools" / "directory_candidates" / "pacific_islands.json"
COUNTRIES = {"FJ", "TO", "WS"}
PARENT = "ep-new-zealand"

EP_ROSTER = "https://ec-patr.org/entities/iera-mitropoli-neas-zilandias/"
IMNZ = "https://imnz.nz/"
IMNZ_CONTACT = "https://imnz.nz/contacts/"
FIJI_TRINITY = (
    "https://imnz.nz/%CE%BD%CE%B1%CF%8C%CF%82-%E1%BC%81%CE%B3%CE%AF%CE%B1%CF%82-"
    "%CF%84%CF%81%CE%B9%CE%AC%CE%B4%CE%BF%CF%82-fj/"
)
FIJI_PARASKEVI = "https://imnz.nz/chapel-of-the-saint-paraskevi-fj/"
FIJI_DORMITION = (
    "https://imnz.nz/church-of-the-dormition-of-the-theotokos-fj/"
)
FIJI_ATHANASIOS_NIKOLAOS = (
    "https://imnz.nz/church-of-saints-athanasios-and-nikolaos-fj/"
)
TONGA_GEORGE = "https://imnz.nz/church-of-saint-george/"
TONGA_APOSTLES = "https://imnz.nz/chapel-of-holy-apostles-peter-and-paul/"


def body(row_id, country, name, local, seat, rank, site, sources,
         dedication, address, phones=None, kind="parish"):
    row = {
        "id": row_id,
        "parent": PARENT,
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": country,
        "dedication": dedication,
        "address": address,
        "site": site,
        "emails": ["info@imnz.nz"],
        "phones": list(phones or []) + ["+64 4 388 8824"],
        "checked": CHECKED,
        "contact_checked": CHECKED,
        "sources": sources,
        "contact_sources": [EP_ROSTER, IMNZ_CONTACT],
    }
    return row


ROWS = [
    body(
        "fj-ep-saweni-holy-trinity-cathedral", "FJ",
        "Cathedral of the Holy Trinity in Saweni",
        "Ἱερός Καθεδρικός Ναός Ἁγίας Τριάδος", "Saweni",
        "Cathedral", FIJI_TRINITY, [EP_ROSTER, FIJI_TRINITY],
        "The Holy Trinity", ["Saweni, Lautoka, Viti Levu, Fiji"],
        ["+679 803 3179"],
    ),
    body(
        "fj-ep-sabeto-saint-paraskevi-chapel", "FJ",
        "Chapel of Saint Paraskevi in Sabeto",
        "Ἱερόν Παρεκκλήσιον Ἁγίας Παρασκευῆς", "Sabeto",
        "Mission Chapel", FIJI_PARASKEVI, [EP_ROSTER, FIJI_PARASKEVI],
        "Saint Paraskevi",
        ["Orthodox Mission Center", "Sabeto, Nadi, Viti Levu, Fiji"],
        ["+679 620 3063", "+679 902 4063"],
    ),
    body(
        "fj-ep-saweni-dormition-monastery", "FJ",
        "Sacred Monastery of the Dormition of the Theotokos in Saweni",
        "Ἱερά Γυναικεία Μονή Κοιμήσεως τῆς Θεοτόκου", "Saweni",
        "Monastery", FIJI_DORMITION, [EP_ROSTER, FIJI_DORMITION],
        "The Dormition of the Theotokos",
        ["Saweni, Lautoka, Viti Levu, Fiji"], ["+679 803 3179"],
        kind="monastery",
    ),
    body(
        "fj-ep-labasa-athanasios-nikolaos", "FJ",
        "Church of Saints Athanasios and Nikolaos in Labasa",
        "Ἱερός Ναός Ἁγίων Ἀθανασίου καί Νικολάου", "Labasa",
        "Church", FIJI_ATHANASIOS_NIKOLAOS,
        [EP_ROSTER, FIJI_ATHANASIOS_NIKOLAOS],
        "Saints Athanasios and Nikolaos",
        ["Labasa, Vanua Levu, Fiji"], ["+679 945 7846"],
    ),
    body(
        "to-ep-saint-george", "TO", "Church of Saint George in Tonga",
        "Ἱερός Ναός Ἁγίου Γεωργίου", "Tonga", "Church", TONGA_GEORGE,
        [EP_ROSTER, IMNZ, TONGA_GEORGE], "Saint George", ["Tonga"],
    ),
    body(
        "to-ep-peter-paul-chapel", "TO",
        "Chapel of the Holy Apostles Peter and Paul in Tonga",
        "Ἱερόν Παρεκκλήσιον Ἁγίων Πρωτοκορυφαίων Ἀποστόλων Πέτρου καί Παύλου",
        "Tonga", "Chapel", TONGA_APOSTLES,
        [EP_ROSTER, TONGA_APOSTLES],
        "The Holy Apostles Peter and Paul", ["Tonga"],
    ),
]

ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}

EXPECTED_SUMMARY = {
    "by_country": {"FJ": 4, "TO": 2},
    "by_parent": {PARENT: 6},
    "total": 6,
    "contact_bodies": 6,
    "email_bodies": 6,
    "phone_bodies": 6,
    "public_email_values": 6,
    "public_phone_values": 11,
    "body_owned_sites": 6,
    "address_bodies": 6,
}
ALLOWED_RANKS = {"Cathedral", "Chapel", "Church", "Mission Chapel", "Monastery"}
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
    if row.get("checked") != CHECKED:
        raise ValueError("%s has the wrong checked date" % row_id)
    if not row_id or not re.fullmatch(r"[a-z0-9-]+", row_id):
        raise ValueError("%s is not a stable ASCII id" % row_id)
    if row.get("country") not in COUNTRIES:
        raise ValueError("%s has an unexpected country" % row_id)
    if row.get("kind") not in {"parish", "monastery"}:
        raise ValueError("%s has an unsupported kind" % row_id)
    if row.get("rank") not in ALLOWED_RANKS:
        raise ValueError("%s has an unsupported rank" % row_id)
    for key in ("name", "local", "seat", "dedication"):
        if not row.get(key):
            raise ValueError("%s lacks %s" % (row_id, key))
    row["sources"] = bounded_https(row.get("sources"), row_id)
    row["cite"] = list(row["sources"])
    if not str(row.get("site") or "").startswith("https://"):
        raise ValueError("%s lacks an HTTPS body page" % row_id)
    for key in ("address", "emails", "phones"):
        if not isinstance(row.get(key), list) or not row[key]:
            raise ValueError("%s lacks %s" % (row_id, key))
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
    rows = [clean(row) for row in ROWS]
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("duplicate Pacific island row id")
    observed = summary(rows)
    if observed != EXPECTED_SUMMARY:
        raise ValueError("summary mismatch: %s" % observed)
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if ledger.get("checked") != CHECKED:
        raise ValueError("candidate ledger has the wrong checked date")
    if ledger.get("published_summary") != EXPECTED_SUMMARY:
        raise ValueError("candidate ledger summary is out of sync")
    return {PARENT: {"v": 1, "parent": PARENT,
                     "countries": ["FJ", "TO"], "rows": rows}}


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Pacific islands: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("Pacific islands: 6 current bodies in Fiji and Tonga; Samoa "
          "audited without an exact current body")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
