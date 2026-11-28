#!/usr/bin/env python3
"""Validated current Eastern Orthodox directory fragments for Venezuela.

Only bodies supported by a competent current Church source are emitted.
Older, proposed, duplicated, noncanonical, and otherwise unverified leads
remain in the companion candidate ledger.

    python tools/directory_venezuela.py --check
    python tools/directory_venezuela.py --dump
"""

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "venezuela.json"
PUBLIC_INDEX = ROOT / "data" / "directory.v1.json"
PUBLIC_BRANCHES = {
    parent: ROOT / "data" / "directory" / (parent + ".v1.json")
    for parent in (
        "ep-mexico",
        "an-mexico",
        "ru-south-america-rocor",
        "romanian-americas",
        "sr-buenos-aires",
    )
}
PUBLIC_BRANCH_URLS = {
    parent: "/data/directory/%s.v1.json" % parent
    for parent in PUBLIC_BRANCHES
}

EP_CURRENT = (
    "https://arzobispado.org/church-directory/"
    "church-directory-ecclesiastical-region-of-caracas-and-venezuela/"
)
EP_PATRIARCHATE = "https://ec-patr.org/entities/iera-mitropoli-meksikoy/"

ANTIOCH_PARISHES = (
    "https://iglesiaortodoxa.org.mx/informacion/arquidiocesis/"
    "parroquias/venezuela/"
)
ANTIOCH_CLERGY = (
    "https://iglesiaortodoxa.org.mx/informacion/arquidiocesis/el-clero/"
)
ANTIOCH_NEWS = (
    "https://iglesiaortodoxa.org.mx/informacion/category/novedades/"
)

ROCOR_DIRECTORY = "https://directory.synod.com/listings/"
ROCOR_CLERGY = "https://directory.synod.com/clergy"
ROCOR_MARACAY = (
    "https://directory.synod.com/listing/571/sts-peter-and-paul-church/"
)
ROCOR_VALENCIA = (
    "https://directory.synod.com/listing/572/"
    "church-of-the-mother-of-god-of-the-sign/"
)
ROCOR_CARACAS_CATHEDRAL = (
    "https://directory.synod.com/listing/573/cathedral-of-st-nicholas/"
)
ROCOR_CARACAS_DORMITION = (
    "https://directory.synod.com/listing/574/dormition-church/"
)
ROCOR_CARACAS_PROTECTION = (
    "https://directory.synod.com/listing/575/"
    "holy-virgin-protection-church/"
)
ROCOR_BARQUISIMETO = (
    "https://directory.synod.com/listing/576/st-nicholas-church/"
)

ROMANIAN_SITE = "https://iglesiaortodoxarumana.org/venezuela/"
ROMANIAN_CONTACT = "https://iglesiaortodoxarumana.org/venezuela/contact/"
ROMANIAN_DIRECTORY = (
    "https://www.mitropolia.us/index.php/en/structure/parish-directory/"
    "343-sts-constantine-and-helen-romanian-orthodox-church-caracas-"
    "venezuela"
)
ROMANIAN_CLERGY = "https://mitropolia.us/index.php/en/structure/clergy"

SERBIAN_DIOCESE = "https://www.iglesiaortodoxaserbiasca.org/diocesis"
SERBIAN_DIRECTORY = (
    "https://www.iglesiaortodoxaserbiasca.org/_files/ugd/"
    "e8757a_bcd3fd85dc81441196589a1b3065f8bd.pdf"
)


def body(row_id, parent, name, local, seat, rank, dedication, sources,
         address=None, site=None, emails=None, phones=None,
         contact_sources=None):
    row = {
        "id": row_id,
        "parent": parent,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "VE",
        "checked": CHECKED,
        "sources": sources,
    }
    if dedication:
        row["dedication"] = dedication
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
        row["contact_sources"] = contact_sources or sources
    return row


