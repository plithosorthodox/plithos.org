#!/usr/bin/env python3
"""Validate standalone Florida Orthodox worship-body rows.

Current competent jurisdiction rosters control publication. The dated
Assembly directory is retained as a secondary comparison and discovery source.

    python tools/directory_united_states_florida.py --check
    python tools/directory_united_states_florida.py --check --check-live
"""

import argparse
import concurrent.futures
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
SOURCE_DATA = ROOT / "tools" / "directory_united_states_florida.json"
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" / "united_states_florida.json"
)
CHECKED = "2026-11-28"
EXPECTED_TOTAL = 120
EXPECTED_COUNTS = {
    "oca-romanian": 6,
    "oca-south": 21,
    "ep-atlanta": 36,
    "antiochian-na": 17,
    "ru-eastern-america-rocor": 15,
    "acrod": 2,
    "serbian-eastern": 7,
    "uoc-usa": 2,
    "mp-parishes-usa": 2,
    "romanian-americas": 2,
    "bulgarian-usa": 2,
    "mk-america-canada": 2,
    "ukraine-ocu": 2,
    "ep-slavic-vicariate": 3,
    "ep-mon-st-irene": 1,
}
EXPECTED_RANK_COUNTS = {
    "Church": 83,
    "Mission": 19,
    "Cathedral": 8,
    "Monastery": 3,
    "Chapel": 2,
    "Parish": 2,
    "Shrine": 1,
    "Skete": 1,
    "Dependency": 1,
}
EXPECTED_CONTACT_COUNTS = {
    "with_body_site": 86,
    "with_email": 59,
    "with_phone": 109,
    "with_any_contact": 116,
}
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"


ASSEMBLY_ROSTER = (
    "https://www.assemblyofbishops.org/directories/parishes?clergy=a&"
    "searchType=parish&state=12"
)
OCA_ROSTER = "https://www.oca.org/parishes/state/FL"
GOA_ROSTER = (
    "https://parishdirectory.goarch.org/displayparishes.php?city=&clergy="
    "&metropolis=-1&parish=&searchType=parish&state=12"
)
GOA_MONASTERY_ROSTER = (
    "https://www.goarch.org/-/holy-convent-of-the-annunciation"
)
ANTIOCHIAN_ROSTER = "https://domse.org/domse-parishes/"
ROCOR_ROSTER = "https://eadiocese.org/churches?ds_state=FL"
ACROD_ROSTER = (
    "https://www.acrod.org/directories/search/parishes?parish=&clergy="
    "&city=&state=FL&deanery=&searchType=parish"
)
SERBIAN_ROSTER = "https://www.easterndiocese.org/parishlistings"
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
SLAVIC_ROSTER = "https://www.goarch.org/-/vicariate-slavic-tradition"
IRENE_ROSTER = (
    "https://ec-patr.org/entities/iera-patriarchiki-kai-stayropigiaki-"
    "moni-tis-osias-eirinis/"
)
VICARIATE_ROSTER = (
    "https://prod.goarch.org/web/greek-orthodox-archdiocese-of-america/-/"
    "vicariate-for-the-palestinian-jordanian-orthodox-christian-communities"
)


