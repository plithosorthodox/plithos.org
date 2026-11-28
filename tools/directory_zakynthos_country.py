#!/usr/bin/env python3
"""Validate exact current Zakynthos and Strofades worship bodies.

This module stays independent of the shared directory aggregator until its
regional tranche is integrated.

    python tools/directory_zakynthos_country.py --check
    python tools/directory_zakynthos_country.py --check-live
    python tools/directory_zakynthos_country.py --dump
"""

import argparse
from collections import Counter
import hashlib
import html
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import urlparse
from urllib.request import Request, urlopen


CHECKED = "2026-11-28"
PARENT = "gr-zakynthos"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" / "zakynthos_country.json"
)
PUBLIC_DIRECTORY = ROOT / "data" / "directory.v1.json"

RECOGNITION_2015 = (
    "https://ia37rg02wpsa01.blob.core.windows.net/fek/02/2015/"
    "20150202336.pdf"
)
RECOGNITION_2015_SHA256 = (
    "465e63fd3324c0b272d38c47c4334c975bbb21f8fa2e2e856410691960b431a7"
)
CORRECTION_2015 = (
    "https://ia37rg02wpsa01.blob.core.windows.net/fek/02/2015/"
    "20150202508.pdf"
)
CORRECTION_2015_SHA256 = (
    "537b9256ad0922fc497fea7339488d8578bcce89d0607acfc1026c6ccc1335fb"
)
CURRENT_ROSTER_2020 = (
    "https://ia37rg02wpsa01.blob.core.windows.net/fek/02/2020/"
    "20200201308.pdf"
)
CURRENT_ROSTER_2020_SHA256 = (
    "fbd071583c36929ca2238f3f150c0db0b8318ddc7e12f188f1ce229211e151f6"
)
ANAPHONITRIA_ACT_2020 = (
    "https://ecclesiagreece.gr/greek/press/ekklisia/2020_noembrios.pdf"
)
ANAPHONITRIA_ACT_2020_SHA256 = (
    "d6a46912a59f9161d5fd4fd3211462d62751c762ce754650fffd0f3c968ae620"
)
COMPARATIVE_PARISH_TABLE = (
    "https://www.ecclesiagreece.gr/greek/holysynod/commitees/relations/"
    "thesmiko_plaisio_paideias.pdf"
)
COMPARATIVE_PARISH_TABLE_SHA256 = (
    "6ba91a1682f2c861ef63ad728d3b058929122847793116643e264010091d79ac"
)
CHURCH_PROFILE = (
    "https://www.ecclesiagreece.gr/ecclesiajoomla/index.php/el/"
    "metropoleis/zakynthou-kai-strophadon"
)
DIOCESAN_SITE = "https://www.imzante.gr/"
STROFADES_PAGE = "https://www.imzante.gr/?page_id=497"
STROFADES_ISLAND_PAGE = "https://www.imzante.gr/?page_id=486"
SAINT_GEORGE_PAGE = "https://www.imzante.gr/?page_id=548"
SPELAIOTISSA_PAGE = "https://www.imzante.gr/?page_id=551"
FORERUNNER_PAGE = "https://www.imzante.gr/?page_id=553"
ELEFTHEROTRIA_PAGE = "https://www.imzante.gr/?page_id=555"
ANAPHONITRIA_PAGE = "https://www.imzante.gr/?page_id=557"
HOLY_WEEK_PAGE = "https://www.imzante.gr/?page_id=434"
OFFICE_PAGE = "https://www.imzante.gr/?page_id=129"
BANATO_SITE = "https://www.nyxthimeron.com/"


