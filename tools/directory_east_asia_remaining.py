#!/usr/bin/env python3
"""Current exact Orthodox bodies in Taiwan and North Korea.

Macao is within the current territory of the Ecumenical Patriarchate's
Metropolis of Hong Kong, but its current directory names no exact worship
body there. That bounded zero-body result remains in the candidate ledger.

    python tools/directory_east_asia_remaining.py --check
    python tools/directory_east_asia_remaining.py --check --check-live
    python tools/directory_east_asia_remaining.py --dump
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "east_asia_remaining.json"
)
COUNTRIES = {"KP", "TW"}

EP_TAIWAN = "https://omhksea.org/metropolis-of-hong-kong/taiwan-2"
EP_SCOPE = "https://omhksea.org/metropolis-of-hong-kong"
MP_TAIWAN_2025 = "https://mospat.ru/en/news/92829/"
MP_CHINA_2024 = "https://mospat.ru/en/news/92369/"
MP_TAIWAN_BODY = "https://ko-fi.com/orthodoxchurchtaiwan"
MP_KOREA_ROSTER = (
    "https://churchkr.com/en/"
    "temple-of-the-trinity-of-the-life-giving-in-pyongyang/"
)
MP_PYONGYANG_2026 = "https://mospat.ru/en/news/94486/"


ROWS = {'ep-hongkong': [{'id': 'tw-ep-new-taipei-holy-trinity',
                  'parent': 'ep-hongkong',
                  'kind': 'parish',
                  'rank': 'Parish',
                  'name': 'Holy Trinity Orthodox Church in New Taipei City',
                  'local': 'Holy Trinity Orthodox Church',
                  'seat': 'New Taipei City',
                  'country': 'TW',
                  'dedication': 'The Holy Trinity',
                  'address': ['B8, 4th Floor, No. 389-12, Siyuan Road',
                              'Xindian District, New Taipei City 23150, Taiwan'],
                  'site': 'https://theological.asia/',
                  'emails': ['church@orthodox.tw'],
                  'checked': '2026-12-16',
                  'contact_checked': '2026-12-16',
                  'sources': ['https://omhksea.org/metropolis-of-hong-kong/taiwan-2',
                              'https://theological.asia/welcome/',
                              'https://theological.asia/mrt/'],
                  'contact_sources': ['https://omhksea.org/metropolis-of-hong-kong/taiwan-2',
                                      'https://theological.asia/welcome/'],
                  'phones': ['+886282189009']},
                 {'id': 'tw-ep-kaohsiung-orthodox-gathering',
                  'parent': 'tw-ep-new-taipei-holy-trinity',
                  'country': 'TW',
                  'kind': 'parish',
                  'rank': 'Mission',
                  'seat': 'Kaohsiung',
                  'name': 'Holy Trinity Orthodox Gathering in Kaohsiung',
                  'local': '高雄東正教聖禮儀聚會',
                  'address': ['Le Phare 新左營館, MR501', '高雄市左營區站前北路1號4樓'],
                  'services': ['Divine Liturgy on announced dates. Contact Holy Trinity '
                               'Orthodox Church for the next service.'],
                  'phones': ['+886282189009'],
                  'emails': ['church@orthodox.tw'],
                  'contact_sources': ['https://theological.asia/welcome/',
                                      'https://omhksea.org/metropolis-of-hong-kong/taiwan-2'],
                  'contact_checked': '2026-12-16',
                  'sources': ['https://theological.asia/liturgy-at-%E9%AB%98%E9%9B%84-2/',
                              'https://theological.asia/liturgy-at-%E9%AB%98%E9%9B%84%E5%B8%82/',
                              'https://khmice.kcg.gov.tw/xcvenue/cont?sid=0Q148539689949206028&xsmsid=0N222391411901281306'],
                  'checked': '2026-12-16'}],
 'russia': [{'id': 'tw-ru-taipei-holy-cross',
             'parent': 'russia',
             'kind': 'parish',
             'rank': 'Parish',
             'name': 'Exaltation of the Holy Cross Parish in Taipei',
             'local': 'Крестовоздвиженский приход в Тайбэе',
             'seat': 'Taipei',
             'country': 'TW',
             'dedication': 'The Exaltation of the Holy Cross',
             'address': ['No. 49 Xiamen Street', 'Zhongzheng District, Taipei, Taiwan'],
             'site': 'https://www.orthodoxtaiwan.com/',
             'checked': '2026-12-16',
             'sources': ['https://mospat.ru/en/news/92829/',
                         'https://www.orthodoxtaiwan.com/',
                         'https://www.orthodoxtaiwan.com/contact'],
             'phones': ['+886979122000'],
             'emails': ['integralo@rogers.com'],
             'contact_sources': ['https://www.orthodoxtaiwan.com/contact'],
             'contact_checked': '2026-12-16'},
            {'id': 'tw-ru-hsinchu-orthodox-community',
             'parent': 'tw-ru-taipei-holy-cross',
             'country': 'TW',
             'kind': 'parish',
             'rank': 'Filial',
             'seat': 'Hsinchu',
             'name': 'Russian Orthodox Community in Hsinchu',
             'local': '新竹堂區',
             'address': ['新竹市中正路186巷16號2樓'],
             'phones': ['+886979122000'],
             'emails': ['integralo@rogers.com'],
             'contact_sources': ['https://www.orthodoxtaiwan.com/contact'],
             'contact_checked': '2026-12-16',
             'sources': ['https://www.orthodoxtaiwan.com/contact',
                         'https://www.orthodoxtaiwan.com/',
                         'https://mospat.ru/en/news/92829/'],
             'checked': '2026-12-16'},
            {'id': 'tw-ru-taichung-orthodox-community',
             'parent': 'tw-ru-taipei-holy-cross',
             'country': 'TW',
             'kind': 'parish',
             'rank': 'Filial',
             'seat': 'Taichung',
             'name': 'Russian Orthodox Community in Taichung',
             'local': '台中堂區',
             'address': ['台中市民權路559號3樓'],
             'phones': ['+886979122000'],
             'emails': ['integralo@rogers.com'],
             'contact_sources': ['https://www.orthodoxtaiwan.com/contact'],
             'contact_checked': '2026-12-16',
             'sources': ['https://www.orthodoxtaiwan.com/contact',
                         'https://www.orthodoxtaiwan.com/',
                         'https://mospat.ru/en/news/92829/'],
             'checked': '2026-12-16'},
            {'id': 'tw-ru-kaohsiung-orthodox-community',
             'parent': 'tw-ru-taipei-holy-cross',
             'country': 'TW',
             'kind': 'parish',
             'rank': 'Filial',
             'seat': 'Kaohsiung',
             'name': 'Russian Orthodox Community in Kaohsiung',
             'local': '高雄堂區',
             'address': ['高雄市藍田路656號'],
             'phones': ['+886979122000'],
             'emails': ['integralo@rogers.com'],
             'contact_sources': ['https://www.orthodoxtaiwan.com/contact'],
             'contact_checked': '2026-12-16',
             'sources': ['https://www.orthodoxtaiwan.com/contact',
                         'https://www.orthodoxtaiwan.com/',
                         'https://mospat.ru/en/news/92829/'],
             'checked': '2026-12-16'}],
 'ru-korea': [{'id': 'kp-ru-pyongyang-life-giving-trinity',
               'parent': 'ru-korea',
               'kind': 'parish',
               'rank': 'Church',
               'name': 'Church of the Life-Giving Trinity in Pyongyang',
               'local': 'Храм Живоначальной Троицы в Пхеньяне',
               'seat': 'Pyongyang',
               'country': 'KP',
               'dedication': 'The Life-Giving Trinity',
               'address': ['Chonbek District, Pyongyang'],
               'emails': ['korthodox19@gmail.com'],
               'phones': ['+82 10 2783 8771', '+82 10 4316 2046'],
               'checked': '2026-11-28',
               'contact_checked': '2026-11-28',
               'sources': ['https://churchkr.com/en/temple-of-the-trinity-of-the-life-giving-in-pyongyang/',
                           'https://mospat.ru/en/news/94486/'],
               'contact_sources': ['https://churchkr.com/en/temple-of-the-trinity-of-the-life-giving-in-pyongyang/']}]}

CONTACT_REVIEW = {'kp-ru-pyongyang-life-giving-trinity': {'checked': '2026-12-16',
                                         'contact_checked': '2026-12-16',
                                         'address': ['Jongbaek-dong 2, Rangnang-guyok',
                                                     'Pyongyang, DPRK'],
                                         'phones': ['+850 2 381 4650',
                                                    '+82 10 2783 8771',
                                                    '+82 10 4316 2046'],
                                         'contact_sources': ['https://exarchate.asia/karta-prihodov/',
                                                             'https://churchkr.com/en/temple-of-the-trinity-of-the-life-giving-in-pyongyang/'],
                                         'sources': ['https://exarchate.asia/karta-prihodov/',
                                                     'https://churchkr.com/en/temple-of-the-trinity-of-the-life-giving-in-pyongyang/',
                                                     'https://mospat.ru/en/news/94486/']}}

for row in [item for branch in ROWS.values() for item in branch]:
    row.update(CONTACT_REVIEW.get(row["id"], {}))


ALL_ROWS = [item for rows in ROWS.values() for item in rows]
ENGLISH_NAMES = {item["id"]: item["name"] for item in ALL_ROWS}
ENGLISH_SEATS = {item["seat"]: item["seat"] for item in ALL_ROWS}
EXPECTED = {"ep-hongkong": 2, "russia": 4, "ru-korea": 1}
EXPECTED_SUMMARY = {'by_country': {'KP': 1, 'TW': 6},
 'by_parent': {'ep-hongkong': 1,
               'ru-korea': 1,
               'russia': 1,
               'tw-ep-new-taipei-holy-trinity': 1,
               'tw-ru-taipei-holy-cross': 3},
 'by_rank': {'Church': 1, 'Filial': 3, 'Mission': 1, 'Parish': 2},
 'total': 7,
 'contact_bodies': 7,
 'email_bodies': 7,
 'phone_bodies': 7,
 'public_email_values': 7,
 'public_phone_values': 9,
 'body_owned_sites': 2,
 'address_bodies': 7}
ALLOWED_RANKS = {"Church", "Filial", "Mission", "Parish"}
FORBIDDEN = (
    "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd"
)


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


def clean(source):
    item = {key: value for key, value in source.items()
            if value not in (None, "", [])}
    row_id = item.get("id")
    if item.get("checked") not in {CHECKED, "2026-12-16"}:
        raise ValueError("%s has the wrong checked date" % row_id)
    if not row_id or not re.fullmatch(r"[a-z0-9-]+", row_id):
        raise ValueError("%s is not a stable ASCII id" % row_id)
    if item.get("country") not in COUNTRIES:
        raise ValueError("%s has an unexpected country" % row_id)
    if item.get("kind") != "parish" or item.get("rank") not in ALLOWED_RANKS:
        raise ValueError("%s has an unsupported type" % row_id)
    for key in ("name", "local", "seat"):
        if not item.get(key):
            raise ValueError("%s lacks %s" % (row_id, key))
    item["sources"] = bounded_https(item.get("sources"), row_id)
    item["cite"] = list(item["sources"])
    for key in ("address", "emails", "phones"):
        if item.get(key) and (
                not isinstance(item[key], list) or
                not all(isinstance(value, str) and value.strip()
                        for value in item[key])):
            raise ValueError("%s has invalid %s" % (row_id, key))
    emails = item.get("emails") or []
    if len(emails) != len({value.casefold() for value in emails}) or any(
            not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value)
            for value in emails):
        raise ValueError("%s has invalid or duplicate email" % row_id)
    phones = item.get("phones") or []
    if len(phones) != len(set(phones)) or any(
            len(re.sub(r"\D", "", value)) < 8 for value in phones):
        raise ValueError("%s has invalid or duplicate phone" % row_id)
    if emails or phones:
        if item.get("contact_checked") != item["checked"]:
            raise ValueError("%s lacks a current contact check" % row_id)
        item["contact_sources"] = bounded_https(
            item.get("contact_sources"), "%s contact" % row_id)
    elif item.get("contact_sources") or item.get("contact_checked"):
        raise ValueError("%s has contact metadata without contacts" % row_id)
    if item.get("site") and not item["site"].startswith("https://"):
        raise ValueError("%s carries a non-HTTPS body site" % row_id)
    rendered = json.dumps(item, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("%s carries forbidden punctuation" % row_id)
    return item


def summary(rows):
    return {
        "by_country": dict(sorted(Counter(
            item["country"] for item in rows).items())),
        "by_parent": dict(sorted(Counter(
            item["parent"] for item in rows).items())),
        "by_rank": dict(sorted(Counter(
            item["rank"] for item in rows).items())),
        "total": len(rows),
        "contact_bodies": sum(bool(item.get("emails") or item.get("phones"))
                              for item in rows),
        "email_bodies": sum(bool(item.get("emails")) for item in rows),
        "phone_bodies": sum(bool(item.get("phones")) for item in rows),
        "public_email_values": sum(len(item.get("emails") or [])
                                   for item in rows),
        "public_phone_values": sum(len(item.get("phones") or [])
                                   for item in rows),
        "body_owned_sites": sum(bool(item.get("site")) for item in rows),
        "address_bodies": sum(bool(item.get("address")) for item in rows),
    }


def check_ledger():
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("checked") != CHECKED or
            ledger.get("countries") != ["KP", "MO", "TW"]):
        raise ValueError("candidate ledger header is stale")
    if ledger.get("published_summary") != EXPECTED_SUMMARY:
        raise ValueError("candidate ledger summary is out of sync")
    if ledger.get("zero_exact_body_countries") != ["MO"]:
        raise ValueError("zero-body audit is out of sync")
    candidates = ledger.get("candidates") or []
    audits = ledger.get("official_jurisdiction_audit") or []
    if len(candidates) != 4 or len(audits) != 4:
        raise ValueError("candidate or jurisdiction audit count is stale")
    ids = [entry.get("candidate_id") for entry in candidates]
    if len(ids) != len(set(ids)) or any(not value for value in ids):
        raise ValueError("candidate ids are missing or duplicated")
    for entry in candidates + audits:
        bounded_https(entry.get("sources"), entry.get("candidate_id") or
                      entry.get("jurisdiction") or "ledger entry")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("candidate ledger carries forbidden punctuation")


def build():
    payloads = {}
    seen = set(ROWS)
    all_rows = []
    for parent, source_rows in ROWS.items():
        rows = []
        parents = {parent}
        countries = set()
        for source in source_rows:
            item = clean(source)
            row_id = item["id"]
            if row_id in seen:
                raise ValueError("duplicate row id: %s" % row_id)
            if item.get("parent") not in parents:
                raise ValueError("%s belongs to the wrong parent" % row_id)
            seen.add(row_id)
            parents.add(row_id)
            countries.add(item["country"])
            rows.append(item)
            all_rows.append(item)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s must publish %d rows" %
                             (parent, EXPECTED[parent]))
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "countries": sorted(countries),
            "rows": rows,
        }
    observed = summary(all_rows)
    if observed != EXPECTED_SUMMARY:
        raise ValueError("summary mismatch: %s" % observed)
    if set(ENGLISH_NAMES) != {item["id"] for item in all_rows}:
        raise ValueError("English name map is out of sync")
    check_ledger()
    return payloads


LIVE_CHECKS = {
    MP_TAIWAN_2025: "Exaltation of the Holy Cross Parish in Taipei",
    MP_CHINA_2024: "Holy Cross parish in Taipei",
    MP_KOREA_ROSTER: "Church of the Life-Giving Trinity in Pyongyang",
    MP_PYONGYANG_2026: "twentieth anniversary",
}


def check_live():
    for url, marker in LIVE_CHECKS.items():
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8", "replace")
        if marker.casefold() not in body.casefold():
            raise ValueError("%s lacks live marker %r" % (url, marker))
    return len(LIVE_CHECKS)


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        live = check_live() if args.check_live else 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory remaining East Asia: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("East Asia remaining: 7 current bodies, 1 zero-body audit%s" %
          ("; %d live sources checked" % live if live else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
