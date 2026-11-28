#!/usr/bin/env python3
"""Validate standalone Georgia Orthodox worship-body rows.

Current competent jurisdiction rosters control publication. The Assembly
directory is retained as a secondary comparison and discovery source only.

    python tools/directory_united_states_georgia.py --check
"""

import argparse
import concurrent.futures
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent.parent
DIRECTORY_INDEX = ROOT / "data" / "directory.v1.json"
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "united_states_georgia.json"
)
CHECKED = "2026-11-28"
EXPECTED_TOTAL = 33
EXPECTED_COUNTS = {
    "oca-south": 7,
    "oca-romanian": 1,
    "ep-atlanta": 9,
    "antiochian-na": 5,
    "ru-eastern-america-rocor": 6,
    "acrod": 1,
    "serbian-eastern": 1,
    "uoc-usa": 1,
    "romanian-americas": 1,
    "bulgarian-usa": 1,
}
EXPECTED_RANK_COUNTS = {
    "Church": 20,
    "Mission": 10,
    "Cathedral": 1,
    "Monastery": 1,
    "Parish": 1,
}
EXPECTED_CONTACT_COUNTS = {
    "with_body_site": 28,
    "with_email": 29,
    "with_phone": 31,
    "with_any_contact": 31,
}
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"


ASSEMBLY_ROSTER = (
    "https://www.assemblyofbishops.org/directories/parishes?clergy=a&"
    "searchType=parish&state=14"
)
OCA_ROSTER = "https://www.oca.org/parishes/state/GA"
GOA_ROSTER = (
    "https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&"
    "metropolis=-1&parish=&searchType=parish&state=14"
)
ANTIOCHIAN_ROSTER = "https://domse.org/domse-parishes/"
ANTIOCHIAN_ARCHDIOCESE_ROSTER = "https://www.antiochian.us/parishes"
ROCOR_ROSTER = "https://eadiocese.org/churches?ds_state=GA"
ACROD_ROSTER = (
    "https://www.acrod.org/directories/search/parishes?parish=&clergy=&"
    "city=&state=GA&deanery=&searchType=parish"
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
        "us-ga-oca-atlanta-saint-john-wonderworker", "oca-south", "Church",
        "St. John the Wonderworker Church", "St. John the Wonderworker",
        "Atlanta", "543 Cherokee Ave SE, Atlanta, GA 30312-3248",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-atlsjw",
         "https://www.sjww.org/contact-us"],
        "https://www.sjww.org/",
        ["frgabe@saintjohnwonderworker.org", "frgabe@sjww.org",
         "info@sjww.org"], ["404-577-6330", "404-558-0508"]),
    make_row(
        "us-ga-oca-carrollton-saint-patrick", "oca-south", "Mission",
        "St. Patrick Mission", "St. Patrick", "Carrollton",
        "101 Northwinds Boulevard, Suite C, Carrollton, GA 30117-2291",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-crlspm",
         "https://www.orthodoxpatrick.org/"],
        "https://www.orthodoxpatrick.org/",
        ["priest@orthodoxpatrick.org", "southeastern.dean@dosoca.org",
         "admin@orthodoxpatrick.org"], ["678-390-2545", "478-538-8161"]),
    make_row(
        "us-ga-oca-lilburn-constantine-helen", "oca-romanian", "Church",
        "SS. Constantine and Helen Church", "SS. Constantine and Helen",
        "Lilburn", "664 Dickens Rd NW, Lilburn, GA 30047-5839",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-ro-lilsch",
         "https://www.scechurch.org/"],
        "https://www.scechurch.org/",
        ["fathergeorge@scechurch.org", "contact@scechurch.org"],
        ["703-362-2473"]),
    make_row(
        "us-ga-oca-macon-saint-innocent", "oca-south", "Church",
        "St. Innocent Church", "St. Innocent", "Macon",
        "7301 Rivoli Rd, Macon, GA 31210",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-mcnsic",
         "https://www.st-innocent.org/contact"],
        "https://www.st-innocent.org/",
        ["ddtt@bellsouth.net", "fr.theophan@st-innocent.org",
         "info@st-innocent.org"],
        ["478-994-1648", "478-538-8161", "478-974-0991"]),
    make_row(
        "us-ga-oca-marietta-saint-basil", "oca-south", "Mission",
        "St. Basil the Great Mission", "St. Basil the Great", "Marietta",
        "520 W Atlanta St SE, Marietta, GA 30060-8639",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-marsbg",
         "https://www.stbasilmarietta.org/about"],
        "https://www.stbasilmarietta.org/",
        ["frpburholt@gmail.com", "fpburholt@gmail.com",
         "nasrallah@rbnlaw.com"],
        ["404-580-9808", "678-294-3553", "770-361-4874"]),
    make_row(
        "us-ga-oca-norcross-saint-mary-egypt", "oca-south", "Church",
        "St. Mary of Egypt Church", "St. Mary of Egypt", "Norcross",
        "925 Beaver Ruin Rd, Norcross, GA 30093",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-avesme",
         "https://www.stmaryofegypt.com/contact"],
        "https://www.stmaryofegypt.com/", ["smeoca.priest@gmail.com"],
        ["470-223-1748", "507-581-1972"]),
    make_row(
        "us-ga-oca-rincon-saint-mary-magdalene", "oca-south", "Church",
        "St. Mary Magdalene Church", "St. Mary Magdalene", "Rincon",
        "1625 Fort Howard Rd, Rincon, GA 31326",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-savsmm",
         "https://savannahorthodox.com/contact/"],
        "https://savannahorthodox.com/",
        ["kkocher007@aol.com", "matskomichael@att.net",
         "steve@osburnfamily.com", "frsteve@savannahorthodox.com",
         "hi@savannahorthodox.com"],
        ["248-921-1009", "702-521-6988", "912-756-5178"]),
    make_row(
        "us-ga-oca-toccoa-saint-timothy", "oca-south", "Church",
        "St. Timothy Church", "St. Timothy", "Toccoa",
        "722 Collins St, Toccoa, GA 30577",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-tocstc",
         "https://sttimothy-toccoa.org/contact"],
        "https://sttimothy-toccoa.org/",
        ["trinityoaks@protonmail.com", "pastor@sttimothy-toccoa.org"],
        ["931-257-4093", "706-491-8433"]),

    # Greek Orthodox Archdiocese, Metropolis of Atlanta
    make_row(
        "us-ga-goa-cumming-raphael-nicholas-irene", "ep-atlanta", "Church",
        "Sts. Raphael, Nicholas and Irene Church",
        "Sts. Raphael, Nicholas and Irene", "Cumming",
        "3074 Bethelview Road, Cumming, GA 30040",
        [GOA_ROSTER, "https://www.stsrni.org/contact"],
        "https://www.stsrni.org/", ["info@stsrni.org"],
        ["(770) 781-5250"]),
    make_row(
        "us-ga-goa-marietta-holy-transfiguration", "ep-atlanta", "Church",
        "Holy Transfiguration Church", "Holy Transfiguration", "Marietta",
        "3431 Trickum Road Northeast, Marietta, GA 30066-4660",
        [GOA_ROSTER, "https://holytransfiguration.info/about/contact-us/"],
        "https://holytransfiguration.info/",
        ["frchris@holytransfiguration.info",
         "frjohn@holytransfiguration.info",
         "frmichael@holytransfiguration.info",
         "office@holytransfiguration.info"], ["770-924-8080"]),
    make_row(
        "us-ga-goa-peachtree-city-saint-christopher", "ep-atlanta", "Church",
        "St. Christopher Hellenic Orthodox Church", "St. Christopher",
        "Peachtree City",
        "313 Dividend Drive, Suite 210, Peachtree City, GA 30269",
        [GOA_ROSTER, "https://www.saintchristopherhoc.org/contact-us"],
        "https://www.saintchristopherhoc.org/", phones=[
            "(770) 347-7729", "(404) 634-9345 x3", "(770) 381-1842",
            "(347) 203-9324", "(770) 719-1133", "(404) 428-7006",
            "(678) 360-4559", "(404) 434-0877", "(770) 830-5527",
            "(678) 423-7951", "(770) 253-2722", "(770) 298-4496",
            "(404) 405-5370", "(770) 298-4493", "(678) 570-5083",
            "(770) 461-1800", "(770) 487-4932",
        ]),
    make_row(
        "us-ga-goa-atlanta-annunciation", "ep-atlanta", "Cathedral",
        "Annunciation Cathedral", "Annunciation", "Atlanta",
        "2500 Clairmont Road Northeast, Atlanta, GA 30329-2709",
        [GOA_ROSTER, "https://www.atlgoc.org/contact-us"],
        "https://www.atlgoc.org/",
        ["frchristos@atlgoc.org", "frpaulk@atlgoc.org",
         "office@atlgoc.org"], ["(404) 633-5870", "(404) 633-6018"]),
    make_row(
        "us-ga-goa-watkinsville-saint-philothea", "ep-atlanta", "Church",
        "St. Philothea Church", "St. Philothea", "Watkinsville",
        "3761 Mars Hill Road, Watkinsville, GA 30677-1580",
        [GOA_ROSTER, "https://www.stphilothea.org/contact"],
        "https://www.stphilothea.org/",
        ["franthonysalzman@gmail.com", "frantonios@ilicons.us",
         "saint.philothea@gmail.com"],
        ["(706) 224-9734", "(770) 725-5035", "(770) 841-3937"]),
    make_row(
        "us-ga-goa-augusta-holy-trinity", "ep-atlanta", "Church",
        "Holy Trinity Church", "Holy Trinity", "Augusta",
        "953 Telfair Street, Augusta, GA 30901-2205",
        [GOA_ROSTER, "https://www.holytrinityaugusta.org/contact-us"],
        "https://www.holytrinityaugusta.org/",
        ["augustaholytrinity@gmail.com", "holytrinitygoc@bellsouth.net"],
        ["(706) 724-1087", "(706) 724-3621", "706.888.8382"]),
    make_row(
        "us-ga-goa-macon-holy-cross", "ep-atlanta", "Church",
        "Holy Cross Church", "Holy Cross", "Macon",
        "859 1st Street, Macon, GA 31201-6876",
        [GOA_ROSTER, "https://holycrossga.org/"],
        "https://holycrossga.org/",
        ["frtheodore@holycrossga.org", "office@holycrossga.org"],
        ["(478) 745-0160", "(478) 621-0744"]),
    make_row(
        "us-ga-goa-savannah-saint-paul", "ep-atlanta", "Church",
        "St. Paul Church", "St. Paul", "Savannah",
        "14 West Anderson Street, Savannah, GA 31401-6738",
        [GOA_ROSTER, "https://www.stpaulsgoc.org/contact"],
        "https://www.stpaulsgoc.org/", ["office@stpaulsgoc.org"],
        ["(912) 236-7321", "(912) 236-8256"]),
    make_row(
        "us-ga-goa-columbus-holy-transfiguration", "ep-atlanta", "Church",
        "Holy Transfiguration Church", "Holy Transfiguration", "Columbus",
        "4612 Gilbert Avenue, Columbus, GA 31904-5938",
        [GOA_ROSTER, "https://orthodoxcolumbus.org/contact-us/"],
        "https://orthodoxcolumbus.org/",
        ["agravesrn@gmail.com", "gomejar@gmail.com", "smuse52@gmail.com"],
        ["706.660.1777"]),

    # Antiochian Orthodox Christian Archdiocese
    make_row(
        "us-ga-antiochian-atlanta-saint-elias", "antiochian-na", "Church",
        "St. Elias Antiochian Orthodox Church", "St. Elias", "Atlanta",
        "2045 Ponce de Leon Avenue Northeast, Atlanta, GA 30307",
        [ANTIOCHIAN_ROSTER, ANTIOCHIAN_ARCHDIOCESE_ROSTER],
        emails=["steliasofatlanta@yahoo.com"], phones=["(404) 378-8191"]),
    make_row(
        "us-ga-antiochian-hiram-saint-stephen", "antiochian-na", "Church",
        "St. Stephen Antiochian Orthodox Church", "St. Stephen", "Hiram",
        "130 Holy Cross Path, Hiram, GA 30141",
        [ANTIOCHIAN_ROSTER, "https://ststephenoc.org/contactus"],
        "https://ststephenoc.org/",
        ["frnathan@ststephenoc.org", "jacob@bizylife.com",
         "office@ststephenoc.org"], ["770-489-0010"]),
    make_row(
        "us-ga-antiochian-atlanta-advent", "antiochian-na", "Mission",
        "Church of the Advent Antiochian Orthodox Mission",
        "Church of the Advent", "Atlanta",
        "Suite F, 1610 Hosea L Williams Drive NE, Atlanta, GA 30317",
        [ANTIOCHIAN_ROSTER, "https://adventatlanta.org/"],
        "https://adventatlanta.org/", ["info@adventatlanta.org"],
        ["(404) 954-0031"]),
    make_row(
        "us-ga-antiochian-gainesville-saint-james", "antiochian-na",
        "Mission", "St. James Antiochian Orthodox Mission", "St. James",
        "Gainesville", "3579 McEver Road, Gainesville, GA 30504-5501",
        [ANTIOCHIAN_ROSTER,
         "https://www.saintjamesorthodoxchurch.org/contact-us"],
        "https://www.saintjamesorthodoxchurch.org/",
        ["digitalmedia@saintjamesorthodoxchurch.org", "frstevenr@gmail.com",
         "khouriachristine@gmail.com", "lorez@rousseyunit.com",
         "parishcouncil@saintjamesorthodoxchurch.org",
         "priest@saintjamesorthodoxchurch.org", "s42r11@hotmail.com",
         "secretary@saintjamesorthodoxchurch.org",
         "sundayschool@saintjamesorthodoxchurch.org",
         "treasurer@saintjamesorthodoxchurch.org",
         "womensgroup@saintjamesorthodoxchurch.org"], ["770 639-3641"]),
    make_row(
        "us-ga-antiochian-blue-ridge-mission", "antiochian-na", "Mission",
        "Mission in Blue Ridge", "Mission in Blue Ridge", "Blue Ridge",
        "7 Ewing Street, Blue Ridge, GA 30513", [ANTIOCHIAN_ROSTER]),

    # Russian Orthodox Church Outside of Russia
    make_row(
        "us-ga-rocor-cumming-joy-all-sorrow", "ru-eastern-america-rocor",
        "Church", "Joy of All Who Sorrow Church", "Joy of All Who Sorrow",
        "Cumming", "6728 Campground Road, Cumming, GA 30040",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes.html?type=details&id=36",
         "https://www.joyofallwhosorrow.info/"],
        "https://www.joyofallwhosorrow.info/",
        ["church@joyofallwhosorrow.info"], ["770-886-7111"]),
    make_row(
        "us-ga-rocor-resaca-glorious-ascension",
        "ru-eastern-america-rocor", "Monastery",
        "Monastery of the Glorious Ascension", "Glorious Ascension",
        "Resaca", "5052 Highway 41 N, Resaca, GA 30735",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes.html?type=details&id=37",
         "https://motgaresaca.org/contact"],
        "https://motgaresaca.org/",
        ["gloriousascensionmonastery@gmail.com"], ["706-277-9442"]),
    make_row(
        "us-ga-rocor-rome-saint-clement", "ru-eastern-america-rocor",
        "Mission", "St. Clement of Rome Mission", "St. Clement of Rome",
        "Rome", "1007 Shorter Avenue NW, Rome, GA 30165",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes.html?type=details&id=178",
         "https://www.stclementofrome.net/contact-us"],
        "https://www.stclementofrome.net/",
        ["stclement.orthodox@gmail.com"], ["706-314-8840", "706-528-0074"]),
    make_row(
        "us-ga-rocor-canton-saint-innocent", "ru-eastern-america-rocor",
        "Mission", "St. Innocent of Alaska Mission", "St. Innocent of Alaska",
        "Canton", "1085 Orchid Way, Canton, GA 30115",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes.html?type=details&id=180"],
        emails=["aaronjblanco@protonmail.com"], phones=["512-264-4302"]),
    make_row(
        "us-ga-rocor-dallas-saint-katherine", "ru-eastern-america-rocor",
        "Mission", "St. Katherine of Alexandria Mission",
        "St. Katherine of Alexandria", "Dallas",
        "26 Riverwood View, Dallas, GA 30157",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes.html?type=details&id=179",
         "https://stkatherineofalexandria.org/contact"],
        "https://stkatherineofalexandria.org/",
        ["stkatherinesmission@gmail.com", "anapbm@gmail.com"],
        ["470-733-4845"]),
    make_row(
        "us-ga-rocor-roswell-saint-mary-egypt",
        "ru-eastern-america-rocor", "Church",
        "St. Mary of Egypt Church", "St. Mary of Egypt", "Roswell",
        "1765 Woodstock Road, Roswell, GA 30075",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes.html?type=details&id=38",
         "https://www.stmaryofegypt.org/"],
        "https://www.stmaryofegypt.org/", ["fr_John@msn.com"],
        ["(770) 640-1780", "(404) 579-6969"]),

    # American Carpatho-Russian Orthodox Diocese
    make_row(
        "us-ga-acrod-woodstock-saint-elizabeth", "acrod", "Mission",
        "St. Elizabeth Mission", "St. Elizabeth", "Woodstock",
        "2265 E. Cherokee Drive, Woodstock, GA 30188",
        [ACROD_ROSTER,
         "https://www.acrod.org/directories/parishview?parish=0061",
         "https://www.stelizabethga.org/contact-us"],
        "https://www.stelizabethga.org/", ["fatherdutko@gmail.com"],
        ["(404) 268-6359"]),

    # Serbian Orthodox Church
    make_row(
        "us-ga-serbian-lilburn-peter-paul", "serbian-eastern", "Church",
        "Sts. Peter and Paul Serbian Orthodox Church",
        "Sts. Peter and Paul", "Lilburn",
        "1558 Hewatt Rd SW, Lilburn, GA 30044",
        [SERBIAN_ROSTER,
         "https://www.serborth.org/parishes.html?type=details&id=316",
         "https://www.atlantaserbs.com/Contact.htm"],
        "https://www.atlantaserbs.com/", ["frmiladin@gmail.com"],
        ["(724) 219-5456", "770-377-5478", "770-696-4921"]),

    # Ukrainian Orthodox Church of the USA
    make_row(
        "us-ga-uoc-atlanta-saint-andrew", "uoc-usa", "Parish",
        "St. Andrew Parish", "St. Andrew", "Atlanta",
        "4818 Smith Drive, Atlanta, GA 30041", [UOC_ROSTER],
        phones=["678-480-2911"]),

    # Romanian Orthodox Metropolia of the Americas
    make_row(
        "us-ga-romanian-dacula-saint-mary", "romanian-americas", "Church",
        "Saint Mary Romanian Orthodox Church", "Saint Mary", "Dacula",
        "2875 Winder Hwy, Dacula, GA 30019",
        [ROMANIAN_ROSTER,
         "https://www.mitropolia.us/index.php/en/structure/parish-directory/"
         "306-st-mary-romanian-orthodox-church-dacula-ga",
         "https://saintmaryro.org/contact/"],
        "https://saintmaryro.org/",
        ["church@saintmaryro.org", "clempus@yahoo.com",
         "priest@stmaryro.org", "dm_liliana@yahoo.com",
         "tin_lazar@yahoo.com", "rclempus@gmail.com",
         "claudescu50@yahoo.com", "saintmaryro@gmail.com"],
        ["404-384-9297", "404-518-1042", "404-918-6165",
         "678-628-0437", "678-677-2361", "678-788-5716"]),

    # Bulgarian Eastern Orthodox Diocese of the USA, Canada and Australia
    make_row(
        "us-ga-bulgarian-atlanta-saint-nicholay", "bulgarian-usa", "Mission",
        "St. Nicholay Orthodox Church", "St. Nicholay", "Atlanta",
        "Atlanta, GA", [BULGARIAN_ROSTER,
                        "https://www.bulgariandiocese.org/"
                        "parishdirectory.html?type=details&id=53"]),
]


ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}