LIVE_EXPECTATIONS = {
    ASSEMBLY_ROSTER: ["Number of returned parishes: 75/75",
                      "St. Nicholas Church"],
    OCA_ROSTER: ["Parishes in Florida", "St. Nina the Enlightener Mission",
                 "Saint Stephen the Great Church"],
    GOA_ROSTER: ["Number of returned parishes: 34/34",
                 "St. Photios National Shrine"],
    GOA_MONASTERY_ROSTER: ["Annunciation of Theotokos Holy Monastery",
                           "Panagia Vlahernon"],
    ANTIOCHIAN_ROSTER: ["DOMSE Parishes & Missions",
                        "St. Barbara Antiochian Orthodox Mission"],
    ROCOR_ROSTER: ["Three Hierarchs Church", "St. Catherine the Great"],
    ACROD_ROSTER: ["Number of returned parishes: 2/2",
                   "St. Nectarios"],
    SERBIAN_ROSTER: ["St. Sava", "North Port, FL"],
    UOC_ROSTER: ["Protection of Theotokos Parish", "St. Michael Parish"],
    MOSCOW_ROSTER: ["Cape Coral, Florida", "Tampa, Florida"],
    ROMANIAN_ROSTER: ["Saint Anthony the Great Mission",
                      "St. Paisius of Neamtz"],
    BULGARIAN_ROSTER: ["St. George Orthodox Church",
                       "St. Petka Orthodox Church"],
    MACEDONIAN_ROSTER: ["Palm Beach Gardens", "New Port Richey"],
    OCU_ROSTER: ["Cooper City", "North Port"],
    SLAVIC_ROSTER: ["Cathedral of St. Matrona", "North Fort Myers"],
    IRENE_ROSTER: ["Holy Ascension Greek Orthodox Church", "Clearwater"],
    GEORGIAN_ROSTER: ["Georgian Orthodox Diocese of North America"],
    ALBANIAN_ROSTER: ["Parishes"],
}
BOT_BLOCKED_SOURCES = {
    GOA_MONASTERY_ROSTER: 403,
    SLAVIC_ROSTER: 403,
}
BROWSER_ONLY_SITES = {
    "https://www.stdemetriosdaytona.org/",
    "https://gnvorthodox.com/",
    "https://www.saintmarkboca.net/",
    "https://stkatherinenaples.org/",
    "https://holycrossoc.org/",
    "https://stpaulnaples.org/",
    "https://steliasaoc.org/",
    "https://www.saintvladimirmiami.com/home-en",
}


_SOURCE_PAYLOAD = json.loads(SOURCE_DATA.read_text(encoding="utf-8"))
_SOURCE_ROWS = [
    row for group in _SOURCE_PAYLOAD["rows_by_parent"].values()
    for row in group
]
_ENGLISH_ROWS = (
    _SOURCE_ROWS + list(_SOURCE_PAYLOAD["parent_definitions"].values())
)
ENGLISH_NAMES = {row["id"]: row["name"] for row in _ENGLISH_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in _ENGLISH_ROWS}


def normalized(value):
    """Return a stable comparison key without changing published text."""
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def identity_key(row):
    """Return a duplicate key from the name and public address."""
    address = " ".join(row.get("address") or [])
    return normalized(row.get("name")), normalized(address)


def clean(source):
    """Validate and copy one publication row."""
    row = {key: value for key, value in source.items()
           if value not in (None, "", [])}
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
            raise ValueError("%s carries a non-HTTPS contact source" %
                             row.get("id"))
        if row.get("contact_checked") != CHECKED:
            raise ValueError("%s has an undated contact" % row.get("id"))
    elif row.get("contact_sources") or row.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" %
                         row.get("id"))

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


def check_parent_definitions(payload):
    """Validate standalone parent rows required for integration."""
    definitions = payload.get("parent_definitions") or {}
    if set(definitions) != {"ep-slavic-vicariate"}:
        raise ValueError("Florida external parent definitions are stale")
    row = clean(definitions["ep-slavic-vicariate"])
    if (row.get("parent") != "constantinople" or
            row.get("kind") != "diocese" or
            row.get("rank") != "Archiepiscopal Vicariate" or
            row.get("seat") != "Dania Beach, Florida"):
        raise ValueError("Florida Slavic Vicariate parent is malformed")
    return definitions


def parent_rows():
    """Return the validated parent rows Florida introduces."""
    definitions = check_parent_definitions(_SOURCE_PAYLOAD)
    return [clean(definitions[row_id]) for row_id in sorted(definitions)]


