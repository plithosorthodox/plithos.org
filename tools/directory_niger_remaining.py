#!/usr/bin/env python3
"""Bounded exact-current audit for canonical Eastern Orthodox bodies in Niger.

Current church reports establish recurring Orthodox worship at a named host
venue in Niamey.

    python tools/directory_niger_remaining.py --check
    python tools/directory_niger_remaining.py --check --check-live
    python tools/directory_niger_remaining.py --dump
"""

import argparse
import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen


CHECKED = "2026-12-16"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "tools" / "directory_candidates" / "niger_remaining.json"
RU_NORTH = (
    "https://exarchate-africa.ru/en/dioceses_cat/"
    "diocese-of-north-africa/"
)
AX_NIGERIA = (
    "https://www.patriarchateofalexandria.com/archdioceses/"
    "iera-mitropoli-nigirias/"
)
AX_HIERARCHY = (
    "https://www.patriarchateofalexandria.com/archdioceses/?lang=en"
)
NIAMEY_PASCHA = (
    "https://exarchate-africa.ru/fotoalbomy/"
    "pashalnoe-bogosluzhenie-soversheno-v-stenah-russkogo-doma-v-stolicze-nigera/"
)
NIAMEY_SEPTEMBER = (
    "https://exarchate-africa.ru/en/news/"
    "the-dean-of-the-west-african-ecclesiastical-district-visited-niger/"
)
NIAMEY_HOST = "https://rutube.ru/channel/79548305/"
NIAMEY_WORSHIP = {
    "id": "ne-ru-niamey-russian-house",
    "parent": "ru-north-africa",
    "country": "NE",
    "kind": "parish",
    "rank": "Recurring Worship Site",
    "name": "Orthodox Worship at the Russian House in Niamey",
    "local": "Maison russe de Niamey (offices orthodoxes)",
    "seat": "Niamey",
    "address": [
        "Maison russe du Centre de diplomatie publique, Koira Kano",
        "Niamey, Niger",
    ],
    "sources": [NIAMEY_PASCHA, NIAMEY_SEPTEMBER, NIAMEY_HOST],
    "checked": CHECKED,
}

ROWS = {"ru-north-africa": [NIAMEY_WORSHIP]}
ENGLISH_NAMES = {NIAMEY_WORSHIP["id"]: NIAMEY_WORSHIP["name"]}
ENGLISH_SEATS = {"Niamey": "Niamey"}
EXPECTED_SUMMARY = {
    "by_country": {"NE": 1},
    "by_parent": {"ru-north-africa": 1},
    "total": 1,
    "contact_bodies": 0,
    "email_bodies": 0,
    "phone_bodies": 0,
    "public_email_values": 0,
    "public_phone_values": 0,
    "body_owned_sites": 0,
    "address_bodies": 1,
}
LIVE_SOURCES = [RU_NORTH, AX_NIGERIA, AX_HIERARCHY,
                NIAMEY_PASCHA, NIAMEY_SEPTEMBER, NIAMEY_HOST]


def build():
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if ledger.get("checked") != CHECKED:
        raise ValueError("candidate ledger has the wrong checked date")
    if ledger.get("published_summary") != EXPECTED_SUMMARY:
        raise ValueError("candidate ledger summary is out of sync")
    if ledger.get("country") != "NE":
        raise ValueError("candidate ledger has the wrong country")
    for group in ("candidates", "official_jurisdiction_audit"):
        for item in ledger.get(group) or []:
            sources = item.get("sources") or []
            if not sources or len(sources) > 3:
                raise ValueError("%s entry must cite one to three sources" % group)
            if not all(isinstance(url, str) and url.startswith("https://")
                       for url in sources):
                raise ValueError("%s entry carries a non-HTTPS source" % group)
    if (len(ROWS["ru-north-africa"]) != EXPECTED_SUMMARY["total"] or
            NIAMEY_WORSHIP["parent"] != "ru-north-africa" or
            NIAMEY_WORSHIP["country"] != ledger["country"] or
            NIAMEY_WORSHIP["rank"] != "Recurring Worship Site"):
        raise ValueError("worship row is outside the audited scope")
    if (not NIAMEY_WORSHIP["address"] or
            any(NIAMEY_WORSHIP.get(field) for field in ("site", "emails", "phones"))):
        raise ValueError("hosted venue must carry its address and church-specific contacts only")
    sources = NIAMEY_WORSHIP["sources"]
    if (not 1 <= len(sources) <= 3 or len(set(sources)) != len(sources) or
            not all(source.startswith("https://") for source in sources)):
        raise ValueError("worship row requires one to three HTTPS sources")
    return {
        "ru-north-africa": {
            "v": 1,
            "parent": "ru-north-africa",
            "countries": ["NE"],
            "rows": [dict(NIAMEY_WORSHIP, cite=list(sources))],
        },
    }


def check_live():
    for url in LIVE_SOURCES:
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=30) as response:
            if response.status != 200:
                raise ValueError("live source returned %s: %s" %
                                 (response.status, url))
            content_type = response.headers.get("Content-Type", "").lower()
            if "html" not in content_type:
                raise ValueError("live source is not HTML: %s" % url)


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        if args.check_live:
            check_live()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Niger audit: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("Niger: one current hosted Orthodox worship site in Niamey")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
