#!/usr/bin/env python3
"""Validated current Eastern Orthodox directory fragment for Bolivia.

Only bodies supported by a competent current Church source are emitted.
Ambiguous, stale, historical, noncanonical, and out-of-scope leads remain in
the companion candidate ledger. This module does not write shared data.

    python tools/directory_bolivia.py --check
    python tools/directory_bolivia.py --dump
"""

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "bolivia.json"
PUBLIC_INDEX = ROOT / "data" / "directory.v1.json"
PUBLIC_BRANCH = (
    ROOT / "data" / "directory" /
    "ru-argentina-and-south-america.v1.json"
)
PARENT = "ru-argentina-and-south-america"
PUBLIC_BRANCH_URL = (
    "/data/directory/ru-argentina-and-south-america.v1.json"
)

MOSCOW_ROSTER = "https://southamerica.cerkov.ru/xramy-eparxii/"
MOSCOW_CLERGY = (
    "https://southamerica.cerkov.ru/protoierej-aleksej-karpov/"
)
MOSCOW_DECR = "https://mospat.ru/en/news/89510/"


def body(row_id, parent, name, local, seat, rank, dedication, sources,
         address=None, site=None, emails=None, phones=None,
         contact_sources=None):
    row = {
        "id": row_id,
        "parent": parent,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "BO",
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


MOSCOW_ROWS = [
    body(
        "bo-ru-la-paz-holy-trinity", PARENT,
        "Holy Trinity Church at the Russian Embassy in La Paz",
        "Храм Святой Троицы при Посольстве России в Боливии",
        "La Paz", "Church", "Holy Trinity",
        [MOSCOW_ROSTER, MOSCOW_DECR],
        [
            "Av. Walter Guevara Arze 8129",
            "Zona Sur - Calacoto, La Paz, Bolivia",
            "Embajada de Rusia",
        ],
        emails=["ecuadortroitsa@gmail.com"],
        phones=["+593 23 300 293", "+593 22 271 289"],
        contact_sources=[MOSCOW_ROSTER, MOSCOW_CLERGY],
    ),
]


ROWS = {PARENT: MOSCOW_ROWS}
EXPECTED = {PARENT: 1}
EXPECTED_TOTAL = 1
EXPECTED_SUMMARY = {
    PARENT: 1,
    "worship_bodies": 1,
    "contact_bodies": 1,
    "email_bodies": 1,
    "phone_bodies": 1,
    "public_email_values": 1,
    "public_phone_values": 2,
    "body_owned_sites": 0,
    "address_bodies": 1,
}
ALLOWED_RANKS = {"Church"}
FORBIDDEN = (
    "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd",
)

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


def normalized_address(values):
    text = unicodedata.normalize("NFKD", " ".join(values)).casefold()
    return "".join(character for character in text if character.isalnum())


def clean(source):
    row = {key: value for key, value in source.items()
           if value not in (None, "", [])}
    row.setdefault("checked", CHECKED)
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
    if any(not isinstance(value, str) or "@" not in value or
           value != value.strip() for value in emails):
        raise ValueError("%s carries an invalid email" % row.get("id"))
    if len(phones) != len(set(phones)):
        raise ValueError("%s carries duplicate phones" % row.get("id"))
    if any(not isinstance(value, str) or not value.strip()
           for value in phones):
        raise ValueError("%s carries an invalid phone" % row.get("id"))
    if emails or phones:
        contact_sources = bounded_https(
            row.get("contact_sources"), "%s contact" % row.get("id")
        )
        if row.get("contact_checked") != CHECKED:
            raise ValueError("%s has an undated contact" % row.get("id"))
        row["contact_sources"] = contact_sources
    elif row.get("contact_sources") or row.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" %
                         row.get("id"))
    return row


