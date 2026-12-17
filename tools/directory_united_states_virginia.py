#!/usr/bin/env python3
"""Validate standalone Virginia Orthodox worship-body directory rows.

Current competent jurisdiction rosters control publication. The Assembly
directory is retained as a secondary comparison and discovery source only.

    python tools/directory_united_states_virginia.py --check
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
    ROOT / "tools" / "directory_candidates" / "united_states_virginia.json"
)
CHECKED = "2026-11-28"
GOARCH_CONTACT_REVIEW_DATE = "2026-12-16"
ASSEMBLY_ROSTER = (
    "https://www.assemblyofbishops.org/directories/parishes?city=&clergy=&"
    "parish=&searchType=parish&state=52"
)

EXPECTED_COUNTS = {
    "oca-south": 7,
    "oca-washington": 4,
    "oca-romanian": 2,
    "oca-bulgarian": 1,
    "ep-new-jersey": 14,
    "antiochian-na": 4,
    "ru-eastern-america-rocor": 9,
    "acrod": 1,
    "uoc-usa": 1,
    "romanian-americas": 2,
    "bulgarian-usa": 1,
}
EXPECTED_TOTAL = 46
EXTERNAL_PARENTS = {"bulgarian-usa"}
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"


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


OCA_ROSTER = "https://www.oca.org/parishes/state/VA"
GOA_ROSTER = (
    "https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&"
    "metropolis=-1&parish=&searchType=parish&state=52"
)
ANTIOCHIAN_ROSTER = "https://www.antiochian.us/parishes"
ROCOR_ROSTER = "https://eadiocese.org/virginia.html"
ACROD_ROSTER = (
    "https://www.acrod.org/directories/search/parishes?parish=&clergy=&"
    "city=&state=VA&deanery=&searchType=parish"
)
UOC_ROSTER = "https://uocofusa.org/directories_parishes"
ROMANIAN_ROSTER = (
    "https://www.mitropolia.us/index.php/en/structure/parish-directory"
)
BULGARIAN_ROSTER = "https://www.bulgariandiocese.org/parishdirectory"

LIVE_EXPECTATIONS = {
    ASSEMBLY_ROSTER: ["Number of returned parishes: 39/39", "St. Peter Greek Orthodox Church"],
    OCA_ROSTER: ["Christ the Saviour Mission Station", "St. Luke Church"],
    GOA_ROSTER: ["Number of returned parishes: 14/14", "St. Demetrios Greek Orthodox Church"],
    ANTIOCHIAN_ROSTER: ["Antiochian Orthodox Christian Archdiocese of North America"],
    ROCOR_ROSTER: ["Holy Innocents", "St. Joseph of Optina"],
    ACROD_ROSTER: ["Number of returned parishes: 1/1", "Nativity of Our Lord Church"],
    UOC_ROSTER: ["VIRGINIA", "St. Nicholas Parish"],
    ROMANIAN_ROSTER: ["Saint Callinicus of Cernica", "Saint Mary Romanian Orthodox Mission"],
    BULGARIAN_ROSTER: ["St. Innocent of Alaska", "Salem, VA"],
    "https://www.serborth.org/parishes?sortby=state": ["138 parishes"],
    "https://mospatusa.com/parishdirectory.html": ["Parish Directory"],
    "https://www.m-p-c.org/?page_id=164": ["American", "Canadian"],
    "https://www.eklesia.us/georgian-orthodox-churches/": ["Georgian Orthodox Diocese of North America"],
}


ROWS = [
    # Orthodox Church in America, Diocese of the South
    make_row(
        "us-va-oca-amhcsm", "oca-south", "Mission Station",
        "Christ the Saviour Mission Station", "Christ the Saviour",
        "Amherst", "134 Chapel Rd, Amherst, VA 24595",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-amhcsm"],
        "https://www.christthesaviourorthodox.org/",
        ["info@ctso.church"], ["434-945-9416"]),
    make_row(
        "us-va-oca-mthsma", "oca-south", "Mission Station",
        "St. Matthew the Apostle and Evangelist Mission Station",
        "St. Matthew the Apostle and Evangelist", "Mathews",
        "15661 John Clayton Memorial Hwy, Mathews, VA 23109-2105",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-mthsma"],
        phones=["804-897-5212"]),
    make_row(
        "us-va-oca-culspp", "oca-south", "Mission",
        "SS. Peter and Paul Mission", "SS. Peter and Paul", "Mitchell",
        "23390 Slaughters Mill Rd, Mitchell, VA 22729-1734",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-culspp"],
        "https://orthodoxculpeper.org/", phones=["804-625-9514"]),
    make_row(
        "us-va-oca-ricsam", "oca-south", "Mission",
        "St. Ambrose of Milan Mission", "St. Ambrose of Milan", "Salem",
        "1772 Apperson Dr, Salem, VA 24153-7206",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-ricsam"],
        "https://www.stambrosechurch.org/", phones=["540-650-3391"]),
    make_row(
        "us-va-oca-ricscc", "oca-south", "Church",
        "St. Cyprian of Carthage Church", "St. Cyprian of Carthage",
        "Midlothian", "2570 Huguenot Springs Rd, Midlothian, VA 23113",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-ricscc"],
        "https://www.stcyprianoca.org/", phones=["804-897-5212"]),
    make_row(
        "us-va-oca-orfdth", "oca-south", "Church",
        "Dormition of the Theotokos Church", "Dormition of the Theotokos",
        "Norfolk", "736 Sheppard Ave, Norfolk, VA 23518-2551",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-orfdth"],
        "https://dormitionnorfolk.org/", phones=["757-339-2067"]),
    make_row(
        "us-va-oca-ashsac", "oca-south", "Church",
        "St. Andrew Church", "St. Andrew", "Ashland",
        "117 Linden St, Ashland, VA 23005",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-so-ashsac"],
        "https://firstcalled.org/", ["priest@firstcalled.org"],
        ["804-798-4198"]),

    # Orthodox Church in America, Archdiocese of Washington
    make_row(
        "us-va-oca-ffxsjt", "oca-washington", "Mission",
        "St. John the Theologian Mission", "St. John the Theologian",
        "Fairfax Station", "5612 Ox Rd, Fairfax Station, VA 22039",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-wa-ffxsjt"],
        "https://www.stjohnfairfax.org/", ["clergy@stjohnfairfax.org"],
        ["914-893-7929"]),
    make_row(
        "us-va-oca-reshtc", "oca-washington", "Church",
        "Holy Trinity Church", "Holy Trinity", "Ashburn",
        "20937 Ashburn Rd, Suite 110, Ashburn, VA 20147",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-wa-reshtc"]),
    make_row(
        "us-va-oca-alxasa", "oca-washington", "Church",
        "All Saints of America Church", "All Saints of America",
        "Alexandria", "3130 Franconia Rd, Alexandria, VA 22310",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-wa-alxasa"],
        "https://orthodoxalexandria.org/", phones=["703-828-5068"]),
    make_row(
        "us-va-oca-mclslc", "oca-washington", "Church",
        "St. Luke Church", "St. Luke", "McLean",
        "6801 Georgetown Pike, McLean, VA 22101",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-wa-mclslc"],
        "https://stlukemclean.org/", phones=["703-893-1759"]),

    # Orthodox Church in America, Romanian Episcopate
    make_row(
        "us-va-oca-mclprm", "oca-romanian", "Church",
        "Protection of the Holy Mother of God Church",
        "Protection of the Holy Mother of God", "Falls Church",
        "7223 Roosevelt Ave, Falls Church, VA 22042-1625",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-ro-mclprm"],
        "https://www.stmaryorthodox.org/", ["contact@stmaryorthodox.org"],
        ["703-280-0770"]),
    make_row(
        "us-va-oca-alxhcc", "oca-romanian", "Church",
        "Holy Cross Church", "Holy Cross", "Alexandria",
        "5150 Leesburg Pike, Alexandria, VA 22302-1030",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-ro-alxhcc"],
        "https://sfantacruce.org/", phones=["412-407-7545"]),

    # Orthodox Church in America, Bulgarian Diocese
    make_row(
        "us-va-oca-wdcsjr", "oca-bulgarian", "Church",
        "St. John of Rila Church", "St. John of Rila", "McLean",
        "6801 Georgetown Pike, McLean, VA 22101",
        [OCA_ROSTER, "https://www.oca.org/parishes/oca-bu-wdcsjr"],
        "https://bgchurchwashingtondc.com/", phones=["703-278-0559"]),

    # Greek Orthodox Archdiocese, Metropolis of New Jersey
    make_row("us-va-goa-dulles-holy-apostles", "ep-new-jersey", "Church",
             "Holy Apostles Greek Orthodox Church", "Holy Apostles", "Dulles",
             "21580 Atlantic Blvd, Building D, Unit 160, Dulles, VA 20166-6856",
             [GOA_ROSTER], "https://www.hagoc.org/", phones=["(703) 421-7515"]),
    make_row("us-va-goa-falls-church-saint-katherine", "ep-new-jersey", "Church",
             "St. Katherine Church", "St. Katherine", "Falls Church",
             "3149 Glen Carlyn Road, Falls Church, VA 22041-2430",
             [GOA_ROSTER], "https://www.saint-katherines.org/", phones=["(703) 671-1515"]),
    make_row("us-va-goa-fredericksburg-nativity", "ep-new-jersey", "Church",
             "Nativity of the Theotokos Church", "Nativity of the Theotokos", "Fredericksburg",
             "12326 Spotswood Furnace Road, Fredericksburg, VA 22407-2207",
             [GOA_ROSTER], "https://www.nativity.va.goarch.org/", phones=["(540) 548-2665"]),
    make_row("us-va-goa-winchester-dormition", "ep-new-jersey", "Church",
             "Dormition of the Virgin Mary Church", "Dormition of the Virgin Mary", "Winchester",
             "1700 Amherst Street, Winchester, VA 22601-2807",
             [GOA_ROSTER], "https://dormition.va.goarch.org/", phones=["(540) 667-1416"]),
    make_row("us-va-goa-charlottesville-transfiguration", "ep-new-jersey", "Church",
             "Holy Transfiguration Greek Orthodox Church", "Holy Transfiguration", "Charlottesville",
             "100 Perry Drive, Charlottesville, VA 22902-4340",
             [GOA_ROSTER], "https://www.transfiguration.va.goarch.org/", phones=["(434) 295-5337"]),
    make_row("us-va-goa-williamsburg-saint-demetrios", "ep-new-jersey", "Church",
             "St. Demetrios Greek Orthodox Church", "St. Demetrios", "Williamsburg",
             "4900 Mooretown Road, Williamsburg, VA 23188",
             [GOA_ROSTER], "https://www.saintdemetriosgoc.org/", phones=["(757) 220-0994"]),
    make_row("us-va-goa-richmond-constantine-helen", "ep-new-jersey", "Cathedral",
             "Sts. Constantine and Helen Cathedral", "Sts. Constantine and Helen", "Richmond",
             "30 Malvern Avenue, Richmond, VA 23221-2658",
             [GOA_ROSTER], "https://www.vagocathedral.org/", phones=["(804) 355-3687"]),
    make_row("us-va-goa-virginia-beach-saint-nicholas", "ep-new-jersey", "Church",
             "St. Nicholas Church", "St. Nicholas", "Virginia Beach",
             "621 First Colonial Road, Virginia Beach, VA 23451-6121",
             [GOA_ROSTER], "https://stnicksgoc.org/", phones=["(757) 422-5600"]),
    make_row("us-va-goa-norfolk-annunciation", "ep-new-jersey", "Cathedral",
             "Annunciation Greek Orthodox Cathedral", "Annunciation", "Norfolk",
             "7220 Granby Street, Norfolk, VA 23505-4002",
             [GOA_ROSTER], "https://www.annunciationva.org/", phones=["(757) 440-0500"]),
    make_row("us-va-goa-newport-news-constantine-helen", "ep-new-jersey", "Church",
             "Sts. Constantine and Helen Church", "Sts. Constantine and Helen", "Newport News",
             "60 Traverse Road, Newport News, VA 23606-3507",
             [GOA_ROSTER], "https://schgochurch.va.goarch.org/", phones=["(757) 596-6151"]),
    make_row("us-va-goa-hopewell-saint-elpis", "ep-new-jersey", "Church",
             "St. Elpis Church", "St. Elpis", "Hopewell",
             "107 Memorial Avenue, Hopewell, VA 23860",
             [GOA_ROSTER], "https://stelpis.va.goarch.org/", phones=["(804) 458-4142"]),
    make_row("us-va-goa-roanoke-holy-trinity", "ep-new-jersey", "Church",
             "Holy Trinity Greek Orthodox Church", "Holy Trinity", "Roanoke",
             "30 Huntington Boulevard Northeast, Roanoke, VA 24012-3605",
             [GOA_ROSTER], "https://www.holytrinityroanoke.com/", phones=["(540) 362-3601"]),
    make_row("us-va-goa-lynchburg-saint-george", "ep-new-jersey", "Church",
             "St. George Greek Orthodox Church", "St. George", "Lynchburg",
             "1724 Langhorne Road, Lynchburg, VA 24503-3120",
             [GOA_ROSTER], phones=["(434) 384-7585"]),
    make_row("us-va-goa-danville-saint-peter", "ep-new-jersey", "Church",
             "St. Peter Greek Orthodox Church", "St. Peter", "Danville",
             "116 Jefferson Avenue, Danville, VA 24541",
             [GOA_ROSTER], "https://www.stpeter.va.goarch.org/", phones=["(434) 793-5382"]),

    # Antiochian Orthodox Christian Archdiocese
    make_row("us-va-antiochian-bealeton-saint-patrick", "antiochian-na", "Church",
             "St. Patrick Orthodox Church", "St. Patrick", "Bealeton",
             "6580 Balls Mill Road, Bealeton, VA 22712",
             [ANTIOCHIAN_ROSTER], "https://www.stpatrickorthodox.org/",
             ["frpatrick@stpatrickorthodox.org"], ["(703) 819-0093"]),
    make_row("us-va-antiochian-centreville-saint-raphael", "antiochian-na", "Church",
             "St. Raphael of Brooklyn Church", "St. Raphael of Brooklyn", "Centreville",
             "14401 Compton Village Dr, Centreville, VA 20121-2473",
             [ANTIOCHIAN_ROSTER], "https://straphaelva.org/",
             ["pastortlp@aol.com"], ["(703) 303-3047"]),
    make_row("us-va-antiochian-hampton-saint-basil", "antiochian-na", "Church",
             "St. Basil the Great Church", "St. Basil the Great", "Hampton",
             "1520 Todds Ln, Hampton, VA 23666-2947",
             [ANTIOCHIAN_ROSTER], emails=["jamespurdie3@gmail.com"], phones=["(757) 223-4159"]),
    make_row("us-va-antiochian-lynchburg-holy-trinity", "antiochian-na", "Church",
             "Holy Trinity Orthodox Church", "Holy Trinity", "Lynchburg",
             "521 Oakley Ave, Lynchburg, VA 24501",
             [ANTIOCHIAN_ROSTER], emails=["ferrarhouse@comcast.net"], phones=["(434) 213-2520"]),

    # Russian Orthodox Church Outside of Russia, Eastern American Diocese
    make_row("us-va-rocor-bristow-holy-innocents-nina", "ru-eastern-america-rocor", "Church",
             "Holy Innocents and St. Nina Church", "Holy Innocents and St. Nina", "Bristow",
             "9110 Devlin Road, Suite 120, Bristow, VA 20136",
             [ROCOR_ROSTER, "https://eadiocese.org/parishes.html?type=details&id=127"],
             emails=["opriest@gmail.com"], phones=["(703) 629-0414"]),
    make_row("us-va-rocor-spotsylvania-saint-demetrios", "ru-eastern-america-rocor", "Monastery",
             "St. Demetrios of Thessaloniki Monastery", "St. Demetrios of Thessaloniki", "Spotsylvania",
             "10636 Catharpin Road, Spotsylvania, VA 22551",
             [ROCOR_ROSTER, "https://eadiocese.org/parishes.html?type=details&id=140"],
             "https://virginiamonks.org/", ["saintdemetrios1@gmail.com"], ["214-991-0876"], kind="monastery"),
    make_row("us-va-rocor-stafford-holy-assumption", "ru-eastern-america-rocor", "Church",
             "Holy Assumption Church", "Holy Assumption", "Stafford",
             "39 Red Hill Drive, Stafford, VA 22556",
             [ROCOR_ROSTER, "https://eadiocese.org/parishes.html?type=details&id=144"],
             "https://dormitionchurch.homestead.com/", ["trepatschkoj@aol.com"], ["540-670-0018"]),
    make_row("us-va-rocor-ruther-glen-saint-tikhon", "ru-eastern-america-rocor", "Church",
             "St. Tikhon Church", "St. Tikhon", "Ruther Glen",
             "26255 Jefferson Davis Highway, Ruther Glen, VA 22546",
             [ROCOR_ROSTER, "https://eadiocese.org/parishes.html?type=details&id=166"],
             "https://www.orthodoxrva.org/", ["revfrjoncook@gmail.com"], ["804-293-0155"]),
    make_row("us-va-rocor-louisa-saint-anna", "ru-eastern-america-rocor", "Mission",
             "St. Anna Mission", "St. Anna", "Louisa",
             "4642 E Old Mountain Road, Louisa, VA 23093",
             [ROCOR_ROSTER, "https://eadiocese.org/parishes.html?type=details&id=174"],
             "https://www.saintannasorthodoxchurchlouisa.com/", ["fr.aidan@startmail.com"], ["540-840-1578"]),
    make_row("us-va-rocor-mount-crawford-holy-myrrhbearers", "ru-eastern-america-rocor", "Church",
             "Holy Myrrhbearers Church", "Holy Myrrhbearers", "Mount Crawford",
             "5004 Cross Keys Road, Mount Crawford, VA 22841",
             [ROCOR_ROSTER, "https://eadiocese.org/parishes.html?type=details&id=51"],
             "https://holymyrrh.org/", phones=["(540) 908-2094"]),
    make_row("us-va-rocor-natural-bridge-inexhaustible-cup", "ru-eastern-america-rocor", "Chapel",
             "Chapel of the Mother of God Inexhaustible Cup", "Mother of God Inexhaustible Cup", "Natural Bridge Station",
             "1950 Forest Oaks Road, Natural Bridge Station, VA 24579",
             [ROCOR_ROSTER, "https://eadiocese.org/parishes.html?type=details&id=52"],
             emails=["orthodoxpsychotherapy@gmail.com"], phones=["(540) 676-7484"]),
    make_row("us-va-rocor-stafford-saint-herman", "ru-eastern-america-rocor", "Church",
             "St. Herman of Alaska Church", "St. Herman of Alaska", "Stafford",
             "60 Clifton Chapel Lane, Stafford, VA 22555",
             [ROCOR_ROSTER, "https://eadiocese.org/parishes.html?type=details&id=53"],
             "https://sthermanorthodox.org/", ["metjonah@gmail.com"], ["(214) 991-0876"]),
    make_row("us-va-rocor-norfolk-saint-joseph-optina", "ru-eastern-america-rocor", "Church",
             "St. Joseph of Optina Church", "St. Joseph of Optina", "Norfolk",
             "7220 Granby Street, Norfolk, VA 23505",
             [ROCOR_ROSTER, "https://eadiocese.org/parishes.html?type=details&id=54"],
             "https://russianchurchvb.org/", ["info@russianchurchvb.org"], ["(757) 390-2426"]),

    # Other current canonical jurisdiction rosters
    make_row("us-va-acrod-0055", "acrod", "Church",
             "Nativity of Our Lord Church", "Nativity of Our Lord", "Manassas",
             "8911 Weems Road, Manassas, VA 20110",
             [ACROD_ROSTER, "https://www.acrod.org/directories/parishview?parish=0055"],
             "https://nativityorthodoxchurch.com/", ["nativityorthodoxchurch@gmail.com"], ["(703) 335-8752"]),
    make_row("us-va-uoc-greenwood-saint-nicholas", "uoc-usa", "Parish",
             "St. Nicholas Parish", "St. Nicholas", "Greenwood",
             "7581 Rockfish Gap Turnpike, Greenwood, VA 22943",
             [UOC_ROSTER], "https://stnicholasorthodoxchurch.com/", phones=["434-973-2500"]),
    make_row("us-va-romanian-fredericksburg-saint-callinicus", "romanian-americas", "Mission",
             "Saint Callinicus of Cernica Romanian Orthodox Mission", "Saint Callinicus of Cernica", "Fredericksburg",
             "12326 Spotswood Furnace Rd, Fredericksburg, VA 22407",
             [ROMANIAN_ROSTER, "https://www.mitropolia.us/index.php/en/structure/parish-directory/339-st-callinicus-of-cernica-romanian-orthodox-mission-frederisburg-va"],
             "https://www.sfantulcalinic.org/", phones=["540-426-9232"]),
    make_row("us-va-romanian-norfolk-saint-mary", "romanian-americas", "Mission",
             "Saint Mary Romanian Orthodox Mission", "Saint Mary", "Norfolk",
             "1821 Lafayette Blvd, Norfolk, VA 23509",
             [ROMANIAN_ROSTER, "https://www.mitropolia.us/index.php/en/structure/parish-directory/329-nativity-of-the-mother-of-god-romanian-orthodox-mission-norfolk-va"],
             phones=["585-924-8737"]),
    make_row("us-va-bulgarian-salem-saint-innocent", "bulgarian-usa", "Mission",
             "St. Innocent of Alaska Bulgarian Eastern Orthodox Church", "St. Innocent of Alaska", "Salem",
             "747 Thompson Memorial Dr, Salem, VA 24153",
             [BULGARIAN_ROSTER, "https://www.bulgariandiocese.org/parishdirectory.html?type=details&id=2"],
             "https://stinnocent.com/", ["FrMichael@StInnocent.com"], ["540-389-6226"]),
]



GOARCH_PARISH_REVIEW = {'us-va-goa-dulles-holy-apostles': {'sources': ['https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&metropolis=-1&parish=&searchType=parish&state=52',
                                                'https://nj.goarch.org/parish',
                                                'https://www.hagoc.org/'],
                                    'contact_sources': ['https://www.hagoc.org/',
                                                        'https://nj.goarch.org/parish'],
                                    'contact_checked': '2026-12-16',
                                    'emails': ['info@hagoc.org'],
                                    'seat': 'Chantilly',
                                    'address': ['25350 Poland Road', 'Chantilly, VA 20152']},
 'us-va-goa-falls-church-saint-katherine': {'sources': ['https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&metropolis=-1&parish=&searchType=parish&state=52',
                                                        'https://nj.goarch.org/parish',
                                                        'https://www.saint-katherines.org/connect/contact_us'],
                                            'contact_sources': ['https://www.saint-katherines.org/connect/contact_us',
                                                                'https://nj.goarch.org/parish'],
                                            'contact_checked': '2026-12-16',
                                            'emails': ['frzissis@stkchurch.com',
                                                       'frmichael@stkchurch.com',
                                                       'stsangali@stkchurch.com']},
 'us-va-goa-fredericksburg-nativity': {'sources': ['https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&metropolis=-1&parish=&searchType=parish&state=52',
                                                   'https://nj.goarch.org/parish',
                                                   'https://www.nativity.va.goarch.org/ntgoc-hall-rental'],
                                       'contact_sources': ['https://www.nativity.va.goarch.org/ntgoc-hall-rental',
                                                           'https://nj.goarch.org/parish'],
                                       'contact_checked': '2026-12-16',
                                       'emails': ['office@ntgoc.org']},
 'us-va-goa-winchester-dormition': {'sources': ['https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&metropolis=-1&parish=&searchType=parish&state=52',
                                                'https://nj.goarch.org/parish',
                                                'https://dormition.va.goarch.org/contact-us'],
                                    'contact_sources': ['https://dormition.va.goarch.org/contact-us',
                                                        'https://nj.goarch.org/parish'],
                                    'contact_checked': '2026-12-16',
                                    'emails': ['office.dormition@dormitionatwinchesterva.com']},
 'us-va-goa-charlottesville-transfiguration': {'sources': ['https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&metropolis=-1&parish=&searchType=parish&state=52',
                                                           'https://nj.goarch.org/parish',
                                                           'https://www.transfiguration.va.goarch.org/contact-us'],
                                               'contact_sources': ['https://www.transfiguration.va.goarch.org/contact-us',
                                                                   'https://nj.goarch.org/parish'],
                                               'contact_checked': '2026-12-16',
                                               'emails': ['frsavvas@transfiguration.va.goarch.org']},
 'us-va-goa-williamsburg-saint-demetrios': {'sources': ['https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&metropolis=-1&parish=&searchType=parish&state=52',
                                                        'https://nj.goarch.org/parish',
                                                        'https://www.saintdemetriosgoc.org/about-us/contact-us'],
                                            'contact_sources': ['https://www.saintdemetriosgoc.org/about-us/contact-us',
                                                                'https://www.saintdemetriosgoc.org/whc/whc-contact',
                                                                'https://nj.goarch.org/parish'],
                                            'contact_checked': '2026-12-16',
                                            'emails': ['churchoffice@saintdemetriosgoc.org',
                                                       'frmilt@saintdemetriosgoc.org']},
 'us-va-goa-richmond-constantine-helen': {'sources': ['https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&metropolis=-1&parish=&searchType=parish&state=52',
                                                      'https://nj.goarch.org/parish',
                                                      'https://www.vagocathedral.org/our-parish/contact'],
                                          'contact_sources': ['https://www.vagocathedral.org/our-parish/contact',
                                                              'https://nj.goarch.org/parish'],
                                          'contact_checked': '2026-12-16',
                                          'emails': ['office@vagocathedral.org',
                                                     'secretary@vagocathedral.org']},
 'us-va-goa-virginia-beach-saint-nicholas': {'sources': ['https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&metropolis=-1&parish=&searchType=parish&state=52',
                                                         'https://nj.goarch.org/parish',
                                                         'https://stnicksgoc.org/contactinformation'],
                                             'contact_sources': ['https://stnicksgoc.org/contactinformation',
                                                                 'https://nj.goarch.org/parish'],
                                             'contact_checked': '2026-12-16',
                                             'emails': ['secretary@stnicksgoc.org']},
 'us-va-goa-norfolk-annunciation': {'sources': ['https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&metropolis=-1&parish=&searchType=parish&state=52',
                                                'https://nj.goarch.org/parish',
                                                'https://www.annunciationva.org/new-page-1'],
                                    'contact_sources': ['https://www.annunciationva.org/new-page-1',
                                                        'https://ec-patr.org/entities/iera-mitropoli-neas-ierseis/',
                                                        'https://nj.goarch.org/parish'],
                                    'contact_checked': '2026-12-16',
                                    'emails': ['officeadmin@annunciationva.org']},
 'us-va-goa-newport-news-constantine-helen': {'sources': ['https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&metropolis=-1&parish=&searchType=parish&state=52',
                                                          'https://nj.goarch.org/parish',
                                                          'https://www.schgochurch.va.goarch.org/contact/'],
                                              'contact_sources': ['https://www.schgochurch.va.goarch.org/contact/',
                                                                  'https://ec-patr.org/entities/iera-mitropoli-neas-ierseis/',
                                                                  'https://nj.goarch.org/parish'],
                                              'contact_checked': '2026-12-16',
                                              'emails': ['office@schgochurch.va.goarch.org']},
 'us-va-goa-hopewell-saint-elpis': {'sources': ['https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&metropolis=-1&parish=&searchType=parish&state=52',
                                                'https://nj.goarch.org/parish',
                                                'https://stelpis.va.goarch.org/info/'],
                                    'contact_sources': ['https://stelpis.va.goarch.org/info/',
                                                        'https://nj.goarch.org/parish'],
                                    'contact_checked': '2026-12-16',
                                    'emails': ['St.ElpisGOC@gmail.com']},
 'us-va-goa-roanoke-holy-trinity': {'sources': ['https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&metropolis=-1&parish=&searchType=parish&state=52',
                                                'https://nj.goarch.org/parish',
                                                'https://www.holytrinityroanoke.com/contact-us/'],
                                    'contact_sources': ['https://www.holytrinityroanoke.com/contact-us/',
                                                        'https://nj.goarch.org/parish'],
                                    'contact_checked': '2026-12-16',
                                    'emails': ['parishadmin@holytrinityroanoke.com']},
 'us-va-goa-lynchburg-saint-george': {'sources': ['https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&metropolis=-1&parish=&searchType=parish&state=52',
                                                  'https://nj.goarch.org/parish',
                                                  'https://www.orthodoxlynchburg.org/'],
                                      'contact_sources': ['https://www.orthodoxlynchburg.org/',
                                                          'https://ec-patr.org/entities/iera-mitropoli-neas-ierseis/',
                                                          'https://nj.goarch.org/parish'],
                                      'contact_checked': '2026-12-16',
                                      'emails': ['stgeorgelyn@mail.goarch.org'],
                                      'site': 'https://www.orthodoxlynchburg.org/'},
 'us-va-goa-danville-saint-peter': {'sources': ['https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&metropolis=-1&parish=&searchType=parish&state=52',
                                                'https://nj.goarch.org/parish',
                                                'https://www.stpeter.va.goarch.org/contact-us'],
                                    'contact_sources': ['https://www.stpeter.va.goarch.org/contact-us',
                                                        'https://nj.goarch.org/parish'],
                                    'contact_checked': '2026-12-16',
                                    'emails': ['saintpetersorthodox@gmail.com'],
                                    'phones': ['(434) 421-1105']}}
for _row in ROWS:
    _row.update(GOARCH_PARISH_REVIEW.get(_row["id"], {}))


ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}


def clean(source):
    """Validate and copy one publication row."""
    row = {key: value for key, value in source.items()
           if value not in (None, "", [])}
    sources = list(row.get("sources") or [])
    if not sources or len(sources) > 3:
        raise ValueError("%s must cite one to three sources" % row.get("id"))
    if not all(url.startswith("https://") for url in sources):
        raise ValueError("%s carries a non-HTTPS source" % row.get("id"))
    row["cite"] = list(sources)
    if row.get("site") and not row["site"].startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % row.get("id"))
    emails = row.get("emails") or []
    phones = row.get("phones") or []
    if len({value.lower() for value in emails}) != len(emails):
        raise ValueError("%s carries duplicate emails" % row.get("id"))
    if any("@" not in value or value != value.strip() for value in emails):
        raise ValueError("%s carries an invalid email" % row.get("id"))
    if len(set(phones)) != len(phones) or any(not value.strip() for value in phones):
        raise ValueError("%s carries an invalid phone" % row.get("id"))
    if emails or phones:
        contact_sources = row.get("contact_sources") or []
        if not contact_sources or len(contact_sources) > 3:
            raise ValueError("%s lacks bounded contact sources" % row.get("id"))
        if row.get("contact_checked") not in {CHECKED, GOARCH_CONTACT_REVIEW_DATE}:
            raise ValueError("%s has an undated contact" % row.get("id"))
    if any(field in row for field in ("clergy", "bishop", "rector", "pastor")):
        raise ValueError("%s carries current personnel" % row.get("id"))
    text = json.dumps(row, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("%s carries forbidden punctuation" % row.get("id"))
    return row


def check_ledger():
    """Validate the Virginia discovery and exclusion record."""
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("country") != "US" or
            ledger.get("state") != "VA" or ledger.get("checked") != CHECKED):
        raise ValueError("Virginia candidate ledger header is stale")
    summary = dict(EXPECTED_COUNTS)
    summary["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != summary:
        raise ValueError("Virginia ledger count does not match source rows")
    if ledger.get("assembly_comparison") != {
            "dated_listings": 39,
            "current_matches": 36,
            "held_stale_or_unconfirmed": 3,
            "current_bodies_omitted": 10,
    }:
        raise ValueError("Virginia Assembly comparison is stale")
    candidates = ledger.get("candidates") or []
    ids = [row.get("candidate_id") for row in candidates]
    required = {
        "us-va-assembly-oca-charlottesville-saint-herman",
        "us-va-assembly-bulgarian-palmyra-saint-maximos",
        "us-va-assembly-rocor-bristol-saint-tikhon",
    }
    if len(ids) != len(set(ids)) or not required.issubset(set(ids)):
        raise ValueError("Virginia candidate ledger is incomplete")
    for candidate in candidates:
        sources = candidate.get("sources") or []
        if not sources or len(sources) > 3:
            raise ValueError("candidate %s has invalid sources" %
                             candidate.get("candidate_id"))
        if not all(url.startswith("https://") for url in sources):
            raise ValueError("candidate %s carries a non-HTTPS source" %
                             candidate.get("candidate_id"))
    audits = ledger.get("official_jurisdiction_audit") or []
    audited = {entry.get("parent") for entry in audits if entry.get("parent")}
    if not set(EXPECTED_COUNTS).issubset(audited):
        raise ValueError("Virginia jurisdiction audit is incomplete")
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("Virginia ledger carries forbidden punctuation")
    return ledger


def build(include_external=False):
    """Return Virginia rows grouped by their canonical public parent."""
    public = json.loads(DIRECTORY_INDEX.read_text(encoding="utf-8"))
    public_ids = {row.get("id") for row in public.get("rows", [])}
    missing = set(EXPECTED_COUNTS) - public_ids
    if missing:
        raise ValueError("unknown parent ids: %s" % ", ".join(sorted(missing)))
    counts = Counter(row["parent"] for row in ROWS)
    if dict(counts) != EXPECTED_COUNTS:
        raise ValueError("Virginia parent counts do not match assertions")
    if len(ROWS) != EXPECTED_TOTAL:
        raise ValueError("Virginia row total does not match assertion")
    contributions = {}
    seen = set()
    for source in ROWS:
        if source["parent"] in EXTERNAL_PARENTS and not include_external:
            continue
        row = clean(source)
        row_id = row.get("id")
        if (not row_id or row_id in seen or row_id in public_ids or
                not row_id.startswith("us-va-")):
            raise ValueError("duplicate or invalid id: %s" % row_id)
        seen.add(row_id)
        for field in ("parent", "rank", "name", "local", "dedication",
                      "seat", "address", "country", "kind"):
            if not row.get(field):
                raise ValueError("%s lacks %s" % (row_id, field))
        contribution = contributions.setdefault(
            row["parent"], {
                "v": 1,
                "parent": row["parent"],
                "country": "US",
                "rows": [],
            })
        contribution["rows"].append(row)
    check_ledger()
    return contributions


def build_all():
    """Return every Virginia row, including globally owned parent branches."""
    return build(include_external=True)


def summary(contributions):
    rows = [row for payload in contributions.values() for row in payload["rows"]]
    return {
        "worship_bodies": len(rows),
        "parents": dict(sorted(Counter(row["parent"] for row in rows).items())),
        "with_site": sum(bool(row.get("site")) for row in rows),
        "with_email": sum(bool(row.get("emails")) for row in rows),
        "with_phone": sum(bool(row.get("phones")) for row in rows),
        "with_any_contact": sum(bool(row.get("emails") or row.get("phones")) for row in rows),
    }


def check_live():
    """Confirm that the official roster pages still answer with key markers."""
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
        contributions = build_all()
        live_count = check_live() if args.check_live else 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("Virginia directory check failed: %s" % exc, file=sys.stderr)
        return 1
    result = summary(contributions)
    if args.json:
        print(json.dumps({"summary": result, "contributions": contributions},
                         ensure_ascii=False, indent=2))
    else:
        print("Virginia directory check passed: %d bodies, %d parents, %d sites, %d emails, %d phones" % (
            result["worship_bodies"], len(result["parents"]),
            result["with_site"], result["with_email"], result["with_phone"]))
        if args.check_live:
            print("Virginia live roster checks passed: %d official pages" % live_count)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
