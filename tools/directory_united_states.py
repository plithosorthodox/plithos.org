#!/usr/bin/env python3
"""United States parish-scale contributions to shared directory branches.

West Virginia is complete in this standalone module. Every published body is
established by its current competent jurisdiction roster. Search and map
results were used only to find first-party pages. This module does not write
shared branch payloads.

    python tools/directory_united_states.py --check
"""

import argparse
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DIRECTORY_INDEX = ROOT / "data" / "directory.v1.json"
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "united_states.json"
CHECKED = "2026-11-28"
GOARCH_CONTACT_REVIEW_DATE = "2026-12-16"

GOA_ROSTER = "https://www.pittsburgh.goarch.org/communities"
ACROD_ROSTER = (
    "https://www.acrod.org/directories/search/parishes?parish=&clergy=&"
    "city=&state=WV&deanery=&searchType=parish"
)
ANTIOCHIAN_ROSTER = "https://www.antiochian.us/parishes"
SERBIAN_ROSTER = "https://easterndiocese.org/parishlistings"
ROCOR_ROSTER = "https://eadiocese.org/wvirginia.html"
OCA_ROSTER = "https://www.oca.org/parishes/state/WV"


def church(row_id, parent, name, rank, dedication, address,
           styled=None, local=None, site=None, emails=None, phones=None,
           contact_sources=None, services=None, languages=None,
           founded=None, sources=None, kind="parish"):
    row = dict(
        id=row_id,
        parent=parent,
        kind=kind,
        rank=rank,
        name=name,
        local=local or styled or name,
        country="US",
        dedication=dedication,
        address=[address],
        sources=list(sources or []),
    )
    if styled:
        row["styled"] = styled
    if site:
        row["site"] = site
    if emails:
        row["emails"] = list(emails)
    if phones:
        row["phones"] = list(phones)
    if emails or phones:
        row["contact_sources"] = list(contact_sources or [])
        row["contact_checked"] = CHECKED
    if services:
        row["services"] = list(services)
    if languages:
        row["languages"] = list(languages)
    if founded:
        row["founded"] = founded
    return row


