#!/usr/bin/env python3
"""Validate standalone Tennessee Orthodox worship-body rows.

Current competent jurisdiction rosters control publication. Broad directories
and map results are retained only as comparison or candidate evidence.

    python tools/directory_united_states_tennessee.py --check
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
    "united_states_tennessee.json"
)
CHECKED = "2026-11-28"
EXPECTED_TOTAL = 26
EXPECTED_COUNTS = {
    "oca-south": 5,
    "oca-romanian": 1,
    "ep-detroit": 4,
    "ep-atlanta": 2,
    "antiochian-na": 7,
    "ru-eastern-america-rocor": 6,
    "serbian-midwestern": 1,
}
EXPECTED_RANK_COUNTS = {
    "Church": 16,
    "Mission": 8,
    "Skete": 2,
}
EXPECTED_CONTACT_COUNTS = {
    "with_body_site": 24,
    "with_email": 26,
    "with_phone": 23,
    "with_any_contact": 26,
}
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"


ASSEMBLY_ROSTER = (
    "https://www.assemblyofbishops.org/directories/parishes?city=&clergy=&"
    "parish=&searchType=parish&state=49"
)
OCA_ROSTER = "https://www.oca.org/parishes/state/TN"
GOA_DETROIT_ROSTER = "https://www.detroit.goarch.org/about/parishes"
GOA_ATLANTA_ROSTER = (
    "https://parishdirectory.goarch.org/displayparishes-atlanta.php?city=&"
    "clergy=&metropolis=218&parish=&searchType=parish&state=-1"
)
ANTIOCHIAN_ROSTER = "https://domse.org/domse-parishes/"
ANTIOCHIAN_ARCHDIOCESE_ROSTER = "https://www.antiochian.us/parishes"
ROCOR_ROSTER = "https://eadiocese.org/churches?ds_state=TN"
SERBIAN_ROSTER = "https://www.serborth.org/parishes?sortby=state"
ACROD_ROSTER = (
    "https://www.acrod.org/directories/search/parishes?parish=&clergy=&"
    "city=&state=TN&deanery=&searchType=parish"
)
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
    # Orthodox Church in America
    make_row(
        "us-tn-oca-bartlett-saint-george", "oca-south", "Church",
        "St. George Church", "St. George", "Bartlett",
        "6984 US Highway 70, Bartlett, TN 38133-3812",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-memsgc",
         "https://www.orthodoxmemphis.org/"],
        "https://www.orthodoxmemphis.org/",
        ["anastasia.m.munoz@gmail.com", "mjsutton@bellsouth.net"],
        ["901-485-5505"]),
    make_row(
        "us-tn-oca-chattanooga-saint-tikhon", "oca-south", "Church",
        "St. Tikhon Church", "St. Tikhon", "Chattanooga",
        "357 Lookout High St, Chattanooga, TN 37419",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-chastm",
         "https://www.orthodoxchattanooga.com/"],
        "https://www.orthodoxchattanooga.com/",
        ["silouan@orthodoxchattanooga.com",
         "admin@orthodoxchattanooga.com"]),
    make_row(
        "us-tn-oca-clarksville-protection-holy-virgin", "oca-south",
        "Mission", "Protection of the Holy Virgin Mary Mission",
        "Protection of the Holy Virgin Mary", "Clarksville",
        "1261 York Road, Clarksville, TN 37042-6806",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-clapvm",
         "https://orthodoxclarksville.org/"],
        "https://orthodoxclarksville.org/",
        ["frbasil.oca@biberdorf.com", "orthodoxrichmond@gmail.com"],
        ["804-897-5212", "814-206-6279"]),
    make_row(
        "us-tn-oca-cleveland-saint-maria-paris", "oca-south", "Mission",
        "St. Maria of Paris Mission", "St. Maria of Paris", "Cleveland",
        "3815 Old Tasso Rd NE, Cleveland, TN 37312-5732",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-clesmp",
         "https://www.stmariaorthodoxchurch.org/"],
        "https://www.stmariaorthodoxchurch.org/",
        ["krigdon7@gmail.com", "stmariaorthodoxchurch@gmail.com"],
        ["423-310-1448", "423-310-9545"]),
    make_row(
        "us-tn-oca-oak-ridge-saint-anne", "oca-south", "Church",
        "St. Anne Church", "St. Anne", "Oak Ridge",
        "560 Oak Ridge Turnpike, Oak Ridge, TN 37830-7164",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-knxsan",
         "https://www.stanneorthodoxchurch.com/"],
        "https://www.stanneorthodoxchurch.com/",
        ["frbasil.oca@biberdorf.com",
         "frdaniel@stanneorthodoxchurch.com", "frdanielgreeson@gmail.com",
         "orthodoxrichmond@gmail.com"],
        ["804-897-5212", "814-206-6279", "859-753-3716",
         "865-466-7897", "865-482-0088"]),
    make_row(
        "us-tn-oca-romanian-old-hickory-saint-john-chrysostom",
        "oca-romanian", "Church", "St. John Chrysostom Church",
        "St. John Chrysostom", "Old Hickory",
        "4112 Union St, Old Hickory, TN 37138-2448",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-ro-nshsjc",
         "https://johnchrysostom.com/"],
        "https://johnchrysostom.com/", ["bratosincarol@yahoo.com"],
        ["347-546-3781", "615-498-4593"]),

    # Greek Orthodox Archdiocese, Metropolis of Detroit
    make_row(
        "us-tn-goa-chattanooga-annunciation", "ep-detroit", "Church",
        "Annunciation Church", "Annunciation", "Chattanooga",
        "722 Glenwood Drive, Chattanooga, TN 37404-1104",
        [GOA_DETROIT_ROSTER,
         "https://www.annunciationgreek.org/contact"],
        "https://www.annunciationgreek.org/",
        ["annunciationchattanooga@gmail.com"],
        ["423-629-4881", "423-629-2364"]),
    make_row(
        "us-tn-goa-memphis-annunciation", "ep-detroit", "Church",
        "Annunciation Church", "Annunciation", "Memphis",
        "573 N Highland Street, Memphis, TN 38122-5107",
        [GOA_DETROIT_ROSTER,
         "https://www.goann.net/about-us/contact-us",
         "https://www.goann.net/about-us/our-clergy/"],
        "https://www.goann.net/",
        ["AnnunciationMemphis@gmail.com", "FatherSimonThomas@gmail.com"],
        ["901-327-8177", "901-327-4440"]),
    make_row(
        "us-tn-goa-nashville-holy-trinity", "ep-detroit", "Church",
        "Holy Trinity Church", "Holy Trinity", "Nashville",
        "4905 Franklin Pike, Nashville, TN 37220",
        [GOA_DETROIT_ROSTER, "https://holytrinitynashville.org/contact"],
        "https://holytrinitynashville.org/", ["htgocoffice@gmail.com"],
        ["615-333-1047", "615-331-2027"]),
    make_row(
        "us-tn-goa-nashville-saint-john-chrysostom", "ep-detroit",
        "Mission", "St. John Chrysostom Mission",
        "St. John Chrysostom", "Nashville",
        "6705 Charlotte Pike, Nashville, TN 37209",
        [GOA_DETROIT_ROSTER,
         "https://www.stjohnnashville.com/contact-us/",
         "https://goa-yearbook.s3.amazonaws.com/2023-directory.pdf"],
        "https://www.stjohnnashville.com/", ["stjohnnashville@gmail.com"],
        ["615-340-0098", "615-340-0048", "585-530-9265"]),

    # Greek Orthodox Archdiocese, Metropolis of Atlanta
    make_row(
        "us-tn-goa-bluff-city-christ-savior", "ep-atlanta", "Church",
        "Christ the Savior Church", "Christ the Savior", "Bluff City",
        "150 Elizabeth Ann Circle, Bluff City, TN 37618-1868",
        [GOA_ATLANTA_ROSTER,
         "https://www.christthesaviororthodox.org/contact"],
        "https://www.christthesaviororthodox.org/",
        ["info@christthesaviororthodox.org",
         "fr.stephen@christthesaviororthodox.org",
         "pcpresident@christthesaviororthodox.org",
         "philoptochos@christthesaviororthodox.org"],
        ["888-537-0087"]),
    make_row(
        "us-tn-goa-knoxville-saint-george", "ep-atlanta", "Church",
        "St. George Church", "St. George", "Knoxville",
        "4070 Kingston Pike, Knoxville, TN 37919-5245",
        [GOA_ATLANTA_ROSTER,
         "https://www.saintgeorgeknoxville.com/contact/",
         "https://www.saintgeorgeknoxville.com/wp-content/uploads/"
         "Bulletin-Nov-8-2026.pdf"],
        "https://www.saintgeorgeknoxville.com/",
        ["stgeorgeknoxville@gmail.com", "fr.dionysis@gmail.com",
         "franthonystratis@gmail.com"],
        ["865-522-5043", "865-525-8035"]),

    # Antiochian Orthodox Christian Archdiocese
    make_row(
        "us-tn-antiochian-murfreesboro-saint-elizabeth", "antiochian-na",
        "Church", "St. Elizabeth Antiochian Orthodox Church",
        "St. Elizabeth the New Martyr", "Murfreesboro",
        "7004 Burnt Knob Rd, Murfreesboro, TN 37129",
        [ANTIOCHIAN_ROSTER,
         "https://stelizabethtn.org/contact-us"],
        "https://stelizabethtn.org/", ["info@stelizabethtn.org"],
        ["615-785-5285"]),
    make_row(
        "us-tn-antiochian-franklin-saint-ignatius", "antiochian-na",
        "Church", "St. Ignatius Antiochian Orthodox Church",
        "St. Ignatius of Antioch", "Franklin",
        "3535 St. Ignatius Lane, Franklin, TN 37064",
        [ANTIOCHIAN_ROSTER, "https://sioctn.org/contact/"],
        "https://sioctn.org/", ["office@sioctn.org"],
        ["615-791-8134"]),
    make_row(
        "us-tn-antiochian-memphis-saint-john", "antiochian-na", "Church",
        "St. John Antiochian Orthodox Church", "St. John", "Memphis",
        "1663 Tutwiler Ave, Memphis, TN 38107",
        [ANTIOCHIAN_ROSTER, "https://www.stjohnmemphis.org/"],
        "https://www.stjohnmemphis.org/", ["tratliff@stjohnmemphis.org"],
        ["901-274-4119"]),
    make_row(
        "us-tn-antiochian-columbia-saint-anna", "antiochian-na", "Mission",
        "St. Anna Antiochian Orthodox Mission", "St. Anna", "Columbia",
        "700 Woodland St, Columbia, TN 38401-0001",
        [ANTIOCHIAN_ROSTER, ANTIOCHIAN_ARCHDIOCESE_ROSTER,
         "https://www.stannacolumbia.org/"],
        "https://www.stannacolumbia.org/", ["frandrewshort@gmail.com"],
        ["931-460-9860", "615-300-6011"]),
    make_row(
        "us-tn-antiochian-jackson-saint-nicholas", "antiochian-na",
        "Mission", "St. Nicholas Antiochian Orthodox Mission",
        "St. Nicholas", "Jackson",
        "419 Old Humboldt Rd, Jackson, TN 38305-5394",
        [ANTIOCHIAN_ROSTER, "https://www.orthodoxjackson.com/"],
        "https://www.orthodoxjackson.com/",
        ["frmatthewsnowden@gmail.com"], ["731-300-3230"]),
    make_row(
        "us-tn-antiochian-brentwood-saint-olga-alaska", "antiochian-na",
        "Mission", "St. Olga of Alaska Mission", "St. Olga of Alaska",
        "Brentwood", "9495 Crockett Rd, Brentwood, TN 37027",
        [ANTIOCHIAN_ROSTER, "https://orthodoxchristianmission.org/"],
        "https://orthodoxchristianmission.org/",
        ["aocbrentwoodtn@gmail.com", "churchadmin@sooctn.org"]),
    make_row(
        "us-tn-antiochian-grand-junction-saint-paul-skete",
        "antiochian-na", "Skete", "St. Paul Skete", "St. Paul",
        "Grand Junction", "1855 Park Swain Rd, Grand Junction, TN 38039-6323",
        [ANTIOCHIAN_ARCHDIOCESE_ROSTER], emails=["monektaria@gmail.com"],
        phones=["731-764-0085"], kind="monastery"),

    # Russian Orthodox Church Outside Russia
    make_row(
        "us-tn-rocor-dayton-our-lady-walsingham", "ru-eastern-america-rocor",
        "Skete", "Our Lady of Walsingham Western Rite Skete",
        "Our Lady of Walsingham", "Dayton", "889 Walker Road, Dayton, TN 37321",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes?id=163&type=details",
         "https://www.facebook.com/walsinghamtn/"],
        "https://www.facebook.com/walsinghamtn/", ["daugherr@aol.com"],
        ["423-618-0659"], kind="monastery"),
    make_row(
        "us-tn-rocor-chattanooga-saint-bartholomew",
        "ru-eastern-america-rocor", "Church",
        "St. Bartholomew Western Rite Church", "St. Bartholomew",
        "Chattanooga", "846 Oak Street, Chattanooga, TN 37403",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes?id=160&type=details",
         "https://sbrocor.com/"],
        "https://sbrocor.com/", ["sbrocor@gmail.com"], ["423-206-5450"]),
    make_row(
        "us-tn-rocor-lenoir-city-saint-nektarios",
        "ru-eastern-america-rocor", "Church", "St. Nektarios Church",
        "St. Nektarios", "Lenoir City",
        "11525 Highway 321 N, Lenoir City, TN 37771",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes?id=55&type=details",
         "https://www.stnektariosroc.org/"],
        "https://www.stnektariosroc.org/", ["presbyterjob@gmail.com"]),
    make_row(
        "us-tn-rocor-lebanon-saint-peter-krutitsy",
        "ru-eastern-america-rocor", "Mission",
        "St. Peter of Krutitsy Mission", "St. Peter of Krutitsy", "Lebanon",
        "81 Bellwood Road, Lebanon, TN 37087",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes?id=153&type=details"],
        emails=["StPeterROC@gmail.com"], phones=["907-775-2046"]),
    make_row(
        "us-tn-rocor-white-pine-saint-peter-aleut",
        "ru-eastern-america-rocor", "Mission",
        "St. Peter the Aleut Mission", "St. Peter the Aleut", "White Pine",
        "1715 Main Street, White Pine, TN 37890",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes?id=177&type=details",
         "https://stpeterthealeut.com/"],
        "https://stpeterthealeut.com/", ["frmark@stelizabeth.net"],
        ["803-600-0001"]),
    make_row(
        "us-tn-rocor-blountville-saint-tikhon-new-martyr",
        "ru-eastern-america-rocor", "Church",
        "St. Tikhon the New-Martyr Church", "St. Tikhon the New-Martyr",
        "Blountville", "221 Franklin Drive, Blountville, TN 37617",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes?id=50&type=details",
         "https://www.sainttikhonroc.org/"],
        "https://www.sainttikhonroc.org/", ["frmark@stelizabeth.net"],
        ["803-600-0001"]),

    # Serbian Orthodox Church
    make_row(
        "us-tn-serbian-nashville-saint-petka", "serbian-midwestern",
        "Church", "St. Petka Serbian Orthodox Church", "St. Petka",
        "Nashville", "1712 5th Ave N, Nashville, TN 37208",
        ["https://www.serborth.org/parishes?id=259&type=details",
         "https://newgracanica.org/parishes/",
         "https://www.stpetkanashville.com/"],
        "https://www.stpetkanashville.com/",
        ["stpetkanashville@gmail.com", "banovicbojan@gmail.com"],
        ["224-433-4858", "330-951-4690"]),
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
            ledger.get("state") != "TN" or ledger.get("checked") != CHECKED):
        raise ValueError("Tennessee candidate ledger header is stale")
    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected:
        raise ValueError("Tennessee ledger count does not match rows")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("Tennessee ledger rank count is stale")
    if ledger.get("contact_summary") != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Tennessee ledger contact count is stale")
    if ledger.get("held_summary") != {
            "held_bodies": 2,
            "held_duplicate_listings": 1,
    }:
        raise ValueError("Tennessee held-body count is stale")
    comparison = ledger.get("assembly_comparison") or {}
    if comparison != {
            "dated_listings": 23,
            "current_matches": 20,
            "held_stale_or_unconfirmed": 3,
            "current_bodies_omitted": 6,
    }:
        raise ValueError("Tennessee Assembly comparison is stale")
    totals = {
        field: sum(entry.get(field, 0) for entry in
                   ledger.get("assembly_by_jurisdiction") or [])
        for field in comparison
    }
    if totals != comparison:
        raise ValueError("Tennessee Assembly subtotals disagree")
    audits = ledger.get("official_jurisdiction_audit") or []
    audited = {entry.get("parent") for entry in audits}
    required = {
        "oca-south", "oca-romanian", "ep-detroit", "ep-atlanta",
        "antiochian-na", "ru-eastern-america-rocor", "acrod",
        "serbian-eastern", "serbian-midwestern", "uoc-usa",
        "romanian-americas", "bulgarian-usa", "mp-parishes-usa",
        "mk-america-canada", "ge-north-america", "ukraine-ocu",
        "albanian-americas", "ep-slavic-vicariate",
        "ep-palestinian-jordanian-vicariate",
    }
    if not required.issubset(audited):
        raise ValueError("Tennessee jurisdiction audit is incomplete")
    current_counts = {
        entry.get("parent"): entry.get("current_count") for entry in audits
    }
    for parent, count in EXPECTED_COUNTS.items():
        if current_counts.get(parent) != count:
            raise ValueError("Tennessee audit count is stale for %s" % parent)
    if len(ledger.get("candidates") or []) != 3:
        raise ValueError("Tennessee held-lead count is stale")
    for group in (audits, ledger.get("candidates") or [],
                  ledger.get("decisions") or []):
        for entry in group:
            ledger_sources(entry)
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("Tennessee ledger carries forbidden punctuation")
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
                not re.fullmatch(r"us-tn-[a-z0-9-]+", row_id)):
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
        raise ValueError("Tennessee parent counts do not match audit")
    if dict(ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("Tennessee rank counts do not match audit")
    result = summary(contributions)
    if {key: result[key] for key in EXPECTED_CONTACT_COUNTS} != (
            EXPECTED_CONTACT_COUNTS):
        raise ValueError("Tennessee contact counts do not match audit")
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
        print("Tennessee directory check failed: %s" % exc,
              file=sys.stderr)
        return 1
    result = summary(contributions)
    if args.json:
        print(json.dumps({"summary": result, "contributions": contributions},
                         ensure_ascii=False, indent=2))
    else:
        print("Tennessee directory check passed: %d bodies, %d parents, "
              "%d sites, %d emails, %d phones" % (
                  result["worship_bodies"], len(result["parents"]),
                  result["with_body_site"], result["with_email"],
                  result["with_phone"]))
        print("Tennessee Assembly reconciliation: 23 dated, 20 current, "
              "3 held, 6 current omissions; 3 held Assembly leads")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
