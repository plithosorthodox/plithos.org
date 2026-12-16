#!/usr/bin/env python3
"""Validate standalone Hawaii Orthodox worship-body rows.

Current competent jurisdiction rosters control publication. The dated
Assembly directory and unresolved discovery leads remain in the candidate
ledger for reconciliation.

    python tools/directory_united_states_hawaii.py --check
    python tools/directory_united_states_hawaii.py --check --check-live
    python tools/directory_united_states_hawaii.py --check --dump
"""

import argparse
import html
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent.parent
DIRECTORY_INDEX = ROOT / "data" / "directory.v1.json"
BRANCH_DIR = ROOT / "data" / "directory"
SOURCE_DATA = ROOT / "tools" / "directory_united_states_hawaii.json"
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" / "united_states_hawaii.json"
)
CHECKED = "2026-11-28"
EXPECTED_TOTAL = 8
EXPECTED_COUNTS = {
    "oca-west": 2,
    "ep-san-francisco": 2,
    "ru-western-america-rocor": 3,
    "serbian-western": 1,
}
EXPECTED_RANK_COUNTS = {
    "Mission": 4,
    "Cathedral": 1,
    "Church": 2,
    "Hermitage": 1,
}
EXPECTED_CONTACT_COUNTS = {
    "with_body_site": 7,
    "with_email": 8,
    "with_phone": 7,
    "with_any_contact": 8,
    "email_values": 20,
    "phone_values": 15
}
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"

OCA_ROSTER = "https://www.oca.org/parishes/state/HI"
ASSEMBLY_ROSTER = (
    "https://www.assemblyofbishops.org/directories/parishes?clergy=a"
    "&searchType=parish&state=16"
)
LIVE_EXPECTATIONS = {
    "https://sanfran.goarch.org/parishes": [
        "Saints Constantine & Helen Greek Orthodox Cathedral of the Pacific",
        "Greek Orthodox Mission of Maui",
    ],
    "https://wadiocese.org/parishes?id=22&type=details": [
        "Holy Theotokos of Iveron Orthodox Church",
        "Priest Nectarios Yangson",
    ],
    "https://www.wadiocese.org/clergy": [
        "Life-Giving Spiring of the Mother of God Orthodox Church",
        "Priest Elijah Drake-Wu",
    ],
    "https://wadiocese.org/napualiihermitage": [
        "Na Pua Li'i Hermitage",
        "808-339-1955",
    ],
    "https://www.serborth.org/parishes?id=389&type=details": [
        "ST LAZAR SERBIAN ORTHODOX CHURCH",
        "808-393-7995",
    ],
    "https://holyascensionhilo.com/": [
        "Holy Ascension Orthodox Church",
        "Divine Liturgy",
    ],
    "https://stjuvenaly.org/": [
        "St. Juvenaly Orthodox Mission",
        "Kailua-Kona",
    ],
    "https://www.schgoc.hi.goarch.org/": [
        "Constantine",
        "Honolulu",
    ],
    "https://www.mauimission.org/": [
        "Maui Greek Orthodox Christian Mission",
        "220 Moi Place",
    ],
    "https://orthodoxhawaii.org/": [
        "Holy Theotokos of Iveron",
        "201 N. Kainalu Drive",
    ],
    "https://orthodoxkauai.org/": [
        "Life-Giving Spring Orthodox Church of Kauai",
        "orthodoxkauai@gmail.com",
    ],
}


def read_json(path):
    """Read strict UTF-8 JSON and reject a lossy round trip."""
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    if text.encode("utf-8") != raw:
        raise ValueError("%s is not stable UTF-8" % path.name)
    return json.loads(text)


_SOURCE_PAYLOAD = read_json(SOURCE_DATA)
_SOURCE_ROWS = [
    row for group in _SOURCE_PAYLOAD["rows_by_parent"].values()
    for row in group
]
ENGLISH_NAMES = {row["id"]: row["name"] for row in _SOURCE_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in _SOURCE_ROWS}


def normalized(value):
    """Return a stable comparison key without changing published text."""
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def identity_key(row):
    """Return a duplicate key from name and address."""
    return (
        normalized(row.get("name")),
        normalized(" ".join(row.get("address") or [])),
    )


def validate_sources(entry, label):
    """Require a bounded HTTPS source bundle."""
    sources = entry.get("sources") or []
    if not sources or len(sources) > 3:
        raise ValueError("%s must cite one to three sources" % label)
    if not all(
            isinstance(url, str) and url.startswith("https://")
            for url in sources):
        raise ValueError("%s carries a non-HTTPS source" % label)
    return list(sources)