# Current 2020 sequence. The fuller 2015 identities are retained where the
# current table abbreviates a dedication without changing the body.
# Dedication | locality | English dedication | English locality.
PARISH_SOURCE = r"""
Κυρίας των Αγγέλων|Αγαλάς|Our Lady of the Angels|Agalas
Αγίου Δημητρίου|Άγιος Δημήτριος|Saint Demetrius|Agios Dimitrios
Αγίου Δημητρίου Δράκα|Δράκα|Saint Demetrius at Drakas|Drakas
Αγίου Κηρύκου|Άγιος Κήρυκος|Saint Cyricus|Agios Kirykos
Αγίου Λέοντος|Άγιος Λέων|Saint Leo|Agios Leon
Αγίων Πάντων|Άγιοι Πάντες|All Saints|Agioi Pantes
Αγίου Θύρσου|Αλυκανάς|Saint Thyrsos|Alykanas
Αγίου Νικολάου|Αμπελόκηποι|Saint Nicholas|Ampelokipoi
Υπεραγίας Θεοτόκου Αναφωνητρίας|Αναφωνήτρια|Panagia Anaphonitria|Anaphonitria
Αγίου Ευσταθίου|Αργάσι|Saint Eustathios|Argasi
Υπεραγίας Θεοτόκου|Βανάτο|Panagia|Banato
Αγίου Νικολάου Κουκουναρίας|Κουκουναρία Βανάτου|Saint Nicholas at Koukounaria|Koukounaria, Banato
Αγίου Γεωργίου|Βασιλικός|Saint George|Vasilikos
Αγίου Δημητρίου|Άνω Βολίμες|Saint Demetrius|Ano Volimes
Αγίας Παρασκευής|Βολίμες|Saint Paraskevi|Volimes
Αγίου Σπυρίδωνος|Κάτω Βολίμες|Saint Spyridon|Kato Volimes
Κοιμήσεως της Θεοτόκου|Βουγιάτο|Dormition of the Theotokos|Vougiato
Μεταμορφώσεως του Σωτήρος|Γαϊτάνι|Transfiguration of the Savior|Gaitani
Αγίου Ιωάννου Προδρόμου|Γαλάρο|Saint John the Forerunner|Galaro
Αγίου Νικολάου|Άνω Γερακαρίο|Saint Nicholas|Ano Gerakario
Ευαγγελισμού της Θεοτόκου|Κάτω Γερακαρίο|Annunciation of the Theotokos|Kato Gerakario
Αγίας Τριάδος|Μέσο Γερακαρίο|Holy Trinity|Meso Gerakario
Προφήτου Ηλία|Γύρι|Prophet Elijah|Gyri
Αγίου Νικολάου|Έξω Χώρα|Saint Nicholas|Exo Chora
Αγίου Νικολάου Καμπίου|Καμπί|Saint Nicholas at Kampi|Kampi
Αγίου Γερασίμου Αγίας Βαρβάρας|Ζάκυνθος|Saint Gerasimos and Saint Barbara|Zakynthos
Αγίου Λαζάρου|Ζάκυνθος|Saint Lazarus|Zakynthos
Αγίου Νικολάου των Ξένων|Ζάκυνθος|Saint Nicholas of the Foreigners|Zakynthos
Αγίας Τριάδος|Ζάκυνθος|Holy Trinity|Zakynthos
Αγίου Χαραλάμπους|Ζάκυνθος|Saint Charalambos|Zakynthos
Αναλήψεως|Ζάκυνθος|Ascension of the Lord|Zakynthos
Υπεραγίας Θεοτόκου Φανερωμένης|Ζάκυνθος|Panagia Phaneromene|Zakynthos
Υπεραγίας Θεοτόκου Σγουροπουλιάς|Καλαμάκι|Panagia Sgouropoulia|Kalamaki
Υπεραγίας Θεοτόκου του Βράχου|Καλλιθέα|Panagia of the Rock|Kallithea
Παντοκράτορος|Καλλιπάδο|Christ Pantocrator|Kallipado
Αγίου Γεωργίου Χουρχουλιδίου|Χουρχουλίδι Καλλιπάδου|Saint George at Chourchoulidi|Chourchoulidi, Kallipado
Υπεραγίας Θεοτόκου Κατασταρίου|Καταστάρι|Panagia|Katastari
Αγίου Ιωάννου Θεολόγου Κατασταρίου|Χαρτάτα Κατασταρίου|Saint John the Theologian|Chartata, Katastari
Υπεραγίας Θεοτόκου Κεριωτίσσης|Κερί|Panagia Keriotissa|Keri
Αγίου Νικολάου|Κοιλιωμένος|Saint Nicholas|Koiliomenos
Αγίας Παρασκευής|Κυψέλη|Saint Paraskevi|Kypseli
Υπεραγίας Θεοτόκου|Λαγκαδάκια|Panagia|Lagkadakia
Μεταμορφώσεως του Σωτήρος|Λαγόποδο|Transfiguration of the Savior|Lagopodo
Υπεραγίας Θεοτόκου Φανερωμένης|Λιθακιά|Panagia Phaneromene|Lithakia
Αγίου Ιωάννου Θεολόγου|Λούχα|Saint John the Theologian|Loucha
Αγίας Μαρίας Μαγδαληνής|Μαριές|Saint Mary Magdalene|Maries
Αγίων Τιμοθέου και Μαύρας|Μαχαιράδο|Saints Timothy and Maura|Machairado
Αγίου Νικολάου|Μουζάκι|Saint Nicholas|Mouzaki
Υπεραγίας Θεοτόκου Βιγλατσούρας|Αγριλιά Μουζακίου|Panagia Viglatsoura|Agrilia, Mouzaki
Ζωοδόχου Πηγής|Μπόχαλη|Life-giving Spring|Bochali
Ταξιαρχών|Ορθωνιές|Holy Archangels|Orthonies
Υπεραγίας Θεοτόκου|Παντοκράτωρ|Panagia|Pantokrator
Αγίας Βαρβάρας|Πηγαδάκια|Saint Barbara|Pigadakia
Υπεραγίας Θεοτόκου|Πλάνος|Panagia|Planos
Ζωοδόχου Πηγής|Ρωμήρι|Life-giving Spring|Romiri
Αγίου Νικολάου|Σαρακηνάδο|Saint Nicholas|Sarakinado
Υπεραγίας Θεοτόκου Αναφωνητρίας|Σκουληκάδο|Panagia Anaphonitria|Skoulikado
Αγίου Νικολάου|Τραγάκι|Saint Nicholas|Tragaki
Αγίας Μαρίνας|Αγία Μαρίνα Φαγιά|Saint Marina|Agia Marina, Fagia
Αγίου Νικολάου|Φιολήτι|Saint Nicholas|Fioliti
"""


