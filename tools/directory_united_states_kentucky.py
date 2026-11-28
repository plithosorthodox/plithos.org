#!/usr/bin/env python3
"""Validate standalone Kentucky Orthodox worship-body rows.

Current competent jurisdiction rosters control publication. Broad directories
and map results are retained only as comparison or candidate evidence.

    python tools/directory_united_states_kentucky.py --check
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DIRECTORY_INDEX = ROOT / "data" / "directory.v1.json"
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "united_states_kentucky.json"
)
CHECKED = "2026-11-28"
EXPECTED_TOTAL = 8
EXPECTED_COUNTS = {
    "oca-south": 2,
    "ep-detroit": 2,
    "antiochian-na": 3,
    "ru-eastern-america-rocor": 1,
}
EXPECTED_RANK_COUNTS = {
    "Church": 5,
    "Mission": 2,
    "Mission Station": 1,
}
EXPECTED_CONTACT_COUNTS = {
    "with_body_site": 8,
    "with_email": 8,
    "with_phone": 8,
    "with_any_contact": 8,
}
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"


ASSEMBLY_ROSTER = (
    "https://www.assemblyofbishops.org/directories/parishes?city=&clergy=&"
    "parish=&searchType=parish&state=22"
)
OCA_ROSTER = "https://www.oca.org/parishes/state/KY"
GOA_ROSTER = "https://www.detroit.goarch.org/about/parishes"
ANTIOCHIAN_ROSTER = "https://www.antiochian.us/parishes"
ROCOR_ROSTER = "https://eadiocese.org/churches?ds_state=KY"
ACROD_ROSTER = (
    "https://www.acrod.org/directories/search/parishes?parish=&clergy=&"
    "city=&state=KY&deanery=&searchType=parish"
)
SERBIAN_ROSTER = "https://www.serborth.org/parishes?sortby=state"
UOC_ROSTER = "https://uocofusa.org/directories_parishes"
ROMANIAN_ROSTER = (
    "https://www.mitropolia.us/index.php/en/structure/parish-directory"
)
BULGARIAN_ROSTER = "https://www.bulgariandiocese.org/parishdirectory"
MOSCOW_ROSTER = "https://mospatusa.com/parishdirectory.html"
MACEDONIAN_ROSTER = "https://www.m-p-c.org/?page_id=164"
GEORGIAN_ROSTER = "https://www.eklesia.us/georgian-orthodox-churches/"
OCU_ROSTER = "https://uockp.net/parishes"
ALBANIAN_ROSTER = "https://albanianarchdiocese.org/parishes"
SLAVIC_ROSTER = "https://www.goarch.org/-/vicariate-slavic-tradition"
PALESTINIAN_ROSTER = (
    "https://prod.goarch.org/web/greek-orthodox-archdiocese-of-america/-/"
    "vicariate-for-the-palestinian-jordanian-orthodox-christian-communities"
)


def make_row(row_id, parent, rank, name, dedication, seat, address,
             sources, site=None, emails=None, phones=None, kind="parish"):
    """Create one source-faithful row without current personnel fields."""
    row = {
        "id": row_id,
        "parent": parent,
        "kind": kind,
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
        "us-ky-oca-berea-saint-nina", "oca-south", "Mission Station",
        "St. Nina Mission Station", "St. Nina", "Berea",
        "213 Pauline Dr, Suite 5, Berea, KY 40403-8004",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-bersnm",
         "https://stninaorthodox.org/"],
        "https://stninaorthodox.org/",
        ["fr.david@bluegrassorthodox.org",
         "fr.giorgi@bluegrassorthodox.org",
         "fr.justin@bluegrassorthodox.org"],
        ["859-361-2823", "859-881-8144"]),
    make_row(
        "us-ky-oca-nicholasville-saint-athanasius", "oca-south", "Church",
        "St. Athanasius Church", "St. Athanasius", "Nicholasville",
        "100 Lime Ln, Nicholasville, KY 40356-4500",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-nicsac",
         "https://www.bluegrassorthodox.org/"],
        "https://www.bluegrassorthodox.org/",
        ["dcn.simeon@bluegrassorthodox.org",
         "fatherdavid@orthodoxdenver.org",
         "fr.david@bluegrassorthodox.org",
         "fr.justin@bluegrassorthodox.org", "simeonsiskar@gmail.com"],
        ["303-294-0938", "859-361-2823", "859-539-6840",
         "859-858-2693", "859-881-8144", "859-940-2260"]),

    make_row(
        "us-ky-goa-louisville-assumption", "ep-detroit", "Church",
        "Assumption Church", "Assumption of the Theotokos", "Louisville",
        "930 Ormsby Lane, Louisville, KY 40242-4536",
        [GOA_ROSTER, "https://www.greekorthodoxlou.org/contact-us/"],
        "https://www.greekorthodoxlou.org/",
        ["office@agoclou.org", "priest@agoclou.org",
         "president@agoclou.org"], ["502-425-7775"]),
    make_row(
        "us-ky-goa-lexington-panagia-pantovasilissa", "ep-detroit",
        "Church", "Panagia Pantovasilissa Church",
        "Panagia Pantovasilissa", "Lexington",
        "3001 Tates Creek Road, Lexington, KY 40502-2952",
        [GOA_ROSTER, "https://www.goclex.org/contact"],
        "https://www.goclex.org/", ["goclex@gmail.com"],
        ["859-266-1921"]),

    make_row(
        "us-ky-antiochian-lexington-saint-andrew", "antiochian-na",
        "Church", "St. Andrew Church", "St. Andrew", "Lexington",
        "1136 Higbee Mill Rd, Lexington, KY 40503-4266",
        [ANTIOCHIAN_ROSTER, "https://www.standrewlexington.org/"],
        "https://www.standrewlexington.org/",
        ["kygall@aol.com", "parishupdates@standrewlexington.org"],
        ["859-223-5091"]),
    make_row(
        "us-ky-antiochian-louisville-saint-michael", "antiochian-na",
        "Church", "St. Michael Church", "St. Michael", "Louisville",
        "3701 Saint Michael Church Dr, Louisville, KY 40220-2081",
        [ANTIOCHIAN_ROSTER, "https://www.orthodoxky.com/"],
        "https://www.orthodoxky.com/",
        ["office@orthodoxky.com", "info@orthodoxky.com"],
        ["502-454-3378"]),
    make_row(
        "us-ky-antiochian-bowling-green-holy-apostles", "antiochian-na",
        "Mission", "Holy Apostles Mission", "Holy Apostles",
        "Bowling Green", "4358 Smallhouse Road, Bowling Green, KY 42104-7586",
        [ANTIOCHIAN_ROSTER, "https://www.holyapostlesbg.org/"],
        "https://www.holyapostlesbg.org/",
        ["holyapostlesbg@gmail.com", "admin@holyapostlesbg.org"],
        ["270-495-0033"]),

    make_row(
        "us-ky-rocor-winchester-saint-matrona", "ru-eastern-america-rocor",
        "Mission", "St. Matrona of Moscow Mission",
        "St. Matrona of Moscow", "Winchester",
        "152 West Broadway St, Winchester, KY 40391",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes?id=145&type=details",
         "https://stmatrona.org"],
        "https://stmatrona.org", ["info@stmatrona.org"],
        ["859-202-3814"]),
]


ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}


def normalized(value):
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def identity_key(row):
    return normalized(row.get("name")), normalized(
        " ".join(row.get("address") or []))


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
    if len(emails) != len(set(value.lower() for value in emails)) or any(
            "@" not in value or value != value.strip() for value in emails):
        raise ValueError("%s carries an invalid email" % row.get("id"))
    if len(phones) != len(set(phones)) or any(
            not value.strip() for value in phones):
        raise ValueError("%s carries an invalid phone" % row.get("id"))
    if emails or phones:
        contact_sources = list(row.get("contact_sources") or [])
        if not contact_sources or len(contact_sources) > 3:
            raise ValueError("%s lacks bounded contact sources" % row.get("id"))
        if row.get("contact_checked") != CHECKED:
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
            ledger.get("state") != "KY" or ledger.get("checked") != CHECKED):
        raise ValueError("Kentucky candidate ledger header is stale")
    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected:
        raise ValueError("Kentucky ledger count does not match rows")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("Kentucky ledger rank count is stale")
    if ledger.get("contact_summary") != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Kentucky ledger contact count is stale")
    if ledger.get("held_summary") != {
            "held_bodies": 2,
            "excluded_nonseparate_or_false_category": 3,
    }:
        raise ValueError("Kentucky held-body count is stale")
    comparison = ledger.get("assembly_comparison") or {}
    if comparison != {
            "dated_listings": 6,
            "current_matches": 6,
            "held_stale_or_unconfirmed": 0,
            "current_bodies_omitted": 2,
    }:
        raise ValueError("Kentucky Assembly comparison is stale")
    totals = {
        field: sum(entry.get(field, 0) for entry in
                   ledger.get("assembly_by_jurisdiction") or [])
        for field in comparison
    }
    if totals != comparison:
        raise ValueError("Kentucky Assembly subtotals disagree")
    audits = ledger.get("official_jurisdiction_audit") or []
    audited = {entry.get("parent") for entry in audits}
    required = {
        "oca-south", "ep-detroit", "antiochian-na",
        "ru-eastern-america-rocor", "acrod", "serbian-eastern",
        "serbian-midwestern", "uoc-usa", "romanian-americas",
        "bulgarian-usa", "mp-parishes-usa", "mk-america-canada",
        "ge-north-america", "ukraine-ocu", "albanian-americas",
        "ep-slavic-vicariate", "ep-palestinian-jordanian-vicariate",
    }
    if not required.issubset(audited):
        raise ValueError("Kentucky jurisdiction audit is incomplete")
    current_counts = {
        entry.get("parent"): entry.get("current_count") for entry in audits
    }
    for parent, count in EXPECTED_COUNTS.items():
        if current_counts.get(parent) != count:
            raise ValueError("Kentucky audit count is stale for %s" % parent)
    if len(ledger.get("candidates") or []) != 5:
        raise ValueError("Kentucky held-lead count is stale")
    for group in (audits, ledger.get("candidates") or [],
                  ledger.get("decisions") or []):
        for entry in group:
            ledger_sources(entry)
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("Kentucky ledger carries forbidden punctuation")
    return ledger


def summary(contributions):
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


def build():
    public = json.loads(DIRECTORY_INDEX.read_text(encoding="utf-8"))
    public_rows = public.get("rows") or []
    public_ids = {row.get("id") for row in public_rows}
    missing_parents = set(EXPECTED_COUNTS) - public_ids
    if missing_parents:
        raise ValueError("unknown parent ids: %s" %
                         ", ".join(sorted(missing_parents)))
    prior_keys = {
        identity_key(row) for row in public_rows
        if row.get("name") and row.get("address")
    }
    contributions = {}
    all_ids = set()
    all_keys = set()
    ranks = Counter()
    for source in ROWS:
        row = clean(source)
        row_id = row.get("id")
        if (not row_id or row_id in all_ids or row_id in public_ids or
                not re.fullmatch(r"us-ky-[a-z0-9-]+", row_id)):
            raise ValueError("duplicate or invalid id: %s" % row_id)
        if row.get("country") != "US" or row.get("kind") not in {
                "parish", "monastery"}:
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
        parent = row["parent"]
        contributions.setdefault(parent, {
            "v": 1, "parent": parent, "country": "US", "rows": [],
        })["rows"].append(row)
    counts = Counter(row["parent"] for row in ROWS)
    if len(ROWS) != EXPECTED_TOTAL or dict(counts) != EXPECTED_COUNTS:
        raise ValueError("Kentucky parent counts do not match audit")
    if dict(ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("Kentucky rank counts do not match audit")
    result = summary(contributions)
    if {key: result[key] for key in EXPECTED_CONTACT_COUNTS} != (
            EXPECTED_CONTACT_COUNTS):
        raise ValueError("Kentucky contact counts do not match audit")
    check_ledger()
    return contributions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        contributions = build()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("Kentucky directory check failed: %s" % exc, file=sys.stderr)
        return 1
    result = summary(contributions)
    if args.json:
        print(json.dumps({"summary": result, "contributions": contributions},
                         ensure_ascii=False, indent=2))
    else:
        print("Kentucky directory check passed: %d bodies, %d parents, "
              "%d sites, %d emails, %d phones" % (
                  result["worship_bodies"], len(result["parents"]),
                  result["with_body_site"], result["with_email"],
                  result["with_phone"]))
        print("Kentucky Assembly reconciliation: 6 dated, 6 current, "
              "0 held, 2 current omissions; 5 held or excluded leads")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
