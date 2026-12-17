#!/usr/bin/env python3
"""Current canonical bodies in Togo, Burkina Faso, Ivory Coast, and Mali.

Current competent rosters establish twenty exact worship bodies across three
canonical jurisdictional branches. Mali has current pastoral visits and
territorial oversight, but no exact separately organized body in a current
official roster.

    python tools/directory_west_africa_accra_benin.py --check
    python tools/directory_west_africa_accra_benin.py --check --check-live
    python tools/directory_west_africa_accra_benin.py --dump
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen


CHECKED = "2026-11-28"
FOLLOWUP_CHECKED = "2026-12-16"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = (
    ROOT / "tools" / "directory_candidates" /
    "west_africa_accra_benin.json"
)
COUNTRIES = {"BF", "CI", "ML", "TG"}

AX_BENIN = (
    "https://www.patriarchateofalexandria.com/archdioceses/"
    "iera-episkopi-mpenin-togko-kai-mpoyrkina-faso/?lang=en"
)
DIOCESE_ABOUT = "https://www.orthodoxie-benin-togo-burkina.com/a-propos"
DIOCESE_CONTACT = "https://www.orthodoxie-benin-togo-burkina.com/contact"
AX_ACCRA = (
    "https://www.patriarchateofalexandria.com/archdioceses/"
    "holy-archdiocese-of-accra/?lang=en"
)
CI_RECEPTION = (
    "https://orthodoxmission.org.gr/2025/06/"
    "the-miracle-of-the-holy-spirit-in-cote-divoire/"
)
CI_RESURRECTION = (
    "https://ampelonas-trygetes.blogspot.com/2024/11/"
    "blog-post_11.html?m=0"
)
RU_NORTH_AFRICA = (
    "https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/"
)
RU_TOGO = (
    "https://exarchate-africa.ru/en/news/"
    "metropolitan-konstantin-of-zaraisk-celebrates-at-the-parish-of-st-"
    "ephraim-in-togo/"
)
RU_CI = (
    "https://exarchate-africa.ru/en/news/"
    "metropolitan-konstantin-celebrated-the-divine-liturgy-in-the-capital-"
    "of-cote-divoire-concelebrated-by-clergy-from-four-west-african-"
    "countries/"
)
RU_CI_DIOCESAN_ROSTER = "https://exarchate-africa.ru/dioceses_cat/severo-afrikanskaya-eparhiya/"
RU_BINGERVILLE_LITURGY = (
    "https://exarchate-africa.ru/novosti/v-rozhdestvenskuyu-noch-sostoyalis-"
    "torzhestva-na-prihode-voskreseniya-hristova-v-kot-divuare/"
)
BINGERVILLE_AGENCY = (
    "https://www.aip.ci/cote-divoire-aip-noel-2025-long-jaffa-offre-des-cadeaux-"
    "et-un-repas-a-200-enfants-a-bingerville/"
)
BINGERVILLE_ADDRESS = (
    "https://www.goafricaonline.com/ci/821734-paroisse-orthodoxe-resurrection-centre-acafel"
)
RU_BONOUA_LITURGY = (
    "https://exarchate-africa.ru/novosti/v-preddverii-rozhdestva-hristova-"
    "v-kot-divuare-provedena-blagotvoritelnaya-akcziya/"
)
RU_BONOUA_FOUNDATION = (
    "https://exarchate-africa.ru/novosti/mitropolit-konstantin-sovershil-"
    "liturgiyu-i-chin-zakladki-hrama-apostola-fomy-v-kot-divuare/"
)
MALI_2026 = (
    "https://exarchate-africa.ru/en/news/"
    "divine-services-held-in-mali-and-libya-on-the-eve-of-and-on-the-feast-"
    "of-holy-easter/"
)
CI_NECTARIOS_2022 = (
    "https://orthodoxmission.org.gr/2022/04/mission-plans-in-ghana/"
)

AX_BENIN_EMAILS = ["orthodoxeveche.benin@gmail.com"]
AX_BENIN_PHONES = ["+228 98 08 19 19"]
AX_ACCRA_EMAILS = ["archbishop@orthodoxghana.org"]
AX_ACCRA_PHONES = ["+233 53 840 0613", "+233 55 549 0232"]


def row(row_id, parent, country, rank, name, seat, sources,
        local=None, address=None, emails=None, phones=None,
        contact_sources=None):
    item = {
        "id": row_id,
        "parent": parent,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "seat": seat,
        "country": country,
        "address": address or [seat, country],
        "checked": CHECKED,
        "sources": sources,
    }
    if local:
        item["local"] = local
    if emails:
        item["emails"] = emails
    if phones:
        item["phones"] = phones
    if emails or phones:
        item["contact_checked"] = CHECKED
        item["contact_sources"] = contact_sources or sources
    return item


def ax_benin_row(row_id, name, local, seat, address=None):
    return row(
        row_id, "ax-benin", "TG", "Parish", name, seat,
        [DIOCESE_ABOUT, AX_BENIN], local=local, address=address,
        emails=list(AX_BENIN_EMAILS), phones=list(AX_BENIN_PHONES),
        contact_sources=[DIOCESE_CONTACT, AX_BENIN],
    )


def ax_accra_row(row_id, rank, name, seat, sources, local=None):
    return row(
        row_id, "ax-accra", "CI", rank, name, seat, sources,
        local=local, address=[seat, "Côte d'Ivoire"],
        emails=list(AX_ACCRA_EMAILS), phones=list(AX_ACCRA_PHONES),
        contact_sources=[AX_ACCRA],
    )


ROWS = {
    "ax-benin": [
        ax_benin_row(
            "tg-ax-lome-nativity-theotokos",
            "Parish of the Nativity of the Most Holy Mother of God in Lomé",
            "Paroisse de la Nativité de la Très Sainte Mère de Dieu à Lomé",
            "Lomé",
            ["Quartier Attiégouvi, Rue Forage Nouvelle Station, Maison 158",
             "Lomé, Togo"],
        ),
        ax_benin_row(
            "tg-ax-kara-transfiguration",
            "Parish of the Holy Transfiguration in Kara",
            "Paroisse de la Sainte Transfiguration à Kara",
            "Kara",
        ),
        ax_benin_row(
            "tg-ax-soumbou-mark",
            "Parish of Saint Mark in Soumbou",
            "Paroisse Saint-Marc à Soumbou",
            "Soumbou",
        ),
        ax_benin_row(
            "tg-ax-yovovi-condji-john-baptist",
            "Parish of Saint John the Baptist in Yovovi-Condji",
            "Paroisse Saint-Jean-Baptiste à Yovovi-Condji (Aného)",
            "Yovovi-Condji",
            ["Yovovi-Condji, Aného, Togo"],
        ),
    ],
    "ax-accra": [
        ax_accra_row(
            "ci-ax-abidjan-resurrection-cathedral",
            "Cathedral",
            "Cathedral of the Resurrection of Christ in Abidjan",
            "Abidjan",
            [CI_RESURRECTION, AX_ACCRA],
            local="Cathédrale Sainte Résurrection du Christ à Abidjan",
        ),
        ax_accra_row(
            "ci-ax-brofodoume-dormition-theotokos",
            "Parish",
            "Parish Church of the Dormition of the Theotokos in Brofodoume",
            "Brofodoume",
            [CI_RECEPTION, AX_ACCRA],
            local=(
                "Parish Church of the Assumption of the Theotokos in the "
                "Brofodoume Region"
            ),
        ),
        ax_accra_row(
            "ci-ax-angre-basil-great", "Parish or Chapel",
            "Church of Saint Basil the Great in Angre", "Angre",
            [CI_RECEPTION, AX_ACCRA], local="St. Basil the Great in Angre",
        ),
        ax_accra_row(
            "ci-ax-bingerville-maximus-confessor", "Parish or Chapel",
            "Church of Saint Maximus the Confessor in Bingerville",
            "Bingerville", [CI_RECEPTION, AX_ACCRA],
            local="Saint Maximus the Confessor in Bingerville",
        ),
        ax_accra_row(
            "ci-ax-plateaux-john-theologian", "Parish or Chapel",
            "Church of Saint John the Theologian in Plateaux", "Plateaux",
            [CI_RECEPTION, AX_ACCRA],
            local="Saint John the Theologian in Plateaux",
        ),
        ax_accra_row(
            "ci-ax-yopougone-mary-egypt", "Parish or Chapel",
            "Church of Saint Mary of Egypt in Yopougone", "Yopougone",
            [CI_RECEPTION, AX_ACCRA],
            local="Saint Mary of Egypt in Yopougone",
        ),
        ax_accra_row(
            "ci-ax-djorobite-george", "Parish or Chapel",
            "Church of Saint George the Trophy-Bearer in Djorobite",
            "Djorobite", [CI_RECEPTION, AX_ACCRA],
            local="Saint George the Trophy -Bearer in Djorobite",
        ),
        ax_accra_row(
            "ci-ax-abatta-seraphim-sarov", "Parish or Chapel",
            "Church of Saint Seraphim of Sarov in Abatta", "Abatta",
            [CI_RECEPTION, AX_ACCRA],
            local="Saint Seraphim of Sarov in Abatta",
        ),
        ax_accra_row(
            "ci-ax-bassam-nicholas-myra", "Parish or Chapel",
            "Church of Saint Nicholas of Myra in Bassam", "Bassam",
            [CI_RECEPTION, AX_ACCRA],
            local="Saint Nicholas of Myrrh in Bassam",
        ),
        ax_accra_row(
            "ci-ax-bouafle-epiphany", "Parish or Chapel",
            "Church of the Holy Epiphany in Bouaflé", "Bouaflé",
            [CI_RECEPTION, AX_ACCRA], local="the Holy Epiphany in Bouafle",
        ),
        ax_accra_row(
            "ci-ax-sinfra-john-chrysostom", "Parish or Chapel",
            "Church of Saint John Chrysostom in Sinfra", "Sinfra",
            [CI_RECEPTION, AX_ACCRA],
            local="Saint John Chrysostom in Sinfra",
        ),
        ax_accra_row(
            "ci-ax-quasi-mary-magdalene", "Parish or Chapel",
            "Church of Saint Mary Magdalene in Quasi", "Quasi",
            [CI_RECEPTION, AX_ACCRA],
            local="Saint Mary Magdalene in Quasi",
        ),
        ax_accra_row(
            "ci-ax-dabou-transfiguration", "Parish or Chapel",
            "Church of the Transfiguration of Christ in Dabou", "Dabou",
            [CI_RECEPTION, AX_ACCRA],
            local="the Transfiguration of Christ in Dabou",
        ),
    ],
    "ru-north-africa": [
        row(
            "bf-ru-ouagadougou-all-saints", "ru-north-africa", "BF",
            "Parish", "Parish of All Saints in Ouagadougou", "Ouagadougou",
            [RU_NORTH_AFRICA], address=["Ouagadougou, Burkina Faso"],
            local="Parish of All Saints",
            emails=["christusgerard@gmail.com"],
            contact_sources=[RU_NORTH_AFRICA],
        ),
        row(
            "ci-ru-abidjan-seraphim-sarov", "ru-north-africa", "CI",
            "Parish", "Parish of Saint Seraphim of Sarov in Abidjan",
            "Abidjan", [RU_NORTH_AFRICA, RU_CI],
            address=["Abidjan, Côte d'Ivoire"],
            local="Parish of St. Seraphim of Sarov",
            emails=["partheniosdansou@gmail.com"],
            contact_sources=[RU_NORTH_AFRICA],
        ),
        row(
            "tg-ru-lome-ephraim-nea-makri", "ru-north-africa", "TG",
            "Parish",
            "Parish of the Venerable Martyr Ephraim of Nea Makri in Lomé",
            "Lomé", [RU_NORTH_AFRICA, RU_TOGO],
            address=["Lomé, Togo"],
            local=(
                "Parish of the Venerable Martyr Ephraim, Wonderworker of "
                "Nea Makri"
            ),
            emails=["orthodoxe.tg@gmail.com"],
            contact_sources=[RU_NORTH_AFRICA],
        ),
        {
            "id": "ci-ru-west-african-deanery",
            "parent": "ru-north-africa",
            "country": "CI",
            "kind": "diocese",
            "rank": "Deanery",
            "name": "West African Deanery",
            "local": "Западноафриканское благочиние",
            "seat": "Abidjan",
            "emails": ["partheniosdansou@gmail.com"],
            "contact_sources": [RU_CI_DIOCESAN_ROSTER],
            "contact_checked": FOLLOWUP_CHECKED,
            "sources": [RU_CI_DIOCESAN_ROSTER, RU_CI],
            "checked": FOLLOWUP_CHECKED,
        },
        dict(row(
            "ci-ru-bingerville-resurrection", "ru-north-africa", "CI",
            "Parish", "Parish of the Resurrection of Christ in Bingerville",
            "Bingerville", [RU_BINGERVILLE_LITURGY, BINGERVILLE_AGENCY, BINGERVILLE_ADDRESS],
            local="Paroisse orthodoxe russe de la Résurrection du Christ de Bingerville",
            address=["Centre ACAFEL, 549 Rue de Bingerville", "Bingerville, Côte d'Ivoire"],
        ), checked=FOLLOWUP_CHECKED),
        dict(row(
            "ci-ru-bonoua-apostle-thomas", "ru-north-africa", "CI",
            "Parish", "Parish of the Apostle Thomas in Bonoua", "Bonoua",
            [RU_BONOUA_LITURGY, RU_BONOUA_FOUNDATION],
            local="Paroisse du Saint Apôtre Thomas de Bonoua",
            address=["Bonoua, Côte d'Ivoire"],
        ), checked=FOLLOWUP_CHECKED),
    ],
}

ROWS["ax-accra"].append({'id': 'ci-ax-zorofla-dormition-theotokos',
 'parent': 'ax-accra',
 'country': 'CI',
 'kind': 'parish',
 'rank': 'Patriarchal Church',
 'name': 'Patriarchal Church of the Dormition of the Theotokos in Zorofla',
 'local': 'Église patriarcale de la Dormition de la Mère de Dieu de Zorofla',
 'seat': 'Zorofla',
 'address': ['Zorofla, on the Bouaflé-Sinfra road', "Marahoué, Côte d'Ivoire"],
 'sources': ['https://www.patriarchateofalexandria.com/neoi-dromoi-pisteos-stin-akti-elefantostoy/',
             'https://www.aip.ci/cote-divoire-aip-visite-pastorale-le-patriarche-theodoros-ii-rend-hommage-a-felix-houphouet-boigny/',
             'https://www.aip.ci/cote-divoire-aip-cent-jeunes-de-la-marahoue-outilles-au-leadership/'],
 'checked': '2026-12-16'})
for _row in ROWS["ax-accra"]:
    if _row["id"] == "ci-ax-abidjan-resurrection-cathedral":
        _row.update({'address': ['Cocody-Angré', "Abidjan, Côte d'Ivoire"],
         'sources': ['https://www.patriarchateofalexandria.com/enas-ypoyrgos-diakonos-tis-ekklisias/?print=print',
                     'https://www.patriarchateofalexandria.com/archdioceses/iera-mitropoli-akkras/',
                     'https://orthodoxtimes.com/the-patriarch-of-alexandria-consecrated-the-church-of-the-resurrection-of-christ-in-abidjan/'],
         'checked': '2026-12-16'})

WEST_AFRICAN_DEANERY_REVIEW = {'bf-ru-ouagadougou-all-saints': {'parent': 'ci-ru-west-african-deanery',
                                  'sources': ['https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/',
                                              'https://afrinz.ru/en/2026/01/orthodox-service-held-in-burkina-faso-to-mark-the-feast-of-the-baptism-of-the-lord/'],
                                  'checked': '2026-12-16',
                                  'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/'],
                                  'contact_checked': '2026-12-16'},
 'ci-ru-abidjan-seraphim-sarov': {'parent': 'ci-ru-west-african-deanery',
                                  'sources': ['https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/',
                                              'https://exarchate-africa.ru/novosti/mitropolit-konstantin-sovershil-liturgiyu-v-stolicze-kot-divuara-v-sosluzhenii-duhovenstva-chetyreh-stran-zapadnoj-afriki/'],
                                  'checked': '2026-12-16',
                                  'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/'],
                                  'contact_checked': '2026-12-16'},
 'ci-ru-bingerville-resurrection': {'parent': 'ci-ru-west-african-deanery',
                                    'sources': ['https://exarchate-africa.ru/novosti/v-rozhdestvenskuyu-noch-sostoyalis-torzhestva-na-prihode-voskreseniya-hristova-v-kot-divuare/',
                                                'https://www.aip.ci/cote-divoire-aip-noel-2025-long-jaffa-offre-des-cadeaux-et-un-repas-a-200-enfants-a-bingerville/',
                                                'https://exarchate-africa.ru/novosti/mitropolit-konstantin-sovershil-liturgiyu-i-chin-zakladki-hrama-apostola-fomy-v-kot-divuare/'],
                                    'checked': '2026-12-16'},
 'ci-ru-bonoua-apostle-thomas': {'parent': 'ci-ru-west-african-deanery',
                                 'sources': ['https://exarchate-africa.ru/novosti/v-preddverii-rozhdestva-hristova-v-kot-divuare-provedena-blagotvoritelnaya-akcziya/',
                                             'https://exarchate-africa.ru/novosti/mitropolit-konstantin-sovershil-liturgiyu-i-chin-zakladki-hrama-apostola-fomy-v-kot-divuare/'],
                                 'checked': '2026-12-16'},
 'tg-ru-lome-ephraim-nea-makri': {'parent': 'ci-ru-west-african-deanery',
                                  'sources': ['https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/',
                                              'https://exarchate-africa.ru/pressa-o-nas/russkaya-pravoslavnaya-czerkov-stala-dlya-nas-zemlej-obetovannoj-svyashhenniki-iz-benina-i-togo-o-puti-k-czerkvi/',
                                              'https://orthodoxie.com/wp-content/uploads/2022/12/bulletin_togo.pdf#page=13'],
                                  'checked': '2026-12-16',
                                  'address': ['Agoè, Lomé, Togo'],
                                  'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/',
                                                      'https://orthodoxie.com/wp-content/uploads/2022/12/bulletin_togo.pdf#page=13'],
                                  'contact_checked': '2026-12-16'}}
for _row in ROWS["ru-north-africa"]:
    _row.update(WEST_AFRICAN_DEANERY_REVIEW.get(_row["id"], {}))

ALL_ROWS = [item for rows in ROWS.values() for item in rows]
ENGLISH_NAMES = {item["id"]: item["name"] for item in ALL_ROWS}
ENGLISH_SEATS = {item["seat"]: item["seat"] for item in ALL_ROWS}
EXPECTED = {"ax-accra": 14, "ax-benin": 4, "ru-north-africa": 6}
EXPECTED_SUMMARY = {'by_country': {'BF': 1, 'CI': 18, 'TG': 5},
 'by_parent': {'ax-accra': 14, 'ax-benin': 4, 'ci-ru-west-african-deanery': 5, 'ru-north-africa': 1},
 'by_rank': {'Cathedral': 1, 'Deanery': 1, 'Parish': 10, 'Parish or Chapel': 11, 'Patriarchal Church': 1},
 'total': 24,
 'contact_bodies': 21,
 'email_bodies': 21,
 'phone_bodies': 17,
 'public_email_values': 21,
 'public_phone_values': 30,
 'body_owned_sites': 0,
 'address_bodies': 23}
ALLOWED_RANKS = {"Cathedral", "Parish", "Parish or Chapel", "Patriarchal Church"}
FORBIDDEN = ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")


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
    recent_rows = {
        "ci-ax-zorofla-dormition-theotokos",
        "ci-ax-abidjan-resurrection-cathedral",
        "ci-ru-west-african-deanery",
        "ci-ru-bingerville-resurrection",
        "ci-ru-bonoua-apostle-thomas",
    }
    recent_rows.update(WEST_AFRICAN_DEANERY_REVIEW)
    expected_check = FOLLOWUP_CHECKED if row_id in recent_rows else CHECKED
    if item.get("checked") != expected_check:
        raise ValueError("%s has the wrong checked date" % row_id)
    if not row_id or not re.fullmatch(r"[a-z0-9-]+", row_id):
        raise ValueError("%s is not a stable ASCII id" % row_id)
    if item.get("country") not in COUNTRIES:
        raise ValueError("%s has an unexpected country" % row_id)
    if row_id == "ci-ru-west-african-deanery":
        valid_type = item.get("kind") == "diocese" and item.get("rank") == "Deanery"
    else:
        valid_type = item.get("kind") == "parish" and item.get("rank") in ALLOWED_RANKS
    if not valid_type:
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
        reviewed_contact = WEST_AFRICAN_DEANERY_REVIEW.get(row_id, {}).get("contact_checked")
        expected_contact_check = FOLLOWUP_CHECKED if row_id == "ci-ru-west-african-deanery" or reviewed_contact else CHECKED
        if item.get("contact_checked") != expected_contact_check:
            raise ValueError("%s lacks a current contact check" % row_id)
        item["contact_sources"] = bounded_https(
            item.get("contact_sources"), "%s contact" % row_id)
    if item.get("site"):
        raise ValueError("%s incorrectly treats a higher-level source as a body site" % row_id)
    rendered = json.dumps(item, ensure_ascii=False)
    if any(mark in rendered for mark in FORBIDDEN):
        raise ValueError("%s carries forbidden punctuation" % row_id)
    return item


def summary(rows):
    return {
        "by_country": dict(sorted(Counter(item["country"] for item in rows).items())),
        "by_parent": dict(sorted(Counter(item["parent"] for item in rows).items())),
        "by_rank": dict(sorted(Counter(item["rank"] for item in rows).items())),
        "total": len(rows),
        "contact_bodies": sum(bool(item.get("emails") or item.get("phones"))
                              for item in rows),
        "email_bodies": sum(bool(item.get("emails")) for item in rows),
        "phone_bodies": sum(bool(item.get("phones")) for item in rows),
        "public_email_values": sum(len(item.get("emails") or []) for item in rows),
        "public_phone_values": sum(len(item.get("phones") or []) for item in rows),
        "body_owned_sites": sum(bool(item.get("site")) for item in rows),
        "address_bodies": sum(bool(item.get("address")) for item in rows),
    }


def check_ledger():
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("checked") != CHECKED or
            ledger.get("countries") != ["BF", "CI", "ML", "TG"]):
        raise ValueError("candidate ledger header is stale")
    if ledger.get("published_summary") != EXPECTED_SUMMARY:
        raise ValueError("candidate ledger summary is out of sync")
    if ledger.get("zero_body_countries") != ["ML"]:
        raise ValueError("zero-body audit is out of sync")
    candidates = ledger.get("candidates") or []
    audits = ledger.get("official_jurisdiction_audit") or []
    if len(candidates) != 9 or len(audits) != 5:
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
        countries = set()
        for source in source_rows:
            item = clean(source)
            row_id = item["id"]
            if row_id in seen:
                raise ValueError("duplicate row id: %s" % row_id)
            permissible = {parent}
            if parent == "ru-north-africa" and row_id in WEST_AFRICAN_DEANERY_REVIEW:
                permissible.add("ci-ru-west-african-deanery")
            if item.get("parent") not in permissible:
                raise ValueError("%s belongs to the wrong parent" % row_id)
            seen.add(row_id)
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
    AX_BENIN: "orthodoxeveche.benin@gmail.com",
    AX_ACCRA: "archbishop@orthodoxghana.org",
    CI_RECEPTION: "Brofodoume",
    CI_RESURRECTION: "Cathédrale Sainte Résurrection",
    RU_NORTH_AFRICA: "christusgerard@gmail.com",
    RU_TOGO: "Boris Pitasso",
    RU_CI: "St. Seraphim of Sarov",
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
        print("directory west Africa Accra and Benin: %s" % exc,
              file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("West Africa Accra and Benin: 24 current exact bodies in Togo, "
          "Burkina Faso, and Ivory Coast; Mali audited without an exact "
          "current body")
    if args.check_live:
        print("West Africa live checks passed: %d current sources" % live)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
