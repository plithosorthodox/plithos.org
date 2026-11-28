#!/usr/bin/env python3
"""Validate Ohio parish-scale contributions for the United States directory.

The source payload is deliberately separate from the shared directory. Every
published body is established by a current competent jurisdiction roster.
Search and map results supply an address only where the jurisdiction publishes
the body but not its street address.

    python tools/directory_united_states_ohio.py --check
"""

import argparse
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DIRECTORY_INDEX = ROOT / "data" / "directory.v1.json"
SOURCE_DATA = ROOT / "tools" / "directory_united_states_ohio.json"
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" / "united_states_ohio.json"
)
CHECKED = "2026-11-28"
EXPECTED_TOTAL = 107
EXTERNAL_PARENTS = {"bulgarian-usa"}

EXPECTED_COUNTS = {
    "acrod": 5,
    "ep-pittsburgh": 23,
    "antiochian-na": 10,
    "oca-albanian": 1,
    "oca-bulgarian": 5,
    "oca-midwest": 21,
    "oca-romanian": 6,
    "oca-western-pa": 3,
    "ru-mid-america-rocor": 5,
    "serbian-eastern": 14,
    "serbian-midwestern": 1,
    "romanian-americas": 1,
    "uoc-usa": 5,
    "bulgarian-usa": 2,
    "mp-parishes-usa": 1,
    "mk-america-canada": 4,
}

FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"

_SOURCE_PAYLOAD = json.loads(SOURCE_DATA.read_text(encoding="utf-8"))
_SOURCE_ROWS = [
    row for rows in _SOURCE_PAYLOAD["rows_by_parent"].values() for row in rows
]
SEAT_OVERRIDES = {
    "us-oh-antiochian-n-royalton-st-matthew": "North Royalton",
    "us-oh-macedonian-green-saint-nikola": "North Canton",
    "us-oh-oca-amsasc": "Wolf Run",
}


def seat_from_address(row):
    """Return the municipality printed in the body's physical address."""
    override = SEAT_OVERRIDES.get(row.get("id"))
    if override:
        return override
    lines = [
        line for line in row.get("address", [])
        if not line.lower().startswith("mailing address")
    ]
    if not lines:
        raise ValueError("%s lacks a physical address" % row.get("id"))
    match = re.search(
        r",\s*(?:OH|Ohio)(?:\s+\d{5}(?:-\d{4})?)?\b",
        lines[0], re.IGNORECASE)
    if not match:
        raise ValueError("%s has no parseable Ohio address" % row.get("id"))
    prefix = lines[0][:match.start()].strip()
    if "," in prefix:
        return prefix.rsplit(",", 1)[1].strip()
    street = re.search(
        r".*\b(?:Rd|Road|St|Street|Ave|Avenue|Blvd|Boulevard|Dr|Drive|Way|"
        r"Highway|Hwy)\.?\s*(?:NE|NW|SE|SW|N|S|E|W)?\s+(.+)$",
        prefix, re.IGNORECASE)
    if not street:
        raise ValueError("%s has no parseable municipality" % row.get("id"))
    city = street.group(1).strip()
    if ")" in city:
        city = city.rsplit(")", 1)[1].strip()
    if not city or any(character.isdigit() for character in city):
        raise ValueError("%s has an invalid municipality" % row.get("id"))
    return city


ENGLISH_NAMES = {row["id"]: row["name"] for row in _SOURCE_ROWS}
ENGLISH_SEATS = {
    seat_from_address(row): seat_from_address(row) for row in _SOURCE_ROWS
}


def clean(row):
    out = {
        key: value for key, value in row.items()
        if value not in (None, "", [])
    }
    out.setdefault("checked", CHECKED)
    out.setdefault("seat", seat_from_address(out))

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
    if any("@" not in address or address != address.strip() for address in emails):
        raise ValueError("%s carries an invalid email" % out.get("id"))
    if len(phones) != len(set(phones)) or any(not phone.strip() for phone in phones):
        raise ValueError("%s carries an invalid phone" % out.get("id"))

    has_contacts = bool(emails or phones)
    if has_contacts:
        contact_sources = list(out.get("contact_sources") or [])
        if not contact_sources or len(contact_sources) > 3:
            raise ValueError("%s lacks bounded contact sources" % out.get("id"))
        if not all(url.startswith("https://") for url in contact_sources):
            raise ValueError("%s carries a non-HTTPS contact source" % out.get("id"))
        if out.get("contact_checked") != CHECKED:
            raise ValueError("%s has an undated contact" % out.get("id"))
    elif out.get("contact_sources") or out.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" % out.get("id"))

    for field in ("services", "languages"):
        values = out.get(field)
        if values is not None and (
                not isinstance(values, list) or
                not values or
                any(not isinstance(value, str) or not value.strip()
                    for value in values)):
            raise ValueError("%s carries an invalid %s list" % (
                out.get("id"), field))

    founded = out.get("founded")
    if founded is not None:
        if isinstance(founded, str):
            valid_founded = bool(founded.strip())
        else:
            valid_founded = (
                isinstance(founded, list) and
                bool(founded) and
                all(isinstance(value, str) and value.strip()
                    for value in founded)
            )
        if not valid_founded:
            raise ValueError("%s carries an invalid founding statement" % (
                out.get("id")))

    if any(field in out for field in ("clergy", "bishop", "rector", "pastor")):
        raise ValueError("%s carries current personnel" % out.get("id"))
    text = json.dumps(out, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("%s carries forbidden punctuation" % out.get("id"))
    return out


def check_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("country") != "US" or
            ledger.get("state") != "OH" or ledger.get("checked") != CHECKED):
        raise ValueError("Ohio candidate ledger header is stale")
    summary = ledger.get("published_summary") or {}
    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if summary != expected:
        raise ValueError("Ohio ledger count does not match source rows")

    candidates = ledger.get("candidates") or []
    ids = [row.get("candidate_id") for row in candidates]
    required = {
        "us-oh-goa-cleveland-saint-mary-egypt",
        "us-oh-oca-rossford-saint-george-cathedral",
        "us-oh-rocor-sandusky-saint-tikhon",
    }
    if len(ids) != len(set(ids)) or not required.issubset(set(ids)):
        raise ValueError("Ohio candidate ledger is incomplete")
    for row in candidates:
        sources = row.get("sources") or []
        if not sources or len(sources) > 3:
            raise ValueError("candidate %s has invalid sources" % (
                row.get("candidate_id")))
        if not all(url.startswith("https://") for url in sources):
            raise ValueError("candidate %s carries a non-HTTPS source" % (
                row.get("candidate_id")))

    comparison = ledger.get("assembly_comparison") or {}
    if comparison != {
            "dated_listings": 82,
            "current_matches": 79,
            "held_stale_or_unconfirmed": 3,
            "current_bodies_omitted": 28,
        }:
        raise ValueError("Ohio Assembly comparison is stale")
    if not ledger.get("official_jurisdiction_audit"):
        raise ValueError("Ohio jurisdiction audit is empty")
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("Ohio candidate ledger carries forbidden punctuation")
    return ledger