MONASTIC_BODIES = [
    {
        "local": (
            "Ιερά Μονή Μεταμορφώσεως Στροφάδων και "
            "Αγίου Διονυσίου Ζακύνθου"
        ),
        "name": (
            "Transfiguration of the Savior Monastery of the "
            "Strofades and Saint Dionysios in Zakynthos"
        ),
        "seat": "Zakynthos",
        "rank": "Monastery",
        "phones": [
            "2695042859", "2695028683", "2695041244",
            "2695029858", "2695048422", "2695043036",
            "2695045578", "2695043805", "2695044126",
        ],
        "sources": [CHURCH_PROFILE, STROFADES_PAGE],
    },
    {
        "local": "Ιερά Μονή Αγίου Γεωργίου Κρημνών",
        "name": "Saint George of the Cliffs Monastery",
        "seat": "Volimes",
        "rank": "Monastery",
        "phones": ["2695031298"],
        "sources": [CHURCH_PROFILE, SAINT_GEORGE_PAGE],
    },
    {
        "local": "Ιερά Μονή Υπεραγίας Θεοτόκου Σπηλαιωτίσσης",
        "name": "Panagia Spilaiotissa Monastery",
        "seat": "Orthonies",
        "rank": "Monastery",
        "phones": ["2695031218"],
        "sources": [CHURCH_PROFILE, SPELAIOTISSA_PAGE],
    },
    {
        "local": "Ιερά Μονή Αγίου Ιωάννου Προδρόμου Λαγκάδας",
        "name": "Saint John the Forerunner Monastery at Lagkada",
        "seat": "Chartata, Katastari",
        "rank": "Monastery",
        "phones": ["2695083442"],
        "sources": [CHURCH_PROFILE, FORERUNNER_PAGE],
    },
    {
        "local": (
            "Ιερό Γυναικείο Ησυχαστήριο Υπεραγίας Θεοτόκου "
            "Ελευθερωτρίας Λαγοπόδου"
        ),
        "name": "Panagia Eleftherotria Women's Hermitage at Lagopodo",
        "seat": "Lagopodo",
        "rank": "Hermitage",
        "phones": ["2695092226"],
        "sources": [CHURCH_PROFILE, ELEFTHEROTRIA_PAGE],
    },
]


