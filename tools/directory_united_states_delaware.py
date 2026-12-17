#!/usr/bin/env python3
"""Validate standalone Delaware Orthodox worship-body directory rows.

Current competent jurisdiction rosters control publication. The Assembly
directory is retained as a secondary comparison and discovery source only.

    python tools/directory_united_states_delaware.py --check
"""

import argparse
import concurrent.futures
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent.parent
DIRECTORY_INDEX = ROOT / "data" / "directory.v1.json"
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" / "united_states_delaware.json"
)
CHECKED = "2026-11-28"
GOARCH_REVIEW_DATE = "2026-12-16"
EXPECTED_TOTAL = 5
EXPECTED_COUNTS = {
    "oca-eastern-pa": 1,
    "ep-new-jersey": 1,
    "antiochian-na": 1,
    "uoc-usa": 2,
}
EXPECTED_RANK_COUNTS = {
    "Church": 1,
    "Cathedral": 1,
    "Mission": 1,
    "Parish": 2,
}
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"


ASSEMBLY_ROSTER = (
    "https://www.assemblyofbishops.org/directories/parishes?clergy=a&"
    "searchType=parish&state=11"
)
OCA_ROSTER = "https://www.oca.org/parishes/state/DE"
GOA_ROSTER = (
    "https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&"
    "metropolis=-1&parish=&searchType=parish&state=11"
)
ANTIOCHIAN_ROSTER = "https://www.antiochian.us/parishes"
UOC_ROSTER = "https://uocofusa.org/directories_parishes"
ACROD_ROSTER = (
    "https://www.acrod.org/directories/search/parishes?parish=&clergy=&"
    "city=&state=DE&deanery=&searchType=parish"
)


def make_row(row_id, parent, rank, name, dedication, seat, address,
             sources, site=None, emails=None, phones=None):
    """Create one source-faithful row without current personnel fields."""
    row = {
        "id": row_id,
        "parent": parent,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": name,
        "dedication": dedication,
        "seat": seat,
        "address": [address],
        "country": "US",
        "sources": list(sources),
        "checked": CHECKED,
    }
    if site:
        row["site"] = site
    if emails:
        row["emails"] = list(emails)
    if phones:
        row["phones"] = list(phones)
    if emails or phones:
        row["contact_sources"] = list(sources)
        row["contact_checked"] = CHECKED
    return row


ROWS = [
    make_row(
        "us-de-oca-wilmington-saint-michael",
        "oca-eastern-pa",
        "Church",
        "St. Michael the Archangel Church",
        "St. Michael the Archangel",
        "Wilmington",
        "2300 W Huntington Dr, Wilmington, DE 19808-6900",
        [
            OCA_ROSTER,
            "https://www.oca.org/parishes/oca-ep-wilsmc",
            "https://www.stmichaelsdelaware.org/contact",
        ],
        "https://www.stmichaelsdelaware.org/",
        [
            "mail@stmichaelsdelaware.org",
            "frsilouan@stmichaelsdelaware.org",
            "frjoseph@stmichaelsdelaware.org",
            "jcarpenter01@comcast.net",
        ],
        ["(302) 283-9335", "609-202-4255"],
    ),
    make_row(
        "us-de-goa-wilmington-holy-trinity",
        "ep-new-jersey",
        "Cathedral",
        "Holy Trinity Greek Orthodox Cathedral",
        "Holy Trinity",
        "Wilmington",
        "808 N Broom St, Wilmington, DE 19806-4625",
        [GOA_ROSTER, "https://holytrinitywilmington.org/"],
        "https://holytrinitywilmington.org/",
        ["office@holytrinitywilmington.org"],
        ["(302) 654-4446"],
    ),
    make_row(
        "us-de-antiochian-lewes-saint-andrew",
        "antiochian-na",
        "Mission",
        "St. Andrew the Apostle Mission",
        "St. Andrew the Apostle",
        "Lewes",
        "33384 MacKenzie Way, Lewes, DE 19958-4609",
        [ANTIOCHIAN_ROSTER, "https://www.orthodoxdelmar.org/"],
        "https://www.orthodoxdelmar.org/",
        ["standrewlewes@gmail.com", "frherman1@gmail.com"],
        ["302-645-5791", "215-527-8571"],
    ),
    make_row(
        "us-de-uoc-dover-saint-nicholas",
        "uoc-usa",
        "Parish",
        "St. Nicholas Parish",
        "St. Nicholas",
        "Dover",
        "870 Forest Ave, Dover, DE 19904",
        [UOC_ROSTER, "https://www.snicholasuoc.org/contact.html"],
        "https://www.snicholasuoc.org/",
        phones=["(302) 798-4455"],
    ),
    make_row(
        "us-de-uoc-wilmington-peter-paul",
        "uoc-usa",
        "Parish",
        "Sts. Peter and Paul Parish",
        "Sts. Peter and Paul",
        "Wilmington",
        "1406 Philadelphia Pike, Wilmington, DE 19809",
        [UOC_ROSTER, "https://www.sspeterandpauluoc.org/contact.html"],
        "https://www.sspeterandpauluoc.org/",
        ["otche@aol.com"],
        ["302-798-4455"],
    ),
]


ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}


