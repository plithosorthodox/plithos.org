#!/usr/bin/env python3
"""Validated current Eastern Orthodox directory fragments for three countries.

This standalone module covers Costa Rica, Panama, and Nicaragua. Only exact
operating worship bodies supported by current competent Church sources are
emitted. Historical, proposed, ambiguous, pastoral-visit, cemetery-only, and
search-only leads remain in the three companion candidate ledgers.

    python tools/directory_central_america_south.py --check
    python tools/directory_central_america_south.py --dump
"""

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
COUNTRIES = {"CR", "PA", "NI"}
COUNTRY_NAMES = {
    "CR": "Costa Rica",
    "PA": "Panama",
    "NI": "Nicaragua",
}
CANDIDATE_LEDGERS = {
    "CR": ROOT / "tools" / "directory_candidates" / "costa_rica.json",
    "PA": ROOT / "tools" / "directory_candidates" / "panama.json",
    "NI": ROOT / "tools" / "directory_candidates" / "nicaragua.json",
}
PUBLIC_INDEX = ROOT / "data" / "directory.v1.json"
PUBLIC_PARENTS = {
    "ep-mexico",
    "ru-argentina-and-south-america",
    "ru-eastern-america-rocor",
    "ru-australia-and-new-zealand-rocor",
    "serbia",
    "oca-mexico",
}

EP_MEXICO = "https://ec-patr.org/entities/iera-mitropoli-meksikoy/"

MOSCOW_ROSTER = "https://southamerica.cerkov.ru/xramy-eparxii/"
MOSCOW_CLERGY = "https://southamerica.cerkov.ru/eparxiya/duxovenstvo/"
MOSCOW_PANAMA_SITE = "https://project1016459.tilda.ws/page11770108.html"

ROCOR_COSTA_RICA = (
    "https://directory.synod.com/listing/102/"
    "church-of-the-mother-of-god-of-vladimir/"
)
ROCOR_KAPLANOV = (
    "https://directory.synod.com/contact/349/priest-george-kaplanov/"
)
ROCOR_NICARAGUA_MISSION = (
    "https://directory.synod.com/listing/232/"
    "mision-san-juan-de-shanghai-y-san-fransisco/"
)
ROCOR_VALLE = "https://directory.synod.com/contact/236/priest-daniel-valle/"
ROCOR_NICARAGUA_MONASTERY = (
    "https://directory.synod.com/listing/231/monasterio-san-antonio-el-grande/"
)
ROCOR_CANTILLANO = (
    "https://directory.synod.com/contact/549/hieromonk-marcos-cantillano/"
)

SERBIAN_DIOCESE = "https://www.iglesiaortodoxaserbiasca.org/diocesis"
SERBIAN_ROSTER = (
    "https://www.iglesiaortodoxaserbiasca.org/_files/ugd/"
    "e8757a_bcd3fd85dc81441196589a1b3065f8bd.pdf"
)
SERBIAN_COSTA_RICA_SLAVA = (
    "https://www.iglesiaortodoxaserbiasca.org/single-post/"
    "la-misi%C3%B3n-de-san-pedro-de-cetinje-celebr%C3%B3-su-slava-en-costa-rica"
)
SERBIAN_COSTA_RICA_SHARED_CHURCH = (
    "https://www.iglesiaortodoxaserbiasca.org/single-post/"
    "el-protopresb%C3%ADtero-ignacio-miranda-de-costa-rica-recibi%C3%B3-premio-"
    "internacional-por-activismo-socieda"
)

OCA_COSTA_RICA = "https://www.oca.org/parishes/OCA-MX-SJCSMF"
OCA_PASTORAL_CHANGES = (
    "https://www.oca.org/files/PDF/NEWS/2025/STAT690-January2025.pdf"
)
OCA_CARRILLO = "https://www.oca.org/clergy/eduardo-jose-carrillo-murillo/"
OCA_MONTERO = "https://www.oca.org/clergy/antonio-montero-leal/"
OCA_ARIAS = "https://www.oca.org/clergy/nicodemo-arias-porras/"

