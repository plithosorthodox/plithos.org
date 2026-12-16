#!/usr/bin/env python3
"""Publish sourced parish rosters under their existing Russian dioceses."""

import argparse
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit


HERE = Path(__file__).resolve().parent
SOURCE = json.loads(Path(__file__).with_suffix(".json").read_text(encoding="utf-8"))
GROUPS = SOURCE["rows_by_parent"]
ENGLISH_NAMES = {row["id"]: row["name"] for rows in GROUPS.values() for row in rows}
RUSSIAN_NAMES = {row["id"]: row["local"] for rows in GROUPS.values() for row in rows}
ENGLISH_SEATS = {row["seat"]: row["seat"] for rows in GROUPS.values() for row in rows}
RUSSIAN_SEATS = {
    row["seat"]: row["locality"] for rows in GROUPS.values() for row in rows
    if row.get("locality")
}


def public_url(url):
    parsed = urlsplit(url)
    return parsed.scheme in {"http", "https"} and parsed.hostname and not parsed.username


def valid_sources(urls):
    return 1 <= len(urls) <= 3 and len(set(urls)) == len(urls) and all(
        public_url(url) for url in urls
    )


def build():
    ledger = json.loads((HERE / "directory_candidates" / "russia_parishes.json")
                        .read_text(encoding="utf-8"))
    if (SOURCE["v"], SOURCE["country"]) != (1, "RU") or (
            ledger["v"], ledger["country"]) != (1, "RU"):
        raise ValueError("Invalid Russian parish roster header")
    reports = ledger["jurisdictions"]
    if GROUPS.keys() != reports.keys():
        raise ValueError("Russian parish roster and source groups differ")

    payloads = {}
    seen = set(GROUPS)
    for parent, rows in GROUPS.items():
        report = reports[parent]
        if report["published"] != len(rows) or not valid_sources(report["sources"]):
            raise ValueError("Russian parish roster count or sources differ for " + parent)
        in_branch = {parent}
        published = []
        for row in rows:
            row_id = row["id"]
            if not re.fullmatch(r"ru-[a-z0-9]+(?:-[a-z0-9]+)+", row_id) or row_id in seen:
                raise ValueError("Invalid or duplicate Russian parish ID: " + row_id)
            if row["country"] != "RU" or row["parent"] not in in_branch:
                raise ValueError("Invalid country or parent for " + row_id)
            if row["kind"] not in {"diocese", "parish", "monastery", "seat"} or not all(
                    row.get(field) for field in ("name", "local", "rank", "seat")):
                raise ValueError("Incomplete name, seat or type for " + row_id)
            if row["kind"] != "diocese" and not row.get("address"):
                raise ValueError("Missing confirmed worship address for " + row_id)
            if not valid_sources(row["sources"]) or (
                    row.get("site") and not public_url(row["site"])):
                raise ValueError("Invalid sources or website for " + row_id)
            date.fromisoformat(row["checked"])
            if (row.get("phones") or row.get("emails")) and (
                    row.get("contact_checked") != row["checked"] or
                    not valid_sources(row.get("contact_sources", []))):
                raise ValueError("Missing dated contact sources for " + row_id)
            seen.add(row_id)
            in_branch.add(row_id)
            item = {key: value for key, value in row.items() if key != "locality"}
            published.append(dict(item, cite=list(item["sources"])))
        payloads[parent] = {"v": 1, "parent": parent, "country": "RU", "rows": published}
    return payloads


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", required=True)
    parser.parse_args()
    branches = build()
    print("%d Russian parish-roster records under %d jurisdictions" %
          (sum(len(branch["rows"]) for branch in branches.values()), len(branches)))