def validate_rows(source_rows, parent, all_seen, all_names, all_locals,
                  all_addresses):
    rows = []
    for source in source_rows:
        row = clean(source)
        row_id = row.get("id")
        if not row_id or row_id in all_seen:
            raise ValueError("duplicate or missing id: %s" % row_id)
        if not re.fullmatch(r"[a-z0-9-]+", row_id):
            raise ValueError("%s is not a stable ASCII id" % row_id)
        if row.get("parent") != parent or row.get("country") != "BO":
            raise ValueError("%s belongs to the wrong parent or country" %
                             row_id)
        if row.get("kind") != "parish" or row.get("rank") not in ALLOWED_RANKS:
            raise ValueError("%s has an unsupported kind or rank" % row_id)
        if not all(row.get(key) for key in
                   ("name", "local", "seat", "dedication")):
            raise ValueError("%s lacks a usable name, local name, seat, or "
                             "dedication" % row_id)

        name_key = row["name"].casefold().strip()
        local_key = row["local"].casefold().strip()
        if name_key in all_names:
            raise ValueError("duplicate reader-facing name: %s and %s" %
                             (all_names[name_key], row_id))
        if local_key in all_locals:
            raise ValueError("duplicate local name: %s and %s" %
                             (all_locals[local_key], row_id))

        address = row.get("address") or []
        if address and (not isinstance(address, list) or
                        not all(isinstance(value, str) and value.strip()
                                for value in address)):
            raise ValueError("%s has an invalid address" % row_id)
        address_key = normalized_address(address) if address else ""
        if address_key and address_key in all_addresses:
            raise ValueError("duplicate address: %s and %s" %
                             (all_addresses[address_key], row_id))

        rendered = json.dumps(row, ensure_ascii=False)
        if any(mark in rendered for mark in FORBIDDEN):
            raise ValueError("%s has forbidden punctuation or encoding" %
                             row_id)
        all_seen.add(row_id)
        all_names[name_key] = row_id
        all_locals[local_key] = row_id
        if address_key:
            all_addresses[address_key] = row_id
        rows.append(row)
    return rows


def build():
    if set(ROWS) != set(EXPECTED):
        raise ValueError("Bolivia parent assertions are out of sync")
    all_seen = set(ROWS)
    all_names = {}
    all_locals = {}
    all_addresses = {}
    payloads = {}
    for parent, source_rows in ROWS.items():
        rows = validate_rows(
            source_rows, parent, all_seen, all_names, all_locals,
            all_addresses,
        )
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s count changed: %d" % (parent, len(rows)))
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "country": "BO",
            "rows": rows,
        }
    row_ids = {row["id"] for payload in payloads.values()
               for row in payload["rows"]}
    if sum(len(payload["rows"]) for payload in payloads.values()) != EXPECTED_TOTAL:
        raise ValueError("Bolivia branch total must remain %d" % EXPECTED_TOTAL)
    if set(ENGLISH_NAMES) != row_ids or len(ENGLISH_NAMES) != EXPECTED_TOTAL:
        raise ValueError("Bolivia English name map is out of sync")
    if set(ENGLISH_SEATS) != {row["seat"] for row in ALL_SOURCE_ROWS}:
        raise ValueError("Bolivia English seat map is out of sync")
    return payloads


def flattened(payloads):
    return [row for payload in payloads.values() for row in payload["rows"]]


def published_summary(payloads):
    rows = flattened(payloads)
    summary = {parent: len(payload["rows"])
               for parent, payload in payloads.items()}
    summary.update({
        "worship_bodies": len(rows),
        "contact_bodies": sum(
            1 for row in rows if row.get("emails") or row.get("phones")
        ),
        "email_bodies": sum(1 for row in rows if row.get("emails")),
        "phone_bodies": sum(1 for row in rows if row.get("phones")),
        "public_email_values": sum(len(row.get("emails") or []) for row in rows),
        "public_phone_values": sum(len(row.get("phones") or []) for row in rows),
        "body_owned_sites": sum(1 for row in rows if row.get("site")),
        "address_bodies": sum(1 for row in rows if row.get("address")),
    })
    return summary


def collision_maps(rows):
    ids = {}
    names = {}
    locals_map = {}
    addresses = {}
    for row in rows:
        row_id = row.get("id")
        if row_id:
            ids[row_id] = row_id
        if row.get("name"):
            names[row["name"].casefold().strip()] = row_id
        if row.get("local"):
            locals_map[row["local"].casefold().strip()] = row_id
        address = row.get("address") or []
        if isinstance(address, list) and address:
            key = normalized_address(
                [value for value in address if isinstance(value, str)]
            )
            if key:
                addresses[key] = row_id
    return ids, names, locals_map, addresses


