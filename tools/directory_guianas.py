#!/usr/bin/env python3
"""Current canonical Eastern Orthodox directory audit for the Guianas.

Guyana, Suriname, and French Guiana currently yield no publishable worship
bodies in the competent current canonical rosters reviewed. The companion
ledgers preserve the bounded jurisdiction audit and excluded search leads.
This module does not write shared data.

    python tools/directory_guianas.py --check
    python tools/directory_guianas.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
LEDGERS = {
    "GY": ROOT / "tools" / "directory_candidates" / "guyana.json",
    "SR": ROOT / "tools" / "directory_candidates" / "suriname.json",
    "GF": ROOT / "tools" / "directory_candidates" / "french_guiana.json",
}
COUNTRY_NAMES = {
    "GY": "Guyana",
    "SR": "Suriname",
    "GF": "French Guiana",
}
PUBLIC_DIRECTORY = ROOT / "data" / "directory.v1.json"
PUBLIC_BRANCHES = ROOT / "data" / "directory"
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


def reserved_ids():
    public = load_json(PUBLIC_DIRECTORY)
    found = {row.get("id") for row in public.get("rows", [])}
    found.update((public.get("branches") or {}).keys())
    for path in PUBLIC_BRANCHES.glob("*.v1.json"):
        payload = load_json(path)
        found.update(row.get("id") for row in payload.get("rows", []))
    return {value for value in found if value}


def validate_ledger(code, path, reserved):
    ledger = load_json(path)
    name = COUNTRY_NAMES[code]
    if (ledger.get("v") != 1 or ledger.get("country") != code or
            ledger.get("checked") != CHECKED):
        raise ValueError("%s candidate ledger header is stale" % name)
    summary = ledger.get("published_summary")
    if summary != {"worship_bodies": 0}:
        raise ValueError("%s published summary must remain zero" % name)
    if not isinstance(ledger.get("candidates"), list):
        raise ValueError("%s ledger lacks a candidate list" % name)
    for key in ("exclusions", "official_jurisdiction_audit"):
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("%s ledger lacks %s" % (name, key))
    candidate_ids = []
    for item in ledger["candidates"]:
        candidate_id = item.get("candidate_id")
        if not candidate_id or not re.fullmatch(r"[a-z0-9-]+", candidate_id):
            raise ValueError("%s ledger carries an invalid candidate id" % name)
        if item.get("country") != code:
            raise ValueError("%s is outside %s" % (candidate_id, name))
        bounded_https(item.get("sources"), candidate_id)
        candidate_ids.append(candidate_id)
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("%s ledger carries duplicate candidate ids" % name)
    collisions = sorted(set(candidate_ids) & reserved)
    if collisions:
        raise ValueError("%s candidates collide with published ids: %s" %
                         (name, ", ".join(collisions)))
    for key in ("exclusions", "official_jurisdiction_audit"):
        for item in ledger[key]:
            bounded_https(item.get("sources"), "%s %s item" % (name, key))
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("%s ledger has forbidden punctuation or encoding" % name)
    return ledger


def build():
    """Return no branch contribution because no current body was verified."""
    return {}


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        reserved = reserved_ids()
        ledgers = {
            code: validate_ledger(code, path, reserved)
            for code, path in LEDGERS.items()
        }
        payloads = build()
        if payloads:
            raise ValueError("Guianas audit unexpectedly emits branch rows")
    except (KeyError, OSError, TypeError, ValueError) as exc:
        print("directory Guianas: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print(
            "Guianas: 0 current publishable worship bodies across 3 "
            "territories; %d held candidates, %d exclusions, and %d "
            "official jurisdiction audits" % (
                sum(len(item["candidates"]) for item in ledgers.values()),
                sum(len(item["exclusions"]) for item in ledgers.values()),
                sum(len(item["official_jurisdiction_audit"])
                    for item in ledgers.values()),
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
