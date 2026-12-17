#!/usr/bin/env python3
"""Current officially named Eastern Orthodox bodies in Malawi.

The Alexandrian metropolis remains in the directory spine. Current Church
records identify its parish, church, chapel and missionary center entries.
Current official Moscow Patriarchate records name two Malawi deaneries and
fifteen parishes. The live diocesan roster reports thirty-four parishes in
total, so unnamed, older, conflicting, and aggregate-only identities remain
in the companion candidate ledger.

    python tools/directory_malawi.py --check
    python tools/directory_malawi.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path


CHECKED = "2026-11-15"
FOLLOWUP_CHECKED = "2026-12-16"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "malawi.json"

RU_ROSTER = (
    "https://exarchate-africa.ru/en/dioceses_cat/"
    "south-african-diocese/"
)
RU_DEANERIES = (
    "https://exarchate-africa.ru/novosti/"
    "mitropolit-konstantin-provel-onlajn-soveshhanie-s-novonaznachennymi-"
    "blagochinnymi-severnogo-i-yuzhnogo-czerkovnyh-okrugov-malavi/"
)
RU_GEORGE = (
    "https://exarchate-africa.ru/novosti/"
    "eshhe-chetyre-desyatka-chelovek-prinyali-tainstvo-kreshheniya-v-"
    "okruge-zomba-malavi/"
)
RU_ANDREW = (
    "https://exarchate-africa.ru/novosti/"
    "dvadczat-predstavitelej-naroda-mangandzha-v-malavi-prinyali-"
    "tainstvo-kreshheniya/"
)
RU_THEOPHAN = (
    "https://exarchate-africa.ru/novosti/"
    "v-g-nazombe-v-malavi-proshla-konferencziya-dlya-pravoslavnyh-"
    "zhenshhin/"
)
RU_MATRONA = (
    "https://exarchate-africa.ru/novosti/"
    "v-okruge-zomba-malavi-krestilis-16-predstavitelej-narodov-yao-i-"
    "mangandzha/"
)
RU_PETER_PAUL_CHIMWAWA = (
    "https://exarchate-africa.ru/novosti/"
    "prihod-apostolov-petra-i-pavla-v-okruge-chiradzulu-malavi-otmetil-"
    "prestolnyj-prazdnik/"
)
RU_LUKE_CRIMEA = (
    "https://exarchate-africa.ru/novosti/"
    "na-prihode-svyatitelya-luki-krymskogo-v-malavi-desyat-chelovek-"
    "prinyali-tainstvo-kreshheniya/"
)
RU_NICHOLAS = (
    "https://exarchate-africa.ru/novosti/"
    "na-nikolskom-prihode-v-malavi-sostoyalsya-seminar-dlya-aktivnyh-"
    "prihozhan/"
)
RU_NICHOLAS_PLACE = (
    "https://exarchate-africa.ru/novosti/"
    "prazdnik-vozdvizheniya-kresta-gospodnya-otmetili-na-nikolskom-"
    "prihode-v-malavi/"
)
RU_CYRIL = (
    "https://exarchate-africa.ru/en/news/"
    "another-112-representatives-of-the-lomwe-and-manganja-peoples-"
    "baptized-in-southern-malawi/"
)
RU_CYRIL_RU = (
    "https://exarchate-africa.ru/novosti/"
    "eshhe-112-predstavitelej-narodov-lomve-i-mangandzha-kreshheny-na-"
    "yuge-malavi/"
)
RU_VLADIMIR = (
    "https://exarchate-africa.ru/novosti/"
    "v-nedelyu-o-bludnom-syne-patriarshij-ekzarh-afriki-sovershil-"
    "liturgiyu-na-knyaz-vladimirskom-prihode-v-malavi/"
)
RU_MARY = (
    "https://exarchate-africa.ru/en/news/"
    "the-visit-of-the-patriarchal-exarch-of-africa-metropolitan-"
    "konstantin-to-malawi-has-begun/"
)
RU_ANTHONY = (
    "https://exarchate-africa.ru/novosti/"
    "mitropolit-konstantin-peredal-gumanitarnuyu-pomoshh-"
    "nuzhdayushhimsya-na-prihode-prepodobnogo-antoniya-velikogo-v-"
    "malavi/"
)
RU_PETER_MACARIUS = (
    "https://exarchate-africa.ru/novosti/"
    "patriarshij-ekzarh-afriki-posetil-s-gumanitarnoj-missiej-prihody-"
    "apostolov-petra-i-pavla-i-prepodobnogo-makariya-velikogo-v-malavi/"
)


def parish(row_id, name, local, sources, seat=None):
    return {
        "id": row_id,
        "parent": "ru-south-africa",
        "kind": "parish",
        "rank": "Parish",
        "name": name,
        "local": local,
        "seat": seat,
        "country": "MW",
        "sources": sources,
    }


def deanery(row_id, name, local):
    return {
        "id": row_id,
        "parent": "ru-south-africa",
        "kind": "diocese",
        "rank": "Deanery",
        "name": name,
        "local": local,
        "country": "MW",
        "sources": [RU_DEANERIES],
    }


RUSSIAN_ROWS = [
    deanery(
        "mw-ru-northern-deanery",
        "Northern Deanery of Malawi",
        "Северное благочиние",
    ),
    deanery(
        "mw-ru-southern-deanery",
        "Southern Deanery of Malawi",
        "Южное благочиние",
    ),
    parish(
        "mw-ru-zomba-george-victory-bearer",
        "Parish of the Great Martyr George the Victory-Bearer in Zomba District",
        "Приход великомученика Георгия Победоносца в округе Зомба",
        [RU_GEORGE, RU_DEANERIES],
    ),
    parish(
        "mw-ru-ndawawa-apostle-andrew",
        "Parish of the Apostle Andrew in Ndawawa",
        "Приход апостола Андрея в с. Ндавава",
        [RU_ANDREW, RU_DEANERIES],
        "Ndawawa",
    ),
    parish(
        "mw-ru-nazombe-theophan-recluse",
        "Parish of Saint Theophan the Recluse in Nazombe",
        "Приход святителя Феофана Затворника в г. Назомбе",
        [RU_THEOPHAN, RU_DEANERIES],
        "Nazombe",
    ),
    parish(
        "mw-ru-nanhunda-matrona-moscow",
        "Parish of Blessed Matrona of Moscow in Nanhunda",
        "Приход блаженной Матроны Московской в с. Нанхунда",
        [RU_MATRONA, RU_DEANERIES],
        "Nanhunda",
    ),
    parish(
        "mw-ru-chimwawa-peter-paul",
        "Parish of the Holy Apostles Peter and Paul in Chimwawa",
        "Приход святых апостолов Петра и Павла в с. Чимвава",
        [RU_PETER_PAUL_CHIMWAWA, RU_DEANERIES],
        "Chimwawa",
    ),
    parish(
        "mw-ru-chombe-luke-crimea",
        "Parish of Saint Luke of Crimea in Chombe",
        "Приход святителя Луки Крымского в с. Чомбе",
        [RU_LUKE_CRIMEA, RU_DEANERIES],
        "Chombe",
    ),
    parish(
        "mw-ru-chikovi-nicholas",
        "Parish of Saint Nicholas the Wonderworker in Chikovi",
        "Приход святителя Николая Чудотворца в с. Чикови",
        [RU_NICHOLAS, RU_NICHOLAS_PLACE, RU_DEANERIES],
        "Chikovi",
    ),
    parish(
        "mw-ru-nambazo-cyril",
        "Parish of Saint Cyril Equal-to-the-Apostles in Nambazo",
        "Приход равноапостольного Кирилла в с. Намбазо",
        [RU_CYRIL, RU_CYRIL_RU, RU_DEANERIES],
        "Nambazo",
    ),
    parish(
        "mw-ru-mtokodo-vladimir",
        "Parish of Great Prince Vladimir Equal-to-the-Apostles in Mtokodo",
        "Приход равноапостольного великого князя Владимира в с. Мтокодо",
        [RU_VLADIMIR, RU_DEANERIES],
        "Mtokodo",
    ),
    parish(
        "mw-ru-lumbadzi-mary-egypt",
        "Parish of Saint Mary of Egypt in Lumbadzi",
        "Приход преподобной Марии Египетской в с. Лумбадзи",
        [RU_MARY, RU_DEANERIES],
        "Lumbadzi",
    ),
    parish(
        "mw-ru-dyeratu-anthony-great",
        "Parish of Saint Anthony the Great in Dyeratu",
        "Приход преподобного Антония Великого в с. Дьерату",
        [RU_ANTHONY, RU_DEANERIES],
        "Dyeratu",
    ),
    parish(
        "mw-ru-makande-peter-paul",
        "Parish of the Holy Apostles Peter and Paul in Makande",
        "Приход первоверховных апостолов Петра и Павла в с. Маканде",
        [RU_PETER_MACARIUS, RU_DEANERIES],
        "Makande",
    ),
    parish(
        "mw-ru-likulezi-macarius-great",
        "Parish of Saint Macarius the Great in Likulezi",
        "Приход преподобного Макария Великого в с. Ликулези",
        [RU_PETER_MACARIUS, RU_DEANERIES],
        "Likulezi",
    ),
    parish(
        "mw-ru-migovi-john-climacus",
        "Parish of Saint John Climacus in Migovi",
        "Приход преподобного Иоанна Лествичника в с. Мигови",
        [RU_PETER_MACARIUS, RU_DEANERIES],
        "Migovi",
    ),
    parish(
        "mw-ru-namasoko-basil-great",
        "Parish of Saint Basil the Great in Namasoko",
        "Приход преподобного Василия Великого в с. Намасоко",
        [RU_PETER_MACARIUS, RU_DEANERIES],
        "Namasoko",
    ),
]

def alexandrian_church(row_id, name, local, seat, address, sources, rank="Church"):
    return {
        "id": row_id,
        "parent": "ax-malawi",
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "address": address,
        "country": "MW",
        "sources": sources,
        "checked": FOLLOWUP_CHECKED,
    }


AX_ROWS = [
    alexandrian_church(
        "mw-ax-blantyre-limbe-nectarios",
        "Saint Nectarios Community Church in Blantyre",
        "Ιερός Κοινοτικός Ναός Αγίου Νεκταρίου", "Blantyre",
        ["Limbe, Blantyre, Malawi"],
        [
            "https://www.patriarchateofalexandria.com/patriarch-theodoros-st-nektarios-is-the-pride-of-the-alexandrian-throne-and-of-all-orthodox-christians/?lang=en",
            "https://www.romfea.gr/patriarxeia-ts/patriarxeio-alexandreias/66305-xeirotonies-tessaron-iereon-sto-malaoui",
            "https://orthodox-world.org/en/i/27474/malawi/blantyre/blantyre/church/st.-nektarios-orthodox-church",
        ],
    ),
    alexandrian_church(
        "mw-ax-blantyre-mbayani-resurrection",
        "Church of the Resurrection in Mbayani, Blantyre",
        "Ιερός Ναός Αναστάσεως του Κυρίου", "Blantyre",
        ["Mbayani, Blantyre, Malawi"],
        [
            "https://www.patriarchateofalexandria.com/patriarch-theodoros-st-nektarios-is-the-pride-of-the-alexandrian-throne-and-of-all-orthodox-christians/?lang=en",
            "https://orthodoxmission.org.gr/2025/03/appeal-for-our-school-in-blantyre/",
            "https://orthodox-world.org/en/i/27481/malawi/blantyre/blantyre/church/holy-resurrection-orthodox-church",
        ],
    ),
    alexandrian_church(
        "mw-ax-blantyre-kampala-holy-trinity",
        "Holy Trinity Church in Kampala, Blantyre",
        "Ιερός Ναός Αγίας Τριάδος", "Blantyre",
        ["Kampala, Blantyre, Malawi"],
        [
            "https://www.patriarchateofalexandria.com/patriarch-theodoros-st-nektarios-is-the-pride-of-the-alexandrian-throne-and-of-all-orthodox-christians/?lang=en",
            "https://ierapostolos.gr/2026/03/30/%CE%B1%CF%80%CE%BF%CE%BB%CE%BF%CE%B3%CE%B9%CF%83%CE%BC%CF%8C%CF%82-%CE%B9%CE%B5%CF%81%CE%B1%CF%80%CE%BF%CF%83%CF%84%CE%BF%CE%BB%CE%B9%CE%BA%CE%BF%CF%8D-%CE%AD%CF%81%CE%B3%CE%BF%CF%85-2025/",
            "https://www.romfea.gr/patriarxeia-ts/patriarxeio-alexandreias/59840-nees-xeirotonies-sto-malaoui-foto",
        ],
    ),
    alexandrian_church(
        "mw-ax-blantyre-ndirande-catherine",
        "Saint Catherine Church in Ndirande, Blantyre",
        "Ιερός Ναός Αγίας Αικατερίνης", "Blantyre",
        ["Ndirande, Blantyre, Malawi"],
        [
            "https://www.patriarchateofalexandria.com/category/enimerosi/chronika/page/26/",
            "https://www.romfea.gr/patriarxeia-ts/patriarxeio-alexandreias/66305-xeirotonies-tessaron-iereon-sto-malaoui",
            "https://mapcarta.com/N7774226885",
        ],
    ),
    alexandrian_church(
        "mw-ax-blantyre-nyambadwe-panteleimon",
        "Saint Panteleimon Chapel in Nyambadwe, Blantyre",
        "Παρεκκλήσιο Αγίου Παντελεήμονος", "Blantyre",
        ["Nyambadwe, Blantyre, Malawi"],
        [
            "https://orthodoxmission.org.gr/2021/07/%CE%BC%CE%B9%CE%B1-%CE%B5%CE%BA%CE%BA%CE%BB%CE%B7%CF%83%CE%AF%CE%B1-%CF%83%CE%B1%CE%BB%CF%80%CE%AC%CF%81%CE%B5%CE%B9/",
            "https://orthodoxtimes.com/twenty-baptisms-were-performed-at-the-diocese-of-malawi/",
            "https://orthodoxmission.org.gr/2025/07/meeting-with-bishop-photios-of-malawi/",
        ],
        rank="Chapel",
    ),
    alexandrian_church(
        "mw-ax-blantyre-kambodzi-george",
        "Saint George Missionary Center in Kambodzi, Blantyre",
        "Ιεραποστολικό Κέντρο Αγίου Γεωργίου στο Καμπόντζι", "Blantyre",
        ["Kambodzi, Blantyre, Malawi"],
        [
            "https://www.patriarchateofalexandria.com/his-beatitude-inaugurates-the-holy-church-of-st-george-in-kamponje-malawi/?lang=en",
            "https://orthodoxtimes.com/twenty-baptisms-were-performed-at-the-diocese-of-malawi/",
        ],
        rank="Missionary Center",
    ),
    alexandrian_church(
        "mw-ax-zomba-athanasius",
        "Saint Athanasius Church in Zomba",
        "Ιερός Ναός Αγίου Αθανασίου", "Zomba",
        ["Zomba, Malawi"],
        [
            "https://orthodoxtimes.com/twenty-baptisms-were-performed-at-the-diocese-of-malawi/",
            "https://mail.orthodox-world.org/en/i/27478/malawi/zomba/zomba/church/sts.-athanasius-and-cyril-orthodox-church",
        ],
    ),
    alexandrian_church(
        "mw-ax-phalombe-holy-archangels",
        "Holy Archangels Church in Phalombe",
        "Ιερός Ναός Αρχαγγέλων", "Phalombe",
        ["Phalombe, Malawi"],
        [
            "https://www.romfea.gr/patriarxeia-ts/patriarxeio-alexandreias/66305-xeirotonies-tessaron-iereon-sto-malaoui",
            "https://orthodoxtimes.com/a-week-of-ordinations-in-the-diocese-of-malawi/",
            "https://orthodox-world.org/en/i/27482/malawi/phalombe/phalombe/church/holy-archangels-orthodox-church",
        ],
    ),
    alexandrian_church(
        "mw-ax-luchenza-mary-egypt",
        "Saint Mary of Egypt Church in Luchenza",
        "Ιερός Ναός Οσίας Μαρίας της Αιγυπτίας", "Luchenza",
        ["Luchenza, Thyolo District, Malawi"],
        [
            "https://orthodoxtimes.com/twenty-baptisms-were-performed-at-the-diocese-of-malawi/",
            "https://orthodox-world.org/en/i/27484/malawi/thyolo/luchenza/chapel/luchenza-orthodox-community",
        ],
    ),
    alexandrian_church(
        "mw-ax-mulanje-anne",
        "Saint Anne Church in Mulanje",
        "Ιερός Ναός Αγίας Άννας", "Mulanje",
        ["Mulanje, Malawi"],
        [
            "https://orthodoxtimes.com/twenty-baptisms-were-performed-at-the-diocese-of-malawi/",
            "https://orthodox-world.org/en/i/27486/malawi/mulanje/mulanje/church/st.-anne-orthodox-church",
        ],
    ),
    alexandrian_church(
        "mw-ax-chikwawa-nativity-of-christ",
        "Nativity of Christ Parish in Chikwawa District",
        "Ενορία Γεννήσεως του Σωτήρος Χριστού", "Dyeratu",
        ["Dyeratu, Chikwawa District, Malawi"],
        [
            "https://orthodoxtimes.com/twenty-baptisms-were-performed-at-the-diocese-of-malawi/",
            "https://ierapostolos.gr/2026/03/30/%CE%B1%CF%80%CE%BF%CE%BB%CE%BF%CE%B3%CE%B9%CF%83%CE%BC%CF%8C%CF%82-%CE%B9%CE%B5%CF%81%CE%B1%CF%80%CE%BF%CF%83%CF%84%CE%BF%CE%BB%CE%B9%CE%BA%CE%BF%CF%8D-%CE%AD%CF%81%CE%B3%CE%BF%CF%85-2025/",
            "https://orthodox-world.org/en/i/27477/malawi/chikwawa/dyeratu/church/holy-nativity-orthodox-church",
        ],
        rank="Parish",
    ),
    alexandrian_church(
        "mw-ax-migowi-three-hierarchs",
        "Three Holy Hierarchs Parish in Migowi",
        "Ενορία των Τριών Ιεραρχών", "Migowi",
        ["Migowi, Phalombe District, Malawi"],
        [
            "https://ierapostoles.gr/2026/03/ena-neo-pigadi-tis-adelfotitas-sto-malaoyi/",
            "https://orthodox-world.org/en/i/27488/malawi/phalombe/phalombe/chapel/migowi-orthodox-community",
            "https://www.maneb.edu.mw/images/content/2022_PSLCE_PASS_LIST/2022%20PSLCE%20PHALOMBE%20PASS-LIST.pdf#page=157",
        ],
        rank="Parish",
    ),
    alexandrian_church(
        "mw-ax-lilongwe-john-baptist",
        "Saint John the Baptist Parish in the Lilongwe Area",
        "Ενορία Τιμίου Προδρόμου", "Lilongwe",
        ["Lilongwe area, Malawi"],
        [
            "https://www.orthodoxianewsagency.gr/patriarxeia/patriarxio_aleksandrias/episkepsi-mitropoliti-lilongkoue-ston-ierapostoliko-syndesmo-agios-kosmas-o-aitolos/",
            "https://ierapostolos.gr/2026/03/30/%CE%B1%CF%80%CE%BF%CE%BB%CE%BF%CE%B3%CE%B9%CF%83%CE%BC%CF%8C%CF%82-%CE%B9%CE%B5%CF%81%CE%B1%CF%80%CE%BF%CF%83%CF%84%CE%BF%CE%BB%CE%B9%CE%BA%CE%BF%CF%8D-%CE%AD%CF%81%CE%B3%CE%BF%CF%85-2025/",
            "https://www.ekklisiaonline.gr/nea/ierapostoliki-ekdilosi-sti-thessaloniki/",
        ],
        rank="Parish",
    ),
    alexandrian_church(
        "mw-ax-hermolaos",
        "Saint Hermolaos Church",
        "Ιερός Ναός Αγίου Ερμολάου", None,
        None,
        [
            "https://ierapostoles.gr/2026/01/gia-ton-nao-toy-agioy-ermolaoy/",
        ],
    ),
]

VERIFIED_DETAILS = {
    "mw-ru-southern-deanery": {
        "emails": ["bakalistanford6@gmail.com"],
        "contact_sources": [
            "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/",
            "https://exarchate-africa.ru/novosti/mitropolit-konstantin-provel-onlajn-soveshhanie-s-novonaznachennymi-blagochinnymi-severnogo-i-yuzhnogo-czerkovnyh-okrugov-malavi/",
        ],
        "contact_checked": "2026-12-16",
    },
    "mw-ru-chombe-luke-crimea": {
        "emails": ["bakalistanford6@gmail.com"],
        "contact_sources": [
            "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/",
            "https://exarchate-africa.ru/novosti/na-prihode-svyatitelya-luki-krymskogo-v-malavi-desyat-chelovek-prinyali-tainstvo-kreshheniya/",
        ],
        "contact_checked": "2026-12-16",
        "address": ["Chombe, Chiradzulu District, Malawi"],
    },
    "mw-ru-likulezi-macarius-great": {
        "address": ["Likulezi, Phalombe District, Malawi"],
        "renewal": "https://exarchate-africa.ru/novosti/64-predstavitelya-naroda-lomve-v-malavi-prinyali-tainstvo-kreshheniya/",
    },
    "mw-ru-nazombe-theophan-recluse": {
        "address": ["Nazombe, Phalombe District, Malawi"],
        "renewal": "https://exarchate-africa.ru/novosti/eshhe-pyatnadczat-chelovek-kreshheny-na-yuge-malavi/",
    },
}

ROWS = {
    "ax-malawi": AX_ROWS,
    "ru-south-africa": RUSSIAN_ROWS,
}
EXPECTED = {
    "ax-malawi": 14,
    "ru-south-africa": 17,
}
EXPECTED_PARISHES = 15
EXPECTED_DEANERIES = 2
ENGLISH_NAMES = {
    item["id"]: item["name"] for rows in ROWS.values() for item in rows
}
ENGLISH_SEATS = {
    item["seat"]: item["seat"] for rows in ROWS.values() for item in rows
    if item.get("seat")
}


def clean(source):
    item = {
        key: value for key, value in source.items()
        if value not in (None, "", [])
    }
    item.setdefault("checked", CHECKED)
    details = VERIFIED_DETAILS.get(item["id"])
    if details:
        item.update(
            {key: value for key, value in details.items() if key != "renewal"},
            checked=FOLLOWUP_CHECKED,
        )
        if details.get("renewal"):
            item["sources"] = [details["renewal"], *item["sources"][:2]]
    sources = list(item.get("sources") or [])
    if not sources or len(sources) > 3:
        raise ValueError("%s must cite one to three sources" % item.get("id"))
    if not all(str(url).startswith("https://") for url in sources):
        raise ValueError("%s carries a non-HTTPS source" % item.get("id"))
    item["sources"] = sources
    item["cite"] = list(sources)
    rendered = json.dumps(item, ensure_ascii=False)
    if any(mark in rendered for mark in ("\u2013", "\u2014", "\ufffd")):
        raise ValueError("%s carries forbidden punctuation or encoding" %
                         item.get("id"))
    return item


def build():
    kinds = {
        "Chapel": "parish", "Church": "parish", "Deanery": "diocese",
        "Missionary Center": "parish", "Parish": "parish",
    }
    payloads = {}
    seen = set(ROWS)
    for parent, source_rows in ROWS.items():
        rows = []
        for source in source_rows:
            item = clean(source)
            row_id = item.get("id")
            if not row_id or row_id in seen:
                raise ValueError("duplicate or missing id: %s" % row_id)
            if not re.fullmatch(r"[a-z0-9-]+", row_id):
                raise ValueError("%s is not a stable ASCII id" % row_id)
            if item.get("parent") != parent:
                raise ValueError("%s hangs off the wrong parent" % row_id)
            if item.get("country") != "MW":
                raise ValueError("%s is outside Malawi" % row_id)
            if kinds.get(item.get("rank")) != item.get("kind"):
                raise ValueError("%s has an inconsistent kind and rank" % row_id)
            if not item.get("name") or not item.get("local"):
                raise ValueError("%s lacks a usable name" % row_id)
            seen.add(row_id)
            rows.append(item)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s must publish exactly %d Malawi rows" %
                             (parent, EXPECTED[parent]))
        payloads[parent] = {"v": 1, "parent": parent, "country": "MW", "rows": rows}
    if sum(item["kind"] == "parish" for item in RUSSIAN_ROWS) != EXPECTED_PARISHES:
        raise ValueError("Malawi parish total is out of sync")
    if sum(item["rank"] == "Deanery" for item in RUSSIAN_ROWS) != EXPECTED_DEANERIES:
        raise ValueError("Malawi deanery total is out of sync")
    if set(ENGLISH_NAMES) != seen - set(ROWS):
        raise ValueError("Malawi English name map is out of sync")
    return payloads


def validate_candidate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if ledger.get("v") != 1 or ledger.get("country") != "MW":
        raise ValueError("Malawi candidate ledger has the wrong schema or country")
    if ledger.get("checked") != CHECKED:
        raise ValueError("Malawi candidate ledger check date is out of sync")
    summary = ledger.get("published_summary") or {}
    if (any(summary.get(parent) != count for parent, count in EXPECTED.items()) or
            summary.get("new_subordinate_bodies") != sum(EXPECTED.values()) or
            summary.get("russian_named_parishes") != EXPECTED_PARISHES or
            summary.get("russian_named_deaneries") != EXPECTED_DEANERIES or
            summary.get("russian_roster_total") != 34 or
            summary.get("russian_aggregate_only_remainder") != 19):
        raise ValueError("Malawi candidate ledger totals are out of sync")
    required_lists = ("candidates", "official_jurisdiction_audit", "exclusions")
    for key in required_lists:
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Malawi candidate ledger lacks %s" % key)
    candidate_ids = []
    for item in ledger["candidates"]:
        candidate_id = item.get("candidate_id")
        if not candidate_id or not re.fullmatch(r"[a-z0-9-]+", candidate_id):
            raise ValueError("candidate ledger carries an invalid id")
        if item.get("country") != "MW":
            raise ValueError("%s is outside Malawi" % candidate_id)
        candidate_ids.append(candidate_id)
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Malawi candidate ledger has duplicate ids")
    for section in required_lists:
        for item in ledger[section]:
            sources = item.get("sources") or []
            if not sources or len(sources) > 3:
                raise ValueError(
                    "Malawi ledger item must cite one to three sources"
                )
            if not all(str(url).startswith("https://") for url in sources):
                raise ValueError(
                    "Malawi ledger item carries a non-HTTPS source"
                )
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in ("\u2013", "\u2014", "\ufffd")):
        raise ValueError("Malawi candidate ledger has forbidden punctuation")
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
        print("directory Malawi: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print(
            "Malawi: %d Alexandrian worship bodies and %d Russian Church "
            "bodies, including %d deaneries and %d Russian parishes" %
            (EXPECTED["ax-malawi"], EXPECTED["ru-south-africa"],
             EXPECTED_DEANERIES, EXPECTED_PARISHES)
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
