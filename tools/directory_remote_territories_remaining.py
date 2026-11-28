#!/usr/bin/env python3
"""Audit the final remote country and territory codes.

Four exact current Svalbard bodies already live in the Norway regional
module and are classified here under the distinct ISO territory code. The
other seventeen codes have no exact current body in the competent rosters
checked for this audit. One historical Christmas Island chaplaincy remains
in the synchronized candidate ledger.

    python tools/directory_remote_territories_remaining.py --check
    python tools/directory_remote_territories_remaining.py --dump
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

import directory_norway


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "remote_territories_remaining.json"
)
COUNTRIES = {
    "BV", "CC", "CK", "CX", "FK", "GS", "HM", "IO", "NF",
    "NU", "PM", "PN", "SH", "SJ", "TF", "TK", "UM", "WF",
}
PUBLISHED_IDS = {
    "no-ro-svalbard-seraphim-antipa-mission",
    "no-mp-svalbard-community",
    "no-mp-barentsburg-dormition-house-church",
    "no-mp-barentsburg-operafjellet-memorial-chapel",
}
EXPECTED_SUMMARY = {
    "by_country": {"SJ": 4},
    "by_parent": {"ro-northern-europe": 1, "russia": 3},
    "total": 4,
    "contact_bodies": 1,
    "email_bodies": 1,
    "phone_bodies": 1,
    "public_email_values": 1,
    "public_phone_values": 1,
    "body_owned_sites": 1,
    "address_bodies": 2,
}
EXPECTED_HOLDS = {
    "by_country": {"CX": 1},
    "by_jurisdiction": {
        "Russian Orthodox Church Outside of Russia": 1,
    },
    "total": 1,
}
FORBIDDEN = (
    "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd",
)


def published_rows():
    rows = [
        row
        for payload in directory_norway.build().values()
        for row in payload.get("rows") or []
        if row.get("id") in PUBLISHED_IDS
    ]
    if {row.get("id") for row in rows} != PUBLISHED_IDS:
        raise ValueError("Svalbard publication set changed")
    return rows


def summary(rows):
    return {
        "by_country": dict(sorted(Counter(
            row["country"] for row in rows
        ).items())),
        "by_parent": dict(sorted(Counter(
            row["parent"] if row["parent"] in {"russia", "ro-northern-europe"}
            else "russia" for row in rows
        ).items())),
        "total": len(rows),
        "contact_bodies": sum(bool(row.get("emails") or row.get("phones"))
                              for row in rows),
        "email_bodies": sum(bool(row.get("emails")) for row in rows),
        "phone_bodies": sum(bool(row.get("phones")) for row in rows),
        "public_email_values": sum(len(row.get("emails") or [])
                                   for row in rows),
        "public_phone_values": sum(len(row.get("phones") or [])
                                   for row in rows),
        "body_owned_sites": sum(bool(row.get("site")) for row in rows),
        "address_bodies": sum(bool(row.get("address")) for row in rows),
    }


def hold_summary(candidates):
    return {
        "by_country": dict(sorted(Counter(
            item["country"] for item in candidates
        ).items())),
        "by_jurisdiction": dict(sorted(Counter(
            item["jurisdiction"] for item in candidates
        ).items())),
        "total": len(candidates),
    }


def bounded_https(values, label):
    items = list(values or [])
    if not items or len(items) > 3:
        raise ValueError("%s must cite one to three sources" % label)
    if len(items) != len(set(items)):
        raise ValueError("%s repeats a source" % label)
    if not all(isinstance(url, str) and url.startswith("https://")
               for url in items):
        raise ValueError("%s carries a non-HTTPS source" % label)
    return items


def validate_ledger(ledger):
    if ledger.get("checked") != CHECKED:
        raise ValueError("candidate ledger has the wrong checked date")
    if set(ledger.get("countries") or []) != COUNTRIES:
        raise ValueError("candidate ledger country coverage changed")
    if ledger.get("published_summary") != EXPECTED_SUMMARY:
        raise ValueError("candidate ledger publication summary is out of sync")

    candidates = ledger.get("candidates") or []
    candidate_ids = set()
    for item in candidates:
        candidate_id = item.get("candidate_id")
        if (not candidate_id or candidate_id in candidate_ids or
                not re.fullmatch(r"[a-z0-9-]+", candidate_id)):
            raise ValueError("duplicate or invalid candidate id: %s" %
                             candidate_id)
        candidate_ids.add(candidate_id)
        if item.get("country") not in COUNTRIES:
            raise ValueError("%s is outside the country scope" % candidate_id)
        if item.get("status") != "held":
            raise ValueError("%s is not explicitly held" % candidate_id)
        if not item.get("jurisdiction") or not item.get("reason"):
            raise ValueError("%s lacks jurisdiction or reasoning" %
                             candidate_id)
        bounded_https(item.get("sources"), candidate_id)

    if hold_summary(candidates) != EXPECTED_HOLDS:
        raise ValueError("candidate hold summary changed")
    if ledger.get("hold_summary") != EXPECTED_HOLDS:
        raise ValueError("candidate ledger hold summary is out of sync")

    audits = ledger.get("country_audit") or []
    audit_countries = [item.get("country") for item in audits]
    if len(audit_countries) != len(COUNTRIES) or set(audit_countries) != COUNTRIES:
        raise ValueError("country audit does not cover each country once")
    for item in audits:
        country = item.get("country")
        expected_published = 4 if country == "SJ" else 0
        expected_held = 1 if country == "CX" else 0
        if item.get("publishable") != expected_published:
            raise ValueError("country %s has the wrong publishable count" %
                             country)
        if item.get("held") != expected_held:
            raise ValueError("country %s has the wrong hold count" % country)
        if not item.get("result"):
            raise ValueError("country %s lacks an audit result" % country)
        bounded_https(item.get("sources"), "country %s audit" % country)

    jurisdiction_audits = ledger.get("official_jurisdiction_audit") or []
    if not jurisdiction_audits:
        raise ValueError("official jurisdiction audit is empty")
    for item in jurisdiction_audits:
        if not item.get("jurisdiction") or not item.get("result"):
            raise ValueError("jurisdiction audit lacks identity or result")
        bounded_https(item.get("sources"), "jurisdiction audit")

    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("candidate ledger carries forbidden punctuation")


def build():
    rows = published_rows()
    observed = summary(rows)
    if observed != EXPECTED_SUMMARY:
        raise ValueError("published Svalbard summary changed: %s" % observed)
    for row in rows:
        if row.get("country") != "SJ":
            raise ValueError("%s is not classified under SJ" % row.get("id"))
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    validate_ledger(ledger)
    return {}


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory remote territories: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps({"branches": payloads}, indent=2, sort_keys=True))
        return 0
    print("Remote territories: 4 exact current Svalbard bodies; "
          "17 codes audited without an additional exact current body; "
          "1 historical Christmas Island lead held")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
