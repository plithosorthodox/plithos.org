#!/usr/bin/env python3
"""Add verified worship locations from official NJ and NY parish rosters."""

import argparse
import json
import re
from pathlib import Path


HERE = Path(__file__).resolve().parent
PREFIXES = {
    "acrod": "acrod",
    "bulgarian-usa": "bulgarian",
    "ep-detroit": "goa",
    "ge-north-america": "ge",
    "goarch": "goarch",
    "mk-america-canada": "mk",
    "mp-parishes-usa": "mp",
    "romanian-americas": "ro-metropolia",
    "ru-eastern-america-rocor": "rocor",
    "rocor": "rocor",
    "serbia": "serbian",
    "serbian-eastern": "serbian",
    "uoc-usa": "uoc",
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
    if (SOURCE["v"], SOURCE["country"]) != (1, "US"):
        raise ValueError("The NY and NJ source header is invalid")
    if set(ledgers) != set(PREFIXES) or set(SOURCE_ROWS) != set(PREFIXES):
        raise ValueError("Unexpected NY and NJ branch")
    payloads = {}
    for parent, prefix in PREFIXES.items():
        rows = SOURCE_ROWS[parent]
        by_state = {}
        seen = {parent}
        for row in rows:
            rid = row["id"]
            match = re.fullmatch(r"us-(ny|nj)-" + prefix + r"-[a-z0-9-]+", rid)
            if rid in seen or not match:
                raise ValueError("Unexpected or duplicate NY/NJ id: " + rid)
            state = match[1].upper()
            ledger = ledgers[parent][state]
            if row["parent"] not in seen or row["kind"] not in {"parish", "monastery"}:
                raise ValueError("Invalid parish hierarchy on " + rid)
            seen.add(rid)
            if (row["country"], row["checked"]) != ("US", ledger["checked"]) or not all(
                    row.get(k) for k in ("name", "local", "seat", "address")):
                raise ValueError("Missing parish details on " + rid)
            if not re.search(r"\b" + state + r" \d{5}(?:-\d{4})?$", row["address"][-1]):
                raise ValueError("Address does not match state on " + rid)
            roster_urls = ledger["current_roster"]["sources"]
            if not valid_sources(row["sources"]) or not any(
                    url in row["sources"] for url in roster_urls):
                raise ValueError("Missing official source on " + rid)
            if row.get("emails") or row.get("phones"):
                if (row.get("contact_checked") != row["checked"]
                        or not valid_sources(row.get("contact_sources", []))):
                    raise ValueError("Missing published contact source on " + rid)
            by_state.setdefault(state, []).append(row)
        if set(by_state) != set(ledgers[parent]):
            raise ValueError("Unexpected state coverage for " + parent)
        for state, group in by_state.items():
            ledger = ledgers[parent][state]
            roster = ledger["current_roster"]
            if (ledger["states"] != [state] or roster["proposed"] != len(group)
                    or roster["listed"] != len(group) + roster["held"]
                    or not valid_sources(roster["sources"])):
                raise ValueError("Roster does not reconcile for " + parent + " in " + state)
            for key, field in (("with_own_sites", "site"), ("with_public_email", "emails"),
                               ("with_public_phone", "phones")):
                if sum(bool(row.get(field)) for row in group) != roster[key]:
                    raise ValueError("Contact counts do not reconcile for " + parent + " in " + state)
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
