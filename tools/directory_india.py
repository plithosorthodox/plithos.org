#!/usr/bin/env python3
"""Current canonical Byzantine Eastern Orthodox bodies in India.

Current competent patriarchal, metropolitan, and parish sources control
publication. Oriental Orthodox Churches, historical leads, duplicate
same-place community labels, and unnamed Russian parish claims remain in the
companion audit ledger.

    python tools/directory_india.py --check
    python tools/directory_india.py --dump
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "tools" / "directory_candidates" / "india.json"

EP_ROSTER = "https://omsgsa.org/parishes-india"
EP_SCOPE = "https://omsgsa.org/about-us"
EP_ENTITY = "https://ec-patr.org/en/entities/holy-metropolis-of-singapore/"
EP_DETAILS = "https://ec-patr.org/entities/iera-mitropoli-sigkapoyris/"

RU_DIRECTORY = "https://calendar.rop.ru/pdf2024/17.pdf"
RU_CURRENT = "https://patriarchia.ru/article/123865"
RU_DECR = "https://mospat.ru/en/news/92624/"
RU_CHANDRAPUR_CURRENT = "https://mospat.ru/en/news/92559/"
RU_CHANDRAPUR_RECTOR = "https://mospat.ru/ru/news/92222/"
RU_MISSION_REPORT = "https://pravoslavie.ru/159189.html"

EP_PARENT = "ep-singapore"
RU_PARENT = "russia"


def body(row_id, parent, name, local, seat, rank, sources, dedication=None,
         address=None, services=None, site=None, emails=None, phones=None,
         contact_sources=None):
    row = {
        "id": row_id,
        "parent": parent,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "country": "IN",
        "seat": seat,
        "sources": list(sources),
        "checked": CHECKED,
    }
    if dedication:
        row["dedication"] = dedication
    if address:
        row["address"] = list(address)
    if services:
        row["services"] = list(services)
    if site:
        row["site"] = site
    if emails:
        row["emails"] = list(emails)
    if phones:
        row["phones"] = list(phones)
    if emails or phones:
        row["contact_sources"] = list(contact_sources or sources)
        row["contact_checked"] = CHECKED
    return row


EP_ROWS = [
    body(
        "in-ep-kolkata-transfiguration", EP_PARENT,
        "Transfiguration of Christ Church in Kolkata",
        "Transfiguration of Christ", "Kolkata", "Church",
        [EP_ROSTER, EP_DETAILS, EP_ENTITY],
        dedication="The Transfiguration of Christ",
        address=["2A Library Road", "Kalighat, Kolkata 700026, India"],
        phones=["+91 33 2464 2997"], contact_sources=[EP_DETAILS],
    ),
    body(
        "in-ep-akhina-saint-nektarios", EP_PARENT,
        "Saint Nektarios Church in Akhina", "Saint Nektarios Church Akhina",
        "Akhina", "Church", [EP_ROSTER, EP_SCOPE],
        dedication="Saint Nektarios of Aegina",
        address=["Akhina, West Bengal, India"],
    ),
    body(
        "in-ep-kaknan-saint-charalambos", EP_PARENT,
        "Saint Charalambos Church in Kaknan",
        "Saint Charalambos Church Kaknan", "Kaknan", "Church",
        [EP_ROSTER, EP_SCOPE], dedication="Saint Charalambos",
        address=["Kaknan, West Bengal, India"],
    ),
    body(
        "in-ep-narendrachak-saint-nicholas", EP_PARENT,
        "Saint Nicholas Church in Narendrachak",
        "Saint Nicholas Church Narendrachak", "Narendrachak", "Church",
        [EP_ROSTER, EP_SCOPE], dedication="Saint Nicholas the Wonderworker",
        address=["Narendrachak, West Bengal, India"],
    ),
    body(
        "in-ep-arambag-apostle-thomas", EP_PARENT,
        "Apostle Thomas Church in Arambag", "Apostle Thomas Church Arabag",
        "Arambag", "Church", [EP_ROSTER, EP_DETAILS, EP_SCOPE],
        dedication="Saint Thomas the Apostle",
        address=["Arambag, West Bengal, India"],
    ),
    body(
        "in-ep-ghospur-saint-john-baptist", EP_PARENT,
        "Saint John the Baptist Church in Ghospur",
        "Saint John the Baptism Church Ghospur", "Ghospur", "Church",
        [EP_ROSTER, EP_DETAILS], dedication="Saint John the Baptist",
        address=["Ghospur, West Bengal, India"],
    ),
    body(
        "in-ep-bakeswar-entrance-theotokos", EP_PARENT,
        "Entrance of the Theotokos Church in Bakeswar",
        "Entrance of Theotokos Church Bakeswar", "Bakeswar", "Church",
        [EP_ROSTER, EP_DETAILS], dedication="The Entrance of the Theotokos",
        address=["Bakeswar, West Bengal, India"],
    ),
    body(
        "in-ep-modina-saint-john-baptist", EP_PARENT,
        "Saint John the Baptist Church in Modina",
        "Saint John the Baptism Church Modina", "Modina", "Church",
        [EP_ROSTER, EP_DETAILS], dedication="Saint John the Baptist",
        address=["Modina, West Bengal, India"],
    ),
    body(
        "in-ep-damodarpur-saint-demetrios", EP_PARENT,
        "Saint Demetrios Church in Damodarpur",
        "Saint Demetrios Church Damodarpur", "Damodarpur", "Church",
        [EP_ROSTER, EP_DETAILS], dedication="Saint Demetrios",
        address=["Damodarpur, West Bengal, India"],
    ),
    body(
        "in-ep-ghoradaha-rafael-nicholas-irene", EP_PARENT,
        "Saints Raphael, Nicholas and Irene Church in Ghoradaha",
        "Saints Rafael, Nicholas and Irene Church Ghoradah",
        "Ghoradaha", "Church", [EP_ROSTER, EP_DETAILS],
        dedication="Saints Raphael, Nicholas and Irene",
        address=["Ghoradaha, Hooghly District, West Bengal, India"],
    ),
    body(
        "in-ep-dirghagram-apostle-andrew", EP_PARENT,
        "Apostle Andrew Church in Dirghagram",
        "Apostle Andreas Church Dirghagram", "Dirghagram", "Church",
        [EP_ROSTER, EP_DETAILS], dedication="Saint Andrew the Apostle",
        address=["Dirghagram, Midnapur District, West Bengal, India"],
    ),
    body(
        "in-ep-kolkata-prophet-elias-cemetery-chapel", EP_PARENT,
        "Prophet Elias Cemetery Chapel in Kolkata",
        "Prophet Elias Cemetery Chapel", "Kolkata", "Chapel",
        [EP_ROSTER, EP_DETAILS], dedication="The Holy Prophet Elias",
        address=["2A Library Road", "Kalighat, Kolkata 700026, India"],
        services=["First Saturday of each month: Divine Liturgy."],
    ),
    body(
        "in-ep-monohorpur-ghatal-apostle-george", EP_PARENT,
        "Apostle George Church in Monohorpur Ghatal",
        "Apostle George Church Midnapur", "Monohorpur Ghatal", "Church",
        [EP_ROSTER, EP_SCOPE], dedication="Saint George the Great Martyr",
        address=["Monohorpur Ghatal, Midnapur District, West Bengal, India"],
    ),
    body(
        "in-ep-thakuranichak-saints-peter-paul", EP_PARENT,
        "Saints Peter and Paul Church in Thakuranichak",
        "Sts Peter and Paul Thakuranichak", "Thakuranichak", "Church",
        [EP_ROSTER, EP_DETAILS], dedication="Saints Peter and Paul",
        address=["Thakuranichak, West Bengal, India"],
    ),
]

for slug, place in [
        ("nadapur", "Nadapur"),
        ("parul", "Parul"),
        ("boramar", "Boramar"),
        ("boluri", "Boluri"),
        ("kakdeep", "Kakdeep"),
        ("falta", "Falta"),
        ("tanrui", "Tanrui"),
        ("gamaria", "Gamaria"),
        ("chouka", "Chouka"),
        ("sukhchand-pur", "Sukhchand Pur")]:
    EP_ROWS.append(body(
        "in-ep-%s-community" % slug, EP_PARENT,
        "Orthodox Community in %s" % place, place, place, "Community",
        [EP_ROSTER, EP_DETAILS, EP_SCOPE],
        address=["%s, West Bengal, India" % place],
    ))


RU_ROWS = [
    body(
        "in-ru-new-delhi-apostle-thomas", RU_PARENT,
        "Parish of the Holy Apostle Thomas in New Delhi",
        "Приход святого апостола Фомы в Нью-Дели", "New Delhi", "Parish",
        [RU_DIRECTORY, RU_CURRENT, RU_DECR],
        dedication="Saint Thomas the Apostle",
        address=[
            "Residential sector of the Embassy of the Russian Federation",
            "Shantipath, Chanakyapuri, New Delhi 110021, India",
        ],
        emails=["kulakovdg@yandex.ru"], phones=["+91 99583 86064"],
        contact_sources=[RU_DIRECTORY],
    ),
    body(
        "in-ru-chandrapur-holy-trinity", RU_PARENT,
        "Holy Trinity Parish in Chandrapur",
        "Приход Живоначальной Троицы в Чандрапуре", "Chandrapur",
        "Parish",
        [RU_CHANDRAPUR_CURRENT, RU_CHANDRAPUR_RECTOR, RU_MISSION_REPORT],
        dedication="The Life-Giving Trinity",
        address=["Chandrapur, Maharashtra, India"],
    ),
]


ROWS = {EP_PARENT: EP_ROWS, RU_PARENT: RU_ROWS}
EXPECTED = {EP_PARENT: 24, RU_PARENT: 2}
EXPECTED_SUMMARY = {'by_parent': {'ep-singapore': 24, 'russia': 2},
 'by_rank': {'Chapel': 1, 'Church': 13, 'Community': 10, 'Parish': 2},
 'total': 26,
 'contact_bodies': 2,
 'email_bodies': 1,
 'phone_bodies': 2,
 'public_email_values': 1,
 'public_phone_values': 2,
 'body_owned_sites': 1,
 'address_bodies': 26,
 'service_bodies': 1}
ALLOWED_RANKS = {"Church", "Chapel", "Community", "Parish"}
FORBIDDEN = ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")

PARISH_REVIEW = {'in-ep-kolkata-prophet-elias-cemetery-chapel': {'address': ['Greek Cemetery, 105 Maulana Abul '
                                                             'Kalam Azad Sarani',
                                                             'Phoolbagan, Kolkata 700054, West '
                                                             'Bengal, India'],
                                                 'sources': ['https://ec-patr.org/entities/iera-mitropoli-sigkapoyris/',
                                                             'https://omsgsa.org/cv-bio-template',
                                                             'https://www.kmcgov.in/KMCPortal/downloads/Graded_List_04_08_2022.pdf#page=16'],
                                                 'checked': '2026-12-16'},
 'in-ru-chandrapur-holy-trinity': {'site': 'https://orthodoxindia.ru/',
                                   'sources': ['https://orthodoxindia.ru/',
                                               'https://orthodoxindia.ru/house_temple',
                                               'https://mospat.ru/en/news/92559/'],
                                   'checked': '2026-12-16'}}
_rows_by_id = {row["id"]: row for rows in ROWS.values() for row in rows}
if PARISH_REVIEW.keys() - _rows_by_id.keys():
    raise ValueError("Parish review references unknown locations")
for _id, _update in PARISH_REVIEW.items():
    _rows_by_id[_id].update(_update)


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


def semantic_key(value):
    value = value.casefold()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())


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
        if row.get("contact_checked") != CHECKED:
            raise ValueError("%s has an undated contact" % row.get("id"))
    elif row.get("contact_sources") or row.get("contact_checked"):
        raise ValueError("%s carries contact provenance without a contact" %
                         row.get("id"))
    for key in ("address", "services", "emails", "phones", "sources", "cite"):
        if row.get(key) and (not isinstance(row[key], list)
                             or not all(isinstance(value, str)
                                        for value in row[key])):
            raise ValueError("%s has invalid %s" % (row.get("id"), key))
    rendered = json.dumps(row, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("%s carries forbidden punctuation or encoding" %
                         row.get("id"))
    return row


def build():
    if set(ROWS) != set(EXPECTED):
        raise ValueError("India parent assertions are out of sync")
    payloads = {}
    seen_ids = set(ROWS)
    seen_names = {}
    for parent, source_rows in ROWS.items():
        rows = []
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            if (not row_id or row_id in seen_ids or
                    not re.fullmatch(r"[a-z0-9-]+", row_id)):
                raise ValueError("duplicate, missing, or invalid id: %s" % row_id)
            if (row.get("parent") != parent or row.get("country") != "IN" or
                    row.get("kind") != "parish"):
                raise ValueError("%s is grouped outside the India audit" % row_id)
            if row.get("rank") not in ALLOWED_RANKS:
                raise ValueError("%s has an unsupported rank" % row_id)
            if not all(row.get(key) for key in ("name", "local", "seat")):
                raise ValueError("%s lacks reader-facing identity data" % row_id)
            name_key = semantic_key(row["name"])
            if name_key in seen_names:
                raise ValueError("semantic duplicate: %s and %s" %
                                 (seen_names[name_key], row_id))
            seen_names[name_key] = row_id
            seen_ids.add(row_id)
            rows.append(row)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s count changed: %d" % (parent, len(rows)))
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "country": "IN",
            "rows": rows,
        }
    row_ids = {row["id"] for payload in payloads.values()
               for row in payload["rows"]}
    seats = {row["seat"] for payload in payloads.values()
             for row in payload["rows"]}
    if set(ENGLISH_NAMES) != row_ids or set(ENGLISH_SEATS) != seats:
        raise ValueError("India English exports are out of sync")
    return payloads


def actual_summary(payloads):
    rows = [row for payload in payloads.values() for row in payload["rows"]]
    return {
        "by_parent": {parent: len(payloads[parent]["rows"])
                      for parent in EXPECTED},
        "by_rank": dict(sorted(Counter(row["rank"] for row in rows).items())),
        "total": len(rows),
        "contact_bodies": sum(1 for row in rows
                              if row.get("emails") or row.get("phones")),
        "email_bodies": sum(1 for row in rows if row.get("emails")),
        "phone_bodies": sum(1 for row in rows if row.get("phones")),
        "public_email_values": sum(len(row.get("emails") or []) for row in rows),
        "public_phone_values": sum(len(row.get("phones") or []) for row in rows),
        "body_owned_sites": sum(1 for row in rows if row.get("site")),
        "address_bodies": sum(1 for row in rows if row.get("address")),
        "service_bodies": sum(1 for row in rows if row.get("services")),
    }


def validate_ledger(payloads):
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("checked") != CHECKED or
            ledger.get("countries") != ["IN"]):
        raise ValueError("India candidate ledger header is stale")
    summary = actual_summary(payloads)
    if summary != EXPECTED_SUMMARY or ledger.get("published_summary") != summary:
        raise ValueError("India published summary is out of sync")
    for key in ("candidates", "exclusions", "official_jurisdiction_audit"):
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("India ledger lacks %s" % key)
        for item in ledger[key]:
            bounded_https(item.get("sources"), "India ledger item")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("India ledger has forbidden punctuation")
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
        print("directory India: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        summary = actual_summary(payloads)
        print(
            "India: %d current bodies across %d canonical branches; %d with "
            "email and %d with phone; %d held candidates, %d exclusions, and "
            "%d jurisdiction audits" % (
                summary["total"], len(payloads), summary["email_bodies"],
                summary["phone_bodies"], len(ledger["candidates"]),
                len(ledger["exclusions"]),
                len(ledger["official_jurisdiction_audit"]),
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
