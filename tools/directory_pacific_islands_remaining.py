#!/usr/bin/env python3
"""Audit remaining Pacific island countries for exact current bodies.

Current competent Church rosters do not name a publishable Eastern Orthodox
parish, mission, chapel, monastery, or recurring worship site in the ten
countries covered here. Broad territorial responsibility, unnamed mission
coverage, historical services, Oriental Orthodox bodies, and noncanonical
uses of the word Orthodox remain in the synchronized candidate ledger.

    python tools/directory_pacific_islands_remaining.py --check
    python tools/directory_pacific_islands_remaining.py --dump
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "pacific_islands_remaining.json"
)
DIRECTORY = ROOT / "data" / "directory.v1.json"
COUNTRIES = {"SB", "VU", "KI", "TV", "NR", "PW", "FM", "MH", "NC", "PF"}
PACKAGE_FILES = {
    "tools/directory_pacific_islands.py",
    "tools/directory_australia.py",
    "tools/directory_new_zealand.py",
}


# No exact current body met the publication threshold in this tranche.
ROWS = []
ENGLISH_NAMES = {}
ENGLISH_SEATS = {}

EXPECTED_SUMMARY = {
    "by_country": {},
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
EXPECTED_HOLDS = {
    "by_country": {"FM": 1, "PF": 1, "PW": 1, "SB": 3, "VU": 2},
    "by_jurisdiction": {
        "Anglican Orthodox Church International": 1,
        "Coptic Orthodox Church": 2,
        "Moscow Patriarchate": 1,
        "Russian Orthodox Church Outside of Russia": 4,
    },
    "total": 8,
}
FORBIDDEN = (
    "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd",
)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def summary(rows):
    return {
        "by_country": dict(sorted(Counter(
            row["country"] for row in rows
        ).items())),
        "by_parent": dict(sorted(Counter(
            row["parent"] for row in rows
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


def bounded_sources(values, label):
    items = list(values or [])
    if not items or len(items) > 3:
        raise ValueError("%s must cite one to three sources" % label)
    if len(items) != len(set(items)):
        raise ValueError("%s repeats a source" % label)
    if not all(isinstance(url, str) and url.startswith("https://")
               for url in items):
        raise ValueError("%s carries a non-HTTPS source" % label)
    return items


def validate_contacts(candidate):
    candidate_id = candidate["candidate_id"]
    emails = candidate.get("emails") or []
    phones = candidate.get("phones") or []
    if emails and (not isinstance(emails, list) or
                   not all(EMAIL_RE.fullmatch(value) for value in emails)):
        raise ValueError("%s has an invalid public email" % candidate_id)
    if phones and (not isinstance(phones, list) or
                   not all(value.startswith("+") and
                           any(ch.isdigit() for ch in value)
                           for value in phones)):
        raise ValueError("%s has an invalid public phone" % candidate_id)
    if emails or phones:
        if candidate.get("contact_checked") != CHECKED:
            raise ValueError("%s has stale contact evidence" % candidate_id)
        if not candidate.get("contact_scope"):
            raise ValueError("%s lacks contact scope" % candidate_id)
        bounded_sources(candidate.get("contact_sources"),
                        "%s contact" % candidate_id)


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
        bounded_sources(item.get("sources"), candidate_id)
        validate_contacts(item)

    observed_holds = hold_summary(candidates)
    if observed_holds != EXPECTED_HOLDS:
        raise ValueError("candidate hold summary changed: %s" %
                         observed_holds)
    if ledger.get("hold_summary") != EXPECTED_HOLDS:
        raise ValueError("candidate ledger hold summary is out of sync")

    audits = ledger.get("country_audit") or []
    audit_countries = [item.get("country") for item in audits]
    if len(audit_countries) != len(COUNTRIES) or set(audit_countries) != COUNTRIES:
        raise ValueError("country audit does not cover each country once")
    expected_country_holds = {
        country: EXPECTED_HOLDS["by_country"].get(country, 0)
        for country in COUNTRIES
    }
    observed_country_holds = {
        item.get("country"): item.get("held") for item in audits
    }
    if observed_country_holds != expected_country_holds:
        raise ValueError("country audit hold counts are out of sync")
    for item in audits:
        bounded_sources(item.get("sources"), "country %s audit" %
                        item.get("country"))
        if item.get("publishable") != 0:
            raise ValueError("country %s has an unexpected publishable count" %
                             item.get("country"))

    jurisdiction_audits = ledger.get("official_jurisdiction_audit") or []
    if not jurisdiction_audits:
        raise ValueError("official jurisdiction audit is empty")
    for item in jurisdiction_audits:
        bounded_sources(item.get("sources"), "jurisdiction audit")
        if not item.get("jurisdiction") or not item.get("result"):
            raise ValueError("jurisdiction audit lacks identity or result")

    package_audit = ledger.get("existing_package_audit") or []
    observed_packages = {
        item.get("file") for item in package_audit if item.get("result")
    }
    if observed_packages != PACKAGE_FILES:
        raise ValueError("existing package audit is incomplete")

    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("candidate ledger carries forbidden punctuation")


def repository_problems():
    problems = []
    directory = json.loads(DIRECTORY.read_text(encoding="utf-8"))
    base_rows = directory.get("rows") or []
    base_ids = {row.get("id") for row in base_rows}
    row_ids = {row.get("id") for row in ROWS}
    collisions = sorted(base_ids & row_ids)
    if collisions:
        problems.append("row IDs already exist: %s" % ", ".join(collisions))
    existing = sorted(
        row.get("id") for row in base_rows
        if row.get("country") in COUNTRIES
    )
    if existing:
        problems.append("target countries already carry rows: %s" %
                        ", ".join(existing))
    for relative in sorted(PACKAGE_FILES):
        if not (ROOT / relative).is_file():
            problems.append("missing reviewed package: %s" % relative)
    return problems


def build():
    if ROWS or ENGLISH_NAMES or ENGLISH_SEATS:
        raise ValueError("zero-row audit unexpectedly contains publication data")
    observed = summary(ROWS)
    if observed != EXPECTED_SUMMARY:
        raise ValueError("publication summary changed: %s" % observed)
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
        problems = repository_problems()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Pacific islands remaining: %s" % exc,
              file=sys.stderr)
        return 1
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps({"branches": payloads}, ensure_ascii=False,
                         indent=2, sort_keys=True))
        return 0
    print("Pacific islands remaining: 0 exact current bodies; "
          "8 candidates held across 5 countries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