FORBIDDEN = (
    "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd",
)
ALLOWED_KINDS = {"parish", "monastery"}
ALLOWED_RANKS = {
    "Cathedral", "Historic Church", "Church", "Parish", "Mission",
    "Mission Parish", "Monastery",
}


def body(row_id, parent, country, name, local, seat, rank, dedication,
         sources, address=None, site=None, emails=None, phones=None,
         kind="parish", contact_sources=None):
    row = {
        "id": row_id,
        "parent": parent,
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": country,
        "checked": CHECKED,
        "dedication": dedication,
        "sources": sources,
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
        row["contact_checked"] = CHECKED
        row["contact_sources"] = list(contact_sources or sources)
    return row


ROWS = {
    "ep-mexico": [
        body(
            "pa-ep-panama-city-annunciation-cathedral", "ep-mexico", "PA",
            "Annunciation of the Theotokos Greek Orthodox Cathedral in "
            "Panama City",
            "Catedral Ortodoxa Griega de la Anunciación de la Theotokos",
            "Panama City", "Cathedral", "Annunciation of the Theotokos",
            [EP_MEXICO],
            [
                "Corregimiento San Francisco, Vía Porras No. 39",
                "Panama City, C.P. 7196, Panama",
            ],
            emails=["fr.alejandropty@gmail.com"],
            phones=["+507 2223 4572", "+507 6252 8341"],
        ),
        body(
            "pa-ep-colon-saint-anthony", "ep-mexico", "PA",
            "Saint Anthony Historic Church in Colón",
            "Santa Iglesia de San Antonio", "Colón", "Historic Church",
            "Saint Anthony", [EP_MEXICO],
            [
                "Manzana 030102 36-5",
                "Colón, Provincia de Colón, Panama",
            ],
            emails=[
                "isihios.thanos1969@gmail.com",
                "andyjomego@gmail.com",
            ],
            phones=["+57 310 547 8626", "+57 314 269 1330"],
        ),
        body(
            "ni-ep-managua-presentation-theotokos", "ep-mexico", "NI",
            "Presentation of the Theotokos Greek Orthodox Church in Managua",
            "Iglesia Ortodoxa Griega de la Presentación de la Theotokos",
            "Managua", "Church", "Presentation of the Theotokos",
            [EP_MEXICO],
            [
                "Parroquia San Bartolomé Apóstol en León",
                "Managua, Nicaragua",
            ],
            emails=["paterambrosio@gmail.com", "josequintana12@hotmail.com"],
            phones=["+505 8958 6133", "+505 5711 4562"],
        ),
    ],
    "ru-argentina-and-south-america": [
        body(
            "cr-ru-san-ramon-kazan-icon",
            "ru-argentina-and-south-america", "CR",
            "Kazan Icon of the Mother of God Parish in San Ramón",
            "Parroquia del Icono de Kazán de la Madre de Dios",
            "San Ramón", "Parish", "Kazan Icon of the Mother of God",
            [MOSCOW_ROSTER],
            phones=["+506 6446 1873", "+506 6303 4433"],
        ),
        body(
            "pa-ru-panama-city-protection-theotokos",
            "ru-argentina-and-south-america", "PA",
            "Protection of the Most Holy Theotokos Church in Panama City",
            "Iglesia de la Protección de la Santísima Madre de Dios",
            "Panama City", "Church", "Protection of the Most Holy Theotokos",
            [MOSCOW_ROSTER, MOSCOW_CLERGY, MOSCOW_PANAMA_SITE],
            ["Calle Arboleda 313, Albrook", "Panama City, Panama"],
            site=MOSCOW_PANAMA_SITE,
            emails=["pokrovavpaname@gmail.com", "hieromonjeantonio@gmail.com"],
            phones=["+507 6090 3237"],
            contact_sources=[MOSCOW_ROSTER, MOSCOW_CLERGY],
        ),
    ],
    "ru-eastern-america-rocor": [
        body(
            "cr-rocor-san-jose-vladimir-icon",
            "ru-eastern-america-rocor", "CR",
            "Church of the Vladimir Icon of the Mother of God in San José",
            "Iglesia de la Madre de Dios de Vladimir", "San José", "Church",
            "Vladimir Icon of the Mother of God",
            [ROCOR_COSTA_RICA, ROCOR_KAPLANOV],
            [
                "Dulce Nombre de Coronado, Barrio del Carmen, 200 m north "
                "and 500 m west of El Puente",
                "San José 11101, Costa Rica",
            ],
            emails=["kaplanov.georgii@gmail.com"],
            phones=["+506 8613 3832", "+1 415 205 4424"],
        ),
        body(
            "ni-rocor-matagalpa-saint-john-shanghai-san-francisco",
            "ru-eastern-america-rocor", "NI",
            "Saint John of Shanghai and San Francisco Mission in Matagalpa",
            "Mision San Juan de Shanghai y San Fransisco", "Matagalpa",
            "Mission", "Saint John of Shanghai and San Francisco",
            [ROCOR_NICARAGUA_MISSION, ROCOR_VALLE],
            [
                "Three and one-half blocks south of Wupertal Primary School, "
                "opposite Primero de Mayo Park",
                "Matagalpa 61000, Nicaragua",
            ],
            emails=["liclawrence@outlook.com"],
            phones=["+505 7710 7262"],
        ),
    ],
    "ru-australia-and-new-zealand-rocor": [
        body(
            "ni-rocor-boaco-saint-anthony-monastery",
            "ru-australia-and-new-zealand-rocor", "NI",
            "Saint Anthony the Great Monastery in Boaco",
            "Monasterio San Antonio el Grande", "Boaco", "Monastery",
            "Saint Anthony the Great",
            [ROCOR_NICARAGUA_MONASTERY, ROCOR_CANTILLANO],
            [
                "Iglesia de la Santa Transfiguración, comarca de Río Negro, "
                "caserío Santa Fe",
                "Boaco, Nicaragua",
            ],
            emails=[
                "htp.frnectarios@hts.edu",
                "monje.cantillano@gmail.com",
            ],
            phones=["+505 8706 2635", "+505 8468 8248"],
            kind="monastery",
        ),
    ],
    "serbia": [
        body(
            "cr-sr-san-jose-saint-peter-cetinje", "serbia", "CR",
            "Saint Peter of Cetinje Mission in San José",
            "Misión San Pedro de Cetinje", "San José", "Mission",
            "Saint Peter of Cetinje",
            [
                SERBIAN_ROSTER,
                SERBIAN_COSTA_RICA_SLAVA,
                SERBIAN_COSTA_RICA_SHARED_CHURCH,
            ],
            [
                "Avenida 58, calles 27 y 29, No. 22, San Francisco de Dos "
                "Ríos, Barrio Los Sauces",
                "San José, Costa Rica",
            ],
            emails=["iglesiaortodoxaserbiacr@gmail.com"],
            phones=["+506 6031 9373"],
            contact_sources=[SERBIAN_ROSTER],
        ),
        body(
            "cr-sr-playas-coco-saint-nicholas", "serbia", "CR",
            "Saint Nicholas the Wonderworker Mission in Playas del Coco",
            "Misión San Nicolás el Milagroso", "Playas del Coco", "Mission",
            "Saint Nicholas the Wonderworker",
            [SERBIAN_ROSTER, SERBIAN_DIOCESE],
            ["Playas del Coco, Guanacaste, Costa Rica"],
            emails=["iglesiaortodoxaserbiacr@gmail.com"],
            phones=["+506 6031 9373"],
            contact_sources=[SERBIAN_ROSTER],
        ),
        body(
            "pa-sr-panama-city-peter-paul", "serbia", "PA",
            "Holy Apostles Peter and Paul Mission Parish in Panama City",
            "Parroquia Misionera de los Santos Apóstoles Pedro y Pablo",
            "Panama City", "Mission Parish", "Holy Apostles Peter and Paul",
            [SERBIAN_ROSTER, SERBIAN_DIOCESE],
            emails=["evstatije@gmail.com", "monjesimeon@gmail.com"],
            phones=[
                "+1 829 769 3005",
                "+58 412 916 9723",
                "+57 310 461 6119",
            ],
            contact_sources=[SERBIAN_ROSTER],
        ),
        body(
            "ni-sr-managua-three-handed-icon", "serbia", "NI",
            "Three-Handed Icon of the Mother of God Mission in Managua",
            "Misión Icono de la Virgen de las Tres Manos", "Managua",
            "Mission", "Three-Handed Icon of the Mother of God",
            [SERBIAN_ROSTER, SERBIAN_DIOCESE],
            emails=["iglesiaortodoxaserbiacr@gmail.com"],
            phones=["+506 6031 9373"],
            contact_sources=[SERBIAN_ROSTER],
        ),
    ],
    "oca-mexico": [
        body(
            "cr-oca-escazu-holy-myrrhbearers", "oca-mexico", "CR",
            "Holy Myrrhbearers Orthodox Mission in Escazú",
            "Misión Ortodoxa de las Santas Miróforas", "Escazú", "Mission",
            "The Holy Myrrhbearers", [OCA_COSTA_RICA, OCA_PASTORAL_CHANGES],
            [
                "Residencial Quintanar, Distrito de Guachipelín",
                "Cantón de Escazú, Provincia de San José, Costa Rica",
            ],
            emails=[
                "eduardojcarrillom@gmail.com",
                "marantom@hotmail.com",
                "jariaspo@gmail.com",
            ],
            phones=["+506 8368 2115", "+506 8843 7946", "+506 8350 4007"],
            contact_sources=[OCA_CARRILLO, OCA_MONTERO, OCA_ARIAS],
        ),
    ],
}

EXPECTED = {
    "ep-mexico": 3,
    "ru-argentina-and-south-america": 2,
    "ru-eastern-america-rocor": 2,
    "ru-australia-and-new-zealand-rocor": 1,
    "serbia": 4,
    "oca-mexico": 1,
}
EXPECTED_TOTAL = 13
EXPECTED_COUNTRY_TOTALS = {"CR": 5, "PA": 4, "NI": 4}
EXPECTED_COUNTRY_SUMMARIES = {
    "CR": {
        "oca-mexico": 1,
        "ru-argentina-and-south-america": 1,
        "ru-eastern-america-rocor": 1,
        "serbia": 2,
        "worship_bodies": 5,
        "contact_bodies": 5,
        "email_bodies": 4,
        "phone_bodies": 5,
        "public_email_values": 6,
        "public_phone_values": 9,
        "body_owned_sites": 0,
        "address_bodies": 4,
    },
    "PA": {
        "ep-mexico": 2,
        "ru-argentina-and-south-america": 1,
        "serbia": 1,
        "worship_bodies": 4,
        "contact_bodies": 4,
        "email_bodies": 4,
        "phone_bodies": 4,
        "public_email_values": 7,
        "public_phone_values": 8,
        "body_owned_sites": 1,
        "address_bodies": 3,
    },
    "NI": {
        "ep-mexico": 1,
        "ru-australia-and-new-zealand-rocor": 1,
        "ru-eastern-america-rocor": 1,
        "serbia": 1,
        "worship_bodies": 4,
        "contact_bodies": 4,
        "email_bodies": 4,
        "phone_bodies": 4,
        "public_email_values": 6,
        "public_phone_values": 6,
        "body_owned_sites": 0,
        "address_bodies": 3,
    },
}
EXPECTED_SUMMARY = {
    "ep-mexico": 3,
    "ru-argentina-and-south-america": 2,
    "ru-eastern-america-rocor": 2,
    "ru-australia-and-new-zealand-rocor": 1,
    "serbia": 4,
    "oca-mexico": 1,
    "worship_bodies": 13,
    "contact_bodies": 13,
    "email_bodies": 12,
    "phone_bodies": 13,
    "public_email_values": 19,
    "public_phone_values": 23,
    "body_owned_sites": 1,
    "address_bodies": 10,
}

ALL_SOURCE_ROWS = sum(ROWS.values(), [])
ENGLISH_NAMES = {row["id"]: row["name"] for row in ALL_SOURCE_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ALL_SOURCE_ROWS}


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def bounded_https(values, label):
    items = list(values or [])
    if not items or len(items) > 3:
        raise ValueError("%s must cite one to three sources" % label)
    if len(items) != len(set(items)):
        raise ValueError("%s carries duplicate sources" % label)
    if not all(isinstance(url, str) and url.startswith("https://")
               for url in items):
        raise ValueError("%s carries a non-HTTPS source" % label)
    return items


def normalized_address(values):
    text = unicodedata.normalize("NFKD", " ".join(values)).casefold()
    return "".join(character for character in text if character.isalnum())


def clean(source):
    row = {key: value for key, value in source.items()
           if value not in (None, "", [])}
    if row.get("checked") != CHECKED:
        raise ValueError("%s has a stale check date" % row.get("id"))
    sources = bounded_https(row.get("sources"), row.get("id"))
    row["sources"] = sources
    row["cite"] = list(sources)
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
        raise ValueError("%s has contact metadata without a contact" %
                         row.get("id"))
    return row


def validate_rows(source_rows, parent, all_seen, all_names, all_addresses):
    rows = []
    for source in source_rows:
        row = clean(source)
        row_id = row.get("id")
        if not row_id or row_id in all_seen:
            raise ValueError("duplicate or missing id: %s" % row_id)
        if not re.fullmatch(r"[a-z0-9-]+", row_id):
            raise ValueError("%s is not a stable ASCII id" % row_id)
        if row.get("parent") != parent or row.get("country") not in COUNTRIES:
            raise ValueError("%s belongs to the wrong parent or country" % row_id)
        if (row.get("kind") not in ALLOWED_KINDS or
                row.get("rank") not in ALLOWED_RANKS):
            raise ValueError("%s has an unsupported kind or rank" % row_id)
        if not all(row.get(key) for key in
                   ("name", "local", "seat", "dedication", "checked")):
            raise ValueError("%s lacks reader-facing identity data" % row_id)
        name_key = row["name"].casefold().strip()
        if name_key in all_names:
            raise ValueError("duplicate reader-facing name: %s and %s" %
                             (all_names[name_key], row_id))
        address = row.get("address") or []
        if address and (not isinstance(address, list) or
                        not all(isinstance(value, str) and value.strip()
                                for value in address)):
            raise ValueError("%s has an invalid address" % row_id)
        address_key = normalized_address(address) if address else ""
        if address_key and address_key in all_addresses:
            raise ValueError("duplicate address: %s and %s" %
                             (all_addresses[address_key], row_id))
        rendered = json.dumps(row, ensure_ascii=False)
        if any(mark in rendered for mark in FORBIDDEN):
            raise ValueError("%s has forbidden punctuation or encoding" % row_id)
        all_seen.add(row_id)
        all_names[name_key] = row_id
        if address_key:
            all_addresses[address_key] = row_id
        rows.append(row)
    return rows


def build():
    all_seen = set(ROWS)
    all_names = {}
    all_addresses = {}
    payloads = {}
    for parent, source_rows in ROWS.items():
        rows = validate_rows(
            source_rows, parent, all_seen, all_names, all_addresses
        )
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s count changed: %d" % (parent, len(rows)))
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "countries": sorted({row["country"] for row in rows}),
            "rows": rows,
        }
    row_ids = {row["id"] for payload in payloads.values()
               for row in payload["rows"]}
    if sum(len(payload["rows"]) for payload in payloads.values()) != EXPECTED_TOTAL:
        raise ValueError("three-country total must remain %d" % EXPECTED_TOTAL)
    actual_country_totals = {
        country: sum(1 for row in ALL_SOURCE_ROWS if row["country"] == country)
        for country in COUNTRIES
    }
    if actual_country_totals != EXPECTED_COUNTRY_TOTALS:
        raise ValueError("country totals changed")
    if set(ENGLISH_NAMES) != row_ids or len(ENGLISH_NAMES) != EXPECTED_TOTAL:
        raise ValueError("English name map is out of sync")
    if set(ENGLISH_SEATS) != {row["seat"] for row in ALL_SOURCE_ROWS}:
        raise ValueError("English seat map is out of sync")
    return payloads