LIVE_EXPECTATIONS = {
    ASSEMBLY_ROSTER: [
        "Number of returned parishes: 3/3",
        "St. Andrew the Apostle Mission",
    ],
    OCA_ROSTER: [
        "Parishes in Delaware",
        "St. Michael the Archangel Church",
    ],
    GOA_ROSTER: [
        "Number of returned parishes: 1/1",
        "Holy Trinity Church",
    ],
    ANTIOCHIAN_ROSTER: [
        "Antiochian Orthodox Christian Archdiocese of North America",
    ],
    UOC_ROSTER: [
        "DELAWARE",
        "St. Nicholas Parish",
        "Sts. Peter & Paul Parish",
    ],
    ACROD_ROSTER: ["Your search returned no results"],
    "https://www.stmichaelsdelaware.org/contact": [
        "mail@stmichaelsdelaware.org",
        "(302) 283-9335",
    ],
    "https://holytrinitywilmington.org/": [
        "Greek Othodox Cathedral",
        "office@holytrinitywilmington.org",
    ],
    "https://www.orthodoxdelmar.org/": [
        "33384 Mackenzie Way",
        "302-645-5791",
    ],
    "https://www.snicholasuoc.org/contact.html": [
        "870 Forest Ave.",
        "(302) 798-4455",
    ],
    "https://www.sspeterandpauluoc.org/contact.html": [
        "1406 Philadelphia Pike",
    ],
}


def normalized(value):
    """Return a stable comparison key without changing published text."""
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def identity_key(row):
    """Return a duplicate key from the name and public street address."""
    address = " ".join(row.get("address") or [])
    return normalized(row.get("name")), normalized(address)


GOARCH_PARISH_REVIEW = {'us-de-goa-wilmington-holy-trinity': {'emails': ['office@holytrinitywilmington.org',
                                                  'frchristoforosoikon@gmail.com'],
                                       'contact_sources': ['https://holytrinitywilmington.org/wp-content/uploads/2025/12/March-2026.pdf#page=2',
                                                           'https://holytrinitywilmington.org/',
                                                           'https://nj.goarch.org/parish'],
                                       'contact_checked': '2026-12-16'}}
for _row in ROWS:
    _row.update(GOARCH_PARISH_REVIEW.get(_row["id"], {}))


