#!/usr/bin/env python3
"""Validated current Eastern Orthodox directory fragments for Uruguay.

Only bodies supported by a competent current Church source are emitted.
Ambiguous, historical, proposed, noncanonical, and one-time service leads
remain in the companion candidate ledger. This module does not write shared
data.

    python tools/directory_uruguay.py --check
    python tools/directory_uruguay.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "uruguay.json"
PUBLIC_DIRECTORY = ROOT / "data" / "directory.v1.json"

EP_ROSTER = "https://ec-patr.org/entities/iera-mitropoli-mpoyenos-aires/"
EP_LOCAL_REGISTER = (
    "https://www.mapeosociedadcivil.uy/organizaciones/"
    "iglesia-ortodoxa-griega-san-nicolas-colectividad-helenica-en-el-uruguay/"
)
EP_LOCAL_SITE = "https://coleheleuruguay.blogspot.com/"

ROCOR_LISTINGS = "https://directory.synod.com/listings/"
ROCOR_RESURRECTION = (
    "https://directory.synod.com/listing/570/"
    "iglesia-ortodoxa-rusa-de-la-resurreccion/"
)
ROCOR_EPIPHANY = (
    "https://directory.synod.com/listing/602/"
    "house-church-of-the-epiphany-of-the-lord/"
)
ROCOR_DEMIDOV = (
    "https://directory.synod.com/contact/74/archpriest-alexey-demidov/"
)

FORBIDDEN = (
    "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd",
)
ALLOWED_RANKS = {"Church", "House Church"}


def body(row_id, parent, name, local, rank, dedication, sources,
         address, site=None, emails=None, phones=None, contact_sources=None):
    row = {
        "id": row_id,
        "parent": parent,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": "Montevideo",
        "country": "UY",
        "checked": CHECKED,
        "dedication": dedication,
        "sources": sources,
        "address": address,
    }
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


EP_ROWS = [
    body(
        "uy-ep-montevideo-saint-nicholas", "ep-buenos-aires",
        "Saint Nicholas Greek Orthodox Church in Montevideo",
        "Iglesia Ortodoxa Griega San Nicolás", "Church", "Saint Nicholas",
        [EP_ROSTER, EP_LOCAL_REGISTER, EP_LOCAL_SITE],
        ["Avenida 19 de Abril 3366", "Montevideo 11700, Uruguay"],
        site=EP_LOCAL_SITE,
        emails=["mygdalis@yahoo.com.ar"],
        phones=[
            "+598 2 309 7804",
            "+598 2 309 7330",
            "+598 2 311 1190",
        ],
        contact_sources=[EP_ROSTER, EP_LOCAL_REGISTER],
    ),
]

ROCOR_ROWS = [
    body(
        "uy-rocor-montevideo-resurrection", "ru-south-america-rocor",
        "Resurrection of Christ Russian Orthodox Church in Montevideo",
        "Iglesia Ortodoxa Rusa de la Resurrección", "Church",
        "Resurrection of Christ", [ROCOR_LISTINGS, ROCOR_RESURRECTION],
        ["Ramón del Valle Inclán 2761", "Montevideo, Uruguay"],
        phones=["+598 2 91713639"],
        contact_sources=[ROCOR_RESURRECTION],
    ),
    body(
        "uy-rocor-montevideo-epiphany-house", "ru-south-america-rocor",
        "House Church of the Epiphany of the Lord in Montevideo",
        "Iglesia doméstica de la Epifanía del Señor", "House Church",
        "Epiphany of the Lord", [ROCOR_EPIPHANY, ROCOR_DEMIDOV],
        ["José Ellauri 819, apartment 201", "Montevideo 11300, Uruguay"],
        emails=["aidem@list.ru"],
        phones=["+598 9 171 3639"],
        contact_sources=[ROCOR_EPIPHANY, ROCOR_DEMIDOV],
    ),
]

ROWS = {
    "ep-buenos-aires": EP_ROWS,
    "ru-south-america-rocor": ROCOR_ROWS,
}
EXPECTED = {
    "ep-buenos-aires": 1,
    "ru-south-america-rocor": 2,
}
EXPECTED_TOTAL = 3
EXPECTED_SUMMARY = {
    "ep-buenos-aires": 1,
    "ru-south-america-rocor": 2,
    "worship_bodies": 3,
    "contact_bodies": 3,
    "email_bodies": 2,
    "phone_bodies": 3,
    "public_email_values": 2,
    "public_phone_values": 5,
    "body_owned_sites": 1,
    "address_bodies": 3,
}

ALL_SOURCE_ROWS = sum(ROWS.values(), [])
ENGLISH_NAMES = {row["id"]: row["name"] for row in ALL_SOURCE_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ALL_SOURCE_ROWS}


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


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
    if row.get("checked") != CHECKED:
        raise ValueError("%s has a stale check date" % row.get("id"))
    sources = bounded_https(row.get("sources"), row.get("id"))
    row["sources"] = sources
    row["cite"] = list(sources)
    if row.get("site") and not row["site"].startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % row.get("id"))

    emails = list(row.get("emails") or [])
    phones = list(row.get("phones") or [])
    if len(emails) != len(set(value.casefold() for value in emails)):
        raise ValueError("%s carries duplicate emails" % row.get("id"))
    if any(not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value)
           for value in emails):
        raise ValueError("%s carries an invalid email" % row.get("id"))
    if len(phones) != len(set(phones)):
        raise ValueError("%s carries duplicate phones" % row.get("id"))
    for phone in phones:
        digits = re.sub(r"\D", "", phone)
        if not phone.startswith("+") or not 8 <= len(digits) <= 15:
            raise ValueError("%s carries an invalid phone" % row.get("id"))
    if emails or phones:
        row["contact_sources"] = bounded_https(
            row.get("contact_sources"), "%s contact" % row.get("id")
        )
        if row.get("contact_checked") != CHECKED:
            raise ValueError("%s has an undated contact" % row.get("id"))
    elif row.get("contact_sources") or row.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" %
                         row.get("id"))
    return row


def address_key(row):
    values = row.get("address") or []
    if not values:
        return None
    return "|".join(value.casefold().strip() for value in values)


def validate_rows(source_rows, parent, all_seen, all_names, all_addresses):
    rows = []
    for source in source_rows:
        row = clean(source)
        row_id = row.get("id")
        if not row_id or row_id in all_seen:
            raise ValueError("duplicate or missing id: %s" % row_id)
        if not re.fullmatch(r"[a-z0-9-]+", row_id):
            raise ValueError("%s is not a stable ASCII id" % row_id)
        if row.get("parent") != parent or row.get("country") != "UY":
            raise ValueError("%s belongs to the wrong parent or country" %
                             row_id)
        if row.get("kind") != "parish" or row.get("rank") not in ALLOWED_RANKS:
            raise ValueError("%s has an unsupported kind or rank" % row_id)
        if not all(row.get(key) for key in
                   ("name", "local", "seat", "dedication", "address")):
            raise ValueError("%s lacks reader-facing identity data" % row_id)
        name_key = row["name"].casefold().strip()
        if name_key in all_names:
            raise ValueError("duplicate reader-facing name: %s and %s" %
                             (all_names[name_key], row_id))
        address = row["address"]
        if (not isinstance(address, list) or
                not all(isinstance(value, str) and value.strip()
                        for value in address)):
            raise ValueError("%s has an invalid address" % row_id)
        physical_key = address_key(row)
        if physical_key in all_addresses:
            raise ValueError("duplicate physical address: %s and %s" %
                             (all_addresses[physical_key], row_id))
        rendered = json.dumps(row, ensure_ascii=False)
        if any(mark in rendered for mark in FORBIDDEN):
            raise ValueError("%s has forbidden punctuation or encoding" %
                             row_id)
        all_seen.add(row_id)
        all_names[name_key] = row_id
        all_addresses[physical_key] = row_id
        rows.append(row)
    return rows


def build():
    if set(ROWS) != set(EXPECTED):
        raise ValueError("Uruguay parent assertions are out of sync")
    all_seen = set(ROWS)
    all_names = {}
    all_addresses = {}
    payloads = {}
    for parent, source_rows in ROWS.items():
        rows = validate_rows(
            source_rows, parent, all_seen, all_names, all_addresses,
        )
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s count changed: %d" % (parent, len(rows)))
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "country": "UY",
            "rows": rows,
        }
    row_ids = {row["id"] for payload in payloads.values()
               for row in payload["rows"]}
    if sum(len(payload["rows"]) for payload in payloads.values()) != EXPECTED_TOTAL:
        raise ValueError("Uruguay branch total must remain %d" % EXPECTED_TOTAL)
    if set(ENGLISH_NAMES) != row_ids or len(ENGLISH_NAMES) != EXPECTED_TOTAL:
        raise ValueError("Uruguay English name map is out of sync")
    if set(ENGLISH_SEATS) != {row["seat"] for row in ALL_SOURCE_ROWS}:
        raise ValueError("Uruguay English seat map is out of sync")
    return payloads


def validate_public_and_branch_collisions(payloads):
    public = load_json(PUBLIC_DIRECTORY)
    public_root_ids = {row.get("id") for row in public.get("rows", [])}
    public_branch_ids = set((public.get("branches") or {}).keys())
    public_ids = public_root_ids | public_branch_ids
    new_rows = {row["id"]: row for payload in payloads.values()
                for row in payload["rows"]}
    new_ids = set(new_rows)
    collision = sorted(new_ids & public_ids)
    if collision:
        raise ValueError("Uruguay ids collide with the public directory: %s" %
                         ", ".join(collision))
    public_uy = [row.get("id") for row in public.get("rows", [])
                 if row.get("country") == "UY"]
    if public_uy:
        raise ValueError("public root already carries Uruguay rows: %s" %
                         ", ".join(sorted(public_uy)))

    branch_row_ids = set()
    for parent, contribution in payloads.items():
        if parent not in public_root_ids or parent not in public_branch_ids:
            raise ValueError("%s is not a current public branch parent" % parent)
        branch_path = ROOT / public["branches"][parent]["url"].lstrip("/")
        branch = load_json(branch_path)
        if branch.get("parent") != parent:
            raise ValueError("%s public branch has the wrong parent" % parent)
        current_rows = list(branch.get("rows") or [])
        current_by_id = {row.get("id"): row for row in current_rows}
        contribution_by_id = {row["id"]: row for row in contribution["rows"]}
        for row_id in sorted(new_ids & set(current_by_id)):
            if (row_id not in contribution_by_id or
                    current_by_id[row_id] != contribution_by_id[row_id]):
                raise ValueError(
                    "Uruguay id collides with a different branch row: %s" %
                    row_id)
        existing_uy = {row.get("id") for row in current_rows
                       if row.get("country") == "UY"}
        unexpected_uy = sorted(existing_uy - set(contribution_by_id))
        if unexpected_uy:
            raise ValueError("%s carries unexpected Uruguay rows: %s" %
                             (parent, ", ".join(unexpected_uy)))
        branch_row_ids.update(current_by_id)
    return public_ids | branch_row_ids


def validate_candidate_ledger(reserved_ids, row_ids):
    ledger = load_json(CANDIDATE_LEDGER)
    if (ledger.get("v") != 1 or ledger.get("country") != "UY" or
            ledger.get("checked") != CHECKED):
        raise ValueError("Uruguay candidate ledger header is stale")
    if ledger.get("published_summary") != EXPECTED_SUMMARY:
        raise ValueError("Uruguay candidate ledger total is out of sync")
    for key in ("candidates", "exclusions", "official_jurisdiction_audit"):
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Uruguay candidate ledger lacks %s" % key)
        for item in ledger[key]:
            bounded_https(item.get("sources"), "Uruguay ledger item")
    candidate_ids = []
    for item in ledger["candidates"]:
        candidate_id = item.get("candidate_id")
        if not candidate_id or not re.fullmatch(r"[a-z0-9-]+", candidate_id):
            raise ValueError("Uruguay candidate ledger carries an invalid id")
        if item.get("country") != "UY":
            raise ValueError("%s is outside Uruguay" % candidate_id)
        candidate_ids.append(candidate_id)
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Uruguay candidate ledger has duplicate ids")
    collisions = sorted(set(candidate_ids) & (reserved_ids | row_ids | set(ROWS)))
    if collisions:
        raise ValueError("candidate ids collide with published ids: %s" %
                         ", ".join(collisions))
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("Uruguay candidate ledger has forbidden punctuation")
    return ledger


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        reserved_ids = validate_public_and_branch_collisions(payloads)
        row_ids = {row["id"] for payload in payloads.values()
                   for row in payload["rows"]}
        ledger = validate_candidate_ledger(reserved_ids, row_ids)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        print("directory Uruguay: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        rows = [row for payload in payloads.values() for row in payload["rows"]]
        print(
            "Uruguay: %d current unique worship bodies across %d branches; "
            "%d with email and %d with phone; %d held candidates, %d exclusions, "
            "and %d official jurisdiction audits" % (
                len(rows), len(payloads),
                sum(1 for row in rows if row.get("emails")),
                sum(1 for row in rows if row.get("phones")),
                len(ledger["candidates"]), len(ledger["exclusions"]),
                len(ledger["official_jurisdiction_audit"]),
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
