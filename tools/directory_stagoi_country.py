#!/usr/bin/env python3
"""Validate exact named Stagoi and Meteora bodies from official sources.

This module stays independent of the shared directory aggregator until its
regional tranche is integrated.

    python tools/directory_stagoi_country.py --check
    python tools/directory_stagoi_country.py --check-live
    python tools/directory_stagoi_country.py --dump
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
PARENT = "gr-stagoi"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" / "stagoi_country.json"
)
PUBLIC_DIRECTORY = ROOT / "data" / "directory.v1.json"

LEGAL_ROSTER = (
    "https://ecclesiagreece.gr/greek/press/ekklisia/2020_februarios.pdf"
)
LEGAL_ROSTER_SHA256 = (
    "c6779a02654b32be6545736e0540f1ca9c203d93cce646a6bbb14bad5e7c6931"
)
PARISH_PAGE = "https://www.imstagon.gr/mitropoli-m/enories"
PARISH_PAGE_2 = "https://www.imstagon.gr/mitropoli-m/enories?start=12"
MONASTERY_PAGE = "https://www.imstagon.gr/mitropoli-m/ieres-mones"
CATHEDRAL_SOURCE = (
    "https://www.imstagon.gr/our-news/enoriaka-nea/"
    "iero-sarantaleitourgo-stou-naoys-tis-kalampakas"
)
DIAVA_SITE = "https://www.inadd.net/"
GREAT_METEORON_SITE = "https://www.meteoromonastery.gr/"
MONASTERY_BASE = "https://www.imstagon.gr/mitropoli/ieres-mones/"


# Greek seat | English seat | Greek dedication | English dedication
#
# These 70 rows reproduce the complete parish regulation printed by the
# Church of Greece. The exact source abbreviations remain intact here.
PARISH_ROWS = r'''
ΚΑΛΑΜΠΑΚΑ|Kalampaka|ΑΓ. ΒΗΣΣΑΡΙΩΝΟΣ|Saint Bessarion
ΚΑΛΑΜΠΑΚΑ|Kalampaka|ΚΟΙΜ. ΘΕΟΤΟΚΟΥ|Dormition of the Theotokos
ΚΑΛΑΜΠΑΚΑ|Kalampaka|ΟΣΙΟΝ ΜΕΤΕΩΡΙΤΩΝ|Venerable Meteora Fathers
ΚΑΛΑΜΠΑΚΑ|Kalampaka|ΑΓ. ΚΩΝΣΤΑΝΤΙΝΟΥ & ΕΛΕΝΗΣ|Saints Constantine and Helen
ΑΓ. ΠΑΡΑΣΚΕΥΗ|Agia Paraskevi|ΑΓ. ΝΙΚΟΛΑΟΥ|Saint Nicholas
ΑΓ. ΘΕΟΔΩΡΟΙ|Agioi Theodoroi|ΑΓ. ΓΕΩΡΓΙΟΥ|Saint George
ΑΓ. ΔΗΜΗΤΡΙΟΣ|Agios Dimitrios|ΑΓ. ΔΗΜΗΤΡΙΟΥ|Saint Demetrius
ΑΓ. ΤΡΙΑΔΑ|Agia Triada|ΑΓ. ΤΡΙΑΔΟΣ|Holy Trinity
ΑΓΙΟΦΥΛΛΟ|Agiofyllo|ΑΓ. ΝΙΚΟΛΑΟΥ|Saint Nicholas
ΑΓΝΑΝΤΙΑ|Agnantia|ΑΓ. ΓΕΩΡΓΙΟΥ|Saint George
ΑΗΔΟΝΑ|Aidona|ΑΓ. ΠΑΡΑΣΚΕΥΗΣ|Saint Paraskevi
ΑΜΑΡΑΝΤΟΣ|Amarantos|ΑΓ. ΑΝΑΣΤΑΣΙΑΣ|Saint Anastasia
ΑΜΠΕΛΙΑ|Ampelia|ΑΓ. ΤΡΥΦΩΝΟΣ|Saint Tryphon
ΑΜΠΕΛΟΧΩΡΙ|Ampelochori|ΚΟΙΜ. ΘΕΟΤΟΚΟΥ|Dormition of the Theotokos
ΑΝΘΟΥΣΑ|Anthousa|ΑΓ. ΠΑΝΤΩΝ|All Saints
ΑΣΠΡΟΚΚΛΗΣΙΑ|Asprokklisia|ΑΓ. ΤΡΙΑΔΟΣ|Holy Trinity
ΑΥΡΑ|Avra|ΑΓ. ΑΘΑΝΑΣΙΟΥ|Saint Athanasius
ΑΧΕΛΙΝΑΔΑ|Achelinada|ΚΟΙΜ. ΘΕΟΤΟΚΟΥ|Dormition of the Theotokos
ΑΧΛΑΔΕΑ|Achladea|ΓΕΝ. ΘΕΟΤΟΚΟΥ|Nativity of the Theotokos
ΒΑΣΙΛΙΚΗ|Vasiliki|ΑΓ. ΝΙΚΟΛΑΟΥ|Saint Nicholas
ΒΛΑΧΑΒΑ|Vlachava|ΠΡΟΦ. ΗΛΙΟΥ|Prophet Elijah
ΒΥΤΟΥΜΑ|Vytouma|ΑΓ. ΝΙΚΟΛΑΟΥ|Saint Nicholas
ΓΑΒΡΟΣ|Gavros|ΚΟΙΜ. ΘΕΟΤΟΚΟΥ|Dormition of the Theotokos
ΓΕΡΑΚΑΡΙ|Gerakari|ΑΓ. ΓΕΩΡΓΙΟΥ|Saint George
ΓΛΥΚΟΜΗΛΙΑ|Glykomilia|ΚΟΙΜ. ΘΕΟΤΟΚΟΥ|Dormition of the Theotokos
ΔΙΑΒΑ|Diava|ΑΓ. ΔΗΜΗΤΡΙΟΥ|Saint Demetrius
ΕΛΑΦΙ|Elafi|ΤΙΜ. ΤΑΞΙΑΡΧΩΝ|Holy Archangels
ΘΕΟΠΕΤΡΑ|Theopetra|ΑΓ. ΑΘΑΝΑΣΙΟΥ|Saint Athanasius
ΘΕΟΤΟΚΟΣ|Theotokos|ΚΟΙΜ. ΘΕΟΤΟΚΟΥ|Dormition of the Theotokos
ΚΑΚΟΠΛΕΥΡΙ|Kakoplevri|ΑΓ. ΝΙΚΟΛΑΟΥ|Saint Nicholas
ΚΑΛΛΙΘΕΑ|Kallithea|ΑΓ. ΑΘΑΝΑΣΙΟΥ|Saint Athanasius
ΚΑΛΛΙΡΡΟΗ|Kallirroi|ΚΟΙΜ. ΘΕΟΤΟΚΟΥ|Dormition of the Theotokos
ΚΑΛΟΓΡΙΑΝΗ|Kalogriani|ΤΙΜ. ΠΡΟΔΡΟΜΟΥ|Saint John the Forerunner
ΚΑΛΟΜΟΙΡΑ|Kalomoira|ΚΟΙΜ. ΘΕΟΤΟΚΟΥ|Dormition of the Theotokos
ΚΑΛΟΧΩΡΙ|Kalochori|ΑΓ. ΝΙΚΟΛΑΟΥ|Saint Nicholas
ΚΑΣΤΑΝΕΑ|Kastanea|ΑΓ. ΓΕΩΡΓΙΟΥ|Saint George
ΚΑΣΤΡΑΚΙ|Kastraki|ΑΓ. ΝΙΚΟΛΑΟΥ|Saint Nicholas
ΚΑΤΑΦΥΤΟ|Katafyto|ΑΓ. ΝΙΚΟΛΑΟΥ|Saint Nicholas
ΚΛΕΙΝΟΣ|Kleinos|ΑΓ. ΠΑΡΑΣΚΕΥΗΣ|Saint Paraskevi
ΚΟΝΙΣΚΟΣ|Koniskos|ΑΓ. ΓΕΩΡΓΙΟΥ|Saint George
ΚΟΡΥΔΑΛΛΟΣ|Korydallos|ΑΓ. ΓΕΩΡΓΙΟΥ|Saint George
ΚΡΑΝΕΑ|Kranea|ΑΓ. ΔΗΜΗΤΡΙΟΥ|Saint Demetrius
ΚΡΥΑ ΒΡΥΣΗ|Krya Vrysi|ΑΓ. ΜΗΝΑ|Saint Menas
ΛΟΓΓΑ|Longa|ΑΓ. ΝΙΚΟΛΑΟΥ|Saint Nicholas
ΜΑΛΑΚΑΣΙ|Malakasi|ΑΓ. ΝΙΚΟΛΑΟΥ|Saint Nicholas
ΜΑΤΟΝΕΡΙ|Matoneri|ΚΟΙΜ. ΘΕΟΤΟΚΟΥ|Dormition of the Theotokos
ΜΕΓ. ΚΕΡΑΣΙΑ|Megali Kerasia|ΚΟΙΜ. ΘΕΟΤΟΚΟΥ|Dormition of the Theotokos
ΜΟΥΡΓΚΑΝΙ|Mourgani|ΑΓ. ΚΩΝ/ΝΟΥ|Saint Constantine
ΝΕΑ ΖΩΗ|Nea Zoi|ΑΓ. ΚΥΡΙΑΚΗΣ|Saint Kyriake
ΞΗΡΟΚΑΜΠΟΣ|Xirokampos|ΑΓ. ΧΑΡΑΛΑΜΠΟΥΣ|Saint Charalambos
ΟΞΥΝΕΙΑ|Oxyneia|ΑΓ. ΓΕΩΡΓΙΟΥ|Saint George
ΟΡΘΟΒΟΥΝΙ|Orthovouni|ΑΓ. ΠΑΡΑΣΚΕΥΗΣ|Saint Paraskevi
ΠΑΝΑΓΙΑ|Panagia|ΓΕΝ. ΘΕΟΤΟΚΟΥ|Nativity of the Theotokos
ΠΑΛΑΙΟΧΩΡΙ|Palaiochori|ΑΓ. ΒΗΣΣΑΡΙΩΝΟΣ|Saint Bessarion
ΠΕΡΙΣΤΕΡΑ|Peristera|ΑΓ. ΓΕΩΡΓΙΟΥ|Saint George
ΠΕΥΚΗ|Pefki|ΑΓ. ΝΙΚΟΛΑΟΥ|Saint Nicholas
ΠΟΛΥΘΕΑ|Polythea|ΠΑΝΑΓΙΑΣ ΦΑΝΕΡΩΜΕΝΗΣ|Panagia Faneromeni
ΣΑΡΑΚΙΝΑ|Sarakina|ΑΓ. ΑΘΑΝΑΣΙΟΥ|Saint Athanasius
ΣΚΕΠΑΡΙ|Skepari|ΑΓ. ΤΡΙΑΔΟΣ|Holy Trinity
ΣΠΑΘΑΔΕΣ|Spathades|ΑΓ. ΝΙΚΟΛΑΟΥ|Saint Nicholas
ΣΤΑΓΙΑΔΕΣ|Stagiades|ΕΙΣ. ΘΕΟΤΟΚΟΥ|Entry of the Theotokos into the Temple
ΣΤΕΦΑΝΙ|Stefani|ΑΓ. ΠΑΡΑΣΚΕΥΗΣ|Saint Paraskevi
ΤΡΙΦΥΛΛΙΑ|Trifyllia|ΑΓ. ΝΙΚΟΛΑΟΥ|Saint Nicholas
ΤΡΥΓΟΝΑ|Trygona|ΑΓ. ΑΘΑΝΑΣΙΟΥ|Saint Athanasius
ΦΛΑΜΠΟΥΡΕΣΙ|Flampouresi|ΑΓ. ΝΙΚΟΛΑΟΥ|Saint Nicholas
ΦΩΤΕΙΝΟ|Foteino|ΑΓ. ΓΕΩΡΓΙΟΥ|Saint George
ΧΑΛΙΚΙ|Chaliki|ΑΓ. ΠΑΡΑΣΚΕΥΗΣ|Saint Paraskevi
ΧΡΥΣΟΜΗΛΙΑ|Chrysomilia|ΑΓ. ΓΕΩΡΓΙΟΥ|Saint George
ΨΗΛΩΜΑ|Psiloma|ΑΓ. ΔΗΜΗΤΡΙΟΥ|Saint Demetrius
ΜΑΥΡΕΛΙ|Mavreli|ΚΟΙΜ. ΘΕΟΤΟΚΟΥ|Dormition of the Theotokos
'''


# The current diocesan profile pages publish these body-associated routes.
# Mobile numbers linked to the serving clergy remain associated with the
# exact body, but clergy names are not copied.
PARISH_CONTACTS = {
    ("ΚΑΛΑΜΠΑΚΑ", "ΚΟΙΜ. ΘΕΟΤΟΚΟΥ"): {
        "phones": ["6974362712"],
        "emails": ["panagiakalampakas@gmail.com"],
        "source": PARISH_PAGE,
    },
    ("ΑΓΙΟΦΥΛΛΟ", "ΑΓ. ΝΙΚΟΛΑΟΥ"): {
        "phones": ["6972819728"], "source": PARISH_PAGE,
    },
    ("ΜΑΥΡΕΛΙ", "ΚΟΙΜ. ΘΕΟΤΟΚΟΥ"): {
        "phones": ["6987783503"], "source": PARISH_PAGE,
    },
    ("ΚΑΛΟΧΩΡΙ", "ΑΓ. ΝΙΚΟΛΑΟΥ"): {
        "phones": ["6906491710"], "source": PARISH_PAGE,
    },
    ("ΟΞΥΝΕΙΑ", "ΑΓ. ΓΕΩΡΓΙΟΥ"): {
        "phones": ["6980147441"], "source": PARISH_PAGE,
    },
    ("ΑΧΕΛΙΝΑΔΑ", "ΚΟΙΜ. ΘΕΟΤΟΚΟΥ"): {
        "phones": ["6982405232"], "source": PARISH_PAGE,
    },
    ("ΔΙΑΒΑ", "ΑΓ. ΔΗΜΗΤΡΙΟΥ"): {
        "phones": ["2432023645", "6987081061"],
        "emails": ["ecclesia@inadd.net"],
        "site": DIAVA_SITE,
        "source": PARISH_PAGE,
    },
    ("ΜΑΤΟΝΕΡΙ", "ΚΟΙΜ. ΘΕΟΤΟΚΟΥ"): {
        "phones": ["6998137270"], "source": PARISH_PAGE,
    },
    ("ΚΟΝΙΣΚΟΣ", "ΑΓ. ΓΕΩΡΓΙΟΥ"): {
        "phones": ["6973460561"], "source": PARISH_PAGE,
    },
    ("ΑΓΝΑΝΤΙΑ", "ΑΓ. ΓΕΩΡΓΙΟΥ"): {
        "phones": ["6972914064"], "source": PARISH_PAGE,
    },
    ("ΚΑΣΤΑΝΕΑ", "ΑΓ. ΓΕΩΡΓΙΟΥ"): {
        "phones": ["6977542102"], "source": PARISH_PAGE,
    },
    ("ΠΑΝΑΓΙΑ", "ΓΕΝ. ΘΕΟΤΟΚΟΥ"): {
        "phones": ["6948041760", "6970913130"],
        "source": PARISH_PAGE_2,
    },
    ("ΑΥΡΑ", "ΑΓ. ΑΘΑΝΑΣΙΟΥ"): {
        "phones": ["6976217604"], "source": PARISH_PAGE_2,
    },
    ("ΚΑΛΑΜΠΑΚΑ", "ΑΓ. ΚΩΝΣΤΑΝΤΙΝΟΥ & ΕΛΕΝΗΣ"): {
        "phones": ["6983912620", "6981459828"],
        "source": PARISH_PAGE_2,
    },
    ("ΘΕΟΠΕΤΡΑ", "ΑΓ. ΑΘΑΝΑΣΙΟΥ"): {
        "phones": ["6977971875"], "source": PARISH_PAGE_2,
    },
    ("ΚΑΛΑΜΠΑΚΑ", "ΟΣΙΟΝ ΜΕΤΕΩΡΙΤΩΝ"): {
        "phones": ["2432022182"], "source": PARISH_PAGE_2,
    },
    ("ΣΚΕΠΑΡΙ", "ΑΓ. ΤΡΙΑΔΟΣ"): {
        "phones": ["6906491710"], "source": PARISH_PAGE_2,
    },
}


CURRENT_PROFILE_SOURCES = {
    ("ΠΕΡΙΣΤΕΡΑ", "ΑΓ. ΓΕΩΡΓΙΟΥ"): PARISH_PAGE,
    ("ΚΑΤΑΦΥΤΟ", "ΑΓ. ΝΙΚΟΛΑΟΥ"): PARISH_PAGE_2,
}
CURRENT_PROFILE_SOURCES.update({
    key: detail["source"] for key, detail in PARISH_CONTACTS.items()
})


MONASTERIES = [
    {
        "local": "ΙΕΡΑ ΜΟΝΗ ΡΟΥΣΑΝΟΥ - ΑΓΙΑΣ ΒΑΡΒΑΡΑΣ",
        "name": "Rousanou and Saint Barbara Monastery at Meteora",
        "seat": "Meteora",
        "phones": ["2432022649"],
        "profile": MONASTERY_BASE + "iera-moni-rousanou-agias-varvaras",
    },
    {
        "local": (
            "ΙΕΡΑ ΒΑΣΙΛΙΚΗ ΜΟΝΗ ΑΓΙΟΥ ΚΑΙ ΜΕΓΑΛΟΥ ΜΕΤΕΩΡΟΥ "
            "ΜΕΤΑΜΟΡΦΟΣΕΩΣ ΤΟΥ ΣΩΤΗΡΟΣ ΑΓΙΩΝ ΜΕΤΕΩΡΩΝ"
        ),
        "name": (
            "Royal Monastery of the Great Meteoron and the "
            "Transfiguration of the Savior at Meteora"
        ),
        "seat": "Meteora",
        "phones": ["2432022278"],
        "emails": ["info@meteoromonastery.gr"],
        "address": ["Τ.Θ. 15, Τ.Κ. 42200"],
        "site": GREAT_METEORON_SITE,
        "profile": (
            MONASTERY_BASE
            + "iera-vasiliki-moni-agiou-kai-megalou-meteorou-"
            "metamorfoseos-tou-sotiros-agion-meteoron"
        ),
    },
    {
        "local": "ΙΕΡΑ ΜΟΝΗ ΑΓΙΩΝ ΘΕΟΔΩΡΩΝ",
        "name": "Holy Theodores Monastery at Agioi Theodoroi",
        "seat": "Agioi Theodoroi",
        "phones": ["2432072716"],
        "emails": ["email.ieramoni.agtheodoron@hotmail.com"],
        "profile": MONASTERY_BASE + "iera-moni-agion-theodoron",
    },
    {
        "local": "ΙΕΡΑ ΜΟΝΗ ΑΓΙΩΝ ΠΑΝΤΩΝ - ΒΑΡΛΑΑΜ",
        "name": "All Saints Varlaam Monastery at Meteora",
        "seat": "Meteora",
        "phones": ["2432022277", "2432075386"],
        "profile": MONASTERY_BASE + "iera-moni-agion-panton-varlaam",
    },
    {
        "local": "ΙΕΡΑ ΜΟΝΗ ΑΓΙΟΥ ΝΙΚΟΛΑΟΥ ΑΝΑΠΑΥΣΑ",
        "name": "Saint Nicholas Anapafsas Monastery at Meteora",
        "seat": "Meteora",
        "phones": ["2432022375"],
        "profile": MONASTERY_BASE + "iera-moni-agiou-nikolaou-anapafsa",
    },
    {
        "local": "ΙΕΡΑ ΜΟΝΗ ΚΟΙΜΗΣΕΩΣ ΘΕΟΤΟΚΟΥ ΣΤΑΓΙΑΔΩΝ",
        "name": "Dormition of the Theotokos Monastery at Stagiades",
        "seat": "Stagiades",
        "phones": ["2432076575"],
        "profile": MONASTERY_BASE + "iera-moni-koimiseos-theotokou-stagiadon",
    },
    {
        "local": "ΙΕΡΑ ΜΟΝΗ ΑΓΙΑΣ ΤΡΙΑΔΟΣ",
        "name": "Holy Trinity Monastery at Meteora",
        "seat": "Meteora",
        "phones": ["2432022220"],
        "profile": MONASTERY_BASE + "iera-moni-agias-triados",
    },
    {
        "local": (
            "ΙΕΡΑ ΜΟΝΗ ΑΓΙΟΥ ΝΙΚΟΛΑΟΥ ΣΙΑΜΑΔΩΝ "
            "ΚΑΣΤΑΝΙΑ ΚΑΛΑΜΠΑΚΑΣ"
        ),
        "name": "Saint Nicholas of Siamades Monastery at Kastanea",
        "seat": "Kastanea",
        "phones": ["6982428834"],
        "profile": (
            MONASTERY_BASE
            + "iera-moni-agiou-nikolaou-siamadon-kastania-kalampakas"
        ),
    },
    {
        "local": "ΙΕΡΑ ΜΟΝΗ ΑΓΙΟΥ ΣΤΕΦΑΝΟΥ ΜΕΤΕΩΡΩΝ",
        "name": "Saint Stephen Monastery at Meteora",
        "seat": "Meteora",
        "phones": ["2432022279", "2432078322"],
        "profile": MONASTERY_BASE + "iera-moni-agiou-stefanou-meteoron",
    },
    {
        "local": "ΙΕΡΑ ΜΟΝΗ ΚΟΙΜΗΣΕΩΣ ΘΕΟΤΟΚΟΥ ΒΥΤΟΥΜΑ",
        "name": "Dormition of the Theotokos Monastery at Vytouma",
        "seat": "Vytouma",
        "phones": ["2431088382"],
        "emails": ["i.m.vytouma@gmail.com"],
        "profile": MONASTERY_BASE + "iera-moni-koimiseos-theotokou-vytouma",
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


def build_rows():
    rows = []
    parish_lines = PARISH_ROWS.strip().splitlines()
    if len(parish_lines) != 70:
        raise ValueError("expected 70 exact regulated parishes")
    seen = set()
    for number, raw in enumerate(parish_lines, 1):
        seat_local, seat, dedication_local, dedication = raw.split("|", 3)
        signature = (seat_local, dedication_local)
        if signature in seen:
            raise ValueError("duplicate regulated parish: %r" % (signature,))
        seen.add(signature)
        rank = "Parish Church"
        name = "%s Parish Church in %s" % (dedication, seat)
        local = "%s, %s" % (dedication_local, seat_local)
        sources = [LEGAL_ROSTER]
        if signature in CURRENT_PROFILE_SOURCES:
            sources.append(CURRENT_PROFILE_SOURCES[signature])
        if number == 1:
            rank = "Metropolitan Cathedral"
            name = "Saint Bessarion Metropolitan Cathedral in Kalampaka"
            local = (
                "Ιερός Μητροπολιτικός Ναός Αγίου "
                "Βησσαρίωνος Καλαμπάκας"
            )
            sources.append(CATHEDRAL_SOURCE)
        item = {
            "id": "gr-stagoi-%03d-%s" % (number, slug(name)),
            "parent": PARENT,
            "kind": "parish",
            "rank": rank,
            "name": name,
            "local": local,
            "seat": seat,
            "country": "GR",
            "sources": sources,
        }
        detail = PARISH_CONTACTS.get(signature)
        if detail:
            for field in ("phones", "emails", "site"):
                if detail.get(field):
                    item[field] = detail[field]
            if detail.get("site"):
                item["sources"].append(detail["site"])
            item["contact_sources"] = [detail["source"]]
            item["contact_checked"] = CHECKED
        rows.append(item)

    # The current Oxyneia profile states that the parish presently serves in
    # this second exact church because the regulated Saint George church has
    # structural problems. It is a current church, not a second parish.
    rows.append({
        "id": "gr-stagoi-071-dormition-theotokos-church-oxyneia",
        "parent": PARENT,
        "kind": "parish",
        "rank": "Church",
        "name": "Dormition of the Theotokos Church in Oxyneia",
        "local": "Ιερός Ναός Κοιμήσεως της Θεοτόκου Οξύνειας",
        "seat": "Oxyneia",
        "country": "GR",
        "sources": [PARISH_PAGE],
    })

    for detail in MONASTERIES:
        number = len(rows) + 1
        sources = [detail["profile"]]
        if detail.get("site"):
            sources.append(detail["site"])
        item = {
            "id": "gr-stagoi-%03d-%s" % (number, slug(detail["name"])),
            "parent": PARENT,
            "kind": "monastery",
            "rank": "Monastery",
            "name": detail["name"],
            "local": detail["local"],
            "seat": detail["seat"],
            "country": "GR",
            "phones": detail["phones"],
            "sources": sources,
            "contact_sources": [detail["profile"]],
            "contact_checked": CHECKED,
        }
        for field in ("emails", "address", "site"):
            if detail.get(field):
                item[field] = detail[field]
        if detail.get("site") and detail.get("emails"):
            item["contact_sources"].append(detail["site"])
        rows.append(item)
    return rows


ROWS = build_rows()
ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {
    row["seat"]: row["seat"] for row in ROWS if row.get("seat")
}


EXPECTED_TOTAL = 81
EXPECTED_OWNER_COUNTS = {PARENT: 81}
EXPECTED_KINDS = {"monastery": 10, "parish": 71}
EXPECTED_RANKS = {
    "Church": 1,
    "Metropolitan Cathedral": 1,
    "Monastery": 10,
    "Parish Church": 69,
}
EXPECTED_CONTACT_BODIES = 27
EXPECTED_PHONE_BODIES = 27
EXPECTED_PHONE_VALUES = 32
EXPECTED_EMAIL_BODIES = 5
EXPECTED_EMAIL_VALUES = 5
EXPECTED_SITE_BODIES = 2
EXPECTED_ADDRESS_BODIES = 1
EXISTING_PARENTS = {PARENT}
ALLOWED_HOSTS = {
    "ecclesiagreece.gr",
    "www.ecclesiagreece.gr",
    "imstagon.gr",
    "www.imstagon.gr",
    "inadd.net",
    "www.inadd.net",
    "meteoromonastery.gr",
    "www.meteoromonastery.gr",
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
        raise ValueError("the Stagoi parent is absent from the public directory")
    collisions = sorted(row_ids & root_ids)
    if collisions:
        raise ValueError("Stagoi ids collide with public rows: %r" % collisions)
    expected_spec = {
        "url": "/data/directory/gr-stagoi.v1.json",
        "count": len(rows),
        "country": "GR",
    }
    published_spec = (public.get("branches") or {}).get(PARENT)
    if published_spec is not None and published_spec != expected_spec:
        raise ValueError("the indexed Stagoi branch differs from this module")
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
            raise ValueError("the existing Stagoi branch differs from this module")


def validate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if ledger.get("v") != 1 or ledger.get("countries") != ["GR"]:
        raise ValueError("Stagoi candidate ledger metadata drifted")
    if ledger.get("checked") != CHECKED:
        raise ValueError("Stagoi candidate ledger date drifted")
    expected_summary = {
        PARENT: 81,
        "total": 81,
        "regulated_parishes": 70,
        "current_auxiliary_churches": 1,
        "current_monasteries": 10,
        "parish_kind_rows": 71,
        "monastery_kind_rows": 10,
        "contact_bodies": 27,
        "phone_bodies": 27,
        "public_phone_values": 32,
        "email_bodies": 5,
        "public_email_values": 5,
        "body_owned_sites": 2,
        "address_bodies": 1,
    }
    if ledger.get("published_summary") != expected_summary:
        raise ValueError("Stagoi candidate ledger summary drifted")
    held_summary = ledger.get("held_summary") or {}
    if held_summary != {
            "candidate_records": 5,
            "exact_named_held_bodies": 8,
            "unbounded_candidate_groups": 3}:
        raise ValueError("Stagoi held summary drifted")
    candidates = ledger.get("candidates")
    if not isinstance(candidates, list) or len(candidates) != 5:
        raise ValueError("Stagoi candidate ledger must hold five records")
    if any(item.get("status") != "held" for item in candidates):
        raise ValueError("Stagoi candidate records must remain held")
    for text in walk_strings(ledger):
        if FORBIDDEN_PUNCTUATION.search(text):
            raise ValueError("Stagoi candidate ledger has forbidden punctuation")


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
            raise ValueError("duplicate or missing Stagoi row id")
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
        raise ValueError("Stagoi English name coverage drifted")
    if set(ENGLISH_SEATS) != {
            item["seat"] for item in result if item.get("seat")}:
        raise ValueError("Stagoi English seat coverage drifted")
    if dict(sorted(owner_counts.items())) != EXPECTED_OWNER_COUNTS:
        raise ValueError("Stagoi parent totals drifted")
    if dict(sorted(kind_counts.items())) != EXPECTED_KINDS:
        raise ValueError("Stagoi kind totals drifted")
    if dict(sorted(rank_counts.items())) != EXPECTED_RANKS:
        raise ValueError("Stagoi rank totals drifted: %r" %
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
        raise ValueError("Stagoi contact coverage drifted: %r" % (coverage,))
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


def extract_joomla_emails(payload):
    text = html.unescape(payload.decode("utf-8", "replace"))
    result = set()
    for match in re.finditer(r"var addy_text[^=]*=\s*([^;]+);", text):
        pieces = re.findall(r"'([^']*)'", match.group(1))
        value = "".join(pieces)
        if EMAIL_RE.match(value):
            result.add(value)
    return result


def check_live_sources():
    content_type, payload = fetch_source(LEGAL_ROSTER)
    if "pdf" not in content_type or not payload.startswith(b"%PDF"):
        raise ValueError("2020 legal parish regulation is not a valid PDF")
    if hashlib.sha256(payload).hexdigest() != LEGAL_ROSTER_SHA256:
        raise ValueError("2020 legal parish regulation content drifted")

    assert_html_markers(PARISH_PAGE, (
        "ΙΕΡΟΣ ΒΥΖΑΝΤΙΝΟΣ ΝΑΟΣ ΚΟΙΜΗΣΕΩΣ ΤΗΣ ΘΕΟΤΟΚΟΥ ΚΑΛΑΜΠΑΚΑΣ",
        "Ι. ΝΑΟΣ ΑΓΙΟΥ ΔΗΜΗΤΡΙΟΥ ΔΙΑΒΑΣ",
        "Ι.Ν. ΑΓΙΟΥ ΓΕΩΡΓΙΟΥ ΚΑΣΤΑΝΕΑΣ",
        "6974362712", "6972819728", "6987783503", "6906491710",
        "6980147441", "6982405232", "24320 23645", "6987081061",
        "6998137270", "6973460561", "6972914064", "6977542102",
    ), "current parish profiles page one")
    assert_html_markers(PARISH_PAGE_2, (
        "Ι.Ν. ΓΕΝ. ΘΕΟΤΟΚΟΥ ΠΑΝΑΓΙΑΣ",
        "ΙΕΡΟΣ ΝΑΟΣ ΑΓΙΟΥ ΚΩΝΣΤΑΝΤΙΝΟΥ ΚΑΙ ΕΛΕΝΗΣ ΚΑΛΑΜΠΑΚΑΣ",
        "Ι. ΝΑΟΣ ΟΣΙΩΝ ΜΕΤΕΩΡΙΤΩΝ ΠΑΤΕΡΩΝ",
        "6948041760", "6970913130", "6976217604", "6983912620",
        "6981459828", "6977971875", "24320 22182", "6906491710",
    ), "current parish profiles page two")
    _, parish_payload = fetch_source(PARISH_PAGE)
    parish_emails = extract_joomla_emails(parish_payload)
    if not {"panagiakalampakas@gmail.com", "ecclesia@inadd.net"}.issubset(
            parish_emails):
        raise ValueError("current parish email routes drifted")
    assert_html_markers(CATHEDRAL_SOURCE, (
        "Ιερός Μητροπολιτικός Ναός Αγίου Βησσαρίωνος",
    ), "current cathedral notice")
    assert_html_markers(DIAVA_SITE, (
        "ΙΕΡΟΣ ΝΑΟΣ ΑΓΙΟΥ ΔΗΜΗΤΡΙΟΥ ΔΙΑΒΑΣ",
        "ΙΕΡΑ ΜΗΤΡΟΠΟΛΗ ΣΤΑΓΩΝ & ΜΕΤΕΩΡΩΝ",
    ), "Diava parish site")

    assert_html_markers(MONASTERY_PAGE, (
        "ΙΕΡΑ ΜΟΝΗ ΡΟΥΣΑΝΟΥ - ΑΓΙΑΣ ΒΑΡΒΑΡΑΣ",
        "ΙΕΡΑ ΜΟΝΗ ΑΓΙΩΝ ΘΕΟΔΩΡΩΝ",
        "ΙΕΡΑ ΜΟΝΗ ΑΓΙΩΝ ΠΑΝΤΩΝ - ΒΑΡΛΑΑΜ",
        "ΙΕΡΑ ΜΟΝΗ ΑΓΙΟΥ ΝΙΚΟΛΑΟΥ ΑΝΑΠΑΥΣΑ",
        "ΙΕΡΑ ΜΟΝΗ ΚΟΙΜΗΣΕΩΣ ΘΕΟΤΟΚΟΥ ΣΤΑΓΙΑΔΩΝ",
        "ΙΕΡΑ ΜΟΝΗ ΑΓΙΑΣ ΤΡΙΑΔΟΣ",
        "ΙΕΡΑ ΜΟΝΗ ΑΓΙΟΥ ΝΙΚΟΛΑΟΥ ΣΙΑΜΑΔΩΝ",
        "ΙΕΡΑ ΜΟΝΗ ΑΓΙΟΥ ΣΤΕΦΑΝΟΥ ΜΕΤΕΩΡΩΝ",
        "ΙΕΡΑ ΜΟΝΗ ΚΟΙΜΗΣΕΩΣ ΘΕΟΤΟΚΟΥ ΒΥΤΟΥΜΑ",
        "2432022649", "24320-22278", "24320-72716", "2432022277",
        "2432075386", "2432022375", "24320 76575", "24320 22220",
        "69824 28834", "2432022279", "2432078322", "24310 88382",
    ), "current monastery roster")
    _, monastery_payload = fetch_source(MONASTERY_PAGE)
    monastery_emails = extract_joomla_emails(monastery_payload)
    if not {
            "info@megalometeoro.gr",
            "email.ieramoni.agtheodoron@hotmail.com",
            "i.m.vytouma@gmail.com"}.issubset(monastery_emails):
        raise ValueError("diocesan monastery email routes drifted")

    for detail in MONASTERIES:
        content_type, profile_payload = fetch_source(detail["profile"])
        if "html" not in content_type:
            raise ValueError("%s returned a non-HTML response" % detail["name"])
        profile_text = normalize_source_text(
            profile_payload.decode("utf-8", "replace")
        )
        if normalize_source_text(detail["local"]) not in profile_text:
            raise ValueError("%s official title drifted" % detail["name"])
        profile_digits = re.sub(r"\D", "", profile_text)
        if detail["phones"][0] not in profile_digits:
            raise ValueError("%s official phone drifted" % detail["name"])
    assert_html_markers(GREAT_METEORON_SITE, (
        "ΙΕΡΑ ΒΑΣΙΛΙΚΗ ΜΟΝΗ ΑΓΙΟΥ ΚΑΙ ΜΕΓΑΛΟΥ ΜΕΤΕΩΡΟΥ",
        "24320-22278", "info@meteoromonastery.gr",
    ), "Great Meteoron body site")


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--check-live", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    payloads = build()
    if args.check_live:
        check_live_sources()
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print(
            "Stagoi and Meteora: %d exact named bodies; %d carry current "
            "public body-associated contact routes; 5 candidate records "
            "remain held" %
            (EXPECTED_TOTAL, EXPECTED_CONTACT_BODIES)
        )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Stagoi and Meteora: %s" % exc, file=sys.stderr)
        raise SystemExit(1)