EP_ROWS = [
    body(
        "ve-ep-caracas-dormition-theotokos", "ep-mexico",
        "Dormition of the Theotokos Greek Orthodox Church in Caracas",
        "Santa Iglesia Ortodoxa Griega de la Dormición de la Theotokos",
        "Caracas", "Church", "Dormition of the Theotokos",
        [EP_CURRENT, EP_PATRIARCHATE],
        ["Avenida Los Mangos No. 71, La Florida",
         "Caracas, Municipio Libertador, Venezuela"],
        emails=["salvador.kolevris@gmail.com"],
        phones=["+58 422 150 1204", "+58 212 730 4765"],
        contact_sources=[EP_CURRENT],
    ),
    body(
        "ve-ep-valencia-nicholas", "ep-mexico",
        "Saint Nicholas Greek Orthodox Church in Valencia",
        "Iglesia Ortodoxa Griega de San Nicolás", "Valencia", "Church",
        "Saint Nicholas", [EP_CURRENT, EP_PATRIARCHATE],
        ["Callejón Mañongo 165-72, junto al Círculo Cubano-Venezolano",
         "Valencia, Carabobo, Venezuela"],
        emails=["soazevangelo@yahoo.com"], phones=["+58 412 845 3472"],
        contact_sources=[EP_CURRENT],
    ),
    body(
        "ve-ep-barquisimeto-george", "ep-mexico",
        "Saint George Greek Orthodox Church in Barquisimeto",
        "Iglesia Ortodoxa Griega de San Jorge", "Barquisimeto", "Church",
        "Saint George", [EP_CURRENT, EP_PATRIARCHATE],
        ["Avenida Libertador con Calle 51",
         "Barquisimeto, Lara, Venezuela"],
        emails=["padrenektario@gmail.com"], phones=["+58 424 553 2477"],
        contact_sources=[EP_CURRENT],
    ),
    body(
        "ve-ep-maracaibo-anthony-great", "ep-mexico",
        "Saint Anthony the Great Greek Orthodox Church in Maracaibo",
        "Iglesia Ortodoxa Griega de San Antonio el Grande", "Maracaibo",
        "Church", "Saint Anthony the Great", [EP_CURRENT, EP_PATRIARCHATE],
        ["Avenida 16 No. 44-50, San Augusto",
         "Maracaibo, Zulia, Venezuela"],
        emails=["padrenektario@gmail.com"], phones=["+58 424 553 2477"],
        contact_sources=[EP_CURRENT],
    ),
    body(
        "ve-ep-lobatera-presentation-theotokos", "ep-mexico",
        "Presentation of the Theotokos Greek Orthodox Church in Lobatera",
        "Santa Iglesia Ortodoxa Griega de la Presentación de la Theotokos",
        "Lobatera", "Church", "Presentation of the Theotokos",
        [EP_CURRENT, EP_PATRIARCHATE],
        ["Palos Grandes, Aldea Boca de Monte, Kilómetro 4, Vía Minas",
         "Lobatera, Táchira, Venezuela"],
        emails=["padrenektario@gmail.com"], phones=["+58 424 553 2477"],
        contact_sources=[EP_CURRENT],
    ),
    body(
        "ve-ep-buena-vista-george-victorious", "ep-mexico",
        "Saint George the Victorious Chapel in Buena Vista",
        "Capilla de San Jorge el victorioso", "Buena Vista", "Chapel",
        "Saint George the Victorious", [EP_CURRENT],
        ["Buena Vista, Falcón, Venezuela"],
        emails=["rcaracasyvenezuela@arzobispado.org"],
        phones=["+58 422 123 4640", "+52 55 6221 1490"],
        contact_sources=[EP_CURRENT],
    ),
    body(
        "ve-ep-colon-demetrios-myrrhstreamer", "ep-mexico",
        "Saint Demetrios the Myrrh-streamer Community in Colón",
        "Comunidad de San Demetrio derramador de Myro", "Colón",
        "Community", "Saint Demetrios the Myrrh-streamer", [EP_CURRENT],
        ["Colón, Táchira, Venezuela"], emails=["padrenektario@gmail.com"],
        phones=["+58 424 553 2477"], contact_sources=[EP_CURRENT],
    ),
    body(
        "ve-ep-santa-barbara-barinas-andrew-apostle", "ep-mexico",
        "Apostle Andrew Orthodox Parish in Santa Bárbara, Barinas",
        "Parroquia Ortodoxa San Andrés Apóstol", "Santa Bárbara",
        "Parish", "Apostle Andrew", [EP_CURRENT],
        ["Santa Bárbara, Barinas, Venezuela"],
        emails=["padreesteban@arzobispado.org"],
        phones=["+58 424 706 7146"], contact_sources=[EP_CURRENT],
    ),
    body(
        "ve-ep-puerto-ordaz-phanourios", "ep-mexico",
        "Saint Phanourios Greek Orthodox Church in Puerto Ordaz",
        "Iglesia Ortodoxa Griega de San Fanurio", "Puerto Ordaz", "Church",
        "Saint Phanourios", [EP_CURRENT, EP_PATRIARCHATE],
        ["Vía Caracas, C.C. María Luisa, Edificio B, Piso 2",
         "Puerto Ordaz, Bolívar, Venezuela"],
        emails=["salvador.kolevris@gmail.com"],
        phones=["+58 422 150 1204", "+58 212 730 4765"],
        contact_sources=[EP_CURRENT],
    ),
    body(
        "ve-ep-maracay-community", "ep-mexico",
        "Orthodox Community in Maracay", "Comunidad Ortodoxa en Maracay",
        "Maracay", "Community", None, [EP_CURRENT],
        ["Maracay, Aragua, Venezuela"], emails=["soazevangelo@yahoo.com"],
        phones=["+58 412 845 3472"], contact_sources=[EP_CURRENT],
    ),
    body(
        "ve-ep-santa-barbara-zulia-community", "ep-mexico",
        "Greek Orthodox Community in Santa Bárbara, Zulia",
        "Comunidad Ortodoxa Griega en Santa Bárbara", "Santa Bárbara",
        "Community", None, [EP_CURRENT],
        ["Santa Bárbara, Zulia, Venezuela"],
        emails=["padrenektario@gmail.com"], phones=["+58 424 553 2477"],
        contact_sources=[EP_CURRENT],
    ),
    body(
        "ve-ep-merida-community", "ep-mexico",
        "Greek Orthodox Community in Mérida",
        "Comunidad Ortodoxa Griega en la ciudad de Mérida", "Mérida",
        "Community", None, [EP_CURRENT], ["Mérida, Mérida, Venezuela"],
        emails=["padrenektario@gmail.com"], phones=["+58 424 553 2477"],
        contact_sources=[EP_CURRENT],
    ),
    body(
        "ve-ep-el-vigia-community", "ep-mexico",
        "Greek Orthodox Community in El Vigía",
        "Comunidad Ortodoxa Griega en la Ciudad de El Vigía", "El Vigía",
        "Community", None, [EP_CURRENT], ["El Vigía, Mérida, Venezuela"],
        emails=["padrenektario@gmail.com"], phones=["+58 424 553 2477"],
        contact_sources=[EP_CURRENT],
    ),
    body(
        "ve-ep-valera-community", "ep-mexico",
        "Greek Orthodox Community in Valera",
        "Comunidad Ortodoxa Griega en Valera", "Valera", "Community",
        None, [EP_CURRENT], ["Valera, Trujillo, Venezuela"],
        emails=["padrenektario@gmail.com"], phones=["+58 424 553 2477"],
        contact_sources=[EP_CURRENT],
    ),
]


