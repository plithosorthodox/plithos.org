#!/usr/bin/env python3
"""Validate standalone District of Columbia Orthodox worship-body rows.

Current competent jurisdiction rosters control publication. The Assembly
directory is retained as a secondary comparison and discovery source only.

    python tools/directory_united_states_district_of_columbia.py --check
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
    ROOT / "tools" / "directory_candidates" /
    "united_states_district_of_columbia.json"
)
CHECKED = "2026-11-28"
GOARCH_REVIEW_DATE = "2026-12-16"
EXPECTED_TOTAL = 8
EXPECTED_COUNTS = {
    "oca-bulgarian": 1,
    "oca-washington": 1,
    "goarch": 2,
    "antiochian-na": 1,
    "ru-eastern-america-rocor": 2,
    "ge-north-america": 1,
}
EXPECTED_RANK_COUNTS = {"Church": 3, "Cathedral": 3, "Chapel": 1, "Worship Site": 1}
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"


ASSEMBLY_ROSTER = (
    "https://www.assemblyofbishops.org/directories/parishes?clergy=a&"
    "searchType=parish&state=10"
)
OCA_ROSTER = "https://www.oca.org/parishes/state/DC"
GOA_ROSTER = (
    "https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&"
    "metropolis=-1&parish=&searchType=parish&state=10"
)
ANTIOCHIAN_ROSTER = "https://www.antiochian.us/parishes"
ROCOR_ROSTER = "https://eadiocese.org/churches?ds_state=DC"
ACROD_ROSTER = (
    "https://www.acrod.org/directories/search/parishes?parish=&clergy=&"
    "city=&state=DC&deanery=&searchType=parish"
)
SERBIAN_ROSTER = "https://www.serborth.org/parishes?sortby=state"
UOC_ROSTER = "https://uocofusa.org/directories_parishes"
MOSCOW_ROSTER = "https://mospatusa.com/parishdirectory.html"
ROMANIAN_ROSTER = (
    "https://www.mitropolia.us/index.php/en/structure/parish-directory"
)
BULGARIAN_ROSTER = "https://www.bulgariandiocese.org/parishdirectory"
MACEDONIAN_ROSTER = "https://www.m-p-c.org/?page_id=164"
GEORGIAN_ROSTER = "https://www.eklesia.us/georgian-orthodox-churches/"
OCU_ROSTER = "https://uockp.net/parishes"
ALBANIAN_ROSTER = "https://albanianarchdiocese.org/parishes"
VICARIATE_ROSTER = (
    "https://prod.goarch.org/web/greek-orthodox-archdiocese-of-america/-/"
    "vicariate-for-the-palestinian-jordanian-orthodox-christian-communities"
)


def make_row(row_id, parent, rank, name, dedication, address, sources,
             site=None, emails=None, phones=None):
    """Create one source-faithful row without current personnel fields."""
    row = {
        "id": row_id,
        "parent": parent,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": name,
        "dedication": dedication,
        "seat": "Washington",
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
        "us-dc-oca-bulgarian-saint-george", "oca-bulgarian", "Church",
        "St. George Church", "St. George",
        "c/o George B Georgiev, 3900 McKinley St NW, Washington, DC 20015",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-bu-wdcsgc"],
        emails=["seangz@msn.com"], phones=["301-962-8709"]),
    make_row(
        "us-dc-oca-saint-nicholas-cathedral", "oca-washington", "Cathedral",
        "St. Nicholas Cathedral", "St. Nicholas",
        "3500 Massachusetts Ave NW, Washington, DC 20007",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-wa-wdcsnk",
         "https://www.stnicholasdc.org/"],
        "https://www.stnicholasdc.org/",
        ["office@stnicholasdc.org", "dean@stnicholasdc.org",
         "fr.david@stnicholasdc.org", "priestvalery@stnicholasdc.org"],
        ["202-333-5060", "516-922-0550"]),
    make_row(
        "us-dc-goa-saint-sophia-cathedral", "goarch", "Cathedral",
        "Saint Sophia Cathedral", "Saint Sophia",
        "2815 36th St NW, Washington, DC 20007",
        [GOA_ROSTER, "https://www.saintsophiadc.org/"],
        "https://www.saintsophiadc.org/",
        ["office@saintsophiadc.com", "ptpoulos@saintsophiadc.com"],
        ["202.333.4730", "202-838-1553", "202-899-7801"]),
    make_row(
        "us-dc-antiochian-saint-george", "antiochian-na", "Church",
        "St. George Church", "St. George",
        "4335 16th St NW, Washington, DC 20011-7011",
        [ANTIOCHIAN_ROSTER, "https://www.saintgeorge.org/contact"],
        "https://www.saintgeorge.org/", ["office@saintgeorge.org"],
        ["(202) 723-5335"]),
    make_row(
        "us-dc-rocor-saint-john-baptist-cathedral",
        "ru-eastern-america-rocor", "Cathedral",
        "St. John the Baptist Cathedral", "St. John the Baptist",
        "4001 17th St NW, Washington, DC 20011-5302",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes?id=27&type=details",
         "https://stjohndc.org/"],
        "https://stjohndc.org/", ["vpotapov@comcast.net"],
        ["(202) 726-3000"]),
    make_row(
        "us-dc-georgian-saint-tamar", "ge-north-america", "Church",
        "St. Tamar Georgian Orthodox Church", "St. Tamar",
        "1215 Massachusetts Ave NW, Washington, DC 20005",
        [GEORGIAN_ROSTER, "https://www.sttamardc.org/"],
        "https://www.sttamardc.org/", ["sttamardc@gmail.com"],
        ["571-213-8895"]),
]



LIVE_EXPECTATIONS = {
    ASSEMBLY_ROSTER: ["Number of returned parishes: 4/4",
                      "St. Gregory Church"],
    OCA_ROSTER: ["Parishes in the District of Columbia",
                 "St. George Church", "St. Nicholas Cathedral"],
    GOA_ROSTER: ["Number of returned parishes: 1/1",
                 "Saint Sophia Cathedral"],
    ANTIOCHIAN_ROSTER: [
        "Antiochian Orthodox Christian Archdiocese of North America"],
    ROCOR_ROSTER: ["Iveron Icon Cemetery Chapel",
                   "St. John the Baptist Cathedral"],
    ACROD_ROSTER: ["Your search returned no results"],
    SERBIAN_ROSTER: ["138 parishes"],
    UOC_ROSTER: ["Diocesan Hierarchs"],
    MOSCOW_ROSTER: ["Parish Directory"],
    ROMANIAN_ROSTER: ["Romanian Orthodox Metropolia of the Americas"],
    BULGARIAN_ROSTER: ["Parish Directory"],
    MACEDONIAN_ROSTER: ["American", "Canadian"],
    GEORGIAN_ROSTER: ["St. Tamar Georgian Orthodox Church",
                      "Washington, D.C."],
    OCU_ROSTER: ["Parishes"],
    ALBANIAN_ROSTER: ["Parishes"],
}


def normalized(value):
    """Return a stable comparison key without changing published text."""
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def identity_key(row):
    address = " ".join(row.get("address") or [])
    return normalized(row.get("name")), normalized(address)


GOARCH_PARISH_REVIEW = {'us-dc-goa-saint-sophia-cathedral': {'phones': ['202-333-4730'],
                                      'contact_sources': ['https://www.saintsophiadc.org/contact/',
                                                          'https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&metropolis=-1&parish=&searchType=parish&state=10'],
                                      'contact_checked': '2026-12-16'}}
for _row in ROWS:
    _row.update(GOARCH_PARISH_REVIEW.get(_row["id"], {}))
ROWS.extend([{'id': 'us-dc-goa-saint-sophia-cathedral-chapel',
  'parent': 'us-dc-goa-saint-sophia-cathedral',
  'kind': 'parish',
  'rank': 'Chapel',
  'name': 'Chapel at Saint Sophia Greek Orthodox Cathedral',
  'seat': 'Washington',
  'country': 'US',
  'address': ['2815 36th Street NW, Washington, DC 20007'],
  'sources': ['https://fliphtml5.com/wltcc/bulletin_2026-08-30/',
              'https://fliphtml5.com/wltcc/mzrh/Herald_June_2025/',
              'https://www.saintsophiadc.org/contact/'],
  'checked': '2026-12-16',
  'phones': ['202-333-4730'],
  'emails': ['office@saintsophiadc.com'],
  'contact_sources': ['https://www.saintsophiadc.org/contact/',
                      'https://fliphtml5.com/wltcc/bulletin_2026-08-30/'],
  'contact_checked': '2026-12-16',
  'local': 'Chapel at Saint Sophia Greek Orthodox Cathedral',
  'dedication': 'Saint Sophia Cathedral Chapel'}])


ROWS.append({'id': 'us-dc-rocor-georgetown-copley-crypt-orthodox-worship',
 'parent': 'ru-eastern-america-rocor',
 'kind': 'parish',
 'rank': 'Worship Site',
 'name': "Orthodox Worship at Georgetown University's Copley Crypt Chapel",
 'seat': 'Washington',
 'country': 'US',
 'address': ['Copley Hall, Hilltop Campus, Georgetown University',
             '3700 O Street NW, Washington, DC 20057'],
 'sources': ['https://campusministry.georgetown.edu/faith-traditions/orthodox/',
             'https://campusministry.georgetown.edu/copley_crypt/',
             'https://www.eadiocese.org/contact/793/archpriest-david-pratt/'],
 'site': 'https://campusministry.georgetown.edu/faith-traditions/orthodox/',
 'checked': '2026-12-16',
 'phones': ['202-687-4300'],
 'emails': ['orthodoxlife@georgetown.edu'],
 'contact_sources': ['https://campusministry.georgetown.edu/faith-traditions/orthodox/',
                     'https://campusministry.georgetown.edu/copley_crypt/'],
 'contact_checked': '2026-12-16',
 'local': "Orthodox Worship at Georgetown University's Copley Crypt Chapel",
 'dedication': 'Georgetown University Copley Crypt Chapel'})

ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {"Washington": "Washington"}


def clean(source):
    row = {key: value for key, value in source.items()
           if value not in (None, "", [])}
    sources = list(row.get("sources") or [])
    if not sources or len(sources) > 3:
        raise ValueError("%s must cite one to three sources" % row.get("id"))
    if not all(url.startswith("https://") for url in sources):
        raise ValueError("%s carries a non-HTTPS source" % row.get("id"))
    row["sources"] = sources
    row["cite"] = list(sources)
    if row.get("site") and not row["site"].startswith("https://"):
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
        if not row.get("contact_sources") or len(row["contact_sources"]) > 3:
            raise ValueError("%s lacks bounded contact sources" % row.get("id"))
        if row.get("contact_checked") not in {CHECKED, GOARCH_REVIEW_DATE}:
            raise ValueError("%s has an undated contact" % row.get("id"))
    if any(field in row for field in
           ("clergy", "bishop", "rector", "pastor")):
        raise ValueError("%s carries current personnel" % row.get("id"))
    text = json.dumps(row, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("%s carries forbidden punctuation" % row.get("id"))
    return row


def ledger_sources(entry):
    sources = entry.get("sources") or []
    if not sources or len(sources) > 3:
        raise ValueError("ledger entry lacks one to three sources")
    if not all(url.startswith("https://") for url in sources):
        raise ValueError("ledger entry carries a non-HTTPS source")


def check_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("country") != "US" or
            ledger.get("state") != "DC" or ledger.get("checked") != CHECKED):
        raise ValueError("District of Columbia ledger header is stale")
    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected:
        raise ValueError("District of Columbia ledger count does not match")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("District of Columbia rank count is stale")
    comparison = ledger.get("assembly_comparison") or {}
    if comparison != {
            "dated_listings": 4,
            "current_matches": 3,
            "held_stale_or_unconfirmed": 1,
            "current_bodies_omitted": 3,
    }:
        raise ValueError("District of Columbia Assembly comparison is stale")
    totals = {
        field: sum(entry.get(field, 0) for entry in
                   ledger.get("assembly_by_jurisdiction") or [])
        for field in comparison
    }
    if totals != comparison:
        raise ValueError("District of Columbia Assembly totals disagree")
    audits = ledger.get("official_jurisdiction_audit") or []
    audited = {entry.get("parent") for entry in audits}
    required = set(EXPECTED_COUNTS) | {
        "acrod", "serbian-eastern", "uoc-usa", "mp-parishes-usa",
        "romanian-americas", "bulgarian-usa", "mk-america-canada",
        "ukraine-ocu", "albanian-americas",
        "ep-palestinian-jordanian-vicariate",
    }
    if not required.issubset(audited):
        raise ValueError("District of Columbia jurisdiction audit incomplete")
    current_counts = {
        entry.get("parent"): entry.get("published_count", entry.get("current_count")) for entry in audits
    }
    for parent, expected_count in EXPECTED_COUNTS.items():
        if current_counts.get(parent) != expected_count:
            raise ValueError("District of Columbia count stale for %s" %
                             parent)
    for field in ("official_jurisdiction_audit", "candidates", "decisions"):
        for entry in ledger.get(field) or []:
            ledger_sources(entry)
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("District of Columbia ledger has forbidden punctuation")
    return ledger


def build():
    public = json.loads(DIRECTORY_INDEX.read_text(encoding="utf-8"))
    public_rows = public.get("rows") or []
    public_ids = {row.get("id") for row in public_rows}
    missing_parents = set(EXPECTED_COUNTS) - public_ids
    if missing_parents:
        raise ValueError("unknown parent ids: %s" %
                         ", ".join(sorted(missing_parents)))
    prior_ids = {row.get("id") for row in public_rows}
    prior_keys = {identity_key(row) for row in public_rows
                  if row.get("name") and row.get("address")}
    contributions = {}
    all_ids = set()
    all_keys = set()
    ranks = Counter()
    branch_ids = {parent: parent for parent in EXPECTED_COUNTS}
    for source in ROWS:
        row = clean(source)
        row_id = row.get("id")
        if (not row_id or row_id in all_ids or row_id in prior_ids or
                not re.fullmatch(r"us-dc-[a-z0-9-]+", row_id)):
            raise ValueError("duplicate or invalid id: %s" % row_id)
        if row.get("country") != "US" or row.get("kind") != "parish":
            raise ValueError("%s has an invalid country or kind" % row_id)
        for required in ("parent", "rank", "name", "local", "dedication",
                         "seat", "address"):
            if not row.get(required):
                raise ValueError("%s lacks %s" % (row_id, required))
        key = identity_key(row)
        if key in prior_keys or key in all_keys:
            raise ValueError("%s duplicates a published body" % row_id)
        all_ids.add(row_id)
        all_keys.add(key)
        ranks[row["rank"]] += 1
        parent = branch_ids.get(row["parent"])
        if not parent:
            raise ValueError("%s is grouped under the wrong parent" % row_id)
        branch_ids[row_id] = parent
        contributions.setdefault(parent, {
            "v": 1, "parent": parent, "country": "US", "rows": [],
        })["rows"].append(row)
    counts = {parent: len(payload["rows"]) for parent, payload in contributions.items()}
    if len(ROWS) != EXPECTED_TOTAL or dict(counts) != EXPECTED_COUNTS:
        raise ValueError("District of Columbia parent counts do not match")
    if dict(ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("District of Columbia ranks do not match")
    check_ledger()
    return contributions


def summary(contributions):
    rows = [row for payload in contributions.values()
            for row in payload["rows"]]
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
        return len(list(pool.map(inspect, sorted(LIVE_EXPECTATIONS.items()))))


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
        print("District of Columbia directory check failed: %s" % exc,
              file=sys.stderr)
        return 1
    result = summary(contributions)
    if args.json:
        print(json.dumps({"summary": result, "contributions": contributions},
                         ensure_ascii=False, indent=2))
    else:
        print(
            "District of Columbia directory check passed: %d bodies, "
            "%d parents, %d sites, %d emails, %d phones" % (
                result["worship_bodies"], len(result["parents"]),
                result["with_site"], result["with_email"],
                result["with_phone"])
        )
        print(
            "District of Columbia Assembly reconciliation: 4 dated, "
            "3 current, 1 held, 3 current omissions"
        )
        if args.check_live:
            print("District of Columbia live checks passed: %d source pages" %
                  live_count)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