def clean(source):
    """Validate and copy one publication row."""
    row = {
        key: value for key, value in source.items()
        if value not in (None, "", [])
    }
    sources = list(row.get("sources") or [])
    if not sources or len(sources) > 3:
        raise ValueError("%s must cite one to three sources" % row.get("id"))
    if not all(url.startswith("https://") for url in sources):
        raise ValueError("%s carries a non-HTTPS source" % row.get("id"))
    row["sources"] = sources
    row["cite"] = list(sources)

    site = row.get("site")
    if site and not site.startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % row.get("id"))

    emails = list(row.get("emails") or [])
    phones = list(row.get("phones") or [])
    if len(emails) != len(set(address.lower() for address in emails)):
        raise ValueError("%s carries duplicate emails" % row.get("id"))
    if any("@" not in address or address != address.strip()
           for address in emails):
        raise ValueError("%s carries an invalid email" % row.get("id"))
    if len(phones) != len(set(phones)) or any(
            not phone.strip() for phone in phones):
        raise ValueError("%s carries an invalid phone" % row.get("id"))

    if emails or phones:
        contact_sources = list(row.get("contact_sources") or [])
        if not contact_sources or len(contact_sources) > 3:
            raise ValueError("%s lacks bounded contact sources" % row.get("id"))
        if not all(url.startswith("https://") for url in contact_sources):
            raise ValueError("%s carries a non-HTTPS contact source" % row.get("id"))
        if row.get("contact_checked") not in {CHECKED, GOARCH_REVIEW_DATE}:
            raise ValueError("%s has an undated contact" % row.get("id"))
    elif row.get("contact_sources") or row.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" % row.get("id"))

    if any(field in row for field in
           ("clergy", "bishop", "rector", "pastor")):
        raise ValueError("%s carries current personnel" % row.get("id"))

    text = json.dumps(row, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("%s carries forbidden punctuation" % row.get("id"))
    return row


def ledger_sources(entry):
    """Validate one ledger source bundle."""
    sources = entry.get("sources") or []
    if not sources or len(sources) > 3:
        raise ValueError("ledger entry lacks one to three sources")
    if not all(url.startswith("https://") for url in sources):
        raise ValueError("ledger entry carries a non-HTTPS source")


def check_ledger():
    """Confirm that the bounded audit and publication counts agree."""
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("country") != "US" or
            ledger.get("state") != "DE" or ledger.get("checked") != CHECKED):
        raise ValueError("Delaware candidate ledger header is stale")

    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected:
        raise ValueError("Delaware ledger count does not match source rows")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("Delaware ledger rank count is stale")
    comparison = ledger.get("assembly_comparison") or {}
    if comparison != {
            "dated_listings": 3,
            "current_matches": 3,
            "held_stale_or_unconfirmed": 0,
            "current_bodies_omitted": 2,
    }:
        raise ValueError("Delaware Assembly comparison is stale")
    totals = {
        field: sum(entry.get(field, 0) for entry in
                   ledger.get("assembly_by_jurisdiction") or [])
        for field in comparison
    }
    if totals != comparison:
        raise ValueError("Delaware Assembly jurisdiction totals disagree")

    audits = ledger.get("official_jurisdiction_audit") or []
    audited = {entry.get("parent") for entry in audits}
    required = {
        "oca-eastern-pa", "oca", "ep-new-jersey", "antiochian-na",
        "ru-eastern-america-rocor", "ru-mid-america-rocor", "uoc-usa",
        "acrod", "serbian-eastern", "mp-parishes-usa",
        "romanian-americas", "bulgarian-usa", "ge-north-america",
        "mk-america-canada", "ukraine-ocu", "albanian-americas",
        "ep-palestinian-jordanian-vicariate",
    }
    if not required.issubset(audited):
        raise ValueError("Delaware jurisdiction audit is incomplete")
    current_counts = {
        entry.get("parent"): entry.get("current_count")
        for entry in audits
    }
    for parent, expected_count in EXPECTED_COUNTS.items():
        if current_counts.get(parent) != expected_count:
            raise ValueError("Delaware audit count is stale for %s" % parent)
    for entry in audits:
        ledger_sources(entry)
    for entry in ledger.get("decisions") or []:
        ledger_sources(entry)

    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("Delaware ledger carries forbidden punctuation")
    return ledger


