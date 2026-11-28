#!/usr/bin/env python3
"""Validate standalone South Carolina Orthodox worship-body rows.

Current competent jurisdiction rosters control publication. The Assembly
directory is retained as a secondary comparison and discovery source only.

    python tools/directory_united_states_south_carolina.py --check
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
    "united_states_south_carolina.json"
)
CHECKED = "2026-11-28"
EXPECTED_TOTAL = 22
EXPECTED_COUNTS = {
    "oca-south": 7,
    "ep-atlanta": 7,
    "antiochian-na": 4,
    "ru-eastern-america-rocor": 2,
    "romanian-americas": 2,
}
EXPECTED_RANK_COUNTS = {
    "Church": 16,
    "Mission": 4,
    "Cathedral": 1,
    "Monastery": 1,
}
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"


ASSEMBLY_ROSTER = (
    "https://www.assemblyofbishops.org/directories/parishes?clergy=a&"
    "searchType=parish&state=47"
)
OCA_ROSTER = "https://www.oca.org/parishes/state/SC"
GOA_ROSTER = (
    "https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&"
    "metropolis=-1&parish=&searchType=parish&state=47"
)
ANTIOCHIAN_ROSTER = "https://domse.org/domse-parishes/"
ROCOR_ROSTER = "https://eadiocese.org/churches?ds_state=SC"
ACROD_ROSTER = (
    "https://www.acrod.org/directories/search/parishes?parish=&clergy=&"
    "city=&state=SC&deanery=&searchType=parish"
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
    # Orthodox Church in America
    make_row(
        "us-sc-oca-beaufort-saint-james", "oca-south", "Mission",
        "St. James Mission", "St. James", "Beaufort",
        "9 Tekoa Ln, Beaufort, SC 29902-6124",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-beasjm",
         "https://www.stjamesbeaufort.org/"],
        "https://www.stjamesbeaufort.org/",
        ["rector@stjoc.org", "stjamesbeaufort@gmail.com"],
        ["843-614-2555", "843-510-2656"]),
    make_row(
        "us-sc-oca-greenville-saint-john-ladder", "oca-south", "Church",
        "St. John of the Ladder Church", "St. John of the Ladder",
        "Greenville", "213 Roper Mountain Road Ext, Greenville, SC 29615-4826",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-tayshl",
         "https://www.sjotl.org/"],
        "https://www.sjotl.org/",
        ["choirdirector@sjotl.org", "FatherPeter@WilmingtonOCA.org",
         "frmarcuscburch@gmail.com", "Office@StJohnoftheLadder.org",
         "office@sjotl.org"],
        ["828-322-6970", "828-693-3411", "864-299-1140",
         "910-805-0981"]),
    make_row(
        "us-sc-oca-mount-pleasant-holy-ascension", "oca-south", "Church",
        "Holy Ascension Church", "Holy Ascension", "Mount Pleasant",
        "265 North Shelmore Blvd, Mount Pleasant, SC 29464",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-mtpham",
         "https://holyascensioncharleston.org/"],
        "https://www.holyascensioncharleston.org/",
        ["rector@holyascensioncharleston.org",
         "office@holyascensioncharleston.org"], ["843-881-5010"]),
    make_row(
        "us-sc-oca-north-augusta-holy-resurrection", "oca-south", "Mission",
        "Holy Resurrection Mission", "Holy Resurrection", "North Augusta",
        "1658 Ascauga Lake Road, North Augusta, SC 29841",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-aikhrc",
         "https://holyresurrectionsc.org/contact_us"],
        "https://holyresurrectionsc.org/",
        ["matthew.fuhrman@stots.edu", "info@holyresurrectionsc.org"]),
    make_row(
        "us-sc-oca-rock-hill-saint-anthony", "oca-south", "Mission",
        "St. Anthony the Great Mission", "St. Anthony the Great",
        "Rock Hill", "3075 Long Meadow Road, Rock Hill, SC 29730",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-rohsag",
         "https://stanthonyrockhill.org/contact"],
        "https://stanthonyrockhill.org/",
        ["frjohncox@gmail.com", "frjwesseler@gmail.com"],
        ["803-339-9157", "843-881-5010"]),
    make_row(
        "us-sc-oca-wagener-saints-mary-martha", "oca-south", "Monastery",
        "SS. Mary & Martha Monastery", "SS. Mary & Martha", "Wagener",
        "65 Spinner Ln, Wagener, SC 29164",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-wagsmm",
         "https://www.saintsmaryandmarthaorthodoxmonastery.org/"],
        "https://www.saintsmaryandmarthaorthodoxmonastery.org/",
        ["Mary_MarthaM@comporium.net"], ["803-564-6894"]),
    make_row(
        "us-sc-oca-west-columbia-holy-apostles", "oca-south", "Church",
        "Holy Apostles Church", "Holy Apostles", "West Columbia",
        "724 Buff St, West Columbia, SC 29169",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-caeham",
         "https://www.holyapostles.org/contact"],
        "https://www.holyapostles.org/", ["fr.ignatius@holyapostles.org"],
        ["803-926-8744"]),

    # Greek Orthodox Archdiocese, Metropolis of Atlanta
    make_row(
        "us-sc-goa-columbia-holy-trinity", "ep-atlanta", "Church",
        "Holy Trinity Church", "Holy Trinity", "Columbia",
        "1931 Sumter Street, Columbia, SC 29201-2503",
        [GOA_ROSTER, "https://www.holytrinitysc.com/welcome/contact-us"],
        "https://www.holytrinitysc.com/", ["htgocc@gmail.com"],
        ["(803) 252-6758", "(803) 254-6197"]),
    make_row(
        "us-sc-goa-spartanburg-saint-nicholas", "ep-atlanta", "Church",
        "St. Nicholas Church", "St. Nicholas", "Spartanburg",
        "697 Asheville Highway, Spartanburg, SC 29303",
        [GOA_ROSTER, "https://www.stnicholasgoc.org/contact"],
        "https://www.stnicholasgoc.org/", ["stnickgoc@gmail.com"],
        ["(864) 585-5961"]),
    make_row(
        "us-sc-goa-charleston-holy-trinity", "ep-atlanta", "Church",
        "Holy Trinity Church", "Holy Trinity", "Charleston",
        "30 Race Street, Charleston, SC 29403-8600",
        [GOA_ROSTER, "https://www.gocharleston.org/contact"],
        "https://www.gocharleston.org/", ["office@gocharleston.org"],
        ["(843) 577-2063"]),
    make_row(
        "us-sc-goa-florence-transfiguration", "ep-atlanta", "Church",
        "Transfiguration Church", "Transfiguration", "Florence",
        "2990 South Cashua Drive, Florence, SC 29501-6327",
        [GOA_ROSTER, "https://www.gotflorence.com/contact"],
        "https://www.gotflorence.com/",
        ["frcatalin7@gmail.com", "info@gotflorence.com"],
        ["(843) 496-4533", "(843) 662-5471"]),
    make_row(
        "us-sc-goa-north-myrtle-beach-saint-john-baptist", "ep-atlanta",
        "Church", "St. John The Baptist Church", "St. John the Baptist",
        "North Myrtle Beach",
        "3301 33rd Avenue Extension North, Myrtle Beach, SC 29577-5883",
        [GOA_ROSTER, "https://www.stjohn-mb.org/contact/"],
        "https://www.stjohn-mb.org/", phones=["(843) 448-3773"]),
    make_row(
        "us-sc-goa-greenville-saint-george", "ep-atlanta", "Cathedral",
        "St. George Cathedral", "St. George", "Greenville",
        "406 North Academy Street, Greenville, SC 29601-2046",
        [GOA_ROSTER, "https://www.stgeorgegreenville.org/contact"],
        "https://www.stgeorgegreenville.org/", phones=["(864) 233-8531"]),
    make_row(
        "us-sc-goa-bluffton-holy-resurrection", "ep-atlanta", "Church",
        "Holy Resurrection Church", "Holy Resurrection", "Bluffton",
        "220 Pinckney Colony Road, Bluffton, SC 29909",
        [GOA_ROSTER, "https://resurrection.sc.goarch.org/contact/"],
        "https://resurrection.sc.goarch.org/", phones=["843-837-4659"]),

    # Antiochian Orthodox Christian Archdiocese
    make_row(
        "us-sc-antiochian-aiken-saint-catherine", "antiochian-na", "Church",
        "St. Catherine Church", "St. Catherine", "Aiken",
        "1470 Edgefield Hwy, Aiken, SC 29801",
        [ANTIOCHIAN_ROSTER, "https://stcatherineaiken.org/contact/"],
        "https://stcatherineaiken.org/", ["fgrogers@aol.com"],
        ["(803) 641-0695", "(803) 439-1909"]),
    make_row(
        "us-sc-antiochian-anderson-christ-saviour", "antiochian-na", "Church",
        "Christ the Savior Antiochian Orthodox Church", "Christ the Savior",
        "Anderson", "603 N Fant Street, Anderson, SC 29621",
        [ANTIOCHIAN_ROSTER, "https://orthodoxanderson.org/"],
        "https://orthodoxanderson.org/", phones=["(864) 824-9689"]),
    make_row(
        "us-sc-antiochian-lexington-saint-barnabas", "antiochian-na",
        "Church", "St. Barnabas Church", "St. Barnabas", "Lexington",
        "1641 Jessamine Road, Lexington, SC 29073-9104",
        [ANTIOCHIAN_ROSTER, "https://www.stbarnabaslex.org/"],
        "https://www.stbarnabaslex.org/",
        ["fgrogers@aol.com", "stbarnabaslex@gmail.com"],
        ["(803) 359-0558"]),
    make_row(
        "us-sc-antiochian-myrtle-beach-saint-nicholas", "antiochian-na",
        "Church", "St. Nicholas Church", "St. Nicholas", "Myrtle Beach",
        "404 Maple St, Myrtle Beach, SC 29578",
        [ANTIOCHIAN_ROSTER, "https://www.stnicholasmb.org/contact"],
        "https://www.stnicholasmb.org/",
        ["SaintNicholasMB@outlook.com", "info@stnicholasmb.org"],
        ["843-238-8636"]),

    # Russian Orthodox Church Outside of Russia
    make_row(
        "us-sc-rocor-west-columbia-saint-elizabeth",
        "ru-eastern-america-rocor", "Church",
        "St. Elizabeth the New Martyr Church", "St. Elizabeth the New Martyr",
        "West Columbia", "1615 Shull Street, West Columbia, SC 29169",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes.html?type=details&id=57",
         "https://www.stelizabeth.net/contact/"],
        "https://www.stelizabeth.net/",
        ["frmark@stelizabeth.net", "joshua.shaw@live.com",
         "themancusos@sc.rr.com"], ["(803) 358-9756", "(803) 600-0001"]),
    make_row(
        "us-sc-rocor-summerville-cyril-methodius",
        "ru-eastern-america-rocor", "Church",
        "Sts. Cyril & Methodius Church", "Sts. Cyril & Methodius",
        "Summerville", "122 S Main Street, Summerville, SC 29483",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes.html?type=details&id=58",
         "https://orthodoxsummerville.org/"],
        "https://orthodoxsummerville.org/", ["padreernesto1@gmail.com"],
        ["(843) 871-1160"]),

    # Romanian Orthodox Metropolia of the Americas
    make_row(
        "us-sc-romanian-columbia-saint-luke", "romanian-americas", "Church",
        "Saint Luke the Evangelist Romanian Orthodox Church",
        "Saint Luke the Evangelist", "Columbia",
        "1900 Main Street, Columbia, SC 29201",
        [ROMANIAN_ROSTER,
         "https://www.mitropolia.us/index.php/en/structure/parish-directory/"
         "1729-saint-luke-the-evangelist-romanian-orthodox-church"],
        emails=["saintlukerochurch@gmail.com", "clempus@yahoo.com",
                "priest@stmaryro.org", "scouty_piu@yahoo.com",
                "ancasimion@yahoo.com", "lalimoldovan@yahoo.com",
                "mirunasavu@icloud.com"],
        phones=["404-518-1042", "803-312-5770", "803-464-1789",
                "803-724-0885", "803-801-0872"]),
    make_row(
        "us-sc-romanian-easley-saint-gregory", "romanian-americas", "Mission",
        "Saint Gregory the Theologian Romanian Orthodox Mission",
        "Saint Gregory the Theologian", "Easley",
        "104 W. 6th Ave, Easley, SC 29640",
        [ROMANIAN_ROSTER,
         "https://www.mitropolia.us/index.php/en/structure/parish-directory/"
         "892-st-gregory-the-theologian-mission-greenville-sc",
         "https://stgregoryro.org/contact/"],
        "https://stgregoryro.org/",
        ["stgregorychurch@gmail.com", "csiromo@gmail.com",
         "mara.robu@gmail.com", "bogdancojoleanca@yahoo.com",
         "stgregorychurchladies@gmail.com"],
        ["864-320-9146", "864-417-1455", "215-375-0591"]),
]


ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}


LIVE_EXPECTATIONS = {
    ASSEMBLY_ROSTER: ["Number of returned parishes: 17/17",
                      "SS. Mary & Martha Monastery"],
    OCA_ROSTER: ["Parishes in South Carolina", "Holy Apostles Church",
                 "Holy Resurrection Mission"],
    GOA_ROSTER: ["Number of returned parishes: 7/7",
                 "Holy Resurrection Church"],
    ANTIOCHIAN_ROSTER: ["DOMSE Parishes & Missions",
                        "Christ the Savior Antiochian Orthodox Church"],
    ROCOR_ROSTER: ["St. Elizabeth the New Martyr Church",
                   "Sts. Cyril & Methodius Church"],
    ACROD_ROSTER: ["Parishes", "South Carolina"],
    SERBIAN_ROSTER: ["Parishes"],
    UOC_ROSTER: ["Ukrainian Orthodox Church of the USA"],
    MOSCOW_ROSTER: ["Patriarchal Parishes in the USA"],
    ROMANIAN_ROSTER: ["Romanian Orthodox Metropolia of the Americas"],
    BULGARIAN_ROSTER: ["Parish Directory"],
    MACEDONIAN_ROSTER: ["American", "Canadian"],
    GEORGIAN_ROSTER: ["Georgian Orthodox Diocese of North America"],
    OCU_ROSTER: ["Parishes"],
    ALBANIAN_ROSTER: ["Parishes"],
}


def normalized(value):
    """Return a stable comparison key without changing published text."""
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def identity_key(row):
    """Return a duplicate key from the name and public street address."""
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


def check_ledger():
    """Confirm that the bounded audit and publication counts agree."""
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("country") != "US" or
            ledger.get("state") != "SC" or ledger.get("checked") != CHECKED):
        raise ValueError("South Carolina candidate ledger header is stale")
    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected:
        raise ValueError("South Carolina ledger count does not match rows")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("South Carolina ledger rank count is stale")
    comparison = ledger.get("assembly_comparison") or {}
    if comparison != {
            "dated_listings": 17,
            "current_matches": 17,
            "held_stale_or_unconfirmed": 0,
            "current_bodies_omitted": 5,
    }:
        raise ValueError("South Carolina Assembly comparison is stale")
    totals = {
        field: sum(entry.get(field, 0) for entry in
                   ledger.get("assembly_by_jurisdiction") or [])
        for field in comparison
    }
    if totals != comparison:
        raise ValueError("South Carolina Assembly jurisdiction totals disagree")
    audits = ledger.get("official_jurisdiction_audit") or []
    audited = {entry.get("parent") for entry in audits}
    required = {
        "oca-south", "ep-atlanta", "antiochian-na",
        "ru-eastern-america-rocor", "romanian-americas", "acrod",
        "serbian-eastern", "uoc-usa", "mp-parishes-usa", "bulgarian-usa",
        "ge-north-america", "mk-america-canada", "ukraine-ocu",
        "albanian-americas", "ep-palestinian-jordanian-vicariate",
    }
    if not required.issubset(audited):
        raise ValueError("South Carolina jurisdiction audit is incomplete")
    current_counts = {
        entry.get("parent"): entry.get("current_count") for entry in audits
    }
    for parent, expected_count in EXPECTED_COUNTS.items():
        if current_counts.get(parent) != expected_count:
            raise ValueError("South Carolina audit count is stale for %s" %
                             parent)
    for entry in audits:
        ledger_sources(entry)
    for entry in ledger.get("candidates") or []:
        ledger_sources(entry)
    for entry in ledger.get("decisions") or []:
        ledger_sources(entry)
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("South Carolina ledger carries forbidden punctuation")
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
        if (not row_id or row_id in all_ids or row_id in prior_ids or
                not re.fullmatch(r"us-sc-[a-z0-9-]+", row_id)):
            raise ValueError("duplicate or invalid id: %s" % row_id)
        if row.get("country") != "US" or row.get("kind") != "parish":
            raise ValueError("%s has an invalid country or kind" % row_id)
        for required in ("parent", "rank", "name", "local", "dedication",
                         "seat", "address"):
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
            "v": 1, "parent": parent, "country": "US", "rows": [],
        })["rows"].append(row)
    counts = Counter(row["parent"] for row in ROWS)
    if len(ROWS) != EXPECTED_TOTAL or dict(counts) != EXPECTED_COUNTS:
        raise ValueError("South Carolina parent counts do not match audit")
    if dict(ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("South Carolina rank counts do not match audit")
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
        "with_site": sum(bool(row.get("site")) for row in rows),
        "with_email": sum(bool(row.get("emails")) for row in rows),
        "with_phone": sum(bool(row.get("phones")) for row in rows),
        "with_any_contact": sum(bool(
            row.get("emails") or row.get("phones")) for row in rows),
    }


def check_live():
    """Confirm official source pages still carry key markers."""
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
        print("South Carolina directory check failed: %s" % exc,
              file=sys.stderr)
        return 1
    result = summary(contributions)
    if args.json:
        print(json.dumps({"summary": result, "contributions": contributions},
                         ensure_ascii=False, indent=2))
    else:
        print(
            "South Carolina directory check passed: %d bodies, %d parents, "
            "%d sites, %d emails, %d phones" % (
                result["worship_bodies"], len(result["parents"]),
                result["with_site"], result["with_email"],
                result["with_phone"])
        )
        print(
            "South Carolina Assembly reconciliation: 17 dated, 17 current, "
            "0 held, 5 current omissions"
        )
        if args.check_live:
            print("South Carolina live checks passed: %d source pages" %
                  live_count)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
