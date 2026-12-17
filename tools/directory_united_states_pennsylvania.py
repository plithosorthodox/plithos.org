#!/usr/bin/env python3
"""Validate Pennsylvania parish-scale United States directory rows.

Current competent jurisdiction rosters control publication. The dated
Assembly directory is retained only as a comparison and candidate source.
Search and map results support discovery or an address correction after the
body has been established by its canonical jurisdiction.

    python tools/directory_united_states_pennsylvania.py --check
"""

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DIRECTORY_INDEX = ROOT / "data" / "directory.v1.json"
SOURCE_DATA = ROOT / "tools" / "directory_united_states_pennsylvania.json"
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "united_states_pennsylvania.json"
)
OHIO_DATA = ROOT / "tools" / "directory_united_states_ohio.json"
WEST_VIRGINIA_MODULE = ROOT / "tools" / "directory_united_states.py"
CHECKED = "2026-11-28"
GOARCH_CONTACT_REVIEW_DATE = "2026-12-16"
EXPECTED_TOTAL = 216

EXPECTED_COUNTS = {
    "oca-western-pa": 36,
    "oca-eastern-pa": 31,
    "oca-romanian": 6,
    "oca-albanian": 2,
    "oca": 1,
    "antiochian-na": 19,
    "serbian-eastern": 13,
    "ru-eastern-america-rocor": 11,
    "romanian-americas": 2,
    "mp-parishes-usa": 7,
    "mk-america-canada": 1,
    "ge-north-america": 2,
    "ep-pittsburgh": 26,
    "ep-new-jersey": 7,
    "acrod": 32,
    "uoc-usa": 20,
}

FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"

_SOURCE_PAYLOAD = json.loads(SOURCE_DATA.read_text(encoding="utf-8"))
_SOURCE_ROWS = [
    row
    for rows in _SOURCE_PAYLOAD["rows_by_parent"].values()
    for row in rows
]

ENGLISH_NAMES = {row["id"]: row["name"] for row in _SOURCE_ROWS}
ENGLISH_SEATS = {
    row["seat"]: row["seat"] for row in _SOURCE_ROWS
}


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
        if out.get("contact_checked") not in {CHECKED, GOARCH_CONTACT_REVIEW_DATE}:
            raise ValueError("%s has an undated contact" % out.get("id"))
    elif out.get("contact_sources") or out.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" %
                         out.get("id"))

    for field in ("services", "languages"):
        values = out.get(field)
        if values is not None and (
                not isinstance(values, list) or
                not values or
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


def prior_state_rows():
    """Load the completed West Virginia and Ohio sources for duplicate checks."""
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

    ohio_payload = json.loads(OHIO_DATA.read_text(encoding="utf-8"))
    ohio = [
        row
        for rows in ohio_payload["rows_by_parent"].values()
        for row in rows
    ]
    return west_virginia + ohio


def check_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("country") != "US" or
            ledger.get("state") != "PA" or
            ledger.get("checked") != CHECKED):
        raise ValueError("Pennsylvania candidate ledger header is stale")

    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected:
        raise ValueError("Pennsylvania ledger count does not match source rows")

    comparison = ledger.get("assembly_comparison") or {}
    if comparison != {
            "dated_listings": 163,
            "current_matches": 155,
            "held_stale_or_unconfirmed": 8,
            "current_bodies_omitted": 61,
        }:
        raise ValueError("Pennsylvania Assembly comparison is stale")

    candidates = ledger.get("candidates") or []
    candidate_ids = [row.get("candidate_id") for row in candidates]
    required = {
        "us-pa-assembly-oca-wilkes-barre-holy-resurrection",
        "us-pa-assembly-goa-new-kensington-annunciation",
        "us-pa-assembly-acrod-huntingdon-epiphany",
        "us-pa-assembly-uoc-arnold-protection",
        "us-pa-assembly-uoc-smithmill-saint-vladimir",
        "us-pa-assembly-rocor-california-holy-trinity",
        "us-pa-assembly-rocor-erie-nativity",
        "us-pa-assembly-mp-palmerton-saint-george",
        "us-pa-rocor-california-holy-trinity-cemetery",
    }
    if (len(candidate_ids) != len(set(candidate_ids)) or
            not required.issubset(set(candidate_ids))):
        raise ValueError("Pennsylvania candidate ledger is incomplete")
    for candidate in candidates:
        sources = candidate.get("sources") or []
        if not sources or len(sources) > 3:
            raise ValueError("candidate %s has invalid sources" %
                             candidate.get("candidate_id"))
        if not all(url.startswith("https://") for url in sources):
            raise ValueError("candidate %s carries a non-HTTPS source" %
                             candidate.get("candidate_id"))

    audits = ledger.get("official_jurisdiction_audit") or []
    audited = {entry.get("parent") for entry in audits}
    if not set(EXPECTED_COUNTS).issubset(audited):
        raise ValueError("Pennsylvania jurisdiction audit is incomplete")
    decisions = ledger.get("decisions") or []
    if not any(item.get("row_id") == "us-pa-oca-socstm" and
               item.get("parent") == "oca" for item in decisions):
        raise ValueError("St Tikhon's direct OCA parent is undocumented")

    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError(
            "Pennsylvania candidate ledger carries forbidden punctuation")
    return ledger


def build():
    payload = json.loads(SOURCE_DATA.read_text(encoding="utf-8"))
    if (payload.get("v") != 1 or payload.get("country") != "US" or
            payload.get("state") != "PA" or
            payload.get("checked") != CHECKED):
        raise ValueError("Pennsylvania source data header is stale")
    source_groups = payload.get("rows_by_parent") or {}
    if set(source_groups) != set(EXPECTED_COUNTS):
        raise ValueError(
            "Pennsylvania parent assertions do not match source groups")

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
    for root_parent, source_rows in source_groups.items():
        rows = []
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            if (not row_id or row_id in all_ids or row_id in prior_ids or
                    not re.fullmatch(r"us-pa-[a-z0-9-]+", row_id)):
                raise ValueError("duplicate or invalid id: %s" % row_id)
            if row.get("parent") != root_parent:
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
            all_keys.add(key)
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

    total = sum(len(payload["rows"])
                for payload in contributions.values())
    if total != EXPECTED_TOTAL:
        raise ValueError(
            "Pennsylvania must contribute exactly %d rows" % EXPECTED_TOTAL)
    check_ledger()
    return contributions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", required=True)
    parser.parse_args()
    try:
        contributions = build()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory United States Pennsylvania: %s" % exc,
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
    print("Pennsylvania directory contributions: %d rows (%s)" %
          (EXPECTED_TOTAL, counts))
    print("Pennsylvania contact coverage: %d with a public contact, "
          "%d sites, %d emails, %d phones" %
          (with_contact, with_site, with_email, with_phone))
    print("Pennsylvania candidate ledger: checked")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
