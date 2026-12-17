#!/usr/bin/env python3
"""Validate Maryland parish-scale United States directory rows.

Current competent jurisdiction rosters control publication. The dated
Assembly directory is retained only as a comparison and candidate source.
Search and map results support discovery or address reconciliation after the
body has been established by its canonical jurisdiction.

    python tools/directory_united_states_maryland.py --check
"""

import argparse
import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DIRECTORY_INDEX = ROOT / "data" / "directory.v1.json"
SOURCE_DATA = ROOT / "tools" / "directory_united_states_maryland.json"
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "united_states_maryland.json"
)
OHIO_DATA = ROOT / "tools" / "directory_united_states_ohio.json"
PENNSYLVANIA_DATA = (
    ROOT / "tools" / "directory_united_states_pennsylvania.json"
)
WEST_VIRGINIA_MODULE = ROOT / "tools" / "directory_united_states.py"
CHECKED = "2026-11-28"
GOARCH_REVIEW_DATE = "2026-12-16"
EXPECTED_TOTAL = 40

EXPECTED_COUNTS = {
    "oca-washington": 6,
    "oca-romanian": 1,
    "ep-new-jersey": 14,
    "antiochian-na": 7,
    "serbian-eastern": 1,
    "ru-eastern-america-rocor": 3,
    "uoc-usa": 4,
    "acrod": 2,
    "mp-parishes-usa": 2,
}

EXPECTED_RANK_COUNTS = {
    "Church": 28,
    "Parish": 2,
    "Cathedral": 2,
    "Mission": 3,
    "Chapel": 3,
    "Cemetery Chapel": 1,
    "Worship Site": 1,
}

REQUIRED_AUDIT_PARENTS = {
    "oca-washington",
    "oca-romanian",
    "oca",
    "ep-new-jersey",
    "antiochian-na",
    "serbian-eastern",
    "ru-eastern-america-rocor",
    "ru-mid-america-rocor",
    "uoc-usa",
    "acrod",
    "mp-parishes-usa",
    "romanian-americas",
    "bulgarian-usa",
    "ge-north-america",
    "mk-america-canada",
    "ukraine-ocu",
    "albanian-americas",
}

REQUIRED_CANDIDATES = {
    "us-md-assembly-georgian-rockville-saint-tamar",
    "us-md-georgian-union-bridge-saint-sidonia",
    "us-md-georgian-holy-spirit-monastery",
    "us-md-uoc-baltimore-saint-michael-site",
}

FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"

_SOURCE_PAYLOAD = json.loads(SOURCE_DATA.read_text(encoding="utf-8"))
_SOURCE_ROWS = [
    row
    for rows in _SOURCE_PAYLOAD["rows_by_parent"].values()
    for row in rows
]

ENGLISH_NAMES = {row["id"]: row["name"] for row in _SOURCE_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in _SOURCE_ROWS}


def normalized(value):
    """Return a stable comparison key without changing published text."""
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def identity_key(row):
    address = " ".join(row.get("address") or [])
    return normalized(row.get("name")), normalized(address)