ROWS_BY_PARENT = {
    "acrod": [
        church(
            "us-wv-acrod-bluefield-dormition",
            "acrod",
            "Dormition of the Mother of God Church",
            "Church",
            "Dormition of the Mother of God",
            "187 Justin Lane, Bluefield, WV 24701",
            styled="Dormition of the Mother of God Orthodox Church",
            site="https://www.stmarysbluefield.org/",
            emails=["stmarysbluefield@gmail.com"],
            phones=["(304) 323-2648"],
            contact_sources=[
                "https://www.acrod.org/directories/parishview?parish=0058",
                "https://www.stmarysbluefield.org/",
            ],
            services=["Saturdays: 6:00 PM", "Sundays: 10:00 AM"],
            sources=[
                "https://www.acrod.org/directories/parishview?parish=0058",
                "https://www.stmarysbluefield.org/",
            ],
        ),
        church(
            "us-wv-acrod-morgantown-nativity",
            "acrod",
            "Nativity of the Blessed Virgin Mary Church",
            "Church",
            "Nativity of the Blessed Virgin Mary",
            "19 West Park Avenue, Morgantown, WV 26501",
            styled="St. Mary's Orthodox Church",
            site="https://www.stmarysorthodoxwv.org/",
            phones=["(724) 351-2013"],
            contact_sources=["https://www.stmarysorthodoxwv.org/"],
            services=["Liturgy: Sunday: 10:00 am"],
            sources=[
                "https://www.acrod.org/directories/parishview?parish=0059",
                "https://www.stmarysorthodoxwv.org/",
            ],
        ),
    ],
    "ep-pittsburgh": [
        church(
            "us-wv-goa-charleston-saint-john",
            "ep-pittsburgh",
            "St. John Church",
            "Church",
            "Saint John the Baptist",
            "3512 MacCorkle Ave., Charleston, WV 25304",
            styled="St. John Greek Orthodox Church",
            site="https://www.saintjohnwv.org/",
            emails=["stjohnwv@gmail.com"],
            phones=["(304) 925-3906"],
            contact_sources=["https://www.stjohnwv.org/contact-us"],
            services=["Divine Liturgy - Sundays 10:30am"],
            languages=["mostly English", "some hymns in Ancient Greek"],
            sources=[GOA_ROSTER, "https://www.saintjohnwv.org/"],
        ),
        church(
            "us-wv-goa-clarksburg-saint-spyridon",
            "ep-pittsburgh",
            "St. Spyridon Church",
            "Church",
            "Saint Spyridon",
            "1010 Factory St., Clarksburg, WV 26302",
            styled="St. Spyridon Greek Orthodox Church",
            site="https://www.stspyridon.wv.goarch.org/",
            phones=["(304) 624-5331"],
            contact_sources=[GOA_ROSTER],
            services=["Sunday: 10:30 AM - 12:00 PM"],
            founded="Founded in 1918",
            sources=[GOA_ROSTER, "https://www.stspyridon.wv.goarch.org/"],
        ),
        church(
            "us-wv-goa-huntington-saint-george",
            "ep-pittsburgh",
            "St. George Church",
            "Church",
            "Saint George",
            "701 11th Ave., Huntington, WV 25701",
            styled="St. George Greek Orthodox Church",
            site="https://www.stgeorgehwv.org/",
            phones=["(304) 522-7890"],
            contact_sources=["https://www.stgeorgehwv.org/contact/"],
            services=[
                "Orthros @ 9:30 AM",
                "Divine Liturgy @ 10:30 AM",
            ],
            sources=[GOA_ROSTER, "https://www.stgeorgehwv.org/"],
        ),
        church(
            "us-wv-goa-morgantown-assumption",
            "ep-pittsburgh",
            "Assumption Church",
            "Church",
            "Dormition of the Theotokos",
            "447 Spruce St., Morgantown, WV 26505",
            styled="Assumption Greek Orthodox Church",
            site="https://assumption.wv.goarch.org/",
            emails=["agocmorgantownwva@gmail.com"],
            phones=["(304) 292-9048"],
            contact_sources=[
                "https://assumption.wv.goarch.org/contact",
                "https://assumption.wv.goarch.org/about/ministries",
            ],
            services=["9:15 am Orthros", "10:30 am Liturgy"],
            sources=[GOA_ROSTER, "https://assumption.wv.goarch.org/"],
        ),
        church(
            "us-wv-goa-weirton-all-saints",
            "ep-pittsburgh",
            "All Saints Church",
            "Church",
            "All Saints",
            "3528 West St., Weirton, WV 26062",
            styled="All Saints Greek Orthodox Church",
            site="https://www.allstswwv.org/",
            phones=["(304) 797-9884"],
            contact_sources=["https://www.allstswwv.org/"],
            services=[
                "Sundays at 8:50AM for Orthros",
                "10:00AM for the Divine Liturgy",
            ],
            sources=[GOA_ROSTER, "https://www.allstswwv.org/"],
        ),
        church(
            "us-wv-goa-wheeling-saint-john-divine",
            "ep-pittsburgh",
            "St. John the Divine Church",
            "Church",
            "Saint John the Divine",
            "2215 Chapline St., Wheeling, WV 26003",
            styled="St. John the Divine Greek Orthodox Church",
            site="https://stjohngochurch.org/",
            emails=["secretary@stjohngochurch.org"],
            phones=["(304) 233-0757"],
            contact_sources=["https://stjohngochurch.org/"],
            sources=[GOA_ROSTER, "https://stjohngochurch.org/"],
        ),
    ],
    "antiochian-na": [
        church(
            "us-wv-antiochian-beckley-saint-nicholas",
            "antiochian-na",
            "St. Nicholas Church",
            "Church",
            "Saint Nicholas",
            "211 S. Heber St, Beckley, WV 25801-5424",
            styled="Saint Nicholas Antiochian Orthodox Church",
            site="https://www.orthodoxbeckley.org/",
            emails=["fr.samuel@att.net"],
            phones=["(304) 252-5821"],
            contact_sources=["https://www.orthodoxbeckley.org/contact"],
            services=[
                "Sunday 9:20am - Orthros",
                "Sunday 10:30am - Divine Liturgy",
                "Saturday 5:00pm - Great Vespers",
            ],
            sources=[ANTIOCHIAN_ROSTER, "https://www.orthodoxbeckley.org/"],
        ),
        church(
            "us-wv-antiochian-charleston-saint-george",
            "antiochian-na",
            "St. George Cathedral",
            "Cathedral",
            "Saint George",
            "190 Court Street, Charleston, WV 25301",
            styled="Saint George Orthodox Christian Cathedral",
            site="https://stgeorgecharleston.org/",
            emails=["office@stgeorgecharleston.org"],
            phones=["(304) 346-0106"],
            contact_sources=["https://stgeorgecharleston.org/"],
            services=[
                "GREAT VESPERS Saturdays at 5PM",
                "Sunday Services Orthros 9:30 AM",
                "Divine Liturgy 10:30 AM",
            ],
            sources=[ANTIOCHIAN_ROSTER, "https://stgeorgecharleston.org/"],
        ),
        church(
            "us-wv-antiochian-huntington-holy-spirit",
            "antiochian-na",
            "Holy Spirit Church",
            "Church",
            "Holy Spirit",
            "1 Woodhaven Dr., Huntington, WV 25701-9331",
            styled="Holy Spirit Orthodox Church",
            site="https://www.holyspiritwv.org/",
            emails=["frjohnwv@aol.com"],
            phones=["(304) 529-6693"],
            contact_sources=[ANTIOCHIAN_ROSTER, "https://www.holyspiritwv.org/contact"],
            sources=[ANTIOCHIAN_ROSTER, "https://www.holyspiritwv.org/"],
        ),
    ],
    "oca-western-pa": [
        church(
            "us-wv-oca-weirton-saint-nicholas",
            "oca-western-pa",
            "St. Nicholas Church",
            "Church",
            "Saint Nicholas",
            "604 Colliers Way, Weirton, WV 26062-5006",
            styled="St. Nicholas Orthodox Church",
            site="https://stnicholasweirton.org/",
            emails=["frandpnelko@gmail.com"],
            phones=["757-705-3285"],
            contact_sources=["https://www.oca.org/parishes/oca-wp-weisnc"],
            services=[
                "6:30 PM Vespers and Confessions. Saturday Evening",
                "9:30 AM Divine Liturgy. Sunday Morning",
                "8:30 AM Divine Liturgy. Mornings of Great Feasts",
            ],
            languages=["English"],
            sources=[
                "https://www.oca.org/parishes/oca-wp-weisnc",
                "https://stnicholasweirton.org/",
            ],
        ),
    ],
    "ru-eastern-america-rocor": [
        church(
            "us-wv-rocor-wayne-christ-savior",
            "ru-eastern-america-rocor",
            "Christ the Savior Church",
            "Church",
            "Christ the Savior",
            "6378 Route 152, Wayne, WV 25570",
            styled="Christ the Savior Orthodox Church",
            site="https://christthesavior.net/",
            emails=["frjonah@gmail.com"],
            phones=["(304) 272-2518"],
            contact_sources=["https://christthesavior.net/contact-us/"],
            services=[
                "Saturday Vigil: 6:00pm",
                "Sunday Divine Liturgy: 9:15am",
            ],
            sources=[
                ROCOR_ROSTER,
                "https://eadiocese.org/parishes.html?type=details&id=49",
                "https://christthesavior.net/",
            ],
        ),
        church(
            "us-wv-rocor-wayne-saint-john-damascus-chapel",
            "us-wv-rocor-wayne-christ-savior",
            "St. John of Damascus Chapel",
            "Chapel",
            "Saint John of Damascus",
            "1373 Left Fork Millers Fork Road, Wayne, WV 25570",
            sources=[
                "https://eadiocese.org/parishes.html?type=details&id=135",
                "https://eadiocese.org/news_201218_1",
            ],
        ),
        church(
            "us-wv-rocor-wayne-nativity-convent",
            "ru-eastern-america-rocor",
            "Convent of the Nativity of the Virgin Mary",
            "Convent",
            "Nativity of the Virgin Mary",
            "395 Holy Cross Road, Wayne, WV 25570",
            emails=["natconvent@juno.com"],
            phones=["(304) 849-4697"],
            contact_sources=["https://eadiocese.org/parishes.html?type=details&id=48"],
            sources=[ROCOR_ROSTER, "https://eadiocese.org/parishes.html?type=details&id=48"],
            kind="monastery",
        ),
        church(
            "us-wv-rocor-wayne-holy-cross-monastery",
            "ru-eastern-america-rocor",
            "Holy Cross Monastery",
            "Monastery",
            "Holy Cross",
            "505 Holy Cross Road, Wayne, WV 25570",
            site="https://www.holycross.org/",
            phones=["(304) 849-2072"],
            contact_sources=["https://eadiocese.org/parishes.html?type=details&id=47"],
            sources=[
                ROCOR_ROSTER,
                "https://eadiocese.org/parishes.html?type=details&id=47",
                "https://www.holycross.org/",
            ],
            kind="monastery",
        ),
        church(
            "us-wv-rocor-hedgesville-saint-cuthbert",
            "ru-eastern-america-rocor",
            "St. Cuthbert Western Rite Church",
            "Church",
            "Saint Cuthbert",
            "202 Main Street, Hedgesville, WV 25427",
            styled="St. Cuthbert's Orthodox Church",
            site="https://www.stcuthbertorthodoxchurch.org/",
            emails=["stcuthbertorthodoxchurch@gmail.com"],
            phones=["681-258-5014"],
            contact_sources=["https://www.stcuthbertorthodoxchurch.org/"],
            sources=[
                ROCOR_ROSTER,
                "https://eadiocese.org/parishes.html?type=details&id=161",
                "https://www.stcuthbertorthodoxchurch.org/",
            ],
        ),
    ],
    "serbian-eastern": [
        church(
            "us-wv-serbian-fairmont-holy-trinity",
            "serbian-eastern",
            "Holy Trinity Serbian Orthodox Mission",
            "Mission",
            "Holy Trinity",
            "408 Morgantown Street, Fairmont, WV 26554",
            site="https://holytrinityserborthwv.org/",
            emails=["stgeorge2@windstream.net"],
            phones=["(574) 855-6114"],
            contact_sources=[SERBIAN_ROSTER],
            sources=[SERBIAN_ROSTER, "https://holytrinityserborthwv.org/"],
        ),
    ],
}


