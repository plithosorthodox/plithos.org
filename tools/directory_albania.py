#!/usr/bin/env python3
"""Validated current Orthodox bodies in Albania.

The Church of Albania's 2026 organization page names fifteen current
cathedrals and churches and seven current monastic houses. Current official
Fier material names another six churches. It does not expose a complete parish
roster. Older construction and restoration galleries are therefore kept in
the candidate ledger instead of being presented as proof of current worship.

    python tools/directory_albania.py --check
    python tools/directory_albania.py --dump
"""

import argparse
import json
import sys
from pathlib import Path


CHECKED = "2026-11-15"

ORGANIZATION = (
    "https://orthodoxalbania.org/2026/"
    "organizimi-kishtar-kisha-orthodhokse-autoqefale-e-shqiperise-2026/"
)
ORGANIZATION_EN = (
    "https://orthodoxalbania.org/2026/en/church-organization-2026/"
)
CONTACTS = (
    "https://orthodoxalbania.org/2026/2020/04/14/"
    "informacione-kontakti/"
)
FIER_CURRENT = (
    "https://orthodoxalbania.org/2026/2026/04/02/"
    "radio-ngjallja-vepra-katekitike-e-mitropolise-se-apollonise-dhe-"
    "fierit-ne-muajin-mars-2026/"
)


def row(row_id, parent, name, local, rank, kind="parish", address=None,
        sources=None):
    value = {
        "id": row_id,
        "parent": parent,
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "country": "AL",
        "sources": list(sources or [ORGANIZATION, ORGANIZATION_EN]),
    }
    if address:
        value["address"] = list(address)
    return value


