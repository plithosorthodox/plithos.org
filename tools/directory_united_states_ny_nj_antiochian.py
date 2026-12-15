#!/usr/bin/env python3
"""Publish the current Antiochian worship bodies in New Jersey and New York."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE / "directory_united_states_ny_nj_antiochian.json"
LEDGER = HERE / "directory_candidates" / "united_states_ny_nj_antiochian.json"
CHECKED = "2026-12-15"
PARENT = "antiochian-na"
STATES = {"NJ": 3, "NY": 12}
ROSTER = "https://www.antiochian.org/parishes"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_rows():
    data = read_json(SOURCE)
    if (data.get("v"), data.get("country"), data.get("states"),
            data.get("checked")) != (1, "US", sorted(STATES), CHECKED):
        raise ValueError("Antiochian NY and NJ source header is stale")
    if set(data["rows_by_parent"]) != {PARENT}:
        raise ValueError("Unexpected Antiochian NY and NJ branch")
    return data["rows_by_parent"][PARENT]


ENGLISH_NAMES = {row["id"]: row["name"] for row in load_rows()}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in load_rows()}


def verify_sources(sources):
    return (isinstance(sources, list) and 1 <= len(sources) <= 3
            and all(url.startswith("https://") for url in sources)
            and len(sources) == len(set(sources)))


def build():
    """Return the verified records as a branch contribution."""
    rows = load_rows()
    counts = Counter()
    row_ids = set()
    for row in rows:
        row_id = row["id"]
        match = re.fullmatch(r"us-(nj|ny)-antiochian-[a-z0-9-]+", row_id)
        if not match or row_id in row_ids:
            raise ValueError("Unexpected or duplicate Antiochian NY/NJ id: " + row_id)
        row_ids.add(row_id)
        state = match.group(1).upper()
        counts[state] += 1
        if not all(row.get(field) for field in ("name", "local", "seat", "address")):
            raise ValueError("Missing name, seat or address on " + row_id)
        if (row["parent"], row["country"], row["kind"], row["checked"]) != (
                PARENT, "US", "parish", CHECKED):
            raise ValueError("Invalid source fields on " + row_id)
        if not re.search(r"\b" + state + r" \d{5}(?:-\d{4})?$", row["address"][-1]):
            raise ValueError("Address does not match state on " + row_id)
        sources = row["sources"]
        if not verify_sources(sources) or ROSTER not in sources:
            raise ValueError("Missing official source on " + row_id)
        if row.get("site") and not row["site"].startswith("https://"):
            raise ValueError("Unexpected local website on " + row_id)
        if (not verify_sources(row.get("contact_sources"))
                or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", row.get("contact_checked", ""))
                or row["contact_checked"] > row["checked"]
                or not row.get("phones")
                or any(not re.fullmatch(r"\d{3}-\d{3}-\d{4}", phone)
                       for phone in row["phones"])):
            raise ValueError("Missing or invalid contact details on " + row_id)
        if any(not re.fullmatch(r"[^@\s]+@[^@\s]+\.[A-Za-z]+", email)
               for email in row.get("emails", [])):
            raise ValueError("Invalid published email on " + row_id)
        row["cite"] = list(sources)
    if counts != STATES:
        raise ValueError("Antiochian state roster count changed")
    ledger = read_json(LEDGER)
    comparison = ledger["assembly_comparison"]
    if (ledger["checked"] != CHECKED
            or ledger["current_roster"]["states"] != STATES
            or ledger["current_roster"]["entries"] != len(rows)
            or comparison["matched"] != len(rows)
            or comparison["held"] != len(ledger["candidates"])
            or comparison["listed"] != comparison["matched"] + comparison["held"]
            or not verify_sources(comparison["sources"])):
        raise ValueError("Antiochian NY and NJ roster audit does not reconcile")
    return {PARENT: {"v": 1, "parent": PARENT, "country": "US", "rows": rows}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", required=True)
    parser.parse_args()
    result = build()[PARENT]["rows"]
    print(
        f"Validated {len(result)} Antiochian NY and NJ rows: "
        f"{sum(bool(row.get('site')) for row in result)} local sites, "
        f"{sum(bool(row.get('emails')) for row in result)} with email, "
        f"{sum(bool(row.get('phones')) for row in result)} with phone."
    )