def slug(value):
    value = unicodedata.normalize("NFKD", value).encode(
        "ascii", "ignore"
    ).decode("ascii").lower()
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value or "body"


def unicase(value):
    value = unicodedata.normalize("NFD", value).casefold()
    return "".join(
        char for char in value if unicodedata.category(char) != "Mn"
    )


def parse_parishes():
    rows = []
    for number, raw in enumerate(PARISH_SOURCE.strip().splitlines(), 1):
        dedication, locality, english_dedication, seat = raw.split("|", 3)
        rows.append((number, dedication, locality, english_dedication, seat))
    if len(rows) != 60:
        raise ValueError("expected 60 parishes in the current 2020 roster")
    return rows


def build_rows():
    rows = []
    for number, dedication, locality, english_dedication, seat in parse_parishes():
        rank = "Parish Church"
        name = "%s Parish Church in %s" % (english_dedication, seat)
        local = "Ενοριακός Ιερός Ναός %s %s" % (dedication, locality)
        if number == 28:
            rank = "Metropolitan Cathedral"
            name = (
                "Saint Nicholas of the Foreigners Metropolitan Cathedral "
                "in Zakynthos"
            )
            local = (
                "Ιερός Μητροπολιτικός Ναός "
                "Αγίου Νικολάου των Ξένων Ζακύνθου"
            )
        sources = [
            RECOGNITION_2015,
            CORRECTION_2015,
            CURRENT_ROSTER_2020,
        ]
        item = {
            "id": "gr-zakynthos-%03d-%s" % (number, slug(name)),
            "parent": PARENT,
            "kind": "parish",
            "rank": rank,
            "name": name,
            "local": local,
            "seat": seat,
            "country": "GR",
            "sources": sources,
        }
        if number == 11:
            item.update({
                "site": BANATO_SITE,
                "emails": ["pakapodistrias@gmail.com"],
                "contact_sources": [BANATO_SITE],
                "contact_checked": CHECKED,
            })
            item["sources"] = [
                RECOGNITION_2015,
                CURRENT_ROSTER_2020,
                BANATO_SITE,
            ]
        rows.append(item)

    for detail in MONASTIC_BODIES:
        number = len(rows) + 1
        item = {
            "id": "gr-zakynthos-%03d-%s" % (
                number, slug(detail["name"])
            ),
            "parent": PARENT,
            "kind": "monastery",
            "rank": detail["rank"],
            "name": detail["name"],
            "local": detail["local"],
            "seat": detail["seat"],
            "country": "GR",
            "phones": list(detail["phones"]),
            "sources": list(detail["sources"]),
            "contact_sources": list(detail["sources"]),
            "contact_checked": CHECKED,
        }
        if number <= 64:
            item["sources"].insert(0, RECOGNITION_2015)
            item["contact_sources"] = list(detail["sources"])
        rows.append(item)
    return rows


ROWS = build_rows()
ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {
    row["seat"]: row["seat"] for row in ROWS if row.get("seat")
}


