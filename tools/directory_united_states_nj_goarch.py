#!/usr/bin/env python3
"""Validate and publish the Greek Orthodox Metropolis parishes in New Jersey."""

import argparse
import json
import re
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE / "directory_united_states_nj_goarch.json"
LEDGER = HERE / "directory_candidates" / "united_states_nj_goarch.json"
PARENT = "ep-new-jersey"
CHECKED = "2026-12-13"
COUNT = 24
ROSTER = (
    "https://parishdirectory.goarch.org/displayparishes.php?"
    "searchType=parish&state=38&metropolis=221"
)
METROPOLIS = "https://nj.goarch.org/parish"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_rows():
    payload = read_json(SOURCE)
    if (payload["v"], payload["country"], payload["states"], payload["checked"]) != (
            1, "US", ["NJ"], CHECKED):
        raise ValueError("Incorrect New Jersey Metropolis source header")
    if set(payload["rows_by_parent"]) != {PARENT}:
        raise ValueError("Incorrect New Jersey Metropolis source group")
    return payload["rows_by_parent"][PARENT]


ENGLISH_NAMES = {row["id"]: row["name"] for row in load_rows()}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in load_rows()}


def valid_sources(urls):
    return (1 <= len(urls) <= 3 and len(set(urls)) == len(urls)
            and all(url.startswith("https://") for url in urls))


def build():
    """Return the exact New Jersey parish tranche under its published parent."""
    rows = load_rows()
    if len(rows) != COUNT or len({row["id"] for row in rows}) != COUNT:
        raise ValueError("New Jersey Metropolis count or identity changed")
    for row in rows:
        row_id = row["id"]
        if (not re.fullmatch(r"us-nj-goarch-[a-z0-9-]+", row_id)
                or (row["parent"], row["country"], row["kind"], row["checked"]) != (
                    PARENT, "US", "parish", CHECKED)
                or row["rank"] not in {"Church", "Cathedral"}
                or not all(row.get(key) for key in ("name", "local", "seat", "address"))
                or not re.search(r"\bNJ \d{5}(?:-\d{4})?$", row["address"][-1])):
            raise ValueError("Incorrect parish identity or address on " + row_id)
        sources = row["sources"]
        if not valid_sources(sources) or not {ROSTER, METROPOLIS}.issubset(sources):
            raise ValueError("Missing current official roster on " + row_id)
        if (row.get("site") and not row["site"].startswith("https://")
                or not valid_sources(row["contact_sources"])
                or row["contact_checked"] != CHECKED
                or not row["phones"]
                or any(not re.fullmatch(r"\d{3}-\d{3}-\d{4}", phone)
                       for phone in row["phones"])
                or any(not re.fullmatch(r"[^@\s]+@[^@\s]+\.[A-Za-z]+", email)
                       for email in row.get("emails", []))):
            raise ValueError("Invalid public contact fields on " + row_id)
        row["cite"] = list(sources)
    ledger = read_json(LEDGER)
    current = ledger["current_roster"]
    assembly = ledger["assembly_comparison"]
    if (ledger["checked"] != CHECKED or current["entries"] != COUNT
            or current["states"] != {"NJ": COUNT}
            or assembly["matched"] != COUNT or assembly["listed"] != COUNT + 1
            or assembly["held"] != 1 or len(ledger["candidates"]) != 1):
        raise ValueError("New Jersey Metropolis audit does not reconcile")
    return {PARENT: {"v": 1, "parent": PARENT, "country": "US", "rows": rows}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", required=True)
    parser.parse_args()
    checked = build()[PARENT]["rows"]
    print(
        f"Validated {len(checked)} New Jersey Metropolis parishes, "
        f"{sum(bool(row.get('site')) for row in checked)} local sites, "
        f"{sum(bool(row.get('emails')) for row in checked)} with email, "
        f"{sum(bool(row.get('phones')) for row in checked)} with phone."
    )