def flattened(payloads, country=None):
    rows = [row for payload in payloads.values() for row in payload["rows"]]
    if country:
        rows = [row for row in rows if row.get("country") == country]
    return rows


def published_summary(payloads, country=None):
    rows = flattened(payloads, country)
    summary = {}
    for parent, payload in payloads.items():
        count = sum(1 for row in payload["rows"]
                    if not country or row.get("country") == country)
        if count:
            summary[parent] = count
    summary.update({
        "worship_bodies": len(rows),
        "contact_bodies": sum(
            1 for row in rows if row.get("emails") or row.get("phones")
        ),
        "email_bodies": sum(1 for row in rows if row.get("emails")),
        "phone_bodies": sum(1 for row in rows if row.get("phones")),
        "public_email_values": sum(len(row.get("emails") or []) for row in rows),
        "public_phone_values": sum(len(row.get("phones") or []) for row in rows),
        "body_owned_sites": sum(1 for row in rows if row.get("site")),
        "address_bodies": sum(1 for row in rows if row.get("address")),
    })
    return summary


def collision_maps(rows):
    ids = {}
    names = {}
    locals_map = {}
    addresses = {}
    for row in rows:
        row_id = row.get("id")
        if row_id:
            ids[row_id] = row_id
        if row.get("name"):
            names[row["name"].casefold().strip()] = row_id
        if row.get("local") and row.get("country"):
            locals_map[(row["country"], row["local"].casefold().strip())] = row_id
        address = row.get("address") or []
        if isinstance(address, list) and address:
            key = normalized_address(
                [value for value in address if isinstance(value, str)]
            )
            if key:
                addresses[key] = row_id
    return ids, names, locals_map, addresses