LIVE_EXPECTATIONS = {
    ASSEMBLY_ROSTER: ["Number of returned parishes: 23/23",
                      "St. George Chapel"],
    OCA_ROSTER: ["Parishes in Georgia", "St. Patrick Mission",
                 "St. Timothy Church"],
    GOA_ROSTER: ["Number of returned parishes: 9/9", "Holy Cross Church",
                 "Holy Transfiguration Church"],
    ANTIOCHIAN_ROSTER: ["DOMSE Parishes & Missions",
                        "Mission in Blue Ridge"],
    ROCOR_ROSTER: ["St. Clement of Rome Mission",
                   "St. Michael Garden Cemetery Chapel"],
    ACROD_ROSTER: ["Number of returned parishes: 1/1",
                   "St. Elizabeth Mission"],
    SERBIAN_ROSTER: ["Lilburn, GA", "STS PETER AND PAUL"],
    UOC_ROSTER: ["GEORGIA", "St. Andrew Parish"],
    MOSCOW_ROSTER: ["Patriarchal Parishes in the USA"],
    ROMANIAN_ROSTER: ["Saint Mary Romanian Orthodox Church, Dacula, GA"],
    BULGARIAN_ROSTER: ["St. Nicholay Orthodox Church", "Atlanta, GA"],
    MACEDONIAN_ROSTER: ["American", "Canadian"],
    GEORGIAN_ROSTER: ["Georgian Orthodox Diocese of North America"],
    OCU_ROSTER: ["Parishes"],
    ALBANIAN_ROSTER: ["Parishes"],
}