ROWS = {
    "al-tirana-durres": [
        row(
            "al-tirana-resurrection-cathedral", "al-tirana-durres",
            "Resurrection of Christ Cathedral in Tirana",
            "Katedralja Ngjallja e Krishtit, Tiranë", "Cathedral",
            address=["Rruga Ibrahim Rugova", "Tiranë, Albania"],
        ),
        row(
            "al-tirana-annunciation", "al-tirana-durres",
            "Annunciation of the Theotokos Church in Tirana",
            "Kisha Ungjillëzimi i Hyjlindëses, Tiranë", "Church",
            address=["Tirana, Albania"],
        ),
        row(
            "al-durres-paul-astius", "al-tirana-durres",
            "Apostle Paul and Saint Astius Church in Durrës",
            "Kisha Apostull Pavli e Shën Asti, Durrës", "Church",
            address=["Durrës, Albania"],
        ),
        row(
            "al-kavaje-nicholas", "al-tirana-durres",
            "Saint Nicholas Church in Kavajë",
            "Kisha Shën Nikolla, Kavajë", "Church",
            address=["Kavajë, Albania"],
        ),
        row(
            "al-shkoder-nativity-christ", "al-tirana-durres",
            "Nativity of Christ Church in Shkodër",
            "Kisha Lindja e Krishtit, Shkodër", "Church",
            address=["Shkodër, Albania"],
        ),
    ],
    "al-apollonia-fier": [
        row(
            "al-fier-george-cathedral", "al-apollonia-fier",
            "Saint George Cathedral in Fier",
            "Katedralja e Shën Gjergjit, Fier", "Cathedral",
            address=["Lagjja 1 Maji", "Rruga Jani Bakalli", "Fier, Albania"],
            sources=[ORGANIZATION, CONTACTS, FIER_CURRENT],
        ),
        row(
            "al-ndernenas-annunciation", "al-apollonia-fier",
            "Annunciation of the Theotokos Church in Ndërnënas",
            "Kisha e Ungjillëzimit të Hyjlindëses Mari, Ndërnënas",
            "Church", address=["Ndërnënas, Albania"],
            sources=[FIER_CURRENT],
        ),
        row(
            "al-libofshe-george", "al-apollonia-fier",
            "Saint George Church in Libofshë",
            "Kisha Shën Gjergji, Libofshë", "Church",
            address=["Libofshë, Albania"], sources=[FIER_CURRENT],
        ),
        row(
            "al-agim-transfiguration", "al-apollonia-fier",
            "Transfiguration of the Lord Church in Agim",
            "Kisha Metamorfoza e Zotit Krisht, Agim", "Church",
            address=["Agim, Albania"], sources=[FIER_CURRENT],
        ),
        row(
            "al-pojan-dormition", "al-apollonia-fier",
            "Dormition of the Theotokos Church in Pojan",
            "Kisha Fjetja e Hyjlindëses Mari, Pojan", "Church",
            address=["Pojan, Albania"], sources=[FIER_CURRENT],
        ),
        row(
            "al-sheqishte-mary", "al-apollonia-fier",
            "Saint Mary Church in Sheqishte",
            "Kisha Shën Maria, Sheqishtë", "Church",
            address=["Sheqishtë, Albania"], sources=[FIER_CURRENT],
        ),
    ],
    "al-elbasan": [
        row(
            "al-elbasan-nicholas", "al-elbasan",
            "Saint Nicholas Church in Elbasan",
            "Kisha Shën Nikolla, Elbasan", "Church",
            address=["Elbasan, Albania"],
        ),
        row(
            "al-elbasan-athanasius", "al-elbasan",
            "Saint Athanasius Church in Elbasan",
            "Kisha Shën Athanasi, Elbasan", "Church",
            address=["Elbasan, Albania"],
        ),
    ],
    "al-berat": [
        row(
            "al-berat-demetrius-cathedral", "al-berat",
            "Saint Demetrius Cathedral in Berat",
            "Katedralja Shën Dhimitri, Berat", "Cathedral",
            address=["Berat, Albania"],
        ),
        row(
            "al-vlore-holy-theodores", "al-berat",
            "Holy Theodores Church in Vlorë",
            "Kisha Shën Theodhorët, Vlorë", "Church",
            address=["Vlorë, Albania"],
        ),
        row(
            "al-lushnje-george", "al-berat",
            "Saint George Church in Lushnje",
            "Kisha Shën Gjergji, Lushnjë", "Church",
            address=["Lushnjë, Albania"],
        ),
    ],
    "al-gjirokaster": [
        row(
            "al-gjirokaster-resurrection-cathedral", "al-gjirokaster",
            "Resurrection of Christ Cathedral in Gjirokastër",
            "Katedralja Ngjallja e Krishtit, Gjirokastër", "Cathedral",
            address=["Gjirokastër, Albania"],
        ),
        row(
            "al-sarande-charalambos", "al-gjirokaster",
            "Saint Charalambos Church in Sarandë",
            "Kisha Shën Harallambi, Sarandë", "Church",
            address=["Sarandë, Albania"],
        ),
        row(
            "al-himare-all-saints", "al-gjirokaster",
            "All Saints Church in Himarë",
            "Kisha Gjithë Shenjtorët, Himarë", "Church",
            address=["Himarë, Albania"],
        ),
    ],
    "al-korce": [
        row(
            "al-korce-resurrection-cathedral", "al-korce",
            "Resurrection of Christ Cathedral in Korçë",
            "Katedralja Ngjallja e Krishtit, Korçë", "Cathedral",
            address=["Korçë, Albania"],
        ),
        row(
            "al-pogradec-resurrection", "al-korce",
            "Resurrection of Christ Church in Pogradec",
            "Kisha Ngjallja e Krishtit, Pogradec", "Church",
            address=["Pogradec, Albania"],
        ),
    ],
    "albania": [
        row(
            "al-shen-vlash-monastery", "albania",
            "Holy New Monastery of Saint Vlash in Durrës",
            "Manastiri i Shenjtë i Ri i Shën Vlashit", "Monastery",
            kind="monastery", address=["Shën Vlash", "Durrës, Albania"],
        ),
        row(
            "al-shen-vlash-myrrhbearers-skete", "albania",
            "Skete of the Myrrh-bearing Women in Shën Vlash",
            "Skiti i Miroprurëseve", "Skete", kind="monastery",
            address=["Shën Vlash", "Durrës, Albania"],
        ),
        row(
            "al-ardenice-nativity-monastery", "albania",
            "Nativity of the Theotokos Monastery in Ardenicë",
            "Manastiri Lindja e Hyjlindëses", "Monastery",
            kind="monastery", address=["Ardenicë, Albania"],
        ),
        row(
            "al-kolkondas-cosmas-monastery", "albania",
            "Saint Cosmas Monastery in Kolkondas",
            "Manastiri Shën Kozmai", "Monastery", kind="monastery",
            address=["Kolkondas, Albania"],
        ),
        row(
            "al-dhermi-life-giving-spring-monastery", "albania",
            "Life-giving Spring Monastery in Dhërmi",
            "Manastiri Burimi Jetëdhënës", "Monastery", kind="monastery",
            address=["Dhërmi, Albania"],
        ),
        row(
            "al-qeparo-demetrius-monastery", "albania",
            "Saint Demetrius Monastery in Qeparo",
            "Manastiri Shën Dhimitri", "Monastery", kind="monastery",
            address=["Qeparo, Albania"],
        ),
        row(
            "al-gjirokaster-anne-skete", "albania",
            "Saint Anna Skete in Gjirokastër",
            "Skiti i Shën Anës", "Skete", kind="monastery",
            address=["Gjirokastër, Albania"],
        ),
    ],
}