EXPECTED_TOTAL = 65
EXPECTED_OWNER_COUNTS = {PARENT: 65}
EXPECTED_KINDS = {"monastery": 5, "parish": 60}
EXPECTED_RANKS = {
    "Hermitage": 1,
    "Metropolitan Cathedral": 1,
    "Monastery": 4,
    "Parish Church": 59,
}
EXPECTED_CONTACT_BODIES = 6
EXPECTED_PHONE_BODIES = 5
EXPECTED_PHONE_VALUES = 13
EXPECTED_EMAIL_BODIES = 1
EXPECTED_EMAIL_VALUES = 1
EXPECTED_SITE_BODIES = 1
EXPECTED_ADDRESS_BODIES = 0
EXISTING_PARENTS = {PARENT}
ALLOWED_HOSTS = {
    "ecclesiagreece.gr",
    "www.ecclesiagreece.gr",
    "ia37rg02wpsa01.blob.core.windows.net",
    "imzante.gr",
    "www.imzante.gr",
    "nyxthimeron.com",
    "www.nyxthimeron.com",
}
FORBIDDEN_PUNCTUATION = re.compile(
    r"[\u2013\u2014\u2015\u2018\u2019\u201c\u201d\ufffd]"
)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^\d{10}$")


def walk_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from walk_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from walk_strings(item)


def validate_url(value, label):
    parsed = urlparse(value)
    if parsed.scheme != "https" or parsed.netloc.casefold() not in ALLOWED_HOSTS:
        raise ValueError("%s has a non-competent URL: %s" % (label, value))


def clean(source):
    item = {
        key: value for key, value in source.items()
        if value not in (None, "", [])
    }
    item.setdefault("checked", CHECKED)
    sources = list(item.get("sources") or [])
    if not sources or len(sources) > 3:
        raise ValueError("%s must carry one to three sources" % item.get("id"))
    for source_url in sources:
        validate_url(source_url, item.get("id"))
    item["sources"] = sources
    item["cite"] = list(sources)
    contact_sources = list(item.get("contact_sources") or [])
    if contact_sources:
        for source_url in contact_sources:
            validate_url(source_url, item.get("id"))
            if source_url not in sources:
                raise ValueError("contact source is outside identity sources")
        if item.get("contact_checked") != CHECKED:
            raise ValueError("%s lacks a current contact check" % item.get("id"))
    if item.get("phones") or item.get("emails"):
        if not contact_sources:
            raise ValueError("%s lacks contact provenance" % item.get("id"))
    if item.get("site"):
        validate_url(item["site"], item.get("id"))
        if item["site"] not in sources:
            raise ValueError("%s site lacks source provenance" % item.get("id"))
    return item


def validate_public_collisions(rows):
    row_ids = {row["id"] for row in rows}
    public = json.loads(PUBLIC_DIRECTORY.read_text(encoding="utf-8"))
    root_rows = public.get("rows") or []
    root_ids = {row.get("id") for row in root_rows}
    if PARENT not in root_ids:
        raise ValueError("the Zakynthos parent is absent from the public directory")
    collisions = sorted(row_ids & root_ids)
    if collisions:
        raise ValueError("Zakynthos ids collide with public rows: %r" % collisions)
    expected_spec = {
        "url": "/data/directory/gr-zakynthos.v1.json",
        "count": len(rows),
        "country": "GR",
    }
    published_spec = (public.get("branches") or {}).get(PARENT)
    if published_spec is not None and published_spec != expected_spec:
        raise ValueError("the indexed Zakynthos branch differs from this module")
    branch_path = ROOT / "data" / "directory" / (PARENT + ".v1.json")
    if branch_path.exists():
        existing = json.loads(branch_path.read_text(encoding="utf-8"))
        expected = {
            "v": 1,
            "parent": PARENT,
            "rows": rows,
            "country": "GR",
        }
        if existing != expected:
            raise ValueError("the existing Zakynthos branch differs from this module")


