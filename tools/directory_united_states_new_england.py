#!/usr/bin/env python3
"""Validate the standalone New England Orthodox directory rows.

Current competent jurisdiction rosters and current first-party body sources
control publication. Stale, moved, merged, and duplicate leads remain in the
candidate ledger for reconciliation.

    python tools/directory_united_states_new_england.py --check
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DIRECTORY_INDEX = ROOT / "data" / "directory.v1.json"
BRANCH_DIR = ROOT / "data" / "directory"
SOURCE_DATA = ROOT / "tools" / "directory_united_states_new_england.json"
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "united_states_new_england.json"
)
CHECKED = "2026-11-28"
STATES = ["CT", "MA", "ME", "NH", "RI", "VT"]
EXPECTED_TOTAL = 160
EXPECTED_COUNTS = {
    "acrod": 3,
    "albanian-americas": 1,
    "antiochian-na": 13,
    "bulgarian-usa": 3,
    "ep-boston": 73,
    "mp-parishes-usa": 2,
    "oca-albanian": 5,
    "oca-new-england": 27,
    "oca-romanian": 5,
    "romanian-americas": 4,
    "ru-eastern-america-rocor": 17,
    "serbian-eastern": 2,
    "uoc-usa": 5,
}
EXPECTED_STATE_COUNTS = {
    "CT": 48, "MA": 74, "ME": 11, "NH": 15, "RI": 7, "VT": 5,
}
EXPECTED_RANK_COUNTS = {
    "Cathedral": 8,
    "Chapel": 2,
    "Church": 132,
    "Mission": 10,
    "Monastery": 2,
    "Parish": 6,
}
EXPECTED_CONTACT_COUNTS = {
    "with_body_site": 142,
    "with_email": 117,
    "with_phone": 156,
    "with_any_contact": 158,
}
EXPECTED_CONTACT_VALUES = {"public_emails": 228, "public_phones": 247}
EXPECTED_ZERO_PARENTS = {
    "oca-bulgarian", "oca-west", "ep-denver", "ep-san-francisco",
    "serbian-midwestern", "serbian-western", "ru-mid-america-rocor",
    "ru-western-america-rocor", "mk-america-canada",
    "ge-north-america", "ukraine-ocu", "ep-slavic-vicariate",
    "ep-mon-st-irene", "ep-mon-alabama",
    "ep-palestinian-jordanian-vicariate",
}
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"


def read_json(path):
    """Read strict UTF-8 JSON and reject a lossy round trip."""
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    if text.encode("utf-8") != raw:
        raise ValueError("%s is not stable UTF-8" % path.name)
    return json.loads(text)


_SOURCE_PAYLOAD = read_json(SOURCE_DATA)
_SOURCE_ROWS = [
    row for group in _SOURCE_PAYLOAD["rows_by_parent"].values()
    for row in group
]
ENGLISH_NAMES = {row["id"]: row["name"] for row in _SOURCE_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in _SOURCE_ROWS}


def normalized(value):
    """Return a stable comparison key without altering published text."""
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def identity_key(row):
    """Return a duplicate key from name, seat, and address."""
    return (
        normalized(row.get("name")),
        normalized(row.get("seat")),
        normalized(" ".join(row.get("address") or [])),
    )


def validate_sources(entry, label):
    """Require a bounded HTTPS source bundle."""
    sources = entry.get("sources") or []
    if not sources or len(sources) > 3:
        raise ValueError("%s must cite one to three sources" % label)
    if not all(
            isinstance(url, str) and url.startswith("https://")
            for url in sources):
        raise ValueError("%s carries a non-HTTPS source" % label)
    return list(sources)


def clean(source):
    """Validate and copy one publication row."""
    row = {
        key: value for key, value in source.items()
        if value not in (None, "", [])
    }
    row_id = row.get("id") or "unnamed row"
    row["sources"] = validate_sources(row, row_id)
    row["cite"] = list(row["sources"])
    if row.get("checked") != CHECKED:
        raise ValueError("%s has a stale source check" % row_id)
    site = row.get("site")
    if site and not site.startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % row_id)
    emails = list(row.get("emails") or [])
    phones = list(row.get("phones") or [])
    if len(emails) != len({value.casefold() for value in emails}):
        raise ValueError("%s carries duplicate emails" % row_id)
    if any(
            not re.fullmatch(
                r"[A-Za-z0-9][A-Za-z0-9.!#$%&'*+\-=?^_`{|}~]*@"
                r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}", value)
            for value in emails):
        raise ValueError("%s carries an invalid email" % row_id)
    if len(phones) != len(set(phones)) or any(
            not re.fullmatch(r"\d{3}-\d{3}-\d{4}", value)
            for value in phones):
        raise ValueError("%s carries an invalid phone" % row_id)
    if emails or phones:
        contact_sources = row.get("contact_sources") or []
        if not contact_sources or len(contact_sources) > 3 or not all(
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
    text = json.dumps(row, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("%s carries forbidden punctuation" % row_id)
    return row


def state_from_id(row_id):
    """Return the state token carried by a stable row id."""
    match = re.fullmatch(
        r"us-(ct|ma|me|nh|ri|vt)-[a-z0-9-]+", row_id or "")
    return match.group(1).upper() if match else None


def existing_rows():
    """Return all rows already present in root and branch datasets."""
    rows = list(read_json(DIRECTORY_INDEX).get("rows") or [])
    for path in sorted(BRANCH_DIR.glob("*.v1.json")):
        rows.extend(read_json(path).get("rows") or [])
    return rows


def check_ledger():
    """Confirm roster audits, held leads, and reconciliations."""
    ledger = read_json(CANDIDATE_LEDGER)
    if (
            ledger.get("v") != 1 or ledger.get("country") != "US" or
            ledger.get("states") != STATES or
            ledger.get("checked") != CHECKED):
        raise ValueError("New England candidate ledger is stale")
    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected:
        raise ValueError("candidate ledger publication count is stale")
    if ledger.get("state_summary") != EXPECTED_STATE_COUNTS:
        raise ValueError("candidate ledger state count is stale")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("candidate ledger rank count is stale")
    if ledger.get("contact_summary") != EXPECTED_CONTACT_COUNTS:
        raise ValueError("candidate ledger contact count is stale")
    if ledger.get("contact_value_summary") != EXPECTED_CONTACT_VALUES:
        raise ValueError("candidate ledger contact values are stale")
    if ledger.get("held_summary") != {"held_bodies": 9}:
        raise ValueError("candidate ledger held count is stale")

    comparison = ledger.get("assembly_comparison") or {}
    observed = {key: comparison.get(key) for key in (
        "dated_listings", "current_matches",
        "held_stale_closed_or_duplicate", "current_bodies_omitted",
    )}
    if observed != {
            "dated_listings": 161,
            "current_matches": 152,
            "held_stale_closed_or_duplicate": 9,
            "current_bodies_omitted": 8,
    }:
        raise ValueError("Assembly comparison is stale")
    validate_sources(comparison, "Assembly comparison")
    state_results = comparison.get("state_results") or []
    if len(state_results) != len(STATES):
        raise ValueError("Assembly state comparisons are incomplete")
    expected_state_comparison = {
        "CT": (50, 47, 3, 1),
        "MA": (73, 70, 3, 4),
        "ME": (10, 10, 0, 1),
        "NH": (16, 15, 1, 0),
        "RI": (8, 7, 1, 0),
        "VT": (4, 3, 1, 2),
    }
    for entry in state_results:
        state = entry.get("state")
        values = (
            entry.get("dated_listings"), entry.get("current_matches"),
            entry.get("held"), entry.get("omitted"),
        )
        if expected_state_comparison.get(state) != values:
            raise ValueError("Assembly state comparison is stale for %s" %
                             state)
        if values[0] - values[2] + values[3] != EXPECTED_STATE_COUNTS[state]:
            raise ValueError("Assembly reconciliation does not balance")
        validate_sources(entry, "Assembly %s comparison" % state)

    audits = ledger.get("official_jurisdiction_audit") or []
    parents = [entry.get("parent") for entry in audits]
    if len(parents) != len(set(parents)):
        raise ValueError("jurisdiction audits contain duplicate parents")
    current = {
        entry.get("parent"): entry.get("current_count") for entry in audits
    }
    published = {
        entry.get("parent"): entry.get("published_count") for entry in audits
    }
    if set(current) != set(EXPECTED_COUNTS) | EXPECTED_ZERO_PARENTS:
        raise ValueError("jurisdiction audits are incomplete")
    for parent, count in EXPECTED_COUNTS.items():
        if current.get(parent) != count or published.get(parent) != count:
            raise ValueError("jurisdiction audit is stale for %s" % parent)
    if any(
            current.get(parent) != 0 or published.get(parent) != 0
            for parent in EXPECTED_ZERO_PARENTS):
        raise ValueError("zero-result jurisdiction audits are incomplete")

    candidates = ledger.get("candidates") or []
    statuses = Counter(entry.get("status") for entry in candidates)
    if len(candidates) != 9 or statuses != Counter({
            "hold-absent-current-roster": 6,
            "hold-merged": 1,
            "hold-moved": 1,
            "hold-superseded-duplicate": 1,
    }):
        raise ValueError("candidate ledger decisions are stale")
    candidate_ids = [entry.get("candidate_id") for entry in candidates]
    if None in candidate_ids or len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("candidate ids are duplicated")

    reconciliations = ledger.get("reconciliations") or []
    contact_exclusions = ledger.get("contact_exclusions") or []
    site_exclusions = ledger.get("site_exclusions") or []
    if len(reconciliations) != 12:
        raise ValueError("reconciliations are stale")
    row_ids = {row["id"] for row in _SOURCE_ROWS}
    no_contact_ids = {
        row["id"] for row in _SOURCE_ROWS
        if not row.get("emails") and not row.get("phones")
    }
    no_site_ids = {
        row["id"] for row in _SOURCE_ROWS if not row.get("site")
    }
    if {entry.get("row_id") for entry in contact_exclusions} != no_contact_ids:
        raise ValueError("contact exclusions are stale")
    if {entry.get("row_id") for entry in site_exclusions} != no_site_ids:
        raise ValueError("site exclusions are stale")
    for entry in reconciliations + contact_exclusions + site_exclusions:
        if entry.get("row_id") not in row_ids:
            raise ValueError("ledger entry names an unknown row")
    for collection in (
            audits, candidates, reconciliations,
            contact_exclusions, site_exclusions):
        for entry in collection:
            validate_sources(
                entry,
                entry.get("parent") or entry.get("candidate_id") or
                entry.get("row_id") or "ledger entry",
            )
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("candidate ledger carries forbidden punctuation")
    return ledger


def build():
    """Return contributions grouped under canonical parents."""
    payload = read_json(SOURCE_DATA)
    if (
            payload.get("v") != 1 or payload.get("country") != "US" or
            payload.get("states") != STATES or
            payload.get("checked") != CHECKED):
        raise ValueError("New England source data header is stale")
    groups = payload.get("rows_by_parent") or {}
    if set(groups) != set(EXPECTED_COUNTS):
        raise ValueError("parent assertions do not match source groups")

    public = read_json(DIRECTORY_INDEX)
    public_ids = {row.get("id") for row in public.get("rows") or []}
    unknown_parents = set(groups) - public_ids
    if unknown_parents:
        raise ValueError("unknown parent ids: %s" %
                         ", ".join(sorted(unknown_parents)))
    prior = existing_rows()
    source_ids = {row.get("id") for row in _SOURCE_ROWS}
    prior_by_id = {row.get("id"): row for row in prior if row.get("id")}
    prior_ids = set(prior_by_id) - source_ids
    prior_keys = {
        identity_key(row): row.get("id") for row in prior
        if row.get("id") not in source_ids and row.get("name")
    }

    all_ids = set()
    all_keys = set()
    ranks = Counter()
    states = Counter()
    contributions = {}
    for parent, source_rows in groups.items():
        rows = []
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            state = state_from_id(row_id)
            if not state or row_id in all_ids or row_id in prior_ids:
                raise ValueError("duplicate or invalid id: %s" % row_id)
            if row.get("parent") != parent or row.get("country") != "US":
                raise ValueError("%s is grouped under wrong parent" % row_id)
            if row.get("kind") != "parish":
                raise ValueError("%s has an unsupported kind" % row_id)
            for required in (
                    "rank", "name", "local", "dedication", "seat",
                    "address"):
                if not row.get(required):
                    raise ValueError("%s lacks %s" % (row_id, required))
            if not isinstance(row["address"], list) or any(
                    not isinstance(line, str) or not line.strip()
                    for line in row["address"]):
                raise ValueError("%s carries an invalid address" % row_id)
            key = identity_key(row)
            if key in prior_keys:
                raise ValueError("%s duplicates existing row %s" %
                                 (row_id, prior_keys[key]))
            if key in all_keys:
                raise ValueError("%s duplicates another contribution" % row_id)
            if row_id in prior_by_id and (
                    prior_by_id[row_id].get("parent") != parent or
                    identity_key(prior_by_id[row_id]) != key):
                raise ValueError("%s conflicts with its published row" % row_id)
            all_ids.add(row_id)
            all_keys.add(key)
            ranks[row["rank"]] += 1
            states[state] += 1
            rows.append(row)
        if len(rows) != EXPECTED_COUNTS[parent]:
            raise ValueError("%s must contribute %d rows, found %d" %
                             (parent, EXPECTED_COUNTS[parent], len(rows)))
        contributions[parent] = {
            "v": 1,
            "parent": parent,
            "country": "US",
            "rows": rows,
        }

    if len(all_ids) != EXPECTED_TOTAL:
        raise ValueError("batch must contribute exactly %d rows" %
                         EXPECTED_TOTAL)
    if dict(ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("rank counts do not match audit")
    if dict(states) != EXPECTED_STATE_COUNTS:
        raise ValueError("state counts do not match audit")
    result = summary(contributions)
    if ({key: result[key] for key in EXPECTED_CONTACT_COUNTS} !=
            EXPECTED_CONTACT_COUNTS):
        raise ValueError("contact counts do not match audit")
    if ({key: result[key] for key in EXPECTED_CONTACT_VALUES} !=
            EXPECTED_CONTACT_VALUES):
        raise ValueError("contact value counts do not match audit")
    check_ledger()
    return contributions


def summary(contributions):
    """Return concise publication and contact coverage totals."""
    rows = [
        row for payload in contributions.values() for row in payload["rows"]
    ]
    return {
        "worship_bodies": len(rows),
        "parents": dict(sorted(Counter(
            row["parent"] for row in rows).items())),
        "states": dict(sorted(Counter(
            state_from_id(row["id"]) for row in rows).items())),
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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        contributions = build()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("New England directory check failed: %s" % exc,
              file=sys.stderr)
        return 1
    result = summary(contributions)
    if args.json:
        print(json.dumps({
            "summary": result,
            "contributions": contributions,
        }, ensure_ascii=False, indent=2))
    else:
        print(
            "New England directory check passed: %d bodies, %d parents, "
            "%d sites, %d email-bearing bodies, %d phone-bearing bodies" % (
                result["worship_bodies"], len(result["parents"]),
                result["with_body_site"], result["with_email"],
                result["with_phone"],
            )
        )
        print("State totals: CT 48, MA 74, ME 11, NH 15, RI 7, VT 5; "
              "held bodies: 9")
        print("Contacts: %d public emails and %d public phones" % (
            result["public_emails"], result["public_phones"],
        ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
