#!/usr/bin/env python3
"""Current officially named Eastern Orthodox bodies in Uganda.

The Alexandrian rows cover the Diocese of Mbarara and twenty-four worship bodies
in four dioceses. The Russian records include three Moscow Exarchate
deaneries, sixteen individually reconciled parishes or mission bodies, and
three separately documented church construction sites. The live Moscow
roster reports twenty-six parishes; the unresolved identities remain in
the companion candidate ledger.

    python tools/directory_uganda.py --check
    python tools/directory_uganda.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path


CHECKED = "2026-11-15"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "uganda.json"

AX_KAMPALA = (
    "https://www.patriarchateofalexandria.com/archdioceses/"
    "iera-mitropoli-kampalas/"
)
AX_UGANDA_OFFICIAL = "https://x.com/Orthodox_ug"
AX_MBARARA_CURRENT = (
    "https://x.com/Orthodox_ug/status/2093285485439270973"
)
AX_NICHOLAS_CURRENT = (
    "https://x.com/Orthodox_ug/status/2094854455694967099"
)

RU_ROSTER_EN = (
    "https://exarchate-africa.ru/en/dioceses_cat/"
    "south-african-diocese/"
)
RU_ROSTER_RU = (
    "https://exarchate-africa.ru/dioceses_cat/"
    "yuzhno-afrikanskaya-eparhiya/"
)
RU_DEANERIES = (
    "https://exarchate-africa.ru/novosti/"
    "sostoyalos-sobranie-blagochinnyh-czerkovnyh-okrugov-ugandy/"
)
RU_TOUR = (
    "https://exarchate-africa.ru/novosti/"
    "zavershilas-poezdka-patriarshego-ekzarha-afriki-v-ugandu/"
)
RU_ALEXIS = (
    "https://exarchate-africa.ru/novosti/"
    "v-nedelyu-26-yu-po-pyatidesyatnicze-mitropolit-konstantin-sovershil-"
    "liturgiyu-na-prihode-svyatitelya-aleksiya-v-ugande/"
)
RU_CENTRAL_MISSION = (
    "https://exarchate-africa.ru/novosti/"
    "obrazovatelnaya-missiya-duhovno-prosvetitelskogo-czentra-apostola-"
    "marka-prodolzhaetsya-v-ugande/"
)
RU_SOPHIA = (
    "https://exarchate-africa.ru/novosti/"
    "v-prazdnik-svyatoj-troiczy-na-prihode-mucheniczy-sofii-v-ugande-"
    "krestilis-15-chelovek/"
)
RU_VLADIMIR = (
    "https://exarchate-africa.ru/novosti/"
    "sostoyalos-sobranie-duhovenstva-czentralnogo-blagochiniya-v-ugande/"
)
RU_JOHN = (
    "https://exarchate-africa.ru/novosti/"
    "v-missionerskom-czentre-svyatitelya-ioanna-shanhajskogo-v-ugande-"
    "otsluzhen-moleben-na-nachalo-uchebnogo-goda-2/"
)
RU_JOHN_CONSTRUCTION = (
    "https://exarchate-africa.ru/novosti/"
    "v-den-pamyati-treh-vselenskih-svyatitelej-sovershena-liturgiya-na-"
    "prihode-svyatitelya-ioanna-shanhajskogo-v-ugande/"
)
RU_RUBAARE = (
    "https://exarchate-africa.ru/novosti/"
    "v-vostochnom-blagochinii-ugandy-proshlo-sobranie-duhovenstva-i-"
    "prihozhan/"
)
RU_TRINITY = (
    "https://exarchate-africa.ru/novosti/"
    "v-velikuyu-subbotu-na-zapade-ugandy-tainstvo-kreshheniya-prinyali-"
    "dvadczat-chelovek/"
)
RU_TRINITY_BUILT = (
    "https://exarchate-africa.ru/novosti/"
    "na-vostoke-ugandy-vozveden-hram-v-chest-svyatoj-troiczy/"
)
RU_CATHERINE = (
    "https://exarchate-africa.ru/novosti/"
    "odinnadczat-mestnyh-zhitelej-kreshheny-v-vostochnoj-ugande/"
)
RU_ANTHONY = (
    "https://exarchate-africa.ru/novosti/"
    "shest-chelovek-na-prihode-prepodobnogo-antoniya-velikogo-v-ugande-"
    "proshli-chin-oglasheniya/"
)
RU_PATRICK = (
    "https://exarchate-africa.ru/novosti/"
    "na-vostoke-ugandy-55-mestnyh-zhitelej-prinyali-tainstvo-kreshheniya/"
)
RU_APOSTLE_PETER = (
    "https://exarchate-africa.ru/novosti/"
    "v-prazdnik-rozhdestva-presvyatoj-bogorodiczy-v-ugande-soversheny-"
    "tainstva-kreshheniya-i-braka/"
)
RU_TRANSFIGURATION = (
    "https://exarchate-africa.ru/novosti/"
    "v-missionerskom-czentre-svyatitelya-ioanna-shanhajskogo-v-ugande-"
    "kreshheny-32-mestnyh-zhitelya/"
)
RU_LIFE_SPRING = (
    "https://exarchate-africa.ru/novosti/"
    "desyat-zhitelej-na-severe-ugandy-prinyali-tainstvo-kreshheniya/"
)
RU_LIFE_SPRING_CURRENT = (
    "https://exarchate-africa.ru/novosti/"
    "delegacziya-duhovno-prosvetitelskogo-czentra-ekzarhata-posetila-"
    "severnoe-blagochinie-ugandy/"
)
RU_ANNUNCIATION = (
    "https://exarchate-africa.ru/novosti/"
    "v-prazdnik-uspeniya-presvyatoj-bogorodiczy-sovershena-liturgiya-na-"
    "ostrove-bukasa-v-ugande/"
)
ROCOR_ANNUNCIATION = (
    "https://directory.synod.com/listing/260/"
    "holy-annunciation-church-of-bukasa-island/"
)


def row(row_id, parent, kind, rank, name, local, sources, seat=None):
    return {
        "id": row_id,
        "parent": parent,
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "UG",
        "sources": sources,
    }


ROWS = {
    "alexandria": [
        row(
            "ax-mbarara",
            "alexandria",
            "diocese",
            "Diocese",
            "Holy Diocese of Mbarara and Western Uganda",
            "Holy Diocese of Mbarara and Western Uganda",
            [AX_MBARARA_CURRENT, AX_UGANDA_OFFICIAL],
            "Mbarara",
        ),
        {'id': 'ug-ax-ngombe-holy-ascension',
         'parent': 'ax-mbarara',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Holy Ascension Orthodox Church in Ngombe',
         'local': 'Holy Ascension Orthodox Church in Ngombe',
         'seat': 'Ngombe, Fort Portal',
         'country': 'UG',
         'checked': '2026-12-16',
         'address': ['Ngombe, near Fort Portal, Uganda'],
         'sources': ['https://www.youtube.com/watch?v=LiR4OBYgGOw',
                     'https://www.annunciationakron.org/about-2',
                     'https://mapcarta.com/N3824881377']},
    ],
    "ax-gulu": [
        {'id': 'ug-ax-acholinyek-saint-catherine',
         'parent': 'ax-gulu',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Saint Catherine Orthodox Church in Acholi-Nyek',
         'local': 'Saint Catherine Orthodox Church in Acholi-Nyek',
         'seat': 'Acholi-Nyek',
         'country': 'UG',
         'checked': '2026-12-16',
         'address': ['Acholi-Nyek, Idure, Lakwaya, Omoro District, Uganda'],
         'sources': ['https://orthodoxmission.org.gr/2025/05/from-terror-to-hope-the-needs-of-the-orthodox-mission-in-northern-uganda/',
                     'https://www.newvision.co.ug/category/news/orthodox-pope-consecrates-church-built-at-lra-NV_205433_092026',
                     'https://nussp.org/wp-content/uploads/2024/02/FSNUSSPJUNE2023.pdf#page=1']},
        {'id': 'ug-ax-aloyo-ajong-archangel-gabriel',
         'parent': 'ax-gulu',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Archangel Gabriel Orthodox Church in Aloyo Ajong',
         'local': 'Archangel Gabriel Orthodox Church in Aloyo Ajong',
         'seat': 'Aloyo Ajong',
         'country': 'UG',
         'checked': '2026-12-16',
         'address': ['Aloyo Ajong, Uganda'],
         'sources': ['https://orthochristian.com/166343.html',
                     'https://nussp.org/wp-content/uploads/2024/10/Kindergarten-and-Administrative-Building-Support.pdf#page=10',
                     'https://orthodox-world.org/en/z/3455/uganda/gulu']},
        {'id': 'ug-ax-akonyibedo-saint-nicholas-cathedral',
         'parent': 'ax-gulu',
         'kind': 'parish',
         'rank': 'Cathedral',
         'name': 'Saint Nicholas Cathedral in Akonyibedo',
         'local': 'Saint Nicholas Cathedral in Akonyibedo',
         'seat': 'Akonyibedo, Gulu',
         'country': 'UG',
         'address': ['Akonyibedo, Gulu City, Uganda'],
         'sources': ['https://www.youtube.com/watch?v=ZsqSlmIEJKA',
                     'https://www.youtube.com/watch?v=wUgXhsutg28',
                     'https://www.stnicholascenter.org/gazetteer/orthodox-church-of-saint-nicholas'],
         'checked': '2026-12-16'},
    ],
    "ax-jinja": [
        {'id': 'ug-ax-jinja-holy-resurrection-cathedral',
         'parent': 'ax-jinja',
         'kind': 'parish',
         'rank': 'Cathedral',
         'name': 'Holy Resurrection Cathedral in Jinja',
         'local': 'Holy Resurrection Cathedral in Jinja',
         'seat': 'Jinja',
         'country': 'UG',
         'checked': '2026-12-16',
         'address': ['Gokhale Road, Jinja, Uganda'],
         'sources': ['https://www.youtube.com/watch?v=yfFX3r98Xss',
                     'https://orthodoxiapost.com/index.php/2026/08/15/over-forty-baptised-on-dormition-of-the-theotokos-in-jinja-uganda/',
                     'https://nilepost.co.ug/news/221180/museveni-to-grace-busoga-prayer-week-in-luuka']},
        {'id': 'ug-ax-ndalike-nativity-theotokos',
         'parent': 'ax-jinja',
         'kind': 'parish',
         'rank': 'Church',
         'name': 'Church of the Nativity of the Theotokos and Saints Joachim and Anna in Ndalike',
         'local': 'Church of the Nativity of the Theotokos and Saints Joachim and Anna in Ndalike',
         'seat': 'Ndalike',
         'country': 'UG',
         'checked': '2026-12-16',
         'address': ['Ndalike, Namwendwa, Kamuli District, Uganda'],
         'sources': ['https://orthodoxmission.org.gr/2024/06/for-a-new-missionary-center/',
                     'https://orthodoxmission.org.gr/2025/03/annual-report-2024/',
                     'https://kamuli.go.ug/dept/water-section']},
        {'id': 'ug-ax-budhebera-holy-unmercenaries',
         'parent': 'ax-jinja',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Church of the Holy Unmercenaries in Budhebera',
         'local': 'Church of the Holy Unmercenaries in Budhebera',
         'seat': 'Budhebera, Mayuge',
         'country': 'UG',
         'checked': '2026-12-16',
         'address': ['Budhebera, Mayuge, Uganda'],
         'sources': ['https://vema.com.au/foundation-stone-laid-for-a-new-school-in-mayuge-uganda/',
                     'https://ampelonas-trygetes.blogspot.com/2023/11/bishop-silvestros-paid-visit-to.html?m=0',
                     'https://ec.or.ug/sites/default/files/statistics/ADMINISTRATIVE%20UNITS%20IN%20UGANDA_JULY%202022.pdf#page=1606']},
        {'id': 'ug-ax-nawango-saint-james',
         'parent': 'ax-jinja',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Saint James the Brother of the Lord Orthodox Parish in Nawango',
         'local': 'Saint James the Brother of the Lord Orthodox Parish in Nawango',
         'seat': 'Nawango',
         'country': 'UG',
         'address': ['Nawango, Kitayunjwa, Kamuli District, Uganda'],
         'sources': ['https://www.youtube.com/shorts/aKgmHEeom40',
                     'https://www.orthodoxianewsagency.gr/foreignnews/celebration-of-the-feast-of-apostle-james-at-st-jacob-nawango-2/',
                     'https://visiblepolls.org/ug/2021-general-election/polling-stations/?letter=B&pg=333'],
         'checked': '2026-12-16'},
        {'id': 'ug-ax-mukongoro-panagia-paramythia',
         'parent': 'ax-jinja',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Panagia Paramythia Orthodox Church in Mukongoro',
         'local': 'Panagia Paramythia Orthodox Church in Mukongoro',
         'seat': 'Omerein, Mukongoro',
         'country': 'UG',
         'address': ['Omerein, 2 km off Mukongoro-Kidongole Road, Mukongoro, Kumi District, Uganda'],
         'sources': ['https://www.youtube.com/watch?v=8YU1VqDRuPg',
                     'https://prod.goarch.org/web/greek-orthodox-archdiocese-of-america/-/ocmc-palm-sunday-uganda'],
         'checked': '2026-12-16'},
        {'id': 'ug-ax-mbale-saint-arsenios',
         'parent': 'ax-jinja',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Saint Arsenios Orthodox Parish in Mbale',
         'local': 'Saint Arsenios Orthodox Parish in Mbale',
         'seat': 'Bukasakya, Mbale',
         'country': 'UG',
         'address': ['Bukasakya, Bugema A Village, Mbale, Uganda'],
         'sources': ['https://www.youtube.com/watch?v=K5ZPqUxjcts',
                     'https://orthochristian.com/164117.html'],
         'checked': '2026-12-16'},
        {'id': 'ug-ax-nakabaale-saint-paul',
         'parent': 'ax-jinja',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Saint Paul Orthodox Church in Nakabaale',
         'local': 'Saint Paul Orthodox Church in Nakabaale',
         'seat': 'Nakabaale',
         'country': 'UG',
         'address': ['Nakabaale, Luuka District, Uganda'],
         'sources': ['https://www.youtube.com/watch?v=hjQ6qhyvSzA',
                     'https://porefthentes.gr/_w/wp-content/uploads/2015/07/ORTHODOX-CHURCH-UGANDA.pdf#page=8',
                     'https://www.education.go.ug/wp-content/uploads/2019/07/P7-GUIDE.pdf#page=39'],
         'checked': '2026-12-16'},
        {'id': 'ug-ax-nsinze-saint-spyridon',
         'parent': 'ax-jinja',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Saint Spyridon Orthodox Church in Nsinze',
         'local': 'Saint Spyridon Orthodox Church in Nsinze',
         'seat': 'Nsinze',
         'country': 'UG',
         'address': ['Nsinze, Namutumba District, Uganda'],
         'sources': ['https://ampelonas-trygetes.blogspot.com/2024/01/blog-post_34.html?m=0',
                     'https://www.youtube.com/watch?v=Dl35DjZpsoQ',
                     'https://apostoliki-diakonia.gr/wp-content/data/mission/issues/160.PDF#page=17'],
         'checked': '2026-12-16'},
    ],
    "ax-kampala": [
        row(
            "ug-ax-kampala-namungoona-nicholas",
            "ax-kampala",
            "parish",
            "Cathedral",
            "Saint Nicholas Cathedral in Namungoona, Kampala",
            "Saint Nicholas Cathedral in Namungoona, Kampala",
            [AX_NICHOLAS_CURRENT, AX_KAMPALA, AX_UGANDA_OFFICIAL],
            "Namungoona, Kampala",
        ),
        {'id': 'ug-ax-holy-transfiguration-luweero',
         'parent': 'ax-kampala',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Holy Transfiguration Orthodox Church in Ddegeya',
         'local': 'Holy Transfiguration Orthodox Church in Ddegeya',
         'seat': 'Ddegeya',
         'country': 'UG',
         'checked': '2026-12-16',
         'address': ['Bombo-Kalagala Road, Ddegeya, Luweero District, Uganda'],
         'sources': ['https://www.patriarchateofalexandria.com/his-beatitude-visits-the-parish-community-of-the-transfiguration-of-the-saviour-in-ddegeya-uganda/?lang=en',
                     'https://x.com/Orthodox_ug/status/2101676557840658564',
                     'https://porefthentes.gr/_w/wp-content/uploads/2015/07/ORTHODOX-CHURCH-UGANDA.pdf#page=106']},
        {'id': 'ug-ax-kiyindi-saint-catherine-monastery',
         'parent': 'ax-kampala',
         'kind': 'monastery',
         'rank': 'Monastery',
         'name': 'Monastery of Saint Catherine in Kiyindi',
         'local': 'Monastery of Saint Catherine in Kiyindi',
         'seat': 'Kiyindi',
         'country': 'UG',
         'checked': '2026-12-16',
         'address': ['Kiyindi, Buikwe District, Uganda'],
         'sources': ['https://www.patriarchateofalexandria.com/patriarch-of-alexandria-do-you-yourself-now-establish-this-house-o-lord/?lang=en',
                     'https://www.youtube.com/watch?v=Au2-BerQ4AI',
                     'https://www.youtube.com/watch?v=WUvd1EIQCb8']},
        {'id': 'ug-ax-monde-mary-egypt-monastery',
         'parent': 'ax-kampala',
         'kind': 'monastery',
         'rank': 'Monastery',
         'name': 'Monastery of Saint Mary of Egypt in Monde',
         'local': 'Monastery of Saint Mary of Egypt in Monde',
         'seat': 'Monde',
         'country': 'UG',
         'checked': '2026-12-16',
         'address': ['Monde, Luweero District, Uganda'],
         'sources': ['https://www.patriarchateofalexandria.com/koyra-oygkantezas-monachis-apo-ton-patriarchi-alexandreias/',
                     'https://orthochristian.com/159784.html',
                     'https://www.youtube.com/watch?v=0SraZsBLkek']},
        {'id': 'ug-ax-monde-anthony-great',
         'parent': 'ax-kampala',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Church of Saint Anthony the Great in Monde',
         'local': 'Church of Saint Anthony the Great in Monde',
         'seat': 'Monde',
         'country': 'UG',
         'checked': '2026-12-16',
         'address': ['Monde, Luweero District, Uganda'],
         'sources': ['https://www.patriarchateofalexandria.com/koyra-oygkantezas-monachis-apo-ton-patriarchi-alexandreias/',
                     'https://www.youtube.com/watch?v=0SraZsBLkek',
                     'https://porefthentes.gr/i%CE%B5%CF%81%CE%B1-%CE%BC%CE%B7%CF%84%CF%81%CE%BF%CF%80%CE%BF%CE%BB%CE%B7-%CE%BA%CE%B1%CE%BC%CF%80%CE%B1%CE%BB%CE%B1%CF%82-%CE%BF%CF%85%CE%B3%CE%BA%CE%B1%CE%BD%CF%84%CE%B1%CF%82/']},
        {'id': 'ug-ax-busaana-paraskevi-monastery',
         'parent': 'ax-kampala',
         'kind': 'monastery',
         'rank': 'Monastery',
         'name': 'Monastery of Saint Paraskevi in Busaana',
         'local': 'Monastery of Saint Paraskevi in Busaana',
         'seat': 'Busaana',
         'country': 'UG',
         'checked': '2026-12-16',
         'address': ['Busaana, Uganda'],
         'sources': ['https://www.patriarchateofalexandria.com/patriarch-of-alexandria-do-you-yourself-now-establish-this-house-o-lord/?lang=en',
                     'https://www.youtube.com/watch?v=VHiwIWUIY3Q',
                     'https://orthochristian.com/159784.html']},
        {'id': 'ug-ax-butembe-prophet-obadiah',
         'parent': 'ax-kampala',
         'kind': 'parish',
         'rank': 'Community',
         'name': 'Prophet Obadiah Orthodox Community in Butembe',
         'local': 'Prophet Obadiah Orthodox Community in Butembe',
         'seat': 'Butembe, Njeru',
         'country': 'UG',
         'address': ['Prophet Obadiah Orthodox Nursery and Primary School, Buwangajo Road, Butembe, '
                     'Njeru Municipality, Uganda'],
         'sources': ['https://www.youtube.com/watch?v=JCdSwGIravo',
                     'https://porefthentes.gr/_w/wp-content/uploads/2015/07/ORTHODOX-CHURCH-UGANDA.pdf#page=175',
                     'https://iocc.org/blog/building-better-futures-in-uganda'],
         'checked': '2026-12-16'},
        {'id': 'ug-ax-lubya-hagia-sophia',
         'parent': 'ax-kampala',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Hagia Sophia (Holy Wisdom) Orthodox Parish in Lubya',
         'local': 'Hagia Sophia (Holy Wisdom) Orthodox Parish in Lubya',
         'seat': 'Lubya, Kampala',
         'country': 'UG',
         'address': ['Lubya Hill, Rubaga Division, Kampala, Uganda'],
         'sources': ['https://www.youtube.com/watch?v=MnOVAaZcTmI',
                     'https://cmis.parliament.go.ug/cmis/views/dccb9467-69f8-48b8-8b94-6769f848b8ce%253B1.0#page=12',
                     'https://globalchurchmaps.com/church/aghia-sophia-orthodox-church-lubya-holy-metropolis-of-kampala-ov30e65c63'],
         'checked': '2026-12-16'},
        {'id': 'ug-ax-bwetyaba-all-saints-monastery',
         'parent': 'ax-kampala',
         'kind': 'monastery',
         'rank': 'Monastery',
         'name': 'All Saints Orthodox Monastery in Bwetyaba',
         'local': 'All Saints Orthodox Monastery in Bwetyaba',
         'seat': 'Bwetyaba',
         'country': 'UG',
         'address': ['Bwetyaba, Makulubita, Luweero District, Uganda'],
         'sources': ['https://orthodoxmission.org.gr/2025/04/all-saints-a-monastery-in-kampala/',
                     'https://roarch.org.uk/the-monastery-and-orphanage-of-all-saints-in-uganda/',
                     'https://www.newvision.co.ug/category/amawulire/ssaabasumba-muzeeyi-etemye-evvuunike-lyekigo-BUK_156104_082026'],
         'checked': '2026-12-16'},
        {'id': 'ug-ax-bwetyaba-saint-demetrios',
         'parent': 'ax-kampala',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Saint Demetrios Orthodox Church in Bwetyaba',
         'local': 'Saint Demetrios Orthodox Church in Bwetyaba',
         'seat': 'Bwetyaba',
         'country': 'UG',
         'address': ['Ndejje University Road, Bwetyaba, Makulubita, Luweero District, Uganda'],
         'sources': ['https://orthodoxmission.org.gr/2025/04/all-saints-a-monastery-in-kampala/',
                     'https://www.newvision.co.ug/category/amawulire/ssaabasumba-muzeeyi-etemye-evvuunike-lyekigo-BUK_156104_082026',
                     'https://porefthentes.gr/_w/wp-content/uploads/2015/07/ORTHODOX-CHURCH-UGANDA.pdf#page=130'],
         'checked': '2026-12-16'},
        {'id': 'ug-ax-luguzi-saint-spyridon',
         'parent': 'ax-kampala',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Saint Spyridon Orthodox Church in Luguzi',
         'local': 'Saint Spyridon Orthodox Church in Luguzi',
         'seat': 'Luguzi',
         'country': 'UG',
         'address': ['Luguzi, Namayumba, Wakiso District, Uganda'],
         'sources': ['https://ekdoseisxrysopigi.blogspot.com/2025/12/2025_29.html?m=0',
                     'https://ekdoseisxrysopigi.blogspot.com/2026/05/blog-post_22.html',
                     'https://porefthentes.gr/_w/wp-content/uploads/2015/07/ORTHODOX-CHURCH-UGANDA.pdf#page=93'],
         'checked': '2026-12-16'},
        {'id': 'ug-ax-wakiso-panagia-pammakaristos',
         'parent': 'ax-kampala',
         'kind': 'parish',
         'rank': 'Parish',
         'name': 'Panagia Pammakaristos Orthodox Church in Wakiso',
         'local': 'Panagia Pammakaristos Orthodox Church in Wakiso',
         'seat': 'Mpunga, Wakiso',
         'country': 'UG',
         'address': ['Mpunga, Wakiso Town Council, Uganda'],
         'sources': ['https://ampelonas-trygetes.blogspot.com/2023/08/blog-post_24.html?m=0',
                     'https://agapisheria.org/en/what-we-do/',
                     'https://porefthentes.gr/_w/wp-content/uploads/2015/07/ORTHODOX-CHURCH-UGANDA.pdf#page=92'],
         'checked': '2026-12-16'},
    ],
    "ru-south-africa": [
        row(
            "ug-ru-central-deanery",
            "ru-south-africa",
            "diocese",
            "Deanery",
            "Central Deanery of Uganda",
            "Центральное благочиние Республики Уганда",
            [RU_ROSTER_EN, RU_ROSTER_RU, RU_DEANERIES],
        ),
        row(
            "ug-ru-eastern-deanery",
            "ru-south-africa",
            "diocese",
            "Deanery",
            "Eastern Deanery of Uganda",
            "Восточное благочиние Республики Уганда",
            [RU_ROSTER_EN, RU_ROSTER_RU, RU_DEANERIES],
        ),
        row(
            "ug-ru-northern-deanery",
            "ru-south-africa",
            "diocese",
            "Deanery",
            "Northern Deanery of Uganda",
            "Северное благочиние Республики Уганда",
            [RU_ROSTER_EN, RU_ROSTER_RU, RU_DEANERIES],
        ),
        row(
            "ug-ru-nkokonjeru-alexis-moscow",
            "ug-ru-central-deanery",
            "parish",
            "Parish",
            "Parish of Saint Alexis, Metropolitan of Moscow, in Nkokonjeru",
            "Приход святителя Алексия, митрополита Московского, в с. Нкоконджеру",
            [RU_ALEXIS, RU_CENTRAL_MISSION, RU_TOUR],
            "Nkokonjeru",
        ),
        row(
            "ug-ru-nkokonjeru-alexis-church-construction",
            "ug-ru-central-deanery",
            "parish",
            "Church Under Construction",
            "Saint Alexis of Moscow Church Under Construction in Nkokonjeru",
            "Строящийся храм святителя Алексия, митрополита Московского, в с. Нкоконджеру",
            [RU_ALEXIS, RU_TOUR],
            "Nkokonjeru",
        ),
        row(
            "ug-ru-mawangala-peter-paul",
            "ug-ru-central-deanery",
            "parish",
            "Parish",
            "Parish of the Holy Apostles Peter and Paul in Mawangala",
            "Приход святых апостолов Петра и Павла в с. Мавангала",
            [RU_CENTRAL_MISSION, RU_ALEXIS, RU_TOUR],
            "Mawangala",
        ),
        row(
            "ug-ru-martyr-sophia",
            "ug-ru-central-deanery",
            "parish",
            "Parish",
            "Parish of the Martyr Sophia",
            "Приход мученицы Софии",
            [RU_SOPHIA, RU_ROSTER_RU],
        ),
        row(
            "ug-ru-bugolo-vladimir",
            "ug-ru-central-deanery",
            "parish",
            "Parish",
            "Parish of Saint Vladimir Equal-to-the-Apostles in Bugolo",
            "Приход святого равноапостольного князя Владимира в с. Буголо",
            [RU_VLADIMIR, RU_ROSTER_RU],
            "Bugolo",
        ),
        row(
            "ug-ru-kiboga-john-shanghai-center",
            "ug-ru-eastern-deanery",
            "parish",
            "Missionary Center",
            "Saint John of Shanghai Missionary Center in Kiboga",
            "Миссионерский центр святителя Иоанна Шанхайского в г. Кибога",
            [RU_JOHN, RU_ROSTER_EN, RU_ROSTER_RU],
            "Kiboga",
        ),
        row(
            "ug-ru-kiboga-john-shanghai-church-construction",
            "ug-ru-eastern-deanery",
            "parish",
            "Church Under Construction",
            "Saint John of Shanghai Church Under Construction in Kiboga",
            "Строящийся храм святителя Иоанна Шанхайского в г. Кибога",
            [RU_JOHN_CONSTRUCTION, RU_TOUR],
            "Kiboga",
        ),
        row(
            "ug-ru-rubaare-symeon-new-theologian",
            "ug-ru-eastern-deanery",
            "parish",
            "Parish",
            "Parish of Saint Symeon the New Theologian in Rubaare",
            "Приход преподобного Симеона Нового Богослова в г. Рубааре",
            [RU_RUBAARE, RU_TOUR],
            "Rubaare",
        ),
        row(
            "ug-ru-rubaare-all-saints-egypt",
            "ug-ru-eastern-deanery",
            "parish",
            "Parish",
            "Parish of All Saints Who Shone Forth in the Land of Egypt in Rubaare",
            "Приход Всех святых, в земле Египетской просиявших, в г. Рубааре",
            [RU_RUBAARE, RU_TOUR],
            "Rubaare",
        ),
        row(
            "ug-ru-mwitanzige-holy-trinity",
            "ug-ru-eastern-deanery",
            "parish",
            "Church",
            "Holy Trinity Church in Mwitanzige",
            "Храм Святой Троицы в с. Мвитанзиге",
            [RU_TRINITY, RU_TRINITY_BUILT, RU_TOUR],
            "Mwitanzige",
        ),
        row(
            "ug-ru-nsinze-catherine",
            "ug-ru-eastern-deanery",
            "parish",
            "Parish",
            "Parish of Saint Catherine the Great Martyr in Nsinze",
            "Приход святой великомученицы Екатерины в г. Нсинзе",
            [RU_CATHERINE, RU_ROSTER_RU],
            "Nsinze",
        ),
        row(
            "ug-ru-wamala-anthony-great",
            "ug-ru-eastern-deanery",
            "parish",
            "Parish",
            "Parish of Saint Anthony the Great in Wamala",
            "Приход преподобного Антония Великого в с. Вамала",
            [RU_ANTHONY, RU_TOUR],
            "Wamala",
        ),
        row(
            "ug-ru-mbale-patrick-ireland",
            "ug-ru-eastern-deanery",
            "parish",
            "Parish",
            "Parish of Saint Patrick, Enlightener of Ireland, in Mbale",
            "Приход святителя Патрикия, просветителя Ирландии, в г. Мбале",
            [RU_PATRICK, RU_ROSTER_RU],
            "Mbale",
        ),
        row(
            "ug-ru-mukongoro-apostle-peter",
            "ug-ru-eastern-deanery",
            "parish",
            "Parish",
            "Parish of the Apostle Peter in Mukongoro",
            "Приход апостола Петра в с. Муконгоро",
            [RU_APOSTLE_PETER, RU_ROSTER_RU],
            "Mukongoro",
        ),
        row(
            "ug-ru-nakabale-transfiguration",
            "ug-ru-eastern-deanery",
            "parish",
            "Parish",
            "Parish of the Transfiguration of the Lord in Nakabale",
            "Преображенский приход в с. Накабале",
            [RU_TRANSFIGURATION, RU_ROSTER_RU],
            "Nakabale",
        ),
        row(
            "ug-ru-gulu-archangel-michael",
            "ug-ru-northern-deanery",
            "parish",
            "Parish",
            "Parish of the Archangel Michael and the Other Bodiless Powers in Gulu",
            "Приход Архистратига Божия Михаила и прочих сил бесплотных в с. Гулу",
            [RU_DEANERIES, RU_TOUR, RU_ROSTER_RU],
            "Gulu",
        ),
        row(
            "ug-ru-life-giving-spring",
            "ug-ru-northern-deanery",
            "parish",
            "Parish",
            "Parish of the Icon of the Mother of God Life-Giving Spring",
            "Приход иконы Божией Матери «Живоносный Источник»",
            [RU_LIFE_SPRING, RU_LIFE_SPRING_CURRENT, RU_TOUR],
        ),
    ],
    "ru-great-britain-and-western-europe-rocor": [
        row(
            "ug-rocor-bukasa-annunciation",
            "ru-great-britain-and-western-europe-rocor",
            "parish",
            "Church",
            "Holy Annunciation Church on Bukasa Island",
            "Holy Annunciation Church on Bukasa Island",
            [ROCOR_ANNUNCIATION, RU_ANNUNCIATION],
            "Bukasa Island",
        ),
        row(
            "ug-rocor-bukasa-annunciation-construction",
            "ru-great-britain-and-western-europe-rocor",
            "parish",
            "Church Under Construction",
            "Annunciation of the Theotokos Church Under Construction on Bukasa Island",
            "Строящийся храм Благовещения Пресвятой Богородицы на острове Букаса",
            [ROCOR_ANNUNCIATION, RU_ANNUNCIATION],
            "Bukasa Island",
        ),
    ],
}

FOLLOWUP_UPDATES = {'ax-mbarara': {'local': 'ΙΕΡΑ ΕΠΙΣΚΟΠΗ ΜΠΑΡΑΡΑΣ ΚΑΙ ΔΥΤΙΚΗΣ ΟΥΓΚΑΝΤΑΣ',
                'checked': '2026-12-16',
                'sources': ['https://www.patriarchateofalexandria.com/1i-imera-tis-ierarchias-toy-patriarcheioy-alexandreias-anakoinothen/',
                            'https://x.com/Orthodox_ug/status/2093285485439270973',
                            'https://www.youtube.com/channel/UCM2Sd8Ebb1dr-3Q597aXpDA']},
 'ug-ax-kampala-namungoona-nicholas': {'address': ['Namungoona, 6 km along Hoima Road, '
                                                   'Kampala, Uganda'],
                                       'checked': '2026-12-16',
                                       'sources': ['https://x.com/Orthodox_ug/status/2094854455694967099',
                                                   'https://ocmu.co.ug/ugandan-christian-women-unite-in-ecumenical-prayer/',
                                                   'https://porefthentes.gr/_w/wp-content/uploads/2015/07/ORTHODOX-CHURCH-UGANDA.pdf#page=59']}}
for branch in ("alexandria", "ax-kampala"):
    ROWS[branch][0].update(FOLLOWUP_UPDATES[ROWS[branch][0]["id"]])

CONTACT_UPDATES = {'ug-ru-central-deanery': {'emails': ['ssebirandathomas80@gmail.com'],
                           'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/',
                                               'https://exarchate-africa.ru/dioceses_cat/yuzhno-afrikanskaya-eparhiya/'],
                           'contact_checked': '2026-12-16'},
 'ug-ru-eastern-deanery': {'emails': ['fathersilouanbrown@gmail.com'],
                           'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/',
                                               'https://exarchate-africa.ru/novosti/shestnadczat-chelovek-v-g-kiboga-uganda-proshli-chin-oglasheniya/'],
                           'contact_checked': '2026-12-16'},
 'ug-ru-northern-deanery': {'emails': ['ojokbenjamin704@gmail.com'],
                            'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/',
                                                'https://exarchate-africa.ru/novosti/sostoyalos-sobranie-blagochinnyh-czerkovnyh-okrugov-ugandy/'],
                            'contact_checked': '2026-12-16'},
 'ug-ru-nkokonjeru-alexis-moscow': {'emails': ['ssebirandathomas80@gmail.com'],
                                    'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/',
                                                        'https://exarchate-africa.ru/novosti/v-nedelyu-26-yu-po-pyatidesyatnicze-mitropolit-konstantin-sovershil-liturgiyu-na-prihode-svyatitelya-aleksiya-v-ugande/'],
                                    'contact_checked': '2026-12-16',
                                    'address': ['Nkokonjeru, Uganda']},
 'ug-ru-kiboga-john-shanghai-center': {'emails': ['fathersilouanbrown@gmail.com'],
                                       'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/',
                                                           'https://exarchate-africa.ru/novosti/shestnadczat-chelovek-v-g-kiboga-uganda-proshli-chin-oglasheniya/'],
                                       'contact_checked': '2026-12-16',
                                       'address': ['Kiboga, Uganda']},
 'ug-ru-gulu-archangel-michael': {'emails': ['ojokbenjamin704@gmail.com'],
                                  'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/',
                                                      'https://exarchate-africa.ru/novosti/sostoyalos-sobranie-blagochinnyh-czerkovnyh-okrugov-ugandy/'],
                                  'contact_checked': '2026-12-16',
                                  'address': ['Obwola, Lapainat West, Omoro District, Uganda'],
                                  'sources': ['https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/',
                                              'https://exarchate-africa.ru/novosti/sostoyalos-sobranie-blagochinnyh-czerkovnyh-okrugov-ugandy/',
                                              'https://koross.ac.ug/contact/'],
                                  'checked': '2026-12-16'},
 'ug-rocor-bukasa-annunciation': {'address': ['Bukasa Island, Ssese Islands, Kalangala '
                                              'District, Uganda'],
                                  'phones': ['+256 772 686772'],
                                  'languages': ['Luganda', 'English', 'Greek'],
                                  'contact_sources': ['https://directory.synod.com/listing/260/holy-annunciation-church-of-bukasa-island/'],
                                  'contact_checked': '2026-12-16',
                                  'checked': '2026-12-16'}}
for branch in ("ru-south-africa", "ru-great-britain-and-western-europe-rocor"):
    for source_row in ROWS[branch]:
        source_row.update(CONTACT_UPDATES.get(source_row["id"], {}))

EXPECTED = {
    "alexandria": 2,
    "ax-gulu": 3,
    "ax-jinja": 8,
    "ax-kampala": 12,
    "ru-south-africa": 20,
    "ru-great-britain-and-western-europe-rocor": 2,
}
EXPECTED_TOTAL = 47
EXPECTED_RUSSIAN_NAMED_BODIES = 16
EXPECTED_RUSSIAN_DEANERIES = 3
EXPECTED_CONSTRUCTION_SITES = 3
ALLOWED_RANKS = {
    "Diocese", "Deanery", "Cathedral", "Parish", "Church",
    "Missionary Center", "Church Under Construction", "Monastery", "Community",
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
    if any(mark in rendered for mark in ("\u2013", "\u2014", "\ufffd")):
        raise ValueError("%s carries forbidden punctuation or encoding" %
                         item.get("id"))
    return item


def validate_row(item, branch_parent, branch_seen):
    row_id = item.get("id")
    if not row_id or not re.fullmatch(r"[a-z0-9-]+", row_id):
        raise ValueError("invalid or missing id: %s" % row_id)
    if item.get("parent") not in branch_seen:
        raise ValueError("%s hangs off an unknown parent" % row_id)
    if item.get("country") != "UG":
        raise ValueError("%s is outside Uganda" % row_id)
    if item.get("rank") not in ALLOWED_RANKS:
        raise ValueError("%s has an unsupported rank" % row_id)
    if item.get("rank") in ("Diocese", "Deanery"):
        if item.get("kind") != "diocese":
            raise ValueError("%s has malformed administrative rank" % row_id)
    elif item.get("rank") == "Monastery":
        if item.get("kind") != "monastery":
            raise ValueError("%s has malformed monastic rank" % row_id)
    elif item.get("kind") != "parish":
        raise ValueError("%s uses an unsupported kind for a worship body" % row_id)
    if not item.get("name") or not item.get("local"):
        raise ValueError("%s lacks a usable name" % row_id)


def build():
    payloads = {}
    all_seen = set(ROWS)
    total = 0
    for branch_parent, source_rows in ROWS.items():
        rows = []
        branch_seen = {branch_parent}
        for source in source_rows:
            item = clean(source)
            row_id = item.get("id")
            if row_id in all_seen:
                raise ValueError("duplicate id: %s" % row_id)
            validate_row(item, branch_parent, branch_seen)
            all_seen.add(row_id)
            branch_seen.add(row_id)
            rows.append(item)
        if len(rows) != EXPECTED[branch_parent]:
            raise ValueError("%s must publish exactly %d rows" %
                             (branch_parent, EXPECTED[branch_parent]))
        total += len(rows)
        payloads[branch_parent] = {
            "v": 1,
            "parent": branch_parent,
            "country": "UG",
            "rows": rows,
        }
    if total != EXPECTED_TOTAL:
        raise ValueError("Uganda must publish exactly %d rows" % EXPECTED_TOTAL)
    russian_rows = ROWS["ru-south-africa"]
    roster_bodies = sum(
        item["kind"] == "parish" and
        item["rank"] != "Church Under Construction"
        for item in russian_rows
    ) + 1
    if roster_bodies != EXPECTED_RUSSIAN_NAMED_BODIES:
        raise ValueError("Uganda Russian named-body total is out of sync")
    if sum(item["rank"] == "Deanery" for item in russian_rows) != \
            EXPECTED_RUSSIAN_DEANERIES:
        raise ValueError("Uganda Russian deanery total is out of sync")
    if sum(
        item["rank"] == "Church Under Construction"
        for source_rows in ROWS.values()
        for item in source_rows
    ) != EXPECTED_CONSTRUCTION_SITES:
        raise ValueError("Uganda construction-site total is out of sync")
    alexandrian_worship = sum(
        item["kind"] in ("parish", "monastery")
        for branch, rows in ROWS.items()
        if branch == "alexandria" or branch.startswith("ax-")
        for item in rows
    )
    if alexandrian_worship != 24:
        raise ValueError("Uganda Alexandrian worship body total is out of sync")
    if set(ENGLISH_NAMES) != all_seen - set(ROWS):
        raise ValueError("Uganda English name map is out of sync")
    return payloads


def validate_candidate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if ledger.get("v") != 1 or ledger.get("country") != "UG":
        raise ValueError("Uganda candidate ledger has the wrong schema")
    if ledger.get("checked") != CHECKED:
        raise ValueError("Uganda candidate ledger check date is out of sync")
    summary = ledger.get("published_summary") or {}
    if summary.get("alexandrian_named_worship_bodies") != 24:
        raise ValueError("Uganda ledger Alexandrian body total is out of sync")
    if summary.get("total") != EXPECTED_TOTAL:
        raise ValueError("Uganda candidate ledger total is out of sync")
    for parent, count in EXPECTED.items():
        if summary.get(parent) != count:
            raise ValueError("Uganda ledger count is out of sync for %s" %
                             parent)
    if summary.get("russian_named_parishes_and_missions") != \
            EXPECTED_RUSSIAN_NAMED_BODIES:
        raise ValueError("Uganda ledger Russian body total is out of sync")
    if summary.get("churches_under_construction") != \
            EXPECTED_CONSTRUCTION_SITES:
        raise ValueError("Uganda ledger construction total is out of sync")
    for key in ("candidates", "source_reconciliations",
                "official_jurisdiction_audit"):
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Uganda candidate ledger lacks %s" % key)
        for item in ledger[key]:
            sources = item.get("sources") or []
            if not sources or len(sources) > 3:
                raise ValueError("Uganda ledger item has invalid sources")
            if not all(str(url).startswith("https://") for url in sources):
                raise ValueError("Uganda ledger item has a non-HTTPS source")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in ("\u2013", "\u2014", "\ufffd")):
        raise ValueError("Uganda candidate ledger has forbidden punctuation")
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
        print("directory Uganda: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print(
            "Uganda: 47 current named bodies across Alexandrian, "
            "Moscow Exarchate, and ROCOR structures"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
