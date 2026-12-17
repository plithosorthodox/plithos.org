#!/usr/bin/env python3
"""Validate standalone Colorado, Utah, and Wyoming Orthodox body rows.

Current competent jurisdiction rosters and current first-party body sources
control publication. Dated, historical, noncanonical, and ambiguous leads
remain in the candidate ledger for reconciliation.

    python tools/directory_united_states_mountain_west.py --check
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
SOURCE_DATA = ROOT / "tools" / "directory_united_states_mountain_west.json"
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "united_states_mountain_west.json"
)
CHECKED = "2026-11-28"
GOARCH_REVIEW_DATE = "2026-12-16"
EXPECTED_TOTAL = 56
EXPECTED_COUNTS = {
    "oca-west": 12,
    "oca-romanian": 3,
    "ep-denver": 22,
    "uoc-usa": 1,
    "antiochian-na": 12,
    "ru-western-america-rocor": 3,
    "serbian-western": 2,
    "ep-palestinian-jordanian-vicariate": 1,
}
EXPECTED_STATE_COUNTS = {"CO": 38, "UT": 11, "WY": 7}
EXPECTED_RANK_COUNTS = {
    "Church": 33,
    "Mission": 10,
    "Cathedral": 3,
    "Monastery": 2,
    "Parish": 2,
    "Chapel": 4,
    "Community": 1,
    "Retreat Center": 1,
}
EXPECTED_CONTACT_COUNTS = {
    "with_body_site": 44,
    "with_email": 49,
    "with_phone": 53,
    "with_any_contact": 54,
}
EXPECTED_NEW_PARENTS = {"ep-palestinian-jordanian-vicariate"}
CORRECTED_VISITOR_ADDRESSES = {
    "us-co-goarch-colorado-springs-archangel-michael": (
        ["2215 Horizon Dr, Colorado Springs, CO 80907"],
        ["2215 Paseo Rd.", "Colorado Springs, CO 80907"],
    ),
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
_PARENT_ROWS = list(_SOURCE_PAYLOAD["parent_definitions"].values())
_NAME_ROWS = _SOURCE_ROWS + _PARENT_ROWS
ENGLISH_NAMES = {row["id"]: row["name"] for row in _NAME_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in _NAME_ROWS}


def normalized(value):
    """Return a stable comparison key without changing published text."""
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def identity_key(row):
    """Return a duplicate key from name and address."""
    return (
        normalized(row.get("name")),
        normalized(re.sub(r"\s+\d{5}(?:-\d{4})?$", "", " ".join(row.get("address") or []))),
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
    if row.get("checked") not in {CHECKED, GOARCH_REVIEW_DATE}:
        raise ValueError("%s has a stale source check" % row_id)
    site = row.get("site")
    if site and not site.startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % row_id)
    emails = list(row.get("emails") or [])
    phones = list(row.get("phones") or [])
    if len(emails) != len({value.casefold() for value in emails}):
        raise ValueError("%s carries duplicate emails" % row_id)
    if any(
            not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value)
            for value in emails):
        raise ValueError("%s carries an invalid email" % row_id)
    if len(phones) != len(set(phones)) or any(
            len(re.sub(r"\D", "", value)) != 10 for value in phones):
        raise ValueError("%s carries an invalid phone" % row_id)
    if emails or phones:
        contact_sources = row.get("contact_sources") or []
        if not contact_sources or len(contact_sources) > 3 or not all(
                isinstance(url, str) and url.startswith("https://")
                for url in contact_sources):
            raise ValueError("%s lacks bounded HTTPS contact sources" % row_id)
        if row.get("contact_checked") not in {CHECKED, GOARCH_REVIEW_DATE}:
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


def check_parent_definitions(payload):
    """Validate the current GOARCH parent required by this batch."""
    definitions = payload.get("parent_definitions") or {}
    if set(definitions) != EXPECTED_NEW_PARENTS:
        raise ValueError("Mountain West external parent definitions are stale")
    row = clean(definitions["ep-palestinian-jordanian-vicariate"])
    if (
            row.get("parent") != "constantinople" or
            row.get("kind") != "diocese" or
            row.get("rank") != "Archiepiscopal Vicariate" or
            row.get("seat") != "Daly City, California"):
        raise ValueError("Palestinian-Jordanian Vicariate parent is malformed")
    return definitions


def parent_rows():
    """Return the validated parent row introduced by this batch."""
    definitions = check_parent_definitions(_SOURCE_PAYLOAD)
    return [clean(definitions[row_id]) for row_id in sorted(definitions)]


def check_ledger():
    """Confirm audits, holds, exclusions, and reconciliations."""
    ledger = read_json(CANDIDATE_LEDGER)
    if (
            ledger.get("v") != 1 or ledger.get("country") != "US" or
            ledger.get("states") != ["CO", "UT", "WY"] or
            ledger.get("checked") != CHECKED):
        raise ValueError("Mountain West candidate ledger header is stale")
    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected:
        raise ValueError("Mountain West ledger count does not match rows")
    if ledger.get("state_summary") != EXPECTED_STATE_COUNTS:
        raise ValueError("Mountain West state count is stale")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("Mountain West rank count is stale")
    if ledger.get("contact_summary") != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Mountain West contact count is stale")
    if ledger.get("held_summary") != {
            "held_bodies": 5, "scope_exclusions": 3}:
        raise ValueError("Mountain West held-body count is stale")
    comparison = ledger.get("assembly_comparison") or {}
    observed = {key: comparison.get(key) for key in (
        "secondary_listings", "current_matches",
        "held_stale_or_unconfirmed", "current_bodies_omitted",
    )}
    if observed != {
            "secondary_listings": 40,
            "current_matches": 38,
            "held_stale_or_unconfirmed": 2,
            "current_bodies_omitted": 13}:
        raise ValueError("Mountain West Assembly comparison is stale")
    validate_sources(comparison, "Mountain West Assembly comparison")
    prerequisites = ledger.get("integration_prerequisites") or []
    if (
            len(prerequisites) != 1 or
            prerequisites[0].get("id") not in EXPECTED_NEW_PARENTS):
        raise ValueError("Mountain West parent prerequisite is stale")
    validate_sources(prerequisites[0], prerequisites[0]["id"])
    audits = ledger.get("official_jurisdiction_audit") or []
    parents = [entry.get("parent") for entry in audits]
    if len(audits) != 22 or len(parents) != len(set(parents)):
        raise ValueError("Mountain West jurisdiction audits are incomplete")
    current = {
        entry.get("parent"): entry.get("current_count") for entry in audits
    }
    published = {
        entry.get("parent"): entry.get("published_count") for entry in audits
    }
    for parent, count in EXPECTED_COUNTS.items():
        if current.get(parent) != count or published.get(parent) != count:
            raise ValueError("Mountain West audit is stale for %s" % parent)
    required_zero = {
        "acrod", "serbian-eastern", "serbian-midwestern",
        "ru-eastern-america-rocor", "ru-mid-america-rocor",
        "mp-parishes-usa", "romanian-americas", "bulgarian-usa",
        "mk-america-canada", "ge-north-america",
        "ukraine-ocu", "albanian-americas", "ep-slavic-vicariate",
        "ep-mon-st-irene",
    }
    if len(required_zero) != 14 or any(
            current.get(parent) != 0 or published.get(parent) != 0
            for parent in required_zero):
        raise ValueError("Mountain West zero-result audit is incomplete")
    candidates = ledger.get("candidates") or []
    statuses = Counter(entry.get("status") for entry in candidates)
    if len(candidates) != 8 or statuses != Counter({
            "hold": 4,
            "published": 1,
            "exclude-noncanonical": 1,
            "exclude-scope": 2,
            }):
        raise ValueError("Mountain West held and excluded candidates are stale")
    candidate_ids = [entry.get("candidate_id") for entry in candidates]
    if None in candidate_ids or len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Mountain West candidate ids are duplicated")
    reconciliations = ledger.get("reconciliations") or []
    contact_exclusions = ledger.get("contact_exclusions") or []
    site_exclusions = ledger.get("site_exclusions") or []
    if len(reconciliations) != 9:
        raise ValueError("Mountain West reconciliations are stale")
    if len(contact_exclusions) != 11:
        raise ValueError("Mountain West contact exclusions are stale")
    if len(site_exclusions) != 4:
        raise ValueError("Mountain West site exclusions are stale")
    row_ids = {row["id"] for row in _SOURCE_ROWS}
    live_contacts = {
        row["id"]: set(row.get("emails") or []) |
        set(row.get("phones") or [])
        for row in _SOURCE_ROWS
    }
    live_sites = {row.get("site") for row in _SOURCE_ROWS if row.get("site")}
    for entry in reconciliations:
        if entry.get("row_id") not in row_ids:
            raise ValueError("Mountain West reconciliation names unknown row")
    for entry in contact_exclusions:
        row_id = entry.get("row_id")
        if row_id not in row_ids:
            raise ValueError("Mountain West contact exclusion names unknown row")
        if entry.get("value") in live_contacts[row_id]:
            raise ValueError("Mountain West excluded contact remains live")
    for entry in site_exclusions:
        if (
                entry.get("row_id") not in row_ids or
                entry.get("url") in live_sites):
            raise ValueError("Mountain West excluded site remains live")
    for collection in (
            audits, candidates, prerequisites, reconciliations,
            contact_exclusions, site_exclusions):
        for entry in collection:
            validate_sources(
                entry,
                entry.get("parent") or entry.get("candidate_id") or
                entry.get("row_id") or entry.get("id") or "ledger entry",
            )
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("Mountain West ledger carries forbidden punctuation")
    return ledger


def state_from_id(row_id):
    """Return the state token carried by a stable row id."""
    match = re.fullmatch(r"us-(co|ut|wy)-[a-z0-9-]+", row_id or "")
    return match.group(1).upper() if match else None


def build():
    """Return contributions grouped under their canonical parents."""
    payload = read_json(SOURCE_DATA)
    if (
            payload.get("v") != 1 or payload.get("country") != "US" or
            payload.get("states") != ["CO", "UT", "WY"] or
            payload.get("checked") != CHECKED):
        raise ValueError("Mountain West source data header is stale")
    groups = payload.get("rows_by_parent") or {}
    definitions = check_parent_definitions(payload)
    if set(groups) != set(EXPECTED_COUNTS):
        raise ValueError("Mountain West parent assertions do not match groups")
    public = read_json(DIRECTORY_INDEX)
    public_rows = public.get("rows") or []
    public_ids = {row.get("id") for row in public_rows}
    unknown_parents = set(groups) - public_ids - set(definitions)
    if unknown_parents:
        raise ValueError("unknown parent ids: %s" %
                         ", ".join(sorted(unknown_parents)))
    prior_keys = {
        identity_key(row) for row in public_rows
        if row.get("name") and row.get("address")
    }
    branch_rows = {}
    for parent in groups:
        path = BRANCH_DIR / (parent + ".v1.json")
        parent_rows = read_json(path).get("rows") if path.exists() else []
        branch_rows[parent] = parent_rows or []
    all_ids = set()
    all_keys = set()
    ranks = Counter()
    states = Counter()
    contributions = {}
    for parent, source_rows in groups.items():
        rows = []
        parish_ids = {parent}
        published_by_id = {
            item.get("id"): item for item in branch_rows[parent]
        }
        published_keys = {
            identity_key(item): item.get("id")
            for item in branch_rows[parent]
            if item.get("name") and item.get("address")
        }
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            state = state_from_id(row_id)
            if (
                    not state or row_id in all_ids or row_id in public_ids):
                raise ValueError("duplicate or invalid id: %s" % row_id)
            if row.get("parent") not in parish_ids or row.get("country") != "US":
                raise ValueError("%s is grouped under wrong parent" % row_id)
            if row.get("kind") not in {"parish", "monastery"}:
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
            if key in prior_keys or key in all_keys:
                raise ValueError("%s duplicates a published body" % row_id)
            if (
                    row_id in published_by_id and
                    identity_key(published_by_id[row_id]) != key and
                    (published_by_id[row_id].get("address"), row["address"])
                    != CORRECTED_VISITOR_ADDRESSES.get(row_id)):
                raise ValueError("%s conflicts with its published id" % row_id)
            if row_id not in published_by_id and key in published_keys:
                raise ValueError("%s duplicates published row %s" %
                                 (row_id, published_keys[key]))
            all_ids.add(row_id)
            parish_ids.add(row_id)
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
        raise ValueError("Mountain West must contribute exactly %d rows" %
                         EXPECTED_TOTAL)
    if dict(ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("Mountain West rank counts do not match audit")
    if dict(states) != EXPECTED_STATE_COUNTS:
        raise ValueError("Mountain West state counts do not match audit")
    result = summary(contributions)
    observed_contacts = {
        key: result[key] for key in EXPECTED_CONTACT_COUNTS
    }
    if observed_contacts != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Mountain West contact counts do not match audit")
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
        "with_body_site": sum(bool(row.get("site")) for row in rows),
        "with_email": sum(bool(row.get("emails")) for row in rows),
        "with_phone": sum(bool(row.get("phones")) for row in rows),
        "with_any_contact": sum(bool(
            row.get("emails") or row.get("phones")) for row in rows),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        contributions = build()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("Mountain West directory check failed: %s" % exc,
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
            "Mountain West directory check passed: %d bodies, %d parents, "
            "%d sites, %d emails, %d phones" % (
                result["worship_bodies"], len(result["parents"]),
                result["with_body_site"], result["with_email"],
                result["with_phone"],
            )
        )
        print("State totals: " + ", ".join(f"{state} {count}" for state, count in EXPECTED_STATE_COUNTS.items()))
        print("Held current-status leads: 5; scope exclusions: 3")
        print("Palestinian-Jordanian Vicariate parent definition verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
