#!/usr/bin/env python3
"""Add the verified ACROD, ROCOR and Ukrainian parish rosters in NJ and NY."""

import argparse
import json
import re
from pathlib import Path


HERE = Path(__file__).resolve().parent
CHECKED = "2026-12-14"
BRANCHES = {
    "acrod": ("NJ", "us-nj-acrod-", 8),
    "ru-eastern-america-rocor": ("NJ", "us-nj-rocor-", 11),
    "uoc-usa": ("NY", "us-ny-uoc-", 15),
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


SOURCE = read_json(HERE / "directory_united_states_ny_nj.json")
SOURCE_ROWS = SOURCE["rows_by_parent"]
ENGLISH_NAMES = {row["id"]: row["name"] for rows in SOURCE_ROWS.values() for row in rows}
ENGLISH_SEATS = {row["seat"]: row["seat"] for rows in SOURCE_ROWS.values() for row in rows}


def valid_sources(urls):
    return (1 <= len(urls) <= 3 and len(set(urls)) == len(urls)
            and all(u.startswith("https://") for u in urls))


def build():
    """Validate the sources and return the regional branch contributions."""
    ledgers = read_json(HERE / "directory_candidates" / "united_states_ny_nj.json")
    if (SOURCE["v"], SOURCE["country"], SOURCE["checked"]) != (1, "US", CHECKED):
        raise ValueError("The NY and NJ source header is stale")
    if set(ledgers) != set(BRANCHES) or set(SOURCE_ROWS) != set(BRANCHES):
        raise ValueError("Unexpected NY and NJ branch")
    payloads = {}
    for parent, (state, prefix, expected) in BRANCHES.items():
        rows = SOURCE_ROWS[parent]
        ledger = ledgers[parent]
        roster = ledger["current_roster"]
        if (ledger["checked"], ledger["states"], len(rows), roster["proposed"]) != (
                CHECKED, [state], expected, expected):
            raise ValueError("Roster does not reconcile for " + parent)
        if roster["listed"] != expected + roster["held"] or not valid_sources(roster["sources"]):
            raise ValueError("Missing roster evidence for " + parent)
        seen = {parent}
        for row in rows:
            rid = row["id"]
            if rid in seen or not re.fullmatch(prefix + r"[a-z0-9-]+", rid):
                raise ValueError("Unexpected or duplicate NY/NJ id: " + rid)
            if row["parent"] not in seen or row["kind"] not in {"parish", "monastery"}:
                raise ValueError("Invalid parish hierarchy on " + rid)
            seen.add(rid)
            if (row["country"], row["checked"]) != ("US", CHECKED) or not all(
                    row.get(k) for k in ("name", "local", "seat", "address")):
                raise ValueError("Missing parish details on " + rid)
            if not re.search(r"\b" + state + r" \d{5}(?:-\d{4})?$", row["address"][-1]):
                raise ValueError("Address does not match state on " + rid)
            if not valid_sources(row["sources"]) or roster["sources"][0] not in row["sources"]:
                raise ValueError("Missing official source on " + rid)
            if row.get("emails") or row.get("phones"):
                if (row.get("contact_checked") != CHECKED
                        or not valid_sources(row.get("contact_sources", []))):
                    raise ValueError("Missing published contact source on " + rid)
        for key, field in (("with_own_sites", "site"), ("with_public_email", "emails"),
                           ("with_public_phone", "phones")):
            if sum(bool(row.get(field)) for row in rows) != roster[key]:
                raise ValueError("Contact counts do not reconcile for " + parent)
        payloads[parent] = {"v": 1, "parent": parent, "country": "US",
                            "rows": [dict(row, cite=list(row["sources"])) for row in rows]}
    return payloads


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", required=True)
    parser.parse_args()
    payloads = build()
    print("%d worship bodies across %d jurisdictions in New York and New Jersey"
          % (sum(len(payload["rows"]) for payload in payloads.values()), len(payloads)))
