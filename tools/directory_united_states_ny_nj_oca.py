#!/usr/bin/env python3
"""Validate the Orthodox Church in America directory rows for NY and NJ.

    python tools/directory_united_states_ny_nj_oca.py --check
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path(__file__).with_suffix(".json")
LEDGER = ROOT / "tools" / "directory_candidates" / "united_states_ny_nj_oca.json"
INDEX = ROOT / "data" / "directory.v1.json"
CHECKED = "2026-12-13"
STATES = {"NJ": 23, "NY": 48}
PARENTS = {"oca": 4, "oca-albanian": 2, "oca-ny-nj": 60, "oca-romanian": 5}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


PAYLOAD = read_json(SOURCE)
ROWS = [row for group in PAYLOAD["rows_by_parent"].values() for row in group]
ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}


def is_url(value):
    if not isinstance(value, str):
        return False
    try:
        url = urlsplit(value)
    except ValueError:
        return False
    return url.scheme in {"https", "http"} and bool(url.hostname) and not (
        url.username or url.password
    )


def check_urls(urls, label):
    if (not isinstance(urls, list) or not 1 <= len(urls) <= 3
            or not all(is_url(url) for url in urls) or len(urls) != len(set(urls))):
        raise ValueError("%s needs one to three distinct public URLs" % label)


def summary(rows):
    return {
        "rows": len(rows),
        "parents": dict(sorted(Counter(row["parent"] for row in rows).items())),
        "states": dict(sorted(Counter(row["id"].split("-")[1].upper() for row in rows).items())),
        "with_sites": sum(bool(row.get("site")) for row in rows),
        "with_email": sum(bool(row.get("emails")) for row in rows),
        "with_phone": sum(bool(row.get("phones")) for row in rows),
        "with_any_contact": sum(bool(row.get("emails") or row.get("phones")) for row in rows),
        "with_address": sum(bool(row.get("address")) for row in rows),
    }


def build():
    header = {key: PAYLOAD.get(key) for key in ("v", "country", "states", "checked")}
    if header != {"v": 1, "country": "US", "states": sorted(STATES), "checked": CHECKED}:
        raise ValueError("New York and New Jersey OCA source header is stale")
    ledger = read_json(LEDGER)
    rollup = summary(ROWS)
    if rollup["states"] != STATES or rollup["parents"] != PARENTS:
        raise ValueError("New York and New Jersey OCA state or parent counts changed")
    if rollup != ledger.get("published_summary") or len(ledger.get("held", [])) != 3:
        raise ValueError("New York and New Jersey OCA candidate audit is stale")
    for entry in ledger["held"]:
        check_urls(entry["sources"], entry["candidate_id"])

    index = read_json(INDEX)
    if not set(PARENTS) <= {row["id"] for row in index["rows"]}:
        raise ValueError("an OCA parent is absent from the Church directory")
    prior = {}
    for parent in PARENTS:
        spec = index.get("branches", {}).get(parent)
        if spec:
            path = ROOT / spec["url"].lstrip("/")
            prior.update({row["id"]: row for row in read_json(path)["rows"]})

    seen = set()
    contributions = {}
    for parent, entries in PAYLOAD["rows_by_parent"].items():
        rows = []
        for source in entries:
            row = dict(source)
            row_id = row["id"]
            if not re.fullmatch(r"us-(?:ny|nj)-oca-[a-z0-9-]+", row_id) or row_id in seen:
                raise ValueError("invalid or duplicate OCA row id %s" % row_id)
            seen.add(row_id)
            if ((row["parent"], row["country"]) != (parent, "US")
                    or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["checked"])
                    or row["checked"] < CHECKED
                    or row["kind"] not in {"parish", "monastery"}
                    or not all(row.get(key) for key in ("name", "local", "seat", "rank"))):
                raise ValueError("%s has incomplete or incompatible identity fields" % row_id)
            if row_id in prior and any(
                    row[key] != prior[row_id].get(key) for key in ("name", "seat", "parent")):
                raise ValueError("%s conflicts with a currently published row" % row_id)
            if any(char in json.dumps(row, ensure_ascii=False) for char in "\u2013\u2014\u2018\u2019\u201c\u201d"):
                raise ValueError("%s contains disallowed punctuation" % row_id)
            check_urls(row.get("sources"), row_id)
            if "site" in row and not is_url(row["site"]):
                raise ValueError("%s has an invalid website" % row_id)
            if row.get("emails") or row.get("phones"):
                check_urls(row.get("contact_sources"), row_id + " contact")
                if row.get("contact_checked") != row["checked"]:
                    raise ValueError("%s has an undated contact" % row_id)
            elif "contact_sources" in row or "contact_checked" in row:
                raise ValueError("%s has contact metadata but no contact" % row_id)
            row["cite"] = list(row["sources"])
            rows.append(row)
        contributions[parent] = {"v": 1, "parent": parent, "country": "US", "rows": rows}
    return contributions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", required=True)
    parser.parse_args()
    try:
        build()
    except (OSError, ValueError) as exc:
        print("New York and New Jersey OCA directory: %s" % exc, file=sys.stderr)
        return 1
    counts = summary(ROWS)
    print("New York and New Jersey OCA directory: %d bodies, %d sites, %d with a public contact" % (
        counts["rows"], counts["with_sites"], counts["with_any_contact"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
