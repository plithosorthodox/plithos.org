#!/usr/bin/env python3
"""Current officially named Eastern Orthodox bodies in Syria.

The current first-party records of the Patriarchates of Antioch, Moscow,
and Romania establish the bodies below. Existing Syrian Antiochian
archdiocesan parent rows are not duplicated here.

    python tools/directory_syria.py --check
    python tools/directory_syria.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "syria.json"
CHECKED = "2026-11-15"

DAMASCUS_ROSTER_EN = (
    "https://www.antiochpatriarchate.org/en/category/"
    "churches-of-damascus-and-rural-damascus/105/"
)
DAMASCUS_ROSTER_AR = (
    "https://www.antiochpatriarchate.org/ar/category/"
    "%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-"
    "%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/"
)
DWEILAA = "https://www.antiochpatriarchate.org/ar/page/2959/"
MARIAMITE_CURRENT = "https://antiochpatriarchate.org/en/page/3040/"
ANTIOCH_MONASTERIES = "https://antiochpatriarchate.org/en/category/38/"
SAYDNAYA_OUR_LADY = "https://www.antiochpatriarchate.org/en/page/146/"
SAYDNAYA_SAINT_GEORGE = "https://www.antiochpatriarchate.org/en/page/144/"
SAYDNAYA_CHERUBIM = "https://antiochpatriarchate.org/en/page/143/"
MAALULA_SAINT_THECLA = "https://www.antiochpatriarchate.org/en/page/149/"
AL_HOMEYRA = "https://antiochpatriarchate.org/en/page/145/"
RUSSIA_REPRESENTATION = "https://representation-damascus.org/"
RUSSIA_CURRENT = "https://mospat.ru/en/news/94542/"
ROMANIA_EXTERNAL = (
    "https://patriarhia.ro/en/organization-of-the-romanian-orthodox-church/"
    "external-representations-and-communities/"
)


def body(row_id, parent, name, local, seat, rank, sources,
         kind="parish", address=None, phones=None, emails=None, site=None,
         contact_sources=None):
    item = {
        "id": row_id,
        "parent": parent,
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "SY",
        "address": address,
        "sources": sources,
        "site": site,
    }
    phone_values = list(phones or [])
    email_values = list(emails or [])
    if phone_values or email_values:
        item.update({
            "emails": email_values,
            "phones": phone_values,
            "contact_sources": list(contact_sources or sources),
            "contact_checked": CHECKED,
        })
    return item


def damascus_church(slug, name, local, seat, location, phones=None,
                     parent="antioch", sources=None, rank="Church"):
    source_values = list(sources or [DAMASCUS_ROSTER_EN, DAMASCUS_ROSTER_AR])
    return body(
        "sy-an-%s" % slug,
        parent,
        name,
        local,
        seat,
        rank,
        source_values,
        address=[location, "Syria"],
        phones=phones,
        contact_sources=[DAMASCUS_ROSTER_AR] if phones else None,
    )


ANTIOCH_MONASTERY_ROWS = [
    body(
        "sy-an-our-lady-saydnaya-monastery",
        "antioch",
        "Our Lady of Saydnaya Patriarchal Monastery",
        "دير سيّدة صيدنايا البطريركيّ",
        "Saydnaya",
        "Patriarchal Monastery",
        [SAYDNAYA_OUR_LADY, ANTIOCH_MONASTERIES],
        kind="monastery",
        address=["Our Lady of Saydnaya Patriarchal Monastery",
                 "Saydnaya, Syria"],
        phones=[
            "+963 11 595 1 900",
            "+963 11 595 0 547",
            "+963 11 595 1 648",
        ],
        contact_sources=[SAYDNAYA_OUR_LADY],
    ),
    body(
        "sy-an-saint-george-saydnaya-monastery",
        "sy-an-our-lady-saydnaya-monastery",
        "Saint George Saydnaya Patriarchal Monastery",
        "دير القدّيس جاورجيوس - صيدنايا البطريركيّ",
        "Saydnaya",
        "Patriarchal Monastery",
        [SAYDNAYA_SAINT_GEORGE, ANTIOCH_MONASTERIES],
        kind="monastery",
        address=["St George Monastery", "P.O. Box 22458",
                 "Saydnaya, Syria"],
        phones=["+963 11 595 0 646", "+963 11 595 5 882"],
        contact_sources=[SAYDNAYA_SAINT_GEORGE],
    ),
    body(
        "sy-an-cherubim-saydnaya-monastery",
        "antioch",
        "Cherubim Saydnaya Patriarchal Monastery",
        "دير الشاروبيم - صيدنايا البطريركيّ",
        "Saydnaya",
        "Patriarchal Monastery",
        [SAYDNAYA_CHERUBIM, ANTIOCH_MONASTERIES],
        kind="monastery",
        address=["St George Monastery", "P.O. Box 22458",
                 "Saydnaya, Syria"],
        phones=["+963 11 595 3 377"],
        contact_sources=[SAYDNAYA_CHERUBIM],
    ),
    body(
        "sy-an-saint-thecla-maalula-monastery",
        "antioch",
        "Saint Thecla Ma'lula Patriarchal Monastery",
        "دير مار تقلا - معلولا البطريركيّ",
        "Ma'lula",
        "Patriarchal Monastery",
        [MAALULA_SAINT_THECLA, ANTIOCH_MONASTERIES],
        kind="monastery",
        address=["St Thecla Ma'lula Patriarchal Monastery",
                 "Ma'lula, Syria"],
        phones=["+963 11 777 0 003"],
        contact_sources=[MAALULA_SAINT_THECLA],
    ),
    body(
        "sy-an-saint-george-al-homeyra-monastery",
        "antioch",
        "Saint George Al-Homeyra Patriarchal Monastery",
        "دير القدّيس جاورجيوس - الحميراء البطريركيّ",
        "Al-Mechtaye",
        "Patriarchal Monastery",
        [AL_HOMEYRA, ANTIOCH_MONASTERIES],
        kind="monastery",
        address=["St Georges Al-Homeyra Patriarchal Monastery",
                 "Al-Mechtaye, Talkalakh, Syria"],
        phones=["+963 31 773 0 113", "+963 31 773 1 101"],
        contact_sources=[AL_HOMEYRA],
    ),
]


DAMASCUS_ROWS = [
    damascus_church(
        "damascus-mariamite", "Mariamite Cathedral",
        "الكاتدرائية المريمية", "Damascus",
        "Bab Touma - Tale' al-Feda, Damascus", ["00963 11 5413392"],
        sources=[DAMASCUS_ROSTER_EN, MARIAMITE_CURRENT],
        rank="Cathedral",
    ),
    damascus_church(
        "damascus-holy-cross", "Holy Cross Church",
        "كنيسة الصليب", "Damascus", "Qassaa, Damascus",
        ["00963 11 5427752"],
    ),
    damascus_church(
        "damascus-saint-elias-tabale", "Saint Elias Church in Tabale",
        "كنيسة مار الياس، الطبالة", "Damascus", "Tabale, Damascus",
        ["00963 11 4728868"],
    ),
    damascus_church(
        "damascus-saint-george-east-tijara",
        "Saint George Church in East Tijara",
        "كنيسة القديس جاورجيوس، شرق التجارة", "Damascus",
        "East Tijara, Damascus", ["00963 11 2236324"],
    ),
    damascus_church(
        "damascus-annunciation-barze", "Annunciation Church in Barze",
        "كنيسة سيدة البشارة، مساكن برزة", "Damascus",
        "Masaken Barze - Mousbak Al-Sone', Damascus",
    ),
    damascus_church(
        "damascus-archangel-michael-cornish-tijara",
        "Archangel Michael Church in Cornish Tijara",
        "كنيسة رئيس الملائكة مخائيل، كورنيش التجارة", "Damascus",
        "Cornish Tijara, Damascus", ["00963 11 4447126"],
    ),
    damascus_church(
        "jaramana-saint-anthony-great",
        "Saint Anthony the Great Church in Jaramana",
        "كنيسة القديس أنطونيوس الكبير، جرمانا", "Jaramana",
        "Jaramana - Al-Baladiyeh", ["00963 11 5615002"],
    ),
    damascus_church(
        "damascus-saint-nicholas-mazze", "Saint Nicholas Church in Mazze",
        "كنيسة القديس نيقولاوس، المزة", "Damascus", "Mazze, Damascus",
        ["00963 11 6663915"],
    ),
    damascus_church(
        "damascus-saint-dimitri-salhiyeh",
        "Saint Dimitri Church in Salhiyeh",
        "كنيسة القديس ديمتريوس، الصالحية", "Damascus",
        "Salhiyeh - Sebki, Damascus", ["00963 11 3331617"],
    ),
    damascus_church(
        "damascus-saint-ignatius-abou-remaneh",
        "Saint Ignatius Church in Abou Remaneh",
        "كنيسة القديس اغناطيوس، أبو رمانة", "Damascus",
        "Abou Remaneh, Damascus",
        ["00963 11 3735718", "00963 11 3737893"],
    ),
    damascus_church(
        "damascus-saint-ananias-midan", "Saint Ananias Church in Midan",
        "كنيسة القديس حنانيا، الميدان", "Damascus", "Midan, Damascus",
        ["00963 11 8881528"],
    ),
    damascus_church(
        "damascus-saints-peter-paul-dummar",
        "Saints Peter and Paul Church in Dummar",
        "كنيسة القديسين بطرس وبولس، مشروع دمر", "Damascus",
        "Mashrou' Dummar, Damascus", ["00963 11 3111553"],
    ),
    damascus_church(
        "damascus-saint-john-bab-touma",
        "Saint John of Damascus Church in Bab Touma",
        "كنيسة القديس يوحنا الدمشقي، باب توما", "Damascus",
        "Bab Touma - Sefel Al-Tale, Damascus",
    ),
    damascus_church(
        "damascus-saint-george-vault",
        "Saint George Church at the Vault in Damascus",
        "كنيسة القديس جاورجيوس المدفن", "Damascus",
        "Opposite Bab Kissan, Damascus", ["00963 11 4730090"],
    ),
]


RURAL_DAMASCUS_ROWS = [
    damascus_church(
        "jdeidet-artouz-saint-george", "Saint George Church in Jdeidet Artouz",
        "كنيسة القديس جاورجيوس، جديدة عرطوز", "Jdeidet Artouz",
        "Jdeidet Artouz, Rural Damascus", ["00963 11 6810848"],
    ),
    damascus_church(
        "qatana-saint-elias", "Saint Elias Church in Qatana",
        "كنيسة النبي الياس، قطنا", "Qatana", "Qatana, Rural Damascus",
        ["00963 11 6820196"],
    ),
    damascus_church(
        "sahnaya-saint-elias", "Saint Elias Church in Sahnaya",
        "كنيسة النبي الياس، صحنايا", "Sahnaya", "Sahnaya, Rural Damascus",
        ["00963 11 6710679"],
    ),
    damascus_church(
        "hine-saint-elias", "Saint Elias Church in Hine",
        "كنيسة النبي الياس، حينه", "Hine", "Hine, Rural Damascus",
        ["00963 11 6880918"],
    ),
    damascus_church(
        "erne-saint-george", "Saint George Church in Erne",
        "كنيسة القديس جاورجيوس، عرنة", "Erne", "Erne, Rural Damascus",
    ),
    damascus_church(
        "ain-al-shara-saint-george", "Saint George Church in Ain Al-Sha'ra",
        "كنيسة القديس جاورجيوس، عين الشعرة", "Ain Al-Sha'ra",
        "Ain Al-Sha'ra, Rural Damascus",
    ),
    damascus_church(
        "bludan-saint-george", "Saint George Church in Bludan",
        "كنيسة القديس جاورجيوس، بلودان", "Bludan", "Bludan, Rural Damascus",
    ),
    damascus_church(
        "deir-atiyeh-dormition", "Dormition of Our Lady Church in Deir 'Atiyeh",
        "كنيسة رقاد السيدة، دير عطية", "Deir 'Atiyeh",
        "Deir 'Atiyeh, Rural Damascus",
    ),
    damascus_church(
        "saydnaya-nativity-our-lady",
        "Nativity of Our Lady Church at the Monastery and Parish of Saydnaya",
        "كنيسة ميلاد السيدة، الدير ورعية صيدنايا", "Saydnaya",
        "Monastery and Parish of Saydnaya",
        parent="sy-an-our-lady-saydnaya-monastery",
    ),
    damascus_church(
        "maaret-saydnaya-saint-elias",
        "Saint Elias Church in Ma'aret Saydnaya",
        "كنيسة النبي الياس، معرة صيدنايا", "Ma'aret Saydnaya",
        "Ma'aret Saydnaya, Rural Damascus", ["00963 11 5953312"],
    ),
    damascus_church(
        "maarouneh-saint-elias", "Saint Elias Church in Ma'rouneh",
        "كنيسة النبي الياس، معرونة", "Ma'rouneh",
        "Ma'rouneh, Rural Damascus", ["00963 11 5907731"],
    ),
    damascus_church(
        "maalula-saint-elias", "Saint Elias Church in Ma'lula",
        "كنيسة النبي الياس، معلولا", "Ma'lula", "Ma'lula, Rural Damascus",
    ),
    damascus_church(
        "zabadani-dormition", "Dormition of Our Lady Church in Zabadani",
        "كنيسة رقاد السيدة، الزبداني", "Zabadani",
        "Zabadani, Rural Damascus",
    ),
    damascus_church(
        "daraya-saint-thecla", "Saint Thecla Church in Daraya",
        "كنيسة القديسة تقلا، داريا", "Daraya", "Daraya, Rural Damascus",
    ),
    damascus_church(
        "harasta-saint-elias", "Saint Elias Church in Harasta",
        "كنيسة النبي الياس، حرستا", "Harasta", "Harasta, Rural Damascus",
    ),
    damascus_church(
        "erbin-saint-george", "Saint George Church in Erbin",
        "كنيسة القديس جاورجيوس، عربين", "Erbin", "Erbin, Rural Damascus",
    ),
    damascus_church(
        "adra-annunciation", "Annunciation Church in Adra Industrial City",
        "كنيسة سيدة البشارة، مدينة عدرا العمالية", "Adra Industrial City",
        "Adra Industrial City, Rural Damascus",
    ),
]


OTHER_ANTIOCH_ROWS = [
    damascus_church(
        "dweilaa-saint-elias", "Saint Elias Church in Dweilaa",
        "كنيسة مار إلياس، الدويلعة", "Dweilaa", "Dweilaa, Damascus",
        sources=[DWEILAA],
    ),
]


DIRECT_ANTIOCH_ROWS = (
    ANTIOCH_MONASTERY_ROWS + DAMASCUS_ROWS +
    RURAL_DAMASCUS_ROWS + OTHER_ANTIOCH_ROWS
)

DIRECT_RUSSIA_ROWS = [
    body(
        "sy-ru-damascus-saint-ignatius-representation",
        "russia",
        "Church of Saint Ignatius the God-Bearer at the Representation of the Russian Orthodox Church in Damascus",
        "Храм священномученика Игнатия Богоносца при Представительстве Русской Православной Церкви в Дамаске",
        "Damascus",
        "Metochion",
        [RUSSIA_REPRESENTATION, RUSSIA_CURRENT],
        address=[
            "2709, СИРИЯ, г. Дамаск, р-н Малки, ул. Мухамеда аль Бизима, 15",
        ],
        emails=["podvorie-damascus@yandex.ru"],
        site=RUSSIA_REPRESENTATION,
        contact_sources=[RUSSIA_REPRESENTATION],
    ),
]

DIRECT_ROMANIA_ROWS = [
    body(
        "sy-ro-damascus-community",
        "romania",
        "Romanian Orthodox Community in Syria",
        "Comunitatea Ortodoxă Română din Siria",
        "Damascus",
        "Community",
        [ROMANIA_EXTERNAL],
        phones=["+40-742.013.538"],
        emails=["gheorghecostea@yahoo.com"],
        site="https://bordamascsiria.wordpress.com/",
        contact_sources=[ROMANIA_EXTERNAL],
    ),
]


LEVANT_ROWS = {'an-akkar': [{'id': 'sy-an-akkar-tartus-office',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': 'Archdiocese of Akkar, Tartus Office',
               'local': 'مطرانية طرطوس للروم الأرثوذكس - أبرشية عكار',
               'seat': 'Tartus',
               'sources': ['https://antiochpatriarchate.org/en/archdioces/akkar-and-dependencies/',
                           'https://www.antiochpatriarchate.org/images/pages/dalil-2025-final-6762a4777cc942024-12-18-12-31-19.pdf#page=238'],
               'kind': 'seat',
               'rank': 'Archdiocesan Office',
               'checked': '2026-12-16',
               'phones': ['+963432319635'],
               'contact_sources': ['https://antiochpatriarchate.org/en/archdioces/akkar-and-dependencies/',
                                   'https://www.antiochpatriarchate.org/images/pages/dalil-2025-final-6762a4777cc942024-12-18-12-31-19.pdf#page=238'],
               'contact_checked': '2026-12-16'},
              {'id': 'sy-an-akkar-marmarita-office',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': 'Archdiocese of Akkar, Marmarita Office',
               'local': 'مطرانية الوادي للروم الأرثوذكس - مرمريتا',
               'seat': 'Marmarita',
               'sources': ['https://antiochpatriarchate.org/en/archdioces/akkar-and-dependencies/',
                           'https://www.antiochpatriarchate.org/images/pages/dalil-2025-final-6762a4777cc942024-12-18-12-31-19.pdf#page=238'],
               'kind': 'seat',
               'rank': 'Archdiocesan Office',
               'checked': '2026-12-16',
               'address': ['Greek Orthodox Archdiocese',
                           'Saint John Square, Marmarita, Talkalakh, Homs, Syria'],
               'phones': ['+963317732184'],
               'contact_sources': ['https://antiochpatriarchate.org/en/archdioces/akkar-and-dependencies/',
                                   'https://www.antiochpatriarchate.org/images/pages/dalil-2025-final-6762a4777cc942024-12-18-12-31-19.pdf#page=238'],
               'contact_checked': '2026-12-16'},
              {'id': 'sy-an-akkar-safita-office',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': "Archdiocese of Akkar, Auxiliary Bishop's Office in Safita",
               'local': 'مطرانية الروم الأرثوذكس في صافيتا',
               'seat': 'Safita',
               'sources': ['https://antiochpatriarchate.org/en/archdioces/akkar-and-dependencies/',
                           'https://www.antiochpatriarchate.org/images/pages/dalil-2025-final-6762a4777cc942024-12-18-12-31-19.pdf#page=238'],
               'kind': 'seat',
               'rank': 'Archdiocesan Office',
               'checked': '2026-12-16',
               'phones': ['+963435530643', '+963435525803'],
               'emails': ['demetrios.charbak@yahoo.com'],
               'contact_sources': ['https://antiochpatriarchate.org/en/archdioces/akkar-and-dependencies/',
                                   'https://www.antiochpatriarchate.org/images/pages/dalil-2025-final-6762a4777cc942024-12-18-12-31-19.pdf#page=238'],
               'contact_checked': '2026-12-16'},
              {'id': 'sy-an-akkar-tartus-dormition',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': 'Cathedral of the Dormition of the Theotokos in Tartus',
               'local': 'كاتدرائية رقاد السيدة - طرطوس',
               'seat': 'Tartus',
               'sources': ['https://archzahle.com/%D8%B5%D9%84%D8%A7%D8%A9-%D8%A7%D9%84%D9%86%D9%91%D9%88%D9%85-%D8%A7%D9%84%D9%83%D8%A8%D8%B1%D9%89-%D9%88%D8%AD%D8%AF%D9%8A%D8%AB-%D8%B1%D9%88%D8%AD%D9%8A%D9%91-%D9%84%D8%B5%D8%A7%D8%AD%D8%A8-%D8%A7%D9%84%D8%B3%D9%91%D9%8A%D8%A7/',
                           'https://sana.sy/locals/2361241/',
                           'https://www.qenshrin.com/archives/qen/%D9%83%D9%86%D9%8A%D8%B3%D8%A9-%D8%B1%D9%82%D8%A7%D8%AF-%D8%A7%D9%84%D8%B3%D9%8A%D8%AF%D8%A9'],
               'kind': 'parish',
               'rank': 'Cathedral',
               'checked': '2026-12-16',
               'address': ['Kharab Masihiyin quarter, old city of Tartus, Syria']},
              {'id': 'sy-an-akkar-safita-archangel-michael',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': 'Church of the Archangel Michael at Safita Tower',
               'local': 'كنيسة مار مخائيل - برج صافيتا',
               'seat': 'Safita',
               'sources': ['https://antiochpatriarchate.org/en/archdioces/akkar-and-dependencies/',
                           'https://www.syriatrails.com/en/place/safita-tower-chastel-blanc-and-st-michael-church-sy-062693/',
                           'https://comptes-rendus.academie-sciences.fr/geoscience/item/10.1016/j.crte.2015.06.011.pdf#page=2'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16',
               'address': ['Ground floor, Safita Tower (Chastel Blanc)',
                           'Safita, Tartus Governorate, Syria']}],
 'an-homs': [{'id': 'sy-an-homs-forty-martyrs-cathedral',
              'parent': 'an-homs',
              'country': 'SY',
              'name': 'Cathedral of the Forty Martyrs in Homs',
              'local': 'كاتدرائية القديسين الأربعين شهيدًا - حمص',
              'seat': 'Homs',
              'sources': ['https://web.archive.org/web/20170906105231id_/http://antiochpatriarchate.org/ar/page/1665/',
                          'https://www.noursat.tv/news/news-100081',
                          'https://sana.sy/locals/2384309/'],
              'kind': 'parish',
              'rank': 'Cathedral',
              'checked': '2026-12-16',
              'address': ['Bustan al-Diwan, Homs, Syria']}],
 'an-lattakia': [{'id': 'sy-an-lattakia-archangel-michael',
                  'parent': 'an-lattakia',
                  'country': 'SY',
                  'name': 'Church of the Archangel Michael in Lattakia',
                  'local': 'كنيسة مار ميخائيل - اللاذقية',
                  'seat': 'Lattakia',
                  'sources': ['https://antiochpatriarchate.org/en/archdioces/lattakia-and-dependencies/',
                              'https://sana.sy/locals/2647093/',
                              'https://sana.sy/locals/2339450/'],
                  'kind': 'parish',
                  'rank': 'Church',
                  'checked': '2026-12-16'},
                 {'id': 'sy-an-lattakia-saya-dormition',
                  'parent': 'an-lattakia',
                  'country': 'SY',
                  'name': 'Church of the Dormition of the Theotokos in Saya',
                  'local': 'كنيسة رقاد السيدة - صايا',
                  'seat': 'Saya',
                  'sources': ['https://www.mecc.org/regionalar/2023/9/19/-2',
                              'https://antiochpatriarchate.org/en/archdioces/lattakia-and-dependencies/'],
                  'kind': 'parish',
                  'rank': 'Church',
                  'checked': '2026-12-16',
                  'address': ['Saya, Tartus Governorate, Syria']}]}

DAMASCUS_REVIEW = {'sy-an-saint-george-saydnaya-monastery': {'address': ['Saint George Patriarchal Monastery',
                                                       'Saydnaya, Rural Damascus, Syria'],
                                           'phones': ['+963115950646', '+963115955882'],
                                           'emails': ['sgssay@mail.sy'],
                                           'contact_sources': ['https://antiochpatriarchate.org/wp-content/uploads/2026/10/Dalil-2025.pdf#page=212'],
                                           'contact_checked': '2026-12-16'},
 'sy-an-saint-george-al-homeyra-monastery': {'phones': ['+963317730113', '+963317731101'],
                                             'emails': ['Saintgeorgesalhomeyra@gmail.com'],
                                             'contact_sources': ['https://antiochpatriarchate.org/wp-content/uploads/2026/10/Dalil-2025.pdf#page=211'],
                                             'contact_checked': '2026-12-16'},
 'sy-an-cherubim-saydnaya-monastery': {'address': ['Cherubim Patriarchal Monastery, Qalamoun '
                                                   'Mountains',
                                                   'Saydnaya, Rural Damascus, Syria'],
                                       'sources': ['https://www.antiochpatriarchate.org/ar/page/%D8%AF%D9%8A%D8%B1-%D8%A7%D9%84%D8%B4%D8%A7%D8%B1%D9%88%D8%A8%D9%8A%D9%85-%D8%B5%D9%8A%D8%AF%D9%86%D8%A7%D9%8A%D8%A7-%D8%A7%D9%84%D8%A8%D8%B7%D8%B1%D9%8A%D8%B1%D9%83%D9%8A/143/',
                                                   'https://antiochpatriarchate.org/wp-content/uploads/2026/10/Dalil-2025.pdf#page=212']}}
for _row in DIRECT_ANTIOCH_ROWS:
    _row.update(DAMASCUS_REVIEW.get(_row["id"], {}))
DIRECT_ANTIOCH_ROWS += ({'id': 'sy-an-jaramana-saint-paisios',
  'parent': 'antioch',
  'country': 'SY',
  'name': 'Church of Saint Paisios the Athonite in Jaramana',
  'local': 'كنيسة القديس بايسيوس الآثوسي - جرمانا',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Jaramana',
  'address': ['Jaramana, Rural Damascus, Syria'],
  'sources': ['https://antiochpatriarchate.org/en/patriarchate-news-en/his-beatitude-patriarch-john-x-at-great-compline-in-saint-paisios-the-athonite-church-jaramana/',
              'https://old.antiochpatriarchate.org/ar/page/%D9%82%D8%AF%D8%A7%D8%B3-%D8%A7%D9%84%D8%A3%D8%AD%D8%AF-%D9%83%D9%86%D9%8A%D8%B3%D8%A9-%D8%A7%D9%84%D9%82%D8%AF%D9%8A%D8%B3-%D8%A8%D8%A7%D9%8A%D8%B3%D9%8A%D9%88%D8%B3-%D8%A7%D9%84%D8%A2%D8%AB%D9%88%D8%B3%D9%8A/3037/'],
  'checked': '2026-12-16'},
 {'id': 'sy-an-tal-kawkab-saint-paul-vision-monastery',
  'parent': 'antioch',
  'country': 'SY',
  'name': 'Vision of Saint Paul the Apostle Patriarchal Monastery',
  'local': 'دير رؤيا القديس بولس الرسول - تل كوكب',
  'kind': 'monastery',
  'rank': 'Patriarchal Monastery',
  'seat': 'Tal Kawkab',
  'address': ['Tal Kawkab, Damascus-Quneitra Road', 'Qatana District, Rural Damascus, Syria'],
  'sources': ['https://antiochpatriarchate.org/wp-content/uploads/2026/10/Dalil-2025.pdf#page=212',
              'https://www.mecc.org/regionalar/2023/6/29/-',
              'https://comesyria.com/ar/amakin/dayr-al-ruya-kawkab'],
  'checked': '2026-12-16',
  'phones': ['+963116816496', '+963944294978'],
  'emails': ['archmatt.ziad@gmail.com'],
  'contact_sources': ['https://antiochpatriarchate.org/wp-content/uploads/2026/10/Dalil-2025.pdf#page=212'],
  'contact_checked': '2026-12-16'},
 {'id': 'sy-an-maaret-saydnaya-saint-christopher-monastery',
  'parent': 'antioch',
  'country': 'SY',
  'name': 'Saint Christopher Patriarchal Monastery',
  'local': 'دير القديس خريستوفورس البطريركي',
  'kind': 'monastery',
  'rank': 'Patriarchal Monastery',
  'seat': "Ma'aret Saydnaya",
  'address': ['Off Damascus-Saydnaya-Maalula Road', "Ma'aret Saydnaya, Rural Damascus, Syria"],
  'sources': ['https://antiochpatriarchate.org/wp-content/uploads/2026/10/Dalil-2025.pdf#page=218',
              'https://www.qenshrin.com/archives/qen/%D8%AF%D9%8A%D8%B1-%D8%A7%D9%84%D9%82%D8%AF%D9%8A%D8%B3-%D8%AE%D8%B1%D9%8A%D8%B3%D8%AA%D9%88%D9%81%D9%88%D8%B1%D8%B3',
              'https://alepposuryoye.org/bishopric-news-ar/%D8%B1%D8%B3%D8%A7%D9%84%D8%A9-%D8%A3%D8%AD%D8%AF-%D8%A3%D8%B7%D9%81%D8%A7%D9%84-%D9%85%D8%AE%D9%8A%D9%85-%D8%A7%D9%84%D8%B1%D8%AD%D9%84%D8%A9-%D9%85%D8%B9-%D8%B3%D9%84%D9%8A%D9%85/'],
  'checked': '2026-12-16',
  'phones': ['+963115950774'],
  'emails': [],
  'contact_sources': ['https://antiochpatriarchate.org/wp-content/uploads/2026/10/Dalil-2025.pdf#page=218'],
  'contact_checked': '2026-12-16'})

DAMASCUS_CONTACT_REVIEW = {'sy-an-damascus-saint-george-east-tijara': {'phones': ['+963112236324',
                                                        '+963944434368',
                                                        '+963944283075'],
                                             'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                                 'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/'],
                                             'contact_checked': '2026-12-16',
                                             'checked': '2026-12-16'},
 'sy-an-damascus-annunciation-barze': {'phones': ['+963933749152'],
                                       'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                           'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/',
                                                           'https://book-shadow.com/files/fhrst10/5.pdf#page=165'],
                                       'contact_checked': '2026-12-16',
                                       'checked': '2026-12-16'},
 'sy-an-damascus-archangel-michael-cornish-tijara': {'phones': ['+963114447126', '+963933319243'],
                                                     'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                                         'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/'],
                                                     'contact_checked': '2026-12-16',
                                                     'checked': '2026-12-16'},
 'sy-an-jaramana-saint-anthony-great': {'phones': ['+963115615002',
                                                   '+963988545189',
                                                   '+963933291939'],
                                        'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                            'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/'],
                                        'contact_checked': '2026-12-16',
                                        'checked': '2026-12-16'},
 'sy-an-damascus-saint-nicholas-mazze': {'phones': ['+963116663915', '+963944418248'],
                                         'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                             'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/'],
                                         'contact_checked': '2026-12-16',
                                         'checked': '2026-12-16'},
 'sy-an-damascus-saint-dimitri-salhiyeh': {'phones': ['+963113331617', '+963944275212'],
                                           'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                               'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/',
                                                               'https://old.antiochpatriarchate.org/ar/category/christian-education/112/'],
                                           'contact_checked': '2026-12-16',
                                           'checked': '2026-12-16'},
 'sy-an-damascus-saints-peter-paul-dummar': {'phones': ['+963113111553', '+963944747235'],
                                             'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                                 'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/'],
                                             'contact_checked': '2026-12-16',
                                             'checked': '2026-12-16'},
 'sy-an-jdeidet-artouz-saint-george': {'phones': ['+963116810848', '+963988001617'],
                                       'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                           'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/',
                                                           'https://alhurriyah.sy/%D8%AD%D9%85%D9%84%D8%A9-%D8%A7%D9%84%D8%AA%D8%A8%D8%B1%D8%B9/'],
                                       'contact_checked': '2026-12-16',
                                       'checked': '2026-12-16'},
 'sy-an-sahnaya-saint-elias': {'phones': ['+963116710679', '+963933212870'],
                               'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                   'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/'],
                               'contact_checked': '2026-12-16',
                               'checked': '2026-12-16'},
 'sy-an-saydnaya-nativity-our-lady': {'phones': ['+963933520065'],
                                      'contact_sources': ['https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/',
                                                          'https://triceratops-shallot-gxjw.squarespace.com/regionalar/2025/9/12/ni9z4ufgksiqau22f3inxrruki4xeo'],
                                      'contact_checked': '2026-12-16',
                                      'checked': '2026-12-16'},
 'sy-an-maaret-saydnaya-saint-elias': {'phones': ['+963115953312', '+963933418884'],
                                       'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                           'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/'],
                                       'contact_checked': '2026-12-16',
                                       'checked': '2026-12-16'},
 'sy-an-maarouneh-saint-elias': {'phones': ['+963115907731', '+963933996605'],
                                 'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                     'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/'],
                                 'contact_checked': '2026-12-16',
                                 'checked': '2026-12-16'},
 'sy-an-maalula-saint-elias': {'phones': ['+963932962995'],
                               'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                   'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/'],
                               'contact_checked': '2026-12-16',
                               'checked': '2026-12-16'},
 'sy-an-daraya-saint-thecla': {'phones': ['+963933244368'],
                               'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                   'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/',
                                                   'https://old.antiochpatriarchate.org/ar/category/christian-education/112/'],
                               'contact_checked': '2026-12-16',
                               'checked': '2026-12-16'},
 'sy-an-harasta-saint-elias': {'phones': ['+963932393693'],
                               'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                   'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/',
                                                   'https://old.antiochpatriarchate.org/ar/category/christian-education/112/'],
                               'contact_checked': '2026-12-16',
                               'checked': '2026-12-16'},
 'sy-an-erbin-saint-george': {'phones': ['+963933494640'],
                              'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                  'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/',
                                                  'https://mospat.ru/ar/news/89978/'],
                              'contact_checked': '2026-12-16',
                              'checked': '2026-12-16'},
 'sy-an-adra-annunciation': {'phones': ['+963932393693'],
                             'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                 'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/',
                                                 'https://old.antiochpatriarchate.org/ar/category/christian-education/112/'],
                             'contact_checked': '2026-12-16',
                             'checked': '2026-12-16'},
 'sy-an-saint-george-saydnaya-monastery': {'phones': ['+963115950646',
                                                      '+963115955882',
                                                      '+963933272805'],
                                           'contact_sources': ['https://antiochpatriarchate.org/wp-content/uploads/2026/10/Dalil-2025.pdf#page=212',
                                                               'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/',
                                                               'https://takkadum.org/archives/1278'],
                                           'contact_checked': '2026-12-16',
                                           'checked': '2026-12-16'},
 'sy-an-cherubim-saydnaya-monastery': {'phones': ['+963115953377', '+963933272805'],
                                       'contact_sources': ['https://antiochpatriarchate.org/wp-content/uploads/2026/10/Dalil-2025.pdf#page=212',
                                                           'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/',
                                                           'https://takkadum.org/archives/1278'],
                                       'contact_checked': '2026-12-16',
                                       'checked': '2026-12-16'},
 'sy-an-damascus-saint-elias-tabale': {'name': 'Church of Saint Elias in Tabale and Dweilaa',
                                       'local': 'كنيسة مار إلياس الحي - الطبالة والدويلعة',
                                       'address': ["Quss ibn Sa'idah Street, Tabale at the "
                                                   'entrance to Dweilaa',
                                                   'Damascus, Syria'],
                                       'sources': ['https://www.qenshrin.com/archives/qen/%D9%83%D9%86%D9%8A%D8%B3%D8%A9-%D9%85%D8%A7%D8%B1-%D8%A5%D9%84%D9%8A%D8%A7%D8%B3-%D8%A7%D9%84%D8%AD%D9%8A',
                                                   'https://shofey.com/directory/%D9%83%D9%86%D9%8A%D8%B3%D8%A9-%D9%85%D8%A7%D8%B1-%D8%A5%D9%84%D9%8A%D8%A7%D8%B3-%D8%AF%D9%88%D9%8A%D9%84%D8%B9%D8%A9/',
                                                   'https://www.christian-dogma.com/2307015'],
                                       'phones': ['+963114728868', '+963966357665'],
                                       'contact_sources': ['https://mail.antiochpatriarchate.org/ar/category/%D9%83%D9%86%D8%A7%D8%A6%D8%B3-%D8%AF%D9%85%D8%B4%D9%82-%D9%88%D8%B1%D9%8A%D9%81%D9%87%D8%A7/105/',
                                                           'https://old.antiochpatriarchate.org/ar/category/priests-of-damascus-and-rural-damascus/106/',
                                                           'https://stj-sy.org/ar/%D8%AD%D9%85%D9%84%D8%AA%D9%8F-%D8%A8%D9%82%D8%A7%D9%8A%D8%A7-%D9%88%D8%A7%D9%84%D8%AF%D8%AA%D9%8A-%D9%88%D8%A3%D8%B4%D9%84%D8%A7%D8%A4%D9%87%D8%A7-%D9%85%D8%AA%D9%86%D8%A7%D8%AB%D8%B1%D8%A9-%D8%B9/'],
                                       'contact_checked': '2026-12-16',
                                       'checked': '2026-12-16'}}
# The official roster covered one church from two adjacent neighborhoods.
DIRECT_ANTIOCH_ROWS = tuple(
    dict(row, **DAMASCUS_CONTACT_REVIEW.get(row["id"], {}))
    for row in DIRECT_ANTIOCH_ROWS
    if row["id"] != "sy-an-dweilaa-saint-elias"
) + ({'id': 'sy-an-qara-saints-sergius-bacchus',
  'parent': 'antioch',
  'country': 'SY',
  'name': 'Church of Saints Sergius and Bacchus in Qara',
  'local': 'كنيسة القديسين سركيس وباخوس للروم الأرثوذكس - قارة',
  'seat': 'Qara',
  'kind': 'parish',
  'rank': 'Church',
  'checked': '2026-12-16',
  'address': ['Qara, Qalamoun, Rural Damascus, Syria'],
  'sources': ['https://antiochpatriarchate.org/patriark-news/%D8%A7%D9%84%D8%A8%D8%B7%D8%B1%D9%8A%D8%B1%D9%83-%D9%8A%D9%88%D8%AD%D9%86%D8%A7-%D8%A7%D9%84%D8%B9%D8%A7%D8%B4%D8%B1-%D9%8A%D8%AA%D9%81%D9%82%D8%AF-%D9%83%D9%86%D9%8A%D8%B3%D8%A9-%D8%A7%D9%84%D9%82/',
              'https://antiochia.de/ar/gemeinden/sy-qara-church-of-saints-sergius-and-bacchus/',
              'https://comesyria.com/ar/amakin/qara-al-qalamoun']},)

WESTERN_ROWS = {'an-lattakia': [{'id': 'sy-an-lattakia-saint-george-cathedral',
                  'parent': 'an-lattakia',
                  'country': 'SY',
                  'name': 'Cathedral of Saint George in Lattakia',
                  'local': 'كاتدرائية القديس جاورجيوس - اللاذقية',
                  'seat': 'Lattakia',
                  'sources': ['https://web.archive.org/web/20260208043420id_/https://antiochpatriarchate.org/nashrat/AlNashra/202403/',
                              'https://web.archive.org/web/20260120182926id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=4666',
                              'https://lattakia.net/blog/christmas-new-year-latakia'],
                  'kind': 'parish',
                  'rank': 'Cathedral',
                  'checked': '2026-12-16'},
                 {'id': 'sy-an-lattakia-saint-nicholas',
                  'parent': 'an-lattakia',
                  'country': 'SY',
                  'name': 'Church of Saint Nicholas in Lattakia',
                  'local': 'كنيسة القديس نيقولاوس - اللاذقية',
                  'seat': 'Lattakia',
                  'sources': ['https://web.archive.org/web/20250410075840id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=4671',
                              'https://sana.sy/video/2364198/',
                              'https://lattakia.net/blog/christmas-new-year-latakia'],
                  'kind': 'parish',
                  'rank': 'Church',
                  'checked': '2026-12-16',
                  'address': ['Adnan al-Malki Street, Al-Ouwaini', 'Lattakia, Syria']},
                 {'id': 'sy-an-balamana-our-lady-monastery',
                  'parent': 'an-lattakia',
                  'country': 'SY',
                  'name': 'Monastery of Our Lady of Balamana',
                  'local': 'دير سيدة بلمانا',
                  'seat': 'Balamana',
                  'sources': ['https://antiochpatriarchate.org/en/archdioces/lattakia-and-dependencies/',
                              'https://www.alnour1942.org/index.php/issues/2020-2025/2021/2021-1/287-12',
                              'https://www.qenshrin.com/archives/qen/%D8%AF%D9%8A%D8%B1-%D8%A7%D9%84%D8%B3%D9%8A%D8%AF%D8%A9-%D8%A8%D9%84%D9%85%D8%A7%D9%86%D8%A7'],
                  'kind': 'monastery',
                  'rank': 'Monastery',
                  'checked': '2026-12-16',
                  'address': ['Balamana, Baniyas District', 'Tartus, Syria']},
                 {'id': 'sy-an-ghassaniya-saint-george',
                  'parent': 'an-lattakia',
                  'country': 'SY',
                  'name': 'Church of Saint George in Ghassaniya',
                  'local': 'كنيسة القديس جاورجيوس - الغسانية',
                  'seat': 'Ghassaniya',
                  'sources': ['https://web.archive.org/web/20260120182926id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=4666',
                              'https://www.youtube.com/watch?v=7pfM_PVYJvA',
                              'https://syriacpress.com/ar/2026/07/11/%D8%A8%D8%B9%D8%AF-%D8%A5%D8%B9%D8%A7%D8%AF%D8%A9-%D8%AA%D8%B1%D9%85%D9%8A%D9%85-%D8%B5%D8%A7%D9%84%D8%A9-%D9%83%D9%86%D9%8A%D8%B3%D8%AA%D9%87%D8%A7-%D8%A5%D9%82%D8%A7%D9%85%D8%A9-%D8%A3%D9%88%D9%84/'],
                  'kind': 'parish',
                  'rank': 'Church',
                  'checked': '2026-12-16',
                  'address': ['Al-Ghassaniya, Jisr al-Shughur District', 'Idlib, Syria']}],
 'an-homs': [{'id': 'sy-an-homs-saint-elian',
              'parent': 'an-homs',
              'country': 'SY',
              'name': 'Church of Saint Elian of Homs',
              'local': 'كنيسة القديس إليان الحمصي - حمص',
              'seat': 'Homs',
              'sources': ['https://web.archive.org/web/20240120052923id_/https://www.antiochpatriarchate.org/ar/page/975/',
                          'https://sana.sy/en/tour-syria/2322962/',
                          'https://comesyria.com/ar/amakin/kanisat-mar-elian'],
              'kind': 'parish',
              'rank': 'Church',
              'checked': '2026-12-16',
              'address': ['Tarafa bin al-Abd Street, near Bab Tadmur', 'Old Homs, Syria']},
             {'id': 'sy-an-homs-hamidiyah-saint-george',
              'parent': 'an-homs',
              'country': 'SY',
              'name': 'Church of Saint George in Al-Hamidiyah',
              'local': 'كنيسة القديس جاورجيوس للروم الأرثوذكس - الحميدية، حمص',
              'seat': 'Homs',
              'address': ['Al-Hamidiyah, Old Homs', 'Homs, Syria'],
              'sources': ['https://web.archive.org/web/20250418170651id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2868',
                          'https://sana.sy/locals/2343339/',
                          'https://www.facebook.com/St.George.Homs/'],
              'kind': 'parish',
              'rank': 'Church',
              'checked': '2026-12-16',
              'site': 'https://www.facebook.com/St.George.Homs/'},
             {'id': 'sy-an-homs-mahatta-annunciation',
              'parent': 'an-homs',
              'country': 'SY',
              'name': 'Church of the Annunciation in Al-Mahatta',
              'local': 'كنيسة سيدة البشارة للروم الأرثوذكس - حي المحطة، حمص',
              'seat': 'Homs',
              'address': ['Al-Mahatta, beside Al-Ghassaniyah Elementary School', 'Homs, Syria'],
              'sources': ['https://web.archive.org/web/20250418170651id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2868',
                          'https://sana.sy/governorates/homs/2352392/',
                          'https://josephzeitoun.com/%D9%85%D8%B7%D8%B1%D8%A7%D9%86-%D8%AD%D9%85%D8%B5-%D8%A7%D9%84%D9%83%D8%B3%D9%86%D8%AF%D8%B1%D9%88%D8%B3-%D8%AC%D8%AD%D8%A7-%D9%85%D8%AA%D8%B1%D9%88%D8%A8%D9%88%D9%84%D9%8A%D8%AA-%D8%A7%D8%A8/'],
              'kind': 'parish',
              'rank': 'Church',
              'checked': '2026-12-16'},
             {'id': 'sy-an-homs-bab-al-sibaa-saint-anthony',
              'parent': 'an-homs',
              'country': 'SY',
              'name': 'Church of Saint Anthony the Great in Bab Al-Sibaa',
              'local': 'كنيسة القديس أنطونيوس الكبير للروم الأرثوذكس - باب السباع، حمص',
              'seat': 'Homs',
              'address': ['Bab Al-Sibaa', 'Homs, Syria'],
              'sources': ['https://web.archive.org/web/20250418170651id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2868',
                          'https://www.albawabhnews.com/5183242',
                          'https://www.orthodoxianewsagency.gr/foreignnews/%D8%B9%D9%8A%D8%AF-%D8%A7%D9%84%D9%82%D8%AF%D9%8A%D8%B3-%D8%A3%D9%86%D8%B7%D9%88%D9%86%D9%8A%D9%88%D8%B3-%D8%A7%D9%84%D9%83%D8%A8%D9%8A%D8%B1-%D9%81%D9%8A-%D8%A3%D8%A8%D8%B1%D8%B4%D9%8A%D8%A9-%D8%AD/'],
              'kind': 'parish',
              'rank': 'Church',
              'checked': '2026-12-16'},
             {'id': 'sy-an-qattinah-saint-john-baptist',
              'parent': 'an-homs',
              'country': 'SY',
              'name': 'Church of Saint John the Baptist in Qattinah',
              'local': 'كنيسة النبي يوحنا المعمدان للروم الأرثوذكس - قطينة',
              'seat': 'Qattinah',
              'address': ['Qattinah, Homs, Syria'],
              'sources': ['https://web.archive.org/web/20250418170651id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2868',
                          'https://sana.sy/governorates/2448495/',
                          'https://www.facebook.com/St.John.Qattinah/'],
              'kind': 'parish',
              'rank': 'Church',
              'checked': '2026-12-16',
              'site': 'https://www.facebook.com/St.John.Qattinah/'},
             {'id': 'sy-an-al-mushrifa-saint-george',
              'parent': 'an-homs',
              'country': 'SY',
              'name': 'Church of Saint George in Al-Mushrifa',
              'local': 'كنيسة القديس جاورجيوس للروم الأرثوذكس - المشرفة',
              'seat': 'Al-Mushrifa',
              'address': ['RVQ3+P9F', 'Al-Mushrifa, Homs, Syria'],
              'sources': ['https://www.homsmd.sy/news/idhaah-shjrh-almylad-fy-knysh-alqdys-jawrjyws-bbldh-almshrfh',
                          'https://shofey.com/directory/%D9%83%D9%86%D9%8A%D8%B3%D8%A9-%D8%A7%D9%84%D9%82%D8%AF%D9%8A%D8%B3-%D8%AC%D8%A7%D9%88%D8%B1%D8%AC%D9%8A%D9%88%D8%B3-%D9%84%D9%84%D8%B1%D9%88%D9%85-%D8%A7%D9%84%D8%A3%D8%B1%D8%AB%D9%88%D8%B0%D9%83%D8%B3-4/',
                          'https://www.facebook.com/st.Georg.Moshrefa/'],
              'kind': 'parish',
              'rank': 'Church',
              'checked': '2026-12-16',
              'site': 'https://www.facebook.com/st.Georg.Moshrefa/'},
             {'id': 'sy-an-al-jabriyah-saint-george',
              'parent': 'an-homs',
              'country': 'SY',
              'name': 'Church of Saint George in Al-Jabriyah',
              'local': 'كنيسة القديس جاورجيوس - رعية الجابرية',
              'seat': 'Al-Jabriyah',
              'address': ['Al-Jabriyah, Homs, Syria'],
              'sources': ['https://web.archive.org/web/20250418170651id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2868',
                          'https://www.facebook.com/georgesjabriya/',
                          'https://www.orthodoxianewsagency.gr/foreignnews/%D8%B9%D9%8A%D8%AF-%D8%A7%D9%84%D9%82%D8%AF%D9%8A%D8%B3-%D8%A3%D9%86%D8%B7%D9%88%D9%86%D9%8A%D9%88%D8%B3-%D8%A7%D9%84%D9%83%D8%A8%D9%8A%D8%B1-%D9%81%D9%8A-%D8%A3%D8%A8%D8%B1%D8%B4%D9%8A%D8%A9-%D8%AD/'],
              'kind': 'parish',
              'rank': 'Church',
              'checked': '2026-12-16',
              'site': 'https://www.facebook.com/georgesjabriya/'},
             {'id': 'sy-an-homs-armen-mother-of-light',
              'parent': 'an-homs',
              'country': 'SY',
              'name': 'Church of Our Lady, Mother of Light in Hayy Al-Armen',
              'local': 'كنيسة السيدة أم النور للروم الأرثوذكس - حي الأرمن، حمص',
              'seat': 'Homs',
              'address': ['Hayy Al-Armen', 'Homs, Syria'],
              'sources': ['https://web.archive.org/web/20250418170651id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2868',
                          'https://www.facebook.com/OrthodoxArchdioceseHoms/photos/pcb.4741610015903558/4741608029237090',
                          'https://icrights.org/static/videos/ali%20b/july/21-7-2025.pdf#page=15'],
              'kind': 'parish',
              'rank': 'Church',
              'checked': '2026-12-16'},
             {'id': 'sy-an-homs-al-waer-saints-peter-paul',
              'parent': 'an-homs',
              'country': 'SY',
              'name': 'Church of Saints Peter and Paul in Al-Waer',
              'local': 'كنيسة القديسين بطرس وبولس للروم الأرثوذكس - الوعر، حمص',
              'seat': 'Homs',
              'address': ['Al-Waer', 'Homs, Syria'],
              'sources': ['https://web.archive.org/web/20250418170651id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2868',
                          'https://mjoa.org/category/%D8%A7%D9%84%D9%85%D8%B1%D8%A7%D9%83%D8%B2-%D8%A7%D9%84%D8%AD%D8%B1%D9%83%D9%8A%D9%91%D8%A9/%D9%85%D8%B1%D9%83%D8%B2-%D8%AD%D9%85%D8%B5-%D9%85%D9%83%D8%AA%D8%A8-%D8%A7%D9%84%D8%AA%D8%B9%D9%84%D9%8A%D9%85-%D8%A7%D9%84%D8%AF%D9%8A%D9%86%D9%8A/%D8%A3%D8%AE%D8%A8%D8%A7%D8%B1-4/page/2/',
                          'https://nabdsyria.tv/1450-.html'],
              'kind': 'parish',
              'rank': 'Church',
              'checked': '2026-12-16'},
             {'id': 'sy-an-fairouzah-saint-silvanus',
              'parent': 'an-homs',
              'country': 'SY',
              'name': 'Church of Saint Silvanus of Emesa in Fairouzah',
              'local': 'كنيسة القديس سلوان الحمصي للروم الأرثوذكس - فيروزة',
              'seat': 'Fairouzah',
              'address': ['Cemetery', 'Fairouzah, Homs, Syria'],
              'sources': ['https://web.archive.org/web/20250418170651id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2868',
                          'https://www.facebook.com/OrthodoxArchdioceseHoms/photos/pcb.5093947820669774/5093946307336592',
                          'https://www.unionbetweenchristians.com/2022/05/2022_27.html'],
              'kind': 'parish',
              'rank': 'Church',
              'checked': '2026-12-16'}],
 'an-hama': [{'id': 'sy-an-hama-saint-george-cathedral',
              'parent': 'an-hama',
              'country': 'SY',
              'name': 'Cathedral of Saint George in Hama',
              'local': 'كاتدرائية القديس جاورجيوس - حماة',
              'seat': 'Hama',
              'sources': ['https://antiochpatriarchate.org/en/archdioces/hama-and-dependencies/',
                          'https://comesyria.com/ar/amakin/katedraiyat-mar-jirjis-hamah',
                          'https://youth.opendoorsuk.org/new/syria-children-unharmed-after-bomb-attack-on-church/'],
              'kind': 'parish',
              'rank': 'Cathedral',
              'checked': '2026-12-16',
              'address': ['Off Hawl al-Qalaa Road, southwest of Citadel Hill', 'Hama, Syria']},
             {'id': 'sy-an-mhardeh-saint-george-cathedral',
              'parent': 'an-hama',
              'country': 'SY',
              'name': 'Cathedral of Saint George in Mhardeh',
              'local': 'كاتدرائية القديس جاورجيوس - محردة',
              'seat': 'Mhardeh',
              'sources': ['https://antiochpatriarchate.org/en/archdioces/hama-and-dependencies/',
                          'https://syriacpress.com/ar/2026/02/02/%D8%A8%D9%84%D8%AF%D8%A9-%D9%85%D8%AD%D8%B1%D8%AF%D8%A9-%D8%A7%D9%84%D9%85%D8%B3%D9%8A%D8%AD%D9%8A%D8%A9-%D8%AA%D9%88%D8%AF%D8%B9-%D8%A7%D8%A8%D9%86%D9%87%D8%A7-%D8%A7%D9%84%D9%85%D8%BA/',
                          'https://www.unionbetweenchristians.com/2022/05/2022_39.html'],
              'kind': 'parish',
              'rank': 'Cathedral',
              'checked': '2026-12-16'},
             {'id': 'sy-an-suqaylabiyah-saints-peter-paul-cathedral',
              'parent': 'an-hama',
              'country': 'SY',
              'name': 'Cathedral of Saints Peter and Paul in Al-Suqaylabiyah',
              'local': 'كاتدرائية القديسين بطرس وبولس - السقيلبية',
              'seat': 'Al-Suqaylabiyah',
              'sources': ['https://web.archive.org/web/20260514191122id_/https://antiochpatriarchate.org/ar/page/2565/',
                          'https://www.acimena.com/news/6893/alskylbyw-alromyw-fy-sorya-hrwy-dynyw-yshobha-astkrar-hshw',
                          'https://www.welattv.com/en/node/25708'],
              'kind': 'parish',
              'rank': 'Cathedral',
              'checked': '2026-12-16',
              'address': ['Al-Sultaniyah district', 'Al-Suqaylabiyah, Hama, Syria']},
             {'id': 'sy-an-hama-mhardeh-dormition',
              'parent': 'an-hama',
              'country': 'SY',
              'name': 'Church of the Dormition of the Theotokos in Mhardeh',
              'local': 'كنيسة رقاد السيدة العذراء - محردة',
              'seat': 'Mhardeh',
              'sources': ['https://web.archive.org/web/20250418171659id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2877',
                          'https://www.facebook.com/profile.php?id=100068932164214',
                          'https://www.youtube.com/watch?v=N74hpcbxx08'],
              'kind': 'parish',
              'rank': 'Church',
              'checked': '2026-12-16',
              'address': ['Harat al-Salli', 'Mhardeh, Hama, Syria'],
              'site': 'https://www.facebook.com/profile.php?id=100068932164214'},
             {'id': 'sy-an-hama-mhardeh-saint-george-monastery',
              'parent': 'an-hama',
              'country': 'SY',
              'name': 'Monastery of Saint George in Mhardeh',
              'local': 'دير القديس جاورجيوس - محردة',
              'seat': 'Mhardeh',
              'sources': ['https://www.mecc.org/meccnewsar/2021/10/27/-1',
                          'https://syriahomenews.com/%D9%88%D8%B2%D9%8A%D8%B1-%D8%A7%D9%84%D8%B3%D9%8A%D8%A7%D8%AD%D8%A9-%D9%8A%D9%81%D8%AA%D8%AA%D8%AD-%D9%85%D9%86%D8%B4%D8%A2%D8%AA-%D8%B3%D9%8A%D8%A7%D8%AD%D9%8A%D8%A9-%D9%81%D9%8A-%D8%AD%D9%85%D8%A7/',
                          'https://syrian.zone/governorates/hama'],
              'kind': 'monastery',
              'rank': 'Monastery',
              'checked': '2026-12-16'},
             {'id': 'sy-an-hama-kafr-buhum-saint-george-monastery',
              'parent': 'an-hama',
              'country': 'SY',
              'name': 'Monastery of Saint George in Kafr Buhum',
              'local': 'دير القديس جاورجيوس - كفربهم',
              'seat': 'Kafr Buhum',
              'sources': ['https://mareliascathedral.wordpress.com/st-georges-kfarbou/',
                          'https://www.facebook.com/St.Georges.Kfarbou/',
                          'https://comesyria.com/ar/masarat/min-hamah-ila-taybat-al-imam-wa-mhardah-wa-kafr-bahm'],
              'kind': 'monastery',
              'rank': 'Monastery',
              'checked': '2026-12-16',
              'site': 'https://www.facebook.com/St.Georges.Kfarbou/'},
             {'id': 'sy-an-hama-kafr-buhum-prophet-elias-cathedral',
              'parent': 'an-hama',
              'country': 'SY',
              'name': 'Cathedral of Prophet Elias in Kafr Buhum',
              'local': 'كاتدرائية النبي إيليا الغيور - كفربهم',
              'seat': 'Kafr Buhum',
              'sources': ['https://mareliascathedral.wordpress.com/about/',
                          'https://web.archive.org/web/20250418171659id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2877',
                          'https://shofey.com/daleel/%D9%83%D9%86%D9%8A%D8%B3%D8%A9/%D8%AD%D9%85%D8%A7%D8%A9/'],
              'kind': 'parish',
              'rank': 'Cathedral',
              'checked': '2026-12-16',
              'site': 'https://mareliascathedral.wordpress.com/about/'},
             {'id': 'sy-an-hama-al-suqaylabiyah-saint-george',
              'parent': 'an-hama',
              'country': 'SY',
              'name': 'Church of Saint George in Al-Suqaylabiyah',
              'local': 'كنيسة القديس جاورجيوس - السقيلبية',
              'seat': 'Al-Suqaylabiyah',
              'sources': ['https://web.archive.org/web/20250418171659id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2877',
                          'https://syrianarchive.org/ar/investigations/days-after-the-fall-of-assads-government-vandalism-destruction-and-closure-of-the-hagia-sophia-church-in-the-city-of-al-suqaylabiyah/',
                          'https://alikhbariah.com/%D8%A7%D9%84%D8%B7%D9%88%D8%A7%D8%A6%D9%81-%D8%A7%D9%84%D9%85%D8%B3%D9%8A%D8%AD%D9%8A%D8%A9-%D8%AA%D8%AD%D8%AA%D9%81%D9%84-%D8%A8%D8%B9%D9%8A%D8%AF-%D8%A7%D9%84%D9%81%D8%B5%D8%AD-%D8%A7%D9%84%D8%BA/'],
              'kind': 'parish',
              'rank': 'Church',
              'checked': '2026-12-16'},
             {'id': 'sy-an-hama-al-bayda-saint-george',
              'parent': 'an-hama',
              'country': 'SY',
              'name': 'Church of Saint George in Al-Bayda',
              'local': 'كنيسة القديس جاورجيوس - البيضا',
              'seat': 'Al-Bayda',
              'sources': ['https://web.archive.org/web/20250418171659id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2877',
                          'https://www.mecc.org/regionalar/2022/5/9/-3',
                          'https://syriahomenews.com/%D9%88%D8%B2%D9%8A%D8%B1-%D8%A7%D9%84%D8%B3%D9%8A%D8%A7%D8%AD%D8%A9-%D9%8A%D9%81%D8%AA%D8%AA%D8%AD-%D9%85%D9%86%D8%B4%D8%A2%D8%AA-%D8%B3%D9%8A%D8%A7%D8%AD%D9%8A%D8%A9-%D9%81%D9%8A-%D8%AD%D9%85%D8%A7/'],
              'kind': 'parish',
              'rank': 'Church',
              'checked': '2026-12-16',
              'address': ['Al-Bayda, Masyaf District', 'Hama, Syria']},
             {'id': 'sy-an-hama-barshin-our-lady-al-ghab-monastery',
              'parent': 'an-hama',
              'country': 'SY',
              'name': 'Monastery of Our Lady of Al-Ghab in Barshin',
              'local': 'دير سيدة الغاب - برشين',
              'seat': 'Barshin',
              'sources': ['https://web.archive.org/web/20250418171659id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2877',
                          'https://www.mecc.org/regionalar/2022/5/9/-3',
                          'https://t.me/s/homssuryoye'],
              'kind': 'monastery',
              'rank': 'Monastery',
              'checked': '2026-12-16'}],
 'an-aleppo': [{'id': 'sy-an-aleppo-prophet-elias-cathedral',
                'parent': 'an-aleppo',
                'country': 'SY',
                'name': 'Cathedral of the Prophet Elias in Aleppo',
                'local': 'كاتدرائية النبي إيليا - حلب',
                'seat': 'Aleppo',
                'sources': ['https://web.archive.org/web/20230207043610id_/https://antiochpatriarchate.org/en/page/his-beatitude-patriarch-john-x-presided-over-the-divine-liturgy-at-the-cathedral-of-elijah-the-prophet-on-the-occasion-of-the-enthronement-of-metropolitan-ephraim-maalouli/2525/',
                            'https://www.mecc.org/regionalar/fxyk7nhlrdw8rl3dcdhhwh4el4cnh6',
                            'https://comesyria.com/ar/amakin/katedraiyat-al-nabi-ilyas-halab'],
                'kind': 'parish',
                'rank': 'Cathedral',
                'checked': '2026-12-16',
                'address': ['Patriarch Elias IV Street, al-Suryan district', 'Aleppo, Syria']},
               {'id': 'sy-an-aleppo-jdeideh-dormition',
                'parent': 'an-aleppo',
                'country': 'SY',
                'name': 'Church of the Dormition of the Theotokos in Al-Jdeideh',
                'local': 'كنيسة رقاد السيدة العذراء - الجديدة، حلب',
                'seat': 'Aleppo',
                'sources': ['https://antiochpatriarchate.org/en/archdioces/aleppo-and-dependencies/',
                            'https://www.youtube.com/watch?v=PI0J9jeQnyg',
                            'https://comesyria.com/ar/amakin/kanisat-ruqad-as-sayyida-halab'],
                'kind': 'parish',
                'rank': 'Church',
                'checked': '2026-12-16',
                'address': ['Churches Courtyard, Al-Jdeideh, Old Aleppo', 'Aleppo, Syria']}],
 'an-bosra': [{'id': 'sy-an-bosra-sweida-saint-george-cathedral',
               'parent': 'an-bosra',
               'country': 'SY',
               'name': 'Cathedral of Saint George in Sweida',
               'local': 'كاتدرائية القديس جاورجيوس - السويداء',
               'seat': 'Sweida',
               'sources': ['https://antiochpatriarchate.org/en/archdioces/bosra-hauran-and-jabal-al-arab/',
                           'https://sana.sy/en/syria/360795/',
                           'https://comesyria.com/ar/amakin/kanisat-mar-jirjis-as-suwayda'],
               'kind': 'parish',
               'rank': 'Cathedral',
               'checked': '2026-12-16',
               'address': ['Kanawat Street', 'Sweida, Syria']},
              {'id': 'sy-an-bosra-daraa-annunciation',
               'parent': 'an-bosra',
               'country': 'SY',
               'name': 'Church of the Annunciation of the Theotokos in Daraa',
               'local': 'كنيسة سيدة البشارة - درعا',
               'seat': 'Daraa',
               'sources': ['https://www.mecc.org/mecc/nt8sr3z6e8szmx2fxbw229jw47yneh-8cft6',
                           'https://sana.sy/photos/2665062/',
                           'https://help.unhcr.org/syria/ar/contact-us/contact-for-syrians/'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16',
               'address': ['Shamal al-Khatt district', 'Daraa, Syria']},
              {'id': 'sy-an-bosra-ara-prophet-elias',
               'parent': 'an-bosra',
               'country': 'SY',
               'name': 'Church of Prophet Elias in Ara',
               'local': 'كنيسة النبي إيليا - عرى',
               'seat': 'Ara',
               'sources': ['https://www.facebook.com/OrthodoxHauran/',
                           'https://www.findglocal.com/SY/Al-Sweida/453908631617431/%D8%A3%D8%A8%D8%B1%D8%B4%D9%8A%D8%A9-%D8%A8%D8%B5%D8%B1%D9%89-%D8%AD%D9%88%D8%B1%D8%A7%D9%86-%D9%88%D8%AC%D8%A8%D9%84-%D8%A7%D9%84%D8%B9%D8%B1%D8%A8-%D9%88%D8%A7%D9%84%D8%AC%D9%88%D9%84%D8%A7%D9%86-%D9%84%D9%84%D8%B1%D9%88%D9%85-%D8%A7%D9%84%D8%A3%D8%B1%D8%AB%D9%88%D8%B0%D9%83%D8%B3',
                           'https://archzahle.com/homilies/videos/'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16',
               'address': ['Ara, Sweida, Syria']},
              {'id': 'sy-an-bosra-izra-saint-george',
               'parent': 'an-bosra',
               'country': 'SY',
               'name': 'Church of Saint George in Izra',
               'local': 'كنيسة القديس جاورجيوس - إزرع',
               'seat': 'Izra',
               'sources': ['https://antiochpatriarchate.org/en/archdioces/bosra-hauran-and-jabal-al-arab/',
                           'https://sana.sy/governorates/daraa/2466897/',
                           'https://comesyria.com/en/places/saint-george-church-izra'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16',
               'address': ['Christian Quarter', 'Izra, Daraa, Syria']}],
 'an-akkar': [{'id': 'sy-an-akkar-hawash-prophet-elias',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': 'Church of Prophet Elias in Al-Hawash',
               'local': 'كنيسة النبي إيليا للروم الأرثوذكس - الحواش',
               'seat': 'Al-Hawash',
               'address': ['Al-Hawash, Wadi Al-Nasara', 'Homs, Syria'],
               'sources': ['https://web.archive.org/web/20260717205718id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2840',
                           'https://mjoa.org/2022/07/13/%D8%B2%D9%8A%D8%A7%D8%B1%D8%A9-%D8%A3%D8%B9%D8%B6%D8%A7%D8%A1-%D8%A7%D9%84%D8%A3%D9%85%D8%A7%D9%86%D8%A9-%D8%A7%D9%84%D8%B9%D8%A7%D9%85%D9%91%D8%A9-%D9%84%D9%83%D9%86%D9%8A%D8%B3%D8%A9-%D9%85%D8%A7/',
                           'https://syriacpress.com/ar/2025/01/30/%D8%AD%D8%B2%D8%A8-%D8%A7%D9%84%D8%A7%D8%AA%D8%AD%D8%A7%D8%AF-%D8%A7%D9%84%D8%B3%D8%B1%D9%8A%D8%A7%D9%86%D9%8A-%D9%8A%D9%82%D9%88%D9%85-%D8%A8%D8%B2%D9%8A%D8%A7%D8%B1%D8%A9-%D9%84%D8%AE%D9%88%D8%B1/'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'},
              {'id': 'sy-an-akkar-nasirah-our-lady-valley',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': 'Church of Our Lady of the Valley',
               'local': 'كنيسة سيدة الوادي للروم الأرثوذكس - جبل السايح',
               'seat': 'Al-Nasirah',
               'address': ['Mount Al-Sayeh, Wadi Al-Nasara', 'Homs, Syria'],
               'sources': ['https://web.archive.org/web/20260717205718id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2840',
                           'https://antiochpatriarchate.org/ar/page/694/',
                           'https://www.qenshrin.com/archives/qen/%D9%83%D9%86%D9%8A%D8%B3%D8%A9-%D8%B3%D9%8A%D8%AF%D8%A9-%D8%A7%D9%84%D9%88%D8%A7%D8%AF%D9%8A'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'},
              {'id': 'sy-an-akkar-marmarita-saint-panteleimon',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': 'Church of Saint Panteleimon in Marmarita',
               'local': 'كنيسة القديس بندلايمون للروم الأرثوذكس - مرمريتا',
               'seat': 'Marmarita',
               'address': ['Marmarita, Wadi Al-Nasara', 'Homs, Syria'],
               'sources': ['https://web.archive.org/web/20260717205718id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2840',
                           'https://sana.sy/locals/2553415/'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'},
              {'id': 'sy-an-akkar-safsafah-prophet-elias-al-rih-monastery',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': 'Monastery of Prophet Elias Al-Rih',
               'local': 'دير مار إلياس الريح للروم الأرثوذكس',
               'seat': 'Al-Safsafah',
               'address': ['Near Al-Safsafah', 'Tartus, Syria'],
               'sources': ['https://antiochpatriarchate.org/images/pages/6-7-20132014-07-03-09-31-28.pdf#page=46',
                           'https://obslb.org/wp-content/uploads/2022/04/alwe7da-part-2-final.pdf#page=283',
                           'https://comesyria.com/ar/amakin/dayr-mar-elias-al-rih'],
               'kind': 'monastery',
               'rank': 'Monastery',
               'checked': '2026-12-16'},
              {'id': 'sy-an-akkar-al-mizyana-annunciation',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': 'Church of the Annunciation in Al-Mizyana',
               'local': 'كنيسة سيدة البشارة (الشحّارة) للروم الأرثوذكس - المزينة',
               'seat': 'Al-Mizyana',
               'address': ['Al-Mizyana, Wadi Al-Nasara', 'Talkalakh, Homs, Syria'],
               'sources': ['https://web.archive.org/web/20260717205718id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2840',
                           'https://comesyria.com/ar/amakin/kanisat-al-shahhara',
                           'https://syriacpress.com/ar/2026/09/24/%D8%A7%D9%84%D9%88%D9%81%D8%AF-%D8%A7%D9%84%D8%A3%D9%88%D8%B1%D9%88%D8%A8%D9%8A-%D9%84%D9%84%D8%B5%D9%84%D9%8A%D8%A8-%D8%A7%D9%84%D8%B3%D8%B1%D9%8A%D8%A7%D9%86%D9%8A-%D9%8A%D8%B3%D8%AA%D9%83%D9%85/'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'},
              {'id': 'sy-an-akkar-marmarita-saint-sabas-chapel',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': 'Chapel of Saint Sabas in Marmarita',
               'local': 'كنيسة القديس سابا للروم الأرثوذكس - مرمريتا',
               'seat': 'Marmarita',
               'address': ['Saint Sabas Square, Al-Jawza',
                           'Marmarita, Wadi Al-Nasara, Homs, Syria'],
               'sources': ['https://web.archive.org/web/20260717205718id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2840',
                           'https://home.balamand.edu.lb/arabic/arpoa.asp?id=6383',
                           'https://sy-on.com/entity/st-saba-church-help-charity-okzd'],
               'kind': 'parish',
               'rank': 'Chapel',
               'checked': '2026-12-16'},
              {'id': 'sy-an-akkar-al-qalatiyah-saint-john-baptist',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': 'Church of Saint John the Baptist in Al-Qalatiyah',
               'local': 'كنيسة النبي يوحنا المعمدان للروم الأرثوذكس - القلاطية',
               'seat': 'Al-Qalatiyah',
               'address': ['Q8V7+6XP', 'Al-Qalatiyah, Homs, Syria'],
               'sources': ['https://web.archive.org/web/20260717205718id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2840',
                           'https://shofey.com/directory/%D9%83%D9%86%D9%8A%D8%B3%D8%A9-%D8%A7%D9%84%D9%86%D8%A8%D9%8A-%D9%8A%D9%88%D8%AD%D9%86%D8%A7-%D8%A7%D9%84%D9%85%D8%B9%D9%85%D8%AF%D8%A7%D9%86-%D8%A7%D9%84%D9%82%D9%84%D8%A7%D8%B7%D9%8A%D8%A9/',
                           'https://www.al-binaa.com/archives/article/65571'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'},
              {'id': 'sy-an-akkar-al-muqabirah-saint-george',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': 'Church of Saint George in Al-Muqabirah',
               'local': 'كنيسة القديس جاورجيوس للروم الأرثوذكس - مقعبرة',
               'seat': 'Al-Muqabirah',
               'address': ['R86J+GWH', 'Al-Muqabirah, Homs, Syria'],
               'sources': ['https://web.archive.org/web/20260717205718id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2840',
                           'https://shofey.com/directory/%D9%83%D9%86%D9%8A%D8%B3%D8%A9-%D8%A7%D9%84%D9%82%D8%AF%D9%8A%D8%B3-%D8%AC%D8%A7%D9%88%D8%B1%D8%AC%D9%8A%D9%88%D8%B3-%D9%85%D9%82%D8%B9%D8%A8%D8%B1%D8%A9/',
                           'https://josephzeitoun.com/%D8%A7%D9%84%D9%85%D8%AD%D8%B3%D9%86-%D8%A7%D9%84%D9%83%D8%A8%D9%8A%D8%B1-%D8%A7%D9%84%D9%85%D8%B1%D8%AD%D9%88%D9%85-%D8%A8%D9%86%D8%AF%D9%84%D9%8A%D9%85%D9%88%D9%86-%D9%83%D9%88%D8%AA%D8%B3%D9%88/'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'},
              {'id': 'sy-an-akkar-hawash-saint-john-chrysostom',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': 'Church of Saint John Chrysostom in Al-Hawash',
               'local': 'كنيسة القديس يوحنا الذهبي الفم للروم الأرثوذكس - الحواش',
               'seat': 'Al-Hawash',
               'address': ['Q868+99H', 'Al-Hawash, Homs, Syria'],
               'sources': ['https://web.archive.org/web/20260717205718id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2840',
                           'https://albishara.net/church/details/568',
                           'https://shofey.com/directory/%D9%83%D9%86%D9%8A%D8%B3%D8%A9-%D8%A7%D9%84%D9%82%D8%AF%D9%8A%D8%B3-%D9%8A%D9%88%D8%AD%D9%86%D8%A7-%D8%B0%D9%87%D8%A8%D9%8A-%D8%A7%D9%84%D9%81%D9%85-%D8%A7%D9%84%D8%AD%D9%88%D8%A7%D8%B4/'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'},
              {'id': 'sy-an-akkar-habnamra-saint-george',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': 'Church of Saint George in Habnamra',
               'local': 'كنيسة القديس جاورجيوس للروم الأرثوذكس - حبنمرة',
               'seat': 'Habnamra',
               'address': ['Habnamra, Wadi Al-Nasara', 'Homs, Syria'],
               'sources': ['https://web.archive.org/web/20260717205718id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2840',
                           'https://shofey.com/daleel/%D9%83%D9%86%D9%8A%D8%B3%D8%A9/%D8%AD%D9%85%D8%B5/',
                           'https://www.travelagents10.com/SY/Homs/157852207700353/%D9%85%D9%88%D9%82%D8%B9-%D8%AD%D8%A8%D9%86%D9%85%D8%B1%D8%A9-%D8%A7%D9%84%D9%88%D8%A7%D8%AF%D9%8A-%22-habnimra-alwadi-site-%22'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'},
              {'id': 'sy-an-akkar-al-yazdiyah-dormition',
               'parent': 'an-akkar',
               'country': 'SY',
               'name': 'Church of the Dormition of the Theotokos in Al-Yazdiyah',
               'local': 'كنيسة رقاد السيدة العذراء للروم الأرثوذكس - اليازدية',
               'seat': 'Al-Yazdiyah',
               'address': ['Al-Yazdiyah, Safita District', 'Tartus, Syria'],
               'sources': ['https://www.qenshrin.com/archives/qen/%D9%83%D9%86%D9%8A%D8%B3%D8%A9-%D8%B1%D9%82%D8%A7%D8%AF-%D8%A7%D9%84%D8%B3%D9%8A%D8%AF%D8%A9-%D8%A7%D9%84%D8%B9%D8%B0%D8%B1%D8%A7%D8%A1-2',
                           'https://old.antiochpatriarchate.org/ar/category/akkar-and-dependencies/82/'],
               'kind': 'parish',
               'rank': 'Church',
               'checked': '2026-12-16'}]}

RURAL_VENUE_REVIEW = {'sy-an-homs-saint-elian': {'address': ['Tarfa ibn Al-Abd Street, near Bab Tadmur',
                                        'Al-Warsha, Old Homs, Syria'],
                            'sources': ['https://web.archive.org/web/20240120052923id_/https://www.antiochpatriarchate.org/ar/page/975/',
                                        'https://sana.sy/en/tour-syria/2322962/',
                                        'https://comesyria.com/ar/amakin/kanisat-mar-elian']},
 'sy-an-lattakia-archangel-michael': {'name': 'Church of the Archangels Michael and Gabriel in '
                                              'Lattakia',
                                      'local': 'كنيسة رئيسي الملائكة ميخائيل وجبرائيل - اللاذقية',
                                      'sources': ['https://antiochpatriarchate.org/en/archdioces/lattakia-and-dependencies/',
                                                  'https://www.mecc.org/regionalar/2023/3/1/-1',
                                                  'https://www.acimena.com/news/9975/alsorywon-almsyhywon-fy-zmn-almgyaa-maaana-yghlwfha-frh-almylad']},
 'sy-an-akkar-marmarita-saint-panteleimon': {'address': ['Q7J7+JGQ',
                                                         'Marmarita, Wadi Al-Nasara, Homs, Syria'],
                                             'site': 'https://www.facebook.com/profile.php?id=100064932600582',
                                             'sources': ['https://web.archive.org/web/20260717205718id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2840',
                                                         'https://sana.sy/locals/2553415/',
                                                         'https://shofey.com/directory/%D9%83%D9%86%D9%8A%D8%B3%D8%A9-%D8%A7%D9%84%D9%82%D8%AF%D9%8A%D8%B3-%D8%A8%D9%86%D8%AF%D9%84%D8%A7%D9%8A%D9%85%D9%88%D9%86-%D9%85%D8%B1%D9%85%D8%B1%D9%8A%D8%AA%D8%A7/']},
 'sy-an-akkar-marmarita-office': {'address': ['Q7J7+JJ4, Saint John Square',
                                              'Marmarita, Talkalakh, Homs, Syria'],
                                  'sources': ['https://old.antiochpatriarchate.org/ar/category/akkar-and-dependencies/82/',
                                              'https://shofey.com/directory/dvc-%D9%85%D8%B7%D8%B1%D8%A7%D9%86%D9%8A%D8%A9-%D9%88%D8%A7%D8%AF%D9%8A-%D8%A7%D9%84%D9%86%D8%B5%D8%A7%D8%B1%D9%89-%D9%84%D9%84%D8%B1%D9%88%D9%85-%D8%A7%D9%84%D8%A3%D8%B1%D8%AB%D9%88%D8%B0%D9%83%D8%B3/']},
 'sy-an-homs-al-waer-saints-peter-paul': {'address': ['PMVJ+R8F, Al-Waer', 'Homs, Syria'],
                                          'sources': ['https://web.archive.org/web/20250418170651id_/http://home.balamand.edu.lb/arabic/arpoa.asp?id=2868',
                                                      'https://shofey.com/directory/%D9%83%D9%86%D9%8A%D8%B3%D8%A9-%D8%A7%D9%84%D9%82%D8%AF%D9%8A%D8%B3%D9%8A%D9%86-%D8%A8%D9%88%D9%84%D8%B3-%D9%88%D8%A8%D8%B7%D8%B1%D8%B3-%D8%AD%D9%85%D8%B5/',
                                                      'https://nabdsyria.tv/1450-.html']}}
for _branch in (*LEVANT_ROWS.values(), *WESTERN_ROWS.values()):
    for _row in _branch:
        _row.update(RURAL_VENUE_REVIEW.get(_row["id"], {}))

ROWS = {
    **{
        parent: LEVANT_ROWS.get(parent, []) + WESTERN_ROWS.get(parent, [])
        for parent in dict.fromkeys((*LEVANT_ROWS, *WESTERN_ROWS))
    },
    "antioch": DIRECT_ANTIOCH_ROWS,
    "russia": DIRECT_RUSSIA_ROWS,
    "romania": DIRECT_ROMANIA_ROWS,
}
EXPECTED = {'an-akkar': 16,
 'an-homs': 11,
 'an-lattakia': 6,
 'antioch': 40,
 'russia': 1,
 'romania': 1,
 'an-hama': 10,
 'an-aleppo': 2,
 'an-bosra': 4}
EXPECTED_TOTAL = 91
ALLOWED_KINDS = {"parish", "monastery", "seat"}
ALLOWED_RANKS = {
    "Church", "Cathedral", "Patriarchal Monastery", "Metochion", "Community",
    "Archdiocesan Office", "Monastery", "Chapel",
}
ALL_SOURCE_ROWS = [
    item for parent_rows in ROWS.values() for item in parent_rows
]
ENGLISH_NAMES = {item["id"]: item["name"] for item in ALL_SOURCE_ROWS}
ENGLISH_SEATS = {item["seat"]: item["seat"] for item in ALL_SOURCE_ROWS}
CONTACTS = {
    item["id"]: {
        "emails": list(item.get("emails") or []),
        "phones": list(item.get("phones") or []),
        "contact_sources": list(item.get("contact_sources") or []),
    }
    for item in ALL_SOURCE_ROWS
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
    if item.get("country") != "SY":
        raise ValueError("%s is outside Syria" % row_id)
    if item.get("kind") not in ALLOWED_KINDS:
        raise ValueError("%s has an unsupported kind" % row_id)
    if item.get("rank") not in ALLOWED_RANKS:
        raise ValueError("%s has an unsupported rank" % row_id)
    if not item.get("name") or not item.get("local") or not item.get("seat"):
        raise ValueError("%s lacks a usable name or seat" % row_id)
    name_key = item["name"].casefold()
    if name_key in names:
        raise ValueError("duplicate reader-facing name: %s and %s" % (
            names[name_key], row_id,
        ))
    if item.get("address") and (
            not isinstance(item["address"], list) or
            not all(isinstance(line, str) and line.strip()
                    for line in item["address"])):
        raise ValueError("%s has an invalid address" % row_id)
    if item.get("site") and not item["site"].startswith("https://"):
        raise ValueError("%s has a non-HTTPS site" % row_id)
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
            "country": "SY",
            "rows": rows,
        }

    row_ids = {item["id"] for item in ALL_SOURCE_ROWS}
    if set(ENGLISH_NAMES) != row_ids or len(row_ids) != EXPECTED_TOTAL:
        raise ValueError("Syria English name map is out of sync")
    if set(CONTACTS) != row_ids:
        raise ValueError("Syria contact map is out of sync")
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
           for value in CONTACTS.values()) != 37:
        raise ValueError("Syria contact-bearing row total is out of sync")
    if sum(len(value["emails"]) for value in CONTACTS.values()) != 6:
        raise ValueError("Syria email total is out of sync")
    if sum(len(value["phones"]) for value in CONTACTS.values()) != 58:
        raise ValueError("Syria phone total is out of sync")
    if sum(EXPECTED.values()) != EXPECTED_TOTAL:
        raise ValueError("Syria branch total must remain %d" % EXPECTED_TOTAL)
    return payloads


def validate_candidate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if ledger.get("v") != 1 or ledger.get("country") != "SY":
        raise ValueError("Syria candidate ledger has the wrong schema or country")
    if ledger.get("checked") != CHECKED:
        raise ValueError("Syria candidate ledger check date is out of sync")
    expected_summary = {
        **EXPECTED,
        "total": EXPECTED_TOTAL,
        "canonical_jurisdictions_represented": 3,
    }
    if ledger.get("published_summary") != expected_summary:
        raise ValueError("Syria candidate ledger totals are out of sync")
    required_lists = (
        "candidates", "reconciliation", "exclusions",
        "official_jurisdiction_audit",
    )
    for key in required_lists:
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Syria candidate ledger lacks %s" % key)
    candidate_ids = []
    for item in ledger["candidates"]:
        candidate_id = item.get("candidate_id")
        if not candidate_id or not re.fullmatch(r"[a-z0-9-]+", candidate_id):
            raise ValueError("candidate ledger carries an invalid id")
        if item.get("country") != "SY":
            raise ValueError("%s is outside Syria" % candidate_id)
        candidate_ids.append(candidate_id)
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Syria candidate ledger has duplicate ids")
    for section in required_lists:
        for item in ledger[section]:
            sources = item.get("sources") or []
            if not sources or len(sources) > 3:
                raise ValueError("Syria ledger item must cite one to three sources")
            if not all(str(url).startswith("https://") for url in sources):
                raise ValueError("Syria ledger item carries a non-HTTPS source")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in (
            "\u2013", "\u2014", "\ufffd", "\u2018", "\u2019",
            "\u201c", "\u201d")):
        raise ValueError("Syria candidate ledger has forbidden punctuation")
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
        print("directory Syria: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print(
            f"Syria: {EXPECTED_TOTAL} current officially named bodies across "
            "3 canonical jurisdictions"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