ANTIOCH_ROWS = [
    body(
        "ve-an-caracas-anthony-great-cathedral", "an-mexico",
        "Saint Anthony the Great Cathedral in Caracas",
        "Catedral de San Antonio Abad", "Caracas", "Cathedral",
        "Saint Anthony the Great",
        [ANTIOCH_PARISHES, ANTIOCH_CLERGY, ANTIOCH_NEWS],
        ["Qta. San Antonio Abad, Av. \"E\" El Pinar, El Paraíso",
         "Caracas 1020, Distrito Capital, Venezuela"],
        emails=["bishoptoume@gmail.com", "p.nicolas@iglesiaortodoxa.org.mx"],
        phones=["+58 424 151 3718", "+58 412 730 4525"],
        contact_sources=[ANTIOCH_PARISHES, ANTIOCH_CLERGY],
    ),
    body(
        "ve-an-valencia-george", "an-mexico",
        "Saint George Church in Valencia", "Iglesia de San Jorge en Valencia",
        "Valencia", "Church", "Saint George",
        [ANTIOCH_PARISHES, ANTIOCH_CLERGY],
        ["Urbanización Valles de Camoruco, Avenida 108, Manzana D, "
         "Parcela 19, Avenida 107", "Valencia, Carabobo, Venezuela"],
        emails=["padrerafael67@gmail.com"], phones=["+58 414 336 9163"],
        contact_sources=[ANTIOCH_PARISHES, ANTIOCH_CLERGY],
    ),
    body(
        "ve-an-maturin-prophet-elijah", "an-mexico",
        "Prophet Elijah Church in Maturín", "Iglesia de San Elías en Maturín",
        "Maturín", "Church", "Prophet Elijah",
        [ANTIOCH_CLERGY, ANTIOCH_NEWS], ["Maturín, Venezuela"],
        phones=["+58 414 215 1725"], contact_sources=[ANTIOCH_CLERGY],
    ),
]


