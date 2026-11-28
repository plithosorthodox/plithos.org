#!/usr/bin/env python3
"""Validate standalone Illinois Orthodox worship-body rows.

Current competent jurisdiction rosters control publication. The dated
Assembly directory and held non-worship, moved, and duplicate leads remain
in the candidate ledger for reconciliation.

    python tools/directory_united_states_illinois.py --check
    python tools/directory_united_states_illinois.py --check --check-live
    python tools/directory_united_states_illinois.py --check --dump
"""

import argparse
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent.parent
DIRECTORY_INDEX = ROOT / "data" / "directory.v1.json"
BRANCH_DIR = ROOT / "data" / "directory"
SOURCE_DATA = ROOT / "tools" / "directory_united_states_illinois.json"
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "united_states_illinois.json"
)
CHECKED = "2026-11-28"
EXPECTED_TOTAL = 97
EXPECTED_COUNTS = {
    "oca-midwest": 17,
    "oca-romanian": 3,
    "oca-bulgarian": 2,
    "ep-chicago": 35,
    "antiochian-na": 8,
    "acrod": 3,
    "ru-mid-america-rocor": 6,
    "serbian-midwestern": 14,
    "uoc-usa": 4,
    "romanian-americas": 1,
    "bulgarian-usa": 3,
    "ge-north-america": 1,
}
EXPECTED_RANK_COUNTS = {
    "Church": 75,
    "Cathedral": 7,
    "Mission": 5,
    "Chapel": 3,
    "Monastery": 3,
    "Parish": 3,
    "Hermitage": 1,
}
EXPECTED_CONTACT_COUNTS = {
    "with_body_site": 71,
    "with_email": 77,
    "with_phone": 84,
    "with_any_contact": 97,
    "email_values": 95,
    "phone_values": 97,
}
EXPECTED_HELD = {
    "held_bodies": 6,
    "non_worship_institutions": 4,
    "moved_out_of_state": 1,
    "duplicate_or_misclassified": 1,
}
FORBIDDEN_PUNCTUATION = "\u2013\u2014\u2018\u2019\u201c\u201d"
ASSEMBLY_ROSTER = (
    "https://www.assemblyofbishops.org/directories/parishes?clergy=a"
    "&searchType=parish&state=19"
)
OCA_ROSTER = "https://www.oca.org/parishes/state/IL"
ACROD_ROSTER = (
    "https://www.acrod.org/directories/search/parishes?parish=&clergy="
    "&city=&state=IL&deanery=-1&searchType=parish"
)
ROCOR_ROSTER = "https://www.chicagodiocese.org/parishes"
SERBIAN_ROSTER = (
    "https://www.serborth.org/parishes?sortby=jurisdiction"
)
BULGARIAN_ROSTER = (
    "https://www.bulgariandiocese.org/parishdirectory"
)
LIVE_EXPECTATIONS = {
    "https://www.uocofusa.org/directories_parishes": [
        "Holy Trinity Parish",
        "Bensenville, IL 60106",
        "St. Volodymyr Cathedral",
        "Holy Archangel Michael Mission",
        "Sts. Peter & Paul Parish",
    ],
    (
        "https://www.mitropolia.us/index.php/en/structure/"
        "parish-directory"
    ): [
        "Saints Constantine and Helen Metropolitan Cathedral, Chicago, IL",
        "New Saint George Romanian Orthodox Parish, Merrillville, IN",
    ],
    "https://www.allsaintsjoliet.com/": [
        "All Saints",
        "Joliet",
    ],
    "https://www.threehierarchs.org/": [
        "Three Hierarchs",
        "Champaign",
    ],
    "https://holytransfigurationmonastery.org/": [
        "Holy Transfiguration",
        "Greek Orthodox Monastery",
    ],
    "https://www.allsaintsorthodox.org/": [
        "All Saints",
        "Chicago",
    ],
    "https://orthodoxsouthernillinois.org/": [
        "St. John of Damascus",
        "Carbondale",
    ],
    "https://svivanrilski.com/": [
        "church@svivanrilski.com",
        "Chicago",
    ],
    "https://www.catedrala.org/": [
        "Chicago",
        "Constantin",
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
    if row.get("checked") != CHECKED:
        raise ValueError("%s has a stale source check" % row_id)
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
        if row.get("contact_checked") != CHECKED:
            raise ValueError("%s has an undated contact" % row_id)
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
            ledger.get("state") != "IL" or
            ledger.get("checked") != CHECKED):
        raise ValueError("Illinois candidate ledger header is stale")
    expected_summary = dict(EXPECTED_COUNTS)
    expected_summary["worship_bodies"] = EXPECTED_TOTAL
    if ledger.get("published_summary") != expected_summary:
        raise ValueError("Illinois ledger count does not match rows")
    if ledger.get("type_summary") != EXPECTED_RANK_COUNTS:
        raise ValueError("Illinois ledger rank count is stale")
    if ledger.get("contact_summary") != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Illinois ledger contact count is stale")
    if ledger.get("held_summary") != EXPECTED_HELD:
        raise ValueError("Illinois held-body count is stale")
    comparison = ledger.get("assembly_comparison") or {}
    observed_comparison = {
        key: comparison.get(key) for key in (
            "dated_listings", "current_matches",
            "held_stale_or_unconfirmed", "current_bodies_omitted")
    }
    if observed_comparison != {
            "dated_listings": 79,
            "current_matches": 73,
            "held_stale_or_unconfirmed": 6,
            "current_bodies_omitted": 24,
    }:
        raise ValueError("Illinois Assembly comparison is stale")
    validate_sources(comparison, "Illinois Assembly comparison")
    audits = ledger.get("official_jurisdiction_audit") or []
    parents = [entry.get("parent") for entry in audits]
    if len(parents) != len(set(parents)):
        raise ValueError("Illinois jurisdiction audits are duplicated")
    current = {
        entry.get("parent"): entry.get("current_count")
        for entry in audits
    }
    for parent, count in EXPECTED_COUNTS.items():
        if current.get(parent) != count:
            raise ValueError("Illinois audit is stale for %s" % parent)
    required_zero = {
        "oca-albanian", "albanian-americas",
        "ep-slavic-vicariate",
        "ep-palestinian-jordanian-vicariate",
        "ep-mon-st-irene", "serbian-eastern", "serbian-western",
        "mp-parishes-usa", "mk-america-canada", "ukraine-ocu",
    }
    if any(current.get(parent) != 0 for parent in required_zero):
        raise ValueError(
            "Illinois zero-result jurisdiction audit is incomplete"
        )
    if set(current) != set(EXPECTED_COUNTS) | required_zero:
        raise ValueError("Illinois jurisdiction audit scope is incomplete")
    candidates = ledger.get("candidates") or []
    if len(candidates) != 6 or any(
            entry.get("status") != "hold" for entry in candidates):
        raise ValueError("Illinois held candidates are stale")
    candidate_ids = [entry.get("candidate_id") for entry in candidates]
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Illinois candidate ids are duplicated")
    reconciliations = ledger.get("reconciliations") or []
    if len(reconciliations) != 8:
        raise ValueError("Illinois reconciliation count is stale")
    contact_notes = ledger.get("contact_notes") or []
    if len(contact_notes) != 2:
        raise ValueError("Illinois contact notes are stale")
    site_exclusions = ledger.get("site_exclusions") or []
    if len(site_exclusions) != 2:
        raise ValueError("Illinois site exclusions are stale")
    validate_ledger_collection(audits, "jurisdiction audit")
    validate_ledger_collection(candidates, "held candidate")
    validate_ledger_collection(reconciliations, "reconciliation")
    validate_ledger_collection(contact_notes, "contact note")
    validate_ledger_collection(site_exclusions, "site exclusion")
    text = json.dumps(ledger, ensure_ascii=False)
    if any(character in text for character in FORBIDDEN_PUNCTUATION):
        raise ValueError("Illinois ledger carries forbidden punctuation")
    return ledger


def other_standalone_rows():
    """Read other frozen US packages for cross-package collisions."""
    rows = []
    for path in sorted(
            (ROOT / "tools").glob("directory_united_states_*.json")):
        if path == SOURCE_DATA:
            continue
        payload = read_json(path)
        for group in (payload.get("rows_by_parent") or {}).values():
            rows.extend(group)
    return rows


def build():
    """Return contributions grouped under their canonical parents."""
    payload = read_json(SOURCE_DATA)
    if (
            payload.get("v") != 1 or payload.get("country") != "US" or
            payload.get("state") != "IL" or
            payload.get("checked") != CHECKED):
        raise ValueError("Illinois source data header is stale")
    groups = payload.get("rows_by_parent") or {}
    if set(groups) != set(EXPECTED_COUNTS):
        raise ValueError(
            "Illinois parent assertions do not match source groups"
        )
    public = read_json(DIRECTORY_INDEX)
    public_rows = public.get("rows") or []
    public_ids = {row.get("id") for row in public_rows}
    missing_parents = set(groups) - public_ids
    if missing_parents:
        raise ValueError(
            "unknown parent ids: %s" % ", ".join(sorted(missing_parents))
        )
    root_keys = {
        identity_key(row) for row in public_rows
        if row.get("name") and row.get("address")
    }
    branch_rows = {}
    for parent in groups:
        path = BRANCH_DIR / (parent + ".v1.json")
        payload_rows = read_json(path).get("rows") if path.exists() else []
        branch_rows[parent] = payload_rows or []
    frozen_rows = other_standalone_rows()
    frozen_ids = {row.get("id") for row in frozen_rows}
    frozen_keys = {
        identity_key(row): row.get("id") for row in frozen_rows
        if row.get("name") and row.get("address")
    }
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
                    not re.fullmatch(r"us-il-[a-z0-9-]+", row_id)):
                raise ValueError("duplicate or invalid id: %s" % row_id)
            if row_id in public_ids:
                raise ValueError("%s conflicts with a public root id" % row_id)
            if row_id in frozen_ids:
                raise ValueError(
                    "%s conflicts with another standalone package" % row_id
                )
            if row.get("parent") != parent or row.get("country") != "US":
                raise ValueError(
                    "%s is grouped under the wrong parent" % row_id
                )
            if row.get("kind") not in {"parish", "monastery"}:
                raise ValueError("%s has an unsupported kind" % row_id)
            for required in (
                    "rank", "name", "local", "dedication", "seat",
                    "address"):
                if not row.get(required):
                    raise ValueError(
                        "%s lacks %s" % (row_id, required)
                    )
            if not isinstance(row["address"], list) or any(
                    not isinstance(line, str) or not line.strip()
                    for line in row["address"]):
                raise ValueError("%s carries an invalid address" % row_id)
            key = identity_key(row)
            if key in root_keys or key in all_keys:
                raise ValueError("%s duplicates a published body" % row_id)
            if key in frozen_keys:
                raise ValueError(
                    "%s duplicates standalone row %s" %
                    (row_id, frozen_keys[key])
                )
            if (
                    row_id in published_by_id and
                    identity_key(published_by_id[row_id]) != key):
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
            "Illinois must contribute exactly %d rows" % EXPECTED_TOTAL
        )
    if dict(ranks) != EXPECTED_RANK_COUNTS:
        raise ValueError("Illinois rank counts do not match audit")
    result = summary(contributions)
    observed_contacts = {
        key: result[key] for key in EXPECTED_CONTACT_COUNTS
    }
    if observed_contacts != EXPECTED_CONTACT_COUNTS:
        raise ValueError("Illinois contact counts do not match audit")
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
        "held": 6,
    }


