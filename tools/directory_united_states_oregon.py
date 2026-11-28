#!/usr/bin/env python3
"""Validate standalone Oregon Orthodox worship-body rows.

Current competent jurisdiction rosters and current first-party body sources
control publication. Historical, ambiguous, and noncanonical leads remain in
the candidate ledger for reconciliation.

    python tools/directory_united_states_oregon.py --check
    python tools/directory_united_states_oregon.py --check --check-live
"""

import argparse
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent.parent
DIRECTORY_INDEX = ROOT / "data" / "directory.v1.json"
BRANCH_DIR = ROOT / "data" / "directory"
SOURCE_DATA = ROOT / "tools" / "directory_united_states_oregon.json"
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" / "united_states_oregon.json"
)
CHECKED = "2026-11-28"
EXPECTED_TOTAL = 23
EXPECTED_COUNTS = {
    "oca-west": 7,
    "oca-romanian": 2,
    "ep-san-francisco": 6,
    "antiochian-na": 1,
    "ru-western-america-rocor": 4,
    "serbian-western": 2,
    "uoc-usa": 1,
}
EXPECTED_RANK_COUNTS = {"Church": 15, "Mission": 7, "Cathedral": 1}
EXPECTED_CONTACT_COUNTS = {
    "with_body_site": 18,
    "with_email": 20,
    "with_phone": 23,
    "with_any_contact": 23,
}
EXPECTED_CONTACT_VALUES = {"public_emails": 46, "public_phones": 48}
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"

OCA_ROSTER = "https://www.oca.org/parishes/state/OR"
GOARCH_ROSTER = "https://sanfran.goarch.org/parishes/"
ANTIOCHIAN_BODY = "https://www.stgeorgepdx.org/contacts.html"
ROCOR_ROSTER = "https://www.wadiocese.org/churches"
SERBIAN_ROSTER = "https://www.serborth.org/parishes?sortby=jurisdiction"
UOC_ROSTER = "https://www.uocofusa.org/directories_parishes"
ROCOR_WOODBURN = (
    "https://www.synod.com/synod/eng2025/20250205_enerie.html"
)
NONCANONICAL_BODY = "https://www.hnotoc.com/"
LIVE_EXPECTATIONS = {
    OCA_ROSTER: ["St. Patrick Mission", "St. Brendan the Navigator Mission"],
    GOARCH_ROSTER: ["Greek Orthodox Mission of Central Oregon",
                    "Holy Resurrection"],
    ANTIOCHIAN_BODY: ["St. George Antiochian Orthodox Church",
                      "nebrassaada66@gmail.com"],
    ROCOR_ROSTER: ["St Brendan the Navigator", "New Russian Martyrs"],
    SERBIAN_ROSTER: ["ST JOHN THE WONDERWORKER", "ST STEPHEN ARCHDEACON"],
    UOC_ROSTER: ["St. John the Baptist Parish", "Portland, OR"],
    ROCOR_WOODBURN: ["Nikita", "Woodburn, Oregon"],
    NONCANONICAL_BODY: ["Holy Nativity", "Genuine Orthodox"],
}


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
    """Return a stable comparison key without changing published text."""
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def identity_key(row):
    """Return a duplicate key from name and address."""
    return (normalized(row.get("name")),
            normalized(" ".join(row.get("address") or [])))


def validate_sources(entry, label):
    """Require a bounded HTTPS source bundle."""
    sources = entry.get("sources") or []
    if not sources or len(sources) > 3:
        raise ValueError("%s must cite one to three sources" % label)
    if not all(isinstance(url, str) and url.startswith("https://")
               for url in sources):
        raise ValueError("%s carries a non-HTTPS source" % label)
    return list(sources)


def clean(source):
    """Validate and copy one publication row."""
    row = {key: value for key, value in source.items()
           if value not in (None, "", [])}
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
    if any(not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value)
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