def clean(row):
    out = {
        key: value for key, value in row.items()
        if value not in (None, "", [])
    }
    out.setdefault("checked", CHECKED)

    sources = list(out.get("sources") or [])
    if not sources or len(sources) > 3:
        raise ValueError("%s must cite one to three sources" % out.get("id"))
    if not all(str(url).startswith("https://") for url in sources):
        raise ValueError("%s carries a non-HTTPS source" % out.get("id"))
    out["sources"] = sources
    out["cite"] = list(sources)

    site = out.get("site")
    if site and not site.startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % out.get("id"))

    emails = list(out.get("emails") or [])
    phones = list(out.get("phones") or [])
    if len(emails) != len(set(address.lower() for address in emails)):
        raise ValueError("%s carries duplicate emails" % out.get("id"))
    if any("@" not in address or address != address.strip()
           for address in emails):
        raise ValueError("%s carries an invalid email" % out.get("id"))
    if len(phones) != len(set(phones)) or any(
            not phone.strip() for phone in phones):
        raise ValueError("%s carries an invalid phone" % out.get("id"))
    if any(address.lower() == "yearbook@oca.org" for address in emails):
        raise ValueError("%s carries the generic OCA yearbook email" %
                         out.get("id"))

    has_contacts = bool(emails or phones)
    if has_contacts:
        contact_sources = list(out.get("contact_sources") or [])
        if not contact_sources or len(contact_sources) > 3:
            raise ValueError("%s lacks bounded contact sources" %
                             out.get("id"))
        if not all(url.startswith("https://") for url in contact_sources):
            raise ValueError("%s carries a non-HTTPS contact source" %
                             out.get("id"))
        if out.get("contact_checked") not in {CHECKED, GOARCH_REVIEW_DATE}:
            raise ValueError("%s has an undated contact" % out.get("id"))
    elif out.get("contact_sources") or out.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" %
                         out.get("id"))

    for field in ("services", "languages"):
        values = out.get(field)
        if values is not None and (
                not isinstance(values, list) or not values or
                any(not isinstance(value, str) or not value.strip()
                    for value in values)):
            raise ValueError("%s carries an invalid %s list" %
                             (out.get("id"), field))

    founded = out.get("founded")
    if founded is not None:
        valid = (
            isinstance(founded, str) and bool(founded.strip())
        ) or (
            isinstance(founded, list) and bool(founded) and
            all(isinstance(value, str) and value.strip()
                for value in founded)
        )
        if not valid:
            raise ValueError("%s carries an invalid founding statement" %
                             out.get("id"))

    if any(field in out for field in
           ("clergy", "bishop", "rector", "pastor")):
        raise ValueError("%s carries current personnel" % out.get("id"))

    text = json.dumps(out, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("%s carries forbidden punctuation" % out.get("id"))
    return out


def rows_from_source(path):
    payload = json.loads(path.read_text(encoding="utf-8"))
    return [
        row
        for rows in payload["rows_by_parent"].values()
        for row in rows
    ]


def prior_state_rows():
    """Load completed West Virginia, Ohio, and Pennsylvania state sources."""
    spec = importlib.util.spec_from_file_location(
        "_directory_united_states_wv", WEST_VIRGINIA_MODULE)
    if spec is None or spec.loader is None:
        raise ValueError("cannot load West Virginia directory module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    west_virginia = [
        row
        for payload in module.build().values()
        for row in payload["rows"]
    ]
    return (
        west_virginia +
        rows_from_source(OHIO_DATA) +
        rows_from_source(PENNSYLVANIA_DATA)
    )


def ledger_sources(entry):
    sources = entry.get("sources") or []
    if not sources or len(sources) > 3:
        raise ValueError("ledger entry lacks one to three sources")
    if not all(url.startswith("https://") for url in sources):
        raise ValueError("ledger entry carries a non-HTTPS source")


def check_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("country") != "US" or
            ledger.get("state") != "MD" or
            ledger.get("checked") != CHECKED):
        raise ValueError("Maryland candidate ledger header is stale")

    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected:
        raise ValueError("Maryland ledger count does not match source rows")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("Maryland ledger type count is stale")

    comparison = ledger.get("assembly_comparison") or {}
    if comparison != {
            "dated_listings": 35,
            "current_matches": 34,
            "held_stale_or_unconfirmed": 1,
            "current_bodies_omitted": 2,
        }:
        raise ValueError("Maryland Assembly comparison is stale")

    by_jurisdiction = ledger.get("assembly_by_jurisdiction") or []
    totals = {
        field: sum(entry.get(field, 0) for entry in by_jurisdiction)
        for field in comparison
    }
    if totals != comparison:
        raise ValueError("Maryland Assembly jurisdiction totals disagree")

    audits = ledger.get("official_jurisdiction_audit") or []
    audited = {entry.get("parent") for entry in audits}
    if not REQUIRED_AUDIT_PARENTS.issubset(audited):
        raise ValueError("Maryland jurisdiction audit is incomplete")
    current_counts = {
        entry.get("parent"): entry.get("published_count", entry.get("current_count"))
        for entry in audits
    }
    for parent, expected_count in EXPECTED_COUNTS.items():
        if current_counts.get(parent) != expected_count:
            raise ValueError("Maryland audit count is stale for %s" % parent)
    for entry in audits:
        ledger_sources(entry)

    candidates = ledger.get("candidates") or []
    candidate_ids = [entry.get("candidate_id") for entry in candidates]
    if (len(candidate_ids) != len(set(candidate_ids)) or
            not REQUIRED_CANDIDATES.issubset(set(candidate_ids))):
        raise ValueError("Maryland candidate ledger is incomplete")
    for entry in candidates:
        ledger_sources(entry)

    decisions = ledger.get("decisions") or []
    decision_rows = {entry.get("row_id") for entry in decisions}
    required_decisions = {
        "us-md-acrod-0056",
        "us-md-uoc-whaleyville-holy-trinity",
        "us-md-rocor-126",
        "us-md-oca-ro-potsam",
        "us-md-mp-saints-peter-paul-chapel",
    }
    if not required_decisions.issubset(decision_rows):
        raise ValueError("Maryland reconciliation decisions are incomplete")
    for entry in decisions:
        ledger_sources(entry)

    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError(
            "Maryland candidate ledger carries forbidden punctuation")
    return ledger