def check_ledger():
    """Confirm bounded audit, held leads, and reconciliation counts."""
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("country") != "US" or
            ledger.get("state") != "FL" or ledger.get("checked") != CHECKED):
        raise ValueError("Florida candidate ledger header is stale")
    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected:
        raise ValueError("Florida ledger count does not match rows")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("Florida ledger rank count is stale")
    if ledger.get("contact_summary") != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Florida ledger contact count is stale")
    if ledger.get("held_summary") != {
            "held_bodies": 9,
            "dated_assembly_held": 7,
            "official_wrong_state": 1,
            "search_only_unverified": 1,
    }:
        raise ValueError("Florida held-body count is stale")
    comparison = ledger.get("assembly_comparison") or {}
    if comparison != {
            "dated_listings": 75,
            "current_matches": 68,
            "held_stale_or_unconfirmed": 7,
            "current_bodies_omitted": 52,
    }:
        raise ValueError("Florida Assembly comparison is stale")
    totals = {
        field: sum(entry.get(field, 0) for entry in
                   ledger.get("assembly_by_jurisdiction") or [])
        for field in comparison
    }
    if totals != comparison:
        raise ValueError("Florida Assembly jurisdiction totals disagree")
    audits = ledger.get("official_jurisdiction_audit") or []
    current_counts = {
        entry.get("parent"): entry.get("current_count") for entry in audits
    }
    for parent, expected_count in EXPECTED_COUNTS.items():
        if current_counts.get(parent) != expected_count:
            raise ValueError("Florida audit count is stale for %s" % parent)
    required_zero = {
        "ge-north-america", "albanian-americas",
        "ep-palestinian-jordanian-vicariate",
    }
    if not required_zero.issubset(current_counts):
        raise ValueError("Florida zero-result jurisdiction audit is incomplete")
    candidates = ledger.get("candidates") or []
    if len(candidates) != 9:
        raise ValueError("Florida candidate count is stale")
    candidate_ids = [entry.get("candidate_id") for entry in candidates]
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Florida candidate ids are not unique")
    site_exclusions = ledger.get("site_exclusions") or []
    excluded_rows = [entry.get("row_id") for entry in site_exclusions]
    if (len(site_exclusions) != 13 or
            len(excluded_rows) != len(set(excluded_rows)) or
            not set(excluded_rows).issubset(
                {row.get("id") for row in _SOURCE_ROWS})):
        raise ValueError("Florida site exclusion ledger is stale")
    live_sites = {row.get("site") for row in _SOURCE_ROWS if row.get("site")}
    if any(entry.get("url") in live_sites for entry in site_exclusions):
        raise ValueError("Florida excluded site remains on a publication row")
    for collection in (audits, candidates, site_exclusions,
                       ledger.get("decisions") or []):
        for entry in collection:
            ledger_sources(entry)
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("Florida ledger carries forbidden punctuation")
    return ledger


