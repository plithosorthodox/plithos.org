#!/usr/bin/env python3
"""Audit exact current bodies in the three United States Pacific territories.

Current competent Church rosters do not name a publishable Eastern Orthodox
parish, mission, chapel, monastery, or recurring worship site in Guam, the
Northern Mariana Islands, or American Samoa. A proposed Guam mission and a
Saipan parish claiming ROCOR affiliation remain in the synchronized candidate
ledger because neither currently appears in the competent jurisdiction roster.

    python tools/directory_us_pacific_territories.py --check
    python tools/directory_us_pacific_territories.py --check --check-live
    python tools/directory_us_pacific_territories.py --dump
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from urllib.request import Request, urlopen


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "us_pacific_territories.json"
)
DIRECTORY = ROOT / "data" / "directory.v1.json"
COUNTRIES = {"AS", "GU", "MP"}
PACKAGE_FILES = {
    "tools/directory_pacific_islands.py",
    "tools/directory_pacific_islands_remaining.py",
    "tools/directory_philippines.py",
}

ASSEMBLY_GU = (
    "https://www.assemblyofbishops.org/directories/parishes/"
    "?radius=500&search_address=Guam&search_coordinates="
    "%2813.4443%2C+144.7937%29&search_error=OK&searchType=proximity"
)
ASSEMBLY_MP = (
    "https://www.assemblyofbishops.org/directories/parishes/"
    "?radius=500&search_address=Saipan%2C+Northern+Mariana+Islands&"
    "search_coordinates=%2815.1778%2C+145.75097%29&search_error=OK&"
    "searchType=proximity"
)
ASSEMBLY_AS = (
    "https://www.assemblyofbishops.org/directories/parishes/"
    "?radius=500&search_address=Pago+Pago%2C+American+Samoa&"
    "search_coordinates=%28-14.271%2C+-170.1322%29&search_error=OK&"
    "searchType=proximity"
)
WAD_PACIFIC = "https://www.wadiocese.org/churches?ds_deanery=Pacific"
WAD_CLERGY = "https://www.wadiocese.org/clergy"
ROCOR_LISTINGS = "https://directory.synod.com/listings/"
ROCOR_CLERGY = "https://directory.synod.com/clergy"
SAIPAN_SITE = "https://orthodoxsaipan.org/"
GUAM_SITE = "https://orthodoxguam.net/"
GOAA_LOCATIONS = (
    "https://greekorthodox.org.au/wp-json/wp/v2/"
    "churches_locations?per_page=100"
)
NZ_METROPOLIS = (
    "https://ec-patr.org/entities/iera-mitropoli-neas-zilandias/"
)
MOSCOW_SE_ASIA = "https://exarchate.asia/en/karta-prihodov/"
ROMANIAN_NZ = "https://roeanz.com.au/eparhia/noua-zeelanda"
BULGARIAN_DIRECTORY = "https://www.bulgariandiocese.org/parishdirectory"
UKRAINIAN_OCEANIA = "https://www.uocofausandnz.org/parishes"
MACEDONIAN_OCEANIA = (
    "https://www.mocdanz.org.au/wp-json/wp/v2/pages?per_page=100"
)


# No exact current body met the publication threshold in this audit.
ROWS = []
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
EXPECTED_HOLDS = {
    "by_country": {"GU": 1, "MP": 1},
    "by_jurisdiction": {
        "Russian Orthodox Church Outside of Russia": 1,
        "Unstated": 1,
    },
    "total": 2,
}
EXPECTED_HOLD_CONTACTS = {
    "address_bodies": 1,
    "body_owned_sites": 2,
    "contact_bodies": 1,
    "email_bodies": 1,
    "phone_bodies": 1,
    "public_email_values": 2,
    "public_phone_values": 2,
}
REQUIRED_ASSEMBLY_JURISDICTIONS = {
    "ACROD",
    "Albanian",
    "Antiochian",
    "Bulgarian",
    "Georgian",
    "GOA",
    "Moscow",
    "OCA",
    "ROCOR",
    "Romanian",
    "Serbian",
    "UOCUSA",
}
FORBIDDEN = (
    "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd",
)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def summary(rows):
    return {
        "by_country": dict(sorted(Counter(
            row["country"] for row in rows
        ).items())),
        "by_parent": dict(sorted(Counter(
            row["parent"] for row in rows
        ).items())),
        "total": len(rows),
        "contact_bodies": sum(bool(row.get("emails") or row.get("phones"))
                              for row in rows),
        "email_bodies": sum(bool(row.get("emails")) for row in rows),
        "phone_bodies": sum(bool(row.get("phones")) for row in rows),
        "public_email_values": sum(len(row.get("emails") or [])
                                   for row in rows),
        "public_phone_values": sum(len(row.get("phones") or [])
                                   for row in rows),
        "body_owned_sites": sum(bool(row.get("site")) for row in rows),
        "address_bodies": sum(bool(row.get("address")) for row in rows),
    }


def hold_summary(candidates):
    return {
        "by_country": dict(sorted(Counter(
            item["country"] for item in candidates
        ).items())),
        "by_jurisdiction": dict(sorted(Counter(
            item["jurisdiction"] for item in candidates
        ).items())),
        "total": len(candidates),
    }


def hold_contact_summary(candidates):
    return {
        "address_bodies": sum(bool(item.get("address"))
                              for item in candidates),
        "body_owned_sites": sum(bool(item.get("site"))
                                for item in candidates),
        "contact_bodies": sum(bool(item.get("emails") or item.get("phones"))
                              for item in candidates),
        "email_bodies": sum(bool(item.get("emails"))
                            for item in candidates),
        "phone_bodies": sum(bool(item.get("phones"))
                            for item in candidates),
        "public_email_values": sum(len(item.get("emails") or [])
                                   for item in candidates),
        "public_phone_values": sum(len(item.get("phones") or [])
                                   for item in candidates),
    }


def bounded_sources(values, label):
    items = list(values or [])
    if not items or len(items) > 3:
        raise ValueError("%s must cite one to three sources" % label)
    if len(items) != len(set(items)):
        raise ValueError("%s repeats a source" % label)
    if not all(isinstance(url, str) and url.startswith("https://")
               for url in items):
        raise ValueError("%s carries a non-HTTPS source" % label)
    return items


def validate_contacts(candidate):
    candidate_id = candidate["candidate_id"]
    emails = candidate.get("emails") or []
    phones = candidate.get("phones") or []
    if len(emails) != len({value.casefold() for value in emails}) or any(
            not EMAIL_RE.fullmatch(value) for value in emails):
        raise ValueError("%s has invalid or duplicate email" % candidate_id)
    if len(phones) != len(set(phones)) or any(
            not value.startswith("+") or len(re.sub(r"\D", "", value)) < 8
            for value in phones):
        raise ValueError("%s has invalid or duplicate phone" % candidate_id)
    if candidate.get("contact_checked") != CHECKED:
        raise ValueError("%s has a stale contact check" % candidate_id)
    if not candidate.get("contact_scope"):
        raise ValueError("%s lacks contact scope" % candidate_id)
    bounded_sources(candidate.get("contact_sources"),
                    "%s contact" % candidate_id)


def validate_ledger(ledger):
    if ledger.get("v") != 1 or ledger.get("checked") != CHECKED:
        raise ValueError("candidate ledger header is stale")
    if set(ledger.get("countries") or []) != COUNTRIES:
        raise ValueError("candidate ledger country coverage changed")
    if ledger.get("published_summary") != EXPECTED_SUMMARY:
        raise ValueError("candidate ledger publication summary is out of sync")

    assembly = set(ledger.get("assembly_jurisdictions_checked") or [])
    if assembly != REQUIRED_ASSEMBLY_JURISDICTIONS:
        raise ValueError("Assembly jurisdiction coverage is incomplete")

    candidates = ledger.get("candidates") or []
    candidate_ids = set()
    for item in candidates:
        candidate_id = item.get("candidate_id")
        if (not candidate_id or candidate_id in candidate_ids or
                not re.fullmatch(r"[a-z0-9-]+", candidate_id)):
            raise ValueError("duplicate or invalid candidate id: %s" %
                             candidate_id)
        candidate_ids.add(candidate_id)
        if item.get("country") not in COUNTRIES:
            raise ValueError("%s is outside the country scope" % candidate_id)
        if item.get("status") != "held":
            raise ValueError("%s is not explicitly held" % candidate_id)
        for key in (
                "jurisdiction", "name", "local", "rank", "dedication",
                "address", "site", "higher_level_site", "reason", "checked",
                "contact_checked"):
            if key not in item:
                raise ValueError("%s lacks field %s" % (candidate_id, key))
        if item.get("checked") != CHECKED:
            raise ValueError("%s has the wrong checked date" % candidate_id)
        if item.get("site") and not item["site"].startswith("https://"):
            raise ValueError("%s has a non-HTTPS body site" % candidate_id)
        if (item.get("higher_level_site") and
                not item["higher_level_site"].startswith("https://")):
            raise ValueError("%s has a non-HTTPS higher-level site" %
                             candidate_id)
        bounded_sources(item.get("sources"), candidate_id)
        validate_contacts(item)

    if hold_summary(candidates) != EXPECTED_HOLDS:
        raise ValueError("candidate hold summary changed")
    if ledger.get("hold_summary") != EXPECTED_HOLDS:
        raise ValueError("candidate ledger hold summary is out of sync")
    if hold_contact_summary(candidates) != EXPECTED_HOLD_CONTACTS:
        raise ValueError("held contact summary changed")
    if ledger.get("hold_contact_summary") != EXPECTED_HOLD_CONTACTS:
        raise ValueError("candidate ledger contact summary is out of sync")

    audits = ledger.get("country_audit") or []
    audit_countries = [item.get("country") for item in audits]
    if len(audit_countries) != len(COUNTRIES) or set(audit_countries) != COUNTRIES:
        raise ValueError("country audit does not cover each territory once")
    expected_country_holds = {
        country: EXPECTED_HOLDS["by_country"].get(country, 0)
        for country in COUNTRIES
    }
    if {item.get("country"): item.get("held") for item in audits} != expected_country_holds:
        raise ValueError("country audit hold counts are out of sync")
    for item in audits:
        bounded_sources(item.get("sources"), "country %s audit" %
                        item.get("country"))
        if item.get("publishable") != 0 or not item.get("result"):
            raise ValueError("country audit is incomplete")

    jurisdiction_audits = ledger.get("official_jurisdiction_audit") or []
    if len(jurisdiction_audits) < 7:
        raise ValueError("official jurisdiction audit is incomplete")
    for item in jurisdiction_audits:
        bounded_sources(item.get("sources"), "jurisdiction audit")
        if not item.get("jurisdiction") or not item.get("result"):
            raise ValueError("jurisdiction audit lacks identity or result")

    excluded = ledger.get("excluded_discovery_leads") or []
    if len(excluded) != 2:
        raise ValueError("excluded discovery lead audit is incomplete")
    for item in excluded:
        bounded_sources(item.get("sources"), "excluded discovery lead")
        if (item.get("country") not in COUNTRIES or not item.get("name") or
                not item.get("category") or not item.get("reason")):
            raise ValueError("excluded discovery lead lacks required detail")

    package_audit = ledger.get("existing_package_audit") or []
    observed_packages = {
        item.get("file") for item in package_audit if item.get("result")
    }
    if observed_packages != PACKAGE_FILES:
        raise ValueError("existing package audit is incomplete")

    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("candidate ledger carries forbidden punctuation")


def repository_problems(candidate_ids):
    problems = []
    directory = json.loads(DIRECTORY.read_text(encoding="utf-8"))
    base_rows = directory.get("rows") or []
    base_ids = {row.get("id") for row in base_rows}
    collisions = sorted(base_ids & candidate_ids)
    if collisions:
        problems.append("candidate IDs collide with public rows: %s" %
                        ", ".join(collisions))
    existing = sorted(
        row.get("id") for row in base_rows
        if row.get("country") in COUNTRIES
    )
    if existing:
        problems.append("target territories already carry rows: %s" %
                        ", ".join(existing))

    other_candidate_ids = set()
    for path in sorted((ROOT / "tools" / "directory_candidates").glob("*.json")):
        if path.resolve() == LEDGER.resolve():
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            problems.append("cannot inspect %s: %s" % (path.name, exc))
            continue
        for item in payload.get("candidates") or []:
            if item.get("candidate_id"):
                other_candidate_ids.add(item["candidate_id"])
    duplicate_candidates = sorted(candidate_ids & other_candidate_ids)
    if duplicate_candidates:
        problems.append("candidate IDs collide with another ledger: %s" %
                        ", ".join(duplicate_candidates))
    for relative in sorted(PACKAGE_FILES):
        if not (ROOT / relative).is_file():
            problems.append("missing reviewed package: %s" % relative)
    return problems


def build():
    if ROWS or ENGLISH_NAMES or ENGLISH_SEATS:
        raise ValueError("zero-row audit unexpectedly contains publication data")
    observed = summary(ROWS)
    if observed != EXPECTED_SUMMARY:
        raise ValueError("publication summary changed: %s" % observed)
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    validate_ledger(ledger)
    candidate_ids = {
        item["candidate_id"] for item in ledger.get("candidates") or []
    }
    problems = repository_problems(candidate_ids)
    if problems:
        raise ValueError("; ".join(problems))
    return {}


LIVE_CHECKS = (
    (ASSEMBLY_GU, "Your search returned no results", ()),
    (ASSEMBLY_MP, "Your search returned no results", ()),
    (ASSEMBLY_AS, "Your search returned no results", ()),
    (WAD_PACIFIC, "Holy Theotokos of Iveron Orthodox Church",
     ("Saipan", "Guam", "American Samoa")),
    (WAD_CLERGY, "(773) 800-0077", ("Holy Virgin of Vladimir",)),
    (ROCOR_LISTINGS, "Holy Theotokos of Iveron Russian Orthodox Church",
     ("Saipan", "Guam", "American Samoa")),
    (SAIPAN_SITE, "orthodoxsaipan@gmail.com", ()),
    (GUAM_SITE, "Launching Soon", ()),
    (GOAA_LOCATIONS, "Greek Orthodox Archdiocese of Australia",
     ("Guam", "Saipan", "American Samoa")),
    (NZ_METROPOLIS, "Νέας Ζηλανδίας", ("American Samoa",)),
    (MOSCOW_SE_ASIA, "parishes", ("Saipan", "American Samoa")),
    (ROMANIAN_NZ, "Noua Zeeland", ("Guam", "Saipan", "American Samoa")),
    (BULGARIAN_DIRECTORY, "Parish Directory",
     ("Guam", "Saipan", "American Samoa")),
    (UKRAINIAN_OCEANIA, "Parishes", ("Guam", "Saipan", "American Samoa")),
    (MACEDONIAN_OCEANIA, "parish", ("Guam", "Saipan", "American Samoa")),
)


def check_live():
    for url, marker, absent in LIVE_CHECKS:
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=45) as response:
            body = response.read().decode("utf-8", "replace")
        folded = body.casefold()
        if marker.casefold() not in folded:
            raise ValueError("%s lacks live marker %r" % (url, marker))
        found = [value for value in absent if value.casefold() in folded]
        if found:
            raise ValueError("%s unexpectedly names %s" %
                             (url, ", ".join(found)))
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
        print("directory United States Pacific territories: %s" % exc,
              file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps({"branches": payloads}, ensure_ascii=False,
                         indent=2, sort_keys=True))
        return 0
    print("United States Pacific territories: 0 exact current bodies; "
          "2 candidates held in Guam and the Northern Mariana Islands; "
          "American Samoa audited with no exact lead")
    if args.check_live:
        print("United States Pacific live checks passed: %d current sources" %
              live)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