def clean(source):
    """Validate and copy one publication row."""
    row = {
        key: value for key, value in source.items()
        if value not in (None, "", [])
    }
    row_id = row.get("id") or "unnamed row"
    row["sources"] = validate_sources(row, row_id)
    row["cite"] = list(row["sources"])
    checked = date.fromisoformat(row["checked"])
    site = row.get("site")
    if site and not site.startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % row_id)
    emails = list(row.get("emails") or [])
    phones = list(row.get("phones") or [])
    if len(emails) != len({value.casefold() for value in emails}):
        raise ValueError("%s carries duplicate emails" % row_id)
    if any(
            not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value)
            for value in emails):
        raise ValueError("%s carries an invalid email" % row_id)
    if len(phones) != len(set(phones)) or any(
            len(re.sub(r"\D", "", value)) < 10 for value in phones):
        raise ValueError("%s carries an invalid phone" % row_id)
    if emails or phones:
        contact_sources = row.get("contact_sources") or []
        if not contact_sources or len(contact_sources) > 3 or not all(
                isinstance(url, str) and url.startswith("https://")
                for url in contact_sources):
            raise ValueError(
                "%s lacks bounded HTTPS contact sources" % row_id
            )
        if date.fromisoformat(row["contact_checked"]) > checked:
            raise ValueError("%s contact date follows its source check" % row_id)
    elif row.get("contact_sources") or row.get("contact_checked"):
        raise ValueError(
            "%s has contact metadata without a contact" % row_id
        )
    if any(field in row for field in (
            "clergy", "bishop", "rector", "pastor")):
        raise ValueError("%s carries current personnel" % row_id)
    text = json.dumps(row, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("%s carries forbidden punctuation" % row_id)
    return row


def validate_ledger_collection(collection, fallback):
    """Validate every sourced entry in one ledger collection."""
    for entry in collection:
        label = (
            entry.get("parent") or entry.get("candidate_id") or
            entry.get("row_id") or fallback
        )
        validate_sources(entry, label)


def check_ledger():
    """Confirm audits, held leads, reconciliation, and exclusions."""
    ledger = read_json(CANDIDATE_LEDGER)
    if (
            ledger.get("v") != 1 or ledger.get("country") != "US" or
            ledger.get("state") != "HI" or
            ledger.get("checked") != CHECKED):
        raise ValueError("Hawaii candidate ledger header is stale")
    expected_summary = dict(EXPECTED_COUNTS)
    expected_summary["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected_summary:
        raise ValueError("Hawaii ledger count does not match rows")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("Hawaii ledger rank count is stale")
    if ledger.get("contact_summary") != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Hawaii ledger contact count is stale")
    if ledger.get("held_summary") != {
            "held_bodies": 2,
            "closed_or_historical": 1,
            "noncanonical": 1,
    }:
        raise ValueError("Hawaii held-body count is stale")
    comparison = ledger.get("assembly_comparison") or {}
    observed_comparison = {
        key: comparison.get(key) for key in (
            "dated_listings", "current_matches",
            "held_stale_or_unconfirmed", "current_bodies_omitted")
    }
    if observed_comparison != {
            "dated_listings": 5,
            "current_matches": 5,
            "held_stale_or_unconfirmed": 0,
            "current_bodies_omitted": 3,
    }:
        raise ValueError("Hawaii Assembly comparison is stale")
    validate_sources(comparison, "Hawaii Assembly comparison")
    audits = ledger.get("official_jurisdiction_audit") or []
    parents = [entry.get("parent") for entry in audits]
    if len(parents) != len(set(parents)):
        raise ValueError("Hawaii jurisdiction audits are duplicated")
    current = {
        entry.get("parent"): entry.get("current_count") for entry in audits
    }
    for parent, count in EXPECTED_COUNTS.items():
        if current.get(parent) != count:
            raise ValueError("Hawaii audit is stale for %s" % parent)
    required_zero = {
        "antiochian-na", "oca-albanian", "oca-bulgarian",
        "oca-romanian", "acrod", "serbian-eastern",
        "serbian-midwestern", "uoc-usa", "romanian-americas",
        "bulgarian-usa", "mp-parishes-usa", "mk-america-canada",
        "ge-north-america", "ukraine-ocu", "albanian-americas",
        "ep-slavic-vicariate",
        "ep-palestinian-jordanian-vicariate", "ep-mon-st-irene",
    }
    if any(current.get(parent) != 0 for parent in required_zero):
        raise ValueError(
            "Hawaii zero-result jurisdiction audit is incomplete"
        )
    if set(current) != set(EXPECTED_COUNTS) | required_zero:
        raise ValueError("Hawaii jurisdiction audit scope is incomplete")
    candidates = ledger.get("candidates") or []
    if len(candidates) != 2 or any(
            entry.get("status") != "hold" for entry in candidates):
        raise ValueError("Hawaii held candidates are stale")
    candidate_ids = [entry.get("candidate_id") for entry in candidates]
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Hawaii candidate ids are duplicated")
    reconciliations = ledger.get("reconciliations") or []
    if len(reconciliations) != 9:
        raise ValueError("Hawaii reconciliation count is stale")
    contact_exclusions = ledger.get("contact_exclusions") or []
    if len(contact_exclusions) != 5:
        raise ValueError("Hawaii contact exclusions are stale")
    site_exclusions = ledger.get("site_exclusions") or []
    if len(site_exclusions) != 1:
        raise ValueError("Hawaii site exclusions are stale")
    row_ids = {row["id"] for row in _SOURCE_ROWS}
    if not all(
            entry.get("row_id") in row_ids
            for entry in contact_exclusions + site_exclusions):
        raise ValueError("Hawaii exclusion points to an unknown row")
    validate_ledger_collection(audits, "jurisdiction audit")
    validate_ledger_collection(candidates, "held candidate")
    validate_ledger_collection(reconciliations, "reconciliation")
    validate_ledger_collection(contact_exclusions, "contact exclusion")
    validate_ledger_collection(site_exclusions, "site exclusion")
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("Hawaii ledger carries forbidden punctuation")
    return ledger


def build():
    """Return contributions grouped under their canonical parents."""
    payload = read_json(SOURCE_DATA)
    if (
            payload.get("v") != 1 or payload.get("country") != "US" or
            payload.get("state") != "HI" or
            payload.get("checked") != CHECKED):
        raise ValueError("Hawaii source data header is stale")
    groups = payload.get("rows_by_parent") or {}
    if set(groups) != set(EXPECTED_COUNTS):
        raise ValueError(
            "Hawaii parent assertions do not match source groups"
        )
    public = read_json(DIRECTORY_INDEX)
    public_rows = public.get("rows") or []
    public_ids = {row.get("id") for row in public_rows}
    missing_parents = set(groups) - public_ids
    if missing_parents:
        raise ValueError(
            "unknown parent ids: %s" % ", ".join(sorted(missing_parents))
        )
    prior_keys = {
        identity_key(row) for row in public_rows
        if row.get("name") and row.get("address")
    }
    branch_rows = {}
    for parent in groups:
        path = BRANCH_DIR / (parent + ".v1.json")
        payload_rows = read_json(path).get("rows") if path.exists() else []
        branch_rows[parent] = payload_rows or []
    all_ids = set()
    all_keys = set()
    ranks = Counter()
    contributions = {}
    for parent, source_rows in groups.items():
        rows = []
        published_by_id = {
            item.get("id"): item for item in branch_rows[parent]
        }
        published_keys = {
            identity_key(item): item.get("id")
            for item in branch_rows[parent]
            if item.get("name") and item.get("address")
        }
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            if (
                    not row_id or row_id in all_ids or
                    not re.fullmatch(r"us-hi-[a-z0-9-]+", row_id)):
                raise ValueError("duplicate or invalid id: %s" % row_id)
            if row_id in public_ids:
                raise ValueError("%s conflicts with a public root id" % row_id)
            if row.get("parent") != parent or row.get("country") != "US":
                raise ValueError(
                    "%s is grouped under the wrong parent" % row_id
                )
            if row.get("kind") not in {"parish", "monastery"}:
                raise ValueError("%s has an unsupported kind" % row_id)
            for required in (
                    "rank", "name", "local", "dedication", "seat"):
                if not row.get(required):
                    raise ValueError(
                        "%s lacks %s" % (row_id, required)
                    )
            if row.get("address") and (not isinstance(row["address"], list) or any(
                    not isinstance(line, str) or not line.strip()
                    for line in row["address"])):
                raise ValueError("%s carries an invalid address" % row_id)
            key = identity_key(row)
            if key in prior_keys or key in all_keys:
                raise ValueError("%s duplicates a published body" % row_id)
            if (
                    row_id in published_by_id and
                    identity_key(published_by_id[row_id]) != key and
                    row["checked"] <= published_by_id[row_id].get("checked", "")):
                raise ValueError("%s conflicts with its published id" % row_id)
            if row_id not in published_by_id and key in published_keys:
                raise ValueError(
                    "%s duplicates published row %s" %
                    (row_id, published_keys[key])
                )
            all_ids.add(row_id)
            all_keys.add(key)
            ranks[row["rank"]] += 1
            rows.append(row)
        if len(rows) != EXPECTED_COUNTS[parent]:
            raise ValueError(
                "%s must contribute %d rows, found %d" %
                (parent, EXPECTED_COUNTS[parent], len(rows))
            )
        contributions[parent] = {
            "v": 1,
            "parent": parent,
            "country": "US",
            "rows": rows,
        }
    if len(all_ids) != EXPECTED_TOTAL:
        raise ValueError(
            "Hawaii must contribute exactly %d rows" % EXPECTED_TOTAL
        )
    if dict(ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("Hawaii rank counts do not match audit")
    result = summary(contributions)
    observed_contacts = {
        key: result[key] for key in EXPECTED_CONTACT_COUNTS
    }
    if observed_contacts != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Hawaii contact counts do not match audit")
    check_ledger()
    return contributions


def summary(contributions):
    """Return concise publication and contact coverage totals."""
    rows = [
        row for payload in contributions.values() for row in payload["rows"]
    ]
    return {
        "worship_bodies": len(rows),
        "parents": dict(sorted(Counter(
            row["parent"] for row in rows).items())),
        "ranks": dict(sorted(Counter(
            row["rank"] for row in rows).items())),
        "with_body_site": sum(bool(row.get("site")) for row in rows),
        "with_email": sum(bool(row.get("emails")) for row in rows),
        "with_phone": sum(bool(row.get("phones")) for row in rows),
        "with_any_contact": sum(bool(
            row.get("emails") or row.get("phones")) for row in rows),
        "email_values": sum(len(row.get("emails") or []) for row in rows),
        "phone_values": sum(len(row.get("phones") or []) for row in rows),
        "held": 2,
    }


def fetch_html(url):
    """Fetch one official HTML roster."""
    request = Request(url, headers={
        "User-Agent": "Mozilla/5.0 Plithos directory verification",
        "Accept": "text/html,application/xhtml+xml",
    })
    with urlopen(request, timeout=45) as response:
        payload = response.read()
        content_type = response.headers.get("Content-Type", "").lower()
    if "html" not in content_type:
        raise ValueError("%s did not return HTML" % url)
    return payload.decode("utf-8", "replace")


def visible_text(page):
    """Reduce official roster markup to searchable visible text."""
    return re.sub(
        r"\s+", " ",
        html.unescape(re.sub(r"<[^>]+>", " ", page))
    ).casefold()


def check_live():
    """Confirm controlling official rosters still support the audit."""
    oca_page = fetch_html(OCA_ROSTER)
    oca_links = set(re.findall(
        r'href=["\'](?:https?://www\.oca\.org)?(/parishes/oca-we-[a-z0-9]+)["\']',
        oca_page,
        flags=re.I,
    ))
    if len(oca_links) != 2:
        raise ValueError(
            "OCA Hawaii roster has %d unique detail records, expected 2" %
            len(oca_links)
        )
    for marker in ("Holy Ascension Mission", "St. Juvenaly Mission"):
        if marker.casefold() not in visible_text(oca_page):
            raise ValueError("OCA Hawaii roster lacks %r" % marker)
    assembly_page = fetch_html(ASSEMBLY_ROSTER)
    assembly_text = visible_text(assembly_page)
    assembly_markers = (
        "Number of returned parishes: 5/5",
        "Holy Ascension Mission",
        "St Lazar Serbian Orthodox Church",
    )
    for marker in assembly_markers:
        if marker.casefold() not in assembly_text:
            raise ValueError("Hawaii Assembly roster lacks %r" % marker)
    for url, markers in LIVE_EXPECTATIONS.items():
        page = fetch_html(url)
        text = visible_text(page)
        for marker in markers:
            if marker.casefold() not in text:
                raise ValueError("%s lacks live marker %r" % (url, marker))
    return 2 + len(LIVE_EXPECTATIONS)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    parser.add_argument("--dump", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not args.check:
        parser.error("--check is required")
    try:
        contributions = build()
        live = check_live() if args.check_live else 0
    except (
            OSError, ValueError, json.JSONDecodeError, HTTPError,
            URLError) as exc:
        print("Hawaii directory check failed: %s" % exc, file=sys.stderr)
        return 1
    result = summary(contributions)
    if args.dump or args.json:
        print(json.dumps({
            "summary": result,
            "contributions": contributions,
        }, ensure_ascii=False, indent=2))
    else:
        print(
            "Hawaii directory check passed: %d bodies, %d parents, "
            "%d sites, %d emails, %d phones, %d held leads" % (
                result["worship_bodies"], len(result["parents"]),
                result["with_body_site"], result["with_email"],
                result["with_phone"], result["held"])
        )
        if args.check_live:
            print("Hawaii live checks passed: %d current pages" % live)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
