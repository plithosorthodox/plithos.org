#!/usr/bin/env python3
"""Validate documented Orthodox worship locations in Great Britain."""

import argparse
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit


HERE = Path(__file__).resolve().parent
SOURCE = json.loads(Path(__file__).with_suffix(".json").read_text(encoding="utf-8"))
GROUPS = SOURCE["rows_by_parent"]
ENGLISH_NAMES = {row["id"]: row["name"] for group in GROUPS.values() for row in group}
ENGLISH_SEATS = {row["seat"]: row["seat"] for group in GROUPS.values() for row in group}


def public_link(value):
    parsed = urlsplit(value)
    return parsed.scheme in {"https", "http"} and parsed.hostname and not parsed.username


def sources_valid(urls):
    return 1 <= len(urls) <= 3 and len(set(urls)) == len(urls) and all(
        public_link(url) for url in urls
    )


def build():
    ledger = json.loads((HERE / "directory_candidates" / "great_britain.json").read_text(encoding="utf-8"))
    if (SOURCE["v"], SOURCE["country"]) != (1, "GB") or (
            ledger["v"], ledger["country"]) != (1, "GB"):
        raise ValueError("Invalid Great Britain source header")
    jurisdictions = ledger["jurisdictions"]
    if GROUPS.keys() != jurisdictions.keys():
        raise ValueError("Great Britain source and roster groups differ")
    payloads = {}
    seen = set(GROUPS)
    for parent, group in GROUPS.items():
        report = jurisdictions[parent]
        if report["published"] != len(group) or not sources_valid(report["sources"]):
            raise ValueError("Great Britain roster count or sources differ for " + parent)
        in_branch = {parent}
        rows = []
        for row in group:
            rid = row["id"]
            label = "Great Britain directory row " + rid
            if not re.fullmatch(r"gb-[a-z0-9]+(?:-[a-z0-9]+)+", rid) or rid in seen:
                raise ValueError(label + " has an invalid or duplicate id")
            if row["parent"] not in in_branch or row["country"] != "GB":
                raise ValueError(label + " has an invalid parent or country")
            if row["kind"] not in {"parish", "monastery", "seat"} or not all(
                    row.get(field) for field in ("rank", "name", "local", "seat", "address")):
                raise ValueError(label + " lacks a worship location or public name")
            if not sources_valid(row["sources"]) or (row.get("site") and not public_link(row["site"])):
                raise ValueError(label + " has invalid sources or website")
            date.fromisoformat(row["checked"])
            contacts = bool(row.get("phones") or row.get("emails"))
            if contacts and (row.get("contact_checked") != row["checked"]
                             or not sources_valid(row.get("contact_sources", []))):
                raise ValueError(label + " lacks contact provenance")
            seen.add(rid)
            in_branch.add(rid)
            rows.append(dict(row, cite=list(row["sources"])))
        payloads[parent] = {"v": 1, "parent": parent, "country": "GB", "rows": rows}
    return payloads


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", required=True)
    parser.parse_args()
    payloads = build()
    print("%d worship locations under %d jurisdictions in Great Britain" %
          (sum(len(payload["rows"]) for payload in payloads.values()), len(payloads)))
