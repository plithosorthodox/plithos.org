#!/usr/bin/env python3
"""Current canonical Eastern Orthodox audit for the rest of South Asia.

This module covers Afghanistan, Bangladesh, Bhutan, the Maldives, and Nepal.
It emits no body rows because current competent canonical rosters do not name
an exact parish, mission, monastery, chapel, or organized recurring worship
community in those countries. It also verifies the already separate India,
Pakistan, and Sri Lanka packages so this bounded audit cannot duplicate them.

    python tools/directory_south_asia_remaining.py --check
    python tools/directory_south_asia_remaining.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path

import directory_india
import directory_south_asia_neighbors


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "south_asia_remaining.json"
)
PUBLIC_DIRECTORY = ROOT / "data" / "directory.v1.json"
PUBLIC_BRANCHES = ROOT / "data" / "directory"
COUNTRIES = {"AF", "BD", "BT", "MV", "NP"}

ROWS = {}
ENGLISH_NAMES = {}
ENGLISH_SEATS = {}

EXPECTED_SUMMARY = {
    "by_country": {code: 0 for code in sorted(COUNTRIES)},
    "by_parent": {},
    "total": 0,
    "contact_bodies": 0,
    "email_bodies": 0,
    "phone_bodies": 0,
    "public_email_values": 0,
    "public_phone_values": 0,
    "body_owned_sites": 0,
    "address_bodies": 0,
}
EXPECTED_EXISTING = {
    "directory_india.py": {
        "published_by_country": {"IN": 26},
        "audited_zero": [],
    },
    "directory_south_asia_neighbors.py": {
        "published_by_country": {"LK": 7, "PK": 10},
        "audited_zero": ["AF", "BD", "MV", "NP"],
    },
}
FORBIDDEN = (
    "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd",
)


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


def flatten(payloads):
    return [row for payload in payloads.values()
            for row in payload.get("rows", [])]


def reserved_ids():
    public = load_json(PUBLIC_DIRECTORY)
    found = {row.get("id") for row in public.get("rows", [])}
    found.update((public.get("branches") or {}).keys())
    for path in PUBLIC_BRANCHES.glob("*.v1.json"):
        payload = load_json(path)
        found.update(row.get("id") for row in payload.get("rows", []))
    return {value for value in found if value}


def validate_existing_packages():
    india_payloads = directory_india.build()
    directory_india.validate_ledger(india_payloads)
    india_rows = flatten(india_payloads)
    india_counts = {"IN": len(india_rows)}
    if (india_counts !=
            EXPECTED_EXISTING["directory_india.py"]["published_by_country"]):
        raise ValueError("India package count changed")
    if any(row.get("country") != "IN" for row in india_rows):
        raise ValueError("India package contains an out-of-scope country")

    neighbor_payloads = directory_south_asia_neighbors.build()
    neighbor_rows = flatten(neighbor_payloads)
    neighbor_counts = {}
    for row in neighbor_rows:
        country = row.get("country")
        neighbor_counts[country] = neighbor_counts.get(country, 0) + 1
    expected_neighbors = EXPECTED_EXISTING[
        "directory_south_asia_neighbors.py"
    ]["published_by_country"]
    if neighbor_counts != expected_neighbors:
        raise ValueError("Pakistan and Sri Lanka package counts changed")
    if any(row.get("country") in COUNTRIES for row in neighbor_rows):
        raise ValueError("remaining South Asia overlaps a published row")
    return {
        "directory_india.py": {
            "published_by_country": india_counts,
            "audited_zero": [],
        },
        "directory_south_asia_neighbors.py": {
            "published_by_country": neighbor_counts,
            "audited_zero": ["AF", "BD", "MV", "NP"],
        },
    }


def validate_ledger(existing, reserved):
    ledger = load_json(LEDGER)
    if (ledger.get("v") != 1 or ledger.get("checked") != CHECKED or
            ledger.get("countries") != sorted(COUNTRIES)):
        raise ValueError("remaining South Asia ledger header is stale")
    if ledger.get("published_summary") != EXPECTED_SUMMARY:
        raise ValueError("remaining South Asia published summary changed")
    if ledger.get("hold_summary") != {
            "by_country": {code: 0 for code in sorted(COUNTRIES)},
            "by_jurisdiction": {}, "total": 0}:
        raise ValueError("remaining South Asia hold summary changed")
    reconciled = ledger.get("reconciled_existing_packages")
    if not isinstance(reconciled, list) or len(reconciled) != 2:
        raise ValueError("existing South Asia packages are not reconciled")
    observed = {}
    for item in reconciled:
        package = item.get("package")
        if package in observed or package not in EXPECTED_EXISTING:
            raise ValueError("unexpected reconciled package: %s" % package)
        bounded_https(item.get("sources"), package)
        observed[package] = {
            "published_by_country": item.get("published_by_country"),
            "audited_zero": item.get("audited_zero"),
        }
    if observed != existing or observed != EXPECTED_EXISTING:
        raise ValueError("existing package reconciliation is out of sync")

    candidates = ledger.get("candidates")
    if not isinstance(candidates, list) or candidates:
        raise ValueError("remaining South Asia unexpectedly carries a hold")
    for key, id_key in (
            ("exclusions", "exclusion_id"),
            ("official_jurisdiction_audit", "audit_id")):
        items = ledger.get(key)
        if not isinstance(items, list) or not items:
            raise ValueError("remaining South Asia ledger lacks %s" % key)
        ids = []
        for item in items:
            item_id = item.get(id_key)
            if not item_id or not re.fullmatch(r"[a-z0-9-]+", item_id):
                raise ValueError("invalid %s in %s" % (id_key, key))
            bounded_https(item.get("sources"), item_id)
            ids.append(item_id)
        if len(ids) != len(set(ids)):
            raise ValueError("remaining South Asia ledger repeats %s" % id_key)
        collisions = sorted(set(ids) & reserved)
        if collisions:
            raise ValueError("ledger ids collide with published ids: %s" %
                             ", ".join(collisions))
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("ledger has forbidden punctuation or encoding")
    return ledger


def build():
    """Return no branch contribution because no exact body was verified."""
    if ROWS or ENGLISH_NAMES or ENGLISH_SEATS:
        raise ValueError("zero-body exports unexpectedly contain data")
    existing = validate_existing_packages()
    validate_ledger(existing, reserved_ids())
    return {}


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        ledger = load_json(LEDGER)
    except (KeyError, OSError, TypeError, ValueError,
            json.JSONDecodeError) as exc:
        print("directory remaining South Asia: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print(
            "Remaining South Asia: 0 current publishable bodies in "
            "Afghanistan, Bangladesh, Bhutan, the Maldives, and Nepal; "
            "India 26, Pakistan 10, and Sri Lanka 7 verified in existing "
            "packages; %d held candidates, %d exclusions, and %d official "
            "jurisdiction audits" % (
                len(ledger["candidates"]), len(ledger["exclusions"]),
                len(ledger["official_jurisdiction_audit"]),
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