def seat_from_address(row):
    """Return the municipality printed in the body's physical address."""
    lines = [
        line for line in row.get("address", [])
        if not line.lower().startswith("mailing address")
    ]
    if not lines:
        raise ValueError("%s lacks a physical address" % row.get("id"))
    match = re.search(
        r",\s*WV(?:\s+\d{5}(?:-\d{4})?)?\b", lines[0], re.IGNORECASE)
    if not match:
        raise ValueError("%s has no parseable West Virginia address" % row.get("id"))
    prefix = lines[0][:match.start()].strip()
    if "," not in prefix:
        raise ValueError("%s has no municipality delimiter" % row.get("id"))
    return prefix.rsplit(",", 1)[1].strip()


ENGLISH_NAMES = {
    row["id"]: row["name"]
    for rows in ROWS_BY_PARENT.values() for row in rows
}
ENGLISH_SEATS = {
    seat_from_address(row): seat_from_address(row)
    for rows in ROWS_BY_PARENT.values() for row in rows
}



GOARCH_PARISH_REVIEW = {'us-wv-goa-clarksburg-saint-spyridon': {'sources': ['https://www.pittsburgh.goarch.org/communities',
                                                     'https://www.stspyridon.wv.goarch.org/contact-us/'],
                                         'contact_sources': ['https://www.stspyridon.wv.goarch.org/contact-us/',
                                                             'https://www.pittsburgh.goarch.org/communities'],
                                         'contact_checked': '2026-12-16',
                                         'address': ['1010 Factory Street, Clarksburg, WV 26301']},
 'us-wv-goa-weirton-all-saints': {'sources': ['https://www.pittsburgh.goarch.org/communities',
                                              'https://www.allstswwv.org/parish-leadership/'],
                                  'contact_sources': ['https://www.allstswwv.org/parish-leadership/',
                                                      'https://www.pittsburgh.goarch.org/communities'],
                                  'contact_checked': '2026-12-16',
                                  'emails': ['office@allstswwv.org']}}