def validate_public_collisions(payloads):
    public = load_json(PUBLIC_INDEX)
    public_rows = public.get("rows") or []
    if not isinstance(public_rows, list):
        raise ValueError("public directory rows are malformed")
    parent_ids = {row.get("id") for row in public_rows}
    missing = set(payloads) - parent_ids
    if missing:
        raise ValueError("unknown public parent ids: %s" %
                         ", ".join(sorted(missing)))

    branches = public.get("branches") or {}
    if not isinstance(branches, dict):
        raise ValueError("public branch manifest is malformed")
    branch_rows = []
    for parent in sorted(PUBLIC_PARENTS):
        branch_spec = branches.get(parent)
        if not isinstance(branch_spec, dict):
            raise ValueError("public parent lacks branch manifest: %s" % parent)
        expected_url = "/data/directory/%s.v1.json" % parent
        if branch_spec.get("url") != expected_url:
            raise ValueError("public parent points at unexpected branch: %s" %
                             parent)
        path = ROOT / expected_url.lstrip("/")
        branch = load_json(path)
        if (branch.get("v") != 1 or branch.get("parent") != parent or
                not isinstance(branch.get("rows"), list)):
            raise ValueError("existing public branch is malformed: %s" % parent)
        rows = branch["rows"]
        if branch_spec.get("count") != len(rows):
            raise ValueError("public branch count differs from manifest: %s" %
                             parent)
        actual_countries = sorted({row.get("country") for row in rows})
        manifest_countries = branch_spec.get("countries")
        if manifest_countries is None and branch_spec.get("country"):
            manifest_countries = [branch_spec["country"]]
        if sorted(manifest_countries or []) != actual_countries:
            raise ValueError("public branch countries differ from manifest: %s" %
                             parent)
        branch_rows.extend(rows)

    proposed = flattened(payloads)
    existing = public_rows + branch_rows
    existing_by_id = {row.get("id"): row for row in existing if row.get("id")}
    existing_ids, existing_names, existing_locals, existing_addresses = (
        collision_maps(existing)
    )
    proposed_ids = {row["id"] for row in proposed}
    existing_target_ids = {
        row.get("id") for row in branch_rows
        if row.get("country") in COUNTRIES
    }
    unexpected = existing_target_ids - proposed_ids
    if unexpected:
        raise ValueError("unreconciled existing target-country rows: %s" %
                         ", ".join(sorted(unexpected)))
    for row in proposed:
        row_id = row["id"]
        if row_id in existing_ids:
            if existing_by_id[row_id] != row:
                raise ValueError("public id collides with different row: %s" %
                                 row_id)
            continue
        name_key = row["name"].casefold().strip()
        if name_key in existing_names:
            raise ValueError("public name collision: %s and %s" %
                             (existing_names[name_key], row_id))
        local_key = (row["country"], row["local"].casefold().strip())
        if local_key in existing_locals:
            raise ValueError("public local-name collision: %s and %s" %
                             (existing_locals[local_key], row_id))
        address = row.get("address") or []
        address_key = normalized_address(address) if address else ""
        if address_key and address_key in existing_addresses:
            raise ValueError("public address collision: %s and %s" %
                             (existing_addresses[address_key], row_id))


