#!/usr/bin/env python3
"""Validate standalone Missouri Orthodox worship-body rows.

Current competent jurisdiction rosters control publication. The dated
Assembly directory and unresolved discovery leads remain in the candidate
ledger for reconciliation.

    python tools/directory_united_states_missouri.py --check
    python tools/directory_united_states_missouri.py --check --check-live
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
SOURCE_DATA = ROOT / "tools" / "directory_united_states_missouri.json"
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" / "united_states_missouri.json"
)
CHECKED = "2026-11-28"
GOARCH_REVIEW_DATE = "2026-12-16"
EXPECTED_TOTAL = 26
EXPECTED_COUNTS = {
    "oca-midwest": 7,
    "oca-romanian": 1,
    "ep-denver": 1,
    "ep-chicago": 3,
    "antiochian-na": 4,
    "serbian-midwestern": 6,
    "ru-mid-america-rocor": 4,
}
EXPECTED_RANK_COUNTS = {
    "Church": 14,
    "Mission": 4,
    "Chapel": 1,
    "Monastery": 2,
    "Convent": 1,
    "Skete": 1,
    "Sisterhood": 1,
    "Church and Monastery": 1,
    "Mission Church": 1,
}
EXPECTED_CONTACT_COUNTS = {
    "with_body_site": 22,
    "with_email": 23,
    "with_phone": 24,
    "with_any_contact": 26,
}
DENVER_VISITOR_ADDR_CORRECTIONS = {'us-mo-goarch-kansas-city-annunciation': (['12001 Wornall Rd, Kansas City, MO 64145-1100'],
                                           ['12001 Wornall Rd., Kansas City, MO 64145'])}
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"

OCA_ROSTER = "https://www.oca.org/parishes/state/MO"
GOA_NATIONAL_ROSTER = (
    "https://parishdirectory.goarch.org/displayparishes.php?city=&clergy="
    "&metropolis=-1&parish=&searchType=parish&state=30"
)
ANNUNCIATION_SITE = "https://www.annunciationkc.org/"
ST_LUKE_SITE = "https://saintlukecolumbia.org/"
ASSUMPTION_SITE = "https://www.assumptiongoc.org/"
ALL_SAINTS_SITE = "https://www.allsaints-stl.org/"
GOOD_SHEPHERD_SITE = "https://www.goodshepherdstlouis.org/"
ST_JOHN_SITE = "https://orthodox-cape.org/"
STS_PETER_PAUL_SITE = "https://orthodoxscc.org/"
SERBIAN_PARISH_ROSTER = "https://newgracanica.org/parishes/"
SERBIAN_MONASTERY_ROSTER = "https://newgracanica.org/monasteries/"
ROCOR_PARISH_ROSTER = "https://www.chicagodiocese.org/parishes"
ROCOR_ALL_ROSTER = "https://www.chicagodiocese.org/directory.html"
ROCOR_CLERGY_ROSTER = "https://www.chicagodiocese.org/clergy"
LIVE_EXPECTATIONS = {
    OCA_ROSTER: [
        "Unexpected Joy", "Joy of All Who Sorrow", "Maria of Paris",
        "Holy Resurrection Monastery", "Annunciation of the Virgin Mary",
        "Michael the Archangel", "Springfield", "Romanian Episcopate",
    ],
    GOA_NATIONAL_ROSTER: [
        "Number of returned parishes: 4/4", "Annunciation", "Assumption",
        "St. Luke", "St. Nicholas",
    ],
    ANNUNCIATION_SITE: ["Annunciation", "12001 Wornall"],
    ST_LUKE_SITE: ["St. Luke", "Columbia"],
    ASSUMPTION_SITE: ["Assumption", "Des Peres"],
    ALL_SAINTS_SITE: ["All Saints", "Maryland Heights"],
    GOOD_SHEPHERD_SITE: ["Christ the Good Shepherd", "Hillsboro"],
    ST_JOHN_SITE: ["St. John", "Jackson"],
    STS_PETER_PAUL_SITE: ["Sts. Peter and Paul", "St. Charles County"],
    SERBIAN_PARISH_ROSTER: [
        "MARY OF EGYPT SERBIAN ORTHODOX CHURCH",
        "HOLY TRINITY SERBIAN ORTHODOX CHURCH",
    ],
    SERBIAN_MONASTERY_ROSTER: [
        "HOLY ARCHANGEL MICHAEL", "ST. XENIA SISTERHOOD",
        "PROTECTION OF THE MOTHER OF GOD MONASTERY",
    ],
    ROCOR_PARISH_ROSTER: [
        "St. Basil the Great Orthodox Church",
        "St. John Chrysostom Church and Holy Archangels Monastery",
        "St. Mary of Egypt Mission Church",
    ],
    ROCOR_ALL_ROSTER: [
        "Saint Genevieve of Paris Orthodox Church", "1148 So. Benton Ave",
    ],
    ROCOR_CLERGY_ROSTER: [
        "St Genevieve of Paris Orthodox Church", "636-459-0324",
    ],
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
            ledger.get("state") != "MO" or ledger.get("checked") != CHECKED):
        raise ValueError("Missouri candidate ledger header is stale")
    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected:
        raise ValueError("Missouri ledger count does not match rows")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("Missouri ledger rank count is stale")
    if ledger.get("contact_summary") != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Missouri ledger contact count is stale")
    if ledger.get("held_summary") != {
            "held_bodies": 3,
            "inactive_or_closed": 2,
            "excluded_noncanonical": 0,
    }:
        raise ValueError("Missouri held-body count is stale")
    comparison = ledger.get("assembly_comparison") or {}
    observed = {key: comparison.get(key) for key in (
        "dated_listings", "current_matches", "held_stale_or_unconfirmed",
        "current_bodies_omitted")}
    if observed != {
            "dated_listings": 15,
            "current_matches": 15,
            "held_stale_or_unconfirmed": 0,
            "current_bodies_omitted": 11,
    }:
        raise ValueError("Missouri Assembly comparison is stale")
    validate_sources(comparison, "Missouri Assembly comparison")
    audits = ledger.get("official_jurisdiction_audit") or []
    if len(audits) != 25:
        raise ValueError("Missouri jurisdiction audit count is stale")
    parents = [entry.get("parent") for entry in audits]
    if len(parents) != len(set(parents)):
        raise ValueError("Missouri jurisdiction audits are duplicated")
    current = {entry.get("parent"): entry.get("current_count")
               for entry in audits}
    published = {entry.get("parent"): entry.get("published_count")
                 for entry in audits}
    for parent, count in EXPECTED_COUNTS.items():
        if current.get(parent) != count or published.get(parent) != count:
            raise ValueError("Missouri audit is stale for %s" % parent)
    required_zero = {
        "oca-south", "ep-atlanta", "acrod", "serbian-eastern",
        "serbian-western", "ru-eastern-america-rocor",
        "ru-western-america-rocor", "uoc-usa", "mp-parishes-usa",
        "romanian-americas", "bulgarian-usa", "mk-america-canada",
        "ge-north-america", "ukraine-ocu", "albanian-americas",
        "ep-slavic-vicariate", "ep-palestinian-jordanian-vicariate",
        "ep-mon-st-irene",
    }
    if any(current.get(parent) != 0 or published.get(parent) != 0
           for parent in required_zero):
        raise ValueError("Missouri zero-result jurisdiction audit is incomplete")
    candidates = ledger.get("candidates") or []
    if len(candidates) != 3 or any(
            entry.get("status") != "hold" for entry in candidates):
        raise ValueError("Missouri held candidates are stale")
    candidate_ids = [entry.get("candidate_id") for entry in candidates]
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Missouri candidate ids are duplicated")
    reconciliations = ledger.get("reconciliations") or []
    exclusions = ledger.get("contact_exclusions") or []
    site_exclusions = ledger.get("site_exclusions") or []
    if len(reconciliations) < 13:
        raise ValueError("Missouri reconciliations are incomplete")
    if len(exclusions) != 3:
        raise ValueError("Missouri contact exclusions are stale")
    if len(site_exclusions) != 2:
        raise ValueError("Missouri site exclusions are stale")
    row_ids = {row["id"] for row in _SOURCE_ROWS}
    source_by_id = {row["id"]: row for row in _SOURCE_ROWS}
    for entry in reconciliations + exclusions + site_exclusions:
        if entry.get("row_id") not in row_ids:
            raise ValueError("Missouri ledger names an unknown row")
    for entry in exclusions + site_exclusions:
        values = entry.get("values") or [entry.get("value")]
        if (not isinstance(values, list) or not values or
                any(not isinstance(value, str) or not value
                    for value in values) or not entry.get("reason")):
            raise ValueError("Missouri exclusion lacks value or reason")
        row_text = json.dumps(source_by_id[entry["row_id"]],
                              ensure_ascii=False).casefold()
        for value in values:
            if value.casefold() in row_text:
                raise ValueError("Missouri excluded value is still published")
    for collection in (audits, candidates, reconciliations, exclusions,
                       site_exclusions):
        for entry in collection:
            validate_sources(entry, entry.get("parent") or
                             entry.get("candidate_id") or
                             entry.get("row_id") or "ledger entry")
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("Missouri ledger carries forbidden punctuation")
    return ledger


def published_branches():
    """Read every existing branch for cross-parent collision checks."""
    by_id = {}
    by_key = {}
    for path in BRANCH_DIR.glob("*.v1.json"):
        payload = read_json(path)
        parent = payload.get("parent")
        for row in payload.get("rows") or []:
            row_id = row.get("id")
            if row_id:
                by_id[row_id] = (parent, row)
            if row.get("name") and row.get("address"):
                by_key[identity_key(row)] = (parent, row_id)
    return by_id, by_key


def build():
    """Return contributions grouped under their canonical parents."""
    payload = read_json(SOURCE_DATA)
    if (payload.get("v") != 1 or payload.get("country") != "US" or
            payload.get("state") != "MO" or payload.get("checked") != CHECKED):
        raise ValueError("Missouri source data header is stale")
    groups = payload.get("rows_by_parent") or {}
    if set(groups) != set(EXPECTED_COUNTS):
        raise ValueError("Missouri parent assertions do not match source groups")
    public = read_json(DIRECTORY_INDEX)
    public_rows = public.get("rows") or []
    public_ids = {row.get("id") for row in public_rows}
    missing_parents = set(groups) - public_ids
    if missing_parents:
        raise ValueError("unknown parent ids: %s" %
                         ", ".join(sorted(missing_parents)))
    root_keys = {identity_key(row) for row in public_rows
                 if row.get("name") and row.get("address")}
    branch_by_id, branch_by_key = published_branches()
    all_ids = set()
    all_keys = set()
    ranks = Counter()
    contributions = {}
    for parent, source_rows in groups.items():
        rows = []
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            if (not row_id or row_id in all_ids or row_id in public_ids or
                    not re.fullmatch(r"us-mo-[a-z0-9-]+", row_id)):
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
            if key in root_keys or key in all_keys:
                raise ValueError("%s duplicates another body" % row_id)
            prior = branch_by_id.get(row_id)
            if prior and (prior[0] != parent or
                          (identity_key(prior[1]) != key and
                           (prior[1].get("address"), row["address"])
                           != DENVER_VISITOR_ADDR_CORRECTIONS.get(row_id))):
                raise ValueError("%s conflicts with its published row" % row_id)
            prior_key = branch_by_key.get(key)
            if prior_key and prior_key != (parent, row_id):
                raise ValueError("%s duplicates published row %s" %
                                 (row_id, prior_key[1]))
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
        raise ValueError("Missouri must contribute exactly %d rows" %
                         EXPECTED_TOTAL)
    if dict(ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("Missouri rank counts do not match audit")
    result = summary(contributions)
    observed_contacts = {key: result[key]
                         for key in EXPECTED_CONTACT_COUNTS}
    if observed_contacts != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Missouri contact counts do not match audit")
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
    """Fetch one current HTML source."""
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
    """Confirm controlling current sources still carry their markers."""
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
        print("Missouri directory check failed: %s" % exc, file=sys.stderr)
        return 1
    result = summary(contributions)
    if args.json:
        print(json.dumps({"summary": result,
                          "contributions": contributions},
                         ensure_ascii=False, indent=2))
    else:
        print(
            "Missouri directory check passed: %d bodies, %d parents, "
            "%d sites, %d emails, %d phones" % (
                result["worship_bodies"], len(result["parents"]),
                result["with_body_site"], result["with_email"],
                result["with_phone"])
        )
        print(
            "Missouri state total: 26 current bodies; 3 unresolved holds, "
            "including 2 stale historical bodies; 0 noncanonical exclusions"
        )
        if args.check_live:
            print("Missouri live checks passed: %d current sources" % live)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
