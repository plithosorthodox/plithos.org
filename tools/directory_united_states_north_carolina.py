#!/usr/bin/env python3
"""Validate standalone North Carolina Orthodox worship-body rows.

Current competent jurisdiction rosters control publication. The Assembly
directory is retained as a secondary comparison and discovery source only.

    python tools/directory_united_states_north_carolina.py --check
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
    "united_states_north_carolina.json"
)
CHECKED = "2026-11-28"
EXPECTED_TOTAL = 42
EXTERNAL_PARENTS = {"ep-slavic-vicariate"}
EXPECTED_COUNTS = {
    "oca-south": 8,
    "oca-romanian": 2,
    "oca": 1,
    "ep-new-jersey": 13,
    "antiochian-na": 4,
    "ru-eastern-america-rocor": 5,
    "acrod": 3,
    "serbian-eastern": 2,
    "uoc-usa": 2,
    "mp-parishes-usa": 1,
    "ep-slavic-vicariate": 1,
}
EXPECTED_RANK_COUNTS = {
    "Church": 29,
    "Cathedral": 1,
    "Mission": 8,
    "Chapel": 2,
    "Military Chapel": 1,
    "Parish": 1,
}
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"


ASSEMBLY_ROSTER = (
    "https://www.assemblyofbishops.org/directories/parishes?clergy=a&"
    "searchType=parish&state=34"
)
OCA_ROSTER = "https://www.oca.org/parishes/state/NC"
GOA_ROSTER = (
    "https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&"
    "metropolis=-1&parish=&searchType=parish&state=34"
)
ANTIOCHIAN_ROSTER = "https://domse.org/domse-parishes/"
ROCOR_ROSTER = "https://eadiocese.org/ncarolina.html"
ACROD_ROSTER = (
    "https://www.acrod.org/directories/search/parishes?parish=&clergy=&"
    "city=&state=NC&deanery=&searchType=parish"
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
SLAVIC_XENIA = (
    "https://slavonic.org/en/church-of-st-xenia-of-saint-petersburg-in-"
    "raleigh-north-carolina/"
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
        "us-nc-oca-pinehurst-saint-andrew", "oca-south", "Chapel",
        "Saint Andrew the First-Called Orthodox Chapel",
        "Saint Andrew the First-Called", "Pinehurst",
        "10 Azalea Rd, Pinehurst, NC 28374",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-pincsa"],
        emails=["koljoshua@aol.com", "OrthodoxPinehurst@gmail.com"],
        phones=["(910) 684-3239", "336-354-2893"]),
    make_row(
        "us-nc-oca-hickory-archangel-gabriel", "oca-south", "Mission",
        "Archangel Gabriel Mission", "Archangel Gabriel", "Hickory",
        "4164 Henry River Rd, Hickory, NC 28602",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-hicsga",
         "https://archangelgabrielhickory.org/"],
        "https://archangelgabrielhickory.org/",
        ["msw.padre@icloud.com", "priest@archangelgabrielhickory.org"],
        ["704-284-4221", "828-409-4669"]),
    make_row(
        "us-nc-oca-jacksonville-saint-nicholas", "oca",
        "Military Chapel", "St. Nicholas Military Chapel",
        "St. Nicholas", "Jacksonville",
        "993 Butler Dr, Jacksonville, NC 28544",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-st-jckclj"],
        emails=["chapelofstnicholas270@gmail.com"],
        phones=["910-451-3210"]),
    make_row(
        "us-nc-oca-kannapolis-saint-john-baptizer", "oca-romanian",
        "Church", "St. John the Baptizer Church", "St. John the Baptizer",
        "Kannapolis", "8228 Park Edwards Rd, Kannapolis, NC 28081",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-ro-kansjb",
         "https://biserica.us/"],
        "https://biserica.us/",
        ["pr.cristianmihailpreda@gmail.com", "prmpreda@gmail.com",
         "doncamihai@yahoo.com"],
        ["(570) 535-8212", "570-535-9740", "775-247-8654",
         "929-343-8332"]),
    make_row(
        "us-nc-oca-edenton-saint-george", "oca-south", "Mission",
        "St. George Mission", "St. George", "Edenton",
        "212 E Church St, Edenton, NC 27932",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-ednsgc"],
        emails=["carolinas.dean@dosoca.org", "orthodoxedenton@coastalnet.com"],
        phones=["252-482-2006", "843-881-5010"]),
    make_row(
        "us-nc-oca-durham-saint-basil", "oca-romanian", "Church",
        "St. Basil The Great Church", "St. Basil the Great", "Durham",
        "1902 W Main St, Durham, NC 27705",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-ro-dursbg",
         "https://sfantulvasile.org/contact/feedback"],
        "https://sfantulvasile.org/",
        ["danielflorean@gmail.com", "florin.sipos08@gmail.com"],
        ["(919) 218-8277", "(919) 606-1913"]),
    make_row(
        "us-nc-oca-castle-hayne-saint-basil", "oca-south", "Church",
        "St. Basil the Great Church", "St. Basil the Great", "Castle Hayne",
        "4601 Blue Clay Rd, Castle Hayne, NC 28429-6124",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-wilsbg",
         "https://www.wilmingtonoca.org/"],
        "https://www.wilmingtonoca.org/",
        ["fatherandrew@wilmingtonoca.org", "info@wilmingtonoca.org"],
        ["843-324-8791", "910-805-0981"]),
    make_row(
        "us-nc-oca-raleigh-holy-transfiguration", "oca-south", "Church",
        "Holy Transfiguration Church", "Holy Transfiguration", "Raleigh",
        "5408 Tryon Rd, Raleigh, NC 27606-4137",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-ralhtc",
         "https://www.holytransfiguration-oca.org/"],
        "https://www.holytransfiguration-oca.org/",
        ["holytransfigurationpriest@gmail.com"], ["(919) 475-2128"]),
    make_row(
        "us-nc-oca-kernersville-holy-cross", "oca-south", "Church",
        "Holy Cross Church", "Holy Cross", "Kernersville",
        "1320 Masten Dr, Kernersville, NC 27284-7484",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-grehcm",
         "https://www.holycrossoca.org/"],
        "https://www.holycrossoca.org/",
        ["frc@holycrossoca.org", "frsergio@holycrossoca.org",
         "kjlawrence@aol.com", "karenbrudnak@yahoo.com"],
        ["336-688-9920", "843-469-7946"]),
    make_row(
        "us-nc-oca-fayetteville-saint-nicholas", "oca-south", "Mission",
        "St. Nicholas Mission", "St. Nicholas", "Fayetteville",
        "735 Southern Ave, Fayetteville, NC 28306",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-faysnm",
         "https://www.stnicholasnc.com/"],
        "https://www.stnicholasnc.com/", ["koljoshua@aol.com"],
        ["336-354-2893", "910-484-7771"]),
    make_row(
        "us-nc-oca-charlotte-nativity-theotokos", "oca-south", "Church",
        "Nativity of the Holy Theotokos Church",
        "Nativity of the Holy Theotokos", "Charlotte",
        "1700 Mineral Springs Rd, Charlotte, NC 28262",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-cltnht",
         "https://holyvirgin.net/"],
        "https://holyvirgin.net/", ["frbill@holyvirgin.net"],
        ["704-807-0800", "704-894-0363"]),

    # Greek Orthodox Archdiocese, Metropolis of New Jersey
    make_row(
        "us-nc-goa-winston-salem-annunciation", "ep-new-jersey", "Church",
        "Annunciation Church", "Annunciation", "Winston-Salem",
        "435 Keating Dr, Winston-Salem, NC 27104-3907",
        [GOA_ROSTER, "https://www.wsgoc.org/contact"],
        "https://www.wsgoc.org/", phones=["(336) 765-7145"]),
    make_row(
        "us-nc-goa-burlington-saint-katherine", "ep-new-jersey", "Church",
        "St. Katherine Church", "St. Katherine", "Burlington",
        "2150 W Front St, Burlington, NC 27215",
        [GOA_ROSTER, "https://www.stkatherine.nc.goarch.org/contact/"],
        "https://www.stkatherine.nc.goarch.org/",
        ["stkatherinegocburlington@gmail.com"], ["(336) 226-8243"]),
    make_row(
        "us-nc-goa-high-point-saint-george", "ep-new-jersey", "Church",
        "St. George Church", "St. George", "High Point",
        "808 N Hamilton St, High Point, NC 27262-4027",
        [GOA_ROSTER, "https://www.saintgeorgehp.org/contact-us"],
        "https://www.saintgeorgehp.org/", phones=["(336) 889-9020"]),
    make_row(
        "us-nc-goa-greensboro-dormition", "ep-new-jersey", "Church",
        "Dormition of the Theotokos Church", "Dormition of the Theotokos",
        "Greensboro", "800 Westridge Rd, Greensboro, NC 27410-4504",
        [GOA_ROSTER, "https://dormition.nc.goarch.org/"],
        "https://dormition.nc.goarch.org/",
        ["office@dormition.nc.goarch.org"], ["336-292-8013"]),
    make_row(
        "us-nc-goa-raleigh-holy-trinity", "ep-new-jersey", "Church",
        "Holy Trinity Church", "Holy Trinity", "Raleigh",
        "5000 Lead Mine Rd, Raleigh, NC 27612-3434",
        [GOA_ROSTER, "https://www.holytrinityraleigh.org/contact-us"],
        "https://www.holytrinityraleigh.org/",
        ["htraleighfr@gmail.com", "htraleighoffice@gmail.com"],
        ["(919) 781-4548"]),
    make_row(
        "us-nc-goa-durham-saint-barbara", "ep-new-jersey", "Church",
        "St. Barbara Church", "St. Barbara", "Durham",
        "8306 NC Highway 751, Durham, NC 27713-6860",
        [GOA_ROSTER,
         "https://www.goarch.org/documents/32058/14555342/"
         "March%2B2025%2BUpdate.pdf",
         "https://stbarbarachurchdurhamnc.com/2024/03/03/contact-us/"],
        "https://stbarbarachurchdurhamnc.com/",
        ["fatherstavroforos2012@gmail.com"], ["(919) 484-1600"]),
    make_row(
        "us-nc-goa-grimesland-holy-cross-holy-apostles", "ep-new-jersey",
        "Church", "Holy Cross - Holy Apostles Greek Orthodox Church",
        "Holy Cross and Holy Apostles", "Grimesland",
        "5799 NC 33, Grimesland, NC 27837",
        [GOA_ROSTER, "https://holyapostlesgreenvillenc.org/contact"],
        "https://holyapostlesgreenvillenc.org/",
        ["greenvilleorthodox@gmail.com"], ["252-758-0232"]),
    make_row(
        "us-nc-goa-mooresville-saint-luke", "ep-new-jersey", "Church",
        "St. Luke Greek Orthodox Church", "St. Luke", "Mooresville",
        "134-A Talbert Pointe Dr, Mooresville, NC 28117",
        [GOA_ROSTER, "https://www.stlukegoc.org/contact-us"],
        "https://www.stlukegoc.org/",
        ["fr.robert.lawrence@gmail.com", "office@stluke-nc.org"],
        ["704-660-6915", "980-829-7826"]),
    make_row(
        "us-nc-goa-charlotte-holy-trinity", "ep-new-jersey", "Cathedral",
        "Holy Trinity Greek Orthodox Cathedral", "Holy Trinity", "Charlotte",
        "600 East Blvd, Charlotte, NC 28203-5112",
        [GOA_ROSTER, "https://htgo.org/contact/"], "https://htgo.org/",
        ["eleni@htgo.org", "frances@htgo.org", "frElefterios@htgo.org",
         "frjonathan@htgo.org", "gpetsas@htgo.org", "greekschool@htgo.org",
         "kathy@htgo.org", "office@htgo.org", "preschool@htgo.org",
         "president@htgo.org", "robert@htgo.org", "sarah@htgo.org",
         "skakouras@htgo.org"],
        ["704-333-4961", "704-334-4771", "704-502-3859"]),
    make_row(
        "us-nc-goa-charlotte-saint-nektarios", "ep-new-jersey", "Church",
        "St. Nektarios Church", "St. Nektarios", "Charlotte",
        "5108 Kuykendall Rd, Charlotte, NC 28270-0269",
        [GOA_ROSTER, "https://www.stnektarios.org/"],
        "https://www.stnektarios.org/", ["office@stnektarios.org"],
        ["704-708-4669", "704-846-6094"]),
    make_row(
        "us-nc-goa-fayetteville-constantine-helen", "ep-new-jersey",
        "Church", "Sts. Constantine and Helen Church",
        "Sts. Constantine and Helen", "Fayetteville",
        "614 Oakridge Ave, Fayetteville, NC 28305-4626",
        [GOA_ROSTER, "https://www.faygreekchurch.com/contact"],
        "https://www.faygreekchurch.com/", ["fayorthodox@gmail.com"],
        ["(910) 484-2010", "(910) 484-8925", "(910) 485-5046"]),
    make_row(
        "us-nc-goa-wilmington-saint-nicholas", "ep-new-jersey", "Church",
        "St. Nicholas Church", "St. Nicholas", "Wilmington",
        "608 S College Rd, Wilmington, NC 28403-3202",
        [GOA_ROSTER,
         "https://stnicholaswilmington.org/about-us/contact-us/"],
        "https://stnicholaswilmington.org/",
        ["frsteven@stnicholaswilmington.org",
         "office@stnicholaswilmington.org"], ["(910) 392-4444"]),
    make_row(
        "us-nc-goa-asheville-holy-trinity", "ep-new-jersey", "Church",
        "Holy Trinity Church", "Holy Trinity", "Asheville",
        "227 Cumberland Ave, Asheville, NC 28801",
        [GOA_ROSTER, "https://www.htavl.org/"], "https://www.htavl.org/",
        ["office@htavl.org"], ["(828) 253-3754"]),

    # Antiochian Orthodox Christian Archdiocese
    make_row(
        "us-nc-antiochian-boone-peter-paul", "antiochian-na", "Church",
        "Sts. Peter & Paul Antiochian Orthodox Church",
        "Sts. Peter & Paul", "Jefferson",
        "326 E. Main Street, Jefferson, NC 28640",
        [ANTIOCHIAN_ROSTER], phones=["(336) 844-0534"]),
    make_row(
        "us-nc-antiochian-concord-good-shepherd", "antiochian-na", "Mission",
        "Christ the Good Shepherd Orthodox Mission", "Christ the Good Shepherd",
        "Concord", "135-A Manor Ave SW, Concord, NC 28025",
        [ANTIOCHIAN_ROSTER, "https://orthodoxconcord.com/contact"],
        "https://orthodoxconcord.com/", ["office@orthodoxconcord.com"],
        ["(704) 918-5026"]),
    make_row(
        "us-nc-antiochian-fuquay-varina-saint-raphael", "antiochian-na",
        "Mission", "St. Raphael of Brooklyn Mission",
        "St. Raphael of Brooklyn", "Fuquay-Varina",
        "1990 Stewart St, Fuquay-Varina, NC 27526-8985",
        [ANTIOCHIAN_ROSTER, "https://www.straphaelnc.org/contact-us/"],
        "https://www.straphaelnc.org/",
        ["sirjsg@gmail.com", "straphaelnc@gmail.com"], ["919-793-4473"]),
    make_row(
        "us-nc-antiochian-raleigh-all-saints", "antiochian-na", "Church",
        "All Saints Church", "All Saints", "Raleigh",
        "520 Buck Jones Rd, Raleigh, NC 27606-2202",
        [ANTIOCHIAN_ROSTER, "https://www.allsaintsnc.org/"],
        "https://www.allsaintsnc.org/",
        ["fr.david.winn@allsaintsnc.org", "allsaintsncoffice@gmail.com"],
        ["919-859-1332"]),

    # Russian Orthodox Church Outside of Russia
    make_row(
        "us-nc-rocor-charlotte-reigning-mother-god",
        "ru-eastern-america-rocor", "Church",
        "Church of the Reigning Mother of God", "Reigning Mother of God",
        "Charlotte", "5310 Statesville Rd, Charlotte, NC 28269",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes.html?type=details&id=68",
         "https://rmog.org/"],
        "https://rmog.org/", ["alogunov@msn.com"], ["(251) 406-1814"]),
    make_row(
        "us-nc-rocor-mebane-holy-trinity", "ru-eastern-america-rocor",
        "Church", "Holy Trinity Church", "Holy Trinity", "Mebane",
        "6803 US Route 70, Mebane, NC 27302",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes.html?type=details&id=70",
         "https://holytrinitytriangle.org/contact"],
        "https://holytrinitytriangle.org/",
        ["rector@holytrinitytriangle.org"], ["919-885-0115"]),
    make_row(
        "us-nc-rocor-gastonia-holy-wisdom", "ru-eastern-america-rocor",
        "Church", "Holy Wisdom Western Rite Church", "Holy Wisdom", "Gastonia",
        "3825 Catawba Creek Dr, Gastonia, NC 28056",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes.html?type=details&id=164"],
        emails=["holywisdom2015@gmail.com"], phones=["980-475-0470"]),
    make_row(
        "us-nc-rocor-fletcher-saint-nicholas", "ru-eastern-america-rocor",
        "Church", "St. Nicholas Church", "St. Nicholas", "Fletcher",
        "5 Park Ridge Dr, Fletcher, NC 28732",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes.html?type=details&id=69",
         "https://www.stnicholasoc.org/"],
        "https://www.stnicholasoc.org/", ["fr.steven.rocor@gmail.com"],
        ["(828) 681-8080"]),
    make_row(
        "us-nc-rocor-tobaccoville-saint-thomas", "ru-eastern-america-rocor",
        "Church", "St. Thomas the Apostle Church", "St. Thomas the Apostle",
        "Tobaccoville", "6151 Tobaccoville Rd, Tobaccoville, NC 27050",
        [ROCOR_ROSTER,
         "https://eadiocese.org/parishes.html?type=details&id=124",
         "https://rocorws.com/visit/directions/"],
        "https://www.rocorws.com/",
        ["fr.mark@rocorws.com", "fathermark677@yahoo.com"],
        ["304-888-4576"]),

    # American Carpatho-Russian Orthodox Diocese
    make_row(
        "us-nc-acrod-candler-saint-george", "acrod", "Chapel",
        "St. George Chapel", "St. George", "Candler",
        "10 Daniel Ridge Rd, Candler, NC 28715",
        [ACROD_ROSTER,
         "https://www.acrod.org/directories/parishview?parish=0096"],
        phones=["516-541-3628"]),
    make_row(
        "us-nc-acrod-hendersonville-saint-anthony", "acrod", "Mission",
        "St. Anthony the Great Orthodox Mission", "St. Anthony the Great",
        "Hendersonville", "656 Cherry St, Hendersonville, NC 28792",
        [ACROD_ROSTER,
         "https://www.acrod.org/directories/parishview?parish=0091",
         "https://saintanthonyorthodoxwnc.org/"],
        "https://saintanthonyorthodoxwnc.org/",
        ["fatherphotios@gmail.com"], ["(703) 498-0434"]),
    make_row(
        "us-nc-acrod-murphy-saint-nicholas", "acrod", "Mission",
        "St. Nicholas Mission", "St. Nicholas", "Murphy",
        "23 Hickory St, Murphy, NC 28906",
        [ACROD_ROSTER,
         "https://www.acrod.org/directories/parishview?parish=0086",
         "https://orthodoxchurchmurphy.com/contact-us"],
        "https://orthodoxchurchmurphy.com/",
        ["fr.james.blomeley@gmail.com"],
        ["828-361-1464", "(706) 455-1108"]),

    # Serbian Orthodox Church
    make_row(
        "us-nc-serbian-kernersville-saint-basil-ostrog", "serbian-eastern",
        "Church", "St. Basil of Ostrog Serbian Orthodox Church",
        "St. Basil of Ostrog", "Kernersville",
        "270 Ogden School Rd, Kernersville, NC 27284",
        [SERBIAN_ROSTER,
         "https://www.serborth.org/parishes.html?type=details&id=326"],
        emails=["revkmilan@yahoo.com"], phones=["336-992-1740"]),
    make_row(
        "us-nc-serbian-charlotte-saint-simeon", "serbian-eastern", "Church",
        "St. Simeon the Myrrh-bearing Serbian Orthodox Church",
        "St. Simeon the Myrrh-bearer", "Charlotte",
        "7609 Mallard Creek Rd, Charlotte, NC 28262",
        [SERBIAN_ROSTER,
         "https://www.serborth.org/parishes.html?type=details&id=327"],
        emails=["svesteniknemanja@yahoo.com"], phones=["704-425-3037"]),

    # Ukrainian Orthodox Church of the USA
    make_row(
        "us-nc-uoc-lake-park-annunciation", "uoc-usa", "Parish",
        "Annunciation Parish", "Annunciation", "Lake Park",
        "3708 Faith Church Rd, Lake Park, NC 28079",
        [UOC_ROSTER], phones=["917-717-3680"]),
    make_row(
        "us-nc-uoc-waynesville-holy-resurrection", "uoc-usa", "Mission",
        "Holy Resurrection Mission", "Holy Resurrection", "Waynesville",
        "280 N Haywood St, Suite A, Waynesville, NC 28786",
        [UOC_ROSTER, "https://orthodoxwaynesville.org/contact"],
        "https://orthodoxwaynesville.org/",
        ["holyresurrectionuocusa@gmail.com"], ["828-775-9122"]),

    # Patriarchal Parishes in the USA
    make_row(
        "us-nc-moscow-saint-helena-peter-paul", "mp-parishes-usa", "Church",
        "Sts. Peter and Paul Church", "Sts. Peter and Paul", "St. Helena",
        "2384 Front St, St. Helena, NC 28425",
        [MOSCOW_ROSTER,
         "https://mospatusa.com/parishdirectory.html?type=details&id=38"],
        phones=["910-259-4581"]),

    # GOARCH Vicariate for Slavic Tradition
    make_row(
        "us-nc-slavic-raleigh-saint-xenia", "ep-slavic-vicariate", "Church",
        "Church of St. Xenia of Saint Petersburg",
        "St. Xenia of Saint Petersburg", "Raleigh",
        "3405 N New Hope Rd, Raleigh, NC 27604",
        [SLAVIC_XENIA], emails=["Vasim1994@yahoo.com"],
        phones=["727-858-9794"]),
]


ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}


LIVE_EXPECTATIONS = {
    ASSEMBLY_ROSTER: ["Number of returned parishes: 27/27",
                      "Holy Resurrection Mission"],
    OCA_ROSTER: ["Parishes in North Carolina",
                 "Saint Andrew the First-Called Orthodox Chapel",
                 "Nativity of the Holy Theotokos Church"],
    GOA_ROSTER: ["Number of returned parishes: 13/13",
                 "Holy Cross - Holy Apostles Greek Orthodox Church"],
    ANTIOCHIAN_ROSTER: ["DOMSE Parishes & Missions",
                        "Sts. Peter & Paul Antiochian Orthodox Church"],
    ROCOR_ROSTER: ["Holy Wisdom Western Rite Church",
                   "St. Thomas the Apostle Church"],
    ACROD_ROSTER: ["Number of returned parishes: 3/3", "St George Chapel"],
    SERBIAN_ROSTER: ["Kernersville, NC", "Charlotte, NC"],
    UOC_ROSTER: ["Annunciation Parish", "Holy Resurrection Mission"],
    MOSCOW_ROSTER: ["St. Helena, North Carolina"],
    ROMANIAN_ROSTER: ["Romanian Orthodox Metropolia of the Americas"],
    BULGARIAN_ROSTER: ["Parish Directory"],
    MACEDONIAN_ROSTER: ["American", "Canadian"],
    GEORGIAN_ROSTER: ["Georgian Orthodox Diocese of North America"],
    OCU_ROSTER: ["Parishes"],
    ALBANIAN_ROSTER: ["Parishes"],
    SLAVIC_XENIA: ["Church of St. Xenia of Saint Petersburg",
                   "Vasim1994@yahoo.com"],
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
            ledger.get("state") != "NC" or ledger.get("checked") != CHECKED):
        raise ValueError("North Carolina candidate ledger header is stale")
    expected = dict(EXPECTED_COUNTS)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected:
        raise ValueError("North Carolina ledger count does not match rows")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("North Carolina ledger rank count is stale")
    comparison = ledger.get("assembly_comparison") or {}
    if comparison != {
            "dated_listings": 27,
            "current_matches": 27,
            "held_stale_or_unconfirmed": 0,
            "current_bodies_omitted": 15,
    }:
        raise ValueError("North Carolina Assembly comparison is stale")
    totals = {
        field: sum(entry.get(field, 0) for entry in
                   ledger.get("assembly_by_jurisdiction") or [])
        for field in comparison
    }
    if totals != comparison:
        raise ValueError("North Carolina Assembly jurisdiction totals disagree")
    audits = ledger.get("official_jurisdiction_audit") or []
    audited = {entry.get("parent") for entry in audits}
    required = {
        "oca-south", "oca-romanian", "oca", "ep-new-jersey",
        "antiochian-na", "ru-eastern-america-rocor", "acrod",
        "serbian-eastern", "uoc-usa", "mp-parishes-usa",
        "ep-slavic-vicariate",
        "romanian-americas", "bulgarian-usa", "ge-north-america",
        "mk-america-canada", "ukraine-ocu", "albanian-americas",
        "ep-palestinian-jordanian-vicariate",
    }
    if not required.issubset(audited):
        raise ValueError("North Carolina jurisdiction audit is incomplete")
    current_counts = {
        entry.get("parent"): entry.get("current_count") for entry in audits
    }
    for parent, expected_count in EXPECTED_COUNTS.items():
        if current_counts.get(parent) != expected_count:
            raise ValueError("North Carolina audit count is stale for %s" %
                             parent)
    for entry in audits:
        ledger_sources(entry)
    for entry in ledger.get("candidates") or []:
        ledger_sources(entry)
    for entry in ledger.get("decisions") or []:
        ledger_sources(entry)
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("North Carolina ledger carries forbidden punctuation")
    return ledger


def build():
    """Return contributions grouped under their canonical parent rows."""
    public = json.loads(DIRECTORY_INDEX.read_text(encoding="utf-8"))
    public_rows = public.get("rows") or []
    public_ids = {row.get("id") for row in public_rows}
    missing_parents = set(EXPECTED_COUNTS) - public_ids - EXTERNAL_PARENTS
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
                not re.fullmatch(r"us-nc-[a-z0-9-]+", row_id)):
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
        raise ValueError("North Carolina parent counts do not match audit")
    if dict(ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("North Carolina rank counts do not match audit")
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
        print("North Carolina directory check failed: %s" % exc,
              file=sys.stderr)
        return 1
    result = summary(contributions)
    if args.json:
        print(json.dumps({"summary": result, "contributions": contributions},
                         ensure_ascii=False, indent=2))
    else:
        print(
            "North Carolina directory check passed: %d bodies, %d parents, "
            "%d sites, %d emails, %d phones" % (
                result["worship_bodies"], len(result["parents"]),
                result["with_site"], result["with_email"],
                result["with_phone"])
        )
        print(
            "North Carolina Assembly reconciliation: 27 dated, 27 current, "
            "0 held, 15 current omissions"
        )
        if args.check_live:
            print("North Carolina live checks passed: %d source pages" %
                  live_count)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
