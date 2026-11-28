#!/usr/bin/env python3
"""Validated current Eastern Orthodox directory fragments for Colombia.

Only bodies supported by a competent current Church source are emitted.
Older, proposed, noncanonical, and otherwise unverified leads remain in the
companion candidate ledger.

    python tools/directory_colombia.py --check
    python tools/directory_colombia.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "colombia.json"

EP_ROSTER = "https://ec-patr.org/entities/iera-mitropoli-meksikoy/"
EP_DORMITION = "https://dormiciondelavirgenbogota.com/"

SERBIAN_DIOCESE = "https://www.iglesiaortodoxaserbiasca.org/diocesis"
SERBIAN_DIRECTORY = (
    "https://www.iglesiaortodoxaserbiasca.org/_files/ugd/"
    "e8757a_bcd3fd85dc81441196589a1b3065f8bd.pdf"
)

ROMANIAN_COLOMBIA = "https://iglesiaortodoxarumana.org/colombia/"
ROMANIAN_BARRANQUILLA = (
    "https://mitropolia.us/index.php/en/structure/parish-directory/"
    "1688-st-john-the-wallachian-parish-barranquilla-colombia"
)
ROMANIAN_ALMANAC = "https://www.mitropolia.us/pdf/2025.05.15-almanah.pdf"
ROMANIAN_BUCARAMANGA = (
    "https://mitropolia.us/index.php/en/"
    "2039-missionary-visit-to-bucaramanga-colombia-a-grace-filled-and-"
    "sacrificial-beginning"
)
ROMANIAN_ARMENIA = (
    "https://mitropolia.us/index.php/en/"
    "2068-romanian-orthodoxy-takes-root-in-latin-america-50-new-faithful-"
    "received-into-the-church-between-pascha-and-pentecost"
)

MOSCOW_ROSTER = "https://southamerica.cerkov.ru/xramy-eparxii/"
MOSCOW_DEANERY = (
    "https://decanatoamericacentral.blogspot.com/p/parroquias.html"
)

ROCOR_MYRRHBEARERS = (
    "https://directory.synod.com/listing/601/"
    "mision-de-las-santas-mirroforas/"
)


def body(row_id, parent, name, local, seat, rank, dedication, sources,
         address=None, site=None, emails=None, phones=None):
    row = {
        "id": row_id,
        "parent": parent,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "CO",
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
        row["contact_sources"] = sources
    return row


EP_ROWS = [
    body(
        "co-ep-bogota-dormition-theotokos", "ep-mexico",
        "Dormition of the Theotokos Church in Bogotá",
        "Iglesia Ortodoxa Griega de la Dormición de la Theotokos",
        "Bogotá", "Church", "Dormition of the Theotokos",
        [EP_ROSTER, EP_DORMITION],
        ["Calle 103 No. 21-45, Chico Santa Bibiana", "Bogotá, Colombia"],
        site=EP_DORMITION,
        emails=[
            "dormiciondelavirgen@hotmail.com",
            "alejandromontesbr@gmail.com",
            "johnpatrickmetin@gmail.com",
            "jjlozanoj@gmail.com",
            "andyjomego@gmail.com",
        ],
        phones=[
            "+57 310 232 1905", "+57 300 227 4486", "+57 314 804 4865",
            "+57 317 680 1029", "+57 314 269 1330",
        ],
    ),
    body(
        "co-ep-bogota-anthony-great", "ep-mexico",
        "Saint Anthony the Great Parish in Bogotá",
        "Parroquia de San Antonio el Grande", "Bogotá", "Parish",
        "Saint Anthony the Great", [EP_ROSTER],
        ["Avenida Carrera 50 No. 18-49 Sur", "Bogotá, Colombia"],
        emails=["obispodegales@gmail.com", "father.misaelangel@gmail.com"],
        phones=["+57 318 479 0680", "+57 318 360 9323"],
    ),
    body(
        "co-ep-chia-phanourios", "ep-mexico",
        "Saint Phanourios Community in Chía", "Κοινότης Ἁγίου Φανουρίου",
        "Chía", "Community", "Saint Phanourios", [EP_ROSTER],
        emails=["obispodegales@gmail.com"], phones=["+57 318 479 0680"],
    ),
    body(
        "co-ep-bosa-panteleimon", "ep-mexico",
        "Saint Panteleimon Community in Bosa",
        "Κοινότης Ἁγίου Παντελεήμονος", "Bosa", "Community",
        "Saint Panteleimon", [EP_ROSTER],
        emails=["obispodegales@gmail.com"], phones=["+57 318 479 0680"],
    ),
    body(
        "co-ep-medellin-mark-evangelist", "ep-mexico",
        "Saint Mark the Evangelist Church in Medellín",
        "Iglesia Ortodoxa Griega de San Marcos el Evangelista", "Medellín",
        "Church", "Saint Mark the Evangelist", [EP_ROSTER],
        ["Carrera 82A No. 29-55, Balen - La Palma", "Medellín, Colombia"],
        emails=["pdavidmario@gmail.com"], phones=["+57 300 781 0241"],
    ),
    body(
        "co-ep-copacabana-archangel-michael", "ep-mexico",
        "Archangel Michael Church in Copacabana",
        "Ἱερός Ναός Ἀρχαγγέλου Μιχαήλ", "Copacabana", "Church",
        "Archangel Michael", [EP_ROSTER],
        ["Sector Cuenca Verde", "Copacabana, Antioquia, Colombia"],
        emails=["padrebartolome1@gmail.com"],
        phones=["+57 311 612 5962", "+57 300 738 0550"],
    ),
    body(
        "co-ep-medellin-nectarios-aegina", "ep-mexico",
        "Saint Nectarios of Aegina Community in Medellín",
        "Κοινότης Ἁγίου Νεκταρίου Αἰγίνης", "Medellín", "Community",
        "Saint Nectarios of Aegina", [EP_ROSTER],
        ["Calle 103C No. 66-27, Barrio Girardot", "Medellín, Colombia"],
        emails=["padrebartolome1@gmail.com"], phones=["+57 300 738 0550"],
    ),
    body(
        "co-ep-pereira-nativity-theotokos", "ep-mexico",
        "Nativity of the Theotokos Parish in Pereira",
        "Parroquia de la Natividad de La Virgen María", "Pereira", "Parish",
        "Nativity of the Theotokos", [EP_ROSTER],
        ["Barrio Jardín Segunda Etapa, Manzana 5 Casa 11", "Pereira, Colombia"],
        emails=["padrecrisostomo@gmail.com", "feramariles@gmail.com"],
        phones=["+57 310 422 5679", "+57 304 547 2663"],
    ),
    body(
        "co-ep-cali-andrew-apostle", "ep-mexico",
        "Apostle Andrew Parish in Cali", "Parroquia de San Andrés Apóstol",
        "Cali", "Parish", "Apostle Andrew", [EP_ROSTER],
        ["Carrera 100 No. 28-28, Condominio Madeira, Valle de Lily",
         "Cali, Colombia"],
        emails=["padrecrisostomo@gmail.com", "josefernandoquintero@gmail.com"],
        phones=["+57 310 422 5679"],
    ),
    body(
        "co-ep-cucuta-john-baptist", "ep-mexico",
        "Saint John the Baptist Church in Cúcuta",
        "Iglesia Ortodoxa Griega de San Juan Bautista", "Cúcuta", "Church",
        "Saint John the Baptist", [EP_ROSTER],
        ["Calle 3A No. 321, Santa Ana, La Unión", "Cúcuta, Colombia"],
        emails=["padre.inocencio@hotmail.com", "alvaro85_21@hotmail.com"],
        phones=["+57 321 825 2384", "+57 312 334 1365"],
    ),
    body(
        "co-ep-cerete-athanasius-great", "ep-mexico",
        "Saint Athanasius the Great Church in Cereté",
        "Iglesia Ortodoxa Griega de San Atanasio el Grande", "Cereté",
        "Church", "Saint Athanasius the Great", [EP_ROSTER],
        ["Corregimiento de Martínez, Vereda Ceibita No. 5",
         "Cereté, Colombia"],
        emails=["radapago@hotmail.com"], phones=["+57 317 551 2137"],
    ),
    body(
        "co-ep-valledupar-holy-trinity", "ep-mexico",
        "Holy Trinity Parish in Valledupar", "Parroquia de la Santísima Trinidad",
        "Valledupar", "Parish", "Holy Trinity", [EP_ROSTER],
        ["Carrera 19D No. 1-50, Condominio Club Palmetto, Torre 2, Apto. 103",
         "Valledupar, Colombia"],
        emails=["hectorjoseph@gmail.com"], phones=["+57 320 576 5966"],
    ),
]


SERBIAN_ROWS = [
    body(
        "co-sr-bello-holy-trinity", "sr-buenos-aires",
        "Holy Trinity Parish in Medellín", "Parroquia de la Santísima Trinidad",
        "Bello", "Parish", "Holy Trinity", [SERBIAN_DIRECTORY, SERBIAN_DIOCESE],
        ["Calle 27B No. 50A-93", "Bello, Antioquia, Colombia"],
        emails=["monjesimeon@gmail.com"],
        phones=["+57 4 275 8817", "+57 310 461 6119"],
    ),
    body(
        "co-sr-armenia-john-baptist", "sr-buenos-aires",
        "Saint John the Baptist Mission in Armenia", "Misión San Juan Bautista",
        "Armenia", "Mission", "Saint John the Baptist",
        [SERBIAN_DIRECTORY, SERBIAN_DIOCESE],
        emails=["monjesimeon@gmail.com"], phones=["+57 310 461 6119"],
    ),
]


ROMANIAN_ROWS = [
    body(
        "co-ro-barranquilla-john-wallachian", "romanian-americas",
        "Saint John the Wallachian Parish in Barranquilla",
        "Iglesia Ortodoxa Rumana San Juan de Valaquia", "Barranquilla",
        "Parish", "Saint John the Wallachian",
        [ROMANIAN_BARRANQUILLA, ROMANIAN_COLOMBIA, ROMANIAN_ALMANAC],
        site=ROMANIAN_COLOMBIA, emails=["dinigial@gmail.com"],
        phones=[
            "+57 310 208 7384", "+57 311 657 1655", "+57 300 620 0119",
            "+57 319 561 3441",
        ],
    ),
    body(
        "co-ro-bucaramanga-theodora-sihla", "romanian-americas",
        "Saint Theodora of Sihla Mission in Bucaramanga",
        "Misión Santa Teodora de Sihla", "Bucaramanga", "Mission",
        "Saint Theodora of Sihla", [ROMANIAN_BUCARAMANGA, ROMANIAN_COLOMBIA],
    ),
    body(
        "co-ro-armenia-community", "romanian-americas",
        "Romanian Orthodox Community in Armenia",
        "Comunidad Ortodoxa Rumana de Armenia", "Armenia", "Community",
        None, [ROMANIAN_ARMENIA],
    ),
]


MOSCOW_ROWS = [
    body(
        "co-ru-bogota-seraphim-sarov", "ru-argentina-and-south-america",
        "Saint Seraphim of Sarov Parish in Bogotá",
        "Приход во имя преподобного Серафима Саровского в Боготе",
        "Bogotá", "Parish", "Saint Seraphim of Sarov",
        [MOSCOW_ROSTER, MOSCOW_DEANERY],
        ["Instituto Cultural Leon Tolstoi, Calle 12C No. 3-86",
         "Bogotá, Colombia"],
        emails=["Lgorbatova67@mail.ru", "alexrosas@hotmail.fr"],
        phones=["+57 317 704 3545", "+57 1 480 1226"],
    ),
]


ROCOR_ROWS = [
    body(
        "co-rocor-santa-maria-holy-myrrhbearers",
        "ru-australia-and-new-zealand-rocor",
        "Holy Myrrhbearers Mission in Santa Maria",
        "Mision de las Santas Mirroforas", "Santa Maria", "Mission",
        "Holy Myrrhbearers", [ROCOR_MYRRHBEARERS],
        ["Santa Maria, Magdalena, Colombia"],
    ),
]


ROWS = {
    "ep-mexico": EP_ROWS,
    "sr-buenos-aires": SERBIAN_ROWS,
    "romanian-americas": ROMANIAN_ROWS,
    "ru-argentina-and-south-america": MOSCOW_ROWS,
    "ru-australia-and-new-zealand-rocor": ROCOR_ROWS,
}
EXPECTED = {
    "ep-mexico": 12,
    "sr-buenos-aires": 2,
    "romanian-americas": 3,
    "ru-argentina-and-south-america": 1,
    "ru-australia-and-new-zealand-rocor": 1,
}
EXPECTED_TOTAL = 19
ALLOWED_RANKS = {"Church", "Parish", "Community", "Mission"}

ALL_SOURCE_ROWS = sum(ROWS.values(), [])
ENGLISH_NAMES = {row["id"]: row["name"] for row in ALL_SOURCE_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ALL_SOURCE_ROWS}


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
        if row.get("parent") != parent or row.get("country") != "CO":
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
        address_key = "|".join(value.casefold().strip() for value in address)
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
            "v": 1, "parent": parent, "country": "CO", "rows": rows,
        }
    row_ids = {row["id"] for payload in payloads.values()
               for row in payload["rows"]}
    if sum(len(payload["rows"]) for payload in payloads.values()) != EXPECTED_TOTAL:
        raise ValueError("Colombia branch total must remain %d" % EXPECTED_TOTAL)
    if set(ENGLISH_NAMES) != row_ids or len(ENGLISH_NAMES) != EXPECTED_TOTAL:
        raise ValueError("Colombia English name map is out of sync")
    if set(ENGLISH_SEATS) != {row["seat"] for row in ALL_SOURCE_ROWS}:
        raise ValueError("Colombia English seat map is out of sync")
    return payloads


def validate_candidate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("country") != "CO" or
            ledger.get("checked") != CHECKED):
        raise ValueError("Colombia candidate ledger header is stale")
    summary = ledger.get("published_summary") or {}
    expected = dict(EXPECTED)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if summary != expected:
        raise ValueError("Colombia candidate ledger total is out of sync")
    required_lists = ("candidates", "exclusions", "official_jurisdiction_audit")
    for key in required_lists:
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Colombia candidate ledger lacks %s" % key)
        for item in ledger[key]:
            sources = item.get("sources") or []
            if not sources or len(sources) > 3:
                raise ValueError("Colombia ledger item must cite one to three sources")
            if not all(str(url).startswith("https://") for url in sources):
                raise ValueError("Colombia ledger item carries a non-HTTPS source")
    ids = [item.get("candidate_id") for item in ledger["candidates"]]
    if any(not value or not re.fullmatch(r"[a-z0-9-]+", value) for value in ids):
        raise ValueError("Colombia candidate ledger carries an invalid id")
    if len(ids) != len(set(ids)):
        raise ValueError("Colombia candidate ledger has duplicate ids")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in
           ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")):
        raise ValueError("Colombia candidate ledger has forbidden punctuation")
    return ledger


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        validate_candidate_ledger()
    except (OSError, ValueError) as exc:
        print("directory Colombia: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        rows = [row for payload in payloads.values() for row in payload["rows"]]
        with_email = sum(1 for row in rows if row.get("emails"))
        with_phone = sum(1 for row in rows if row.get("phones"))
        print("Colombia: %d current unique worship bodies across %d branches; "
              "%d with email and %d with phone" %
              (len(rows), len(payloads), with_email, with_phone))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