BOT_BLOCKED_SITES = {
    "https://www.saintchristopherhoc.org/": 403,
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
            ledger.get("state") != "GA" or ledger.get("checked") != CHECKED):
        raise ValueError("Georgia candidate ledger header is stale")
    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected:
        raise ValueError("Georgia ledger count does not match rows")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("Georgia ledger rank count is stale")
    if ledger.get("contact_summary") != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Georgia ledger contact count is stale")
    if ledger.get("held_summary") != {
            "held_bodies": 2,
            "dated_assembly_held": 1,
            "current_cemetery_only": 1,
    }:
        raise ValueError("Georgia held-body count is stale")
    comparison = ledger.get("assembly_comparison") or {}
    if comparison != {
            "dated_listings": 23,
            "current_matches": 22,
            "held_stale_or_unconfirmed": 1,
            "current_bodies_omitted": 11,
    }:
        raise ValueError("Georgia Assembly comparison is stale")
    totals = {
        field: sum(entry.get(field, 0) for entry in
                   ledger.get("assembly_by_jurisdiction") or [])
        for field in comparison
    }
    if totals != comparison:
        raise ValueError("Georgia Assembly jurisdiction totals disagree")
    audits = ledger.get("official_jurisdiction_audit") or []
    audited = {entry.get("parent") for entry in audits}
    required = {
        "oca-south", "oca-romanian", "ep-atlanta", "antiochian-na",
        "ru-eastern-america-rocor", "acrod", "serbian-eastern", "uoc-usa",
        "romanian-americas", "bulgarian-usa", "mp-parishes-usa",
        "mk-america-canada", "ge-north-america", "ukraine-ocu",
        "albanian-americas", "ep-palestinian-jordanian-vicariate",
    }
    if not required.issubset(audited):
        raise ValueError("Georgia jurisdiction audit is incomplete")
    current_counts = {
        entry.get("parent"): entry.get("current_count") for entry in audits
    }
    for parent, expected_count in EXPECTED_COUNTS.items():
        if current_counts.get(parent) != expected_count:
            raise ValueError("Georgia audit count is stale for %s" % parent)
    if len(ledger.get("candidates") or []) != 2:
        raise ValueError("Georgia held-body ledger count is stale")
    for entry in audits:
        ledger_sources(entry)
    for entry in ledger.get("candidates") or []:
        ledger_sources(entry)
    for entry in ledger.get("decisions") or []:
        ledger_sources(entry)
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("Georgia ledger carries forbidden punctuation")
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
                not re.fullmatch(r"us-ga-[a-z0-9-]+", row_id)):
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
        raise ValueError("Georgia parent counts do not match audit")
    if dict(ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("Georgia rank counts do not match audit")
    result = summary(contributions)
    observed_contacts = {
        key: result[key] for key in EXPECTED_CONTACT_COUNTS
    }
    if observed_contacts != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Georgia contact counts do not match audit")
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
    """Confirm official sources and current body sites remain live."""
    def inspect_source(item):
        url, markers = item
        unused, page = fetch_html(url)
        page = html.unescape(re.sub(r"<[^>]+>", " ", page))
        page = re.sub(r"\s+", " ", page).casefold()
        for marker in markers:
            if marker.casefold() not in page:
                raise ValueError("%s lacks live marker %r" % (url, marker))
        return url

    def inspect_site(row):
        url = row["site"]
        try:
            final_url, page = fetch_html(url)
        except HTTPError as exc:
            expected = BOT_BLOCKED_SITES.get(url)
            if exc.code != expected:
                raise
            return "bot-blocked:%s" % url
        if not final_url.startswith("https://"):
            raise ValueError("%s redirected away from HTTPS" % url)
        words = [word for word in re.findall(r"[A-Za-z]+", row["name"])
                 if len(word) > 3 and word.lower() not in {
                     "church", "orthodox", "mission", "saint", "saints",
                     "parish", "cathedral", "monastery", "hellenic",
                 }]
        text = html.unescape(re.sub(r"<[^>]+>", " ", page)).casefold()
        if words and not any(word.casefold() in text for word in words):
            raise ValueError("%s does not identify %s" % (url, row["id"]))
        return url

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        sources = list(pool.map(
            inspect_source, sorted(LIVE_EXPECTATIONS.items())))
        sites = list(pool.map(
            inspect_site, [row for row in ROWS if row.get("site")]))
    blocked = sum(value.startswith("bot-blocked:") for value in sites)
    if blocked != len(BOT_BLOCKED_SITES):
        raise ValueError("Georgia bot-blocked site count changed")
    return len(sources), len(sites), blocked


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        contributions = build()
        live = check_live() if args.check_live else (0, 0, 0)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("Georgia directory check failed: %s" % exc, file=sys.stderr)
        return 1
    result = summary(contributions)
    if args.json:
        print(json.dumps({"summary": result, "contributions": contributions},
                         ensure_ascii=False, indent=2))
    else:
        print(
            "Georgia directory check passed: %d bodies, %d parents, "
            "%d sites, %d emails, %d phones" % (
                result["worship_bodies"], len(result["parents"]),
                result["with_body_site"], result["with_email"],
                result["with_phone"])
        )
        print(
            "Georgia Assembly reconciliation: 23 dated, 22 current, "
            "1 held, 11 current omissions; 2 held bodies overall"
        )
        if args.check_live:
            print(
                "Georgia live checks passed: %d official sources, %d body "
                "sites, %d browser-only site" % live
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