def check_ledger():
    """Confirm audits, exclusions, and source reconciliations."""
    ledger = read_json(CANDIDATE_LEDGER)
    if (ledger.get("v") != 1 or ledger.get("country") != "US" or
            ledger.get("state") != "OR" or ledger.get("checked") != CHECKED):
        raise ValueError("Oregon candidate ledger header is stale")
    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected:
        raise ValueError("Oregon ledger count does not match rows")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("Oregon ledger rank count is stale")
    if ledger.get("contact_summary") != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Oregon ledger contact count is stale")
    if ledger.get("contact_value_summary") != EXPECTED_CONTACT_VALUES:
        raise ValueError("Oregon ledger contact values are stale")
    if ledger.get("held_summary") != {
            "held_bodies": 2, "scope_exclusions": 1}:
        raise ValueError("Oregon held-body count is stale")
    comparison = ledger.get("assembly_comparison") or {}
    observed = {key: comparison.get(key) for key in (
        "dated_listings", "current_matches", "held_stale_or_unconfirmed",
        "current_bodies_omitted")}
    if observed != {
            "dated_listings": 17, "current_matches": 16,
            "held_stale_or_unconfirmed": 1,
            "current_bodies_omitted": 7}:
        raise ValueError("Oregon Assembly comparison is stale")
    validate_sources(comparison, "Oregon Assembly comparison")
    audits = ledger.get("official_jurisdiction_audit") or []
    parents = [entry.get("parent") for entry in audits]
    if len(audits) != 22 or len(parents) != len(set(parents)):
        raise ValueError("Oregon jurisdiction audits are incomplete")
    current = {entry.get("parent"): entry.get("current_count")
               for entry in audits}
    published = {entry.get("parent"): entry.get("published_count")
                 for entry in audits}
    for parent, count in EXPECTED_COUNTS.items():
        if current.get(parent) != count or published.get(parent) != count:
            raise ValueError("Oregon audit is stale for %s" % parent)
    required_zero = {
        "acrod", "serbian-eastern", "serbian-midwestern",
        "ru-eastern-america-rocor", "ru-mid-america-rocor",
        "mp-parishes-usa", "romanian-americas", "bulgarian-usa",
        "mk-america-canada", "ge-north-america", "albanian-americas",
        "ukraine-ocu", "ep-slavic-vicariate",
        "ep-palestinian-jordanian-vicariate", "ep-mon-st-irene",
    }
    if len(required_zero) != 15 or any(
            current.get(parent) != 0 or published.get(parent) != 0
            for parent in required_zero):
        raise ValueError("Oregon zero-result audit is incomplete")
    candidates = ledger.get("candidates") or []
    statuses = Counter(entry.get("status") for entry in candidates)
    if len(candidates) != 3 or statuses != Counter({
            "hold-body-identity": 1,
            "hold-stale-or-closed": 1,
            "exclude-noncanonical": 1}):
        raise ValueError("Oregon candidate decisions are stale")
    candidate_ids = [entry.get("candidate_id") for entry in candidates]
    if None in candidate_ids or len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Oregon candidate ids are duplicated")
    reconciliations = ledger.get("reconciliations") or []
    contact_exclusions = ledger.get("contact_exclusions") or []
    site_exclusions = ledger.get("site_exclusions") or []
    if len(reconciliations) != 10:
        raise ValueError("Oregon reconciliations are stale")
    if len(contact_exclusions) != 4:
        raise ValueError("Oregon contact exclusions are stale")
    if len(site_exclusions) != 3:
        raise ValueError("Oregon site exclusions are stale")
    row_ids = {row["id"] for row in _SOURCE_ROWS}
    live_contacts = {
        row["id"]: set(row.get("emails") or []) | set(row.get("phones") or [])
        for row in _SOURCE_ROWS
    }
    live_sites = {row.get("site") for row in _SOURCE_ROWS if row.get("site")}
    for entry in reconciliations:
        if entry.get("row_id") not in row_ids:
            raise ValueError("Oregon reconciliation names an unknown row")
    for entry in contact_exclusions:
        row_id = entry.get("row_id")
        if row_id not in row_ids:
            raise ValueError("Oregon contact exclusion names an unknown row")
        if entry.get("value") in live_contacts[row_id]:
            raise ValueError("Oregon excluded contact remains publishable")
    for entry in site_exclusions:
        if (entry.get("row_id") not in row_ids or
                entry.get("url") in live_sites):
            raise ValueError("Oregon excluded site remains publishable")
    for collection in (audits, candidates, reconciliations,
                       contact_exclusions, site_exclusions):
        for entry in collection:
            validate_sources(entry, entry.get("parent") or
                             entry.get("candidate_id") or
                             entry.get("row_id") or "ledger entry")
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("Oregon ledger carries forbidden punctuation")
    return ledger


def check_cross_state(source_keys):
    """Reject an Oregon body already staged in another state package."""
    for path in sorted((ROOT / "tools").glob("directory_united_states_*.json")):
        if path == SOURCE_DATA:
            continue
        payload = read_json(path)
        for group in (payload.get("rows_by_parent") or {}).values():
            for row in group:
                key = identity_key(row)
                if key in source_keys:
                    raise ValueError(
                        "Oregon duplicates %s row %s" %
                        (path.name, row.get("id")))