def validate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if ledger.get("v") != 1 or ledger.get("countries") != ["GR"]:
        raise ValueError("Zakynthos candidate ledger metadata drifted")
    if ledger.get("checked") != CHECKED:
        raise ValueError("Zakynthos candidate ledger date drifted")
    expected_summary = {
        PARENT: 65,
        "total": 65,
        "recognized_parishes_2015": 60,
        "regulated_parishes_2020": 60,
        "recognized_monasteries_2015": 4,
        "current_male_monasteries": 4,
        "current_female_hermitages": 1,
        "current_monastic_bodies": 5,
        "contact_bodies": 6,
        "phone_bodies": 5,
        "public_phone_values": 13,
        "email_bodies": 1,
        "public_email_values": 1,
        "body_owned_sites": 1,
        "address_bodies": 0,
    }
    if ledger.get("published_summary") != expected_summary:
        raise ValueError("Zakynthos candidate ledger summary drifted")
    held_summary = ledger.get("held_summary") or {}
    if held_summary != {
            "candidate_records": 5,
            "exact_named_held_bodies": 2,
            "unbounded_candidate_groups": 3}:
        raise ValueError("Zakynthos held summary drifted")
    candidates = ledger.get("candidates")
    if not isinstance(candidates, list) or len(candidates) != 5:
        raise ValueError("Zakynthos candidate ledger must hold five records")
    if any(item.get("status") != "held" for item in candidates):
        raise ValueError("Zakynthos candidate records must remain held")
    if sum(item.get("held_count", 0) for item in candidates) != 2:
        raise ValueError("Zakynthos exact held body count drifted")
    if sum(bool(item.get("unbounded")) for item in candidates) != 3:
        raise ValueError("Zakynthos unbounded held group count drifted")
    for text in walk_strings(ledger):
        if FORBIDDEN_PUNCTUATION.search(text):
            raise ValueError("Zakynthos candidate ledger has forbidden punctuation")


def build():
    result = []
    ids = set()
    signatures = {}
    owner_counts = Counter()
    kind_counts = Counter()
    rank_counts = Counter()
    for source in ROWS:
        item = clean(source)
        row_id = item.get("id")
        parent = item.get("parent")
        if not row_id or row_id in ids:
            raise ValueError("duplicate or missing Zakynthos row id")
        if parent not in EXISTING_PARENTS:
            raise ValueError("%s has unknown parent %s" % (row_id, parent))
        if item.get("country") != "GR":
            raise ValueError("%s lacks the GR country code" % row_id)
        for field in ("kind", "rank", "name", "local", "seat"):
            if not item.get(field):
                raise ValueError("%s lacks %s" % (row_id, field))
        if not any("\u0370" <= char <= "\u03ff" for char in item["local"]):
            raise ValueError("%s lacks a Greek source name" % row_id)
        if any(FORBIDDEN_PUNCTUATION.search(text)
               for text in walk_strings(item)):
            raise ValueError("%s contains forbidden punctuation" % row_id)
        for email in item.get("emails") or []:
            if not EMAIL_RE.match(email):
                raise ValueError("%s carries an invalid email" % row_id)
        for phone in item.get("phones") or []:
            if not PHONE_RE.match(phone):
                raise ValueError("%s carries an invalid Greek phone" % row_id)
        signature = (parent, unicase(item["local"]), unicase(item["seat"]))
        if signature in signatures:
            raise ValueError("%s duplicates %s after normalization" % (
                row_id, signatures[signature]))
        signatures[signature] = row_id
        ids.add(row_id)
        owner_counts[parent] += 1
        kind_counts[item["kind"]] += 1
        rank_counts[item["rank"]] += 1
        result.append(item)
    if len(result) != EXPECTED_TOTAL:
        raise ValueError("expected %d bodies, found %d" % (
            EXPECTED_TOTAL, len(result)))
    if set(ENGLISH_NAMES) != ids or len(ENGLISH_NAMES) != EXPECTED_TOTAL:
        raise ValueError("Zakynthos English name coverage drifted")
    if set(ENGLISH_SEATS) != {
            item["seat"] for item in result if item.get("seat")}:
        raise ValueError("Zakynthos English seat coverage drifted")
    if dict(sorted(owner_counts.items())) != EXPECTED_OWNER_COUNTS:
        raise ValueError("Zakynthos parent totals drifted")
    if dict(sorted(kind_counts.items())) != EXPECTED_KINDS:
        raise ValueError("Zakynthos kind totals drifted")
    if dict(sorted(rank_counts.items())) != EXPECTED_RANKS:
        raise ValueError("Zakynthos rank totals drifted: %r" %
                         dict(sorted(rank_counts.items())))
    coverage = (
        sum(bool(item.get("phones") or item.get("emails") or item.get("site"))
            for item in result),
        sum(bool(item.get("phones")) for item in result),
        sum(len(item.get("phones") or []) for item in result),
        sum(bool(item.get("emails")) for item in result),
        sum(len(item.get("emails") or []) for item in result),
        sum(bool(item.get("site")) for item in result),
        sum(bool(item.get("address")) for item in result),
    )
    expected_coverage = (
        EXPECTED_CONTACT_BODIES, EXPECTED_PHONE_BODIES,
        EXPECTED_PHONE_VALUES, EXPECTED_EMAIL_BODIES,
        EXPECTED_EMAIL_VALUES, EXPECTED_SITE_BODIES,
        EXPECTED_ADDRESS_BODIES,
    )
    if coverage != expected_coverage:
        raise ValueError("Zakynthos contact coverage drifted: %r" % (coverage,))
    validate_public_collisions(result)
    validate_ledger()
    return {
        PARENT: {
            "v": 1,
            "parent": PARENT,
            "country": "GR",
            "rows": result,
        }
    }


