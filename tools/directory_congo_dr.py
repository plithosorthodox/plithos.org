#!/usr/bin/env python3
"""Current officially named Eastern Orthodox bodies in Congo-Kinshasa.

Five current Alexandrian diocesan parents already remain in the directory
spine. Named bodies in Kananga, Goma and Katanga are supported by current
diocesan rosters, appointments and worship reports. Two Moscow Patriarchate deaneries have
ten exact named parishes. Its live roster reports nineteen parishes in all,
so aggregate-only, older, uncertain, and affiliation-unclear identities remain
in the companion candidate ledger.

    python tools/directory_congo_dr.py --check
    python tools/directory_congo_dr.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path


CHECKED = "2026-11-15"
FOLLOWUP_CHECKED = "2026-12-16"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" / "congo_dr.json"
)

AX_KINSHASA_NICHOLAS = (
    "https://www.patriarchateofalexandria.com/"
    "o-patriarchis-alexandreias-epsalle-toys-chairetismoys-stin-kinsasa/"
)
AX_KINSHASA_MARK = (
    "https://www.patriarchateofalexandria.com/"
    "thyranoixia-toy-anakainisthentos-ieroy-naoy-toy-agioy-markoy-"
    "kinsasas/"
)
AX_KINSHASA_PARISHES = (
    "https://www.patriarchateofalexandria.com/"
    "egkainia-nipiagogeioy-stin-kinsasa/"
)
AX_KANANGA_ANDREW = (
    "https://www.patriarchateofalexandria.com/"
    "chara-megali-gia-tin-orthodoxi-ierapostoli/"
)
AX_KISANGANI_CHURCHES = (
    "https://iekisangani.com/"
    "%ce%b9%ce%b5%cf%81%ce%bf%ce%af-%ce%bd%ce%b1%ce%bf%ce%af/"
)
AX_KISANGANI_PARENT = (
    "https://www.patriarchateofalexandria.com/"
    "iera-episkopi-kisangkani/"
)

RU_ROSTER = (
    "https://exarchate-africa.ru/dioceses_cat/"
    "yuzhno-afrikanskaya-eparhiya/"
)
RU_ROSTER_EN = (
    "https://exarchate-africa.ru/en/dioceses_cat/"
    "south-african-diocese/"
)
RU_RAPHAEL = (
    "https://exarchate-africa.ru/novosti/"
    "provedeny-otdelochnye-raboty-vo-vremennom-hrame-arhangela-rafaila-"
    "v-stolicze-dr-kongo/"
)
RU_EASTER = (
    "https://exarchate-africa.ru/fotoalbomy/"
    "veruyushhie-v-demokraticheskoj-respublike-kongo-vstretili-svetloe-"
    "hristovo-voskresenie/"
)
RU_MOSES = (
    "https://exarchate-africa.ru/novosti/"
    "v-velikuyu-subbotu-na-prihode-prepodobnogo-moiseya-murina-v-dr-"
    "kongo-krestilis-11-chelovek/"
)
RU_TENKE_CONSTRUCTION = (
    "https://exarchate-africa.ru/novosti/"
    "sostoyalos-osvyashhenie-zakladnogo-kamnya-v-osnovanie-hrama-"
    "svyatitelya-nikolaya-chudotvorcza-na-yuge-dr-kongo/"
)
RU_HUMANITARIAN = (
    "https://exarchate-africa.ru/novosti/"
    "na-prihodah-russkoj-pravoslavnoj-czerkvi-v-demokraticheskoj-"
    "respublike-kongo-prohodit-gumanitarnaya-akcziya/"
)
RU_SOUTHERN_VISIT = (
    "https://exarchate-africa.ru/novosti/"
    "blagochinnyj-prihodov-v-dr-kongo-sovershaet-poezdku-po-obshhinam-"
    "na-yuge-strany/"
)
RU_GEORGE_CONSTRUCTION = (
    "https://exarchate-africa.ru/novosti/"
    "osvyashhen-zakladnoj-kamen-v-osnovanie-budushhego-hrama-v-chest-"
    "velikomuchenika-georgiya-v-dr-kongo/"
)
RU_PANTELEIMON = (
    "https://exarchate-africa.ru/novosti/"
    "prestolnyj-prazdnik-otmetili-na-prihode-velikomuchenika-"
    "panteleimona-v-dr-kongo-2/"
)
RU_VLADIMIR = (
    "https://exarchate-africa.ru/novosti/"
    "okazana-prodovolstvennaya-pomoshh-pravoslavnym-veruyushhim-v-"
    "kolvezi-dr-kongo/"
)
RU_CATHERINE = (
    "https://exarchate-africa.ru/novosti/"
    "svyashhennik-v-dr-kongo-sovershil-missionerskuyu-poezdku-v-"
    "provincziyu-verhnyaya-katanga-na-yuge-strany/"
)


def row(row_id, parent, kind, rank, name, local, sources, seat=None,
        emails=None, phones=None, contact_sources=None):
    has_contacts = bool(emails or phones)
    return {
        "id": row_id,
        "parent": parent,
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "CD",
        "sources": sources,
        "emails": emails,
        "phones": phones,
        "contact_sources": contact_sources if has_contacts else None,
        "contact_checked": CHECKED if has_contacts else None,
    }


AX_KINSHASA_ROWS = [
    row(
        "cd-ax-kinshasa-nicholas",
        "ax-kinshasa",
        "parish",
        "Metropolitan Church",
        "Saint Nicholas Metropolitan Church of the Hellenic Community of Kinshasa",
        (
            "Ιερός Μητροπολιτικός Ναός του Αγίου Νικολάου της "
            "Ελληνικής Κοινότητας Κινσάσας"
        ),
        [AX_KINSHASA_NICHOLAS],
        "Kinshasa",
    ),
    row(
        "cd-ax-kinshasa-mark",
        "ax-kinshasa",
        "parish",
        "Church",
        "Saint Mark Church in Kinshasa",
        "Ιερός Ναός Αγίου Μάρκου Κινσάσας",
        [AX_KINSHASA_MARK],
        "Kinshasa",
    ),
    row(
        "cd-ax-kinshasa-archangels",
        "ax-kinshasa",
        "parish",
        "Parish",
        "Holy Archangels Parish in Kinshasa",
        "Ενορία των Αρχαγγέλων στην Κινσάσα",
        [AX_KINSHASA_PARISHES],
        "Kinshasa",
    ),
    row(
        "cd-ax-kinshasa-axion-esti",
        "ax-kinshasa",
        "parish",
        "Parish",
        "Panagia Axion Esti Parish in Kinshasa",
        'Ενορία της Παναγίας "Άξιον Εστί"',
        [AX_KINSHASA_PARISHES],
        "Kinshasa",
    ),
]

AX_KANANGA_ROWS = [
    row(
        "cd-ax-kananga-andrew",
        "ax-kananga",
        "parish",
        "Church",
        "Saint Andrew Church in Kananga",
        "Ιερός Ναός του Αγίου Ανδρέου",
        [AX_KANANGA_ANDREW],
        "Kananga",
    ),
]

AX_KISANGANI_ROWS = [
    row(
        "cd-ax-kisangani-annunciation",
        "ax-kisangani",
        "parish",
        "Church",
        "Annunciation of the Theotokos Church in Kisangani",
        "Ιερός Ναός Ευαγγελισμού της Θεοτόκου",
        [AX_KISANGANI_CHURCHES, AX_KISANGANI_PARENT],
        "Kisangani",
    ),
    row(
        "cd-ax-bunia-nicholas",
        "ax-kisangani",
        "parish",
        "Church",
        "Saint Nicholas Church in Bunia",
        "Ιερός Ναός Αγίου Νικολάου",
        [AX_KISANGANI_CHURCHES, AX_KISANGANI_PARENT],
        "Bunia",
    ),
    row(
        "cd-ax-isiro-demetrius",
        "ax-kisangani",
        "parish",
        "Church",
        "Saint Demetrius Church in Isiro",
        "Ιερός Ναός Αγίου Δημητρίου",
        [AX_KISANGANI_CHURCHES, AX_KISANGANI_PARENT],
        "Isiro",
    ),
    row(
        "cd-ax-lake-albert-athanasius-lazarus",
        "ax-kisangani",
        "parish",
        "Church",
        "Saints Athanasius and Lazarus Church at Lake Albert",
        "Ιερός Ναός Αγίου Αθανασίου & Αγίου Λαζάρου",
        [AX_KISANGANI_CHURCHES, AX_KISANGANI_PARENT],
        "Lake Albert",
    ),
]

RU_ROWS = [
    row(
        "cd-ru-kinshasa-deanery",
        "ru-south-africa",
        "diocese",
        "Deanery",
        "Deanery of Kinshasa in the Democratic Republic of the Congo",
        "Благочиние Киншасы Демократической Республики Конго",
        [RU_ROSTER],
        emails=["nicolasmusoya@gmail.com"],
        contact_sources=[RU_ROSTER_EN, RU_ROSTER],
    ),
    row(
        "cd-ru-southern-deanery",
        "ru-south-africa",
        "diocese",
        "Deanery",
        "Southern Deanery of the Democratic Republic of the Congo",
        "Южное благочиние Демократической Республики Конго",
        [RU_ROSTER],
        emails=["nicolasmusoya@gmail.com"],
        contact_sources=[RU_ROSTER_EN, RU_ROSTER],
    ),
    row(
        "cd-ru-kinshasa-raphael",
        "ru-south-africa",
        "parish",
        "Parish",
        "Parish of the Archangel Raphael in Kinshasa",
        "Приход Архангела Рафаила в г. Киншаса",
        [RU_RAPHAEL, RU_ROSTER],
        "Kinshasa",
    ),
    row(
        "cd-ru-kinshasa-andrew",
        "ru-south-africa",
        "parish",
        "Parish",
        "Parish of the Apostle Andrew in Kinshasa",
        "Приход апостола Андрея в Киншасе",
        [RU_EASTER, RU_ROSTER],
        "Kinshasa",
    ),
    row(
        "cd-ru-kikwit-moses-black",
        "ru-south-africa",
        "parish",
        "Parish",
        "Parish of Saint Moses the Black in Kikwit",
        "Приход преподобного Моисея Мурина в с. Киквите",
        [RU_MOSES, RU_ROSTER],
        "Kikwit, Kwilu Province",
    ),
    row(
        "cd-ru-tenke-nicholas",
        "ru-south-africa",
        "parish",
        "Church Under Construction",
        "Saint Nicholas the Wonderworker Church Under Construction in Tenke",
        "Приход святителя Николая Чудотворца в с. Тенке",
        [RU_ROSTER, RU_TENKE_CONSTRUCTION, RU_HUMANITARIAN],
        "Tenke, Lualaba Province",
        emails=["nicolasmusoya@gmail.com"],
        contact_sources=[RU_ROSTER_EN, RU_ROSTER],
    ),
    row(
        "cd-ru-luena-nicholas",
        "ru-south-africa",
        "parish",
        "Parish",
        "Parish of Saint Nicholas the Wonderworker in Luena",
        "Приход святителя Николая Чудотворца в с. Луена",
        [RU_SOUTHERN_VISIT, RU_ROSTER],
        "Luena, Haut-Lomami Province",
    ),
    row(
        "cd-ru-katala-george",
        "ru-south-africa",
        "parish",
        "Church Under Construction",
        "Great Martyr George the Victory-Bearer Church Under Construction in Katala",
        "Приход великомученика Георгия Победоносца в с. Катала",
        [RU_SOUTHERN_VISIT, RU_GEORGE_CONSTRUCTION],
        "Katala, Haut-Lomami Province",
    ),
    row(
        "cd-ru-fungurume-panteleimon",
        "ru-south-africa",
        "parish",
        "Parish",
        "Parish of the Great Martyr Panteleimon in Fungurume",
        "Приход великомученика Пантелеимона в г. Фунгуреме",
        [RU_PANTELEIMON, RU_ROSTER],
        "Fungurume, Lualaba Province",
    ),
    row(
        "cd-ru-kolwezi-vladimir",
        "ru-south-africa",
        "parish",
        "Parish",
        "Parish of Equal-to-the-Apostles Prince Vladimir in Kolwezi",
        "Приход равноапостольного князя Владимира в г. Колвези",
        [RU_VLADIMIR, RU_ROSTER],
        "Kolwezi, Lualaba Province",
    ),
    row(
        "cd-ru-kazumba-catherine",
        "ru-south-africa",
        "parish",
        "Parish",
        "Parish of the Great Martyr Catherine in Kazumba",
        "Приход великомученицы Екатерины в с. Казумба",
        [RU_CATHERINE, RU_ROSTER],
        "Kazumba, Haut-Katanga Province",
    ),
    row(
        "cd-ru-uvira-peter-paul",
        "ru-south-africa",
        "parish",
        "Parish",
        "Parish of the Holy Chief Apostles Peter and Paul in Uvira",
        "Приход первоверховных апостолов Петра и Павла в с. Увира",
        [RU_HUMANITARIAN, RU_EASTER, RU_ROSTER],
        "Uvira, South Kivu Province",
    ),
]

_KINSHASA_VISITOR_UPDATES = {'cd-ax-kinshasa-nicholas': {'address': ['87 boulevard du 30 Juin',
                                         'Kinshasa, République démocratique du Congo'],
                             'sources': ['https://www.patriarchateofalexandria.com/o-patriarchis-alexandreias-epsalle-toys-chairetismoys-stin-kinsasa/',
                                         'https://orthodox-world.org/en/i/27372/democratic-republic-of-congo/kinshasa/kinshasa/cathedral/st.-nicholas-metropolitan-cathedral'],
                             'checked': '2026-12-16'},
 'cd-ax-kinshasa-mark': {'address': ["Avenue de l'Université, quartier Mososo, commune de "
                                     'Limete',
                                     'Kinshasa, République démocratique du Congo'],
                         'sources': ['https://www.patriarchateofalexandria.com/thyranoixia-toy-anakainisthentos-ieroy-naoy-toy-agioy-markoy-kinsasas/',
                                     'https://www.findglocal.com/CD/Kinshasa/804115139694195/Cercle-des-Jeunes-Chr%C3%A9tiens-Orthodoxe-du-Congo',
                                     'https://dr-congo-streets.openalfa.com/streets/avenue-de-l-universite-kalamu-kinshasa-democratic-republic-of-the-congo'],
                         'checked': '2026-12-16'}}
for _row in AX_KINSHASA_ROWS:
    _row.update(_KINSHASA_VISITOR_UPDATES.get(_row["id"], {}))


AX_KANANGA_ROWS[0].update(
    parent="cd-ax-kananga-vicariate-kananga", rank="Cathedral",
    name="Saint Andrew Cathedral in Kananga",
    local="Cathédrale Saint-André de Kananga",
    address=["Centre-ville, Kananga, République démocratique du Congo"],
    sources=['https://www.saintarchevechedekananga.com/paroisses.html',
 'https://www.saintarchevechedekananga.com/clerge.html',
 'https://www.saintarchevechedekananga.com/actualites/f%C3%8Ate-patronale-de-saint-andr%C3%89-le-protocl%C3%88te-divine-liturgie-ordination-diaconale-et-processio'],
    checked=FOLLOWUP_CHECKED,
)

AX_KANANGA_ROWS.extend([{'id': 'cd-ax-kananga-vicariate-kananga',
  'parent': 'ax-kananga',
  'country': 'CD',
  'kind': 'diocese',
  'rank': 'Vicariate',
  'name': 'Kananga Archdiocesan Vicariate',
  'local': 'Vicariat archiépiscopal de Kananga',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16'},
 {'id': 'cd-ax-kananga-vicariate-mbuji-mayi',
  'parent': 'ax-kananga',
  'country': 'CD',
  'kind': 'diocese',
  'rank': 'Vicariate',
  'name': 'Mbuji-Mayi Archdiocesan Vicariate',
  'local': 'Vicariat archiépiscopal de Mbuji-Mayi',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16'},
 {'id': 'cd-ax-kananga-vicariate-tshikapa',
  'parent': 'ax-kananga',
  'country': 'CD',
  'kind': 'diocese',
  'rank': 'Vicariate',
  'name': 'Tshikapa Archdiocesan Vicariate',
  'local': 'Vicariat archiépiscopal de Tshikapa',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16'},
 {'id': 'cd-ax-kananga-vicariate-kazumba',
  'parent': 'ax-kananga',
  'country': 'CD',
  'kind': 'diocese',
  'rank': 'Vicariate',
  'name': 'Kazumba Archdiocesan Vicariate',
  'local': 'Vicariat archiépiscopal de Kazumba',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16'},
 {'id': 'cd-ax-kananga-vicariate-mweka',
  'parent': 'ax-kananga',
  'country': 'CD',
  'kind': 'diocese',
  'rank': 'Vicariate',
  'name': 'Mweka Archdiocesan Vicariate',
  'local': 'Vicariat archiépiscopal de Mweka',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16'},
 {'id': 'cd-ax-kananga-vicariate-lomami',
  'parent': 'ax-kananga',
  'country': 'CD',
  'kind': 'diocese',
  'rank': 'Vicariate',
  'name': 'Lomami Archdiocesan Vicariate',
  'local': 'Vicariat archiépiscopal de Lomami',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16'},
 {'id': 'cd-ax-kananga-anthony-monastery',
  'parent': 'ax-kananga',
  'country': 'CD',
  'kind': 'monastery',
  'rank': 'Monastery',
  'name': 'Saint Anthony Monastery in Kananga',
  'local': 'Monastère Saint-Antoine de Kananga',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/contact.html'],
  'checked': '2026-12-16',
  'seat': 'Kananga',
  'address': ["Enceinte de l'Archevêché, R4 avenue de Moulin, quartier Tshinsambi, Kananga, "
              'République démocratique du Congo']},
 {'id': 'cd-ax-lukonga-paisios-convent',
  'parent': 'ax-kananga',
  'country': 'CD',
  'kind': 'monastery',
  'rank': 'Monastery',
  'name': 'Saint Paisios Convent in Lukonga',
  'local': 'Monastère féminin Saint-Païssios de Lukonga',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/actualites/divine-liturgie-archi%C3%89piscopale-au-monast%C3%88re-f%C3%89minin-saint-pa%C3%8Fssios-de-lukonga'],
  'checked': '2026-12-16',
  'seat': 'Lukonga',
  'address': ['Lukonga, Kananga, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-kananga-ascension',
  'parent': 'cd-ax-kananga-vicariate-kananga',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Ascension of the Lord Parish in Kananga',
  'local': 'Paroisse Ascension du Seigneur de Kananga',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Kananga',
  'address': ['Centre-ville, Kananga, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-lukonga-hagia-sophia',
  'parent': 'cd-ax-kananga-vicariate-kananga',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Holy Wisdom Parish in Lukonga',
  'local': 'Paroisse Sainte-Sophie de Lukonga',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Lukonga',
  'address': ['Lukonga, Kananga, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-nganza-paisios',
  'parent': 'cd-ax-kananga-vicariate-kananga',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Paisios Parish in Nganza',
  'local': 'Paroisse Saint-Païssios de Nganza',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Nganza',
  'address': ['Nganza, Kananga, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-kananga-annunciation',
  'parent': 'cd-ax-kananga-vicariate-kananga',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Annunciation of the Theotokos Parish in Kananga II',
  'local': 'Paroisse Annonciation de la Vierge de Kananga II',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html',
              'https://www.orthodoxianewsagency.gr/patriarxeia/patriarxio_aleksandrias/ta-egkainia-tou-ierou-naou-tou-eyaggelismou-stin-kanangka-telese-o-patriarxis-aleksandreias/'],
  'checked': '2026-12-16',
  'seat': 'Kananga',
  'address': ['Kananga II, Kananga, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-kananga-efo-apostle-philip',
  'parent': 'cd-ax-kananga-vicariate-kananga',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Holy Apostle Philip Parish in EFO, Kananga',
  'local': 'Paroisse Saint-Apôtre-Philippe de EFO, Kananga',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Kananga',
  'address': ['EFO, Kananga, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-tshilumba-life-giving-spring',
  'parent': 'cd-ax-kananga-vicariate-kananga',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Life-Giving Spring Parish in Tshilumba',
  'local': 'Paroisse Source de Vie de Tshilumba',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Tshilumba',
  'address': ['Tshilumba, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-bena-mande-all-saints-africa',
  'parent': 'cd-ax-kananga-vicariate-kananga',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'All Saints of Africa Parish in Bena Mande',
  'local': "Paroisse Tous-les-Saints-d'Afrique de Bena Mande",
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Bena Mande',
  'address': ['Bena Mande, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-mbala-dormition',
  'parent': 'cd-ax-kananga-vicariate-kananga',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Dormition of the Theotokos Parish in Mbala',
  'local': 'Paroisse Dormition de la Vierge Marie de Mbala',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Mbala',
  'address': ['Mbala, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-bena-leka-nicholas',
  'parent': 'cd-ax-kananga-vicariate-kananga',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Nicholas Parish in Bena Leka',
  'local': 'Paroisse Saint-Nicolas de Bena Leka',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Bena Leka',
  'address': ['Bena Leka, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-dibaya-basil',
  'parent': 'cd-ax-kananga-vicariate-kananga',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Basil the Great Parish in Dibaya',
  'local': 'Paroisse Saint-Basile-le-Grand de Dibaya',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Dibaya',
  'address': ['Dibaya, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-dimbelenge-transfiguration',
  'parent': 'cd-ax-kananga-vicariate-kananga',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Transfiguration of the Lord Parish in Dimbelenge',
  'local': 'Paroisse Transfiguration de Dimbelenge',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Dimbelenge',
  'address': ['Dimbelenge, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-demba-parish',
  'parent': 'cd-ax-kananga-vicariate-kananga',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Demba Orthodox Parish',
  'local': 'Paroisse de Demba',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Demba',
  'address': ['Demba, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-mbuji-mayi-athanasius-cyril',
  'parent': 'cd-ax-kananga-vicariate-mbuji-mayi',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saints Athanasius and Cyril Parish in Mbuji-Mayi',
  'local': 'Paroisse Saints Athanase et Cyrille de Mbuji-Mayi',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Mbuji-Mayi',
  'address': ['Mbuji-Mayi, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-mwene-ditu-james',
  'parent': 'cd-ax-kananga-vicariate-mbuji-mayi',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint James Parish in Mwene-Ditu',
  'local': 'Paroisse Saint-Jacques de Mwene-Ditu',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Mwene-Ditu',
  'address': ['Mwene-Ditu, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-lukalaba-parish',
  'parent': 'cd-ax-kananga-vicariate-mbuji-mayi',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Lukalaba Orthodox Parish',
  'local': 'Paroisse de Lukalaba',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Lukalaba',
  'address': ['Lukalaba, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-bipemba-parish',
  'parent': 'cd-ax-kananga-vicariate-mbuji-mayi',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Bipemba Orthodox Parish',
  'local': 'Paroisse de Bipemba',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Bipemba',
  'address': ['Bipemba, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-luputa-catherine',
  'parent': 'cd-ax-kananga-vicariate-mbuji-mayi',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Catherine Parish in Luputa',
  'local': 'Paroisse Sainte-Catherine de Luputa',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Luputa',
  'address': ['Luputa, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-tshikapa-kele-peter-paul',
  'parent': 'cd-ax-kananga-vicariate-tshikapa',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Holy Apostles Peter and Paul Parish in Kele, Tshikapa',
  'local': 'Paroisse Saints Apôtres Pierre et Paul de Kele, Tshikapa',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Tshikapa',
  'address': ['Kele, Tshikapa, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-tshikapa-kanzala-john-chrysostom',
  'parent': 'cd-ax-kananga-vicariate-tshikapa',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint John Chrysostom Parish in Kanzala, Tshikapa',
  'local': 'Paroisse Saint-Jean-Chrysostome de Kanzala, Tshikapa',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Tshikapa',
  'address': ['Kanzala, Tshikapa, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-diboko-panteleimon',
  'parent': 'cd-ax-kananga-vicariate-tshikapa',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Panteleimon Parish in Diboko',
  'local': 'Paroisse Saint-Pantéléïmon de Diboko',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Diboko',
  'address': ['Diboko, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-kafuba-nicholas',
  'parent': 'cd-ax-kananga-vicariate-kazumba',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Nicholas Parish in Kafuba',
  'local': 'Paroisse Saint-Nicolas de Kafuba',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Kafuba',
  'address': ['Kafuba, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-luiza-nectarius',
  'parent': 'cd-ax-kananga-vicariate-kazumba',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Nectarius Parish in Luiza',
  'local': 'Paroisse Saint-Nectaire de Luiza',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Luiza',
  'address': ['Luiza, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-mikalayi-elijah',
  'parent': 'cd-ax-kananga-vicariate-kazumba',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Elijah Parish in Mikalayi',
  'local': 'Paroisse Saint-Élie de Mikalayi',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Mikalayi',
  'address': ['Mikalayi, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-tshitadi-mark',
  'parent': 'cd-ax-kananga-vicariate-kazumba',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Mark Parish in Tshitadi',
  'local': 'Paroisse Saint-Marc de Tshitadi',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Tshitadi',
  'address': ['Tshitadi, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-matamba-barbara',
  'parent': 'cd-ax-kananga-vicariate-kazumba',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Barbara Parish in Matamba',
  'local': 'Paroisse Sainte-Barbara de Matamba',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html',
              'https://www.saintarchevechedekananga.com/actualites/divine-liturgie-archi%C3%89piscopale-%C3%80-matamba-%C3%80-l-occasion-de-la-f%C3%AAte-de-sainte-barbara'],
  'checked': '2026-12-16',
  'seat': 'Matamba',
  'address': ['Matamba, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-bilomba-annunciation',
  'parent': 'cd-ax-kananga-vicariate-kazumba',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Annunciation of the Theotokos Parish in Bilomba',
  'local': 'Paroisse Annonciation de la Vierge de Bilomba',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Bilomba',
  'address': ['Bilomba, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-ndekesha-constantine-helen',
  'parent': 'cd-ax-kananga-vicariate-kazumba',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saints Constantine and Helen Parish in Ndekesha',
  'local': 'Paroisse Saints Constantin et Hélène de Ndekesha',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Ndekesha',
  'address': ['Ndekesha, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-luambo-parish',
  'parent': 'cd-ax-kananga-vicariate-kazumba',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Luambo Orthodox Parish',
  'local': 'Paroisse de Luambo',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Luambo',
  'address': ['Luambo, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-mweka-george',
  'parent': 'cd-ax-kananga-vicariate-mweka',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint George Parish in Mweka',
  'local': 'Paroisse Saint-Georges de Mweka',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Mweka',
  'address': ['Mweka, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-sankuru-euthymius-new',
  'parent': 'cd-ax-kananga-vicariate-mweka',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Euthymius the New Parish in Sankuru',
  'local': 'Paroisse Saint-Euthyme-le-Nouveau de Sankuru',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Sankuru',
  'address': ['Sankuru, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-luebo-panteleimon',
  'parent': 'cd-ax-kananga-vicariate-mweka',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Panteleimon Parish in Luebo',
  'local': 'Paroisse Saint-Pantéléïmon de Luebo',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Luebo',
  'address': ['Luebo, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-ilebo-twelve-apostles',
  'parent': 'cd-ax-kananga-vicariate-mweka',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Holy Twelve Apostles Parish in Ilebo',
  'local': 'Paroisse Saints Douze Apôtres de Ilebo',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Ilebo',
  'address': ['Ilebo, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-benedibele-parish',
  'parent': 'cd-ax-kananga-vicariate-mweka',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Benedibele Orthodox Parish',
  'local': 'Paroisse de Benedibele',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Benedibele',
  'address': ['Benedibele, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-monyu-parish',
  'parent': 'cd-ax-kananga-vicariate-mweka',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Monyu Orthodox Parish',
  'local': 'Paroisse de Monyu',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Monyu',
  'address': ['Monyu, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-dekese-parish',
  'parent': 'cd-ax-kananga-vicariate-mweka',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Dekese Orthodox Parish',
  'local': 'Paroisse de Dekese',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Dekese',
  'address': ['Dekese, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-tshitala-parish',
  'parent': 'cd-ax-kananga-vicariate-mweka',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Tshitala Orthodox Parish',
  'local': 'Paroisse de Tshitala',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Tshitala',
  'address': ['Tshitala, République démocratique du Congo']},
 {'id': 'cd-ax-kasai-kabinda-holy-trinity',
  'parent': 'cd-ax-kananga-vicariate-lomami',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Holy Trinity Parish in Kabinda',
  'local': 'Paroisse Sainte-Trinité de Kabinda',
  'sources': ['https://www.saintarchevechedekananga.com/paroisses.html',
              'https://www.saintarchevechedekananga.com/clerge.html'],
  'checked': '2026-12-16',
  'seat': 'Kabinda',
  'address': ['Kabinda, République démocratique du Congo']}])

AX_GOMA_ROWS = [{'id': 'cd-ax-goma-north-kivu-vicariate',
  'parent': 'ax-goma',
  'country': 'CD',
  'kind': 'diocese',
  'rank': 'Vicariate',
  'name': 'North Kivu Vicariate',
  'local': 'Premier Vicariat - Nord-Kivu',
  'sources': ['https://timotheosntumba.blogspot.com/2026/08/nominations-de-nouveaux-catechistes.html',
              'https://www.patriarchateofalexandria.com/archdioceses/iera-episkopi-gkomas/'],
  'checked': '2026-12-16'},
 {'id': 'cd-ax-goma-south-kivu-vicariate',
  'parent': 'ax-goma',
  'country': 'CD',
  'kind': 'diocese',
  'rank': 'Vicariate',
  'name': 'South Kivu Vicariate',
  'local': 'Deuxième Vicariat - Sud-Kivu',
  'sources': ['https://timotheosntumba.blogspot.com/2026/08/nominations-de-nouveaux-catechistes.html',
              'https://www.patriarchateofalexandria.com/archdioceses/iera-episkopi-gkomas/'],
  'checked': '2026-12-16'},
 {'id': 'cd-ax-goma-maniema-vicariate',
  'parent': 'ax-goma',
  'country': 'CD',
  'kind': 'diocese',
  'rank': 'Vicariate',
  'name': 'Maniema Vicariate',
  'local': 'Troisième Vicariat - Maniema',
  'sources': ['https://timotheosntumba.blogspot.com/2026/08/nominations-de-nouveaux-catechistes.html',
              'https://www.patriarchateofalexandria.com/archdioceses/iera-episkopi-gkomas/'],
  'checked': '2026-12-16'},
 {'id': 'cd-ax-goma-nectarius-cathedral',
  'parent': 'cd-ax-goma-north-kivu-vicariate',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Cathedral',
  'name': 'Saint Nectarius Cathedral in Goma',
  'local': 'Cathédrale Saint-Nectaire de Goma',
  'sources': ['https://www.patriarchateofalexandria.com/archdioceses/iera-episkopi-gkomas/',
              'https://timotheosntumba.blogspot.com/2026/01/programme-dactivites-au-sein-de-la.html',
              'https://www.orthodoxianewsagency.gr/patriarxeia/patriarxio_aleksandrias/i-empolemi-episkopi-gkomas-tou-kogko/'],
  'checked': '2026-12-16',
  'seat': 'Goma',
  'address': ['1 avenue Ruchagara, quartier Mugunga, commune de Karisimbi',
              'Goma, Nord-Kivu, République démocratique du Congo']},
 {'id': 'cd-ax-goma-paisios',
  'parent': 'cd-ax-goma-north-kivu-vicariate',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Paisios Parish in Goma',
  'local': 'Paroisse Saint-Païssios de Goma',
  'sources': ['https://timotheosntumba.blogspot.com/2026/08/nominations-de-nouveaux-catechistes.html',
              'https://timotheosntumba.blogspot.com/2026/12/homelie-la-paroisse-saint-paissios-de.html',
              'https://www.orthodoxianewsagency.gr/patriarxeia/patriarxio_aleksandrias/i-empolemi-episkopi-gkomas-tou-kogko/'],
  'checked': '2026-12-16',
  'seat': 'Goma',
  'address': ['Goma, Nord-Kivu, République démocratique du Congo']},
 {'id': 'cd-ax-sake-peter-paul',
  'parent': 'cd-ax-goma-north-kivu-vicariate',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Holy Apostles Peter and Paul Parish in Sake',
  'local': 'Paroisse des Saints Apôtres Pierre et Paul de Sake',
  'sources': ['https://timotheosntumba.blogspot.com/2026/08/nominations-de-nouveaux-catechistes.html'],
  'checked': '2026-12-16',
  'seat': 'Sake',
  'address': ['Sake, territoire de Masisi, Nord-Kivu, République démocratique du Congo']},
 {'id': 'cd-ax-goma-john-merciful-convent',
  'parent': 'cd-ax-goma-north-kivu-vicariate',
  'country': 'CD',
  'kind': 'monastery',
  'rank': 'Monastery',
  'name': 'Saint John the Merciful Convent in Goma',
  'local': 'Monastère féminin Saint-Jean-le-Miséricordieux de Goma',
  'sources': ['https://timotheosntumba.blogspot.com/2026/12/la-reverende-moniale-nectaria.html',
              'https://timotheosntumba.blogspot.com/2026/10/bouillie-de-soja-et-de-mais-au-couvent.html',
              'https://www.romfea.gr/patriarxeia-ts/patriarxeio-alexandreias/74584-opseis-ekklisiastiki-zoi-gkomas'],
  'checked': '2026-12-16',
  'seat': 'Goma',
  'address': ['Goma, Nord-Kivu, République démocratique du Congo']},
 {'id': 'cd-ax-mboko-john-chrysostom',
  'parent': 'cd-ax-goma-south-kivu-vicariate',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint John Chrysostom Parish in Mboko',
  'local': 'Paroisse Saint-Jean-Chrysostome de Mboko',
  'sources': ['https://timotheosntumba.blogspot.com/2026/08/nominations-de-nouveaux-catechistes.html'],
  'checked': '2026-12-16',
  'seat': 'Mboko',
  'address': ['Mboko, territoire de Fizi, Sud-Kivu, République démocratique du Congo']},
 {'id': 'cd-ax-sanza-constantine-helen',
  'parent': 'cd-ax-goma-south-kivu-vicariate',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saints Constantine and Helen Parish in Sanza',
  'local': 'Paroisse des Saints Constantin et Hélène de Sanza',
  'sources': ['https://timotheosntumba.blogspot.com/2026/08/nominations-de-nouveaux-catechistes.html'],
  'checked': '2026-12-16',
  'seat': 'Sanza',
  'address': ['Sanza, territoire de Fizi, Sud-Kivu, République démocratique du Congo']},
 {'id': 'cd-ax-bukavu-archangel-michael',
  'parent': 'cd-ax-goma-south-kivu-vicariate',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Archangel Michael Parish in Bukavu',
  'local': 'Paroisse Saint-Michel-Archange de Bukavu',
  'sources': ['https://www.romfea.gr/patriarxeia-ts/patriarxeio-alexandreias/74584-opseis-ekklisiastiki-zoi-gkomas',
              'https://www.patriarchateofalexandria.com/archdioceses/iera-episkopi-gkomas/'],
  'checked': '2026-12-16',
  'seat': 'Bukavu',
  'address': ['Bukavu, Sud-Kivu, République démocratique du Congo']},
 {'id': 'cd-ax-uvira-basil',
  'parent': 'cd-ax-goma-south-kivu-vicariate',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Church',
  'name': 'Saint Basil Church in Uvira',
  'local': "Église Saint-Basile d'Uvira",
  'sources': ['https://www.romfea.gr/patriarxeia-ts/patriarxeio-alexandreias/74584-opseis-ekklisiastiki-zoi-gkomas',
              'https://timotheosntumba.blogspot.com/2026/01/programme-dactivites-au-sein-de-la.html'],
  'checked': '2026-12-16',
  'seat': 'Uvira',
  'address': ['Uvira, Sud-Kivu, République démocratique du Congo']},
 {'id': 'cd-ax-kamanyola-annunciation',
  'parent': 'cd-ax-goma-south-kivu-vicariate',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Annunciation of the Theotokos Parish in Kamanyola',
  'local': "Paroisse de l'Annonciation de la Mère de Dieu de Kamanyola",
  'sources': ['https://timotheosntumba.blogspot.com/2026/10/video-de-lexterieur-et-de-linterieur-de.html',
              'https://www.romfea.gr/patriarxeia-ts/patriarxeio-alexandreias/74584-opseis-ekklisiastiki-zoi-gkomas'],
  'checked': '2026-12-16',
  'seat': 'Kamanyola',
  'address': ['Kamanyola, Sud-Kivu, République démocratique du Congo']},
 {'id': 'cd-ax-baraka-demetrius',
  'parent': 'cd-ax-goma-south-kivu-vicariate',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Demetrius Parish in Baraka',
  'local': 'Paroisse Saint-Dimitrios de Baraka',
  'sources': ['https://timotheosntumba.blogspot.com/2026/10/les-images-de-la-paroisse-saint.html'],
  'checked': '2026-12-16',
  'seat': 'Baraka',
  'address': ['Baraka, Sud-Kivu, République démocratique du Congo']},
 {'id': 'cd-ax-kindu-saint-nicholas',
  'parent': 'cd-ax-goma-maniema-vicariate',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Nicholas Parish in Kindu',
  'local': 'Paroisse Saint-Nicolas de Kindu',
  'sources': ['https://timotheosntumba.blogspot.com/2026/08/nominations-de-nouveaux-catechistes.html'],
  'checked': '2026-12-16',
  'seat': 'Kindu',
  'address': ['Kindu, Maniema, République démocratique du Congo']}]

AX_KATANGA_ROWS = [{'id': 'cd-ax-lubumbashi-annunciation-cathedral',
  'parent': 'ax-katanga',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Cathedral',
  'name': 'Annunciation of the Theotokos Cathedral in Lubumbashi',
  'local': "Cathédrale de l'Annonciation de la Mère de Dieu de Lubumbashi",
  'sources': ['https://www.patriarchateofalexandria.com/ierapostoliki-apodimia-toy-mak-patriarchoy-alexandreias-sto-loympoympasi-toy-kongko/?print=print',
              'https://www.patriarchateofalexandria.com/archdioceses/iera-mitropoli-katangkas/',
              'https://www.openscience.fr/IMG/pdf/iste_std24v4n1_10.pdf#page=15'],
  'checked': '2026-12-16',
  'seat': 'Lubumbashi',
  'address': ['Quartier Kiwele, Lubumbashi, Haut-Katanga, République démocratique du Congo']},
 {'id': 'cd-ax-kolwezi-nicholas',
  'parent': 'ax-katanga',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Church',
  'name': 'Saint Nicholas Church in Kolwezi',
  'local': 'Église Saint-Nicolas de Kolwezi',
  'sources': ['https://www.patriarchateofalexandria.com/proigiasmeni-theia-leitoyrgia-apo-tin-athm-sto-koloyezi/',
              'https://www.romfea.gr/patriarxeia-ts/patriarxeio-alexandreias/78244-onomastiria-episkopou-konstantianis-kosma',
              'https://www.patriarchateofalexandria.com/archdioceses/iera-mitropoli-katangkas/'],
  'checked': '2026-12-16',
  'seat': 'Kolwezi',
  'address': ['Centre missionnaire orthodoxe, Kolwezi, Lualaba, République démocratique du '
              'Congo']},
 {'id': 'cd-ax-luilu-saint-kyriaki',
  'parent': 'ax-katanga',
  'country': 'CD',
  'kind': 'parish',
  'rank': 'Parish',
  'name': 'Saint Kyriaki Parish in Luilu',
  'local': 'Paroisse Sainte-Kyriaki de Luilu',
  'sources': ['https://www.orthodoxianewsagency.gr/patriarxeia/patriarxio_aleksandrias/i-kyriaki-st-matthaiou-stin-i-m-katangkas/',
              'https://www.patriarchateofalexandria.com/archdioceses/iera-mitropoli-katangkas/'],
  'checked': '2026-12-16',
  'seat': 'Luilu, Kolwezi',
  'address': ['Luilu, Kolwezi, Lualaba, République démocratique du Congo']}]

ROWS = {
    "ax-kinshasa": AX_KINSHASA_ROWS,
    "ax-kananga": AX_KANANGA_ROWS,
    "ax-katanga": AX_KATANGA_ROWS,
    "ax-goma": AX_GOMA_ROWS,
    "ax-kisangani": AX_KISANGANI_ROWS,
    "ru-south-africa": RU_ROWS,
}
EXPECTED = {
    "ax-kinshasa": 4,
    "ax-kananga": 46,
    "ax-katanga": 3,
    "ax-goma": 14,
    "ax-kisangani": 4,
    "ru-south-africa": 12,
}
EXPECTED_TOTAL = 83
EXPECTED_RUSSIAN_PARISHES = 10
EXPECTED_RUSSIAN_DEANERIES = 2
EXPECTED_DIRECT_CONTACT_ROWS = 3
EXPECTED_EMAIL_INSTANCES = 3
EXPECTED_PHONE_INSTANCES = 0
ALLOWED_RANKS = {
    "Church", "Parish", "Metropolitan Church",
    "Church Under Construction", "Deanery", "Cathedral", "Monastery", "Vicariate",
}
ENGLISH_NAMES = {
    item["id"]: item["name"]
    for source_rows in ROWS.values()
    for item in source_rows
}
ENGLISH_SEATS = {
    item["seat"]: item["seat"]
    for source_rows in ROWS.values()
    for item in source_rows
    if item.get("seat")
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
    rendered = json.dumps(item, ensure_ascii=False)
    if any(mark in rendered for mark in (
            "\u2013", "\u2014", "\ufffd", "\u2018", "\u2019",
            "\u201c", "\u201d")):
        raise ValueError("%s carries forbidden punctuation or encoding" %
                         item.get("id"))
    return item


def validate_row(item, allowed_parents):
    row_id = item.get("id")
    if not row_id or not re.fullmatch(r"[a-z0-9-]+", row_id):
        raise ValueError("invalid or missing id: %s" % row_id)
    if item.get("parent") not in allowed_parents or item.get("parent") == row_id:
        raise ValueError("%s hangs off the wrong parent" % row_id)
    if item.get("country") != "CD":
        raise ValueError("%s is outside Congo-Kinshasa" % row_id)
    rank = item.get("rank")
    if rank not in ALLOWED_RANKS:
        raise ValueError("%s has an unsupported rank" % row_id)
    expected_kind = {"Deanery": "diocese", "Vicariate": "diocese", "Monastery": "monastery"}.get(rank, "parish")
    if item.get("kind") != expected_kind:
        raise ValueError("%s has an unsupported kind" % row_id)
    if not item.get("name") or not item.get("local"):
        raise ValueError("%s lacks a usable name" % row_id)
    emails = item.get("emails") or []
    phones = item.get("phones") or []
    has_contacts = bool(emails or phones)
    contact_sources = item.get("contact_sources") or []
    if has_contacts:
        if item.get("contact_checked") != item.get("checked"):
            raise ValueError("%s has a stale contact check date" % row_id)
        if not contact_sources or len(contact_sources) > 3:
            raise ValueError("%s has invalid contact sources" % row_id)
        if not all(str(url).startswith("https://")
                   for url in contact_sources):
            raise ValueError("%s has a non-HTTPS contact source" % row_id)
        if any(not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email)
               for email in emails):
            raise ValueError("%s has an invalid email" % row_id)
        if any(not isinstance(phone, str) or not phone.strip()
               for phone in phones):
            raise ValueError("%s has an invalid phone" % row_id)
    elif contact_sources or item.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" % row_id)


def build():
    payloads = {}
    seen = set(ROWS)
    total = 0
    for branch_parent, source_rows in ROWS.items():
        rows = []
        allowed_parents = {branch_parent} | {
            source["id"] for source in source_rows
            if source["rank"] == "Vicariate" and source["parent"] == branch_parent
        }
        for source in source_rows:
            item = clean(source)
            row_id = item.get("id")
            if row_id in seen:
                raise ValueError("duplicate id: %s" % row_id)
            validate_row(item, allowed_parents)
            seen.add(row_id)
            rows.append(item)
        if len(rows) != EXPECTED[branch_parent]:
            raise ValueError("%s must publish exactly %d rows" %
                             (branch_parent, EXPECTED[branch_parent]))
        total += len(rows)
        payloads[branch_parent] = {
            "v": 1,
            "parent": branch_parent,
            "country": "CD",
            "rows": rows,
        }
    if total != EXPECTED_TOTAL:
        raise ValueError("Congo-Kinshasa must publish exactly %d rows" %
                         EXPECTED_TOTAL)
    if sum(item["kind"] == "parish" for item in RU_ROWS) != \
            EXPECTED_RUSSIAN_PARISHES:
        raise ValueError("Congo-Kinshasa Russian parish total is out of sync")
    if sum(item["rank"] == "Deanery" for item in RU_ROWS) != \
            EXPECTED_RUSSIAN_DEANERIES:
        raise ValueError("Congo-Kinshasa Russian deanery total is out of sync")
    all_rows = [item for payload in payloads.values()
                for item in payload["rows"]]
    if sum(bool(item.get("emails") or item.get("phones"))
           for item in all_rows) != EXPECTED_DIRECT_CONTACT_ROWS:
        raise ValueError("Congo-Kinshasa contact row total is out of sync")
    if sum(len(item.get("emails") or []) for item in all_rows) != \
            EXPECTED_EMAIL_INSTANCES:
        raise ValueError("Congo-Kinshasa email total is out of sync")
    if sum(len(item.get("phones") or []) for item in all_rows) != \
            EXPECTED_PHONE_INSTANCES:
        raise ValueError("Congo-Kinshasa phone total is out of sync")
    if set(ENGLISH_NAMES) != seen - set(ROWS):
        raise ValueError("Congo-Kinshasa English name map is out of sync")
    return payloads


def validate_candidate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if ledger.get("v") != 1 or ledger.get("country") != "CD":
        raise ValueError("Congo-Kinshasa candidate ledger has the wrong schema")
    if ledger.get("checked") != FOLLOWUP_CHECKED:
        raise ValueError("Congo-Kinshasa ledger check date is out of sync")
    summary = ledger.get("published_summary") or {}
    expected_summary = {
        "existing_alexandrian_parents": 5,
        **EXPECTED,
        "russian_named_deaneries": 2,
        "russian_named_parishes": 10,
        "russian_roster_total_parishes": 19,
        "russian_aggregate_only_remainder": 9,
        "new_subordinate_bodies": EXPECTED_TOTAL,
    }
    if summary != expected_summary:
        raise ValueError("Congo-Kinshasa ledger totals are out of sync")
    required_lists = (
        "candidates", "dedupe_notes", "official_jurisdiction_audit",
        "exclusions",
    )
    for key in required_lists:
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Congo-Kinshasa ledger lacks %s" % key)
    candidate_ids = []
    for item in ledger["candidates"]:
        candidate_id = item.get("candidate_id")
        if not candidate_id or not re.fullmatch(r"[a-z0-9-]+", candidate_id):
            raise ValueError("candidate ledger carries an invalid id")
        if item.get("country") != "CD":
            raise ValueError("%s is outside Congo-Kinshasa" % candidate_id)
        candidate_ids.append(candidate_id)
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Congo-Kinshasa ledger has duplicate ids")
    for section in required_lists:
        for item in ledger[section]:
            sources = item.get("sources") or []
            if not sources or len(sources) > 3:
                raise ValueError(
                    "Congo-Kinshasa ledger item must cite one to three sources"
                )
            if not all(str(url).startswith("https://") for url in sources):
                raise ValueError("Congo-Kinshasa ledger has a non-HTTPS source")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in ("\u2013", "\u2014", "\ufffd")):
        raise ValueError("Congo-Kinshasa ledger has forbidden punctuation")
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
        print("directory Congo-Kinshasa: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print(
            "Congo-Kinshasa: %d current subordinate bodies, including 2 Russian "
            "deaneries and 10 named Russian parishes" % EXPECTED_TOTAL
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