for _row in ROWS_BY_PARENT['ep-pittsburgh']:
    _row.update(GOARCH_PARISH_REVIEW.get(_row["id"], {}))

EXPECTED_COUNTS = {
    "acrod": 2,
    "ep-pittsburgh": 6,
    "antiochian-na": 3,
    "oca-western-pa": 1,
    "ru-eastern-america-rocor": 5,
    "serbian-eastern": 1,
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
    if out.get("site") and not out["site"].startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % out.get("id"))
    has_contacts = bool(out.get("emails") or out.get("phones"))
    if has_contacts:
        contact_sources = list(out.get("contact_sources") or [])
        if not contact_sources or len(contact_sources) > 3:
            raise ValueError("%s lacks bounded contact sources" % out.get("id"))
        if not all(url.startswith("https://") for url in contact_sources):
            raise ValueError("%s carries a non-HTTPS contact source" % out.get("id"))
        if out.get("contact_checked") not in {CHECKED, GOARCH_CONTACT_REVIEW_DATE}:
            raise ValueError("%s has an undated contact" % out.get("id"))
    elif out.get("contact_sources") or out.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" % out.get("id"))
    text = json.dumps(out, ensure_ascii=False)
    if "\u2013" in text or "\u2014" in text:
        raise ValueError("%s carries a forbidden long dash" % out.get("id"))
    return out


