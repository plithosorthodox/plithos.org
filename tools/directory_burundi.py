#!/usr/bin/env python3
"""Current officially named Eastern Orthodox bodies in Burundi.

The Alexandrian and Moscow jurisdictions are documented independently.
Regional records keep each named deanery and its members in the same branch.

    python tools/directory_burundi.py --check
    python tools/directory_burundi.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path


INITIAL_CHECKED = "2026-11-15"
CHECKED = "2026-12-16"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "burundi.json"
DEANERY = "bi-ru-burundi-deanery"
FORBIDDEN = ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")


ROWS = {
    "ax-bujumbura": [
        {'id': 'bi-ax-bujumbura-dormition-cathedral',
         'parent': 'ax-bujumbura',
         'kind': 'parish',
         'rank': 'Cathedral',
         'name': 'Cathedral of the Dormition of the Theotokos in Bujumbura',
         'local': 'Cathédrale de la Dormition de la Mère de Dieu à Bujumbura',
         'country': 'BI',
         'address': ['Avenue du Congo, Bujumbura, Burundi'],
         'sources': ['https://www.patriarchateofalexandria.com/archdioceses/holy-diocese-of-bujumbura-and-burundi/?lang=en',
                     'https://www.patriarchateofalexandria.com/burundi-accepts-orthodoxy/?lang=en',
                     'https://www.petitfute.com/v48503-bujumbura/c1173-visites-points-d-interet/c925-edifice-religieux/189568-l-eglise-orthodoxe.html'],
         'seat': 'Bujumbura',
         'dedication': 'Dormition of the Theotokos',
         'checked': '2026-12-16'},
        {'id': 'bi-ax-buramata-saint-alexios',
         'parent': 'ax-bujumbura',
         'kind': 'parish',
         'rank': 'Church',
         'name': 'Church of Saint Alexios the Man of God in Buramata',
         'local': "Église Saint-Alexis, l'Homme de Dieu, à Buramata",
         'country': 'BI',
         'sources': ['https://www.patriarchateofalexandria.com/the-patriarch-supports-the-young-refugees-of-burundi/?lang=en&print=print',
                     'https://hristosinafrica.org/tabara-sfanta-cruce-burundi-2026/',
                     'https://www.insbu.bi/populationDataPageBujumburaMpanda'],
         'seat': 'Buramata',
         'address': ['Buramata, zone de Gihanga, commune de Mpanda, Bujumbura, Burundi'],
         'dedication': 'Saint Alexios the Man of God',
         'checked': '2026-12-16'},
        {'id': 'bi-ax-gihunge-saints-athanasius-john',
         'parent': 'ax-bujumbura',
         'kind': 'parish',
         'rank': 'Church',
         'name': 'Church of Saints Athanasios the Great and John the Theologian in Gihungwe',
         'local': 'Église des saints Athanase le Grand et Jean le Théologien à Gihungwe',
         'seat': 'Gihungwe',
         'country': 'BI',
         'checked': '2026-12-16',
         'address': ['Gihungwe, zone de Gihanga, commune de Mpanda, Bujumbura, Burundi'],
         'sources': ['https://www.patriarchateofalexandria.com/burundi-accepts-orthodoxy/?lang=en',
                     'https://hristosinafrica.org/tabara-sfanta-cruce-burundi-2026/',
                     'https://www.insbu.bi/populationDataPageBujumburaMpanda'],
         'dedication': 'Saint Athanasios the Great and Saint John the Theologian'},
        {'id': 'bi-ax-rumonge-saint-iakovos-tsalikis',
         'parent': 'ax-bujumbura',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Parish of Saint Iakovos Tsalikis in Rumonge',
         'local': 'Ιερά Ενορία Αγίου Ιακώβου Τσαλίκη',
         'seat': 'Rumonge',
         'country': 'BI',
         'checked': '2026-12-16',
         'address': ['Rumonge, Burunga, Burundi'],
         'sources': ['https://www.ierapostoli.gr/periodiko/Ierapostolikos_Taxidromos_170.pdf#page=14',
                     'https://orthodoxmission.org.gr/2025/03/the-voice-of-orthodoxy-in-a-distant-land/',
                     'https://www.insbu.bi/populationDataPageBurungaRumonge'],
         'dedication': 'Saint Iakovos Tsalikis'},
    ],
    "ru-south-africa": [
        {'id': 'bi-ru-burundi-deanery',
         'parent': 'ru-south-africa',
         'kind': 'diocese',
         'rank': 'Deanery',
         'name': 'Deanery of Burundi',
         'local': 'Благочиние Республики Бурунди',
         'country': 'BI',
         'checked': '2026-12-16',
         'sources': ['https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/',
                     'https://exarchate-africa.ru/en/news/patriarchal-exarch-of-africa-celebrates-liturgy-at-the-orthodox-community-in-bujumbura-burundi/'],
         'emails': ['rocburundi@gmail.com'],
         'contact_checked': '2026-12-16',
         'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/']},
        {'id': 'bi-ru-rumonge-saint-sergius',
         'parent': 'bi-ru-burundi-deanery',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Parish of Saint Sergius of Radonezh in Rumonge',
         'local': 'Paroisse Saint-Serge-de-Radonège à Rumonge',
         'country': 'BI',
         'sources': ['https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/',
                     'https://exarchate-africa.ru/fr/actualite/le-metropolite-constantin-se-rend-pour-la-premiere-fois-en-republique-du-burundi/',
                     'https://www.insbu.bi/populationDataPageBurungaRumonge'],
         'seat': 'Rumonge',
         'address': ['Rumonge, Burunga, Burundi'],
         'dedication': 'Saint Sergius of Radonezh',
         'emails': ['rocburundi@gmail.com'],
         'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/'],
         'checked': '2026-12-16',
         'contact_checked': '2026-12-16'},
        {'id': 'bi-ru-bujumbura-community',
         'parent': 'bi-ru-burundi-deanery',
         'kind': 'parish',
         'rank': 'Community',
         'name': 'Russian Orthodox Community in Bujumbura',
         'local': 'Православная община города Бужумбура',
         'seat': 'Bujumbura',
         'country': 'BI',
         'checked': '2026-12-16',
         'address': ['Bujumbura, Burundi'],
         'sources': ['https://exarchate-africa.ru/novosti/v-burundi-postroen-vremennyj-hram-i-okazana-pomoshh-shkolnikam-iz-nuzhdayushhihsya-semej/',
                     'https://exarchate-africa.ru/en/news/patriarchal-exarch-of-africa-celebrates-liturgy-at-the-orthodox-community-in-bujumbura-burundi/',
                     'https://exarchate-africa.ru/novosti/pravoslavnye-obshhiny-v-burundi-vstretili-prazdnik-voskreseniya-hristova/']},
        {'id': 'bi-ru-magara-community',
         'parent': 'bi-ru-burundi-deanery',
         'kind': 'parish',
         'rank': 'Community',
         'name': 'Russian Orthodox Community in Magara',
         'local': 'Communauté orthodoxe de Magara',
         'seat': 'Magara',
         'country': 'BI',
         'checked': '2026-12-16',
         'address': ['Magara, Burundi'],
         'sources': ['https://exarchate-africa.ru/en/news/another-community-in-burundi-entered-the-russian-orthodox-church/',
                     'https://exarchate-africa.ru/fr/actualite/burundi-action-humanitaire-pour-les-ecoliers-a-la-paroisse-saint-serge/',
                     'https://exarchate-africa.ru/novosti/v-burundi-postroen-vremennyj-hram-i-okazana-pomoshh-shkolnikam-iz-nuzhdayushhihsya-semej/']},
        {'id': 'bi-ru-ngozi-community',
         'parent': 'bi-ru-burundi-deanery',
         'kind': 'parish',
         'rank': 'Community',
         'name': 'Russian Orthodox Community in Ngozi',
         'local': 'Православная община в Нгози',
         'seat': 'Ngozi',
         'country': 'BI',
         'checked': '2026-12-16',
         'address': ['Gitasi, zone de Mwumba, commune de Ngozi, Butanyerera, Burundi'],
         'sources': ['https://exarchate-africa.ru/novosti/v-s-ngozi-v-burundi-k-czerkvi-hristovoj-prisoedinilsya-21-chelovek/',
                     'https://exarchate-africa.ru/novosti/v-burundi-postroen-vremennyj-hram-i-okazana-pomoshh-shkolnikam-iz-nuzhdayushhihsya-semej/',
                     'https://communengozi.gov.bi/presentation-generale/']},
    ],
}

EXPECTED = {"ax-bujumbura": 4, "ru-south-africa": 5}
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
    for key in ("address", "languages", "founded"):
        if row.get(key) and (
                not isinstance(row[key], list) or
                not all(isinstance(value, str) for value in row[key])):
            raise ValueError("%s has invalid %s" % (row.get("id"), key))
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
            if row.get("country") != "BI":
                raise ValueError("%s is outside Burundi" % row_id)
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
            "country": "BI",
            "rows": rows,
        }
    if set(ENGLISH_NAMES) != seen - set(ROWS):
        raise ValueError("Burundi English name map is out of sync")
    return payloads


def validate_candidate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if ledger.get("v") != 1 or ledger.get("country") != "BI":
        raise ValueError("Burundi candidate ledger has the wrong schema")
    if ledger.get("checked") != CHECKED:
        raise ValueError("Burundi candidate ledger check date is out of sync")
    summary = ledger.get("published_summary") or {}
    if summary.get("total") != sum(EXPECTED.values()):
        raise ValueError("Burundi candidate ledger total is out of sync")
    for parent, count in EXPECTED.items():
        if summary.get(parent) != count:
            raise ValueError("Burundi ledger count is out of sync for %s" %
                             parent)
    for key in ("candidates", "source_reconciliations",
                "official_jurisdiction_audit"):
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Burundi candidate ledger lacks %s" % key)
        for item in ledger[key]:
            sources = item.get("sources") or []
            if not sources or len(sources) > 3:
                raise ValueError("Burundi ledger item has invalid sources")
            if not all(str(url).startswith("https://") for url in sources):
                raise ValueError("Burundi ledger item has a non-HTTPS source")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in ("\u2013", "\u2014", "\ufffd")):
        raise ValueError("Burundi candidate ledger has forbidden punctuation")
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
        print("directory Burundi: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print("Burundi: 9 current bodies across 2 jurisdictions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