ROWS['al-tirana-durres'].extend([
    {
        'id': 'al-tirana-procopius',
        'parent': 'al-tirana-durres',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Procopius Church in Tirana',
        'local': 'Kisha e Shën Prokopit, Tiranë',
        'country': 'AL',
        'seat': 'Tiranë',
        'address': ['Parku i Madh i Tiranës', 'Tiranë, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/07/08/radio-ngjallja-u-kremtua-me-gezim-festa-e-shen-prokopit-ne-tirane-8-korrik-2026/',
         'https://asetcenter.al/wp-content/uploads/2022/11/revista-shqip.pdf#page=25',
         'https://orthodoxalbania.org/2026/en/2020/11/03/the-feast-of-st-prokopios-the-patron-saint-of-tirana-celebrated-with-joy-in-the-church-holding-his-name/'],
        'checked': '2026-12-16',
    },
])

ROWS['al-elbasan'].extend([
    {
        'id': 'al-elbasan-kala-nativity-theotokos',
        'parent': 'al-elbasan',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Nativity of the Theotokos Parish in Kala, Elbasan',
        'local': 'Famullia Orthodhokse Lindja e Hyjlindëses Mari, Kala, Elbasan',
        'country': 'AL',
        'seat': 'Elbasan',
        'address': ['Rruga Saveta Mishta', 'Kala, Elbasan, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/12/13/e-diela-xi-e-llukait-ne-kala-elbasan/',
         'https://orthodoxalbania.org/2026/2026/12/15/elbasan-pershpirtje-episkop-visarion-xhuvani/',
         'https://lovinalbania.com/attractions/elbasan-county/elbasan/saint-marys-church-elbasan/'],
        'checked': '2026-12-16',
    },
])