ROCOR_ROWS = [
    body(
        "ve-rocor-maracay-peter-paul", "ru-south-america-rocor",
        "Saints Peter and Paul Church in Maracay",
        "Iglesia de los Santos Pedro y Pablo", "Maracay", "Church",
        "Saints Peter and Paul", [ROCOR_MARACAY],
        ["Barrio Libertad, Avenida Girardot 88",
         "Maracay, Aragua, Venezuela"],
    ),
    body(
        "ve-rocor-valencia-mother-god-sign", "ru-south-america-rocor",
        "Church of the Mother of God of the Sign in Valencia",
        "Iglesia del Icono de la Madre de Dios \"del Signo\"", "Valencia",
        "Church", "Icon of the Mother of God of the Sign",
        [ROCOR_VALENCIA, ROCOR_CLERGY],
        ["Calle Arvelo 10240, Santa Rosa", "Valencia, Carabobo, Venezuela"],
        phones=["+58 212 977 2883", "+58 212 730 6108"],
        contact_sources=[ROCOR_VALENCIA, ROCOR_CLERGY],
    ),
    body(
        "ve-rocor-caracas-nicholas-cathedral", "ru-south-america-rocor",
        "Saint Nicholas Cathedral in Caracas", "Catedral de San Nicolás",
        "Caracas", "Cathedral", "Saint Nicholas",
        [ROCOR_CARACAS_CATHEDRAL, ROCOR_CLERGY],
        ["Los Dos Caminos, 1-ra Transversal c/ Av. Avila",
         "Caracas, Distrito Federal 1071, Venezuela"],
        site="https://sites.google.com/site/rpczvkarakase/",
        emails=["episkop.ioann@gmail.com"],
        phones=["+58 212 977 2883", "+54 11 4541 7691"],
        contact_sources=[ROCOR_CARACAS_CATHEDRAL, ROCOR_CLERGY],
    ),
    body(
        "ve-rocor-caracas-dormition", "ru-south-america-rocor",
        "Dormition Church in Caracas", "Iglesia de la Dormición", "Caracas",
        "Church", "Dormition of the Theotokos",
        [ROCOR_CARACAS_DORMITION, ROCOR_CLERGY],
        ["Calle Guayaquil 16, Alta Vista, Catia",
         "Caracas, Distrito Federal 1030, Venezuela"],
        phones=["+58 2 862 4238", "+58 212 730 6108"],
        contact_sources=[ROCOR_CARACAS_DORMITION, ROCOR_CLERGY],
    ),
    body(
        "ve-rocor-caracas-holy-virgin-protection", "ru-south-america-rocor",
        "Holy Virgin Protection Church in Caracas",
        "Iglesia de la Protección de la Santísima Virgen", "Caracas",
        "Church", "Protection of the Theotokos",
        [ROCOR_CARACAS_PROTECTION],
        ["Calle Del Club 23, Alta Vista, Catia",
         "Caracas, Distrito Federal 1030, Venezuela"],
    ),
    body(
        "ve-rocor-barquisimeto-nicholas", "ru-south-america-rocor",
        "Saint Nicholas Church in Barquisimeto", "Iglesia de San Nicolás",
        "Barquisimeto", "Church", "Saint Nicholas",
        [ROCOR_BARQUISIMETO, ROCOR_CLERGY],
        ["Carrera 17, con Calle 12-13", "Barquisimeto, Lara, Venezuela"],
        phones=["+58 212 977 2883"],
        contact_sources=[ROCOR_BARQUISIMETO, ROCOR_CLERGY],
    ),
]