def validate_candidate_ledgers(payloads):
    published_ids = {row["id"] for row in flattened(payloads)}
    all_candidate_ids = set()
    for country, path in CANDIDATE_LEDGERS.items():
        ledger = load_json(path)
        if (ledger.get("v") != 1 or ledger.get("country") != country or
                ledger.get("checked") != CHECKED):
            raise ValueError("%s candidate ledger header is stale" %
                             COUNTRY_NAMES[country])
        expected = EXPECTED_COUNTRY_SUMMARIES[country]
        if ledger.get("published_summary") != expected:
            raise ValueError("%s candidate ledger total is out of sync" %
                             COUNTRY_NAMES[country])
        if published_summary(payloads, country) != expected:
            raise ValueError("%s module summary is out of sync" %
                             COUNTRY_NAMES[country])
        for key in ("candidates", "exclusions", "official_jurisdiction_audit"):
            if not isinstance(ledger.get(key), list) or not ledger[key]:
                raise ValueError("%s candidate ledger lacks %s" %
                                 (COUNTRY_NAMES[country], key))
            for offset, item in enumerate(ledger[key]):
                if not isinstance(item, dict):
                    raise ValueError("%s %s item %d is malformed" %
                                     (COUNTRY_NAMES[country], key, offset))
                bounded_https(
                    item.get("sources"), "%s %s item %d" %
                    (COUNTRY_NAMES[country], key, offset)
                )
        candidate_ids = [item.get("candidate_id")
                         for item in ledger["candidates"]]
        if any(not value or not re.fullmatch(r"[a-z0-9-]+", value)
               for value in candidate_ids):
            raise ValueError("%s candidate ledger carries invalid id" %
                             COUNTRY_NAMES[country])
        if len(candidate_ids) != len(set(candidate_ids)):
            raise ValueError("%s candidate ledger has duplicate ids" %
                             COUNTRY_NAMES[country])
        if all_candidate_ids.intersection(candidate_ids):
            raise ValueError("candidate id occurs in more than one ledger")
        all_candidate_ids.update(candidate_ids)
        if published_ids.intersection(candidate_ids):
            raise ValueError("candidate id duplicates a published id")
        rendered = json.dumps(ledger, ensure_ascii=False)
        if any(mark in rendered for mark in FORBIDDEN):
            raise ValueError("%s ledger has forbidden punctuation" %
                             COUNTRY_NAMES[country])
    if published_summary(payloads) != EXPECTED_SUMMARY:
        raise ValueError("combined module summary is out of sync")


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        validate_public_collisions(payloads)
        validate_candidate_ledgers(payloads)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Costa Rica, Panama, Nicaragua: %s" % exc,
              file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        totals = published_summary(payloads)
        print(
            "Costa Rica, Panama, Nicaragua: %d current unique worship bodies "
            "across %d canonical branches; CR %d, PA %d, NI %d; %d with "
            "email, %d with phone, %d with body-owned site; %d public email "
            "values and %d public phone values" %
            (
                totals["worship_bodies"], len(payloads),
                EXPECTED_COUNTRY_TOTALS["CR"], EXPECTED_COUNTRY_TOTALS["PA"],
                EXPECTED_COUNTRY_TOTALS["NI"], totals["email_bodies"],
                totals["phone_bodies"], totals["body_owned_sites"],
                totals["public_email_values"], totals["public_phone_values"],
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
