#!/usr/bin/env python3
"""Current officially named Eastern Orthodox bodies in Rwanda.

The Alexandrian and Moscow jurisdictions are documented independently.
Regional records keep each named deanery and its members in the same branch.

    python tools/directory_rwanda.py --check
    python tools/directory_rwanda.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path


INITIAL_CHECKED = "2026-11-15"
CHECKED = "2026-12-16"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "rwanda.json"
DEANERY = "rw-ru-rwanda-deanery"
FORBIDDEN = ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")


ROWS = {
    "ax-kigali": [
        {'id': 'rw-ax-rwamagana-peter-paul',
         'parent': 'ax-kigali',
         'kind': 'parish',
         'rank': 'Cathedral',
         'name': 'Cathedral of the Chief Apostles Peter and Paul in Rwamagana',
         'local': 'Καθεδρικός Ναός των Αγίων Αποστόλων Πέτρου και Παύλου',
         'seat': 'Rwamagana',
         'country': 'RW',
         'sources': ['https://www.patriarchateofalexandria.com/oloklirosi-tis-poimantikis-periodeias-tis-a-th-m-stin-royanta/',
                     'https://www.orthodoxianewsagency.gr/patriarxeia/patriarxio_aleksandrias/prominymata-tis-anastasis-tis-ekklisias-tis-rouantas/',
                     'https://muhaziyacu.rw/amakuru/rwamagana-amafoto-ya-kiliziya-izatahwa-na-papa-wa-orthodox-wenda-kuza-mu-rwanda/'],
         'address': ['Kigabiro, Rwamagana, Rwanda'],
         'dedication': 'Holy Apostles Peter and Paul',
         'checked': '2026-12-16',
         'services': ['Church building closed as of October 23, 2026. Reopening pending.']},
    ],
    "ru-south-africa": [
        {'id': 'rw-ru-rwanda-deanery',
         'parent': 'ru-south-africa',
         'kind': 'diocese',
         'rank': 'Deanery',
         'name': 'Deanery of Rwanda',
         'local': 'Благочиние Республики Руанда',
         'country': 'RW',
         'checked': '2026-12-16',
         'sources': ['https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/',
                     'https://exarchate-africa.ru/en/news/metropolitan-konstantins-first-visit-to-rwanda/'],
         'emails': ['fr.petros4@gmail.com'],
         'contact_checked': '2026-12-16',
         'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/']},
        {'id': 'rw-ru-nyamata-john-chrysostom',
         'parent': 'rw-ru-rwanda-deanery',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Parish of Saint John Chrysostom in Nyamata',
         'local': 'Приход святителя Иоанна Златоуста в Ньямате',
         'seat': 'Nyamata',
         'country': 'RW',
         'sources': ['https://exarchate-africa.ru/novosti/na-prihode-v-nyamate-krestili-21-zhitelya-ruandy/',
                     'https://exarchate-africa.ru/novosti/v-ruande-k-czerkvi-hristovoj-prisoedinilis-eshhe-vosem-chelovek/',
                     'https://exarchate-africa.ru/en/news/metropolitan-konstantins-first-visit-to-rwanda/'],
         'address': ['Nyamata, Bugesera, Rwanda'],
         'dedication': 'Saint John Chrysostom',
         'checked': '2026-12-16'},
        {'id': 'rw-ru-southern-province-dormition',
         'parent': 'rw-ru-rwanda-deanery',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Parish of the Dormition of the Theotokos in Southern Province',
         'local': 'Приход Успения Пресвятой Богородицы',
         'seat': 'Southern Province',
         'country': 'RW',
         'sources': ['https://exarchate-africa.ru/novosti/v-svetlyj-ponedelnik-k-czerkvi-hristovoj-v-ruande-prisoedinilis-pyat-mestnyh-zhitelej/',
                     'https://exarchate-africa.ru/novosti/ierej-georgij-maksimov-posetil-ruandu/']},
        {'id': 'rw-ru-churazo-seraphim-sarov',
         'parent': 'rw-ru-rwanda-deanery',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Parish of Saint Seraphim of Sarov in Curazo',
         'local': 'Приход преподобного Серафима Саровского в Чуразо',
         'seat': 'Curazo',
         'country': 'RW',
         'sources': ['https://exarchate-africa.ru/novosti/prodolzhaetsya-poezdka-missionerskoj-gruppy-pod-rukovodstvom-iereya-georgiya-maksimova/',
                     'https://exarchate-africa.ru/novosti/ierej-georgij-maksimov-posetil-ruandu/',
                     'https://www.rra.gov.rw/fileadmin/user_upload/lgt_all_compressed.pdf#page=147'],
         'address': ['Curazo, Gatore, Kirehe, Rwanda'],
         'dedication': 'Saint Seraphim of Sarov',
         'checked': '2026-12-16'},
        {'id': 'rw-ru-gatore-basil-great',
         'parent': 'rw-ru-rwanda-deanery',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Parish of Saint Basil the Great in Gatore',
         'local': 'Приход святителя Василия Великого в Гаторе',
         'seat': 'Gatore',
         'country': 'RW',
         'sources': ['https://exarchate-africa.ru/novosti/prodolzhaetsya-poezdka-missionerskoj-gruppy-pod-rukovodstvom-iereya-georgiya-maksimova/',
                     'https://exarchate-africa.ru/novosti/ierej-georgij-maksimov-posetil-ruandu/',
                     'https://statistics.gov.rw/sites/default/files/documents/2025-07/RPHC4_Census%20Atlas.pdf#page=54'],
         'address': ['Gatore, Kirehe, Rwanda'],
         'dedication': 'Saint Basil the Great',
         'checked': '2026-12-16'},
        {'id': 'rw-ru-kigali-community',
         'parent': 'rw-ru-rwanda-deanery',
         'kind': 'parish',
         'rank': 'Community',
         'name': 'Russian Orthodox Community in Kigali',
         'local': 'Православная община в Кигали',
         'seat': 'Kigali',
         'country': 'RW',
         'checked': '2026-12-16',
         'address': ['Kigali, Rwanda'],
         'sources': ['https://exarchate-africa.ru/novosti/prodolzhaetsya-poezdka-missionerskoj-gruppy-pod-rukovodstvom-iereya-georgiya-maksimova/',
                     'https://exarchate-africa.ru/novosti/v-stolicze-ruandy-sostoyalos-pashalnoe-bogosluzhenie/',
                     'https://exarchate-africa.ru/en/news/metropolitan-konstantins-first-visit-to-rwanda/']},
    ],
}

EXPECTED = {"ax-kigali": 1, "ru-south-africa": 6}
ENGLISH_NAMES = {
    row["id"]: row["name"] for rows in ROWS.values() for row in rows
}
ENGLISH_SEATS = {
    row["seat"]: row["seat"] for rows in ROWS.values() for row in rows
    if row.get("seat")
}


def clean(source):
    row = {
        key: value for key, value in source.items()
        if value not in (None, "", [])
    }
    row.setdefault("checked", INITIAL_CHECKED)
    sources = list(row.get("sources") or [])
    if not sources or len(sources) > 3:
        raise ValueError("%s must cite one to three sources" % row.get("id"))
    if not all(str(url).startswith("https://") for url in sources):
        raise ValueError("%s carries a non-HTTPS source" % row.get("id"))
    row["sources"] = sources
    row["cite"] = list(sources)
    if row.get("emails") or row.get("phones"):
        contacts = row.get("contact_sources") or []
        if row.get("contact_checked") != CHECKED or not contacts:
            raise ValueError("%s lacks verified public contact evidence" % row["id"])
        if len(contacts) > 3 or not all(url.startswith("https://") for url in contacts):
            raise ValueError("%s has invalid contact sources" % row["id"])
    rendered = json.dumps(row, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("%s carries forbidden punctuation or encoding" %
                         row.get("id"))
    return row


def build():
    payloads = {}
    seen = set(ROWS)
    for parent, source_rows in ROWS.items():
        rows = []
        branch_seen = {parent}
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            if not row_id or row_id in seen:
                raise ValueError("duplicate or missing id: %s" % row_id)
            if not re.fullmatch(r"[a-z0-9-]+", row_id):
                raise ValueError("%s is not a stable ASCII id" % row_id)
            if row.get("parent") not in branch_seen:
                raise ValueError("%s hangs off an unlisted parent" % row_id)
            if row.get("country") != "RW":
                raise ValueError("%s is outside Rwanda" % row_id)
            if row.get("kind") == "diocese":
                if row_id != DEANERY or row.get("rank") != "Deanery":
                    raise ValueError("%s is not the verified deanery" % row_id)
                branch_seen.add(row_id)
            elif row.get("kind") != "parish":
                raise ValueError("%s has an unsupported kind" % row_id)
            if not row.get("name") or not row.get("local"):
                raise ValueError("%s lacks a usable name" % row_id)
            seen.add(row_id)
            rows.append(row)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s must publish exactly %d rows" %
                             (parent, EXPECTED[parent]))
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "country": "RW",
            "rows": rows,
        }
    if set(ENGLISH_NAMES) != seen - set(ROWS):
        raise ValueError("Rwanda English name map is out of sync")
    return payloads


def validate_candidate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if ledger.get("v") != 1 or ledger.get("country") != "RW":
        raise ValueError("Rwanda candidate ledger has the wrong schema")
    if ledger.get("checked") != CHECKED:
        raise ValueError("Rwanda candidate ledger check date is out of sync")
    summary = ledger.get("published_summary") or {}
    if summary.get("total") != sum(EXPECTED.values()):
        raise ValueError("Rwanda candidate ledger total is out of sync")
    for parent, count in EXPECTED.items():
        if summary.get(parent) != count:
            raise ValueError("Rwanda ledger count is out of sync for %s" %
                             parent)
    for key in ("candidates", "source_reconciliations",
                "official_jurisdiction_audit"):
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Rwanda candidate ledger lacks %s" % key)
        for item in ledger[key]:
            sources = item.get("sources") or []
            if not sources or len(sources) > 3:
                raise ValueError("Rwanda ledger item has invalid sources")
            if not all(str(url).startswith("https://") for url in sources):
                raise ValueError("Rwanda ledger item has a non-HTTPS source")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in ("\u2013", "\u2014", "\ufffd")):
        raise ValueError("Rwanda candidate ledger has forbidden punctuation")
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
        print("directory Rwanda: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print("Rwanda: 7 current bodies across 2 jurisdictions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