def validate_public_collisions(payloads):
    public = load_json(PUBLIC_INDEX)
    public_rows = public.get("rows") or []
    if not isinstance(public_rows, list):
        raise ValueError("public directory rows are malformed")
    parent_ids = {row.get("id") for row in public_rows}
    missing = set(payloads) - parent_ids
    if missing:
        raise ValueError("unknown public parent ids: %s" %
                         ", ".join(sorted(missing)))

    branches = public.get("branches") or {}
    if not isinstance(branches, dict):
        raise ValueError("public branch manifest is malformed")
    branch_spec = branches.get(PARENT)
    if not isinstance(branch_spec, dict):
        raise ValueError("public parent lacks its branch manifest")
    if branch_spec.get("url") != PUBLIC_BRANCH_URL:
        raise ValueError("public parent points at an unexpected branch file")

    branch = load_json(PUBLIC_BRANCH)
    if (branch.get("v") != 1 or branch.get("parent") != PARENT or
            not isinstance(branch.get("rows"), list)):
        raise ValueError("existing public branch header is malformed")
    branch_rows = branch["rows"]
    if branch_spec.get("count") != len(branch_rows):
        raise ValueError("public branch count differs from its manifest")
    branch_countries = sorted({row.get("country") for row in branch_rows})
    if sorted(branch_spec.get("countries") or []) != branch_countries:
        raise ValueError("public branch countries differ from its manifest")

    proposed = flattened(payloads)
    existing = public_rows + branch_rows
    existing_by_id = {row.get("id"): row for row in existing if row.get("id")}
    existing_ids, existing_names, existing_locals, existing_addresses = (
        collision_maps(existing)
    )
    for row in proposed:
        row_id = row["id"]
        if row_id in existing_ids:
            if existing_by_id[row_id] != row:
                raise ValueError("public id collides with a different row: %s" %
                                 row_id)
            continue
        name_key = row["name"].casefold().strip()
        if name_key in existing_names:
            raise ValueError("public name collision: %s and %s" %
                             (existing_names[name_key], row_id))
        local_key = row["local"].casefold().strip()
        if local_key in existing_locals:
            raise ValueError("public local-name collision: %s and %s" %
                             (existing_locals[local_key], row_id))
        address = row.get("address") or []
        address_key = normalized_address(address) if address else ""
        if address_key and address_key in existing_addresses:
            raise ValueError("public address collision: %s and %s" %
                             (existing_addresses[address_key], row_id))


def validate_candidate_ledger(payloads):
    ledger = load_json(CANDIDATE_LEDGER)
    if (ledger.get("v") != 1 or ledger.get("country") != "BO" or
            ledger.get("checked") != CHECKED):
        raise ValueError("Bolivia candidate ledger header is stale")
    if ledger.get("published_summary") != EXPECTED_SUMMARY:
        raise ValueError("Bolivia candidate ledger totals are out of sync")
    if published_summary(payloads) != EXPECTED_SUMMARY:
        raise ValueError("Bolivia module summary is out of sync")

    required_lists = (
        "candidates", "exclusions", "official_jurisdiction_audit",
    )
    for key in required_lists:
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Bolivia candidate ledger lacks %s" % key)
        for offset, item in enumerate(ledger[key]):
            if not isinstance(item, dict):
                raise ValueError("Bolivia %s item %d is malformed" %
                                 (key, offset))
            bounded_https(item.get("sources"), "Bolivia %s item %d" %
                          (key, offset))

    published_ids = {row["id"] for row in flattened(payloads)}
    candidate_ids = []
    candidate_names = {}
    for item in ledger["candidates"]:
        candidate_id = item.get("candidate_id")
        if not candidate_id or not re.fullmatch(r"[a-z0-9-]+", candidate_id):
            raise ValueError("Bolivia candidate ledger carries an invalid id")
        if candidate_id in published_ids:
            raise ValueError("Bolivia candidate collides with a published id")
        if item.get("country") != "BO":
            raise ValueError("Bolivia candidate carries the wrong country")
        if not all(item.get(key) for key in ("name", "status", "reason")):
            raise ValueError("Bolivia candidate lacks a decision or rationale")
        name_key = item["name"].casefold().strip()
        if name_key in candidate_names:
            raise ValueError("Bolivia candidate ledger has duplicate names")
        candidate_names[name_key] = candidate_id
        candidate_ids.append(candidate_id)
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Bolivia candidate ledger has duplicate ids")

    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("Bolivia candidate ledger has forbidden punctuation")
    return ledger


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        validate_public_collisions(payloads)
        validate_candidate_ledger(payloads)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Bolivia: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        totals = published_summary(payloads)
        print(
            "Bolivia: %d current unique worship body under %d canonical "
            "branch; %d with email, %d with phone, %d with body-owned site; "
            "%d public email value and %d public phone values" %
            (
                totals["worship_bodies"], len(payloads),
                totals["email_bodies"], totals["phone_bodies"],
                totals["body_owned_sites"], totals["public_email_values"],
                totals["public_phone_values"],
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
