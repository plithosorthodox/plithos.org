#!/usr/bin/env python3
"""Validated current Eastern Orthodox directory fragments for Paraguay.

Only bodies supported by a competent current Church source are emitted.
Stale, overlapping, proposed, noncanonical, and otherwise unverified leads
remain in the companion candidate ledger.

    python tools/directory_paraguay.py --check
    python tools/directory_paraguay.py --dump
"""

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "paraguay.json"
PUBLIC_INDEX = ROOT / "data" / "directory.v1.json"
PUBLIC_BRANCHES = {
    "ep-ukrainian-south-america": (
        ROOT / "data" / "directory" /
        "ep-ukrainian-south-america.v1.json"
    ),
    "ru-south-america-rocor": (
        ROOT / "data" / "directory" / "ru-south-america-rocor.v1.json"
    ),
}
PUBLIC_BRANCH_URLS = {
    parent: "/data/directory/%s.v1.json" % parent
    for parent in PUBLIC_BRANCHES
}

EP_UKRAINIANS = (
    "https://ec-patr.org/entities/orthodoksoi-oykranoi-stis-ipa/"
)
EP_UKRAINIAN_DIRECTORY = "https://eparquia.wordpress.com/diretorio/paraguay/"

ROCOR_DIRECTORY = "https://directory.synod.com/listings/"
ROCOR_ASUNCION = (
    "https://directory.synod.com/listing/234/"
    "iglesia-ortodoxa-rusa-de-la-virgen-del-amraro/"
)
ROCOR_ENCARNACION = (
    "https://directory.synod.com/listing/235/"
    "iglesia-ortodoxa-rusa-de-san-nicolas/"
)
ROCOR_BISHOP_JOHN = (
    "https://directory.synod.com/contact/448/bishop-john-berzins/"
)
SERBIAN_ASUNCION_2026 = (
    "https://www.iglesiaortodoxaserbiasca.org/single-post/"
    "98-a%C3%B1os-de-historia-y-fe-celebraci%C3%B3n-en-la-iglesia-rusa-en-"
    "asuncion-paraguay"
)