ROMANIAN_ROWS = [
    body(
        "ve-ro-caracas-constantine-helen", "romanian-americas",
        "Saints Constantine and Helen Romanian Orthodox Parish in Caracas",
        "Iglesia Ortodoxa Rumana San Constantino y Santa Elena", "Caracas",
        "Parish", "Saints Constantine and Helen",
        [ROMANIAN_CONTACT, ROMANIAN_DIRECTORY, ROMANIAN_CLERGY],
        ["Calle A, Urbanización El Portón de los Olivos, entrada de La "
         "Lagunita Country Club, El Hatillo", "Caracas, Venezuela"],
        site=ROMANIAN_SITE, emails=["constantinoyelenaccs@gmail.com"],
        phones=["+58 412 721 5935", "+58 212 690 9326",
                "+58 424 261 5875", "+58 412 327 8040"],
        contact_sources=[ROMANIAN_CONTACT, ROMANIAN_DIRECTORY,
                         ROMANIAN_CLERGY],
    ),
]


SERBIAN_ROWS = [
    body(
        "ve-sr-caracas-george", "sr-buenos-aires",
        "Saint George Parish in Caracas", "Parroquia San Jorge", "Caracas",
        "Parish", "Saint George", [SERBIAN_DIRECTORY, SERBIAN_DIOCESE],
        ["Cuarta Transversal, Urbanización Horizonte", "Caracas, Venezuela"],
        emails=["evstatije@gmail.com"],
        phones=["+58 212 234 2420", "+1 829 769 3005",
                "+58 412 916 9723"],
        contact_sources=[SERBIAN_DIRECTORY],
    ),
    body(
        "ve-sr-maracay-john-baptist", "sr-buenos-aires",
        "Saint John the Baptist Parish in Maracay",
        "Parroquia San Juan Bautista", "Maracay", "Parish",
        "Saint John the Baptist", [SERBIAN_DIRECTORY, SERBIAN_DIOCESE],
        ["Avenida Principal de El Castaño, segundo callejón después de la "
         "alcabala vieja, vía Choroní", "Maracay, Aragua, Venezuela"],
        emails=["evstatije@gmail.com"],
        phones=["+1 829 769 3005", "+58 412 916 9723"],
        contact_sources=[SERBIAN_DIRECTORY],
    ),
]


ROWS = {
    "ep-mexico": EP_ROWS,
    "an-mexico": ANTIOCH_ROWS,
    "ru-south-america-rocor": ROCOR_ROWS,
    "romanian-americas": ROMANIAN_ROWS,
    "sr-buenos-aires": SERBIAN_ROWS,
}
EXPECTED = {
    "ep-mexico": 14,
    "an-mexico": 3,
    "ru-south-america-rocor": 6,
    "romanian-americas": 1,
    "sr-buenos-aires": 2,
}
EXPECTED_TOTAL = 26
ALLOWED_RANKS = {"Cathedral", "Church", "Chapel", "Community", "Parish"}

ALL_SOURCE_ROWS = sum(ROWS.values(), [])
ENGLISH_NAMES = {row["id"]: row["name"] for row in ALL_SOURCE_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ALL_SOURCE_ROWS}


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def normalized_address(values):
    text = unicodedata.normalize("NFKD", " ".join(values)).casefold()
    return "".join(character for character in text if character.isalnum())


