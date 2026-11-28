#!/usr/bin/env python3
"""Bounded exact-current audit for canonical Eastern Orthodox bodies in Niger.

Current competent sources establish territorial responsibility but no exact
separately organized worship body. The empty contribution is intentional and
keeps the audit in the reproducible directory chain.

    python tools/directory_niger_remaining.py --check
    python tools/directory_niger_remaining.py --check --check-live
    python tools/directory_niger_remaining.py --dump
"""

import argparse
import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen


CHECKED = "2026-11-28"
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

ROWS = {}
ENGLISH_NAMES = {}
ENGLISH_SEATS = {}
EXPECTED_SUMMARY = {
    "by_country": {},
    "by_parent": {},
    "total": 0,
    "contact_bodies": 0,
    "email_bodies": 0,
    "phone_bodies": 0,
    "public_email_values": 0,
    "public_phone_values": 0,
    "body_owned_sites": 0,
    "address_bodies": 0,
}
LIVE_SOURCES = [RU_NORTH, AX_NIGERIA, AX_HIERARCHY]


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
    return {}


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
    print("Niger: no exact current separately named canonical Eastern "
          "Orthodox worship body in the competent current rosters")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