def check_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("country") != "US" or
            ledger.get("state") != "WV" or ledger.get("checked") != CHECKED):
        raise ValueError("United States candidate ledger header is stale")
    summary = ledger.get("published_summary") or {}
    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = 18
    if summary != expected:
        raise ValueError("West Virginia ledger count does not match rows")
    candidates = ledger.get("candidates") or []
    ids = [row.get("candidate_id") for row in candidates]
    if len(ids) != len(set(ids)) or "us-wv-rocor-keystone-saint-leonard" not in ids:
        raise ValueError("West Virginia candidate ledger is incomplete")
    if not ledger.get("official_jurisdiction_audit"):
        raise ValueError("West Virginia jurisdiction audit is empty")
    for row in candidates:
        sources = row.get("sources") or []
        if not sources or len(sources) > 3:
            raise ValueError("candidate %s has invalid sources" % row.get("candidate_id"))
    text = json.dumps(ledger, ensure_ascii=False)
    if "\u2013" in text or "\u2014" in text:
        raise ValueError("United States candidate ledger carries a long dash")
    return ledger


def build():
    public = json.loads(DIRECTORY_INDEX.read_text(encoding="utf-8"))
    public_ids = {row.get("id") for row in public.get("rows", [])}
    missing_parents = set(ROWS_BY_PARENT) - public_ids
    if missing_parents:
        raise ValueError("unknown parent ids: %s" % ", ".join(sorted(missing_parents)))
    if set(ROWS_BY_PARENT) != set(EXPECTED_COUNTS):
        raise ValueError("parent assertions do not match source groups")

    contributions = {}
    all_seen = set()
    for root_parent, source_rows in ROWS_BY_PARENT.items():
        rows = []
        branch_seen = set()
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            if (not row_id or row_id in all_seen or row_id in public_ids or
                    not row_id.startswith("us-wv-")):
                raise ValueError("duplicate or invalid id: %s" % row_id)
            if row.get("parent") not in ({root_parent} | branch_seen):
                raise ValueError("%s has an unknown branch parent" % row_id)
            if row.get("country") != "US":
                raise ValueError("%s is grouped under the wrong country" % row_id)
            if row.get("kind") not in {"parish", "monastery"}:
                raise ValueError("%s has an unsupported kind" % row_id)
            for required in ("rank", "name", "local", "dedication", "address"):
                if not row.get(required):
                    raise ValueError("%s lacks %s" % (row_id, required))
            branch_seen.add(row_id)
            all_seen.add(row_id)
            rows.append(row)
        if len(rows) != EXPECTED_COUNTS[root_parent]:
            raise ValueError("%s must contribute %d rows, found %d" % (
                root_parent, EXPECTED_COUNTS[root_parent], len(rows)))
        contributions[root_parent] = {
            "v": 1, "parent": root_parent, "country": "US", "rows": rows,
        }

    if sum(len(payload["rows"]) for payload in contributions.values()) != 18:
        raise ValueError("West Virginia must contribute exactly 18 rows")
    check_ledger()
    return contributions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", required=True)
    parser.parse_args()
    try:
        contributions = build()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory United States: %s" % exc, file=sys.stderr)
        return 1
    counts = ", ".join(
        "%s=%d" % (parent, len(payload["rows"]))
        for parent, payload in contributions.items()
    )
    print("West Virginia directory contributions: 18 rows (%s)" % counts)
    print("West Virginia candidate ledger: checked")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
