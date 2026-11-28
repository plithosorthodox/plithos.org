#!/usr/bin/env python3
"""Validate standalone Indiana and Michigan Orthodox directory rows.

    python tools/directory_united_states_indiana_michigan.py --check
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "data" / "directory.v1.json"
BRANCH_DIR = ROOT / "data" / "directory"
SOURCE = ROOT / "tools" / "directory_united_states_indiana_michigan.json"
LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "united_states_indiana_michigan.json"
)
CHECKED = "2026-11-28"
TOTAL = 136
EXTERNAL_PARENTS = {"bulgarian-usa"}
COUNTS = {
    "acrod": 3,
    "antiochian-na": 18,
    "bulgarian-usa": 5,
    "ep-chicago": 4,
    "ep-detroit": 28,
    "mk-america-canada": 3,
    "mp-parishes-usa": 5,
    "oca-albanian": 1,
    "oca-bulgarian": 4,
    "oca-midwest": 12,
    "oca-romanian": 10,
    "romanian-americas": 5,
    "ru-mid-america-rocor": 18,
    "serbian-midwestern": 14,
    "ukraine-ocu": 2,
    "uoc-usa": 4,
}
STATE_COUNTS = {"IN": 47, "MI": 89}
RANK_COUNTS = {
    "Church": 100, "Cathedral": 13, "Mission": 12,
    "Monastery": 6, "Chapel": 4, "Hermitage": 1,
}
CONTACT_COUNTS = {
    "with_body_site": 92, "with_email": 111,
    "with_phone": 131, "with_any_contact": 136,
}
CONTACT_VALUES = {"public_emails": 180, "public_phones": 183}
ZERO_PARENTS = {
    "albanian-americas", "ep-denver", "ep-mon-alabama",
    "ep-mon-st-irene", "ep-palestinian-jordanian-vicariate",
    "ep-pittsburgh", "ep-san-francisco", "ep-slavic-vicariate",
    "ge-north-america", "oca-new-england", "oca-south",
    "oca-washington", "oca-west", "oca-western-pa",
    "ru-eastern-america-rocor", "ru-western-america-rocor",
    "serbian-eastern", "serbian-western",
}
FORBIDDEN = "–—‘’“”"


def read_json(path):
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    if text.encode("utf-8") != raw:
        raise ValueError("%s is not stable UTF-8" % path.name)
    return json.loads(text)


SOURCE_PAYLOAD = read_json(SOURCE)
SOURCE_ROWS = [
    row for group in SOURCE_PAYLOAD["rows_by_parent"].values()
    for row in group
]
ENGLISH_NAMES = {row["id"]: row["name"] for row in SOURCE_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in SOURCE_ROWS}


def normalized(value):
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def identity(row):
    return (
        normalized(row.get("name")),
        normalized(row.get("seat")),
        normalized(" ".join(row.get("address") or [])),
    )


def validate_sources(entry, label):
    sources = entry.get("sources") or []
    if not 1 <= len(sources) <= 3:
        raise ValueError("%s must cite one to three sources" % label)
    if not all(isinstance(url, str) and url.startswith("https://")
               for url in sources):
        raise ValueError("%s carries a non-HTTPS source" % label)
    return list(sources)


def clean(source):
    row = {
        key: value for key, value in source.items()
        if value not in (None, "", [])
    }
    row_id = row.get("id") or "unnamed row"
    row["sources"] = validate_sources(row, row_id)
    row["cite"] = list(row["sources"])
    if row.get("checked") != CHECKED:
        raise ValueError("%s has a stale source check" % row_id)
    if row.get("site") and not row["site"].startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % row_id)
    emails = list(row.get("emails") or [])
    phones = list(row.get("phones") or [])
    if len(emails) != len({value.casefold() for value in emails}):
        raise ValueError("%s carries duplicate emails" % row_id)
    if any(not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value)
           for value in emails):
        raise ValueError("%s carries an invalid email" % row_id)
    if len(phones) != len(set(phones)) or any(
            not re.fullmatch(r"\d{3}-\d{3}-\d{4}", value)
            for value in phones):
        raise ValueError("%s carries an invalid phone" % row_id)
    if emails or phones:
        contact_sources = row.get("contact_sources") or []
        if not 1 <= len(contact_sources) <= 3 or not all(
                isinstance(url, str) and url.startswith("https://")
                for url in contact_sources):
            raise ValueError("%s lacks bounded HTTPS contact sources" % row_id)
        if row.get("contact_checked") != CHECKED:
            raise ValueError("%s has an undated contact" % row_id)
    elif row.get("contact_sources") or row.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" % row_id)
    if any(field in row for field in
           ("clergy", "bishop", "rector", "pastor")):
        raise ValueError("%s carries current personnel" % row_id)
    if any(char in json.dumps(row, ensure_ascii=False) for char in FORBIDDEN):
        raise ValueError("%s carries forbidden punctuation" % row_id)
    return row


def state_of(row_id):
    match = re.fullmatch(r"us-(in|mi)-[a-z0-9-]+", row_id or "")
    return match.group(1).upper() if match else None


def existing_rows():
    rows = list(read_json(INDEX).get("rows") or [])
    for path in sorted(BRANCH_DIR.glob("*.v1.json")):
        rows.extend(read_json(path).get("rows") or [])
    return rows


def check_ledger():
    ledger = read_json(LEDGER)
    if (
            ledger.get("v") != 1 or ledger.get("country") != "US" or
            ledger.get("states") != ["IN", "MI"] or
            ledger.get("checked") != CHECKED):
        raise ValueError("Indiana and Michigan candidate ledger is stale")
    expected = dict(COUNTS)
    expected["worship_bodies"] = TOTAL
    exact = (
        ("published_summary", expected),
        ("state_summary", STATE_COUNTS),
        ("type_summary", RANK_COUNTS),
        ("contact_summary", CONTACT_COUNTS),
        ("contact_value_summary", CONTACT_VALUES),
        ("held_summary", {"held_leads": 10, "held_bodies": 10}),
    )
    for field, value in exact:
        if ledger.get(field) != value:
            raise ValueError("candidate ledger %s is stale" % field)
    comparison = ledger.get("assembly_comparison") or {}
    observed = {key: comparison.get(key) for key in (
        "dated_listings", "current_matches",
        "held_stale_closed_or_duplicate", "current_bodies_omitted",
    )}
    if observed != {
            "dated_listings": 126, "current_matches": 116,
            "held_stale_closed_or_duplicate": 10,
            "current_bodies_omitted": 20,
    }:
        raise ValueError("Assembly comparison is stale")
    validate_sources(comparison, "Assembly comparison")

    audits = ledger.get("official_jurisdiction_audit") or []
    parents = [entry.get("parent") for entry in audits]
    if len(audits) != 34 or len(parents) != len(set(parents)):
        raise ValueError("jurisdiction audits are incomplete")
    if set(parents) != set(COUNTS) | ZERO_PARENTS:
        raise ValueError("jurisdiction audit parent set is stale")
    for entry in audits:
        parent = entry.get("parent")
        expected_count = COUNTS.get(parent, 0)
        if (
                entry.get("current_count") != expected_count or
                entry.get("published_count") != expected_count):
            raise ValueError("jurisdiction audit is stale for %s" % parent)

    candidates = ledger.get("candidates") or []
    statuses = Counter(entry.get("status") for entry in candidates)
    if len(candidates) != 10 or statuses != Counter({
            "hold-absent-current-roster": 8,
            "hold-legacy-absent-current-rosters": 1,
            "hold-duplicate-listing": 1,
    }):
        raise ValueError("held candidates are stale")
    candidate_ids = [entry.get("candidate_id") for entry in candidates]
    if None in candidate_ids or len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("candidate ids are duplicated")

    reconciliations = ledger.get("reconciliations") or []
    exclusions = ledger.get("contact_exclusions") or []
    sites = ledger.get("site_exclusions") or []
    if len(reconciliations) != 20 or len(exclusions) != 13 or sites:
        raise ValueError("ledger reconciliation or exclusions are stale")
    row_ids = {row["id"] for row in SOURCE_ROWS}
    contacts = {
        row["id"]: set(row.get("emails") or []) |
        set(row.get("phones") or []) for row in SOURCE_ROWS
    }
    for entry in reconciliations:
        if entry.get("row_id") not in row_ids:
            raise ValueError("reconciliation names an unknown row")
    for entry in exclusions:
        row_id = entry.get("row_id")
        if row_id not in row_ids or entry.get("value") in contacts[row_id]:
            raise ValueError("contact exclusion is invalid for %s" % row_id)
    for collection in (audits, candidates, reconciliations, exclusions, sites):
        for entry in collection:
            validate_sources(
                entry, entry.get("parent") or entry.get("candidate_id") or
                entry.get("row_id") or "ledger entry")
    if any(char in json.dumps(ledger, ensure_ascii=False)
           for char in FORBIDDEN):
        raise ValueError("candidate ledger carries forbidden punctuation")
    return ledger


def expected_without_external(mapping, field):
    result = Counter(mapping)
    for row in SOURCE_PAYLOAD["rows_by_parent"]["bulgarian-usa"]:
        key = state_of(row["id"]) if field == "state" else row[field]
        result[key] -= 1
    return +result


def summary(contributions):
    rows = [
        row for payload in contributions.values() for row in payload["rows"]
    ]
    return {
        "worship_bodies": len(rows),
        "parents": dict(sorted(Counter(
            row["parent"] for row in rows).items())),
        "states": dict(sorted(Counter(
            state_of(row["id"]) for row in rows).items())),
        "ranks": dict(sorted(Counter(
            row["rank"] for row in rows).items())),
        "with_body_site": sum(bool(row.get("site")) for row in rows),
        "with_email": sum(bool(row.get("emails")) for row in rows),
        "with_phone": sum(bool(row.get("phones")) for row in rows),
        "with_any_contact": sum(bool(
            row.get("emails") or row.get("phones")) for row in rows),
        "public_emails": sum(len(row.get("emails") or []) for row in rows),
        "public_phones": sum(len(row.get("phones") or []) for row in rows),
    }


def build(include_external=False):
    payload = read_json(SOURCE)
    if (
            payload.get("v") != 1 or payload.get("country") != "US" or
            payload.get("states") != ["IN", "MI"] or
            payload.get("checked") != CHECKED):
        raise ValueError("Indiana and Michigan source header is stale")
    groups = payload.get("rows_by_parent") or {}
    if set(groups) != set(COUNTS):
        raise ValueError("source parent assertions are stale")

    public_ids = {
        row.get("id") for row in read_json(INDEX).get("rows") or []
    }
    unknown = set(groups) - public_ids
    if unknown:
        raise ValueError("unknown parent ids: %s" % ", ".join(sorted(unknown)))
    prior = existing_rows()
    source_ids = {row.get("id") for row in SOURCE_ROWS}
    prior_by_id = {row.get("id"): row for row in prior if row.get("id")}
    prior_ids = set(prior_by_id) - source_ids
    prior_keys = {
        identity(row): row.get("id") for row in prior
        if row.get("id") not in source_ids and row.get("name")
    }

    seen_ids = set()
    seen_keys = set()
    ranks = Counter()
    states = Counter()
    contributions = {}
    for parent, source_rows in groups.items():
        if parent in EXTERNAL_PARENTS and not include_external:
            continue
        rows = []
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            state = state_of(row_id)
            if not state or row_id in seen_ids or row_id in prior_ids:
                raise ValueError("duplicate or invalid id: %s" % row_id)
            if row.get("parent") != parent or row.get("country") != "US":
                raise ValueError("%s is grouped incorrectly" % row_id)
            if row.get("kind") not in ("parish", "monastery"):
                raise ValueError("%s has an unsupported kind" % row_id)
            if row.get("kind") == "monastery" and row.get("rank") not in (
                    "Monastery", "Hermitage"):
                raise ValueError("%s has an invalid monastic rank" % row_id)
            for required in (
                    "rank", "name", "local", "dedication", "seat", "address"):
                if not row.get(required):
                    raise ValueError("%s lacks %s" % (row_id, required))
            if not isinstance(row["address"], list) or any(
                    not isinstance(line, str) or not line.strip()
                    for line in row["address"]):
                raise ValueError("%s carries an invalid address" % row_id)
            key = identity(row)
            if key in prior_keys:
                raise ValueError("%s duplicates existing row %s" %
                                 (row_id, prior_keys[key]))
            if key in seen_keys:
                raise ValueError("%s duplicates another contribution" % row_id)
            if row_id in prior_by_id and (
                    prior_by_id[row_id].get("parent") != parent or
                    identity(prior_by_id[row_id]) != key):
                raise ValueError("%s conflicts with its published row" % row_id)
            seen_ids.add(row_id)
            seen_keys.add(key)
            ranks[row["rank"]] += 1
            states[state] += 1
            rows.append(row)
        if len(rows) != COUNTS[parent]:
            raise ValueError("%s must contribute %d rows, found %d" %
                             (parent, COUNTS[parent], len(rows)))
        contributions[parent] = {
            "v": 1, "parent": parent, "country": "US", "rows": rows,
        }

    expected_total = TOTAL if include_external else (
        TOTAL - sum(COUNTS[parent] for parent in EXTERNAL_PARENTS))
    if len(seen_ids) != expected_total:
        raise ValueError("batch must contribute exactly %d rows" %
                         expected_total)
    expected_ranks = Counter(RANK_COUNTS)
    expected_states = Counter(STATE_COUNTS)
    if not include_external:
        expected_ranks = expected_without_external(RANK_COUNTS, "rank")
        expected_states = expected_without_external(
            STATE_COUNTS, "state")
    if ranks != expected_ranks:
        raise ValueError("rank counts do not match audit")
    if states != expected_states:
        raise ValueError("state counts do not match audit")

    result = summary(contributions)
    expected_contacts = dict(CONTACT_COUNTS)
    expected_values = dict(CONTACT_VALUES)
    if not include_external:
        external = SOURCE_PAYLOAD["rows_by_parent"]["bulgarian-usa"]
        expected_contacts["with_body_site"] -= sum(
            bool(row.get("site")) for row in external)
        expected_contacts["with_email"] -= sum(
            bool(row.get("emails")) for row in external)
        expected_contacts["with_phone"] -= sum(
            bool(row.get("phones")) for row in external)
        expected_contacts["with_any_contact"] -= sum(
            bool(row.get("emails") or row.get("phones")) for row in external)
        expected_values["public_emails"] -= sum(
            len(row.get("emails") or []) for row in external)
        expected_values["public_phones"] -= sum(
            len(row.get("phones") or []) for row in external)
    if {key: result[key] for key in expected_contacts} != expected_contacts:
        raise ValueError("contact counts do not match audit")
    if {key: result[key] for key in expected_values} != expected_values:
        raise ValueError("contact value counts do not match audit")
    check_ledger()
    return contributions


def build_all():
    return build(include_external=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        contributions = build_all()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("Indiana and Michigan directory check failed: %s" % exc,
              file=sys.stderr)
        return 1
    result = summary(contributions)
    if args.json:
        print(json.dumps(
            {"summary": result, "contributions": contributions},
            ensure_ascii=False, indent=2))
    else:
        print(
            "Indiana and Michigan directory check passed: %d bodies, "
            "%d parents, %d sites, %d email-bearing bodies, "
            "%d phone-bearing bodies" % (
                result["worship_bodies"], len(result["parents"]),
                result["with_body_site"], result["with_email"],
                result["with_phone"]))
        print("State totals: Indiana 47, Michigan 89; held leads: 10")
        print("Contacts: %d public emails and %d public phones" % (
            result["public_emails"], result["public_phones"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