ROWS['al-gjirokaster'].extend([
    {
        'id': 'al-gjirokaster-sophianos-chapel',
        'parent': 'al-gjirokaster-resurrection-cathedral',
        'kind': 'parish',
        'rank': 'Chapel',
        'name': 'Saint Sophianos Chapel at Resurrection of Christ Cathedral in Gjirokastër',
        'local': 'Kishëza e Shën Sofianoit pranë Katedrales Ngjallja e Krishtit, Gjirokastër',
        'country': 'AL',
        'seat': 'Gjirokastër',
        'address': ['Katedralja Ngjallja e Krishtit', 'Gjirokastër, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/11/26/ardhja-e-lipsaneve-te-shenjta-dhe-shenjterimi-i-kishezes-se-shen-sofianoit-ne-gjirokaster/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-sarande-forty-martyrs-chapel',
        'parent': 'al-sarande-charalambos',
        'kind': 'parish',
        'rank': 'Chapel',
        'name': 'Holy Forty Martyrs Chapel at Saint Charalambos Church in Sarandë',
        'local': 'Kishëza e Dyzet Martirëve në Kishën e Shën Harallambit, Sarandë',
        'country': 'AL',
        'seat': 'Sarandë',
        'address': ['Kisha e Shën Harallambit', 'Sarandë, Albania'],
        'sources': ['https://media.ngjallja.org/shenjterohet-kisheza-e-40-martireve-ne-sarande-nje-trashegimi-e-gjalle-e-besimit-orthodhoks',
         'https://orthodoxtimes.com/chapel-of-the-forty-martyrs-inaugurated-in-saranda/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-permet-nicholas',
        'parent': 'al-gjirokaster',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Nicholas Church in Përmet',
        'local': 'Kisha e Shën Nikollës, Përmet',
        'country': 'AL',
        'seat': 'Përmet',
        'address': ['Përmet, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/12/06/permet-shen-nikolla-joan-20261206-sq/',
         'https://orthodoxalbania.org/2026/2026/12/04/njoftim-mitropolia-gjirokastres-liturgji-panigjirike-permet-shen-nikolla-6-dhjetor-2026/',
         'https://bashkiapermet.gov.al/objekte-kulti/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-permet-paraskevi',
        'parent': 'al-gjirokaster',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Paraskevi Church in Përmet',
        'local': 'Kisha Shën Parashqevia, Përmet',
        'country': 'AL',
        'seat': 'Përmet',
        'address': ['Rruga Shën Premte', 'Përmet, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/organizimi-kishtar-2026/',
         'https://akt.gov.al/atraksionet/kisha-e-shen-premtes/',
         'https://lovinalbania.com/attractions/gjirokaster-county/permet/church-of-saint-friday-permet/'],
        'checked': '2026-12-16',
        'phones': ['+355 69 621 0626'],
        'contact_sources': ['https://orthodoxalbania.org/2026/organizimi-kishtar-2026/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'al-benje-entrance-theotokos',
        'parent': 'al-gjirokaster',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Entrance of the Theotokos into the Temple Church in Bënjë',
        'local': 'Kisha e Hyrjes në Tempull të Hyjlindëses Mari, Bënjë',
        'country': 'AL',
        'seat': 'Bënjë',
        'address': ['Bënjë, Përmet, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/11/21/liturgji-hyjnore-ne-kishen-e-hyrjes-ne-tempull-te-hyjlindeses-mari-ne-benje-te-permetit/',
         'https://orthodoxalbania.org/2026/organizimi-kishtar-2026/',
         'https://orthodoxalbania.org/2026/2013/04/13/permet/'],
        'checked': '2026-12-16',
        'phones': ['+355 69 691 7314'],
        'contact_sources': ['https://orthodoxalbania.org/2026/organizimi-kishtar-2026/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'al-zminec-nicholas',
        'parent': 'al-gjirokaster',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Nicholas Church in Zminec',
        'local': 'Kisha e Shën Nikollës, Zminec',
        'country': 'AL',
        'seat': 'Zminec',
        'address': ['Zminec, Finiq, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/12/02/liturgji-hyjnore-dhe-misteri-i-marteses-ne-kishen-e-shen-nikolles-ne-zminec-te-finiqit/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-polican-archangels',
        'parent': 'al-gjirokaster',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Holy Archangels Church in Poliçan, Pogon',
        'local': 'Kisha e Kryeengjëjve, Poliçan',
        'country': 'AL',
        'seat': 'Poliçan',
        'address': ['Poliçan, Pogon, Dropull, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/organizimi-kishtar-2026/',
         'https://rtsh.al/rti/en/taxharikeve-church-a-jewel-of-pogons-cultural-heritage/'],
        'checked': '2026-12-16',
        'phones': ['+355 69 331 3105'],
        'contact_sources': ['https://orthodoxalbania.org/2026/organizimi-kishtar-2026/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'al-terihat-paraskevi',
        'parent': 'al-gjirokaster',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Paraskevi Pilgrimage Church in Terihat',
        'local': 'Kisha e Shën Parashqevisë, Terihat',
        'country': 'AL',
        'seat': 'Terihat',
        'address': ['Terihat, Dropull, Albania'],
        'sources': ['https://media.ngjallja.org/agripni-ne-kishen-e-shen-parashqevise-ne-terihat-dropull',
         'https://orthodoxtimes.com/metropolitan-of-gjirokaster-consecrates-st-paraskeva-pilgrimage-church-in-albania/'],
        'checked': '2026-12-16',
    },
])

ROWS['al-berat'].extend([
    {
        'id': 'al-zvernec-life-giving-spring',
        'parent': 'al-berat',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Life-giving Spring Church in Zvërnec',
        'local': 'Kisha Burimi Jetëdhënës, Zvërnec',
        'country': 'AL',
        'address': ['Zvërnec, Vlorë, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/11/11/vizite-baritore-e-mitropolitit-asti-ne-enorite-e-vlores/',
         'https://media.ngjallja.org/takim-shpirteror-i-mitropolitit-te-beratit-vlores-dhe-kanines-hiresise-se-tij-z-asti-me-besimtaret-orthodhokse-ne-kishen-burimi-jetedhenes-ne-fshatin-zvernec',
         'https://citizens.al/wp-content/uploads/2026/06/VSM-Raport-Paraprak-05_09_2021.pdf#page=77'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-narte-kyriaki',
        'parent': 'al-berat',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Kyriaki Church in Nartë',
        'local': 'Kisha Shën e Diela, Nartë',
        'country': 'AL',
        'address': ['Nartë, Vlorë, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/11/11/vizite-baritore-e-mitropolitit-asti-ne-enorite-e-vlores/',
         'https://citizens.al/wp-content/uploads/2026/06/VSM-Raport-Paraprak-05_09_2021.pdf#page=77'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-bestrove-five-martyrs',
        'parent': 'al-berat',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Holy Five Martyrs Church in Bestrovë',
        'local': 'Kisha Pesë Martirët, Bestrovë',
        'country': 'AL',
        'address': ['Bestrovë, Vlorë, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/11/11/vizite-baritore-e-mitropolitit-asti-ne-enorite-e-vlores/',
         'https://orthodoxalbania.org/2026/wp-content/uploads/2020/11/GAZETA-Janar-2008.pdf#page=3'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-poro-nicholas',
        'parent': 'al-berat',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Nicholas Church in Poro',
        'local': 'Kisha Shën Nikolla, Poro',
        'country': 'AL',
        'address': ['Poro, Vlorë, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/11/11/vizite-baritore-e-mitropolitit-asti-ne-enorite-e-vlores/',
         'https://citizens.al/wp-content/uploads/2026/06/VSM-Raport-Paraprak-05_09_2021.pdf#page=77',
         'https://orthodoxalbania.org/2026/wp-content/uploads/2020/11/GAZETA-Janar-2008.pdf#page=3'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-novosele-resurrection',
        'parent': 'al-berat',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Resurrection of Christ Church in Novoselë',
        'local': 'Kisha Ngjallja e Krishtit, Novoselë',
        'country': 'AL',
        'address': ['Novoselë, Vlorë, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/11/11/vizite-baritore-e-mitropolitit-asti-ne-enorite-e-vlores/',
         'https://citizens.al/wp-content/uploads/2026/06/VSM-Raport-Paraprak-05_09_2021.pdf#page=77',
         'https://orthodoxalbania.org/2026/wp-content/uploads/2020/11/GAZETA-Janar-2008.pdf#page=3'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-mekat-demetrius',
        'parent': 'al-berat',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Demetrius Church in Mëkat',
        'local': 'Kisha Shën Dhimitri, Mëkat',
        'country': 'AL',
        'address': ['Mëkat, Vlorë, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/11/11/vizite-baritore-e-mitropolitit-asti-ne-enorite-e-vlores/',
         'https://orthodoxalbania.org/2026/wp-content/uploads/2020/11/GAZETA-Janar-2008.pdf#page=3'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-beshisht-saviour',
        'parent': 'al-berat',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Christ the Saviour Church in Beshisht',
        'local': 'Kisha Shën Sotiri, Beshisht',
        'country': 'AL',
        'address': ['Beshisht, Vlorë, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/11/11/vizite-baritore-e-mitropolitit-asti-ne-enorite-e-vlores/',
         'https://citizens.al/wp-content/uploads/2026/06/VSM-Raport-Paraprak-05_09_2021.pdf#page=77'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-selenice-athanasius',
        'parent': 'al-berat',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Athanasius Church in Selenicë',
        'local': 'Kisha Shën Athanasi, Selenicë',
        'country': 'AL',
        'address': ['Selenicë, Vlorë, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/11/11/vizite-baritore-e-mitropolitit-asti-ne-enorite-e-vlores/',
         'https://kryeministria.al/newsroom/legalizohet-kisha-e-shen-athanasit-ne-selenice/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-zvernec-dormition-monastery',
        'parent': 'al-berat',
        'kind': 'monastery',
        'rank': 'Monastery',
        'name': 'Dormition of the Theotokos Monastery in Zvërnec',
        'local': 'Manastiri i Fjetjes së Hyjlindëses, Zvërnec',
        'country': 'AL',
        'address': ['Ishulli i Zvërnecit', 'Zvërnec, Vlorë, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/10/25/radio-ngjallja-takim-me-stafet-e-kampeve-te-kishes-orthodhokse/',
         'https://akt.gov.al/kulture/manastiri-i-zvernecit/',
         'https://akt.gov.al/wp-content/uploads/2019/06/MONUMENTS-AND-PLACES-OF-CULTS-compressed.pdf#page=4'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-kozare-dormition',
        'parent': 'al-berat',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Dormition of the Theotokos Church in Kozarë',
        'local': 'Kisha e Fjetjes së Hyjlindëses Mari, Kozarë',
        'country': 'AL',
        'address': ['Kozarë, Berat, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/08/14/radio-ngjallja-fjetja-e-hyjlindeses-mari-pashka-e-gushtit-drita-e-shpreses-dhe-e-jetes-se-perjetshme/',
         'https://ugo.al/al/news/85677-kisha-e-shqiperise-kremton-fjetjen-e-hyjlindeses-mari'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-berat-kala-dormition',
        'parent': 'al-berat',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Dormition of the Theotokos Church in Berat Castle',
        'local': 'Kisha e Fjetjes së Hyjlindëses Mari, Kala, Berat',
        'country': 'AL',
        'address': ['Lagjja Kala', 'Berat, Albania'],
        'sources': ['https://ugo.al/al/news/85677-kisha-e-shqiperise-kremton-fjetjen-e-hyjlindeses-mari',
         'https://iktk.gov.al/site/wp-content/uploads/2024/10/10.-Monumentet_-Qarku-Berat-1.pdf'],
        'checked': '2026-12-16',
    },
])

ROWS['al-korce'].extend([
    {
        'id': 'al-hocisht-nicholas',
        'parent': 'al-korce',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Nicholas Church in Hoçisht',
        'local': 'Kisha e Shën Nikollës, Hoçisht',
        'country': 'AL',
        'address': ['Hoçisht, Devoll, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/10/13/radio-ngjallja-presidenti-bajram-begaj-viziton-kishen-monumentale-te-shen-nikolles-ne-hocisht-te-devollit/',
         'https://media.ngjallja.org/kremtimi-i-anargjendeve-te-shenjte-kozma-dhe-damian-liturgji-hyjnore-ne-hocisht-dhe-gradimi-i-protopresviterit-at-viktor-konomi'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-satrivac-cosmas-damian',
        'parent': 'al-korce',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Holy Unmercenaries Cosmas and Damian Church in Satrivaç',
        'local': 'Kisha e Anargjendëve Kozma dhe Damian, Satrivaç',
        'country': 'AL',
        'address': ['Satrivaç, Devoll, Albania'],
        'sources': ['https://media.ngjallja.org/kremtimi-i-anargjendeve-te-shenjte-kozma-dhe-damian-liturgji-hyjnore-ne-hocisht-dhe-gradimi-i-protopresviterit-at-viktor-konomi'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-korce-transfiguration',
        'parent': 'al-korce',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Transfiguration of Christ Church in Korçë',
        'local': 'Kisha e Shën Sotirit, Korçë',
        'country': 'AL',
        'address': ['Korçë, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/08/05/radio-ngjallja-kisha-e-shen-sotirit-korce-5-gusht-2026/',
         'https://orthodoxalbania.org/2026/2026/08/30/radio-ngjallja-kisha-e-shen-sotirit-10-vjetori-i-fjetjes-se-at-dhimiter-veriga/',
         'https://mapcarta.com/W896299664'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-shipske-dormition',
        'parent': 'al-korce',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Dormition of the Theotokos Church in Shipskë',
        'local': 'Kisha e Fjetjes së Hyjlindëses Mari, Shipskë',
        'country': 'AL',
        'address': ['Shipskë, Korçë, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/08/13/radio-ngjallja-paraklisi-i-hyjlindeses-se-tereshenjte-mari-ne-kishen-e-fjetjes-se-hyjlindeses-mari-ne-shipske-1282026/',
         'https://ugo.al/al/news/85654-mitropoliti-i-korces-kreu-paraklisin-e-hyjlindeses-ne-shipske'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-tudas-trinity',
        'parent': 'al-korce',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Holy Trinity Church in Tudas',
        'local': 'Kisha e Shën Triadhës, Tudas',
        'country': 'AL',
        'address': ['Tudas, Korçë, Albania'],
        'sources': ['https://media.ngjallja.org/mitropoliti-i-korces-hiresia-e-tij-z-anastas-drejtoi-liturgjine-hyjnore-ne-festen-e-shpirtit-te-shenjte-ne-kishen-e-shen-triadhes-ne-tudas',
         'https://bashkiakorce.gov.al/2023/10/26/restaurohet-catia-e-kishes-se-shen-triadhes-ne-fshatin-tudas/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-pustec-archangel-michael',
        'parent': 'al-korce',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Holy Archangel Michael Church in Pustec',
        'local': 'Црква „Свети Архангел Михаил“, Пустец',
        'country': 'AL',
        'address': ['Плоштад Гоце Делчев', 'Pustec, Korçë, Albania'],
        'sources': ['https://religija.mk/makedontsite-vo-pustets-go-proslavija-patronot-na-tsrkvata-sv-arhangel-mihail-na-sluzhba-im-dojde-vladikata-od-korcha/',
         'https://makedonium.net/?p=10228',
         'https://kurir.mk/vesti/makedonija/makedoncite-vo-pustec-go-odbelezhaa-praznikot-na-nivniot-zashtitnik-sveti-arhangel-mihail/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-boboshtice-dormition-monastery',
        'parent': 'al-korce',
        'kind': 'monastery',
        'rank': 'Monastery',
        'name': 'Dormition of the Theotokos Monastery in Boboshticë',
        'local': 'Manastiri i Fjetjes së Hyjlindëses Mari, Boboshticë',
        'country': 'AL',
        'address': ['Boboshticë, Korçë, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/08/14/radio-ngjallja-fjetja-e-hyjlindeses-mari-pashka-e-gushtit-drita-e-shpreses-dhe-e-jetes-se-perjetshme/',
         'https://orthodoxalbania.org/2026/2026/10/25/radio-ngjallja-takim-me-stafet-e-kampeve-te-kishes-orthodhokse/',
         'https://orthodoxalbania.org/2026/2025/08/15/mbi-te-kremten-e-fjetjes-se-hyjlindeses-mari-nga-kryepiskopi-joan-manastiri-i-fjetjes-se-hyjlindeses-mari-boboshtice-korce-15-08-2025-video/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-voskopoje-john-forerunner-monastery',
        'parent': 'al-korce',
        'kind': 'monastery',
        'rank': 'Monastery',
        'name': 'Saint John the Forerunner Monastery in Voskopojë',
        'local': 'Manastiri i Shën Joan Prodhromit, Voskopojë',
        'country': 'AL',
        'address': ['Voskopojë, Korçë, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/10/25/radio-ngjallja-takim-me-stafet-e-kampeve-te-kishes-orthodhokse/',
         'https://orthodoxalbania.org/2026/1991/09/13/katekizmi-i-krishtere-orthodhoks/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-tuminec-marina-monastery',
        'parent': 'al-korce',
        'kind': 'monastery',
        'rank': 'Monastery',
        'name': 'Saint Marina Monastery in Tuminec',
        'local': 'Manastiri Shën Marena, Tuminec / Манастир Света Марена, Туминец',
        'country': 'AL',
        'address': ['Tuminec (Kallamas), Pustec, Albania'],
        'sources': ['https://makedonium.net/?p=9746',
         'https://bashkiapustec.gov.al/mk/vendet-per-tu-vizituar/',
         'https://mkd.mk/makedonija/mitropolitite-petar-od-mpc-i-jovan-od-korchanskata-mitropolija-zaedno-kje-bogosluzhbat-vo-crkvata-vo-pustec/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'al-pogradec-dormition',
        'parent': 'al-korce',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Dormition of the Theotokos Church in Pogradec',
        'local': 'Kisha e Fjetjes së Hyjlindëses, Pogradec',
        'country': 'AL',
        'address': ['Rruga Kristaq Kacka 18', 'Pogradec, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2023/08/16/u-festua-ne-te-gjithe-vendin-e-kremtja-e-madhe-e-fjetjes-se-hyjlindeses/',
         'https://go2pogradec.al/atraksione/'],
        'checked': '2026-12-16',
    },
])

ROWS['al-apollonia-fier'].extend([
    {
        'id': 'al-fier-metropolis-chapel',
        'parent': 'al-apollonia-fier',
        'kind': 'parish',
        'rank': 'Chapel',
        'name': 'Chapel of the Metropolis of Apollonia and Fier',
        'local': 'Kishëza e Mitropolisë së Apollonisë dhe Fierit',
        'country': 'AL',
        'address': ['Fier, Albania'],
        'sources': ['https://media.ngjallja.org/vepra-katekitike-e-muajit-nentor-2026-mitropolia-e-shenjte-e-apollonise-dhe-fierit'],
        'checked': '2026-12-16',
    },
])

ROWS['al-gjirokaster'].extend([
    {
        'id': 'al-krioner-dormition',
        'parent': 'al-gjirokaster',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Dormition of the Theotokos Church in Krioner',
        'local': 'Kisha e Fjetjes së Hyjlindëses Mari, Krioner',
        'country': 'AL',
        'address': ['Krioner, Gjirokastër, Albania'],
        'sources': ['https://orthodoxalbania.org/2026/2026/08/14/radio-ngjallja-fjetja-e-hyjlindeses-mari-pashka-e-gushtit-drita-e-shpreses-dhe-e-jetes-se-perjetshme/',
         'https://ugo.al/al/news/85677-kisha-e-shqiperise-kremton-fjetjen-e-hyjlindeses-mari'],
        'checked': '2026-12-16',
    },
])

CONTACT_REVIEW = json.loads(Path(__file__).with_name(
    "directory_albania_contacts.json").read_text(encoding="utf-8"))
_contact_rows = {row["id"]: row for rows in ROWS.values() for row in rows}
if CONTACT_REVIEW.keys() - _contact_rows.keys():
    raise ValueError("Albania contact review references unknown locations")
for _id, _update in CONTACT_REVIEW.items():
    _contact_rows[_id].update(_update)


ENGLISH_NAMES = {
    item["id"]: item["name"]
    for source_rows in ROWS.values()
    for item in source_rows
}


EXPECTED = {
    "al-apollonia-fier": 7,
    "al-berat": 14,
    "al-elbasan": 3,
    "al-gjirokaster": 12,
    "al-korce": 12,
    "al-tirana-durres": 6,
    "albania": 7,
}


def clean(source):
    out = {key: value for key, value in source.items()
           if value not in (None, "", [])}
    out.setdefault("checked", CHECKED)
    sources = list(out.get("sources") or [])
    if not sources or len(sources) > 3:
        raise ValueError("%s must cite one to three sources" % out.get("id"))
    if not all(str(url).startswith("http") for url in sources):
        raise ValueError("%s carries a non-URL source" % out.get("id"))
    out["sources"] = sources
    out["cite"] = list(sources)
    if out.get("address") and (
            not isinstance(out["address"], list) or
            not all(isinstance(item, str) for item in out["address"])):
        raise ValueError("%s has an invalid address" % out.get("id"))
    return out


def build():
    payloads = {}
    seen = set(ROWS)
    for parent, source_rows in ROWS.items():
        rows = []
        branch_seen = {parent}
        for source in source_rows:
            item = clean(source)
            row_id = item.get("id")
            if not row_id or row_id in seen:
                raise ValueError("duplicate or missing id: %s" % row_id)
            if item.get("parent") not in branch_seen:
                raise ValueError("%s hangs off the wrong parent" % row_id)
            if item.get("country") != "AL":
                raise ValueError("%s is outside Albania" % row_id)
            if item.get("kind") not in {"parish", "monastery"}:
                raise ValueError("%s has an unsupported kind" % row_id)
            if not item.get("local"):
                raise ValueError("%s has no local name" % row_id)
            seen.add(row_id)
            branch_seen.add(row_id)
            rows.append(item)
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "country": "AL",
            "rows": rows,
        }
    counts = {parent: len(payload["rows"])
              for parent, payload in payloads.items()}
    if counts != EXPECTED:
        raise ValueError("Albania counts changed: %r" % counts)
    return payloads


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
    except (OSError, ValueError) as exc:
        print("directory Albania: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    total = sum(len(payload["rows"]) for payload in payloads.values())
    print(f"Albania: {total} verified bodies across {len(payloads)} canonical parents")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