def body(row_id, parent, name, local, seat, rank, sources, address=None,
         site=None, emails=None, phones=None, kind="parish",
         contact_sources=None):
    row = {
        "id": row_id,
        "parent": parent,
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "PY",
        "checked": CHECKED,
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
        row["contact_sources"] = contact_sources or sources
    return row


def ukrainian(row_id, name, local, seat, rank, email, phone, address=None,
              kind="parish"):
    return body(
        row_id, "ep-ukrainian-south-america", name, local, seat, rank,
        [EP_UKRAINIANS, EP_UKRAINIAN_DIRECTORY], address=address,
        emails=[email], phones=[phone], kind=kind,
        contact_sources=[EP_UKRAINIANS],
    )


UKRAINIAN_ROWS = [
    ukrainian(
        "py-epukr-fram-epiphany-basilica",
        "Epiphany of the Lord Basilica in Fram",
        "Basílica Epifania Del Señor", "Fram", "Parish",
        "basilicaortodoxafram@gmail.com", "+595 761 265 420",
        ["R. Cristophensen s/n", "Fram, Itapúa, Paraguay"],
    ),
    ukrainian(
        "py-epukr-uru-sapucai-holy-trinity",
        "Holy Trinity Parish in Uru Sapucai", "SS. Trinidad",
        "Uru Sapucai", "Parish", "basilicaortodoxafram@gmail.com",
        "+595 761 265 420",
    ),
    ukrainian(
        "py-epukr-santo-domingo-dormition",
        "Dormition of the Mother of God Parish in Santo Domingo",
        "Dormicion de La Madre de Dios", "Santo Domingo", "Parish",
        "basilicaortodoxafram@gmail.com", "+595 761 265 420",
    ),
    ukrainian(
        "py-epukr-capitan-miranda-archangel-michael",
        "Archangel Michael Parish in Capitán Miranda",
        "San Miguel Arcángel", "Capitán Miranda", "Parish",
        "iurkosacrdos@yahoo.com.br", "+595 71 211 078",
        ["Km 12", "Capitán Miranda, Itapúa, Paraguay"],
    ),
    ukrainian(
        "py-epukr-alvorada-holy-cross", "Holy Cross Parish in Alvorada",
        "Santa Cruz", "Alvorada", "Parish", "iurkosacrdos@yahoo.com.br",
        "+595 71 211 078",
    ),
    ukrainian(
        "py-epukr-natalio-12-protection",
        "Protection of the Mother of God Parish in Natalio 12",
        "Protecion de La Madre de Dios", "Natalio 12", "Parish",
        "iurkosacrdos@yahoo.com.br", "+595 71 211 078",
    ),
    ukrainian(
        "py-epukr-encarnacion-saint-george-cathedral",
        "Saint George Cathedral in Encarnación", "Catedral S Jorge",
        "Encarnación", "Cathedral Parish", "iurkosacrdos@yahoo.com.br",
        "+595 71 211 078",
    ),
    ukrainian(
        "py-epukr-uru-sapucai-presentation-monastery",
        "Presentation of the Lord in the Temple Monastery in Uru Sapucai",
        "Monastery Presentación del Señor en el Templo", "Uru Sapucai",
        "Monastery", "fabriciocastillovich@yahoo.com.br",
        "+595 985 834 513",
        ["Ruta Principal", "Uru Sapucai, Itapúa, Paraguay"],
        kind="monastery",
    ),
]


ROCOR_ROWS = [
    body(
        "py-rocor-asuncion-protection-theotokos", "ru-south-america-rocor",
        "Protection of the Mother of God Russian Orthodox Church in Asunción",
        "Iglesia Ortodoxa Rusa de la Virgen del Amparo", "Asunción",
        "Church", [ROCOR_ASUNCION, SERBIAN_ASUNCION_2026],
        ["Nuestra Señora de la Asunción 1143", "Asunción, Paraguay"],
        emails=["episkop.ioann@gmail.com"],
        phones=["+595 21 445 708", "+54 11 4541 7691"],
        contact_sources=[ROCOR_ASUNCION, ROCOR_BISHOP_JOHN],
    ),
    body(
        "py-rocor-encarnacion-saint-nicholas", "ru-south-america-rocor",
        "Saint Nicholas Russian Orthodox Church in Encarnación",
        "Iglesia Ortodoxa Rusa de San Nicolás", "Encarnación", "Church",
        [ROCOR_ENCARNACION],
        ["General Artigas 194", "Encarnación, Paraguay"],
    ),
]


ROWS = {
    "ep-ukrainian-south-america": UKRAINIAN_ROWS,
    "ru-south-america-rocor": ROCOR_ROWS,
}
EXPECTED = {
    "ep-ukrainian-south-america": 8,
    "ru-south-america-rocor": 2,
}
EXPECTED_TOTAL = 10
EXPECTED_SUMMARY = {
    "ep-ukrainian-south-america": 8,
    "ru-south-america-rocor": 2,
    "worship_bodies": 10,
    "contact_bodies": 9,
    "email_bodies": 9,
    "phone_bodies": 9,
    "public_email_values": 9,
    "public_phone_values": 10,
    "body_owned_sites": 0,
    "address_bodies": 5,
}
ALLOWED_KINDS = {"parish", "monastery"}
ALLOWED_RANKS = {"Parish", "Cathedral Parish", "Church", "Monastery"}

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
        contact_sources = bounded_https(
            row.get("contact_sources"), "%s contact" % row.get("id")
        )
        row["contact_sources"] = contact_sources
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
        if row.get("parent") != parent or row.get("country") != "PY":
            raise ValueError("%s belongs to the wrong parent or country" % row_id)
        if (row.get("kind") not in ALLOWED_KINDS or
                row.get("rank") not in ALLOWED_RANKS):
            raise ValueError("%s has an unsupported kind or rank" % row_id)
        if not all(row.get(key) for key in
                   ("name", "local", "seat", "checked")):
            raise ValueError("%s lacks a required field" % row_id)
        name_key = row["name"].casefold()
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
        rows = validate_rows(source_rows, parent, all_seen, all_names,
                             all_addresses)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s count changed: %d" % (parent, len(rows)))
        payloads[parent] = {
            "v": 1, "parent": parent, "country": "PY", "rows": rows,
        }
    row_ids = {row["id"] for payload in payloads.values()
               for row in payload["rows"]}
    if sum(len(payload["rows"]) for payload in payloads.values()) != EXPECTED_TOTAL:
        raise ValueError("Paraguay branch total must remain %d" % EXPECTED_TOTAL)
    if set(ENGLISH_NAMES) != row_ids or len(ENGLISH_NAMES) != EXPECTED_TOTAL:
        raise ValueError("Paraguay English name map is out of sync")
    if set(ENGLISH_SEATS) != {row["seat"] for row in ALL_SOURCE_ROWS}:
        raise ValueError("Paraguay English seat map is out of sync")
    return payloads


def flattened(payloads):
    return [row for payload in payloads.values() for row in payload["rows"]]


def published_summary(payloads):
    rows = flattened(payloads)
    summary = {parent: len(payload["rows"])
               for parent, payload in payloads.items()}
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
        if row.get("local"):
            local_key = (row.get("country"), row["local"].casefold().strip())
            locals_map[local_key] = row_id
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
    for parent, path in PUBLIC_BRANCHES.items():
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
        rows = branch["rows"]
        if branch_spec.get("count") != len(rows):
            raise ValueError("public branch count differs from its manifest: %s" %
                             parent)
        countries = sorted({row.get("country") for row in rows})
        if sorted(branch_spec.get("countries") or []) != countries:
            raise ValueError("public branch countries differ from its manifest: %s" %
                             parent)
        branch_rows.extend(rows)

    proposed = flattened(payloads)
    existing = public_rows + branch_rows
    existing_by_id = {row.get("id"): row for row in existing if row.get("id")}
    existing_ids, existing_names, existing_locals, existing_addresses = (
        collision_maps(existing)
    )
    for row in proposed:
        row_id = row["id"]
        if row_id in existing_ids:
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


def validate_candidate_ledger(payloads):
    ledger = load_json(CANDIDATE_LEDGER)
    if (ledger.get("v") != 1 or ledger.get("country") != "PY" or
            ledger.get("checked") != CHECKED):
        raise ValueError("Paraguay candidate ledger header is stale")
    summary = ledger.get("published_summary") or {}
    if summary != EXPECTED_SUMMARY:
        raise ValueError("Paraguay candidate ledger total is out of sync")
    if published_summary(payloads) != EXPECTED_SUMMARY:
        raise ValueError("Paraguay module summary is out of sync")
    for key in ("candidates", "exclusions", "official_jurisdiction_audit"):
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Paraguay candidate ledger lacks %s" % key)
        for offset, item in enumerate(ledger[key]):
            if not isinstance(item, dict):
                raise ValueError("Paraguay %s item %d is malformed" %
                                 (key, offset))
            bounded_https(item.get("sources"), "Paraguay %s item %d" %
                          (key, offset))
    candidate_ids = [item.get("candidate_id")
                     for item in ledger["candidates"]]
    if any(not value or not re.fullmatch(r"[a-z0-9-]+", value)
           for value in candidate_ids):
        raise ValueError("Paraguay candidate ledger carries an invalid id")
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Paraguay candidate ledger has duplicate ids")
    published_ids = {row["id"] for row in flattened(payloads)}
    if published_ids.intersection(candidate_ids):
        raise ValueError("Paraguay candidate id duplicates a published id")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in
           ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")):
        raise ValueError("Paraguay candidate ledger has forbidden punctuation")
    return ledger


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        validate_public_collisions(payloads)
        validate_candidate_ledger(payloads)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Paraguay: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        totals = published_summary(payloads)
        print(
            "Paraguay: %d current unique worship bodies across %d canonical "
            "branches; %d with email, %d with phone, %d with body-owned site; "
            "%d public email values and %d public phone values" %
            (
                totals["worship_bodies"], len(payloads),
                totals["email_bodies"], totals["phone_bodies"],
                totals["body_owned_sites"], totals["public_email_values"],
                totals["public_phone_values"],
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
