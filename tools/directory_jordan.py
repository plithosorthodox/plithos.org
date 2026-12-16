#!/usr/bin/env python3
"""Current canonical Eastern Orthodox bodies in Jordan.

The live Jordan Metropolis roster is reconciled with the Jerusalem
Patriarchate's East Bank roster and its 2026 official calendar. The union
keeps current parish churches, monasteries, and named shrines while removing
duplicate spellings of the same body.

    python tools/directory_jordan.py --check
    python tools/directory_jordan.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path


CHECKED = "2026-11-15"
REVIEWED = "2026-12-16"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "jordan.json"
LOCAL_ROSTER = (
    "https://orthodoxjordan.org/"
    "%D8%A7%D9%84%D9%83%D9%86%D8%A7%D8%A6%D8%B3/"
)
PATRIARCHATE_ROSTER = (
    "https://en.jerusalem-patriarchate.info/administrative-structure/"
    "churches-in-the-east-bank-jordan/"
)
CALENDAR_2026 = (
    "https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/"
    "arabic_2026.pdf"
)
MADABA_SITE = "https://stgeorge-madaba.church/"
RUSSIAN_CHAPELS = "https://rusdm.ru/chapel/"
RUSSIAN_HOTEL = "https://rusdm.ru/hotels/322"


def body(row_id, name, local, seat, rank="Church", kind="parish",
         sources=None, **extra):
    row = {
        "id": row_id,
        "parent": "je-amman",
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "JO",
        "sources": sources or [LOCAL_ROSTER, PATRIARCHATE_ROSTER],
    }
    row.update(extra)
    if row.get("emails") or row.get("phones"):
        row.setdefault("contact_sources", list(row["sources"][:3]))
        row.setdefault("contact_checked", CHECKED)
    return row


CURRENT = [LOCAL_ROSTER, PATRIARCHATE_ROSTER]
CALENDAR_ONLY = [PATRIARCHATE_ROSTER, CALENDAR_2026]

ROWS = {
    "je-amman": [
        body("jo-amman-swaifyeh-saint-nectarios",
             "Monastery of Saint Nectarios in Swaifyeh",
             "كنيسة دير القديس نكتاريوس الصويفية - عمان", "Amman",
             "Monastery", "monastery", [LOCAL_ROSTER]),
        body("jo-amman-swaifyeh-presentation-cathedral",
             "Cathedral of the Presentation of the Lord in Swaifyeh",
             "كاتدرائية دخول السيد الى الهيكل الصويفية - عمان", "Amman",
             "Cathedral"),
        body("jo-amman-abdali-annunciation-cathedral",
             "Cathedral of the Annunciation of the Theotokos in Abdali",
             "كاتدرائية البشارة العبدلي - عمان", "Amman", "Cathedral"),
        body("jo-amman-downtown-transfiguration",
             "Church of the Transfiguration of the Saviour in Downtown Amman",
             "كنيسة المخلص وسط البلد - عمان", "Amman",
             phones=["+962/6/4772928"],
             contact_sources=[PATRIARCHATE_ROSTER]),
        body("jo-amman-khalda-ascension",
             "Church of the Ascension of the Lord in Khalda",
             "كنيسة الصعود الإلهي خلدا - عمان", "Amman"),
        body("jo-amman-abu-nseir-elias-barbara",
             "Church of Prophet Elias and Saint Barbara in Abu Nseir",
             "كنيسة النبي إيليا والقديسة بربارة ابو نصير - عمان", "Amman"),
        body("jo-amman-jabal-al-taj-nativity-theotokos",
             "Church of the Nativity of the Theotokos in Jabal al-Taj",
             "كنيسة ميلاد السيدة العذارء جبل التاج - عمان", "Amman"),
        body("jo-amman-jabal-al-hashmi-saint-george",
             "Church of Saint George in Jabal al-Hashmi",
             "كنيسة القديس جاورجيوس جبل الهاشمي - عمان", "Amman"),
        body("jo-amman-marka-saint-nicholas",
             "Church of Saint Nicholas in Marka",
             "كنيسة القديس نيقولاوس ماركا - عمان", "Amman"),
        body("jo-amman-marj-al-hamam-constantine-helen",
             "Church of Saints Constantine and Helen in Marj al-Hamam",
             "كنيسة القديسين قسطنطين وهيلانه مرج الحمام - عمان", "Amman"),

        body("jo-fuheis-saint-george-monastery",
             "Monastery of Saint George in Fuheis",
             "كنيسة دير القديس جاورجيوس الفحيص - البلقاء", "Fuheis",
             "Monastery", "monastery"),
        body("jo-fuheis-saint-james",
             "Church of Saint James the Brother of the Lord in Fuheis",
             "كنيسة القديس يعقوب أخو الرب الفحيص - البلقاء", "Fuheis"),
        body("jo-mahis-saint-george-shrine",
             "Shrine of Saint George in Mahis",
             "مزار القديس جيرجيوس في ماحص", "Mahis", "Shrine", "parish",
             CALENDAR_ONLY),
        body("jo-fuheis-ancient-saint-george",
             "Ancient Church of Saint George in Fuheis",
             "كنيسة القديس جاورجيوس الأثرية الفحيص - البلقاء", "Fuheis"),
        body("jo-salt-dormition-monastery",
             "Dormition Monastery in Salt",
             "كنيسة دير رقاد السيدة العذارء السلط - البلقاء", "Salt",
             "Monastery", "monastery"),
        body("jo-salt-ancient-saint-george",
             "Ancient Church of Saint George in Salt",
             "كنيسة القديس جاورجيوس الأثرية السلط - البلقاء", "Salt"),
        body("jo-salt-sarah-ancient-transfiguration",
             "Ancient Church of the Transfiguration in Sarah, Salt",
             "كنيسة التجلي الأثرية (سارة) السلط - البلقاء", "Salt"),
        body("jo-rmeimin-dormition",
             "Church of the Dormition of the Theotokos in Rmeimin",
             "كنيسة رقاد والدة الإله ارميمين - البلقاء", "Rmeimin"),
        body("jo-safout-saint-george",
             "Church of Saint George in Safout",
             "كنيسة القديس جاورجيوس صافوط - البلقاء", "Safout"),

        body("jo-zarqa-saint-george-monastery",
             "Monastery of Saint George in Zarqa",
             "كنيسة دير القديس جاورجيوس الزرقاء", "Zarqa",
             "Monastery", "monastery"),
        body("jo-irbid-saint-george-monastery",
             "Monastery of Saint George in Irbid",
             "كنيسة دير القديس جاورجيوس اربد", "Irbid",
             "Monastery", "monastery"),
        body("jo-al-husn-saint-george",
             "Church of Saint George in Al-Husn",
             "كنيسة القديس جاورجيوس الحصن - اربد", "Al-Husn"),
        body("jo-al-sarih-saint-nicholas",
             "Church of Saint Nicholas in Al-Sarih",
             "كنيسة القديس نيقولاوس الصريح - اربد", "Al-Sarih"),
        body("jo-shatana-saint-george",
             "Church of Saint George in Shatana",
             "كنيسة القديس جاورجيوس شطنا - اربد", "Shatana"),

        body("jo-ajloun-saint-george-monastery",
             "Monastery of Saint George in Ajloun",
             "كنيسة دير القديس جاورجيوس عجلون", "Ajloun",
             "Monastery", "monastery"),
        body("jo-ajloun-holy-spirit",
             "Church of the Holy Spirit in Ajloun",
             "كنيسة الروح القدس عجلون", "Ajloun"),
        body("jo-listib-prophet-elias-shrine",
             "Shrine of Prophet Elias in Listib",
             "مزار النبي إيليا (مار الياس) حيث الموقع الأثري في الستب",
             "Listib", "Shrine", "parish", CALENDAR_ONLY),
        body("jo-anjara-saint-george",
             "Church of Saint George in Anjara",
             "كنيسة القديس جاورجيوس عنجرة - عجلون", "Anjara"),
        body("jo-wahadneh-prophet-elias",
             "Church of Prophet Elias in Wahadneh",
             "كنيسة النبي ايليا الوهادنة - عجلون", "Wahadneh"),

        body("jo-mafraq-dormition",
             "Church of the Dormition of the Theotokos in Mafraq",
             "كنيسة رقاد والدة الإله المفرق", "Mafraq"),
        body("jo-jerash-saint-george",
             "Church of Saint George in Jerash",
             "كنيسة القديس جاورجيوس جرش", "Jerash"),
        body("jo-souf-saint-george-shrine",
             "Shrine of Saint George in Souf",
             "مزار القديس جورجيوس في سوف", "Souf", "Shrine", "parish",
             CALENDAR_ONLY),

        body("jo-madaba-map-saint-george-monastery",
             "Saint George Map Church and Monastery in Madaba",
             "كنيسة دير القديس جاورجيوس (الخارطة) البلد - مأدبا", "Madaba",
             "Monastery", "monastery",
             [LOCAL_ROSTER, PATRIARCHATE_ROSTER, MADABA_SITE],
             address=["Greek Orthodox Convent", "P.O. Box 80",
                      "Madaba 17110, Jordan"],
             site=MADABA_SITE,
             emails=["info@stgeorge-madaba.church",
                     "info.prmj@orthodoxjordan.org"],
             phones=["+962795302104", "+962/5/3253701"],
             contact_sources=[MADABA_SITE, PATRIARCHATE_ROSTER,
                              CALENDAR_2026]),
        body("jo-madaba-hanina-dormition",
             "Church of the Dormition of the Theotokos in Hanina",
             "كنيسة رقاد والدة الإله حنينا - مأدبا", "Madaba"),
        body("jo-main-saint-john-baptist",
             "Shrine of Saint John the Baptist in Ma'in",
             "مزار القديس يوحنا المعمدان في ماعين", "Ma'in", "Shrine",
             "parish", CALENDAR_ONLY),

        body("jo-karak-saint-george-monastery",
             "Monastery of Saint George in Karak",
             "كنيسة دير القديس جاورجيوس الكرك", "Karak",
             "Monastery", "monastery"),
        body("jo-ader-saint-george",
             "Church of Saint George in Ader",
             "كنيسة القديس جاورجيوس أدر - الكرك", "Ader"),
        body("jo-hamoud-saint-george",
             "Church of Saint George in Hamoud",
             "كنيسة القديس جاورجيوس الحمود - الكرك", "Hamoud"),
        body("jo-rabbah-saint-george",
             "Church of Saint George in Rabbah",
             "كنيسة القديس جاورجيوس الربة - الكرك", "Rabbah"),
        body("jo-ader-prophet-elias",
             "Church of Prophet Elias in Ader",
             "كنيسة مار إلياس أدر -الكرك", "Ader", sources=[LOCAL_ROSTER]),
        body("jo-aqaba-saint-nicholas-monastery",
             "Monastery of Saint Nicholas in Aqaba",
             "كنيسة دير القديس نيقولاوس العقبة", "Aqaba",
             "Monastery", "monastery"),

        body("jo-dibin-three-hierarchs",
             "Church of the Three Holy Hierarchs in Dibin",
             "كنيسة الأقمار الثلاث دبين-جرش", "Dibin", sources=[LOCAL_ROSTER]),
        body("jo-dibin-life-giving-spring-monastery",
             "Monastery of the Theotokos of the Life-Giving Spring in Dibin",
             "دير السيدة العذراء ينبوع الحياة دبين- جرش", "Dibin",
             "Monastery", "monastery", [LOCAL_ROSTER]),
        body("jo-al-maghtas-theophany-monastery",
             "Patriarchal Monastery of the Theophany at Al-Maghtas",
             "دير الظهور الإلهي البطريركي المغطس", "Al-Maghtas",
             "Patriarchal Monastery", "monastery", [LOCAL_ROSTER]),
        body("jo-taybeh-saint-george-shrine",
             "Shrine of Saint George in Taybeh",
             "مزار القديس جيورجيوس في الطيبة", "Taybeh", "Shrine", "parish",
             CALENDAR_ONLY),
        body("jo-kufran-saint-george-shrine",
             "Shrine of Saint George in Kufran",
             "مزار القديس جيورجيوس في كفرعان", "Kufran", "Shrine", "parish",
             CALENDAR_ONLY),
    ],
}

DIRECT_RUSSIA_ROWS = [
    {
        "id": "jo-ru-baptism-site-metochion",
        "parent": "russia",
        "kind": "parish",
        "rank": "Metochion",
        "name": "Metochion in Honor of Saint John the Baptist at the Site of the Baptism of the Lord",
        "local": "Подворье в честь Предтечи и Крестителя Господня Иоанна на месте Крещения",
        "seat": "Al-Maghtas",
        "country": "JO",
        "address": [
            "Pilgrim House of the Russian Ecclesiastical Mission",
            "Baptism Site Reserve, Jordan",
        ],
        "site": "https://hoteljordan.ru/",
        "emails": ["rushoteljordan@rusdm.com"],
        "phones": ["+972 2 625-00-94"],
        "contact_sources": [RUSSIAN_CHAPELS, RUSSIAN_HOTEL],
        "contact_checked": CHECKED,
        "checked": CHECKED,
        "sources": [
            RUSSIAN_CHAPELS,
            RUSSIAN_HOTEL,
            "https://rusdm.ru/gps/",
        ],
    },
]

CONTACT_REVIEW = {'jo-amman-swaifyeh-presentation-cathedral': {'phones': ['+962799111798', '+962795555549'],
                                              'contact_checked': '2026-12-16',
                                              'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=168',
                                                                  'https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=171'],
                                              'checked': '2026-12-16'},
 'jo-amman-abdali-annunciation-cathedral': {'phones': ['+962798169073', '+962795692080'],
                                            'contact_checked': '2026-12-16',
                                            'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=169'],
                                            'checked': '2026-12-16'},
 'jo-amman-downtown-transfiguration': {'phones': ['+96264772928', '+962795612189'],
                                       'contact_checked': '2026-12-16',
                                       'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=169'],
                                       'checked': '2026-12-16'},
 'jo-amman-khalda-ascension': {'phones': ['+962795060700', '+962796660354'],
                               'contact_checked': '2026-12-16',
                               'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=169'],
                               'checked': '2026-12-16'},
 'jo-amman-abu-nseir-elias-barbara': {'phones': ['+962785594742'],
                                      'contact_checked': '2026-12-16',
                                      'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=170'],
                                      'checked': '2026-12-16'},
 'jo-amman-jabal-al-taj-nativity-theotokos': {'phones': ['+962795540699'],
                                              'contact_checked': '2026-12-16',
                                              'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=170'],
                                              'checked': '2026-12-16'},
 'jo-amman-jabal-al-hashmi-saint-george': {'phones': ['+962775851861'],
                                           'contact_checked': '2026-12-16',
                                           'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=170'],
                                           'checked': '2026-12-16'},
 'jo-amman-marka-saint-nicholas': {'phones': ['+962799117842'],
                                   'contact_checked': '2026-12-16',
                                   'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=170'],
                                   'checked': '2026-12-16'},
 'jo-amman-marj-al-hamam-constantine-helen': {'phones': ['+962796969492', '+962799531699'],
                                              'contact_checked': '2026-12-16',
                                              'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=170'],
                                              'checked': '2026-12-16'},
 'jo-fuheis-saint-george-monastery': {'phones': ['+962799111798'],
                                      'contact_checked': '2026-12-16',
                                      'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=171'],
                                      'checked': '2026-12-16'},
 'jo-fuheis-saint-james': {'phones': ['+962799111798'],
                           'contact_checked': '2026-12-16',
                           'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=171'],
                           'checked': '2026-12-16'},
 'jo-mahis-saint-george-shrine': {'phones': ['+962799111798'],
                                  'contact_checked': '2026-12-16',
                                  'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=171'],
                                  'checked': '2026-12-16'},
 'jo-fuheis-ancient-saint-george': {'phones': ['+962799111798'],
                                    'contact_checked': '2026-12-16',
                                    'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=171'],
                                    'checked': '2026-12-16'},
 'jo-salt-dormition-monastery': {'phones': ['+962799111798'],
                                 'contact_checked': '2026-12-16',
                                 'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=171'],
                                 'checked': '2026-12-16'},
 'jo-salt-ancient-saint-george': {'phones': ['+962799111798'],
                                  'contact_checked': '2026-12-16',
                                  'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=171'],
                                  'checked': '2026-12-16'},
 'jo-salt-sarah-ancient-transfiguration': {'phones': ['+962799111798'],
                                           'contact_checked': '2026-12-16',
                                           'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=171'],
                                           'checked': '2026-12-16'},
 'jo-rmeimin-dormition': {'phones': ['+962798009082'],
                          'contact_checked': '2026-12-16',
                          'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=172'],
                          'checked': '2026-12-16'},
 'jo-safout-saint-george': {'phones': ['+962795573647'],
                            'contact_checked': '2026-12-16',
                            'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=172'],
                            'checked': '2026-12-16'},
 'jo-zarqa-saint-george-monastery': {'phones': ['+962779686590'],
                                     'contact_checked': '2026-12-16',
                                     'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=172'],
                                     'checked': '2026-12-16'},
 'jo-irbid-saint-george-monastery': {'phones': ['+962799799069'],
                                     'contact_checked': '2026-12-16',
                                     'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=172',
                                                         'https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=173'],
                                     'checked': '2026-12-16'},
 'jo-al-husn-saint-george': {'phones': ['+962777280033'],
                             'contact_checked': '2026-12-16',
                             'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=173'],
                             'checked': '2026-12-16'},
 'jo-al-sarih-saint-nicholas': {'phones': ['+962788712760'],
                                'contact_checked': '2026-12-16',
                                'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=173'],
                                'checked': '2026-12-16'},
 'jo-shatana-saint-george': {'phones': ['+962791807002'],
                             'contact_checked': '2026-12-16',
                             'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=173'],
                             'checked': '2026-12-16'},
 'jo-ajloun-saint-george-monastery': {'phones': ['+962796844144'],
                                      'contact_checked': '2026-12-16',
                                      'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=173',
                                                          'https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=174'],
                                      'checked': '2026-12-16'},
 'jo-ajloun-holy-spirit': {'phones': ['+962796844144'],
                           'contact_checked': '2026-12-16',
                           'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=173',
                                               'https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=174'],
                           'checked': '2026-12-16'},
 'jo-listib-prophet-elias-shrine': {'phones': ['+962796844144'],
                                    'contact_checked': '2026-12-16',
                                    'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=173',
                                                        'https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=174'],
                                    'checked': '2026-12-16'},
 'jo-anjara-saint-george': {'phones': ['+962797760376'],
                            'contact_checked': '2026-12-16',
                            'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=174'],
                            'checked': '2026-12-16'},
 'jo-wahadneh-prophet-elias': {'phones': ['+962777238959'],
                               'contact_checked': '2026-12-16',
                               'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=174'],
                               'checked': '2026-12-16'},
 'jo-mafraq-dormition': {'phones': ['+962795485547'],
                         'contact_checked': '2026-12-16',
                         'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=174'],
                         'checked': '2026-12-16'},
 'jo-jerash-saint-george': {'phones': ['+962795562183'],
                            'contact_checked': '2026-12-16',
                            'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=174',
                                                'https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=175'],
                            'checked': '2026-12-16'},
 'jo-souf-saint-george-shrine': {'phones': ['+962795562183'],
                                 'contact_checked': '2026-12-16',
                                 'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=174',
                                                     'https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=175'],
                                 'checked': '2026-12-16'},
 'jo-madaba-map-saint-george-monastery': {'phones': ['+962795302104', '+96253253701'],
                                          'contact_checked': '2026-12-16',
                                          'contact_sources': ['https://stgeorge-madaba.church/',
                                                              'https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=175'],
                                          'address': ['Peace Square, King Talal Street',
                                                      'Madaba, Jordan'],
                                          'emails': ['info@stgeorge-madaba.church'],
                                          'sources': ['https://stgeorge-madaba.church/',
                                                      'https://en.jerusalem-patriarchate.info/administrative-structure/churches-in-the-east-bank-jordan/'],
                                          'checked': '2026-12-16'},
 'jo-madaba-hanina-dormition': {'phones': ['+962779330640'],
                                'contact_checked': '2026-12-16',
                                'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=175'],
                                'checked': '2026-12-16'},
 'jo-main-saint-john-baptist': {'phones': ['+962795557727', '+962795443878'],
                                'contact_checked': '2026-12-16',
                                'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=175'],
                                'checked': '2026-12-16'},
 'jo-karak-saint-george-monastery': {'phones': ['+962795776615'],
                                     'contact_checked': '2026-12-16',
                                     'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=175',
                                                         'https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=176'],
                                     'checked': '2026-12-16'},
 'jo-ader-saint-george': {'phones': ['+962772069215'],
                          'contact_checked': '2026-12-16',
                          'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=176'],
                          'checked': '2026-12-16'},
 'jo-hamoud-saint-george': {'phones': ['+962772069215'],
                            'contact_checked': '2026-12-16',
                            'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=176'],
                            'checked': '2026-12-16'},
 'jo-rabbah-saint-george': {'phones': ['+962795803906'],
                            'contact_checked': '2026-12-16',
                            'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=176'],
                            'checked': '2026-12-16'},
 'jo-aqaba-saint-nicholas-monastery': {'phones': ['+962796572500'],
                                       'contact_checked': '2026-12-16',
                                       'contact_sources': ['https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=176'],
                                       'checked': '2026-12-16'}}
_contact_rows = {row['id']: row for row in ROWS["je-amman"] + DIRECT_RUSSIA_ROWS}
if CONTACT_REVIEW.keys() - _contact_rows.keys():
    raise ValueError("Jordan contact review references unknown rows")
for _id, _update in CONTACT_REVIEW.items():
    _contact_rows[_id].update(_update)


EXPECTED = {"je-amman": 46}
EXPECTED_TOTAL = 47
ALL_SOURCE_ROWS = ROWS["je-amman"] + DIRECT_RUSSIA_ROWS
ENGLISH_NAMES = {row["id"]: row["name"] for row in ALL_SOURCE_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ALL_SOURCE_ROWS}


def clean(source):
    row = {key: value for key, value in source.items()
           if value not in (None, "", [])}
    row.setdefault("checked", CHECKED)
    sources = list(row.get("sources") or [])
    if not sources or len(sources) > 3:
        raise ValueError("%s must cite one to three sources" % row.get("id"))
    if not all(str(url).startswith("https://") for url in sources):
        raise ValueError("%s carries a non-HTTPS source" % row.get("id"))
    row["sources"] = sources
    row["cite"] = list(sources)
    if row.get("site") and not row["site"].startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % row.get("id"))
    has_contacts = bool(row.get("emails") or row.get("phones"))
    contact_sources = list(row.get("contact_sources") or [])
    if has_contacts:
        if row.get("contact_checked") not in {CHECKED, REVIEWED}:
            raise ValueError("%s has undated contact details" % row.get("id"))
        if not 1 <= len(contact_sources) <= 3 or not all(
                str(url).startswith("https://") for url in contact_sources):
            raise ValueError("%s has invalid contact sources" % row.get("id"))
        row["contact_sources"] = contact_sources
    elif contact_sources or row.get("contact_checked"):
        raise ValueError("%s dates contact sources without contacts" %
                         row.get("id"))
    rendered = json.dumps(row, ensure_ascii=False)
    if any(mark in rendered for mark in (
            "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d",
            "\ufffd")):
        raise ValueError("%s carries forbidden punctuation or encoding" %
                         row.get("id"))
    return row


def build():
    payloads = {}
    seen = set(ROWS)
    total = 0
    for parent, source_rows in ROWS.items():
        rows = []
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            if not row_id or row_id in seen:
                raise ValueError("duplicate or missing id: %s" % row_id)
            if not re.fullmatch(r"[a-z0-9-]+", row_id):
                raise ValueError("%s is not a stable ASCII id" % row_id)
            if row.get("parent") != parent or row.get("country") != "JO":
                raise ValueError("%s hangs outside Jordan" % row_id)
            if row.get("kind") not in {"parish", "monastery"}:
                raise ValueError("%s has an unsupported kind" % row_id)
            if not row.get("name") or not row.get("local"):
                raise ValueError("%s lacks a usable name" % row_id)
            seen.add(row_id)
            rows.append(row)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s must publish exactly %d rows" %
                             (parent, EXPECTED[parent]))
        total += len(rows)
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "country": "JO",
            "rows": rows,
        }
    direct = []
    for source in DIRECT_RUSSIA_ROWS:
        row = clean(source)
        row_id = row.get("id")
        if not row_id or row_id in seen:
            raise ValueError("duplicate or missing direct id: %s" % row_id)
        if row.get("parent") != "russia" or row.get("country") != "JO":
            raise ValueError("%s hangs outside Jordan" % row_id)
        seen.add(row_id)
        direct.append(row)
    if total + len(direct) != EXPECTED_TOTAL:
        raise ValueError("Jordan must publish exactly %d rows" % EXPECTED_TOTAL)
    if set(ENGLISH_NAMES) != seen - set(ROWS):
        raise ValueError("Jordan English name map is out of sync")
    return payloads


def validate_candidate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if ledger.get("v") != 1 or ledger.get("country") != "JO":
        raise ValueError("Jordan candidate ledger has the wrong schema")
    if ledger.get("checked") != CHECKED:
        raise ValueError("Jordan candidate ledger check date is out of sync")
    summary = ledger.get("published_summary") or {}
    if summary.get("je-amman") != 46 or summary.get("russia") != 1 or \
            summary.get("total") != EXPECTED_TOTAL:
        raise ValueError("Jordan candidate ledger totals are out of sync")
    for key in ("candidates", "reconciliation", "official_jurisdiction_audit",
                "exclusions"):
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Jordan candidate ledger lacks %s" % key)
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in (
            "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d",
            "\ufffd")):
        raise ValueError("Jordan candidate ledger has forbidden punctuation")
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
        print("directory Jordan: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    rows = payloads["je-amman"]["rows"] + DIRECT_RUSSIA_ROWS
    contacts = sum(bool(row.get("phones") or row.get("emails")) for row in rows)
    sites = sum(bool(row.get("site")) for row in rows)
    print("Jordan: 47 current bodies under two canonical parents; "
          f"{contacts} with public contacts and {sites} with body-owned sites")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