def clean(source):
    row = {key: value for key, value in source.items()
           if value not in (None, "", [])}
    row.setdefault("checked", CHECKED)
    sources = list(row.get("sources") or [])
    if not sources or len(sources) > 3:
        raise ValueError("%s must cite one to three sources" % row.get("id"))
    if not all(str(url).startswith("https://") for url in sources):
        raise ValueError("%s carries a non-HTTPS source" % row.get("id"))
    row["sources"] = sources
    row["cite"] = list(sources)
    if row.get("site") and not row["site"].startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % row.get("id"))

    emails = list(row.get("emails") or [])
    phones = list(row.get("phones") or [])
    if len(emails) != len(set(value.lower() for value in emails)):
        raise ValueError("%s carries duplicate emails" % row.get("id"))
    if any("@" not in value or value != value.strip() for value in emails):
        raise ValueError("%s carries an invalid email" % row.get("id"))
    if len(phones) != len(set(phones)) or any(not value.strip() for value in phones):
        raise ValueError("%s carries an invalid phone" % row.get("id"))
    if emails or phones:
        contact_sources = list(row.get("contact_sources") or [])
        if not contact_sources or len(contact_sources) > 3:
            raise ValueError("%s lacks bounded contact sources" % row.get("id"))
        if not all(url.startswith("https://") for url in contact_sources):
            raise ValueError("%s carries a non-HTTPS contact source" % row.get("id"))
        if not set(contact_sources).issubset(set(sources)):
            raise ValueError("%s cites a contact source outside its sources" %
                             row.get("id"))
        if row.get("contact_checked") != CHECKED:
            raise ValueError("%s has an undated contact" % row.get("id"))
    elif row.get("contact_sources") or row.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" % row.get("id"))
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
        if row.get("parent") != parent or row.get("country") != "VE":
            raise ValueError("%s belongs to the wrong parent or country" % row_id)
        if row.get("kind") != "parish" or row.get("rank") not in ALLOWED_RANKS:
            raise ValueError("%s has an unsupported kind or rank" % row_id)
        if not all(row.get(key) for key in ("name", "local", "seat")):
            raise ValueError("%s lacks a usable name, local name, or seat" % row_id)
        name_key = row["name"].casefold()
        if name_key in all_names:
            raise ValueError("duplicate reader-facing name: %s and %s" %
                             (all_names[name_key], row_id))
        address = row.get("address") or []
        if address and (not isinstance(address, list) or
                        not all(isinstance(value, str) for value in address)):
            raise ValueError("%s has an invalid address" % row_id)
        address_key = normalized_address(address) if address else ""
        if address_key and address_key in all_addresses:
            raise ValueError("duplicate address: %s and %s" %
                             (all_addresses[address_key], row_id))
        rendered = json.dumps(row, ensure_ascii=False)
        if any(mark in rendered for mark in
               ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")):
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
        rows = validate_rows(source_rows, parent, all_seen, all_names, all_addresses)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s count changed: %d" % (parent, len(rows)))
        payloads[parent] = {
            "v": 1, "parent": parent, "country": "VE", "rows": rows,
        }
    row_ids = {row["id"] for payload in payloads.values()
               for row in payload["rows"]}
    if sum(len(payload["rows"]) for payload in payloads.values()) != EXPECTED_TOTAL:
        raise ValueError("Venezuela branch total must remain %d" % EXPECTED_TOTAL)
    if set(ENGLISH_NAMES) != row_ids or len(ENGLISH_NAMES) != EXPECTED_TOTAL:
        raise ValueError("Venezuela English name map is out of sync")
    if set(ENGLISH_SEATS) != {row["seat"] for row in ALL_SOURCE_ROWS}:
        raise ValueError("Venezuela English seat map is out of sync")
    return payloads


def collision_maps(rows):
    ids = {}
    names = {}
    local_names = {}
    addresses = {}
    for row in rows:
        row_id = row.get("id")
        if row_id:
            ids[row_id] = row
        if row.get("name"):
            names[row["name"].casefold().strip()] = row_id
        if row.get("local"):
            local_key = (row.get("country"), row["local"].casefold().strip())
            local_names[local_key] = row_id
        address = row.get("address") or []
        if isinstance(address, list) and address:
            address_key = normalized_address(
                [value for value in address if isinstance(value, str)]
            )
            if address_key:
                addresses[address_key] = row_id
    return ids, names, local_names, addresses


def manifest_countries(branch_spec):
    countries = branch_spec.get("countries")
    if isinstance(countries, list):
        return sorted(countries)
    country = branch_spec.get("country")
    return [country] if isinstance(country, str) and country else []


def validate_public_and_branch_collisions(payloads):
    public = load_json(PUBLIC_INDEX)
    public_rows = public.get("rows") or []
    if not isinstance(public_rows, list):
        raise ValueError("public directory rows are malformed")
    public_root_ids = {row.get("id") for row in public_rows if row.get("id")}
    missing_parents = sorted(set(payloads) - public_root_ids)
    if missing_parents:
        raise ValueError("unknown public parent ids: %s" %
                         ", ".join(missing_parents))

    branches = public.get("branches") or {}
    if not isinstance(branches, dict):
        raise ValueError("public branch manifest is malformed")

    branch_rows = []
    rows_by_parent = {}
    for parent, path in PUBLIC_BRANCHES.items():
        if parent not in payloads:
            raise ValueError("unexpected Venezuela branch assertion: %s" % parent)
        branch_spec = branches.get(parent)
        if not isinstance(branch_spec, dict):
            raise ValueError("public parent lacks its branch manifest: %s" %
                             parent)
        if branch_spec.get("url") != PUBLIC_BRANCH_URLS[parent]:
            raise ValueError("public parent points at an unexpected branch: %s" %
                             parent)
        branch = load_json(path)
        if (branch.get("v") != 1 or branch.get("parent") != parent or
                not isinstance(branch.get("rows"), list)):
            raise ValueError("existing public branch is malformed: %s" % parent)
        current_rows = branch["rows"]
        if branch_spec.get("count") != len(current_rows):
            raise ValueError("public branch count differs from its manifest: %s" %
                             parent)
        current_countries = sorted({row.get("country") for row in current_rows})
        if manifest_countries(branch_spec) != current_countries:
            raise ValueError("public branch countries differ from its manifest: %s" %
                             parent)
        rows_by_parent[parent] = current_rows
        branch_rows.extend(current_rows)

    proposed = [row for payload in payloads.values()
                for row in payload["rows"]]
    proposed_by_id = {row["id"]: row for row in proposed}
    proposed_ids = set(proposed_by_id)

    existing = public_rows + branch_rows
    existing_by_id, existing_names, existing_locals, existing_addresses = (
        collision_maps(existing)
    )

    existing_ve = [row for row in existing if row.get("country") == "VE"]
    unexpected_ve = sorted(
        row.get("id") or "<missing>" for row in existing_ve
        if row.get("id") not in proposed_ids
    )
    if unexpected_ve:
        raise ValueError("public directory carries unexpected Venezuela rows: %s" %
                         ", ".join(unexpected_ve))
    for row in existing_ve:
        row_id = row.get("id")
        if row != proposed_by_id.get(row_id):
            raise ValueError("published Venezuela id differs from contribution: %s" %
                             row_id)

    for parent, contribution in payloads.items():
        current_by_id = {
            row.get("id"): row for row in rows_by_parent[parent]
            if row.get("id")
        }
        contribution_by_id = {
            row["id"]: row for row in contribution["rows"]
        }
        current_ve = {
            row.get("id") for row in rows_by_parent[parent]
            if row.get("country") == "VE"
        }
        unexpected = sorted(current_ve - set(contribution_by_id))
        if unexpected:
            raise ValueError("%s carries unexpected Venezuela rows: %s" %
                             (parent, ", ".join(unexpected)))
        for row_id in sorted(set(contribution_by_id) & set(current_by_id)):
            if current_by_id[row_id] != contribution_by_id[row_id]:
                raise ValueError("Venezuela id collides with a different branch "
                                 "row: %s" % row_id)

    for row in proposed:
        row_id = row["id"]
        if row_id in existing_by_id:
            if existing_by_id[row_id] != row:
                raise ValueError("public id collides with a different row: %s" %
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


def validate_candidate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("country") != "VE" or
            ledger.get("checked") != CHECKED):
        raise ValueError("Venezuela candidate ledger header is stale")
    summary = ledger.get("published_summary") or {}
    expected = dict(EXPECTED)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if summary != expected:
        raise ValueError("Venezuela candidate ledger total is out of sync")
    for key in ("candidates", "exclusions", "official_jurisdiction_audit"):
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Venezuela candidate ledger lacks %s" % key)
        for item in ledger[key]:
            sources = item.get("sources") or []
            if not sources or len(sources) > 3:
                raise ValueError("Venezuela ledger item must cite one to three sources")
            if not all(str(url).startswith("https://") for url in sources):
                raise ValueError("Venezuela ledger item carries a non-HTTPS source")
    ids = [item.get("candidate_id") for item in ledger["candidates"]]
    if any(not value or not re.fullmatch(r"[a-z0-9-]+", value) for value in ids):
        raise ValueError("Venezuela candidate ledger carries an invalid id")
    if len(ids) != len(set(ids)):
        raise ValueError("Venezuela candidate ledger has duplicate ids")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in
           ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")):
        raise ValueError("Venezuela candidate ledger has forbidden punctuation")
    return ledger


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        validate_public_and_branch_collisions(payloads)
        validate_candidate_ledger()
    except (KeyError, OSError, TypeError, ValueError) as exc:
        print("directory Venezuela: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        rows = [row for payload in payloads.values() for row in payload["rows"]]
        with_email = sum(1 for row in rows if row.get("emails"))
        with_phone = sum(1 for row in rows if row.get("phones"))
        print("Venezuela: %d current unique worship bodies across %d branches; "
              "%d with email and %d with phone" %
              (len(rows), len(payloads), with_email, with_phone))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