def fetch_html(url):
    """Fetch one current HTML source."""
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
    """Reduce source markup to searchable visible text."""
    return re.sub(
        r"\s+", " ",
        html.unescape(re.sub(r"<[^>]+>", " ", page))
    ).casefold()


def state_rows(page):
    """Count directory rows carrying the Illinois state attribute."""
    return re.findall(
        r'<tr class="sm-pd-item"[^>]*data-state="Illinois"'
        r"[^>]*>[\s\S]*?</tr>",
        page,
        flags=re.I,
    )


def check_live():
    """Confirm controlling current rosters still support the audit."""
    assembly = visible_text(fetch_html(ASSEMBLY_ROSTER))
    for marker in (
            "Number of returned parishes: 79/79",
            "St. Vakhtang Gorgasali Georgian Orthodox Church",
            "New St. George Romanian Orthodox Church"):
        if marker.casefold() not in assembly:
            raise ValueError("Illinois Assembly roster lacks %r" % marker)

    oca_page = fetch_html(OCA_ROSTER)
    oca_links = set(re.findall(
        r'href=["\'](?:https?://www\.oca\.org)?'
        r'(/parishes/oca-[a-z0-9-]+)["\']',
        oca_page,
        flags=re.I,
    ))
    if len(oca_links) != 22:
        raise ValueError(
            "OCA Illinois roster has %d detail records, expected 22" %
            len(oca_links)
        )

    acrod_page = fetch_html(ACROD_ROSTER)
    acrod_links = set(re.findall(
        r"parishview\?parish=([0-9]+)", acrod_page, flags=re.I))
    if len(acrod_links) != 3:
        raise ValueError(
            "ACROD Illinois roster has %d records, expected 3" %
            len(acrod_links)
        )

    rocor_page = fetch_html(ROCOR_ROSTER)
    if len(state_rows(rocor_page)) != 6:
        raise ValueError("ROCOR Illinois current row count changed")

    serbian_page = fetch_html(SERBIAN_ROSTER)
    serbian_rows = state_rows(serbian_page)
    if len(serbian_rows) != 17:
        raise ValueError(
            "Serbian Illinois roster has %d rows, expected 17" %
            len(serbian_rows)
        )
    serbian_text = visible_text(serbian_page)
    for marker in (
            "Diocesan Center", "St Sava Cemetery",
            "St Sava Summer Camp"):
        if marker.casefold() not in serbian_text:
            raise ValueError("Serbian roster lacks held %r" % marker)

    bulgarian_page = fetch_html(BULGARIAN_ROSTER)
    if len(state_rows(bulgarian_page)) != 3:
        raise ValueError("Bulgarian Illinois current row count changed")

    for url, markers in LIVE_EXPECTATIONS.items():
        text = visible_text(fetch_html(url))
        for marker in markers:
            if marker.casefold() not in text:
                raise ValueError("%s lacks live marker %r" % (url, marker))
    return 6 + len(LIVE_EXPECTATIONS)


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
        print(
            "Illinois directory check failed: %s" % exc,
            file=sys.stderr,
        )
        return 1
    result = summary(contributions)
    if args.dump or args.json:
        print(json.dumps({
            "summary": result,
            "contributions": contributions,
        }, ensure_ascii=False, indent=2))
    else:
        print(
            "Illinois directory check passed: %d bodies, %d parents, "
            "%d sites, %d emails, %d phones, %d held leads" % (
                result["worship_bodies"], len(result["parents"]),
                result["with_body_site"], result["with_email"],
                result["with_phone"], result["held"])
        )
        if args.check_live:
            print(
                "Illinois live checks passed: %d current pages" % live
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