def normalize_source_text(value):
    value = html.unescape(re.sub(r"<[^>]+>", " ", value))
    value = value.replace("\u00a0", " ")
    value = unicodedata.normalize("NFD", value)
    value = "".join(
        char for char in value if unicodedata.category(char) != "Mn"
    )
    return re.sub(r"\s+", " ", value).strip().casefold()


def fetch_source(url):
    request = Request(url, headers={
        "User-Agent": "Mozilla/5.0 Plithos directory source audit",
        "Connection": "close",
    })
    with urlopen(request, timeout=60) as response:
        if response.status >= 400:
            raise ValueError("%s returned HTTP %s" % (url, response.status))
        return (
            response.headers.get("Content-Type", "").lower(),
            response.read(),
        )


def assert_html_markers(url, markers, label):
    content_type, payload = fetch_source(url)
    if "html" not in content_type:
        raise ValueError("%s returned a non-HTML response" % label)
    text = normalize_source_text(payload.decode("utf-8", "replace"))
    for marker in markers:
        if normalize_source_text(marker) not in text:
            raise ValueError("%s source marker drifted: %s" % (label, marker))


def assert_pdf_hash(url, expected_hash, label):
    content_type, payload = fetch_source(url)
    accepted_types = ("application/pdf", "application/octet-stream")
    if (not any(kind in content_type for kind in accepted_types)
            or not payload.startswith(b"%PDF")):
        raise ValueError("%s is not a valid PDF" % label)
    if hashlib.sha256(payload).hexdigest() != expected_hash:
        raise ValueError("%s content drifted" % label)