def build():
    payload = json.loads(SOURCE_DATA.read_text(encoding="utf-8"))
    if (payload.get("v") != 1 or payload.get("country") != "US" or
            payload.get("state") != "MD" or
            payload.get("checked") != CHECKED):
        raise ValueError("Maryland source data header is stale")
    source_groups = payload.get("rows_by_parent") or {}
    if set(source_groups) != set(EXPECTED_COUNTS):
        raise ValueError("Maryland parent assertions do not match source groups")

    public = json.loads(DIRECTORY_INDEX.read_text(encoding="utf-8"))
    public_rows = public.get("rows") or []
    public_ids = {row.get("id") for row in public_rows}
    missing_parents = set(source_groups) - public_ids
    if missing_parents:
        raise ValueError("unknown parent ids: %s" %
                         ", ".join(sorted(missing_parents)))

    prior_rows = public_rows + prior_state_rows()
    prior_ids = {row.get("id") for row in prior_rows}
    prior_keys = {
        identity_key(row)
        for row in prior_rows
        if row.get("name") and row.get("address")
    }

    contributions = {}
    all_ids = set()
    all_keys = set()
    all_ranks = Counter()
    for root_parent, source_rows in source_groups.items():
        rows = []
        branch_ids = {root_parent}
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            if (not row_id or row_id in all_ids or row_id in prior_ids or
                    not re.fullmatch(r"us-md-[a-z0-9-]+", row_id)):
                raise ValueError("duplicate or invalid id: %s" % row_id)
            if row.get("parent") not in branch_ids:
                raise ValueError("%s is grouped under the wrong parent" %
                                 row_id)
            if row.get("country") != "US":
                raise ValueError("%s is grouped under the wrong country" %
                                 row_id)
            if row.get("kind") not in {"parish", "monastery"}:
                raise ValueError("%s has an unsupported kind" % row_id)
            for required in (
                    "rank", "name", "local", "dedication", "seat", "address"):
                if not row.get(required):
                    raise ValueError("%s lacks %s" % (row_id, required))
            if not isinstance(row["address"], list) or any(
                    not isinstance(line, str) or not line.strip()
                    for line in row["address"]):
                raise ValueError("%s carries an invalid address" % row_id)

            key = identity_key(row)
            if key in prior_keys or key in all_keys:
                raise ValueError(
                    "%s duplicates a published or completed state body" %
                    row_id)
            all_ids.add(row_id)
            branch_ids.add(row_id)
            all_keys.add(key)
            all_ranks[row["rank"]] += 1
            rows.append(row)

        expected = EXPECTED_COUNTS[root_parent]
        if len(rows) != expected:
            raise ValueError("%s must contribute %d rows, found %d" %
                             (root_parent, expected, len(rows)))
        contributions[root_parent] = {
            "v": 1,
            "parent": root_parent,
            "country": "US",
            "rows": rows,
        }

    total = sum(len(group["rows"]) for group in contributions.values())
    if total != EXPECTED_TOTAL:
        raise ValueError(
            "Maryland must contribute exactly %d rows" % EXPECTED_TOTAL)
    if dict(all_ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("Maryland rank counts do not match the audit")
    check_ledger()
    return contributions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", required=True)
    parser.parse_args()
    try:
        contributions = build()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory United States Maryland: %s" % exc,
              file=sys.stderr)
        return 1

    rows = [
        row
        for payload in contributions.values()
        for row in payload["rows"]
    ]
    counts = ", ".join(
        "%s=%d" % (parent, len(payload["rows"]))
        for parent, payload in contributions.items()
    )
    with_site = sum(1 for row in rows if row.get("site"))
    with_email = sum(1 for row in rows if row.get("emails"))
    with_phone = sum(1 for row in rows if row.get("phones"))
    with_contact = sum(
        1 for row in rows if row.get("emails") or row.get("phones")
    )
    print("Maryland directory contributions: %d rows (%s)" %
          (EXPECTED_TOTAL, counts))
    print("Maryland contact coverage: %d with a public contact, "
          "%d sites, %d emails, %d phones" %
          (with_contact, with_site, with_email, with_phone))
    print("Maryland Assembly reconciliation: 35 dated, 34 current, "
          "1 held, 2 current omissions")
    print("Maryland candidate ledger: checked")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