def build(include_external=False):
    payload = json.loads(SOURCE_DATA.read_text(encoding="utf-8"))
    if (payload.get("v") != 1 or payload.get("country") != "US" or
            payload.get("state") != "OH" or payload.get("checked") != CHECKED):
        raise ValueError("Ohio source data header is stale")
    source_groups = payload.get("rows_by_parent") or {}
    if set(source_groups) != set(EXPECTED_COUNTS):
        raise ValueError("Ohio parent assertions do not match source groups")

    public = json.loads(DIRECTORY_INDEX.read_text(encoding="utf-8"))
    public_ids = {row.get("id") for row in public.get("rows", [])}
    missing_parents = set(source_groups) - public_ids
    if missing_parents:
        raise ValueError("unknown parent ids: %s" % ", ".join(
            sorted(missing_parents)))

    contributions = {}
    all_seen = set()
    for root_parent, source_rows in source_groups.items():
        if root_parent in EXTERNAL_PARENTS and not include_external:
            continue
        rows = []
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            if (not row_id or row_id in all_seen or row_id in public_ids or
                    not row_id.startswith("us-oh-")):
                raise ValueError("duplicate or invalid id: %s" % row_id)
            if row.get("parent") != root_parent:
                raise ValueError("%s is grouped under the wrong parent" % row_id)
            if row.get("country") != "US":
                raise ValueError("%s is grouped under the wrong country" % row_id)
            if row.get("kind") not in {"parish", "monastery"}:
                raise ValueError("%s has an unsupported kind" % row_id)
            for required in (
                    "rank", "name", "local", "dedication", "address"):
                if not row.get(required):
                    raise ValueError("%s lacks %s" % (row_id, required))
            if not isinstance(row["address"], list) or any(
                    not isinstance(line, str) or not line.strip()
                    for line in row["address"]):
                raise ValueError("%s carries an invalid address" % row_id)
            all_seen.add(row_id)
            rows.append(row)
        expected = EXPECTED_COUNTS[root_parent]
        if len(rows) != expected:
            raise ValueError("%s must contribute %d rows, found %d" % (
                root_parent, expected, len(rows)))
        contributions[root_parent] = {
            "v": 1, "parent": root_parent, "country": "US", "rows": rows,
        }

    total = sum(len(payload["rows"]) for payload in contributions.values())
    expected_total = EXPECTED_TOTAL if include_external else (
        EXPECTED_TOTAL - sum(EXPECTED_COUNTS[parent]
                             for parent in EXTERNAL_PARENTS))
    if total != expected_total:
        raise ValueError("Ohio must contribute exactly %d rows" % expected_total)
    check_ledger()
    return contributions


def build_all():
    return build(include_external=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", required=True)
    parser.parse_args()
    try:
        contributions = build_all()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory United States Ohio: %s" % exc, file=sys.stderr)
        return 1
    rows = [row for payload in contributions.values()
            for row in payload["rows"]]
    counts = ", ".join(
        "%s=%d" % (parent, len(payload["rows"]))
        for parent, payload in contributions.items()
    )
    with_site = sum(1 for row in rows if row.get("site"))
    with_email = sum(1 for row in rows if row.get("emails"))
    with_phone = sum(1 for row in rows if row.get("phones"))
    with_contact = sum(
        1 for row in rows if row.get("emails") or row.get("phones"))
    print("Ohio directory contributions: %d rows (%s)" % (
        EXPECTED_TOTAL, counts))
    print("Ohio contact coverage: %d with a public contact, %d sites, "
          "%d emails, %d phones" % (
              with_contact, with_site, with_email, with_phone))
    print("Ohio candidate ledger: checked")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