def check_live_sources():
    assert_pdf_hash(
        RECOGNITION_2015, RECOGNITION_2015_SHA256,
        "2015 parish and monastery recognition roster")
    assert_pdf_hash(
        CORRECTION_2015, CORRECTION_2015_SHA256,
        "2015 correction of the canonical parent")
    assert_pdf_hash(
        CURRENT_ROSTER_2020, CURRENT_ROSTER_2020_SHA256,
        "2020 current parish roster")
    assert_pdf_hash(
        ANAPHONITRIA_ACT_2020, ANAPHONITRIA_ACT_2020_SHA256,
        "2020 Anaphonitria recognition act")
    assert_pdf_hash(
        COMPARATIVE_PARISH_TABLE, COMPARATIVE_PARISH_TABLE_SHA256,
        "Church of Greece comparative parish-count table")
    assert_html_markers(CHURCH_PROFILE, (
        "Ιερά Μητρόπολη Ζακύνθου και Στροφάδων",
        "Μεταμορφώσεως Στροφάδων και Αγ. Διονυσίου",
        "Αγ. Γεωργίου Κρημνών",
        "Υπεραγίας Θεοτόκου Σπηλαιωτίσσης",
        "Αγ. Ιωάννου Προδρόμου Λαγκάδας",
        "Υπεραγίας Θεοτόκου Ελευθερωτρίας Λαγοπόδου",
        "26950-42859", "26950-31298", "26950-31218",
        "26950-83442", "26950-92226",
    ), "current Church of Greece Zakynthos profile")
    assert_html_markers(DIOCESAN_SITE, (
        "Ιερά Μητρόπολις Ζακύνθου",
        "Νυχθημερόν (Ενορία Μπανάτου)",
        "Μονή Αναφωνήτριας (Σήμερα Ενοριακός Ναός)",
    ), "official diocesan site")
    assert_html_markers(STROFADES_PAGE, (
        "Η Μονή Αγίου Διονυσίου στην πόλη της Ζακύνθου",
        "26950 29858", "26950 28683", "26950 48422",
        "26950 43036", "26950 45578", "26950 43805",
        "26950 44126",
    ), "Strofades and Saint Dionysios monastery page")
    assert_html_markers(STROFADES_ISLAND_PAGE, (
        "Η Μονή στα νησιά Στροφάδια",
        "μεταφέρθηκε και η έδρα της Μονής των Στροφάδων",
        "στην πόλη της Ζακύνθου, όπου παραμένει μέχρι σήμερα",
    ), "Strofades island monastery page")
    assert_html_markers(SAINT_GEORGE_PAGE, (
        "Μονή Αγίου Γεωργίου στα Γκρεμνά", "26950 31298",
    ), "Saint George monastery page")
    assert_html_markers(SPELAIOTISSA_PAGE, (
        "Μονή Υπεραγίας Θεοτόκου Σπηλαιώτισσας", "2695031218",
    ), "Panagia Spilaiotissa monastery page")
    assert_html_markers(FORERUNNER_PAGE, (
        "Μονή Αγίου Ιωάννου Προδρόμου στη Λαγκάδα", "2695083442",
    ), "Saint John the Forerunner monastery page")
    assert_html_markers(ELEFTHEROTRIA_PAGE, (
        "Γυναικείο Ησυχαστήριο Ελευθερώτριας", "2695092226",
    ), "Panagia Eleftherotria hermitage page")
    assert_html_markers(ANAPHONITRIA_PAGE, (
        "Μονή Αναφωνήτριας (Σήμερα Ενοριακός Ναός)",
        "λειτουργεί ως Ενοριακός Ναός",
    ), "Anaphonitria current-status page")
    assert_html_markers(HOLY_WEEK_PAGE, (
        "Ιερό Ναό του Αγίου Νικολάου του Μώλου",
    ), "Saint Nicholas of the Mole worship-site source")
    assert_html_markers(OFFICE_PAGE, (
        "Τηλεφωνικό Κέντρο", "imzante@yahoo.gr",
        "Διεύθυνση Ιεράς Μητροπόλεως στο διαδίκτυο",
    ), "Metropolis office contact source")
    assert_html_markers(BANATO_SITE, (
        "e-περιοδικό της Ενορίας Μπανάτου εν Ζακύνθω",
        "pakapodistrias@gmail.com",
    ), "Banato parish site")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    parser.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    payload = build()
    if args.check_live:
        check_live_sources()
    if args.dump:
        json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    elif args.check or args.check_live:
        rows = payload[PARENT]["rows"]
        print(
            "Zakynthos directory check passed: "
            "%d rows, %d contact bodies, %d held exact bodies" % (
                len(rows),
                sum(bool(row.get("phones") or row.get("emails")
                         or row.get("site")) for row in rows),
                2,
            )
        )
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
