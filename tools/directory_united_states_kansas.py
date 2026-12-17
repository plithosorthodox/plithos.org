#!/usr/bin/env python3
"""Validate standalone Kansas Orthodox worship-body rows.

Current competent jurisdiction rosters and current first-party body sources
control publication. Dated, attached, institutional, and out-of-scope leads
remain in the candidate ledger for reconciliation.

    python tools/directory_united_states_kansas.py --check
    python tools/directory_united_states_kansas.py --check --check-live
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
SOURCE_DATA = ROOT / "tools" / "directory_united_states_kansas.json"
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" / "united_states_kansas.json"
)
CHECKED = "2026-11-28"
GOARCH_REVIEW_DATE = "2026-12-16"
EXPECTED_TOTAL = 17
EXPECTED_COUNTS = {
    "oca-midwest": 2,
    "ep-denver": 2,
    "antiochian-na": 10,
    "ru-mid-america-rocor": 1,
    "serbian-midwestern": 2,
}
EXPECTED_RANK_COUNTS = {
    "Church": 12,
    "Mission": 3,
    "Cathedral": 1,
    "Chapel": 1,
}
EXPECTED_CONTACT_COUNTS = {
    "with_body_site": 15,
    "with_email": 15,
    "with_phone": 17,
    "with_any_contact": 17,
}
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"

OCA_ROSTER = "https://www.oca.org/parishes/state/KS"
GOA_ROSTER = (
    "https://parishdirectory.goarch.org/displayparishes.php?city=&clergy="
    "&metropolis=-1&parish=&searchType=parish&state=21"
)
ROCOR_ROSTER = "https://chicagodiocese.org/directory.html"
SERBIAN_ROSTER = "https://newgracanica.org/parishes/"
WEST_WICHITA_NOTICE = (
    "https://stmarywichita.org/"
    "looking-ahead-at-st-mary-november-22-30/"
)
TOPEKA_BODY_SITE = "https://www.peterandpaul.net/"
HILLSBORO_BODY_SITE = "https://www.holytransfigurationhillsboro.com/"
SALINA_BODY_SITE = "https://salinaorthodox.com/"
LIVE_EXPECTATIONS = {
    OCA_ROSTER: ["St. Nicholas of Myra Mission", "Holy Trinity Church"],
    GOA_ROSTER: ["Number of returned parishes: 2/2", "St. Dionysios",
                 "Holy Trinity"],
    ROCOR_ROSTER: ["Sts Peter and Fevronia Church",
                   "10024 West 49th Street"],
    SERBIAN_ROSTER: [
        "ST. ARCHANGEL MICHAEL SERBIAN ORTHODOX CHURCH",
        "ST. GEORGE SERBIAN ORTHODOX CHURCH",
    ],
    WEST_WICHITA_NOTICE: ["West Wichita Orthodox Mission",
                          "Good Shepherd Episcopal Church"],
    TOPEKA_BODY_SITE: ["3737 NW 35th", "785-217-5457"],
    HILLSBORO_BODY_SITE: ["Holy Transfiguration", "620-947-4030"],
    SALINA_BODY_SITE: ["All Saints Orthodox Church", "785-829-6768"],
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
    if row.get("checked") not in {CHECKED, GOARCH_REVIEW_DATE}:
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
        if row.get("contact_checked") not in {CHECKED, GOARCH_REVIEW_DATE}:
            raise ValueError("%s has an undated contact" % row_id)
    elif row.get("contact_sources") or row.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" % row_id)
    services = row.get("services") or []
    if services and (not isinstance(services, list) or any(
            not isinstance(value, str) or not value.strip()
            for value in services)):
        raise ValueError("%s carries invalid services" % row_id)
    if any(field in row for field in
           ("clergy", "bishop", "rector", "pastor")):
        raise ValueError("%s carries current personnel" % row_id)
    text = json.dumps(row, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("%s carries forbidden punctuation" % row_id)
    return row


def check_ledger():
    """Confirm audits, holds, exclusions, and reconciliations."""
    ledger = read_json(CANDIDATE_LEDGER)
    if (ledger.get("v") != 1 or ledger.get("country") != "US" or
            ledger.get("state") != "KS" or ledger.get("checked") != CHECKED):
        raise ValueError("Kansas candidate ledger header is stale")
    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected:
        raise ValueError("Kansas ledger count does not match rows")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("Kansas ledger rank count is stale")
    if ledger.get("contact_summary") != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Kansas ledger contact count is stale")
    if ledger.get("held_summary") != {
            "held_bodies": 1, "scope_exclusions": 3}:
        raise ValueError("Kansas held-body count is stale")
    comparison = ledger.get("assembly_comparison") or {}
    observed = {key: comparison.get(key) for key in (
        "dated_listings", "current_matches", "held_stale_or_unconfirmed",
        "current_bodies_omitted")}
    if observed != {
            "dated_listings": 13, "current_matches": 13,
            "held_stale_or_unconfirmed": 0, "current_bodies_omitted": 4}:
        raise ValueError("Kansas Assembly comparison is stale")
    validate_sources(comparison, "Kansas Assembly comparison")
    audits = ledger.get("official_jurisdiction_audit") or []
    parents = [entry.get("parent") for entry in audits]
    if len(audits) != 22 or len(parents) != len(set(parents)):
        raise ValueError("Kansas jurisdiction audits are incomplete")
    current = {entry.get("parent"): entry.get("current_count")
               for entry in audits}
    published = {entry.get("parent"): entry.get("published_count")
                 for entry in audits}
    for parent, count in EXPECTED_COUNTS.items():
        if current.get(parent) != count or published.get(parent) != count:
            raise ValueError("Kansas audit is stale for %s" % parent)
    required_zero = {
        "oca-romanian", "acrod", "serbian-eastern", "serbian-western",
        "ru-eastern-america-rocor", "ru-western-america-rocor",
        "uoc-usa", "mp-parishes-usa", "romanian-americas",
        "bulgarian-usa", "mk-america-canada", "ge-north-america",
        "ukraine-ocu", "albanian-americas", "ep-slavic-vicariate",
        "ep-palestinian-jordanian-vicariate", "ep-mon-st-irene",
    }
    if len(required_zero) != 17 or any(
            current.get(parent) != 0 or published.get(parent) != 0
            for parent in required_zero):
        raise ValueError("Kansas zero-result jurisdiction audit is incomplete")
    candidates = ledger.get("candidates") or []
    statuses = Counter(entry.get("status") for entry in candidates)
    if len(candidates) != 4 or statuses != Counter({
            "hold": 1, "exclude-attached": 1,
            "exclude-institutional": 1, "exclude-scope": 1}):
        raise ValueError("Kansas held and excluded candidates are stale")
    candidate_ids = [entry.get("candidate_id") for entry in candidates]
    if None in candidate_ids or len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Kansas candidate ids are duplicated")
    reconciliations = ledger.get("reconciliations") or []
    contact_exclusions = ledger.get("contact_exclusions") or []
    site_exclusions = ledger.get("site_exclusions") or []
    if len(reconciliations) != 6:
        raise ValueError("Kansas reconciliations are stale")
    if len(contact_exclusions) != 13:
        raise ValueError("Kansas contact exclusions are stale")
    if len(site_exclusions) != 2:
        raise ValueError("Kansas site exclusions are stale")
    row_ids = {row["id"] for row in _SOURCE_ROWS}
    live_contacts = {
        row["id"]: set(row.get("emails") or []) | set(row.get("phones") or [])
        for row in _SOURCE_ROWS
    }
    live_sites = {row.get("site") for row in _SOURCE_ROWS if row.get("site")}
    for entry in reconciliations:
        if entry.get("row_id") not in row_ids:
            raise ValueError("Kansas reconciliation names an unknown row")
    for entry in contact_exclusions:
        row_id = entry.get("row_id")
        if row_id not in row_ids:
            raise ValueError("Kansas contact exclusion names an unknown row")
        if entry.get("value") in live_contacts[row_id]:
            raise ValueError("Kansas excluded contact remains publishable")
    for entry in site_exclusions:
        if (entry.get("row_id") not in row_ids or
                entry.get("url") in live_sites):
            raise ValueError("Kansas excluded site remains publishable")
    for collection in (audits, candidates, reconciliations,
                       contact_exclusions, site_exclusions):
        for entry in collection:
            validate_sources(entry, entry.get("parent") or
                             entry.get("candidate_id") or
                             entry.get("row_id") or "ledger entry")
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("Kansas ledger carries forbidden punctuation")
    return ledger


def build():
    """Return contributions grouped under their canonical parents."""
    payload = read_json(SOURCE_DATA)
    if (payload.get("v") != 1 or payload.get("country") != "US" or
            payload.get("state") != "KS" or payload.get("checked") != CHECKED):
        raise ValueError("Kansas source data header is stale")
    groups = payload.get("rows_by_parent") or {}
    if set(groups) != set(EXPECTED_COUNTS):
        raise ValueError("Kansas parent assertions do not match source groups")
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
                    not re.fullmatch(r"us-ks-[a-z0-9-]+", row_id)):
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
        raise ValueError("Kansas must contribute exactly %d rows" %
                         EXPECTED_TOTAL)
    if dict(ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("Kansas rank counts do not match audit")
    result = summary(contributions)
    observed_contacts = {key: result[key]
                         for key in EXPECTED_CONTACT_COUNTS}
    if observed_contacts != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Kansas contact counts do not match audit")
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
        print("Kansas directory check failed: %s" % exc,
              file=sys.stderr)
        return 1
    result = summary(contributions)
    if args.json:
        print(json.dumps({"summary": result,
                          "contributions": contributions},
                         ensure_ascii=False, indent=2))
    else:
        print(
            "Kansas directory check passed: %d bodies, %d parents, "
            "%d sites, %d emails, %d phones" % (
                result["worship_bodies"], len(result["parents"]),
                result["with_body_site"], result["with_email"],
                result["with_phone"])
        )
        print(
            "Kansas state total: 17 current bodies; 1 held chapel; "
            "3 attached, institutional, or scope exclusions"
        )
        if args.check_live:
            print("Kansas live checks passed: %d current sources" % live)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
