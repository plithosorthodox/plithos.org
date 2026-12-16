#!/usr/bin/env python3
"""Validated current canonical Eastern Orthodox bodies on the Arabian Peninsula.

Current competent Church sources control publication. Shared worship buildings
are not duplicated as buildings, but a separately constituted canonical parish
or church community remains a distinct body under its own ecclesiastical
parent. Historical, proposed, unclear, and non-Chalcedonian leads remain in the
companion audit ledger.

    python tools/directory_arabian_peninsula.py --check
    python tools/directory_arabian_peninsula.py --dump
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


CHECKED = "2026-11-28"
REVIEWED = "2026-12-16"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "tools" / "directory_candidates" / "arabian_peninsula.json"

ANTIOCH_GUIDE = (
    "https://antiochpatriarchate.org/wp-content/uploads/2026/10/"
    "Dalil-2025.pdf"
)
ANTIOCH_TERRITORY = "https://antiochpatriarchate.org/en/page/637/"
PROPHET_ELIJAH_2021 = (
    "https://antiochpatriarchate.org/en/patriarchate-news-en/"
    "patriarch-john-x-receives-a-delegation-from-the-department-of-community-"
    "development-in-abu-dhabi-abu-dhabi-november-29-2021/"
)

SHARJAH_HOME = "https://prav-church.ae/"
SHARJAH_CONTACT = "https://prav-church.ae/contacts/"
SHARJAH_CANONICAL = "https://old.mospat.ru/archive/2005/12/28999/"
ABU_DHABI_KAZAN = "https://mospat.ru/en/news/94087/"

GULF_OMAN = "https://gocarch.info/oman/"
GULF_KUWAIT = "https://gocarch.info/kuwait/"
GULF_CONTACT = "https://gocarch.info/contact/"
OMAN_CONSECRATION = (
    "https://gocarch.info/news/"
    "%D8%B9%D9%8F%D9%85%D8%A7%D9%86-"
    "%D8%AA%D9%83%D8%B1%D9%8A%D8%B3-"
    "%D9%83%D9%86%D9%8A%D8%B3%D8%A9-"
    "%D8%A7%D9%84%D9%82%D8%AF%D9%8A%D8%B3-"
    "%D8%A7%D9%84%D8%AD%D8%A7%D8%B1%D8%AB-"
    "%D8%A8%D9%86-%D9%83%D8%B9%D8%A8/"
)

ROMANIAN_EXTERNAL = (
    "https://patriarhia.ro/organizarea-bisericii-ortodoxe-romane/"
    "reprezentante-si-comunitati-externe/"
)
ROMANIAN_CURRENT = (
    "https://basilica.ro/prima-sfanta-liturghie-arhiereasca-la-parohia-din-dubai/"
)
BULGARIAN_ESTABLISHMENT = (
    "https://bg-patriarshia.bg/news/"
    "istorichesko-bogosluzhenie-na-dvama-balgarski-mitropoliti-za"
)
BULGARIAN_CURRENT = (
    "https://bg-patriarshia.bg/news/"
    "sreshta-na-mitropolit-antoniy-s-predstaviteli-na-bptso-sveti"
)
SERBIAN_CURRENT = (
    "https://spc.rs/sr/news/patrijarh/17851."
    "patrijarh-porfirije-na-malu-gospojinu-sluzio-svetu-liturgiju-u-"
    "sabornoj-crkvi-u-beogradu.html"
)
SERBIAN_WORSHIP = (
    "https://spc.rs/sr/news/iz-zivota-crkve/10526."
    "praznik-rozdestva-gospodnjeg-u-dubaiju.html"
)


def body(row_id, parent, country, name, local, seat, rank, sources,
         address=None, site=None, emails=None, phones=None, kind="parish"):
    row = {
        "id": row_id,
        "parent": parent,
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "country": country,
        "seat": seat,
        "sources": sources,
        "checked": CHECKED,
    }
    if address:
        row["address"] = address
    if site:
        row["site"] = site
    if emails:
        row["emails"] = emails
    if phones:
        row["phones"] = phones
    if emails or phones:
        row["contact_sources"] = sources
        row["contact_checked"] = CHECKED
    return row


ANNUNCIATION_ADDRESS = [
    "Greek Orthodox Church of the Annunciation",
    "Jabal Ali 1, Dubai, United Arab Emirates",
]

ROWS = {
    "antioch": [
        body(
            "ae-an-vicariate", "antioch", "AE",
            "Patriarchal Vicariate of the United Arab Emirates",
            "معتمدية دولة الإمارات العربية المتحدة", "Abu Dhabi",
            "Patriarchal Vicariate",
            [ANTIOCH_GUIDE, ANTIOCH_TERRITORY],
            ["P.O. Box 262, Abu Dhabi, United Arab Emirates"],
            emails=["orthodoxad@gmail.com"], kind="diocese",
        ),
        body(
            "ae-an-dubai-annunciation", "ae-an-vicariate", "AE",
            "Greek Orthodox Church of the Annunciation in Dubai",
            "كنيسة سيدة البشارة للروم الأرثوذكس", "Dubai", "Church",
            [ANTIOCH_GUIDE], ANNUNCIATION_ADDRESS,
        ),
        body(
            "ae-an-abu-dhabi-saint-nicholas", "ae-an-vicariate", "AE",
            "Saint Nicholas Greek Orthodox Church in Abu Dhabi",
            "كنيسة القديس نيقولاوس للروم الأرثوذكس", "Abu Dhabi", "Church",
            [ANTIOCH_GUIDE],
            ["P.O. Box 262, Abu Dhabi, United Arab Emirates"],
            phones=["+971 2 446 4578"],
        ),
        body(
            "ae-an-sharjah-apostle-philip", "ae-an-vicariate", "AE",
            "Church of the Holy Apostle Philip in Sharjah",
            "Храм святого апостола Филиппа", "Sharjah", "Church",
            [SHARJAH_HOME, SHARJAH_CONTACT, SHARJAH_CANONICAL],
            ["Street 26, Al Yarmook Area, Sharjah, United Arab Emirates"],
            site=SHARJAH_HOME,
            phones=[
                "+971 50 787 0612",
                "+971 50 942 4087",
                "+971 50 955 6025",
            ],
        ),
        body(
            "ae-an-abu-dhabi-kazan-icon", "ae-an-vicariate", "AE",
            "Kazan Icon of the Mother of God Russian Orthodox Parish in Abu Dhabi",
            "Русский православный приход в честь Казанской иконы Божией Матери",
            "Abu Dhabi", "Parish", [ABU_DHABI_KAZAN],
        ),
        body(
            "bh-an-vicariate", "antioch", "BH",
            "Patriarchal Vicariate of the Kingdom of Bahrain",
            "معتمدية مملكة البحرين", "Abu Sayba", "Patriarchal Vicariate",
            [ANTIOCH_GUIDE, ANTIOCH_TERRITORY],
            ["P.O. Box 10465", "Abu Sayba, Block 471, Road 73, Gate 35, No. 57",
             "Kingdom of Bahrain"],
            emails=["orthodox@batelco.com.bh"],
            phones=["+973 1781 1464", "+973 3998 1464"], kind="diocese",
        ),
        body(
            "bh-an-abu-sayba-saint-george", "bh-an-vicariate", "BH",
            "Saint George Greek Orthodox Church in Bahrain",
            "كنيسة القديس جاورجيوس للروم الأرثوذكس في البحرين",
            "Abu Sayba", "Church", [ANTIOCH_GUIDE],
            ["P.O. Box 10465", "Abu Sayba, Block 471, Road 73, Gate 35, No. 57",
             "Kingdom of Bahrain"],
            emails=["orthodox@batelco.com.bh"],
            phones=["+973 1781 1464", "+973 3998 1464"],
        ),
    ],
    "an-baghdad": [
        body(
            "kw-an-salwa-annunciation", "an-baghdad", "KW",
            "Annunciation Greek Orthodox Parish in Kuwait",
            "رعية البشارة للروم الأرثوذكس في الكويت", "Salwa", "Parish",
            [GULF_KUWAIT, GULF_CONTACT, ANTIOCH_GUIDE],
            ["Block 10, Mohammad Wasmi Al-Wasmi Street, Building 53",
             "Salwa, Kuwait"], phones=["+965 2561 7367"],
        ),
        body(
            "om-an-muscat-saint-arethas", "an-baghdad", "OM",
            "Saint Arethas ibn Kaab of Najran Greek Orthodox Church in Muscat",
            "كنيسة القديس الحارث بن كعب النجراني", "Muscat", "Church",
            [GULF_OMAN, OMAN_CONSECRATION, GULF_CONTACT],
            ["Ghala, Muscat, Oman"], phones=["+968 9931 5698"],
        ),
    ],
    "bg-western-central-europe": [
        body(
            "ae-bg-dubai-saint-john-rila-community",
            "bg-western-central-europe", "AE",
            "Saint John of Rila Bulgarian Orthodox Church Community in the United Arab Emirates",
            'Българска православна църковна община "Свети Йоан Рилски Чудотворец" в ОАЕ',
            "Dubai", "Church Community",
            [BULGARIAN_ESTABLISHMENT, BULGARIAN_CURRENT],
            ANNUNCIATION_ADDRESS,
        ),
    ],
    "romania": [
        body(
            "ae-ro-dubai-community", "romania", "AE",
            "Romanian Orthodox Parish in Dubai",
            "Parohia Ortodoxă Română din Dubai", "Dubai", "Parish",
            [ROMANIAN_EXTERNAL, ROMANIAN_CURRENT], ANNUNCIATION_ADDRESS,
            site="https://www.bisericadubai.org/",
            emails=["bisericadubai@gmail.com"],
            phones=["+971 50 160 9409"],
        ),
    ],
    "serbia": [
        body(
            "ae-sr-dubai-community", "serbia", "AE",
            "Serbian Orthodox Community in the United Arab Emirates",
            "Српска православна заједница у Уједињеним Арапским Емиратима",
            "Dubai", "Worship Community",
            [SERBIAN_CURRENT, SERBIAN_WORSHIP], ANNUNCIATION_ADDRESS,
        ),
    ],
}

CONTACT_REVIEW = {'bh-an-abu-sayba-saint-george': {'site': 'https://sites.google.com/view/greek-orthodox-church-bahrain/Main/Contacts',
                                  'emails': ['orthodox.bahrain@gmail.com',
                                             'orthodox@batelco.com.bh'],
                                  'phones': ['+97317811464', '+97339981464'],
                                  'address': ['Abu Sayba, Block 471, Road 73, Gate 35, No. 57',
                                              'Kingdom of Bahrain'],
                                  'contact_sources': ['https://sites.google.com/view/greek-orthodox-church-bahrain/Main/Contacts',
                                                      'https://antiochpatriarchate.org/wp-content/uploads/2026/10/Dalil-2025.pdf'],
                                  'contact_checked': '2026-12-16',
                                  'sources': ['https://sites.google.com/view/greek-orthodox-church-bahrain/Main/Contacts',
                                              'https://antiochpatriarchate.org/wp-content/uploads/2026/10/Dalil-2025.pdf',
                                              'https://gocbh.org/'],
                                  'checked': '2026-12-16',
                                  'address_source': 'https://antiochpatriarchate.org/wp-content/uploads/2026/10/Dalil-2025.pdf'},
 'ae-an-abu-dhabi-saint-nicholas': {'address': ["St Andrew's Church Centre, 22 Al Barq Street",
                                                'Al Mushrif, Abu Dhabi, United Arab Emirates'],
                                    'sources': ['https://antiochpatriarchate.org/wp-content/uploads/2026/10/Dalil-2025.pdf',
                                                'https://www.antiochpatriarchate.org/ar/page/472/',
                                                'https://standrewauh.org/contact.html'],
                                    'checked': '2026-12-16',
                                    'address_source': 'https://standrewauh.org/contact.html'},
 'ae-an-dubai-annunciation': {'address': ['Al Muntazah Church Complex, Jebel Ali Village',
                                          'Dubai, United Arab Emirates'],
                              'sources': ['https://antiochpatriarchate.org/wp-content/uploads/2026/10/Dalil-2025.pdf',
                                          'https://www.thenationalnews.com/news/uae/2026/04/11/major-christian-church-in-dubai-reopens-for-limited-services/',
                                          'https://romanialangatine.com/institutii-publice/biserici/biserica-parohia-ortodoxa-romana-nasterea-maicii--dubai-2617'],
                              'checked': '2026-12-16',
                              'address_source': 'https://www.thenationalnews.com/news/uae/2026/04/11/major-christian-church-in-dubai-reopens-for-limited-services/'},
 'ae-an-abu-dhabi-kazan-icon': {'address': ["Saint Nicholas Greek Orthodox Church, St Andrew's "
                                            'Church Centre',
                                            '22 Al Barq Street, Al Mushrif, Abu Dhabi, United '
                                            'Arab Emirates'],
                                'phones': ['+971507870612'],
                                'contact_sources': ['https://patriarchia.ru/article/120112?path=%2Fdocuments',
                                                    'https://prav-church.ae/contacts/'],
                                'contact_checked': '2026-12-16',
                                'sources': ['https://patriarchia.ru/article/120112?path=%2Fdocuments',
                                            'https://www.prav-church.ae/news/bogosluzhenie-v-emirate-abu-dabi-na-prazdnik-kazanskoy-ikony-bozhiey-materi-2026/',
                                            'https://www.prav-church.ae/news/rozhdestvenskoe-bogosluzhenie-v-abu_dabi2018/'],
                                'checked': '2026-12-16',
                                'address_source': 'https://www.prav-church.ae/news/bogosluzhenie-v-emirate-abu-dabi-na-prazdnik-kazanskoy-ikony-bozhiey-materi-2026/'}}
_rows_by_id = {row["id"]: row for rows in ROWS.values() for row in rows}
if CONTACT_REVIEW.keys() - _rows_by_id.keys():
    raise ValueError("Contact review references unknown directory rows")
for _id, _update in CONTACT_REVIEW.items():
    _rows_by_id[_id].update(_update)

ROWS.setdefault('antioch', []).extend([{'id': 'ae-an-abu-dhabi-prophet-elijah-cathedral',
  'parent': 'ae-an-abu-dhabi-saint-nicholas',
  'country': 'AE',
  'kind': 'parish',
  'rank': 'Cathedral',
  'seat': 'Abu Dhabi',
  'name': 'Cathedral of the Prophet Elijah in Mussafah',
  'local': 'كاتدرائيّة النبيّ إيليّا في المصفح',
  'dedication': 'The Holy Prophet Elijah',
  'address': ['12/1, 17 Street, Mussafah Industrial Area', 'Abu Dhabi, United Arab Emirates'],
  'sources': ['https://archtripoli.org/Karma/2024/May/26',
              'https://antiochpatriarchate.org/en/patriarchate-news-en/patriarch-john-x-receives-a-delegation-from-the-department-of-community-development-in-abu-dhabi-abu-dhabi-november-29-2021/',
              'https://maps.yango.com/en-ae/org/89323890746/'],
  'checked': '2026-12-16',
  'address_source': 'https://maps.yango.com/en-ae/org/89323890746/'}])

ROWS.setdefault('russia', []).extend([{'id': 'bh-ru-bahrain-worship-community',
  'parent': 'russia',
  'country': 'BH',
  'kind': 'parish',
  'rank': 'Worship Community',
  'seat': 'Awali',
  'name': 'Russian Orthodox Community in Bahrain',
  'local': 'Русская православная община в Королевстве Бахрейн',
  'address': ['Our Lady of the Visitation Church, BAPCO compound', 'Awali, Bahrain'],
  'languages': ['Church Slavonic'],
  'sources': ['https://mospat.ru/ru/news/94657/',
              'https://mospat.ru/en/news/93314/',
              'https://t.me/RusEmbBahrain/2525'],
  'checked': '2026-12-16'},
 {'id': 'om-ru-muscat-worship-community',
  'parent': 'russia',
  'country': 'OM',
  'kind': 'parish',
  'rank': 'Worship Community',
  'seat': 'Muscat',
  'name': 'Russian Orthodox Community in Muscat',
  'local': 'Русская православная община в Маскате',
  'address': ['Saint Arethas Orthodox Church, Ghala', 'Muscat, Oman'],
  'languages': ['Church Slavonic'],
  'sources': ['https://mospat.ru/ru/news/94184/',
              'https://mospat.ru/ru/news/94333/',
              'https://gocarch.info/oman/'],
  'checked': '2026-12-16'},
 {'id': 'kw-ru-salwa-worship-community',
  'parent': 'russia',
  'country': 'KW',
  'kind': 'parish',
  'rank': 'Worship Community',
  'seat': 'Salwa',
  'name': 'Russian Orthodox Community in Kuwait',
  'local': 'Русская православная община в Кувейте',
  'address': ['Annunciation Greek Orthodox Church, Block 10, Mohammad Wasmi Al-Wasmi Street, '
              'Building 53',
              'Salwa, Kuwait'],
  'languages': ['Church Slavonic'],
  'sources': ['https://mospat.ru/ru/news/94762/',
              'https://www.prav-church.ae/news/v-emirate-kuveyt-sostoyalos-bogosluzhenie-v-chest-prazdnika-rozhdestva-khristova2026/',
              'https://gocarch.info/kuwait/'],
  'checked': '2026-12-16'}])


EXPECTED = {
    "antioch": 8,
    "russia": 3,
    "an-baghdad": 2,
    "bg-western-central-europe": 1,
    "romania": 1,
    "serbia": 1,
}
EXPECTED_SUMMARY = {'by_country': {'AE': 9, 'BH': 3, 'KW': 2, 'OM': 2},
 'by_parent': {'antioch': 8,
               'russia': 3,
               'an-baghdad': 2,
               'bg-western-central-europe': 1,
               'romania': 1,
               'serbia': 1},
 'total': 16,
 'contact_bodies': 9,
 'email_bodies': 4,
 'phone_bodies': 8,
 'public_email_values': 5,
 'public_phone_values': 12,
 'body_owned_sites': 3,
 'address_bodies': 16}
ALLOWED_KINDS = {"diocese", "parish"}
ALLOWED_RANKS = {
    "Patriarchal Vicariate", "Cathedral", "Church", "Parish", "Church Community",
    "Worship Community",
}
FORBIDDEN = ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")

ALL_ROWS = [row for rows in ROWS.values() for row in rows]
ENGLISH_NAMES = {row["id"]: row["name"] for row in ALL_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ALL_ROWS}


def bounded_https(values, label):
    items = list(values or [])
    if not items or len(items) > 3 or len(items) != len(set(items)):
        raise ValueError("%s must cite one to three unique sources" % label)
    if not all(isinstance(url, str) and url.startswith("https://")
               for url in items):
        raise ValueError("%s carries a non-HTTPS source" % label)
    return items


def clean(source):
    row = {key: value for key, value in source.items()
           if value not in (None, "", [])}
    row["sources"] = bounded_https(row.get("sources"), row.get("id"))
    row["cite"] = list(row["sources"])
    if row.get("site") and not row["site"].startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % row.get("id"))
    emails = list(row.get("emails") or [])
    phones = list(row.get("phones") or [])
    if len(emails) != len(set(value.casefold() for value in emails)):
        raise ValueError("%s carries duplicate emails" % row.get("id"))
    if any(not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value)
           for value in emails):
        raise ValueError("%s carries an invalid email" % row.get("id"))
    if len(phones) != len(set(phones)):
        raise ValueError("%s carries duplicate phones" % row.get("id"))
    for phone in phones:
        digits = re.sub(r"\D", "", phone)
        if not phone.startswith("+") or not 8 <= len(digits) <= 15:
            raise ValueError("%s carries an invalid phone" % row.get("id"))
    if emails or phones:
        row["contact_sources"] = bounded_https(
            row.get("contact_sources"), "%s contact" % row.get("id")
        )
        if row.get("contact_checked") not in {CHECKED, REVIEWED}:
            raise ValueError("%s has an undated contact" % row.get("id"))
    rendered = json.dumps(row, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("%s carries forbidden punctuation or encoding" %
                         row.get("id"))
    return row


def build():
    if set(ROWS) != set(EXPECTED):
        raise ValueError("Arabian Peninsula parent assertions are out of sync")
    payloads = {}
    seen = set(ROWS)
    for parent, source_rows in ROWS.items():
        rows = []
        branch_seen = {parent}
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            if not row_id or row_id in seen or not re.fullmatch(r"[a-z0-9-]+", row_id):
                raise ValueError("duplicate, missing, or invalid id: %s" % row_id)
            if row.get("parent") not in branch_seen:
                raise ValueError("%s hangs off unknown parent %s" %
                                 (row_id, row.get("parent")))
            if row.get("kind") not in ALLOWED_KINDS or row.get("rank") not in ALLOWED_RANKS:
                raise ValueError("%s has an unsupported kind or rank" % row_id)
            if row.get("country") not in {"AE", "BH", "KW", "OM"}:
                raise ValueError("%s is outside the published audit area" % row_id)
            if not all(row.get(key) for key in ("name", "local", "seat")):
                raise ValueError("%s lacks reader-facing identity data" % row_id)
            seen.add(row_id)
            branch_seen.add(row_id)
            rows.append(row)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s count changed: %d" % (parent, len(rows)))
        countries = sorted({row["country"] for row in rows})
        payload = {"v": 1, "parent": parent, "rows": rows}
        if len(countries) == 1:
            payload["country"] = countries[0]
        else:
            payload["countries"] = countries
        payloads[parent] = payload
    row_ids = {row["id"] for payload in payloads.values()
               for row in payload["rows"]}
    if set(ENGLISH_NAMES) != row_ids or len(row_ids) != EXPECTED_SUMMARY["total"]:
        raise ValueError("Arabian Peninsula English names are out of sync")
    return payloads


def actual_summary(payloads):
    rows = [row for payload in payloads.values() for row in payload["rows"]]
    return {
        "by_country": dict(sorted(Counter(row["country"] for row in rows).items())),
        "by_parent": {parent: len(payloads[parent]["rows"])
                      for parent in EXPECTED},
        "total": len(rows),
        "contact_bodies": sum(1 for row in rows
                              if row.get("emails") or row.get("phones")),
        "email_bodies": sum(1 for row in rows if row.get("emails")),
        "phone_bodies": sum(1 for row in rows if row.get("phones")),
        "public_email_values": sum(len(row.get("emails") or []) for row in rows),
        "public_phone_values": sum(len(row.get("phones") or []) for row in rows),
        "body_owned_sites": sum(1 for row in rows if row.get("site")),
        "address_bodies": sum(1 for row in rows if row.get("address")),
    }


def validate_ledger(payloads):
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("checked") != CHECKED or
            ledger.get("countries") != ["AE", "BH", "KW", "OM", "SA", "YE"]):
        raise ValueError("Arabian Peninsula candidate ledger header is stale")
    summary = actual_summary(payloads)
    if summary != EXPECTED_SUMMARY or ledger.get("published_summary") != summary:
        raise ValueError("Arabian Peninsula published summary is out of sync")
    for key in ("candidates", "exclusions", "official_jurisdiction_audit"):
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Arabian Peninsula ledger lacks %s" % key)
        for item in ledger[key]:
            bounded_https(item.get("sources"), "Arabian Peninsula ledger item")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("Arabian Peninsula ledger has forbidden punctuation")
    return ledger


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        ledger = validate_ledger(payloads)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        print("directory Arabian Peninsula: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        summary = actual_summary(payloads)
        print(
            "Arabian Peninsula: %d current bodies across %d countries and %d "
            "branches; %d with email and %d with phone; %d held candidates, "
            "%d exclusions, and %d jurisdiction audits" % (
                summary["total"], len(summary["by_country"]), len(payloads),
                summary["email_bodies"], summary["phone_bodies"],
                len(ledger["candidates"]), len(ledger["exclusions"]),
                len(ledger["official_jurisdiction_audit"]),
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