def build():
    """Return contributions grouped under their canonical parent rows."""
    public = json.loads(DIRECTORY_INDEX.read_text(encoding="utf-8"))
    public_rows = public.get("rows") or []
    public_ids = {row.get("id") for row in public_rows}
    missing_parents = set(EXPECTED_COUNTS) - public_ids
    if missing_parents:
        raise ValueError("unknown parent ids: %s" %
                         ", ".join(sorted(missing_parents)))

    prior_ids = {row.get("id") for row in public_rows}
    prior_keys = {
        identity_key(row)
        for row in public_rows
        if row.get("name") and row.get("address")
    }
    contributions = {}
    all_ids = set()
    all_keys = set()
    ranks = Counter()

    for source in ROWS:
        row = clean(source)
        row_id = row.get("id")
        if (not row_id or row_id in all_ids or row_id in prior_ids or
                not re.fullmatch(r"us-de-[a-z0-9-]+", row_id)):
            raise ValueError("duplicate or invalid id: %s" % row_id)
        if row.get("country") != "US" or row.get("kind") != "parish":
            raise ValueError("%s has an invalid country or kind" % row_id)
        for required in (
                "parent", "rank", "name", "local", "dedication", "seat",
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
        all_ids.add(row_id)
        all_keys.add(key)
        ranks[row["rank"]] += 1
        parent = row["parent"]
        contributions.setdefault(parent, {
            "v": 1,
            "parent": parent,
            "country": "US",
            "rows": [],
        })["rows"].append(row)

    counts = Counter(row["parent"] for row in ROWS)
    if len(ROWS) != EXPECTED_TOTAL or dict(counts) != EXPECTED_COUNTS:
        raise ValueError("Delaware parent counts do not match the audit")
    if dict(ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("Delaware rank counts do not match the audit")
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
        "with_site": sum(bool(row.get("site")) for row in rows),
        "with_email": sum(bool(row.get("emails")) for row in rows),
        "with_phone": sum(bool(row.get("phones")) for row in rows),
        "with_any_contact": sum(bool(
            row.get("emails") or row.get("phones")) for row in rows),
    }


def check_live():
    """Confirm official and body-owned source pages still carry key markers."""
    def inspect(item):
        url, markers = item
        request = Request(url, headers={
            "User-Agent": "Mozilla/5.0 Plithos directory verification",
            "Accept": "text/html,application/xhtml+xml",
        })
        with urlopen(request, timeout=45) as response:
            payload = response.read()
            content_type = response.headers.get("Content-Type", "").lower()
        if "html" not in content_type:
            raise ValueError("%s did not return HTML" % url)
        page = payload.decode("utf-8", "replace")
        page = html.unescape(re.sub(r"<[^>]+>", " ", page))
        page = re.sub(r"\s+", " ", page).casefold()
        for marker in markers:
            if marker.casefold() not in page:
                raise ValueError("%s lacks live marker %r" % (url, marker))
        return url

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        checked = list(pool.map(inspect, sorted(LIVE_EXPECTATIONS.items())))
    return len(checked)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        contributions = build()
        live_count = check_live() if args.check_live else 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("Delaware directory check failed: %s" % exc, file=sys.stderr)
        return 1

    result = summary(contributions)
    if args.json:
        print(json.dumps({
            "summary": result,
            "contributions": contributions,
        }, ensure_ascii=False, indent=2))
    else:
        print(
            "Delaware directory check passed: %d bodies, %d parents, "
            "%d sites, %d emails, %d phones" % (
                result["worship_bodies"], len(result["parents"]),
                result["with_site"], result["with_email"],
                result["with_phone"],
            )
        )
        print(
            "Delaware Assembly reconciliation: 3 dated, 3 current, "
            "0 held, 2 current omissions"
        )
        if args.check_live:
            print("Delaware live checks passed: %d source pages" % live_count)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
