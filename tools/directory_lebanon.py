#!/usr/bin/env python3
"""Current officially named Eastern Orthodox bodies in Lebanon.

The current first-party records of the Patriarchate of Antioch and the
Moscow Patriarchate establish the bodies below. The six existing Antiochian
archdiocesan rows in Lebanon are not duplicated here.

    python tools/directory_lebanon.py --check
    python tools/directory_lebanon.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "lebanon.json"
CHECKED = "2026-11-15"

ZAHLE_ROSTER = "https://archzahle.com/archdiocese/parishes/"
ZAHLE_CATHEDRAL = (
    "https://archzahle.com/%D8%B5%D9%84%D8%A7%D8%A9-%D8%A7%D9%84%D8%BA%D8%B1"
    "%D9%88%D8%A8-%D9%81%D9%8A-%D9%83%D8%A7%D8%AA%D8%AF%D8%B1%D8%A7%D8%A6%D9%8A"
    "%D8%A9-%D8%A7%D9%84%D9%82%D8%AF%D9%91%D9%8A%D8%B3-%D9%86%D9%8A%D9%82%D9%88-3/"
)
TRIPOLI_MONASTERIES = "https://archtripoli.org/Archdiocese/Monasteries"
TRIPOLI_PARISHES = "https://archtripoli.org/Archdiocese/Parish"
ANTIOCH_DIRECTORY_POST = "https://antiochpatriarchate.org/wp-json/wp/v2/posts/5342"
ANTIOCH_DIRECTORY = (
    "https://antiochpatriarchate.org/wp-content/uploads/2026/10/Dalil-2025.pdf"
)
BALAMAND = (
    "https://antiochpatriarchate.org/institutions/monasteries/"
    "%d8%af%d9%8a%d8%b1-%d8%b3%d9%8a%d9%91%d8%af%d8%a9-%d8%a7%d9%84%d8%a8"
    "%d9%84%d9%85%d9%86%d8%af-%d8%a7%d9%84%d8%a8%d8%b7%d8%b1%d9%8a%d8%b1"
    "%d9%83%d9%8a%d9%91/"
)
RUSSIA_METOCHION = "https://mospat.ru/en/news/94698/"
RUSSIA_METOCHION_CURRENT = (
    "https://patriarchia.ru/en/article/123715?path=%2Fnews%2Fsynod-orgs"
)
RUSSIA_ANNUNCIATION = "https://mospat.ru/en/news/94701/"
RUSSIA_MOUNT_LEBANON = "https://mospat.ru/en/news/94696/"
TRIPOLI_SAINT_JAMES = (
    "https://archtripoli.org/Archdiocese/Monasteries/Yaacoub-Deddeh"
)
TRIPOLI_BADBA = (
    "https://archtripoli.org/Archdiocese/Monasteries/Chafia-Bdeba"
)
ZAHLE_UNEXPECTED_JOY = "https://mospat.ru/en/news/94288/"
ZAHLE_UNEXPECTED_JOY_ANTIOCH = (
    "https://antiochpatriarchate.org/patriark-news/"
    "%d8%a7%d9%84%d8%a8%d8%b7%d8%b1%d9%8a%d8%b1%d9%83-"
    "%d9%8a%d9%88%d8%ad%d9%86%d8%a7-%d8%a7%d9%84%d8%b9%d8%a7%d8%b4%d8%b1-"
    "%d9%8a%d9%82%d9%8a%d9%85-%d9%82%d8%af%d8%a7%d8%b3%d8%a7%d9%8b-"
    "%d9%81%d9%8a-%d9%83/"
)
RUSSIA_METOCHION_SITE = "https://podvorie-livan.com/"
RUSSIA_ANNUNCIATION_SITE = (
    "https://podvorie-livan.com/"
    "hram-blagoveshcheniya-presvyatoy-bogoroditsy-v-zhal-el-dib"
)


def body(row_id, parent, name, local, seat, rank, sources,
         kind="parish", address=None, site=None):
    item = {
        "id": row_id,
        "parent": parent,
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "LB",
        "address": address,
        "sources": sources,
    }
    if site:
        item["site"] = site
    return item


def beirut_body(number, slug, name, local, seat="Beirut", rank="Church",
                 kind="parish"):
    return body(
        "lb-an-beirut-%s" % slug,
        "an-beirut",
        name,
        local,
        seat,
        rank,
        ["https://quartos.org.lb/Churches/%d" % number],
        kind=kind,
    )


BEIRUT_ROWS = [
    beirut_body(
        1, "saint-george-cathedral", "Saint George Cathedral",
        "كاتدرائيّة القدّيس جاورجيوس", rank="Cathedral",
    ),
    beirut_body(
        2, "entrance-theotokos-monastery",
        "Church of the Holy Monastery of the Presentation of the Theotokos",
        "كنيسة دير دخول السيدة إلى الهيكل، الأشرفيّة",
        rank="Monastery", kind="monastery",
    ),
    beirut_body(
        3, "annunciation-theotokos",
        "Church of the Annunciation of the Theotokos",
        "كنيسة بشارة السّيّدة، الأشرفية",
    ),
    beirut_body(
        4, "dormition-theotokos",
        "Church of the Dormition of the Theotokos",
        "كنيسة نياح السّيّدة، رأس بيروت",
    ),
    beirut_body(
        5, "archangels-michael-gabriel",
        "Church of the Archangels Michael and Gabriel",
        "كنيسة رئيسَيّ الملائكة ميخائيل وجبرائيل، المزرعة",
    ),
    beirut_body(
        6, "prophet-elias-btina-monastery",
        "Church of the Monastery of the Prophet Elias-Btina",
        "كنيسة دير النّبيّ إيلياس-بطينا",
        rank="Monastery", kind="monastery",
    ),
    beirut_body(
        7, "prophet-elias-msaytbeh",
        "Church of the Prophet Elias-Msaytbeh",
        "كنيسة النبيّ إيلياس، المصيطبة",
    ),
    beirut_body(
        8, "saint-nicholas-ashrafieh",
        "Church of Saint Nicholas-Ashrafieh",
        "كنيسة القدّيس نيقولاوس، الأشرفيّة",
    ),
    beirut_body(
        9, "saint-george-souk-el-ghareb-monastery",
        "The Church of the Saint George Monastery-Souk El Ghareb",
        "كنيسة دير القدّيس جاورجيوس، سوق الغرب",
        seat="Souk El Ghareb", rank="Monastery", kind="monastery",
    ),
    beirut_body(
        10, "saint-george-rmeil",
        "Church of Saint George-Rmeil",
        "كنيسة القدّيس جاورجيوس، الرّميل",
    ),
    beirut_body(
        11, "saint-dimitrios-ashrafieh",
        "Church of Saint Dimitrios-Ashrafieh",
        "كنيسة القدّيس ديمتريوس، الأشرفيّة",
    ),
    beirut_body(
        12, "saint-catherine-monastery",
        "Church of the Saint Catherine Monastery",
        "كنيسة دير القدّيسة كاترينا، الأشرفيّة",
        rank="Monastery", kind="monastery",
    ),
    beirut_body(
        14, "saint-john-baptist",
        "Church of Saint John the Baptist",
        "كنيسة القدّيس يوحنّا المعمدان",
    ),
    beirut_body(
        15, "saint-catherine-annunciation-college",
        "Church of Saint Catherine at the Beirut Annunciation College",
        "كنيسة القدّيسة كاترينا في مدرسة البشارة الأرثوذكسيّة",
    ),
    beirut_body(
        16, "saint-george-university-medical-center",
        "Saint George Church at Saint George University Medical Center",
        "كنيسة القدّيس جاورجيوس في مستشفى القدّيس جاورجيوس الجامعيّ",
    ),
    beirut_body(
        17, "saints-anthony-porphyrios",
        "Church of Saints Anthony the Great and Porphyrios",
        "كنيسة البارَّين أنطونيوس الكبير وبورفيريوس الرّائي",
    ),
]


def zahle_body(slug, name, local, seat, rank="Church", sources=None):
    return body(
        "lb-an-zahleh-%s" % slug,
        "an-zahleh",
        name,
        local,
        seat,
        rank,
        sources or [ZAHLE_ROSTER],
    )


ZAHLE_ROWS = [
    zahle_body(
        "saint-nicholas-midan", "Saint Nicholas Cathedral in Midan",
        "القديس نيقولاوس- الميدان", "Zahleh", rank="Cathedral",
        sources=[ZAHLE_ROSTER, ZAHLE_CATHEDRAL],
    ),
    zahle_body(
        "saint-nicholas-gardenia", "Church of Saint Nicholas at Gardenia",
        "القديس نيقولاوس- معمل غاردينيا", "Zahleh",
    ),
    zahle_body(
        "saint-george-deir-el-ghazal",
        "Church of Saint George in Deir El Ghazal",
        "القديس جاورجيوس - دير الغزال", "Deir El Ghazal",
    ),
    zahle_body(
        "saint-andrew-rayak", "Church of Saint Andrew in Rayak",
        "القديس أندراوس- رياق", "Rayak",
    ),
    zahle_body(
        "saint-george-housh-el-omara",
        "Church of Saint George in Housh El Omara",
        "القديس جاورجيوس - حوش الأمراء", "Housh El Omara",
    ),
    zahle_body(
        "nativity-theotokos-qabb-elias",
        "Cathedral of the Nativity of the Theotokos in Qabb Elias",
        "كاتدرائية ميلاد السيدة - قب الياس", "Qabb Elias", rank="Cathedral",
        sources=[ZAHLE_ROSTER, "https://archzahle.com/homilies/"],
    ),
    zahle_body(
        "annunciation-theotokos-chlifa",
        "Church of the Annunciation of the Theotokos in Chlifa",
        "سيدة البشارة- شليفا", "Chlifa",
    ),
    zahle_body(
        "dormition-theotokos-hadath-baalbek",
        "Church of the Dormition of the Theotokos in Hadath Baalbek",
        "رقاد السيدة- حدث بعلبك", "Hadath Baalbek",
    ),
    zahle_body(
        "our-lady-earthquake-zahleh",
        "Church of Our Lady of the Earthquake in Zahleh",
        "سيدة الزلزلة- زحلة", "Zahleh",
    ),
    zahle_body(
        "saint-george-qaraoun", "Church of Saint George in Qaraoun",
        "القديس جاورجيوس - القرعون", "Qaraoun",
    ),
    zahle_body(
        "transfiguration-makseh", "Church of the Transfiguration in Makseh",
        "كنيسة التجلي- مكسه", "Makseh",
    ),
    zahle_body(
        "saint-anthony-maallaqa", "Church of Saint Anthony in Maallaqa",
        "القديس أنطونيوس - المعلقة", "Maallaqa",
    ),
    zahle_body(
        "archangel-michael-ablah", "Church of Archangel Michael in Ablah",
        "رئيس الملائكة ميخائيل- أبلح", "Ablah",
    ),
    zahle_body(
        "our-lady-beit-chama", "Church of Our Lady in Beit Chama",
        "كنيسة السيدة- بيت شاما", "Beit Chama",
    ),
    zahle_body(
        "saint-george-qaa-el-rim", "Church of Saint George in Qaa El Rim",
        "القديس جاورجيوس- قاع الريم", "Qaa El Rim",
    ),
    zahle_body(
        "holy-cross-rayit", "Church of the Holy Cross in Rayit",
        "الصليب- رعيت", "Rayit",
    ),
    zahle_body(
        "saint-george-kafr-zabad",
        "Church of Saint George in Kafr Zabad",
        "القديس جاورجيوس- كفرزبد", "Kafr Zabad",
    ),
    zahle_body(
        "saint-george-talia", "Church of Saint George in Talia",
        "القديس جاورجيوس- طليا", "Talia",
    ),
    zahle_body(
        "prophet-elias-housh-barada",
        "Church of Prophet Elias in Housh Barada",
        "مار الياس- حوش بردى", "Housh Barada",
    ),
    zahle_body(
        "saint-john-baptist-taalabaya",
        "Church of Saint John the Baptist in Taalabaya",
        "النبي يوحنا المعمدان- تعلبايا", "Taalabaya",
    ),
    zahle_body(
        "saint-george-jdita", "Church of Saint George in Jdita",
        "القديس جاورجيوس- جديتا", "Jdita",
    ),
    zahle_body(
        "prophet-elias-niha", "Church of Prophet Elias in Niha",
        "النبي إيليا- نيحا", "Niha",
    ),
    zahle_body(
        "saint-nicholas-terbol", "Church of Saint Nicholas in Terbol",
        "القديس نيقولاوس- تربل", "Terbol",
    ),
    zahle_body(
        "dormition-theotokos-qousaya",
        "Church of the Dormition of the Theotokos in Qousaya",
        "كنيسة رقاد السيدة- قوسايا", "Qousaya",
    ),
    zahle_body(
        "saint-george-baalbek", "Church of Saint George in Baalbek",
        "القديس جاورجيوس- بعلبك", "Baalbek",
    ),
    zahle_body(
        "unexpected-joy-theotokos",
        "Church of the \"Unexpected Joy\" Icon of the Mother of God in Zahle",
        "كنيسة سيدة الفرح-زحلة",
        "Zahle",
        sources=[ZAHLE_UNEXPECTED_JOY_ANTIOCH, ZAHLE_UNEXPECTED_JOY],
    ),
]


def tripoli_body(slug, name, local, seat, rank, kind, sources):
    return body(
        "lb-an-tripoli-%s" % slug,
        "an-tripoli",
        name,
        local,
        seat,
        rank,
        sources,
        kind=kind,
    )


TRIPOLI_ROWS = [
    tripoli_body(
        "saint-dimitrios-kousba-monastery",
        "Monastery of Saint Dimitrios in Kousba",
        "دير القديس ديمتريوس - كوسبا", "Kousba", "Monastery", "monastery",
        [TRIPOLI_MONASTERIES],
    ),
    tripoli_body(
        "fervent-intercessor-badba-monastery",
        "Monastery of Our Lady, the Fervent Intercessor, in Badba",
        "دير الشفيعة الحارة - بدبا", "Badba", "Monastery", "monastery",
        [TRIPOLI_MONASTERIES, TRIPOLI_BADBA],
    ),
    tripoli_body(
        "saint-james-persian-deddeh-monastery",
        "Monastery of Saint James the Persian in Deddeh",
        "دير القديس يعقوب الفارسي المقطع - دده", "Deddeh", "Monastery",
        "monastery", [TRIPOLI_MONASTERIES],
    ),
    tripoli_body(
        "saint-john-baptist-bshamzin-monastery",
        "Monastery of Saint John the Baptist in Bshamzin",
        "دير القديس يوحنا المعمدان - بشمزين", "Bshamzin", "Monastery",
        "monastery", [TRIPOLI_MONASTERIES],
    ),
    tripoli_body(
        "prophet-elias-kfarqahel-monastery",
        "Monastery of Prophet Elias in Kfarqahel",
        "دير النبي ايليا - كفرقاهل", "Kfarqahel", "Monastery", "monastery",
        [TRIPOLI_MONASTERIES],
    ),
    tripoli_body(
        "our-lady-natour-monastery", "Monastery of Our Lady of Natour",
        "دير سيدة الناطور", "Anfeh", "Monastery", "monastery",
        [TRIPOLI_MONASTERIES],
    ),
    tripoli_body(
        "our-lady-bkiftine-monastery", "Monastery of Our Lady of Bkiftine",
        "دير سيدة بكفتين", "Bkiftine", "Monastery", "monastery",
        [TRIPOLI_MONASTERIES],
    ),
    tripoli_body(
        "saint-george-el-kfour-monastery",
        "Monastery of Saint George in El Kfour",
        "دير مار جرجس - الكفر", "El Kfour", "Monastery", "monastery",
        [TRIPOLI_MONASTERIES],
    ),
    tripoli_body(
        "saint-john-anfeh-monastery", "Monastery of Saint John in Anfeh",
        "دير مار يوحنا - أنفه", "Anfeh", "Monastery", "monastery",
        [TRIPOLI_MONASTERIES],
    ),
    tripoli_body(
        "our-lady-kousba-shrine", "Shrine of Our Lady in Kousba",
        "مزار السيدة", "Kousba", "Shrine", "parish", [TRIPOLI_PARISHES],
    ),
    tripoli_body(
        "prophet-elias-kousba-shrine", "Shrine of Prophet Elias in Kousba",
        "مزار النبي الياس", "Kousba", "Shrine", "parish", [TRIPOLI_PARISHES],
    ),
    tripoli_body(
        "martyr-barbara-kousba-shrine", "Shrine of Martyr Barbara in Kousba",
        "مزار الشهيدة بربارة", "Kousba", "Shrine", "parish",
        [TRIPOLI_PARISHES],
    ),
    tripoli_body(
        "martyr-george-kousba-shrine", "Shrine of Martyr George in Kousba",
        "مزار الشهيد جاورجيوس", "Kousba", "Shrine", "parish",
        [TRIPOLI_PARISHES],
    ),
    tripoli_body(
        "righteous-joseph-kousba-shrine",
        "Shrine of Righteous Joseph the Betrothed in Kousba",
        "مزار البارّ يوسف الخطيب", "Kousba", "Shrine", "parish",
        [TRIPOLI_PARISHES],
    ),
    tripoli_body(
        "saint-marina-amyoun-shrine", "Shrine of Saint Marina in Amyoun",
        "مزار القديسة مارينا", "Amyoun", "Shrine", "parish",
        [TRIPOLI_PARISHES],
    ),
    tripoli_body(
        "saints-cyprian-justina-basarma-shrine",
        "Shrine of Saints Cyprian and Justina in Basarma",
        "مزار القديسين كبريانوس ويوستينا", "Basarma", "Shrine", "parish",
        [TRIPOLI_PARISHES],
    ),
    tripoli_body(
        "saint-george-cave-el-mina-shrine",
        "Cave Shrine of Saint George in El Mina",
        "مزار مغارة مار جرجس", "El Mina", "Shrine", "parish",
        [TRIPOLI_PARISHES],
    ),
]


DIRECT_ANTIOCH_ROWS = [
    body(
        "lb-an-balamand-patriarchal-monastery",
        "antioch",
        "Our Lady of Balamand Patriarchal Monastery",
        "دير سيّدة البلمند البطريركيّ",
        "Balamand",
        "Patriarchal Monastery",
        [BALAMAND, ANTIOCH_DIRECTORY],
        kind="monastery",
        address=[
            "Our Lady of Balamand Patriarchal Monastery",
            "P.O. Box 100 Tripoli, Lebanon",
        ],
    ),
    body(
        "lb-an-saint-elias-shwayya-patriarchal-monastery",
        "antioch",
        "Saint Elias Shwayya Patriarchal Monastery",
        "دير مار إلياس شويّا البطريركيّ",
        "Shwayya",
        "Patriarchal Monastery",
        [ANTIOCH_DIRECTORY_POST, ANTIOCH_DIRECTORY],
        kind="monastery",
        address=[
            "Saint Elias Shwayya Patriarchal Monastery",
            "Northern Matn, Lebanon",
        ],
    ),
    body(
        "lb-an-our-lady-younes-shrine",
        "lb-an-balamand-patriarchal-monastery",
        "Shrine of Our Lady of Younes in Old Tripoli",
        "مزار سيدة يونس",
        "Tripoli",
        "Shrine",
        [TRIPOLI_PARISHES],
    ),
]

DIRECT_RUSSIA_ROWS = [
    body(
        "lb-ru-bsalim-metochion",
        "russia",
        "Russian Orthodox Church Metochion in Bsalim",
        "Подворье Русской Православной Церкви в Бсалиме",
        "Bsalim",
        "Metochion",
        [RUSSIA_METOCHION, RUSSIA_METOCHION_CURRENT, RUSSIA_METOCHION_SITE],
        site=RUSSIA_METOCHION_SITE,
    ),
    body(
        "lb-ru-jal-el-dib-annunciation",
        "lb-ru-bsalim-metochion",
        "Church of the Annunciation of the Most Holy Theotokos in Jal El Dib",
        "храм Благовещения Пресвятой Богородицы в Жаль Эль Диб",
        "Jal El Dib",
        "Church",
        [RUSSIA_ANNUNCIATION, RUSSIA_MOUNT_LEBANON,
         RUSSIA_ANNUNCIATION_SITE],
    ),
]

TRIPOLI_PARISH_REVIEW = [{'id': 'lb-an-tripoli-zahiriyeh-saint-george-cathedral',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Cathedral',
  'checked': '2026-12-16',
  'name': 'Cathedral of Saint George in Al-Zahiriyeh, Tripoli',
  'local': 'كاتدرائية القديس جاورجيوس للروم الأرثوذكس - الزاهرية، طرابلس',
  'seat': 'Tripoli',
  'sources': ['https://sites.google.com/view/tripoliparish/The-Parish/History',
              'https://archtripoli.org/Homilies',
              'https://sites.google.com/view/tripoliparish/Contacts'],
  'address': ['Churches Street, Al-Zahiriyeh', 'Tripoli, Lebanon'],
  'site': 'https://sites.google.com/view/tripoliparish/Home',
  'phones': ['+9613295751', '+9613218162'],
  'emails': ['Tripoli.Parish@gmail.com'],
  'contact_sources': ['https://sites.google.com/view/tripoliparish/Contacts',
                      'https://sites.google.com/view/tripoliparish/The-Parish/History'],
  'contact_checked': '2026-12-16'},
 {'id': 'lb-an-tripoli-zahiriyeh-saint-nicholas-and-the-theotokos',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'name': 'Church of Saint Nicholas and the Theotokos in Tripoli',
  'local': 'كنيسة القديس نيقولاوس والسيّدة العذراء - الزاهرية، طرابلس',
  'seat': 'Tripoli',
  'sources': ['https://sites.google.com/view/tripoliparish/The-Parish/History'],
  'address': ['Churches Street, Al-Zahiriyeh', 'Tripoli, Lebanon']},
 {'id': 'lb-an-tripoli-tripoli-nativity-theotokos-archdiocesan-chapel',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Chapel',
  'checked': '2026-12-16',
  'name': 'Chapel of the Nativity of the Theotokos at the Diocese House in Tripoli',
  'local': 'كنيسة ميلاد السيدة العذراء في دار المطرانية - طرابلس',
  'seat': 'Tripoli',
  'sources': ['https://archtripoli.org/Karma/2026/september/8',
              'https://archtripoli.org/Karma/2025/August/31',
              'https://archtripoli.org/Archdiocese/Administration'],
  'address': ['Greek Orthodox Archdiocese, Al-Maarad Street', 'Tripoli, Lebanon']},
 {'id': 'lb-an-tripoli-el-mina-saint-george-cathedral',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Cathedral',
  'checked': '2026-12-16',
  'name': 'Cathedral of Saint George in El Mina',
  'local': 'كاتدرائية القديس جاورجيوس - الميناء',
  'seat': 'El Mina',
  'sources': ['https://archtripoli.org/News/2025/%D8%AA%D8%B4%D8%B1%D9%8A%D9%86-%D8%A7%D9%84%D8%AB%D8%A7%D9%86%D9%8A/21',
              'https://archzahle.com/homilies/',
              'https://www.minamunicipality.com/arabic/kanisa.html'],
  'address': ['Near Sahat al-Turab, El Mina, Lebanon']},
 {'id': 'lb-an-tripoli-amioun-saint-george-dahliz-cathedral',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Cathedral',
  'checked': '2026-12-16',
  'name': 'Cathedral of Saint George al-Dahliz in Amioun',
  'local': 'كاتدرائية القديس جاورجيوس الدهليز - أميون',
  'seat': 'Amyoun',
  'sources': ['https://archtripoli.org/Karma/2026/May/10',
              'https://safiralchamal.com/2026/04/26/691722/',
              'https://www.qenshrin.com/archives/document-category/lebanon'],
  'address': ['Old Upper Quarter, western Amioun', 'Koura District, Lebanon']},
 {'id': 'lb-an-tripoli-kfar-aqqa-resurrection-cathedral',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Cathedral',
  'checked': '2026-12-16',
  'name': 'Cathedral of the Resurrection in Kfar Aqqa',
  'local': 'كاتدرائية القيامة - كفرعقا',
  'seat': 'Kfar Aqqa',
  'sources': ['https://archtripoli.org/Karma/2026/April/5',
              'https://archtripoli.org/News/2025/April/RAMAUX',
              'https://static.addiyar.com/storage/pdfs/2025/5269_file1_906a9fdb13c90dbea495883a6e56e00e.pdf#page=3'],
  'address': ['Kfar Aqqa', 'Koura District, Lebanon']},
 {'id': 'lb-an-tripoli-kfar-aqqa-saint-luke',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'name': 'Church of Saint Luke the Evangelist in Kfar Aqqa',
  'local': 'كنيسة القديس لوقا الإنجيلي - كفرعقا',
  'seat': 'Kfar Aqqa',
  'sources': ['https://archtripoli.org/Karma/2024/october/13']},
 {'id': 'lb-an-tripoli-barsa-saint-nicholas',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'name': 'Church of Saint Nicholas in Barsa',
  'local': 'كنيسة القديس نيقولاوس - برسا',
  'seat': 'Barsa',
  'sources': ['https://archtripoli.org/News/2026/%D8%AA%D8%B4%D8%B1%D9%8A%D9%86-%D8%A7%D9%84%D8%AB%D8%A7%D9%86%D9%8A/Nicolas',
              'https://archtripoli.org/Homilies']},
 {'id': 'lb-an-tripoli-haql-al-azimeh-saint-nicholas',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'name': 'Church of Saint Nicholas in Haql al-Azimeh',
  'local': 'كنيسة القديس نيقولاوس - حقل العزيمة',
  'seat': 'Haql al-Azimeh',
  'sources': ['https://archtripoli.org/News/2026/%D8%AA%D8%B4%D8%B1%D9%8A%D9%86-%D8%A7%D9%84%D8%AB%D8%A7%D9%86%D9%8A/Nicolas',
              'https://archtripoli.org/News/2023/December/6',
              'https://albishara.net/church/details/3527']},
 {'id': 'lb-an-tripoli-chekka-holy-transfiguration',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'name': 'Church of the Holy Transfiguration in Chekka',
  'local': 'كنيسة تجلي الرب - شكا',
  'seat': 'Chekka',
  'sources': ['https://archtripoli.org/News/2026/December/%D8%A7%D9%85%D8%B3%D9%8A%D8%A9-%D9%85%D8%B1%D8%AA%D9%84%D8%A9-%D9%81%D9%8A-%D8%B1%D8%B9%D9%8A%D8%A9-%D8%B4%D9%83%D8%A7',
              'https://archtripoli.org/Karma/2024/May/19']},
 {'id': 'lb-an-tripoli-aaba-prophet-elias',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'name': 'Church of Prophet Elias in Aaba',
  'local': 'كنيسة النبي إيليا - عابا',
  'seat': 'Aaba',
  'sources': ['https://archtripoli.org/Karma/2026/December/6',
              'https://archtripoli.org/Karma/2023/September/17']},
 {'id': 'lb-an-tripoli-aaba-saint-thekla',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'name': 'Church of Saint Thekla in Aaba',
  'local': 'كنيسة القديسة تقلا - عابا',
  'seat': 'Aaba',
  'sources': ['https://archtripoli.org/Karma/2025/september/%D8%A7%D9%84%D8%A7%D8%AD%D8%AF-21-%D8%A7%D9%8A%D9%84%D9%88%D9%84-2025',
              'https://archtripoli.org/Karma/2023/September/17']},
 {'id': 'lb-an-tripoli-kfar-saroun-saint-mamas',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'name': 'Church of Saint Mamas in Kfar Saroun',
  'local': 'كنيسة القديس ماما الشهيد - كفرصارون',
  'seat': 'Kfar Saroun',
  'sources': ['https://archtripoli.com/Karma/2026/August/30',
              'https://archtripoli.com/News/2023/August/mema']},
 {'id': 'lb-an-tripoli-kfar-saroun-saint-thekla',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'name': 'Church of Saint Thekla in Kfar Saroun',
  'local': 'كنيسة القديسة تقلا - كفرصارون',
  'seat': 'Kfar Saroun',
  'sources': ['https://archtripoli.org/Karma/2025/september/%D8%A7%D9%84%D8%A7%D8%AD%D8%AF-21-%D8%A7%D9%8A%D9%84%D9%88%D9%84-2025',
              'https://archtripoli.org/News/2022/September']},
 {'id': 'lb-an-tripoli-bterram-cosmas-damian',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'name': 'Church of Saints Cosmas and Damian in Bterram',
  'local': 'كنيسة القديسين قزما ودميانوس - بطرام',
  'seat': 'Bterram',
  'sources': ['https://archtripoli.org/Karma/2024/December/15',
              'https://archzahle.com/kanisati180617/']},
 {'id': 'lb-an-tripoli-majdlayya-nativity-of-christ',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'name': 'Church of the Nativity of Christ in Majdlayya',
  'local': 'كنيسة ميلاد السيد - مجدليا',
  'seat': 'Majdlayya',
  'sources': ['https://archtripoli.org/Karma/2025/%D9%83%D8%A7%D9%86%D9%88%D9%86-%D8%A7%D9%84%D8%A7%D9%88%D9%84/25',
              'https://archtripoli.org/News/2025']},
 {'id': 'lb-an-tripoli-rasmaska-saint-barbara',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'name': 'Church of Saint Barbara in Rasmaska',
  'local': 'كنيسة القديسة الشهيدة بربارة - راسمسقا',
  'seat': 'Rasmaska',
  'sources': ['https://archtripoli.org/Homilies', 'https://archtripoli.org/Homilies?page=6']},
 {'id': 'lb-an-tripoli-assoun-dormition',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'name': 'Church of the Dormition of the Theotokos in Assoun',
  'local': 'كنيسة رقاد والدة الإله - عاصون',
  'seat': 'Assoun',
  'sources': ['https://archtripoli.org/Homilies']},
 {'id': 'lb-an-tripoli-al-qurayn-holy-cross',
  'parent': 'an-tripoli',
  'country': 'LB',
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'name': 'Church of the Holy Cross in Al-Qurayn',
  'local': 'كنيسة الصليب المقدس - القرين',
  'seat': 'Al-Qurayn',
  'sources': ['https://archtripoli.org/Homilies']}]
TRIPOLI_ROWS.extend(TRIPOLI_PARISH_REVIEW)

MOUNT_LEBANON_ROWS = json.loads(
    Path(__file__).with_name("directory_lebanon_mount.json").read_text(encoding="utf-8")
)

LEVANT_ROWS = {'an-akkar': [{'id': 'lb-an-akkar-cheikh-taba-our-lady-cathedral',
               'parent': 'an-akkar',
               'country': 'LB',
               'name': 'Cathedral of Our Lady of Akkar in Cheikh Taba',
               'local': 'كاتدرائية سيدة عكار - الشيخ طابا',
               'seat': 'Cheikh Taba',
               'sources': ['https://archzahle.com/news/archive/news2019/',
                           'https://www.mtv.com.lb/news/923872',
                           'https://antiochpatriarchate.org/en/archdioces/akkar-and-dependencies/'],
               'kind': 'parish',
               'rank': 'Cathedral',
               'checked': '2026-12-16',
               'address': ['Cheikh Taba, Akkar, Lebanon']},
              {'id': 'lb-an-akkar-rahbeh-holy-cross-cathedral',
               'parent': 'an-akkar',
               'country': 'LB',
               'name': 'Cathedral of the Holy Cross in Rahbeh',
               'local': 'كاتدرائية الصليب المقدس - رحبة',
               'seat': 'Rahbeh',
               'sources': ['https://antiochpatriarchate.org/en/archdioces/akkar-and-dependencies/',
                           'https://skafnews.com/?p=29245',
                           'https://www.annahar.com/arabic/article/968197-%D8%A7%D9%84%D9%8A%D8%A7%D8%B2%D8%AC%D9%8A-%D8%AA%D8%B1%D8%A3%D8%B3-%D9%82%D8%AF%D8%A7%D8%B3-%D8%A7%D9%84%D8%A3%D8%AD%D8%AF-%D9%81%D9%8A-%D8%B1%D8%AD%D8%A8%D8%A9-%D9%84%D9%84%D8%AA%D9%85%D8%B3%D9%83-%D8%A8%D8%A5%D8%B1%D8%AB-%D8%A2%D8%A8%D8%A7%D8%A6%D9%86%D8%A7-%D9%88%D8%A3%D8%AC%D8%AF%D8%A7%D8%AF%D9%86%D8%A7'],
               'kind': 'parish',
               'rank': 'Cathedral',
               'checked': '2026-12-16'},
              {'id': 'lb-an-akkar-rahbeh-saint-george',
               'parent': 'an-akkar',
               'country': 'LB',
               'name': 'Church of Saint George in Rahbeh',
               'local': 'كنيسة القديس جاورجيوس - رحبة',
               'seat': 'Rahbeh',
               'sources': ['https://web.archive.org/web/20260717211336id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2769',
                           'https://lkdg.org/node/2433',
                           'https://a5r5br.net/article/8663454'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16',
               'address': ['Saint George Greek Orthodox Church',
                           'Main Street, Rahbeh, Akkar, Lebanon']},
              {'id': 'lb-an-akkar-halba-saint-basil',
               'parent': 'an-akkar',
               'country': 'LB',
               'name': 'Church of Saint Basil the Great in Halba',
               'local': 'كنيسة القديس باسيليوس الكبير - حلبا',
               'seat': 'Halba',
               'sources': ['https://web.archive.org/web/20260717211336id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2769',
                           'https://www.khoolood.com/obituaries/83899/%D9%81%D8%A7%D8%AF%D9%8A-%D9%8A%D8%B9%D9%82%D9%88%D8%A8'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'},
              {'id': 'lb-an-akkar-charbila-dormition',
               'parent': 'an-akkar',
               'country': 'LB',
               'name': 'Church of the Dormition of the Theotokos in Charbila',
               'local': 'كنيسة رقاد السيدة - شربيلا',
               'seat': 'Charbila',
               'sources': ['https://web.archive.org/web/20260717211336id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2769',
                           'https://web.archive.org/web/20190823110443id_/https://www.antiochpatriarchate.org/ar/page/2182/',
                           'https://www.mecc.org/meccnewsar/2025/7/16/-2'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'},
              {'id': 'lb-an-akkar-dabbabiyeh-prophet-elias',
               'parent': 'an-akkar',
               'country': 'LB',
               'name': 'Church of Prophet Elias in Dabbabiyeh',
               'local': 'كنيسة النبي إيليا - الدبابية',
               'seat': 'Dabbabiyeh',
               'sources': ['https://web.archive.org/web/20190823110443id_/https://www.antiochpatriarchate.org/ar/page/2182/',
                           'https://www.khoolood.com/obituaries/86666/%D8%A5%D8%B3%D9%83%D9%86%D8%AF%D8%B1-%D8%B9%D8%A8%D8%AF%D8%A7%D9%84%D9%84%D9%87-%D8%B9%D8%A8%D8%AF%D8%A7%D9%84%D9%84%D9%87'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'},
              {'id': 'lb-an-akkar-rmah-dormition',
               'parent': 'an-akkar',
               'country': 'LB',
               'name': 'Church of the Dormition of the Theotokos in Rmah',
               'local': 'كنيسة رقاد السيدة - رماح',
               'seat': 'Rmah',
               'sources': ['https://web.archive.org/web/20260717211336id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2769',
                           'https://web.archive.org/web/20210119060900id_/https://www.antiochpatriarchate.org/ar/page/2184/',
                           'https://www.mecc.org/regionalar/2022/4/13/bcvwjungvu00yi6b7fm5owb3yltf4i'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'},
              {'id': 'lb-an-akkar-cheikhlar-prophet-elias',
               'parent': 'an-akkar',
               'country': 'LB',
               'name': 'Church of Prophet Elias in Cheikhlar',
               'local': 'كنيسة النبي إيليا - الشيخلار',
               'seat': 'Cheikhlar',
               'sources': ['https://web.archive.org/web/20260717211336id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2769',
                           'https://web.archive.org/web/20210119060900id_/https://www.antiochpatriarchate.org/ar/page/2184/',
                           'https://www.ppa.gov.lb/ar/tenders/details/12855/awards'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'},
              {'id': 'lb-an-akkar-aaydamoun-saint-george',
               'parent': 'an-akkar',
               'country': 'LB',
               'name': 'Church of Saint George in Aaydamoun',
               'local': 'كنيسة القديس جاورجيوس - عيدمون',
               'seat': 'Aaydamoun',
               'sources': ['https://web.archive.org/web/20260717211336id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2769',
                           'https://web.archive.org/web/20210119060900id_/https://www.antiochpatriarchate.org/ar/page/2184/',
                           'https://www.khoolood.com/communities/1476/Saint-Georges-Greek-Orthodox-Church%2C-Aaydamoun%2C-Akkar'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'},
              {'id': 'lb-an-akkar-bzebina-saint-george',
               'parent': 'an-akkar',
               'country': 'LB',
               'name': 'Church of Saint George in Bzebina',
               'local': 'كنيسة القديس جاورجيوس - بزبينا',
               'seat': 'Bzebina',
               'sources': ['https://web.archive.org/web/20260717211336id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2769',
                           'https://www.orthodoxianewsagency.gr/pdf.php?id=71708#page=1',
                           'https://www.ppa.gov.lb/ar/tenders/details/12610/plan'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'},
              {'id': 'lb-an-akkar-adbel-dormition',
               'parent': 'an-akkar',
               'country': 'LB',
               'name': 'Church of the Dormition of the Theotokos in Adbel',
               'local': 'كنيسة رقاد السيدة - عدبل',
               'seat': 'Adbel',
               'sources': ['https://web.archive.org/web/20260717211336id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2769',
                           'https://www.mecc.org/regionalar/n85gpje34mtn8f4wjm6daamb6ee3x8',
                           'https://www.nidaalwatan.com/article/376084-%D8%A8%D8%A7%D9%84%D9%81%D9%8A%D8%AF%D9%8A%D9%88-%D9%88%D8%A7%D9%84%D8%B5%D9%88%D8%B1--%D9%82%D8%AF%D8%A7%D8%AF%D9%8A%D8%B3-%D8%A7%D9%84%D9%81%D8%B5%D8%AD-%D9%81%D9%8A-%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%B9%D9%83%D8%A7%D8%B1'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16',
               'address': ['Dormition Orthodox Church',
                           'Adbel to Ain Brissa Road, Adbel, Akkar, Lebanon']},
              {'id': 'lb-an-akkar-hmayra-saint-nicholas',
               'parent': 'an-akkar',
               'country': 'LB',
               'name': 'Church of Saint Nicholas in Hmayra',
               'local': 'كنيسة القديس نيقولاوس - الحميرة',
               'seat': 'Hmayra',
               'sources': ['https://web.archive.org/web/20260717211336id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2769',
                           'https://mjoa.org/2016/07/26/260716/',
                           'https://www.nidaalwatan.com/article/376084-%D8%A8%D8%A7%D9%84%D9%81%D9%8A%D8%AF%D9%8A%D9%88-%D9%88%D8%A7%D9%84%D8%B5%D9%88%D8%B1--%D9%82%D8%AF%D8%A7%D8%AF%D9%8A%D8%B3-%D8%A7%D9%84%D9%81%D8%B5%D8%AD-%D9%81%D9%8A-%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%B9%D9%83%D8%A7%D8%B1'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'}],
 'an-tyre-sidon': [{'id': 'lb-an-tyre-saint-thomas-apostle',
                    'parent': 'an-tyre-sidon',
                    'country': 'LB',
                    'name': 'Church of Saint Thomas the Apostle in Tyre',
                    'local': 'كنيسة القديس توما الرسول للروم الأرثوذكس - صور',
                    'seat': 'Tyre',
                    'sources': ['https://archzahle.com/%D9%82%D8%AF%D8%A7%D8%B3-%D8%B9%D9%8A%D8%AF-%D8%A7%D9%84%D8%B1%D8%B3%D9%88%D9%84-%D8%AA%D9%88%D9%85%D8%A7-%D9%88%D8%A7%D8%AD%D8%AF-%D8%A2%D8%A8%D8%A7%D8%A1-%D8%A7%D9%84%D9%85%D8%AC%D9%85%D8%B9-%D8%A7/',
                                'https://www.yasour.org/756773',
                                'https://web.archive.org/web/20250319190231id_/http://home.balamand.edu.lb/arabic/ARPOA.asp?id=2767'],
                    'kind': 'parish',
                    'rank': 'Church',
                    'checked': '2026-12-16'},
                   {'id': 'lb-an-sidon-saint-nicholas-cathedral',
                    'parent': 'an-tyre-sidon',
                    'country': 'LB',
                    'name': 'Cathedral of Saint Nicholas in Sidon',
                    'local': 'كاتدرائية القديس نيقولاوس للروم الأرثوذكس - صيدا',
                    'seat': 'Sidon',
                    'sources': ['https://web.archive.org/web/20250319190231id_/http://home.balamand.edu.lb/arabic/ARPOA.asp?id=2767',
                                'https://www.saidaonline.com/313271',
                                'https://www.qenshrin.com/archives/qen/%D9%83%D9%86%D9%8A%D8%B3%D8%A9-%D8%A7%D9%84%D9%82%D8%AF%D9%8A%D8%B3-%D9%86%D9%8A%D9%82%D9%88%D9%84%D8%A7%D9%88%D8%B3-%D8%A7%D9%84%D8%B9%D8%AC%D8%A7%D8%A6%D8%A8%D9%8A'],
                    'kind': 'parish',
                    'rank': 'Cathedral',
                    'checked': '2026-12-16',
                    'address': ['Souk al-Najjarin, Mar Nicolas quarter', 'Old Sidon, Lebanon']},
                   {'id': 'lb-an-rashaya-al-wadi-saint-nicholas-cathedral',
                    'parent': 'an-tyre-sidon',
                    'country': 'LB',
                    'name': 'Cathedral of Saint Nicholas in Rashaya Al-Wadi',
                    'local': 'كاتدرائية القديس نيقولاوس - راشيا الوادي',
                    'seat': 'Rashaya Al-Wadi',
                    'sources': ['https://web.archive.org/web/20250410065057id_/http://home.balamand.edu.lb/arabic/ARPOA.asp?id=6120',
                                'https://www.albawabhnews.com/5445010',
                                'https://antiochpatriarchate.org/en/archdioces/tyre-sidon-and-dependencies/'],
                    'kind': 'parish',
                    'rank': 'Cathedral',
                    'checked': '2026-12-16',
                    'address': ['Al-Hara al-Fawqaniyya', 'Rashaya Al-Wadi, Lebanon']}]}

LEVANT_ROWS["an-tyre-sidon"].extend([{'id': 'lb-an-hasbaya-saint-george-cathedral',
  'parent': 'an-tyre-sidon',
  'country': 'LB',
  'name': 'Cathedral of Saint George in Hasbaya',
  'local': 'كاتدرائية القديس جاورجيوس للروم الأرثوذكس - حاصبيا',
  'seat': 'Hasbaya',
  'sources': ['https://web.archive.org/web/20250319190231id_/http://home.balamand.edu.lb/arabic/ARPOA.asp?id=2767',
              'https://www.nidaalwatan.com/article/376101-%D9%82%D8%AF%D8%A7%D8%B3-%D8%B9%D9%8A%D8%AF-%D8%A7%D9%84%D9%81%D8%B5%D8%AD-%D9%88%D8%B1%D8%AA%D8%A8%D8%A9-%D8%A7%D9%84%D9%87%D8%AC%D9%85%D8%A9-%D9%81%D9%8A-%D8%AD%D8%A7%D8%B5%D8%A8%D9%8A%D8%A7',
              'https://www.elnashra.com/news/show/1650895/%D8%A7%D9%84%D8%B7%D9%88%D8%A7%D8%A6%D9%81-%D8%A7%D9%84%D9%85%D8%B3%D9%8A%D8%AD%D9%8A%D8%A9-%D9%85%D9%86%D8%B7%D9%82%D8%A9-%D8%AD%D8%A7%D8%B5%D8%A8%D9%8A%D8%A7-%D8%A7%D8%AD%D8%AA%D9%81%D9%84%D8%AA-%D8%A8%D8%B9%D9%8A%D8%AF-%D8%A7%D9%84%D9%85%D9%8A%D9%84%D8%A7%D8%AF-?amp=1'],
  'kind': 'parish',
  'rank': 'Cathedral',
  'checked': '2026-12-16',
  'address': ['Hasbaya, Lebanon']},
 {'id': 'lb-an-rashaya-al-foukhar-saint-george',
  'parent': 'an-tyre-sidon',
  'country': 'LB',
  'name': 'Church of Saint George in Rashaya Al-Foukhar',
  'local': 'كنيسة القديس جاورجيوس للروم الأرثوذكس - راشيا الفخار',
  'seat': 'Rashaya Al-Foukhar',
  'sources': ['https://web.archive.org/web/20250319190231id_/http://home.balamand.edu.lb/arabic/ARPOA.asp?id=2767',
              'https://janoubia.com/2026/04/13/%D9%85%D9%84%D8%AD%D9%85-%D8%AE%D9%84%D9%81-%D9%8A%D8%AC%D9%88%D9%84-%D9%81%D9%8A-%D8%A7%D9%84%D9%82%D8%B1%D9%89-%D8%A7%D9%84%D8%AD%D8%AF%D9%88%D8%AF%D9%8A%D8%A9-%D9%88%D9%8A%D8%B4%D8%A7%D8%B1%D9%83/',
              'https://guide.moovtoo.com/LB/fr/sites-religieux/detail/saint-georges-orthodox-church-rachaya-el-foukhar-18565'],
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'address': ['Rashaya Al-Foukhar, Hasbaya District, Lebanon']},
 {'id': 'lb-an-ibl-al-saqi-saint-george',
  'parent': 'an-tyre-sidon',
  'country': 'LB',
  'name': 'Church of Saint George in Ibl Al-Saqi',
  'local': 'كنيسة القديس جاورجيوس للروم الأرثوذكس - إبل السقي',
  'seat': 'Ibl Al-Saqi',
  'sources': ['https://web.archive.org/web/20250319190231id_/http://home.balamand.edu.lb/arabic/ARPOA.asp?id=2767',
              'https://www.yasour.org/715670',
              'https://www.general-security.gov.lb/ar/deaths/details/1170/123'],
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'address': ['Ibl Al-Saqi, Marjayoun District, Lebanon']},
 {'id': 'lb-an-burj-al-muluk-saint-george',
  'parent': 'an-tyre-sidon',
  'country': 'LB',
  'name': 'Church of Saint George in Burj Al-Muluk',
  'local': 'كنيسة القديس جاورجيوس للروم الأرثوذكس - برج الملوك',
  'seat': 'Burj Al-Muluk',
  'sources': ['https://web.archive.org/web/20250319190231id_/http://home.balamand.edu.lb/arabic/ARPOA.asp?id=2767',
              'https://khiyam.com/news/article.php?articleID=48368',
              'https://static.addiyar.com/storage/pdfs/2022/3174_file1_38529c32a708d5472fcba9f57004d82f.pdf#page=5'],
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'address': ['Village centre', 'Burj Al-Muluk, Marjayoun District, Lebanon']},
 {'id': 'lb-an-al-mari-saint-george',
  'parent': 'an-tyre-sidon',
  'country': 'LB',
  'name': 'Church of Saint George in Al-Mari',
  'local': 'كنيسة القديس جاورجيوس للروم الأرثوذكس - الماري',
  'seat': 'Al-Mari',
  'sources': ['https://web.archive.org/web/20250319190231id_/http://home.balamand.edu.lb/arabic/ARPOA.asp?id=2767',
              'https://www.elnashra.com/news/show/1650895/%D8%A7%D9%84%D8%B7%D9%88%D8%A7%D8%A6%D9%81-%D8%A7%D9%84%D9%85%D8%B3%D9%8A%D8%AD%D9%8A%D8%A9-%D9%85%D9%86%D8%B7%D9%82%D8%A9-%D8%AD%D8%A7%D8%B5%D8%A8%D9%8A%D8%A7-%D8%A7%D8%AD%D8%AA%D9%81%D9%84%D8%AA-%D8%A8%D8%B9%D9%8A%D8%AF-%D8%A7%D9%84%D9%85%D9%8A%D9%84%D8%A7%D8%AF-?amp=1',
              'https://www.youtube.com/watch?v=uPKy4r8BYUA'],
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'address': ['Al-Mari, Hasbaya District, Lebanon']},
 {'id': 'lb-an-deir-mimas-archangel-michael',
  'parent': 'an-tyre-sidon',
  'country': 'LB',
  'name': 'Church of Archangel Michael in Deir Mimas',
  'local': 'كنيسة رئيس الملائكة ميخائيل للروم الأرثوذكس - دير ميماس',
  'seat': 'Deir Mimas',
  'sources': ['https://web.archive.org/web/20250319190231id_/http://home.balamand.edu.lb/arabic/ARPOA.asp?id=2767',
              'https://alnour1942.org/images/issues/2017/2017-07.pdf#page=52',
              'https://beirutnewscenter.com/archives/1193305'],
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'address': ['Deir Mimas, Marjayoun District, Lebanon']},
 {'id': 'lb-an-kfeir-saint-george',
  'parent': 'an-tyre-sidon',
  'country': 'LB',
  'name': 'Church of Saint George in Kfeir',
  'local': 'كنيسة القديس جاورجيوس للروم الأرثوذكس - الكفير',
  'seat': 'Kfeir',
  'sources': ['https://antiochpatriarchate.org/en/archdioces/tyre-sidon-and-dependencies/',
              'https://tika.gov.tr/en/detail-tika_supports_a_greek_orthodox_church_in_lebanon/',
              'https://www.khoolood.com/obituaries/86690/'],
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'address': ['Kfeir, Hasbaya District, Lebanon']}])

ROWS = {
    **LEVANT_ROWS,
    "an-beirut": BEIRUT_ROWS,
    "an-byblos": MOUNT_LEBANON_ROWS,
    "an-zahleh": ZAHLE_ROWS,
    "an-tripoli": TRIPOLI_ROWS,
}
EXPECTED = {"an-akkar": 12, "an-beirut": 16, "an-byblos": 108,
            "an-tyre-sidon": 10, "an-zahleh": 26, "an-tripoli": 36}
EXPECTED_TOTAL = 213
EXPECTED_CONTACT_ROWS = 84
EXPECTED_EMAIL_VALUES = 28
EXPECTED_PHONE_VALUES = 159
EXPECTED_SITE_ROWS = 16
ALLOWED_KINDS = {"parish", "monastery"}
ALLOWED_RANKS = {
    "Church", "Chapel", "Cathedral", "Monastery", "Shrine",
    "Patriarchal Monastery", "Metochion",
}
ALL_SOURCE_ROWS = (
    BEIRUT_ROWS + ZAHLE_ROWS + TRIPOLI_ROWS + MOUNT_LEBANON_ROWS +
    DIRECT_ANTIOCH_ROWS + DIRECT_RUSSIA_ROWS +
    [row for branch in LEVANT_ROWS.values() for row in branch]
)
ENGLISH_NAMES = {item["id"]: item["name"] for item in ALL_SOURCE_ROWS}
ENGLISH_SEATS = {item["seat"]: item["seat"] for item in ALL_SOURCE_ROWS}

# Every contact below is the body's public institutional contact as printed by
# a current first-party Church source. Empty values are deliberate.
CONTACTS = {
    item["id"]: {
        "emails": [],
        "phones": [],
        "contact_sources": [],
    }
    for item in ALL_SOURCE_ROWS
}

_CONTACT_UPDATES = {
    "lb-an-beirut-saint-george-cathedral": {"phones": ["01 980 920"]},
    "lb-an-beirut-annunciation-theotokos": {"phones": ["01 339 426"]},
    "lb-an-beirut-dormition-theotokos": {
        "phones": ["01 340 347", "01 341 881"],
    },
    "lb-an-beirut-archangels-michael-gabriel": {
        "phones": ["01 657 857", "01 657 756"],
    },
    "lb-an-beirut-prophet-elias-btina-monastery": {
        "phones": ["01 301 680", "01 701 953"],
    },
    "lb-an-beirut-prophet-elias-msaytbeh": {"phones": ["01 315 662"]},
    "lb-an-beirut-saint-nicholas-ashrafieh": {
        "phones": ["01 216 053", "01 203 308", "01 203 309"],
    },
    "lb-an-beirut-saint-george-souk-el-ghareb-monastery": {
        "phones": ["05 270 135", "05 270 030"],
    },
    "lb-an-beirut-saint-george-rmeil": {"phones": ["01 584 953"]},
    "lb-an-beirut-saint-dimitrios-ashrafieh": {
        "phones": ["01 216 885", "01 334 086"],
    },
    "lb-an-beirut-saint-catherine-monastery": {"phones": ["01 200 239"]},
    "lb-an-zahleh-saint-nicholas-midan": {
        "phones": ["08/820527", "08/818630"],
    },
    "lb-an-zahleh-saint-nicholas-gardenia": {
        "phones": ["08/820527"],
    },
    "lb-an-zahleh-saint-andrew-rayak": {
        "phones": ["08/951127"],
    },
    "lb-an-zahleh-saint-george-housh-el-omara": {
        "phones": ["08/811695"],
    },
    "lb-an-zahleh-nativity-theotokos-qabb-elias": {
        "phones": ["08/501166"],
    },
    "lb-an-zahleh-annunciation-theotokos-chlifa": {
        "phones": ["08/300082"],
    },
    "lb-an-zahleh-dormition-theotokos-hadath-baalbek": {
        "phones": ["08/300082"],
    },
    "lb-an-zahleh-our-lady-earthquake-zahleh": {
        "phones": ["08/817868"],
    },
    "lb-an-zahleh-saint-george-qaraoun": {
        "phones": ["08/801232"],
    },
    "lb-an-zahleh-transfiguration-makseh": {
        "phones": ["08/801232"],
    },
    "lb-an-zahleh-saint-anthony-maallaqa": {
        "phones": ["08/800890"],
    },
    "lb-an-zahleh-archangel-michael-ablah": {
        "phones": ["08/950776"],
    },
    "lb-an-zahleh-our-lady-beit-chama": {
        "phones": ["08/950776"],
    },
    "lb-an-zahleh-saint-george-qaa-el-rim": {
        "phones": ["80/800130"],
    },
    "lb-an-zahleh-holy-cross-rayit": {
        "phones": ["08/800130"],
    },
    "lb-an-zahleh-saint-george-kafr-zabad": {
        "phones": ["08/807932"],
    },
    "lb-an-zahleh-saint-george-talia": {
        "phones": ["08/829599"],
    },
    "lb-an-zahleh-prophet-elias-housh-barada": {
        "phones": ["08/829599"],
    },
    "lb-an-zahleh-saint-john-baptist-taalabaya": {
        "phones": ["08/925533"],
    },
    "lb-an-zahleh-saint-george-jdita": {
        "phones": ["08/925533"],
    },
    "lb-an-tripoli-fervent-intercessor-badba-monastery": {
        "phones": ["06-931509"],
    },
    "lb-an-tripoli-saint-james-persian-deddeh-monastery": {
        "phones": ["405176/ 06"],
    },
    "lb-an-balamand-patriarchal-monastery": {
        "phones": ["00961 6 930311"],
        "emails": ["monastery.balamand@gmail.com"],
    },
    "lb-an-saint-elias-shwayya-patriarchal-monastery": {
        "phones": ["00961 4 390046"],
    },
    "lb-ru-bsalim-metochion": {
        "phones": ["+961-04-722-633"],
        "emails": ["SanGiovanni-Libano@yandex.com"],
    },
}
for _contact_id, _contact_values in _CONTACT_UPDATES.items():
    CONTACTS[_contact_id].update(_contact_values)

_ROW_BY_ID = {item["id"]: item for item in ALL_SOURCE_ROWS}
for _contact_id, _contact in CONTACTS.items():
    if not (_contact["emails"] or _contact["phones"]):
        continue
    if _contact_id.startswith("lb-an-beirut-"):
        _contact["contact_sources"] = list(_ROW_BY_ID[_contact_id]["sources"][:1])
    elif _contact_id.startswith("lb-an-zahleh-"):
        _contact["contact_sources"] = [ZAHLE_ROSTER]
    elif _contact_id == "lb-an-tripoli-saint-james-persian-deddeh-monastery":
        _contact["contact_sources"] = [TRIPOLI_SAINT_JAMES]
    elif _contact_id == "lb-an-tripoli-fervent-intercessor-badba-monastery":
        _contact["contact_sources"] = [TRIPOLI_BADBA]
    elif _contact_id == "lb-an-balamand-patriarchal-monastery":
        _contact["contact_sources"] = [BALAMAND, ANTIOCH_DIRECTORY]
    elif _contact_id == "lb-an-saint-elias-shwayya-patriarchal-monastery":
        _contact["contact_sources"] = [ANTIOCH_DIRECTORY]
    elif _contact_id == "lb-ru-bsalim-metochion":
        _contact["contact_sources"] = [RUSSIA_METOCHION_SITE]
    else:
        raise ValueError("missing contact source for %s" % _contact_id)
    _ROW_BY_ID[_contact_id].update({
        "emails": list(_contact["emails"]),
        "phones": list(_contact["phones"]),
        "contact_sources": list(_contact["contact_sources"]),
        "contact_checked": CHECKED,
    })


LEBANON_BODY_REVIEW = {'lb-an-balamand-patriarchal-monastery': {'site': 'https://balamandmonastery.org.lb/',
                                          'address': ['Kelhat, Balamand, Lebanon'],
                                          'checked': '2026-12-16',
                                          'sources': ['https://balamandmonastery.org.lb/',
                                                      'https://www.antiochpatriarchate.org/ar/page/our-lady-of-balamand-patriarchal-monastery/142/',
                                                      'https://www.antiochpatriarchate.org/images/pages/dalil-2025-final-6762a4777cc942024-12-18-12-31-19.pdf#page=211'],
                                          'phones': ['+9616930311', '+96176880886'],
                                          'emails': ['monastery.balamand@gmail.com'],
                                          'contact_sources': ['https://balamandmonastery.org.lb/'],
                                          'contact_checked': '2026-12-16'},
 'lb-an-saint-elias-shwayya-patriarchal-monastery': {'phones': ['+9614390046', '+9613349337'],
                                                     'emails': ['costakayal.ck@gmail.com'],
                                                     'contact_sources': ['https://antiochpatriarchate.org/en/page/147/',
                                                                         'https://www.antiochpatriarchate.org/images/pages/dalil-2025-final-6762a4777cc942024-12-18-12-31-19.pdf#page=211'],
                                                     'contact_checked': '2026-12-16'},
 'lb-an-our-lady-younes-shrine': {'address': ["Al-Tarbi'a Alley, Churches Street",
                                              'Old Tripoli, Lebanon'],
                                  'checked': '2026-12-16',
                                  'sources': ['https://sites.google.com/view/tripoliparish/The-Parish/History',
                                              'https://archtripoli.org/Archdiocese/Parish']},
 'lb-an-zahleh-saint-nicholas-midan': {'phones': ['+9618820527',
                                                  '+9618818630',
                                                  '+9613009609',
                                                  '+9613379808'],
                                       'contact_checked': '2026-12-16',
                                       'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                       'checked': '2026-12-16'},
 'lb-an-zahleh-saint-nicholas-gardenia': {'phones': ['+9618820527', '+9613009609'],
                                          'contact_checked': '2026-12-16',
                                          'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                          'checked': '2026-12-16'},
 'lb-an-zahleh-saint-george-deir-el-ghazal': {'phones': ['+9613138265'],
                                              'contact_checked': '2026-12-16',
                                              'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                              'site': 'https://www.facebook.com/deirlghazale/',
                                              'checked': '2026-12-16'},
 'lb-an-zahleh-saint-andrew-rayak': {'phones': ['+9618951127', '+9613662892'],
                                     'contact_checked': '2026-12-16',
                                     'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                     'checked': '2026-12-16'},
 'lb-an-zahleh-saint-george-housh-el-omara': {'phones': ['+9618811695',
                                                         '+9613329627',
                                                         '+9613672273'],
                                              'contact_checked': '2026-12-16',
                                              'contact_sources': ['https://archzahle.com/archdiocese/parishes/',
                                                                  'https://archzahle.com/archdiocese/priests/'],
                                              'site': 'https://www.facebook.com/stgeorgeshochelomara/',
                                              'checked': '2026-12-16'},
 'lb-an-zahleh-nativity-theotokos-qabb-elias': {'phones': ['+9618501166', '+96181310211'],
                                                'contact_checked': '2026-12-16',
                                                'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                                'checked': '2026-12-16'},
 'lb-an-zahleh-annunciation-theotokos-chlifa': {'phones': ['+9618300082', '+96171676416'],
                                                'contact_checked': '2026-12-16',
                                                'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                                'checked': '2026-12-16'},
 'lb-an-zahleh-dormition-theotokos-hadath-baalbek': {'phones': ['+9618300082', '+96171676416'],
                                                     'contact_checked': '2026-12-16',
                                                     'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                                     'checked': '2026-12-16'},
 'lb-an-zahleh-our-lady-earthquake-zahleh': {'phones': ['+9618817868', '+9613321248'],
                                             'contact_checked': '2026-12-16',
                                             'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                             'site': 'https://www.facebook.com/zalzalehchurch/',
                                             'checked': '2026-12-16'},
 'lb-an-zahleh-saint-george-qaraoun': {'phones': ['+9618801232', '+96176827982'],
                                       'contact_checked': '2026-12-16',
                                       'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                       'checked': '2026-12-16'},
 'lb-an-zahleh-transfiguration-makseh': {'phones': ['+9618801232', '+96176827982'],
                                         'contact_checked': '2026-12-16',
                                         'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                         'checked': '2026-12-16'},
 'lb-an-zahleh-saint-anthony-maallaqa': {'phones': ['+9618800890', '+9613239871'],
                                         'contact_checked': '2026-12-16',
                                         'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                         'checked': '2026-12-16'},
 'lb-an-zahleh-archangel-michael-ablah': {'phones': ['+9618950776', '+9613226286'],
                                          'contact_checked': '2026-12-16',
                                          'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                          'site': 'https://www.facebook.com/stmichaelchurch.ablah',
                                          'checked': '2026-12-16'},
 'lb-an-zahleh-our-lady-beit-chama': {'phones': ['+9618950776', '+9613226286'],
                                      'contact_checked': '2026-12-16',
                                      'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                      'checked': '2026-12-16'},
 'lb-an-zahleh-saint-george-qaa-el-rim': {'phones': ['+9618800130', '+96170528920'],
                                          'contact_checked': '2026-12-16',
                                          'contact_sources': ['https://archzahle.com/archdiocese/parishes/',
                                                              'https://archzahle.com/archdiocese/priests/'],
                                          'checked': '2026-12-16'},
 'lb-an-zahleh-holy-cross-rayit': {'phones': ['+9618800130', '+96170528920'],
                                   'contact_checked': '2026-12-16',
                                   'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                   'checked': '2026-12-16'},
 'lb-an-zahleh-saint-george-kafr-zabad': {'phones': ['+9618807932', '+96170777173'],
                                          'contact_checked': '2026-12-16',
                                          'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                          'checked': '2026-12-16'},
 'lb-an-zahleh-saint-george-talia': {'phones': ['+9618829599', '+9613581847'],
                                     'contact_checked': '2026-12-16',
                                     'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                     'checked': '2026-12-16'},
 'lb-an-zahleh-prophet-elias-housh-barada': {'phones': ['+9618829599', '+9613581847'],
                                             'contact_checked': '2026-12-16',
                                             'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                             'checked': '2026-12-16'},
 'lb-an-zahleh-saint-john-baptist-taalabaya': {'phones': ['+9618925533', '+9613940157'],
                                               'contact_checked': '2026-12-16',
                                               'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                               'checked': '2026-12-16'},
 'lb-an-zahleh-saint-george-jdita': {'phones': ['+9618925533', '+9613940157'],
                                     'contact_checked': '2026-12-16',
                                     'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                     'checked': '2026-12-16'},
 'lb-an-zahleh-prophet-elias-niha': {'phones': ['+96170865170'],
                                     'contact_checked': '2026-12-16',
                                     'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                     'checked': '2026-12-16'},
 'lb-an-zahleh-saint-nicholas-terbol': {'phones': ['+96170865170'],
                                        'contact_checked': '2026-12-16',
                                        'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                        'checked': '2026-12-16'},
 'lb-an-zahleh-dormition-theotokos-qousaya': {'phones': ['+9613688257'],
                                              'contact_checked': '2026-12-16',
                                              'contact_sources': ['https://archzahle.com/archdiocese/parishes/',
                                                                  'https://archzahle.com/archdiocese/priests/'],
                                              'checked': '2026-12-16'},
 'lb-an-zahleh-saint-george-baalbek': {'phones': ['+96171964720'],
                                       'contact_checked': '2026-12-16',
                                       'contact_sources': ['https://archzahle.com/archdiocese/parishes/'],
                                       'checked': '2026-12-16'}}
LEBANON_BODY_REVIEW.update({'lb-an-beirut-saint-george-cathedral': {'address': ['Nejmeh Square, Downtown Beirut',
                                                     'Beirut, Lebanon'],
                                         'sources': ['https://quartos.org.lb/Churches/1',
                                                     'https://www.beirut.com/en/directory/saint-george-orthodox-cathedral/'],
                                         'phones': ['+9611980920',
                                                    '+9613568660',
                                                    '+9613805265',
                                                    '+96170705473'],
                                         'emails': ['romanosjoubran@gmail.com',
                                                    'rvdnektarios@gmail.com',
                                                    'quartos@outlook.com'],
                                         'contact_sources': ['https://quartos.org.lb/Churches/1'],
                                         'contact_checked': '2026-12-16',
                                         'site': 'https://www.facebook.com/SaintGeorgeCathedralBeirut',
                                         'checked': '2026-12-16'},
 'lb-an-beirut-entrance-theotokos-monastery': {'address': ['Convent of the Presentation, Achrafieh',
                                                           'Beirut, Lebanon'],
                                               'sources': ['https://quartos.org.lb/Churches/2'],
                                               'phones': ['+9611324405',
                                                          '+9611201406',
                                                          '+9613211330',
                                                          '+9611200652',
                                                          '+96170995916'],
                                               'emails': ['revfarah@hotmail.com',
                                                          'fr.porphyrios@balamand.edu.lb'],
                                               'contact_sources': ['https://quartos.org.lb/Churches/2'],
                                               'contact_checked': '2026-12-16',
                                               'site': 'https://www.facebook.com/pndp.ashrafieh',
                                               'checked': '2026-12-16'},
 'lb-an-beirut-annunciation-theotokos': {'address': ['Annunciation Orthodox Church, Achrafieh',
                                                     'Beirut, Lebanon'],
                                         'sources': ['https://quartos.org.lb/Churches/3'],
                                         'phones': ['+9611339426',
                                                    '+9613345677',
                                                    '+96124405939',
                                                    '+9613521064'],
                                         'emails': ['dimasgeorge67@gmail.com'],
                                         'contact_sources': ['https://quartos.org.lb/Churches/3'],
                                         'contact_checked': '2026-12-16',
                                         'site': 'https://www.facebook.com/profile.php?id=61556752350109',
                                         'checked': '2026-12-16'},
 'lb-an-beirut-dormition-theotokos': {'address': ['Saint Mary Orthodox Church, Ras Beirut',
                                                  'Beirut, Lebanon'],
                                      'sources': ['https://quartos.org.lb/Churches/4',
                                                  'https://guide.moovtoo.com/LB/en/sites-religieux/detail/saint-marys-orthodox-church-18644'],
                                      'phones': ['+9611340347',
                                                 '+9611341881',
                                                 '+9613634466',
                                                 '+9611744996',
                                                 '+9613413406'],
                                      'emails': ['nicolaosmaira@hotmail.com'],
                                      'contact_sources': ['https://quartos.org.lb/Churches/4'],
                                      'contact_checked': '2026-12-16',
                                      'checked': '2026-12-16'},
 'lb-an-beirut-archangels-michael-gabriel': {'address': ['Knisset Mar Mikhael Street, Mazraa',
                                                         'Beirut, Lebanon'],
                                             'sources': ['https://quartos.org.lb/Churches/5',
                                                         'https://journals.usj.edu.lb/travauxetjours/fr/article/download/307/298/546#page=6'],
                                             'phones': ['+9611657857',
                                                        '+9611657756',
                                                        '+9613338303',
                                                        '+9611862663'],
                                             'emails': ['bwehbe@sgub.edu.lb'],
                                             'contact_sources': ['https://quartos.org.lb/Churches/5'],
                                             'contact_checked': '2026-12-16',
                                             'site': 'https://www.facebook.com/profile.php?id=100070116455994',
                                             'checked': '2026-12-16'},
 'lb-an-beirut-prophet-elias-btina-monastery': {'address': ['Mar Elias Street, Btina',
                                                            'Beirut, Lebanon'],
                                                'sources': ['https://quartos.org.lb/Churches/6',
                                                            'https://pcma.uw.edu.pl/wp-content/uploads/pam/PAM_2011_XXIII_1/PAM_23_1_Mar_Elias_Btina_Beirut_Chmielewski_Waliszewski.pdf#page=2'],
                                                'phones': ['+9611301680',
                                                           '+9611701953',
                                                           '+9613213901',
                                                           '+9611314597',
                                                           '+9614390964'],
                                                'emails': ['fatherataya@gmail.com'],
                                                'contact_sources': ['https://quartos.org.lb/Churches/6'],
                                                'contact_checked': '2026-12-16',
                                                'site': 'https://www.facebook.com/profile.php?id=100064802223635',
                                                'checked': '2026-12-16'},
 'lb-an-beirut-prophet-elias-msaytbeh': {'address': ['Prophet Elias Orthodox Church, Msaytbeh',
                                                     'Beirut, Lebanon'],
                                         'sources': ['https://quartos.org.lb/Churches/7'],
                                         'phones': ['+9611315662',
                                                    '+9613840093',
                                                    '+9614409568',
                                                    '+9613648550',
                                                    '+9611705390'],
                                         'emails': ['tito.ihakim@yahoo.com'],
                                         'contact_sources': ['https://quartos.org.lb/Churches/7'],
                                         'contact_checked': '2026-12-16',
                                         'checked': '2026-12-16'},
 'lb-an-beirut-saint-nicholas-ashrafieh': {'address': ['Saint Nicholas Orthodox Church, Achrafieh',
                                                       'Beirut, Lebanon'],
                                           'sources': ['https://quartos.org.lb/Churches/8'],
                                           'phones': ['+9611216053',
                                                      '+9611203308',
                                                      '+9611203309',
                                                      '+9613681469'],
                                           'emails': ['bassilios28@hotmail.com',
                                                      'perebassilios@gmail.com'],
                                           'contact_sources': ['https://quartos.org.lb/Churches/8'],
                                           'contact_checked': '2026-12-16',
                                           'checked': '2026-12-16'},
 'lb-an-beirut-saint-george-souk-el-ghareb-monastery': {'address': ['Saint George Monastery',
                                                                    'Souk El Ghareb, Aley, '
                                                                    'Lebanon'],
                                                        'sources': ['https://quartos.org.lb/Churches/9'],
                                                        'phones': ['+9615270135',
                                                                   '+9615270030',
                                                                   '+9613359443',
                                                                   '+9611215319'],
                                                        'emails': ['rvfphilip@hotmail.com'],
                                                        'contact_sources': ['https://quartos.org.lb/Churches/9'],
                                                        'contact_checked': '2026-12-16',
                                                        'checked': '2026-12-16'},
 'lb-an-beirut-saint-george-rmeil': {'address': ['Saint George Orthodox Church, Rmeil',
                                                 'Beirut, Lebanon'],
                                     'sources': ['https://quartos.org.lb/Churches/10'],
                                     'phones': ['+9611584953',
                                                '+9613335544',
                                                '+9613756318',
                                                '+9611885802'],
                                     'emails': ['khouriehv@hotmail.com',
                                                'patteraxarlis8@gmail.com'],
                                     'contact_sources': ['https://quartos.org.lb/Churches/10'],
                                     'contact_checked': '2026-12-16',
                                     'checked': '2026-12-16'},
 'lb-an-beirut-saint-dimitrios-ashrafieh': {'address': ['Saint Dimitrios Orthodox Church, '
                                                        'Achrafieh',
                                                        'Beirut, Lebanon'],
                                            'sources': ['https://quartos.org.lb/Churches/11'],
                                            'phones': ['+9611216885',
                                                       '+9611334086',
                                                       '+9613664654',
                                                       '+9611337694',
                                                       '+9613999213'],
                                            'emails': ['peredimi@stdimitry-bey.org',
                                                       'rev.youil@hotmail.com'],
                                            'contact_sources': ['https://quartos.org.lb/Churches/11'],
                                            'contact_checked': '2026-12-16',
                                            'site': 'https://www.facebook.com/pages/St.%20Dimitrios%20Achrafieh/223661491030137',
                                            'checked': '2026-12-16'},
 'lb-an-beirut-saint-catherine-monastery': {'address': ['Monastery and School of Zahrat El Ihsan',
                                                        'Rue Zahrat El-Ihsan, Achrafieh, Beirut, '
                                                        'Lebanon'],
                                            'sources': ['https://quartos.org.lb/Churches/12',
                                                        'https://www.zahrat-el-ihsan.edu.lb/ContactUs'],
                                            'phones': ['+9611200239',
                                                       '+9613333558',
                                                       '+9611327345',
                                                       '+9613814640'],
                                            'emails': ['Elie.daniel@std.balamand.edu.lb'],
                                            'contact_sources': ['https://quartos.org.lb/Churches/12'],
                                            'contact_checked': '2026-12-16',
                                            'checked': '2026-12-16'},
 'lb-an-beirut-saint-john-baptist': {'address': ['Mar Elias Btina Cemetery, Wata El Msaytbeh',
                                                 'Beirut, Lebanon'],
                                     'sources': ['https://quartos.org.lb/Churches/14',
                                                 'https://media.al-akhbar.com/PDF_Files/4344/alakhbar20210520.pdf#page=9'],
                                     'phones': ['+9613213901', '+9611314597', '+9614390964'],
                                     'emails': ['fatherataya@gmail.com'],
                                     'contact_sources': ['https://quartos.org.lb/Churches/14'],
                                     'contact_checked': '2026-12-16',
                                     'rank': 'Chapel',
                                     'parent': 'lb-an-beirut-prophet-elias-btina-monastery',
                                     'checked': '2026-12-16'},
 'lb-an-beirut-saint-catherine-annunciation-college': {'address': ['Beirut Annunciation Orthodox '
                                                                   'College',
                                                                   'Saint George Hospital Street, '
                                                                   'Achrafieh, Beirut, Lebanon'],
                                                       'sources': ['https://quartos.org.lb/Churches/15',
                                                                   'https://www.educalys.edu.lb/contactus/contactus.php?wsid=bac'],
                                                       'rank': 'Chapel',
                                                       'checked': '2026-12-16'},
 'lb-an-beirut-saint-george-university-medical-center': {'address': ['Saint George University '
                                                                     'Medical Center',
                                                                     'Achrafieh, Beirut, Lebanon'],
                                                         'sources': ['https://quartos.org.lb/Churches/16',
                                                                     'https://www.stgeorgehospital.org/contact'],
                                                         'phones': ['+96170705473'],
                                                         'emails': ['quartos@outlook.com'],
                                                         'contact_sources': ['https://quartos.org.lb/Churches/16'],
                                                         'contact_checked': '2026-12-16',
                                                         'rank': 'Chapel',
                                                         'checked': '2026-12-16'},
 'lb-an-beirut-saints-anthony-porphyrios': {'address': ['Orthodox Archdiocese of Beirut, Achrafieh',
                                                        'Beirut, Lebanon'],
                                            'sources': ['https://quartos.org.lb/Churches/17'],
                                            'phones': ['+9613147864', '+9613826394'],
                                            'emails': ['nobeid@quartos.org.lb',
                                                       'mkhayat@quartos.org.lb'],
                                            'contact_sources': ['https://quartos.org.lb/Churches/17'],
                                            'contact_checked': '2026-12-16',
                                            'rank': 'Chapel',
                                            'checked': '2026-12-16'}})
for _id, _values in LEBANON_BODY_REVIEW.items():
    _ROW_BY_ID[_id].update(_values)

for _row in (MOUNT_LEBANON_ROWS + TRIPOLI_PARISH_REVIEW +
             [_ROW_BY_ID[_id] for _id in LEBANON_BODY_REVIEW]):
    CONTACTS[_row["id"]] = {
        key: list(_row.get(key) or []) for key in ("emails", "phones", "contact_sources")
    }


def clean(source):
    item = {
        key: value for key, value in source.items()
        if value not in (None, "", [])
    }
    item.setdefault("checked", CHECKED)
    sources = list(item.get("sources") or [])
    if not sources or len(sources) > 3:
        raise ValueError("%s must cite one to three sources" % item.get("id"))
    if not all(str(url).startswith("https://") for url in sources):
        raise ValueError("%s carries a non-HTTPS source" % item.get("id"))
    item["sources"] = sources
    item["cite"] = list(sources)
    return item


def _validate_row(item, seen, branch_seen, names):
    row_id = item.get("id")
    if not row_id or row_id in seen:
        raise ValueError("duplicate or missing id: %s" % row_id)
    if not re.fullmatch(r"[a-z0-9-]+", row_id):
        raise ValueError("%s is not a stable ASCII id" % row_id)
    if item.get("parent") not in branch_seen:
        raise ValueError("%s hangs off an unknown parent: %s" % (
            row_id, item.get("parent"),
        ))
    if item.get("country") != "LB":
        raise ValueError("%s is outside Lebanon" % row_id)
    if item.get("kind") not in ALLOWED_KINDS:
        raise ValueError("%s has an unsupported kind" % row_id)
    if item.get("rank") not in ALLOWED_RANKS:
        raise ValueError("%s has an unsupported rank" % row_id)
    if not item.get("name") or not item.get("local"):
        raise ValueError("%s lacks a usable local or English name" % row_id)
    name_key = item["name"].casefold()
    if name_key in names:
        raise ValueError("duplicate reader-facing name: %s and %s" % (
            names[name_key], row_id,
        ))
    if item.get("address") and (
            not isinstance(item["address"], list) or
            not all(isinstance(line, str) for line in item["address"])):
        raise ValueError("%s has an invalid address" % row_id)
    if item.get("site") and not item["site"].startswith("https://"):
        raise ValueError("%s has a non-HTTPS body-owned site" % row_id)
    rendered = json.dumps(item, ensure_ascii=False)
    if any(mark in rendered for mark in (
            "\u2013", "\u2014", "\ufffd", "\u2018", "\u2019",
            "\u201c", "\u201d")):
        raise ValueError("%s has forbidden punctuation or encoding" % row_id)
    seen.add(row_id)
    branch_seen.add(row_id)
    names[name_key] = row_id


def build():
    payloads = {}
    seen = set(ROWS)
    names = {}
    for parent, source_rows in ROWS.items():
        rows = []
        branch_seen = {parent}
        for source in source_rows:
            item = clean(source)
            _validate_row(item, seen, branch_seen, names)
            rows.append(item)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s count changed: %d" % (parent, len(rows)))
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "country": "LB",
            "rows": rows,
        }

    for root_parent, source_rows in (
            ("antioch", DIRECT_ANTIOCH_ROWS),
            ("russia", DIRECT_RUSSIA_ROWS)):
        branch_seen = {root_parent}
        for source in source_rows:
            item = clean(source)
            _validate_row(item, seen, branch_seen, names)

    row_ids = {item["id"] for item in ALL_SOURCE_ROWS}
    if set(ENGLISH_NAMES) != row_ids or len(row_ids) != EXPECTED_TOTAL:
        raise ValueError("Lebanon English name map is out of sync")
    if set(CONTACTS) != row_ids:
        raise ValueError("Lebanon contact map is out of sync")
    for row_id, contact in CONTACTS.items():
        if set(contact) != {"emails", "phones", "contact_sources"}:
            raise ValueError("%s contact map has the wrong fields" % row_id)
        has_contacts = bool(contact["emails"] or contact["phones"])
        if has_contacts != bool(contact["contact_sources"]):
            raise ValueError("%s contact provenance is out of sync" % row_id)
        if len(contact["contact_sources"]) > 3 or not all(
                str(url).startswith("https://")
                for url in contact["contact_sources"]):
            raise ValueError("%s contact map has invalid sources" % row_id)
        if not all(isinstance(value, str) and value.strip()
                   for key in ("emails", "phones")
                   for value in contact[key]):
            raise ValueError("%s contact map has an empty value" % row_id)
    if sum(bool(value["emails"] or value["phones"])
           for value in CONTACTS.values()) != EXPECTED_CONTACT_ROWS:
        raise ValueError("Lebanon contact-bearing row total is out of sync")
    if sum(len(value["emails"]) for value in CONTACTS.values()) != \
            EXPECTED_EMAIL_VALUES:
        raise ValueError("Lebanon email total is out of sync")
    if sum(len(value["phones"]) for value in CONTACTS.values()) != \
            EXPECTED_PHONE_VALUES:
        raise ValueError("Lebanon phone total is out of sync")
    if sum(bool(item.get("site")) for item in ALL_SOURCE_ROWS) != \
            EXPECTED_SITE_ROWS:
        raise ValueError("Lebanon body-owned site total is out of sync")
    if sum(EXPECTED.values()) + len(DIRECT_ANTIOCH_ROWS) + \
            len(DIRECT_RUSSIA_ROWS) != EXPECTED_TOTAL:
        raise ValueError("Lebanon branch total must remain %d" % EXPECTED_TOTAL)
    return payloads


def validate_candidate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if ledger.get("v") != 1 or ledger.get("country") != "LB":
        raise ValueError("Lebanon candidate ledger has the wrong schema or country")
    if ledger.get("checked") != CHECKED:
        raise ValueError("Lebanon candidate ledger check date is out of sync")
    summary = ledger.get("published_summary") or {}
    expected_summary = {
        **EXPECTED,
        "antioch": 3,
        "russia": 2,
        "total": EXPECTED_TOTAL,
        "canonical_jurisdictions_represented": 2,
        "contact_rows": EXPECTED_CONTACT_ROWS,
        "public_email_values": EXPECTED_EMAIL_VALUES,
        "public_phone_values": EXPECTED_PHONE_VALUES,
        "body_owned_sites": EXPECTED_SITE_ROWS,
    }
    if summary != expected_summary:
        raise ValueError("Lebanon candidate ledger totals are out of sync")
    required_lists = (
        "candidates", "reconciliation", "exclusions",
        "official_jurisdiction_audit",
    )
    for key in required_lists:
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Lebanon candidate ledger lacks %s" % key)
    candidate_ids = []
    for item in ledger["candidates"]:
        candidate_id = item.get("candidate_id")
        if not candidate_id or not re.fullmatch(r"[a-z0-9-]+", candidate_id):
            raise ValueError("candidate ledger carries an invalid id")
        if item.get("country") != "LB":
            raise ValueError("%s is outside Lebanon" % candidate_id)
        candidate_ids.append(candidate_id)
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Lebanon candidate ledger has duplicate ids")
    required_categories = {
        "affiliation-unclear", "aggregate-only", "historical",
        "noncanonical", "uncertain", "unnamed",
    }
    categories = {item.get("category") for item in ledger["candidates"]}
    if categories < required_categories:
        raise ValueError("Lebanon candidate ledger lacks a required category")
    for section in required_lists:
        for item in ledger[section]:
            sources = item.get("sources") or []
            if not sources or len(sources) > 3:
                raise ValueError("Lebanon ledger item must cite one to three sources")
            if not all(str(url).startswith("https://") for url in sources):
                raise ValueError("Lebanon ledger item carries a non-HTTPS source")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in (
            "\u2013", "\u2014", "\ufffd", "\u2018", "\u2019",
            "\u201c", "\u201d")):
        raise ValueError("Lebanon candidate ledger has forbidden punctuation")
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
        print("directory Lebanon: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print(
            "Lebanon: %d current officially named bodies across "
            "2 canonical jurisdictions" % EXPECTED_TOTAL
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
