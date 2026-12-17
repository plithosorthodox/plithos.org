#!/usr/bin/env python3
"""Current officially named Eastern Orthodox bodies in Madagascar.

The Patriarchate of Alexandria and the Moscow Patriarchate's African
Exarchate both publish current structures in Madagascar. Only exact named
bodies supported by competent first-party Church records are emitted here.
Aggregate-only, unnamed, construction-only, and historically unresolved
identities remain in the companion candidate ledger.

    python tools/directory_madagascar.py --check
    python tools/directory_madagascar.py --dump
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
    ROOT / "tools" / "directory_candidates" / "madagascar.json"
)

AX_ANTANANARIVO = (
    "https://www.patriarchateofalexandria.com/archdioceses/"
    "holy-archdiocese-of-antananarivo-and-north-madagascar/?lang=en"
)
AX_ENTRANCE_EN = (
    "https://www.patriarchateofalexandria.com/"
    "oloklirothike-i-poimantiki-episkepsi-tis-a-th-m-stin-madagaskari/"
    "?lang=en&print=print"
)
AX_ENTRANCE_EL = (
    "https://www.patriarchateofalexandria.com/"
    "oloklirothike-i-poimantiki-episkepsi-tis-a-th-m-stin-madagaskari/"
)
AX_TOLIARA = (
    "https://www.patriarchateofalexandria.com/archdioceses/"
    "holy-diocese-of-toliara-and-southern-madagascar/?lang=en"
)
AX_SAINT_ANDREW_EN = (
    "https://www.patriarchateofalexandria.com/"
    "patriarchal-pastoral-visit-to-the-holy-diocese-of-toliara-and-"
    "southern-madagascar/?lang=en"
)
AX_SAINT_ANDREW_EL = (
    "https://www.patriarchateofalexandria.com/"
    "patriarchiki-poimantiki-episkepsi-stin-iera-episkopi-toliaras-"
    "kai-notioy-madagaskaris/"
)

RU_ROSTER = (
    "https://exarchate-africa.ru/en/dioceses_cat/"
    "south-african-diocese/"
)
RU_NECTARIOS = "https://mospat.ru/en/news/92436/"
RU_AMPARAKY = (
    "https://exarchate-africa.ru/novosti/"
    "na-preobrazhenskom-prihode-na-madagaskare-soversheno-tainstvo-"
    "kreshheniya/"
)
RU_ARCHANGEL = (
    "https://exarchate-africa.ru/novosti/"
    "na-mihailo-arhangelskom-prihode-v-stolicze-madagaskara-otmetili-"
    "prazdnik-svetlogo-hristova-voskreseniya/"
)
RU_MARK = (
    "https://exarchate-africa.ru/novosti/"
    "na-prihode-apostola-marka-na-madagaskare-sostoyalos-otkrytie-"
    "shvejnoj-shkoly/"
)
RU_NATIVITY = (
    "https://exarchate-africa.ru/novosti/"
    "patriarshij-ekzarh-afriki-sovershil-liturgiyu-na-prihode-"
    "rozhdestva-presvyatoj-bogorodiczy-na-madagaskare/"
)
RU_MATRONA = (
    "https://exarchate-africa.ru/novosti/"
    "v-preddverii-novogo-uchebnogo-goda-okazana-pomoshh-shkolnikam-"
    "na-prihode-blazhennoj-matrony-na-yuge-madagaskara/"
)
RU_LEONIDAS = (
    "https://exarchate-africa.ru/novosti/"
    "na-prihode-muchenika-leonid-na-yugo-zapade-madagaskara-postroen-"
    "vodonakopitel/"
)
RU_ANTSIRABE = (
    "https://exarchate-africa.ru/novosti/"
    "v-prazdnik-rozhdestva-hristova-sostoyalis-bogosluzheniya-na-"
    "madagaskare/"
)
RU_BELAMBO_BARBARA = (
    "https://exarchate-africa.ru/novosti/"
    "okazana-gumanitarnaya-pomoshh-pravoslavnym-veruyushhim-v-"
    "yuzhnom-blagochinii-madagaskara/"
)
RU_PETER_PAUL = (
    "https://exarchate-africa.ru/novosti/"
    "na-prihode-svyatyh-apostolov-petra-i-pavla-na-madagaskare-"
    "kreshheny-tri-cheloveka/"
)
RU_CRESCENS = (
    "https://exarchate-africa.ru/novosti/"
    "na-prihode-svyatogo-kriskenta-na-madagaskare-kreshheny-shestero-"
    "detej/"
)
RU_MEETING = (
    "https://exarchate-africa.ru/novosti/"
    "20-chelovek-prisoedinilis-k-czerkvi-hristovoj-na-madagaskare/"
)
RU_TRINITY = (
    "https://exarchate-africa.ru/novosti/"
    "russkaya-pravoslavnaya-czerkov-peredala-pomoshh-zhitelyam-"
    "madagaskara-postradavshim-v-rezultate-cziklona-gezani/"
)
RU_AMBONDROMAMY = (
    "https://exarchate-africa.ru/novosti/"
    "veruyushhie-v-severnom-blagochinii-madagaskara-vstretili-"
    "hristovo-rozhdestvo/"
)
RU_ANNUNCIATION = (
    "https://exarchate-africa.ru/novosti/"
    "v-yuzhnom-blagochinii-madagaskara-kreshheny-18-mestnyh-zhitelej/"
)


def parish(row_id, name, local, seat, sources, rank="Parish"):
    row = {
        "id": row_id,
        "parent": "ru-south-africa",
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "MG",
        "sources": sources,
    }
    row.update(RUSSIAN_PARISH_UPDATES.get(row_id, {}))
    return row


RUSSIAN_PARISH_UPDATES = {
    "mg-ru-mahajanga-nectarios-aegina": {
        "parent": "mg-ru-madagascar-north-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/",
            "https://mospat.ru/en/news/92436/"
        ],
        "emails": [
            "vacilios.randrian@gmail.com"
        ],
        "contact_sources": [
            "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/"
        ],
        "contact_checked": "2026-12-16"
    },
    "mg-ru-morahita-nicholas": {
        "parent": "mg-ru-madagascar-south-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/",
            "https://exarchate-africa.ru/en/documents-en/southern-and-northern-church-districts-established-within-the-south-african-diocese-in-the-republic-of-madagascar/"
        ],
        "emails": [
            "ramarosonbrunonicolas637@gmail.com"
        ],
        "contact_sources": [
            "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/"
        ],
        "contact_checked": "2026-12-16"
    },
    "mg-ru-amparaky-transfiguration": {
        "parent": "mg-ru-madagascar-south-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/novosti/na-preobrazhenskom-prihode-na-madagaskare-soversheno-tainstvo-kreshheniya/",
            "https://www.ceni-madagascar.mg/cartographie-electorale/",
            "https://exarchate-africa.ru/en/documents-en/southern-and-northern-church-districts-established-within-the-south-african-diocese-in-the-republic-of-madagascar/"
        ]
    },
    "mg-ru-ambatondrazaka-apostle-mark": {
        "parent": "mg-ru-madagascar-north-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/novosti/na-prihode-apostola-marka-na-madagaskare-sostoyalos-otkrytie-shvejnoj-shkoly/",
            "https://exarchate-africa.ru/en/documents-en/southern-and-northern-church-districts-established-within-the-south-african-diocese-in-the-republic-of-madagascar/"
        ]
    },
    "mg-ru-ambatondrazaka-nativity-theotokos": {
        "parent": "mg-ru-madagascar-north-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/novosti/patriarshij-ekzarh-afriki-sovershil-liturgiyu-na-prihode-rozhdestva-presvyatoj-bogorodiczy-na-madagaskare/",
            "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/"
        ]
    },
    "mg-ru-tanjombato-matrona-moscow": {
        "parent": "mg-ru-madagascar-south-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/novosti/v-preddverii-novogo-uchebnogo-goda-okazana-pomoshh-shkolnikam-na-prihode-blazhennoj-matrony-na-yuge-madagaskara/",
            "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/"
        ]
    },
    "mg-ru-andamoti-leonidas-alexandria": {
        "parent": "mg-ru-madagascar-south-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/novosti/na-prihode-muchenika-leonid-na-yugo-zapade-madagaskara-postroen-vodonakopitel/",
            "https://exarchate-africa.ru/en/documents-en/southern-and-northern-church-districts-established-within-the-south-african-diocese-in-the-republic-of-madagascar/"
        ]
    },
    "mg-ru-antsirabe-nicholas": {
        "parent": "mg-ru-madagascar-south-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/novosti/v-prazdnik-rozhdestva-hristova-sostoyalis-bogosluzheniya-na-madagaskare/",
            "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/"
        ]
    },
    "mg-ru-belambo-nicholas": {
        "parent": "mg-ru-madagascar-south-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/novosti/okazana-gumanitarnaya-pomoshh-pravoslavnym-veruyushhim-v-yuzhnom-blagochinii-madagaskara/",
            "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/"
        ]
    },
    "mg-ru-andapa-peter-paul": {
        "parent": "mg-ru-madagascar-north-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/novosti/na-prihode-svyatyh-apostolov-petra-i-pavla-na-madagaskare-kreshheny-tri-cheloveka/",
            "https://www.ceni-madagascar.mg/cartographie-electorale/",
            "https://exarchate-africa.ru/en/documents-en/southern-and-northern-church-districts-established-within-the-south-african-diocese-in-the-republic-of-madagascar/"
        ]
    },
    "mg-ru-sambava-crescens": {
        "parent": "mg-ru-madagascar-north-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/novosti/na-prihode-svyatogo-kriskenta-na-madagaskare-kreshheny-shestero-detej/",
            "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/"
        ]
    },
    "mg-ru-morondava-meeting-lord": {
        "parent": "mg-ru-madagascar-south-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/novosti/v-vodah-indijskogo-okeana-patriarshij-ekzarh-afriki-krestil-22-zhitelya-madagaskara/",
            "https://www.ceni-madagascar.mg/cartographie-electorale/",
            "https://exarchate-africa.ru/en/documents-en/southern-and-northern-church-districts-established-within-the-south-african-diocese-in-the-republic-of-madagascar/"
        ]
    },
    "mg-ru-toamasina-holy-trinity": {
        "parent": "mg-ru-madagascar-north-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/novosti/russkaya-pravoslavnaya-czerkov-peredala-pomoshh-zhitelyam-madagaskara-postradavshim-v-rezultate-cziklona-gezani/",
            "https://exarchate-africa.ru/novosti/veruyushhie-v-severnom-blagochinii-madagaskara-vstretili-hristovo-rozhdestvo/",
            "https://exarchate-africa.ru/en/documents-en/southern-and-northern-church-districts-established-within-the-south-african-diocese-in-the-republic-of-madagascar/"
        ]
    },
    "mg-ru-ambondromamy-nicholas": {
        "parent": "mg-ru-madagascar-north-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/novosti/veruyushhie-v-severnom-blagochinii-madagaskara-vstretili-hristovo-rozhdestvo/",
            "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/"
        ]
    },
    "mg-ru-ankizandava-annunciation": {
        "parent": "mg-ru-madagascar-south-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/novosti/v-yuzhnom-blagochinii-madagaskara-kreshheny-18-mestnyh-zhitelej/",
            "https://exarchate-africa.ru/novosti/na-yuge-madagaskara-chetyre-cheloveka-prinyali-tainstvo-kreshheniya/"
        ]
    },
    "mg-ru-tanamilihitse-barbara": {
        "parent": "mg-ru-madagascar-south-deanery",
        "checked": "2026-12-16",
        "sources": [
            "https://exarchate-africa.ru/novosti/okazana-gumanitarnaya-pomoshh-pravoslavnym-veruyushhim-v-yuzhnom-blagochinii-madagaskara/",
            "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/"
        ]
    }
}


ROWS = {
    "ax-antananarivo": [
        {
            "id": "mg-ax-antananarivo-entrance-theotokos",
            "parent": "ax-antananarivo",
            "kind": "parish",
            "rank": "Metropolitan Church",
            "name": (
                "Metropolitan Church of the Entrance of the Theotokos "
                "in Antananarivo"
            ),
            "local": "Μητροπολιτικός Ναός των Εισοδίων της Θεοτόκου",
            "seat": "Antananarivo",
            "country": "MG",
            "sources": [AX_ENTRANCE_EN, AX_ENTRANCE_EL, AX_ANTANANARIVO],
        },
        {
            "id": "mg-ax-antananarivo-dormition-cathedral",
            "parent": "ax-antananarivo",
            "name": "Metropolitan Church of the Dormition of the Theotokos in Antananarivo",
            "local": "Καθεδρικός Ναός Κοιμήσεως της Θεοτόκου Ανταναναρίβου",
            "kind": "parish",
            "rank": "Metropolitan Church",
            "country": "MG",
            "seat": "Antananarivo",
            "checked": "2026-12-16",
            "dedication": "Dormition of the Theotokos",
            "sources": [
                "https://sites.google.com/view/holydiocesenorthernmadagascar/",
                "https://www.patriarchateofalexandria.com/heartfelt-welcome-for-his-beatitude-by-the-hellenic-community-of-madagascar/?lang=en",
                "https://www.patriarchateofalexandria.com/oloklirothike-i-poimantiki-episkepsi-tis-a-th-m-stin-madagaskari/?lang=en&print=print"
            ]
        },
    ],
    "ax-mahajanga": [
        {
            "id": "mg-ax-mahajanga-saint-nicholas-cathedral",
            "parent": "ax-mahajanga",
            "kind": "parish",
            "rank": "Cathedral",
            "name": "Cathedral of Saint Nicholas in Mahajanga",
            "local": "Cathédrale Saint-Nicolas de Majunga",
            "seat": "Mahajanga",
            "country": "MG",
            "checked": "2026-12-16",
            "address": [
                "Avenue Philibert Tsiranana, Mahajanga 401, Madagascar"
            ],
            "dedication": "Saint Nicholas",
            "sources": [
                "https://iedmag.com/panigyris-egkainia-agiou-nikolaou-matzougka/",
                "https://iedmag.com/en/parishes/",
                "https://rues-madagascar.openalfa.com/majunga/religion"
            ]
        },
        {
            "id": "mg-ax-ambovondramanesy-constantine-helen",
            "parent": "ax-mahajanga",
            "kind": "parish",
            "rank": "Parish",
            "name": "Church of Saints Constantine and Helen in Ambovondramanesy",
            "local": "Église des Saints Constantin et Hélène à Ambovondramanesy",
            "seat": "Ambovondramanesy",
            "country": "MG",
            "checked": "2026-12-16",
            "address": [
                "Samaria College, Ambovondramanesy, Ambalakida, Mahajanga II, Boeny, Madagascar"
            ],
            "dedication": "Saints Constantine and Helen",
            "sources": [
                "https://iedmag.com/en/parishes/",
                "https://cnlegis.gov.mg/uploads/LISTE_ET_EMPLACEMENT_BV.pdf#page=380",
                "https://iedmag.com/en/projects/"
            ]
        },
        {
            "id": "mg-ax-manonga-saint-alexander",
            "parent": "ax-mahajanga",
            "kind": "parish",
            "rank": "Parish",
            "name": "Church of Saint Alexander in Manonga",
            "local": "Église Saint-Alexandre de Manonga",
            "seat": "Manonga",
            "country": "MG",
            "checked": "2026-12-16",
            "address": [
                "Manonga, Sarobaratra, Tsaratanana, Betsiboka, Madagascar"
            ],
            "dedication": "Saint Alexander",
            "sources": [
                "https://iedmag.com/en/parishes/",
                "https://cnlegis.gov.mg/uploads/Del031-CENI-D-2023-VF1.pdf#page=186"
            ]
        },
        {
            "id": "mg-ax-masokoamena-saint-demetrios",
            "parent": "ax-mahajanga",
            "kind": "parish",
            "rank": "Parish",
            "name": "Church of Saint Demetrios in Masokoamena",
            "local": "Église Saint-Démétrios de Masokoamena",
            "seat": "Masokoamena",
            "country": "MG",
            "checked": "2026-12-16",
            "address": [
                "Masokoamena, Sarobaratra, Tsaratanana, Betsiboka, Madagascar"
            ],
            "dedication": "Saint Demetrios",
            "sources": [
                "https://iedmag.com/en/parishes/",
                "https://cnlegis.gov.mg/uploads/Del031-CENI-D-2023-VF1.pdf#page=186"
            ]
        },
        {
            "id": "mg-ax-port-berge-saint-nektarios",
            "parent": "ax-mahajanga",
            "kind": "parish",
            "rank": "Parish",
            "name": "Church of Saint Nektarios in Port Bergé",
            "local": "Église Saint-Nectaire de Port Bergé",
            "seat": "Port Bergé",
            "country": "MG",
            "checked": "2026-12-16",
            "dedication": "Saint Nektarios",
            "sources": [
                "https://iedmag.com/en/parishes/",
                "https://iedmag.com/en/projects/",
                "https://instat.mg/p/maep-monographie-region-sofia"
            ]
        },
        {
            "id": "mg-ax-antsohihy-saint-basil-great",
            "parent": "ax-mahajanga",
            "kind": "parish",
            "rank": "Parish",
            "name": "Church of Saint Basil the Great in Antsohihy",
            "local": "Église Saint-Basile-le-Grand d'Antsohihy",
            "seat": "Antsohihy",
            "country": "MG",
            "checked": "2026-12-16",
            "address": [
                "Ambalabe, Antsohihy, Sofia, Madagascar"
            ],
            "dedication": "Saint Basil the Great",
            "sources": [
                "https://iedmag.com/en/parishes/",
                "https://iedmag.com/en/antsohihy-megas-vasileios-en/",
                "https://iedmag.com/en/projects/"
            ]
        },
        {
            "id": "mg-ax-ambanja-saint-charalambos",
            "parent": "ax-mahajanga",
            "kind": "parish",
            "rank": "Parish",
            "name": "Church of Saint Charalambos in Ambanja",
            "local": "Église Saint-Charalampe d'Ambanja",
            "seat": "Ambanja",
            "country": "MG",
            "checked": "2026-12-16",
            "dedication": "Saint Charalambos",
            "sources": [
                "https://iedmag.com/en/parishes/",
                "https://iedmag.com/en/ambanja-agios-charalampos-en/",
                "https://iedmag.com/periodeia-christougenna-deyteri-imera/"
            ]
        },
        {
            "id": "mg-ax-antsiranana-holy-archangels",
            "parent": "ax-mahajanga",
            "kind": "parish",
            "rank": "Parish",
            "name": "Church of the Holy Archangels Michael and Gabriel in Antsiranana",
            "local": "Église des Saints-Archanges Michel et Gabriel à Diego-Suarez",
            "seat": "Antsiranana",
            "country": "MG",
            "checked": "2026-12-16",
            "dedication": "Holy Archangels Michael and Gabriel",
            "sources": [
                "https://iedmag.com/en/parishes/",
                "https://iedmag.com/fr/episkopikes-egkatastaseis-taxiarches-diego-fr/"
            ]
        },
        {
            "id": "mg-ax-sambava-ambohimanarina-saint-spyridon",
            "parent": "ax-mahajanga",
            "kind": "parish",
            "rank": "Parish",
            "name": "Church of Saint Spyridon in Ambohimanarina, Sambava",
            "local": "Église Saint-Spyridon d'Ambohimanarina, Sambava",
            "seat": "Ambohimanarina",
            "country": "MG",
            "checked": "2026-12-16",
            "dedication": "Saint Spyridon",
            "sources": [
                "https://iedmag.com/en/parishes/",
                "https://iedmag.com/en/projects/"
            ]
        },
        {
            "id": "mg-ax-sambava-ambohimanarina-cosmas-damian",
            "parent": "ax-mahajanga",
            "kind": "parish",
            "rank": "Church",
            "name": "Church of the Holy Unmercenaries Cosmas and Damian in Ambohimanarina, Sambava",
            "local": "Église des Saints Anargyres Côme et Damien d'Ambohimanarina, Sambava",
            "seat": "Ambohimanarina",
            "country": "MG",
            "checked": "2026-12-16",
            "dedication": "Holy Unmercenaries Cosmas and Damian",
            "sources": [
                "https://iedmag.com/en/parishes/"
            ]
        },
        {
            "id": "mg-ax-antalaha-zechariah-elizabeth",
            "parent": "ax-mahajanga",
            "kind": "parish",
            "rank": "Parish",
            "name": "Church of Saints Zechariah and Elizabeth in Antalaha",
            "local": "Église des Saints Zacharie et Élisabeth d'Antalaha",
            "seat": "Antalaha",
            "country": "MG",
            "checked": "2026-12-16",
            "dedication": "Saints Zechariah and Elizabeth",
            "sources": [
                "https://iedmag.com/en/parishes/"
            ]
        },
        {
            "id": "mg-ax-ambinany-saint-nektarios",
            "parent": "ax-mahajanga",
            "kind": "parish",
            "rank": "Community",
            "name": "Community of Saint Nektarios in Ambinany",
            "local": "Communauté Saint-Nectaire d'Ambinany",
            "seat": "Ambinany",
            "country": "MG",
            "checked": "2026-12-16",
            "dedication": "Saint Nektarios",
            "sources": [
                "https://iedmag.com/en/parishes/"
            ]
        },
    ],
    "ax-toliara": [
        {
            "id": "mg-ax-toliara-saint-andrew",
            "parent": "ax-toliara",
            "kind": "parish",
            "rank": "Church",
            "name": "Holy Church of Saint Andrew in Toliara",
            "local": "Ιερός Ναός του Αγίου Ανδρέα",
            "seat": "Toliara",
            "country": "MG",
            "sources": [AX_SAINT_ANDREW_EN, AX_SAINT_ANDREW_EL, AX_TOLIARA],
        },
        {
            "id": "mg-ax-toliara-saint-chrysostom-papasarantopoulos",
            "parent": "ax-toliara",
            "kind": "parish",
            "rank": "Cathedral",
            "name": "Cathedral of Saint Chrysostom Papasarantopoulos in Toliara",
            "local": "Ιερός Ναός Αγίου Χρυσοστόμου Παπασαραντοπούλου",
            "seat": "Toliara",
            "country": "MG",
            "checked": "2026-12-16",
            "dedication": "Saint Chrysostom Papasarantopoulos",
            "sources": [
                "https://orthodoxmission.org.gr/2026/08/thyranoixia-at-the-first-church-of-st-chrysostom-pagkosmios/",
                "https://orthodoxmission.org.gr/2026/10/visits-by-the-apostles-to-the-offices-of-sisterhood/",
                "https://www.orthodoxdiocesesthmadagascar.org.mg/faith-in-action"
            ]
        },
        {
            "id": "mg-ax-toliara-joseph-hesychast-monastery",
            "parent": "ax-toliara",
            "kind": "monastery",
            "rank": "Monastery",
            "name": "Monastery of Saint Joseph the Hesychast in Toliara",
            "local": "Ιερά Μονή Οσίου Ιωσήφ του Ησυχαστού",
            "seat": "Toliara",
            "country": "MG",
            "checked": "2026-12-16",
            "dedication": "Saint Joseph the Hesychast",
            "sources": [
                "https://anastasiosk.blogspot.com/2026/08/blog-post_838.html",
                "https://www.orthodoxianewsagency.gr/sinenteykseis/o-episkopos-toliaras-kai-notiou-madagaskaris-mila-sto-ope-gr-gia-to-proto-monastiri-tou-iosif-tou-isyxasti-stin-afriki/",
                "https://orthodox-world.org/en/i/27347/madagascar/toliara/toliara/monastery/st.-joseph-the-hesychast-orthodox-monastery"
            ]
        },
    ],
    "ru-south-africa": [
        {
            "id": "mg-ru-madagascar-north-deanery",
            "parent": "ru-south-africa",
            "name": "Northern Deanery of Madagascar",
            "local": "Северное благочиние Республики Мадагаскар",
            "kind": "diocese",
            "rank": "Deanery",
            "country": "MG",
            "checked": "2026-12-16",
            "emails": [
                "vacilios.randrian@gmail.com"
            ],
            "contact_checked": "2026-12-16",
            "contact_sources": [
                "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/"
            ],
            "sources": [
                "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/",
                "https://exarchate-africa.ru/dioceses_cat/yuzhno-afrikanskaya-eparhiya/",
                "https://exarchate-africa.ru/en/documents-en/southern-and-northern-church-districts-established-within-the-south-african-diocese-in-the-republic-of-madagascar/"
            ]
        },
        {
            "id": "mg-ru-madagascar-south-deanery",
            "parent": "ru-south-africa",
            "name": "Southern Deanery of Madagascar",
            "local": "Южное благочиние Республики Мадагаскар",
            "kind": "diocese",
            "rank": "Deanery",
            "country": "MG",
            "checked": "2026-12-16",
            "emails": [
                "ramarosonbrunonicolas637@gmail.com"
            ],
            "contact_checked": "2026-12-16",
            "contact_sources": [
                "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/"
            ],
            "sources": [
                "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/",
                "https://exarchate-africa.ru/dioceses_cat/yuzhno-afrikanskaya-eparhiya/",
                "https://exarchate-africa.ru/en/documents-en/southern-and-northern-church-districts-established-within-the-south-african-diocese-in-the-republic-of-madagascar/"
            ]
        },
        parish(
            "mg-ru-mahajanga-nectarios-aegina",
            "Parish of Saint Nectarios of Aegina in Mahajanga",
            "Приход святителя Нектария Эгинского в г. Махадзанга",
            "Mahajanga",
            [RU_ROSTER, RU_NECTARIOS],
        ),
        parish(
            "mg-ru-morahita-nicholas",
            "Parish of Saint Nicholas the Wonderworker in Morahita",
            "Приход святителя Николая Чудотворца в с. Мурахита",
            "Morahita",
            [RU_ROSTER],
        ),
        parish(
            "mg-ru-amparaky-transfiguration",
            "Parish of the Transfiguration of the Lord in Amparaky",
            "Приход Преображения Господня в с. Ампараки",
            "Amparaky",
            [RU_AMPARAKY, RU_ROSTER],
        ),
        parish(
            "mg-ru-antananarivo-archangel-michael",
            "Parish of the Archangel Michael in Antananarivo",
            "Приход Архистратига Божия Михаила в г. Антананариву",
            "Antananarivo",
            [RU_ARCHANGEL, RU_ROSTER],
        ),
        parish(
            "mg-ru-ambatondrazaka-apostle-mark",
            "Parish of the Apostle Mark in Ambatondrazaka",
            "Приход апостола Марка в с. Амбатундразака",
            "Ambatondrazaka",
            [RU_MARK, RU_NATIVITY],
        ),
        parish(
            "mg-ru-ambatondrazaka-nativity-theotokos",
            "Parish of the Nativity of the Most Holy Theotokos in Ambatondrazaka",
            "Приход Рождества Пресвятой Богородицы в г. Амбатундразака",
            "Ambatondrazaka",
            [RU_NATIVITY, RU_ROSTER],
        ),
        parish(
            "mg-ru-tanjombato-matrona-moscow",
            "Parish of Blessed Matrona of Moscow in Tanjombato",
            "Приход блаженной Матроны Московской в Тандзомбату",
            "Tanjombato",
            [RU_MATRONA, RU_ANTSIRABE],
        ),
        parish(
            "mg-ru-andamoti-leonidas-alexandria",
            "Parish of the Martyr Leonidas of Alexandria in Andamoti",
            "Приход мученика Леонида Александрийского в с. Андамути",
            "Andamoti",
            [RU_LEONIDAS, RU_ROSTER],
        ),
        parish(
            "mg-ru-antsirabe-nicholas",
            "Parish of Saint Nicholas the Wonderworker in Antsirabe",
            "Приход святителя Николая Чудотворца в г. Анцирабе",
            "Antsirabe",
            [RU_ANTSIRABE, RU_ROSTER],
        ),
        parish(
            "mg-ru-belambo-nicholas",
            "Parish of Saint Nicholas the Wonderworker in Belambo",
            "Приход святителя Николая Чудотворца в г. Беламбо",
            "Belambo",
            [RU_BELAMBO_BARBARA, RU_ROSTER],
        ),
        parish(
            "mg-ru-andapa-peter-paul",
            "Parish of the Holy Chief Apostles Peter and Paul in Andapa",
            "Приход первоверховных апостолов Петра и Павла в с. Андапа",
            "Andapa",
            [RU_PETER_PAUL, RU_ROSTER],
        ),
        parish(
            "mg-ru-sambava-crescens",
            "Parish of the Martyr Crescens in Sambava",
            "Приход мученика Крискента в с. Самбава",
            "Sambava",
            [RU_CRESCENS, RU_ROSTER],
        ),
        parish(
            "mg-ru-morondava-meeting-lord",
            "Community of the Meeting of the Lord near Morondava",
            "Община Сретения Господня в окрестностях г. Мурундава",
            "Morondava",
            [RU_MEETING, RU_ROSTER],
            "Community",
        ),
        parish(
            "mg-ru-toamasina-holy-trinity",
            "Parish of the Holy Trinity in Toamasina",
            "Приход Святой Троицы в Туамасине",
            "Toamasina",
            [RU_TRINITY, RU_AMBONDROMAMY],
        ),
        parish(
            "mg-ru-ambondromamy-nicholas",
            "Parish of Saint Nicholas the Wonderworker in Ambondromamy",
            "Приход святителя Николая Чудотворца в с. Амбундрумами",
            "Ambondromamy",
            [RU_AMBONDROMAMY, RU_ROSTER],
        ),
        parish(
            "mg-ru-ankizandava-annunciation",
            "Parish of the Annunciation of the Most Holy Theotokos in Ankizandava",
            "Приход Благовещения Пресвятой Богородицы в с. Анкидзандава",
            "Ankizandava",
            [RU_ANNUNCIATION, RU_ROSTER],
        ),
        parish(
            "mg-ru-tanamilihitse-barbara",
            "Parish of the Great Martyr Barbara in Tanamilihitse",
            "Приход великомученицы Варвары в с. Танамилихице",
            "Tanamilihitse",
            [RU_BELAMBO_BARBARA, RU_ROSTER],
        ),
    ],
}

EXPECTED = {
    "ax-antananarivo": 2,
    "ax-mahajanga": 12,
    "ax-toliara": 3,
    "ru-south-africa": 19,
}
EXPECTED_TOTAL = 36
RUSSIAN_DEANERIES = {
    "mg-ru-madagascar-north-deanery",
    "mg-ru-madagascar-south-deanery",
}
ENGLISH_NAMES = {
    row["id"]: row["name"]
    for rows in ROWS.values()
    for row in rows
}
ENGLISH_SEATS = {
    row["seat"]: row["seat"]
    for rows in ROWS.values()
    for row in rows
    if row.get("seat")
}


def clean(source):
    row = {
        key: value for key, value in source.items()
        if value not in (None, "", [])
    }
    row.setdefault("checked", CHECKED)
    sources = list(row.get("sources") or [])
    if not sources or len(sources) > 3:
        raise ValueError("%s must cite one to three sources" % row.get("id"))
    if not all(str(url).startswith("https://") for url in sources):
        raise ValueError("%s carries a non-HTTPS source" % row.get("id"))
    row["sources"] = sources
    row["cite"] = list(sources)
    rendered = json.dumps(row, ensure_ascii=False)
    if any(mark in rendered for mark in ("\u2013", "\u2014", "\ufffd")):
        raise ValueError("%s carries forbidden punctuation or encoding" %
                         row.get("id"))
    return row


def build():
    payloads = {}
    seen = set(ROWS)
    for parent, source_rows in ROWS.items():
        rows = []
        branch_parents = {parent}
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            if not row_id or row_id in seen:
                raise ValueError("duplicate or missing id: %s" % row_id)
            if not re.fullmatch(r"[a-z0-9-]+", row_id):
                raise ValueError("%s is not a stable ASCII id" % row_id)
            if row.get("parent") not in branch_parents:
                raise ValueError("%s hangs off the wrong parent" % row_id)
            if row.get("country") != "MG":
                raise ValueError("%s is outside Madagascar" % row_id)
            if row.get("kind") == "diocese":
                if (
                        parent != "ru-south-africa" or row_id not in RUSSIAN_DEANERIES or
                        row.get("rank") != "Deanery" or row.get("parent") != parent):
                    raise ValueError("%s is not a Madagascar deanery" % row_id)
                branch_parents.add(row_id)
            elif row.get("kind") not in {"parish", "monastery"}:
                raise ValueError("%s has an unsupported kind" % row_id)
            if not row.get("name") or not row.get("local"):
                raise ValueError("%s lacks a usable name" % row_id)
            seen.add(row_id)
            rows.append(row)
        if parent == "ru-south-africa":
            if branch_parents - {parent} != RUSSIAN_DEANERIES:
                raise ValueError("Madagascar deanery roster is out of sync")
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s must publish exactly %d rows" %
                             (parent, EXPECTED[parent]))
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "country": "MG",
            "rows": rows,
        }
    if set(ENGLISH_NAMES) != seen - set(ROWS):
        raise ValueError("Madagascar English name map is out of sync")
    if sum(len(payload["rows"]) for payload in payloads.values()) != EXPECTED_TOTAL:
        raise ValueError("Madagascar must publish exactly %d rows" % EXPECTED_TOTAL)
    return payloads


def validate_candidate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if ledger.get("v") != 1 or ledger.get("country") != "MG":
        raise ValueError(
            "Madagascar candidate ledger has the wrong schema or country"
        )
    if ledger.get("checked") != FOLLOWUP_CHECKED:
        raise ValueError("Madagascar candidate ledger check date is out of sync")
    summary = ledger.get("published_summary") or {}
    expected_summary = {
        **EXPECTED,
        "russian_roster_total": 30,
        "russian_aggregate_only_remainder": 13,
        "new_subordinate_bodies": EXPECTED_TOTAL,
        "total": EXPECTED_TOTAL,
    }
    if summary != expected_summary:
        raise ValueError("Madagascar candidate ledger totals are out of sync")
    required_lists = ("candidates", "official_jurisdiction_audit")
    for key in required_lists:
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Madagascar candidate ledger lacks %s" % key)
    candidate_ids = []
    for item in ledger["candidates"]:
        candidate_id = item.get("candidate_id")
        if not candidate_id or not re.fullmatch(r"[a-z0-9-]+", candidate_id):
            raise ValueError("candidate ledger carries an invalid id")
        if item.get("country") != "MG":
            raise ValueError("%s is outside Madagascar" % candidate_id)
        candidate_ids.append(candidate_id)
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Madagascar candidate ledger has duplicate ids")
    for section in required_lists:
        for item in ledger[section]:
            sources = item.get("sources") or []
            if not sources or len(sources) > 3:
                raise ValueError(
                    "Madagascar ledger item must cite one to three sources"
                )
            if not all(str(url).startswith("https://") for url in sources):
                raise ValueError(
                    "Madagascar ledger item carries a non-HTTPS source"
                )
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in ("\u2013", "\u2014", "\ufffd")):
        raise ValueError("Madagascar candidate ledger has forbidden punctuation")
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
        print("directory Madagascar: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print(
            "Madagascar: %d current officially named bodies across "
            "%d jurisdictional parents" % (EXPECTED_TOTAL, len(EXPECTED))
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
