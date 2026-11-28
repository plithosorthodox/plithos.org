#!/usr/bin/env python3
"""Validated current Eastern Orthodox directory fragments for Ecuador.

Only bodies supported by a competent current Church source are emitted.
Ambiguous, stale, proposed, duplicate, noncanonical, Oriental Orthodox, and
Eastern Catholic leads remain in the companion candidate ledger.

    python tools/directory_ecuador.py --check
    python tools/directory_ecuador.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "ecuador.json"
PUBLIC_DIRECTORY = ROOT / "data" / "directory.v1.json"

SERBIAN_DIOCESE = "https://www.iglesiaortodoxaserbiasca.org/diocesis"
SERBIAN_DIRECTORY = (
    "https://www.iglesiaortodoxaserbiasca.org/_files/ugd/"
    "e8757a_bcd3fd85dc81441196589a1b3065f8bd.pdf"
)
SERBIAN_2025_REPORT = (
    "https://www.iglesiaortodoxaserbiasca.org/_files/ugd/"
    "e8757a_9aa366197ded463990bffda753d9469e.pdf"
)
SERBIAN_PARISH_SITE = "https://parroquiadelaanunciacion.blogspot.com/"

MOSCOW_ROSTER = "https://southamerica.cerkov.ru/xramy-eparxii/"

ROMANIAN_DIRECTORY = (
    "https://www.mitropolia.us/index.php/en/structure/parish-directory"
)
ROMANIAN_ECUADOR = "https://iglesiaortodoxarumana.org/ecuador/"
ROMANIAN_CONTACT = "https://iglesiaortodoxarumana.org/ecuador/contact/"
ROMANIAN_ALMANAC = "https://www.mitropolia.us/pdf/2025.05.15-almanah.pdf"
ROMANIAN_2026_REPORT = (
    "https://mitropolia.us/index.php/en/2068-romanian-orthodoxy-takes-root-"
    "in-latin-america-50-new-faithful-received-into-the-church-between-"
    "pascha-and-pentecost"
)

FORBIDDEN = (
    "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd",
)
ALLOWED_RANKS = {"Mission", "Mission Parish", "Parish"}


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
        "country": "EC",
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


SERBIAN_ROWS = [
    body(
        "ec-sr-guayaquil-annunciation", "sr-buenos-aires",
        "Annunciation of the Mother of God Mission Parish in Guayaquil",
        "Parroquia Misionera Anunciación de la Madre de Dios",
        "Guayaquil", "Mission Parish", "Annunciation of the Mother of God",
        [SERBIAN_DIRECTORY, SERBIAN_2025_REPORT, SERBIAN_PARISH_SITE],
        [
            "Laureles 317, entre Las Aguas y Alianza, Urdesa Central 090507",
            "Guayaquil, Ecuador",
        ],
        site=SERBIAN_PARISH_SITE,
        emails=[
            "o.rafail@gmail.com",
            "padreortodoxobasilio@gmail.com",
            "iglesiaortodoxa.anunciacion@gmail.com",
        ],
        phones=["+593 97 867 8022", "+593 98 583 1818"],
        contact_sources=[SERBIAN_DIRECTORY, SERBIAN_PARISH_SITE],
    ),
]

MOSCOW_ROWS = [
    body(
        "ec-ru-quito-holy-trinity", "ru-argentina-and-south-america",
        "Holy Trinity Parish in Quito",
        "Приход в честь Святой Троицы в Кито",
        "Quito", "Parish", "Holy Trinity", [MOSCOW_ROSTER],
        [
            "Calle Juan León Mera 353 y Robles, Casa de Moscú",
            "Quito, Ecuador",
        ],
        emails=["ecuadortroitsa@gmail.com"],
        phones=["+593 23 300 293", "+593 22 271 289"],
        contact_sources=[MOSCOW_ROSTER],
    ),
]

ROMANIAN_ROWS = [
    body(
        "ec-ro-quito-joseph-partos", "romanian-americas",
        "Saint Joseph the New of Partoș Romanian Orthodox Mission in Quito",
        "Misión Ortodoxa Rumana Santo Jerarca José el Nuevo de Partoș",
        "Quito", "Mission", "Saint Joseph the New of Partoș",
        [ROMANIAN_DIRECTORY, ROMANIAN_ECUADOR, ROMANIAN_2026_REPORT],
        [
            "N1-88, Centro Histórico, Calle Roca Fuerte y Leopoldo Salvador, detrás de la Plaza Santo Domingo",
            "Quito, Ecuador",
        ],
        site=ROMANIAN_ECUADOR,
        emails=[
            "frdanielene@gmail.com",
            "juanadearco_1965@hotmail.es",
            "xavier_quevedo99@hotmail.com",
            "andradabar04@gmail.com",
            "joshua.sam.hamm@gmail.com",
            "irinaisabel93@gmail.com",
        ],
        phones=[
            "+1 585 705 9288",
            "+1 585 924 8737",
            "+57 310 208 7384",
            "+593 98 394 9424",
            "+593 98 256 0755",
            "+593 98 561 0772",
            "+593 95 962 8511",
            "+593 98 300 1592",
        ],
        contact_sources=[ROMANIAN_CONTACT, ROMANIAN_ALMANAC],
    ),
]

ROWS = {
    "sr-buenos-aires": SERBIAN_ROWS,
    "ru-argentina-and-south-america": MOSCOW_ROWS,
    "romanian-americas": ROMANIAN_ROWS,
}
EXPECTED = {
    "sr-buenos-aires": 1,
    "ru-argentina-and-south-america": 1,
    "romanian-americas": 1,
}
EXPECTED_TOTAL = 3

ALL_SOURCE_ROWS = sum(ROWS.values(), [])
ENGLISH_NAMES = {row["id"]: row["name"] for row in ALL_SOURCE_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ALL_SOURCE_ROWS}


def clean(source):
    row = {
        key: value for key, value in source.items()
        if value not in (None, "", [])
    }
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
        contact_sources = list(row.get("contact_sources") or [])
        if not contact_sources or len(contact_sources) > 3:
            raise ValueError("%s lacks bounded contact sources" % row.get("id"))
        if not all(str(url).startswith("https://") for url in contact_sources):
            raise ValueError("%s carries a non-HTTPS contact source" % row.get("id"))
        if row.get("contact_checked") != CHECKED:
            raise ValueError("%s has an undated contact" % row.get("id"))
    elif row.get("contact_sources") or row.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" % row.get("id"))
    return row


def address_key(row):
    values = row.get("address") or []
    if not values:
        return None
    return "|".join(value.casefold().strip() for value in values)


def validate_rows(source_rows, parent, all_seen, all_names, all_addresses):
    rows = []
    for source in source_rows:
        row = clean(source)
        row_id = row.get("id")
        if not row_id or row_id in all_seen:
            raise ValueError("duplicate or missing id: %s" % row_id)
        if not re.fullmatch(r"[a-z0-9-]+", row_id):
            raise ValueError("%s is not a stable ASCII id" % row_id)
        if row.get("parent") != parent or row.get("country") != "EC":
            raise ValueError("%s belongs to the wrong parent or country" % row_id)
        if row.get("kind") != "parish" or row.get("rank") not in ALLOWED_RANKS:
            raise ValueError("%s has an unsupported kind or rank" % row_id)
        if not all(row.get(key) for key in ("name", "local", "seat")):
            raise ValueError("%s lacks a usable name, local name, or seat" % row_id)
        if row["name"][:1].islower() or "  " in row["name"]:
            raise ValueError("%s has malformed English text" % row_id)
        name_key = row["name"].casefold()
        if name_key in all_names:
            raise ValueError("duplicate reader-facing name: %s and %s" % (
                all_names[name_key], row_id,
            ))
        address = row.get("address") or []
        if address and (
                not isinstance(address, list) or
                not all(isinstance(value, str) and value.strip()
                        for value in address)):
            raise ValueError("%s has an invalid address" % row_id)
        physical_key = address_key(row)
        if physical_key and physical_key in all_addresses:
            raise ValueError("duplicate physical address: %s and %s" % (
                all_addresses[physical_key], row_id,
            ))
        rendered = json.dumps(row, ensure_ascii=False)
        if any(mark in rendered for mark in FORBIDDEN):
            raise ValueError("%s has forbidden punctuation or encoding" % row_id)
        all_seen.add(row_id)
        all_names[name_key] = row_id
        if physical_key:
            all_addresses[physical_key] = row_id
        rows.append(row)
    return rows


def validate_public_and_branch_collisions(payloads):
    public = json.loads(PUBLIC_DIRECTORY.read_text(encoding="utf-8"))
    public_root_ids = {row.get("id") for row in public.get("rows", [])}
    public_branch_ids = set((public.get("branches") or {}).keys())
    public_ids = public_root_ids | public_branch_ids
    new_rows = {
        row["id"]: row for payload in payloads.values() for row in payload["rows"]
    }
    new_ids = set(new_rows)
    collision = sorted(new_ids & public_ids)
    if collision:
        raise ValueError("Ecuador ids collide with the public directory: %s" %
                         ", ".join(collision))
    public_ec = [
        row.get("id") for row in public.get("rows", [])
        if row.get("country") == "EC"
    ]
    if public_ec:
        raise ValueError("public root already carries Ecuador rows: %s" %
                         ", ".join(sorted(public_ec)))

    branch_row_ids = set()
    for parent in payloads:
        if parent not in public_root_ids or parent not in public_branch_ids:
            raise ValueError("%s is not a current public branch parent" % parent)
        branch_meta = public["branches"][parent]
        branch_path = ROOT / branch_meta["url"].lstrip("/")
        branch = json.loads(branch_path.read_text(encoding="utf-8"))
        if branch.get("parent") != parent:
            raise ValueError("%s public branch payload has the wrong parent" % parent)
        current_rows = list(branch.get("rows") or [])
        current_ids = {row.get("id") for row in current_rows}
        branch_collision = sorted(new_ids & current_ids)
        current_by_id = {row.get("id"): row for row in current_rows}
        contribution_by_id = {
            row["id"]: row for row in payloads[parent]["rows"]
        }
        for row_id in branch_collision:
            if (row_id not in contribution_by_id or
                    current_by_id[row_id] != contribution_by_id[row_id]):
                raise ValueError(
                    "Ecuador id collides with a different branch row: %s" %
                    row_id)
        existing_ec = [
            row.get("id") for row in current_rows if row.get("country") == "EC"
        ]
        unexpected_ec = sorted(set(existing_ec) - set(contribution_by_id))
        if unexpected_ec:
            raise ValueError("%s carries unexpected Ecuador rows: %s" %
                             (parent, ", ".join(unexpected_ec)))
        branch_row_ids.update(current_ids)
    return public_ids | branch_row_ids


def build():
    all_seen = set(ROWS)
    all_names = {}
    all_addresses = {}
    payloads = {}
    for parent, source_rows in ROWS.items():
        rows = validate_rows(
            source_rows, parent, all_seen, all_names, all_addresses,
        )
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s count changed: %d" % (parent, len(rows)))
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "country": "EC",
            "rows": rows,
        }
    row_ids = {
        row["id"] for payload in payloads.values() for row in payload["rows"]
    }
    if sum(len(payload["rows"]) for payload in payloads.values()) != EXPECTED_TOTAL:
        raise ValueError("Ecuador branch total must remain %d" % EXPECTED_TOTAL)
    if set(ENGLISH_NAMES) != row_ids or len(ENGLISH_NAMES) != EXPECTED_TOTAL:
        raise ValueError("Ecuador English name map is out of sync")
    if set(ENGLISH_SEATS) != {row["seat"] for row in ALL_SOURCE_ROWS}:
        raise ValueError("Ecuador English seat map is out of sync")
    return payloads


def validate_candidate_ledger(reserved_ids, row_ids):
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("country") != "EC" or
            ledger.get("checked") != CHECKED):
        raise ValueError("Ecuador candidate ledger header is stale")
    summary = ledger.get("published_summary") or {}
    expected = dict(EXPECTED)
    expected["worship_bodies"] = EXPECTED_TOTAL
    if summary != expected:
        raise ValueError("Ecuador candidate ledger total is out of sync")

    required_lists = ("candidates", "exclusions", "official_jurisdiction_audit")
    for key in required_lists:
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Ecuador candidate ledger lacks %s" % key)
        for item in ledger[key]:
            sources = item.get("sources") or []
            if not sources or len(sources) > 3:
                raise ValueError("Ecuador ledger item must cite one to three sources")
            if not all(str(url).startswith("https://") for url in sources):
                raise ValueError("Ecuador ledger item carries a non-HTTPS source")

    candidate_ids = []
    candidate_names = set()
    for item in ledger["candidates"]:
        candidate_id = item.get("candidate_id")
        if not candidate_id or not re.fullmatch(r"[a-z0-9-]+", candidate_id):
            raise ValueError("Ecuador candidate ledger carries an invalid id")
        if item.get("country") != "EC":
            raise ValueError("%s is outside Ecuador" % candidate_id)
        name_key = str(item.get("name") or "").casefold().strip()
        if not name_key or name_key in candidate_names:
            raise ValueError("Ecuador candidate ledger has a duplicate name")
        candidate_ids.append(candidate_id)
        candidate_names.add(name_key)
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Ecuador candidate ledger has duplicate ids")
    collisions = sorted(set(candidate_ids) & (reserved_ids | row_ids | set(ROWS)))
    if collisions:
        raise ValueError("candidate ids collide with public or branch ids: %s" %
                         ", ".join(collisions))

    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("Ecuador candidate ledger has forbidden punctuation")
    return ledger


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        reserved_ids = validate_public_and_branch_collisions(payloads)
        row_ids = {
            row["id"] for payload in payloads.values() for row in payload["rows"]
        }
        ledger = validate_candidate_ledger(reserved_ids, row_ids)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        print("directory Ecuador: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        rows = [row for payload in payloads.values() for row in payload["rows"]]
        with_email = sum(1 for row in rows if row.get("emails"))
        with_phone = sum(1 for row in rows if row.get("phones"))
        print(
            "Ecuador: %d current unique worship bodies across %d branches; "
            "%d with email and %d with phone; %d held candidates, %d exclusions, "
            "and %d official jurisdiction audits" % (
                len(rows), len(payloads), with_email, with_phone,
                len(ledger["candidates"]), len(ledger["exclusions"]),
                len(ledger["official_jurisdiction_audit"]),
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