def build():
    """Return contributions grouped under their canonical parents."""
    payload = read_json(SOURCE_DATA)
    if (payload.get("v") != 1 or payload.get("country") != "US" or
            payload.get("state") != "OR" or payload.get("checked") != CHECKED):
        raise ValueError("Oregon source data header is stale")
    groups = payload.get("rows_by_parent") or {}
    if set(groups) != set(EXPECTED_COUNTS):
        raise ValueError("Oregon parent assertions do not match groups")
    public = read_json(DIRECTORY_INDEX)
    public_rows = public.get("rows") or []
    public_ids = {row.get("id") for row in public_rows}
    missing_parents = set(groups) - public_ids
    if missing_parents:
        raise ValueError("unknown parent ids: %s" %
                         ", ".join(sorted(missing_parents)))
    prior_keys = {identity_key(row) for row in public_rows
                  if row.get("name") and row.get("address")}
    branch_rows = {}
    for parent in groups:
        path = BRANCH_DIR / (parent + ".v1.json")
        parent_rows = read_json(path).get("rows") if path.exists() else []
        branch_rows[parent] = parent_rows or []
    all_ids = set()
    all_keys = set()
    ranks = Counter()
    contributions = {}
    for parent, source_rows in groups.items():
        rows = []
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
            if (not row_id or row_id in all_ids or row_id in public_ids or
                    not re.fullmatch(r"us-or-[a-z0-9-]+", row_id)):
                raise ValueError("duplicate or invalid id: %s" % row_id)
            if row.get("parent") != parent or row.get("country") != "US":
                raise ValueError("%s is grouped under the wrong parent" % row_id)
            if row.get("kind") not in {"parish", "monastery"}:
                raise ValueError("%s has an unsupported kind" % row_id)
            for required in ("rank", "name", "local", "dedication", "seat",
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
            if (row_id in published_by_id and
                    identity_key(published_by_id[row_id]) != key):
                raise ValueError("%s conflicts with its published id" % row_id)
            if row_id not in published_by_id and key in published_keys:
                raise ValueError("%s duplicates published row %s" %
                                 (row_id, published_keys[key]))
            all_ids.add(row_id)
            all_keys.add(key)
            ranks[row["rank"]] += 1
            rows.append(row)
        if len(rows) != EXPECTED_COUNTS[parent]:
            raise ValueError("%s must contribute %d rows, found %d" %
                             (parent, EXPECTED_COUNTS[parent], len(rows)))
        contributions[parent] = {
            "v": 1, "parent": parent, "country": "US", "rows": rows,
        }
    if len(all_ids) != EXPECTED_TOTAL:
        raise ValueError("Oregon must contribute exactly %d rows" %
                         EXPECTED_TOTAL)
    if dict(ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("Oregon rank counts do not match audit")
    result = summary(contributions)
    if ({key: result[key] for key in EXPECTED_CONTACT_COUNTS} !=
            EXPECTED_CONTACT_COUNTS):
        raise ValueError("Oregon contact counts do not match audit")
    if ({key: result[key] for key in EXPECTED_CONTACT_VALUES} !=
            EXPECTED_CONTACT_VALUES):
        raise ValueError("Oregon contact value counts do not match audit")
    check_cross_state(all_keys)
    check_ledger()
    return contributions


def summary(contributions):
    """Return concise publication and contact coverage totals."""
    rows = [row for payload in contributions.values()
            for row in payload["rows"]]
    return {
        "worship_bodies": len(rows),
        "parents": dict(sorted(Counter(
            row["parent"] for row in rows).items())),
        "with_body_site": sum(bool(row.get("site")) for row in rows),
        "with_email": sum(bool(row.get("emails")) for row in rows),
        "with_phone": sum(bool(row.get("phones")) for row in rows),
        "with_any_contact": sum(bool(
            row.get("emails") or row.get("phones")) for row in rows),
        "public_emails": sum(len(row.get("emails") or []) for row in rows),
        "public_phones": sum(len(row.get("phones") or []) for row in rows),
    }


def fetch_html(url):
    """Fetch one official or first-party HTML source."""
    request = Request(url, headers={
        "User-Agent": "Mozilla/5.0 Plithos directory verification",
        "Accept": "text/html,application/xhtml+xml",
    })
    with urlopen(request, timeout=45) as response:
        payload = response.read()
        content_type = response.headers.get("Content-Type", "").lower()
    if "html" not in content_type:
        raise ValueError("%s did not return HTML" % url)
    return payload.decode("utf-8", "replace")


def check_live():
    """Confirm controlling current sources still carry their evidence."""
    for url, markers in LIVE_EXPECTATIONS.items():
        page = fetch_html(url)
        text = html.unescape(re.sub(r"<[^>]+>", " ", page))
        text = re.sub(r"\s+", " ", text).casefold()
        for marker in markers:
            if marker.casefold() not in text:
                raise ValueError("%s lacks live marker %r" % (url, marker))
    return len(LIVE_EXPECTATIONS)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", required=True)
    parser.add_argument("--check-live", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        contributions = build()
        live = check_live() if args.check_live else 0
    except (OSError, ValueError, json.JSONDecodeError, HTTPError,
            URLError) as exc:
        print("Oregon directory check failed: %s" % exc,
              file=sys.stderr)
        return 1
    result = summary(contributions)
    if args.json:
        print(json.dumps({"summary": result,
                          "contributions": contributions},
                         ensure_ascii=False, indent=2))
    else:
        print(
            "Oregon directory check passed: %d bodies, %d parents, "
            "%d sites, %d email-bearing bodies, %d phone-bearing bodies" % (
                result["worship_bodies"], len(result["parents"]),
                result["with_body_site"], result["with_email"],
                result["with_phone"])
        )
        print(
            "Oregon contacts: %d public emails and %d public phones; "
            "2 held bodies and 1 scope exclusion" % (
                result["public_emails"], result["public_phones"])
        )
        if args.check_live:
            print("Oregon live checks passed: %d current sources" % live)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