def build():
    """Return contributions grouped under their canonical parents."""
    payload = json.loads(SOURCE_DATA.read_text(encoding="utf-8"))
    if (payload.get("v") != 1 or payload.get("country") != "US" or
            payload.get("state") != "FL" or payload.get("checked") != CHECKED):
        raise ValueError("Florida source data header is stale")
    groups = payload.get("rows_by_parent") or {}
    if set(groups) != set(EXPECTED_COUNTS):
        raise ValueError("Florida parent assertions do not match source groups")
    definitions = check_parent_definitions(payload)

    public = json.loads(DIRECTORY_INDEX.read_text(encoding="utf-8"))
    public_rows = public.get("rows") or []
    public_ids = {row.get("id") for row in public_rows}
    missing_parents = set(groups) - public_ids - set(definitions)
    if missing_parents:
        raise ValueError("unknown parent ids: %s" %
                         ", ".join(sorted(missing_parents)))
    prior_keys = {
        identity_key(row) for row in public_rows
        if row.get("name") and row.get("address")
    }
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
                    not re.fullmatch(r"us-fl-[a-z0-9-]+", row_id)):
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
            all_ids.add(row_id)
            all_keys.add(key)
            ranks[row["rank"]] += 1
            rows.append(row)
        expected = EXPECTED_COUNTS[parent]
        if len(rows) != expected:
            raise ValueError("%s must contribute %d rows, found %d" %
                             (parent, expected, len(rows)))
        contributions[parent] = {
            "v": 1, "parent": parent, "country": "US", "rows": rows,
        }
    if len(all_ids) != EXPECTED_TOTAL:
        raise ValueError("Florida must contribute exactly %d rows" %
                         EXPECTED_TOTAL)
    if dict(ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("Florida rank counts do not match audit")
    result = summary(contributions)
    observed_contacts = {
        key: result[key] for key in EXPECTED_CONTACT_COUNTS
    }
    if observed_contacts != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Florida contact counts do not match audit")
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
    """Fetch one HTML page with the directory verification identity."""
    request = Request(url, headers={
        "User-Agent": "Mozilla/5.0 Plithos directory verification",
        "Accept": "text/html,application/xhtml+xml",
    })
    with urlopen(request, timeout=45) as response:
        payload = response.read()
        content_type = response.headers.get("Content-Type", "").lower()
        final_url = response.geturl()
    if "html" not in content_type:
        raise ValueError("%s did not return HTML" % url)
    return final_url, payload.decode("utf-8", "replace")


def check_live():
    """Confirm official sources and body sites still answer over HTTPS."""
    def inspect_source(item):
        url, markers = item
        try:
            unused, page = fetch_html(url)
        except HTTPError as exc:
            if BOT_BLOCKED_SOURCES.get(url) != exc.code:
                raise ValueError("%s returned HTTP %d" % (url, exc.code))
            return "browser-only:%s" % url
        text = html.unescape(re.sub(r"<[^>]+>", " ", page))
        text = re.sub(r"\s+", " ", text).casefold()
        for marker in markers:
            if marker.casefold() not in text:
                raise ValueError("%s lacks live marker %r" % (url, marker))
        return url

    def inspect_site(row):
        url = row["site"]
        try:
            final_url, page = fetch_html(url)
        except HTTPError as exc:
            if exc.code not in {403, 406, 429, 503}:
                raise
            return "browser-only:%s" % url
        except URLError as exc:
            raise ValueError("%s failed: %s" % (url, exc.reason))
        if not final_url.startswith("https://"):
            raise ValueError("%s redirected away from HTTPS" % url)
        words = [word for word in re.findall(r"[A-Za-z]+", row["name"])
                 if len(word) > 3 and word.lower() not in {
                     "church", "orthodox", "mission", "saint", "saints",
                     "parish", "cathedral", "monastery", "greek",
                     "serbian", "ukrainian", "romanian", "bulgarian",
                 }]
        text = html.unescape(re.sub(r"<[^>]+>", " ", page)).casefold()
        if words and not any(word.casefold() in text for word in words):
            if url in BROWSER_ONLY_SITES:
                return "browser-only:%s" % url
            raise ValueError("%s does not identify %s" % (url, row["id"]))
        return url

    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        sources = list(pool.map(
            inspect_source, sorted(LIVE_EXPECTATIONS.items())))
        sites = list(pool.map(
            inspect_site, [row for row in _SOURCE_ROWS if row.get("site")]))
    source_browser_only = sum(
        value.startswith("browser-only:") for value in sources)
    if source_browser_only != len(BOT_BLOCKED_SOURCES):
        raise ValueError("Florida browser-only source count changed")
    site_browser_only = sum(
        value.startswith("browser-only:") for value in sites)
    return len(sources), len(sites), source_browser_only, site_browser_only


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", required=True)
    parser.add_argument("--check-live", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        contributions = build()
        live = check_live() if args.check_live else (0, 0, 0, 0)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("Florida directory check failed: %s" % exc, file=sys.stderr)
        return 1
    result = summary(contributions)
    if args.json:
        print(json.dumps({"summary": result,
                          "parent_definitions":
                          _SOURCE_PAYLOAD["parent_definitions"],
                          "contributions": contributions},
                         ensure_ascii=False, indent=2))
    else:
        print(
            "Florida directory check passed: %d bodies, %d parents, "
            "%d sites, %d emails, %d phones" % (
                result["worship_bodies"], len(result["parents"]),
                result["with_body_site"], result["with_email"],
                result["with_phone"])
        )
        print(
            "Florida Assembly reconciliation: 75 dated, 68 current, "
            "7 held, 52 current omissions; 9 held bodies overall"
        )
        if args.check_live:
            print(
                "Florida live checks passed: %d official sources, %d body "
                "sites, %d browser-only sources, %d browser-only sites" % live
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
