#!/usr/bin/env python3
"""Validated current canonical Eastern Orthodox bodies in the Caribbean.

Current competent Church rosters control publication. Bodies described only
as under establishment, cemetery-only chapels, historical visits, and
unverified search leads remain in the companion audit ledger.

    python tools/directory_caribbean.py --check
    python tools/directory_caribbean.py --dump
"""

import argparse
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "tools" / "directory_candidates" / "caribbean.json"
PUBLIC_INDEX = ROOT / "data" / "directory.v1.json"
PUBLIC_BRANCHES = ROOT / "data" / "directory"

EP_MEXICO = "https://ec-patr.org/entities/iera-mitropoli-meksikoy/"
ANTIOCH_CARIBBEAN = (
    "https://iglesiaortodoxa.org.mx/informacion/arquidiocesis/"
    "parroquias/el-caribe/"
)
ROCOR_ROSTER = "https://eadiocese.org/churches?ds_deanery=Caribbean+Mission"
ROCOR_PR = "https://www.eadiocese.org/churches?ds_state=PR"
GOARCH_BAHAMAS = (
    "https://parishdirectory.goarch.org/displayparishes.php?city=&clergy=&"
    "metropolis=213&parish=&searchType=parish&state=-1"
)
BAHAMAS_CONTACT = "https://www.annunciationbahamas.goarch.org/contact"
MOSCOW_CUBA_CURRENT = "https://eparchia.patriarchia.ru/article/123436"
MOSCOW_CUBA_PARISH = "https://mospat.ru/en/news/90986/"


def detail(number):
    return "https://www.eadiocese.org/parishes?id=%d&type=details" % number


def body(row_id, parent, country, name, local, seat, rank, sources,
         address=None, site=None, emails=None, phones=None, kind="parish"):
    row = {
        "id": row_id,
        "parent": parent,
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "country": country,
        "seat": seat,
        "sources": sources,
        "checked": CHECKED,
    }
    if address:
        row["address"] = address
    if site:
        row["site"] = site
    if emails:
        row["emails"] = emails
    if phones:
        row["phones"] = phones
    if emails or phones:
        row["contact_sources"] = sources
        row["contact_checked"] = CHECKED
    return row


ROWS = {
    "goarch": [
        body(
            "bs-goarch-nassau-annunciation", "goarch", "BS",
            "Annunciation Greek Orthodox Church in Nassau",
            "Annunciation Greek Orthodox Church", "Nassau", "Church",
            [GOARCH_BAHAMAS, BAHAMAS_CONTACT],
            ["11 West Street", "Nassau, New Providence, Bahamas"],
            "https://www.annunciationbahamas.goarch.org/",
            ["parishpriest@orthodoxbahamas.org",
             "parishdeacon@orthodoxbahamas.org",
             "officemanager@orthodoxbahamas.org",
             "agoc@orthodoxbahamas.org"],
            ["+1 242 326 0850"],
        ),
    ],
    "ep-mexico": [
        body(
            "cu-ep-havana-saint-spyridon-monastery", "ep-mexico", "CU",
            "Saint Spyridon Monastery in Havana",
            "Sagrado Monasterio de San Espiridón", "Havana", "Monastery",
            [EP_MEXICO],
            ["Avenida del Puerto, Plaza de San Francisco",
             "Jardín Madre Teresa, Havana, Cuba"],
            emails=["arzobispal.caribe.cuba@gmail.com"],
            phones=["+53 7 691 1821"], kind="monastery",
        ),
        body(
            "cu-ep-havana-saint-nicholas-myra", "ep-mexico", "CU",
            "Saint Nicholas of Myra Greek Orthodox Church in Old Havana",
            "Iglesia Ortodoxa Griega de San Nicolás de Myra",
            "Havana", "Church", [EP_MEXICO],
            ["Avenida del Puerto, Plaza de San Francisco",
             "Jardín Madre Teresa de Calcuta", "Habana Vieja, Cuba"],
            emails=["pater@nauta.cu"],
            phones=["+53 7 801 2710", "+53 7 696 8213"],
        ),
        body(
            "cu-ep-holguin-saint-paraskevi", "ep-mexico", "CU",
            "Saint Paraskevi Greek Orthodox Church in Holguín",
            "Iglesia Ortodoxa Griega de Santa Paraskeví", "Holguín",
            "Church", [EP_MEXICO],
            ["Calle Arias No. 26, between Diez de Octubre and Independencia",
             "Reparto Vista Alegre", "Holguín 80100, Cuba"],
            emails=["polito67@nauta.cu"],
            phones=["+53 24 471 554", "+53 5 340 8222"],
        ),
        body(
            "cu-ep-guirabito-community", "ep-mexico", "CU",
            "Greek Orthodox Community in Guirabito",
            "Comunidad Ortodoxa de Guirabito", "Guirabito", "Community",
            [EP_MEXICO], emails=["polito67@nauta.cu"],
            phones=["+53 24 471 554", "+53 5 340 8222"],
        ),
        body(
            "cu-ep-carralero-community", "ep-mexico", "CU",
            "Greek Orthodox Community in Carralero",
            "Comunidad Ortodoxa de Carralero", "Carralero", "Community",
            [EP_MEXICO], emails=["polito67@nauta.cu"],
            phones=["+53 24 471 554", "+53 5 340 8222"],
        ),
        body(
            "cu-ep-jesus-menendez-saint-george-victorious", "ep-mexico",
            "CU", "Saint George the Trophy-Bearer Greek Orthodox Church "
            "in Jesús Menéndez",
            "Iglesia Ortodoxa Griega de San Jorge el Victorioso",
            "Jesús Menéndez", "Church", [EP_MEXICO],
            ["Calle 4 No. 6, El Batey", "Jesús Menéndez, Las Tunas, Cuba"],
            emails=["polito67@nauta.cu"],
            phones=["+53 52 226 614", "+53 5 340 8222"],
        ),
        body(
            "cu-ep-ranchuelo-saint-george-new-martyr", "ep-mexico", "CU",
            "Saint George the New Martyr of Ioannina Greek Orthodox Church "
            "in Ranchuelo",
            "Iglesia Ortodoxa Griega de San Jorge Nuevo Mártir de Ioánnina",
            "Ranchuelo", "Church", [EP_MEXICO],
            ["Calle Juan Bautista Contreras No. 60, between Coronel Acebo "
             "and Panchito Gómez", "Ranchuelo, Villa Clara, Cuba"],
        ),
        body(
            "ht-ep-petion-ville-saint-john-baptist", "ep-mexico", "HT",
            "Saint John the Baptist Greek Orthodox Church in Pétion-Ville",
            "Iglesia Ortodoxa Griega de San Juan el Bautista",
            "Pétion-Ville", "Church", [EP_MEXICO],
            ["Routes de Frères, rue St. Louis Jeanty et Lombo No. 338",
             "Pétion-Ville, Haiti"],
            emails=["frjerome2010@gmail.com"], phones=["+509 3856 9698"],
        ),
        {
            'id': 'mq-ep-fort-de-france-holy-trinity',
            'parent': 'ep-mexico',
            'name': 'Holy Trinity Greek Orthodox Church in Fort-de-France',
            'country': 'MQ',
            'kind': 'parish',
            'rank': 'Church',
            'seat': 'Fort-de-France',
            'checked': '2026-12-16',
            'locality': 'Fort-de-France',
            'site': 'https://www.orthodoxie-martinique.com/',
            'sources': ['https://ec-patr.org/entities/iera-mitropoli-meksikoy/',
             'https://www.orthodoxie-martinique.com/'],
            'contact_checked': '2026-12-16',
            'contact_sources': ['https://ec-patr.org/entities/iera-mitropoli-meksikoy/',
             'https://www.orthodoxie-martinique.com/'],
            'phones': ['+596 696 344 321'],
            'emails': ['frlazare@yahoo.fr'],
            'local': 'Paroisse orthodoxe grecque de la Sainte-Trinité, Fort-de-France',
        },
    ],
    "an-mexico": [
        body(
            "pr-an-carolina-saint-george", "an-mexico", "PR",
            "Saint George Antiochian Orthodox Church in Carolina",
            "Iglesia de San Jorge", "Carolina", "Church",
            [ANTIOCH_CARIBBEAN],
            ["Urbanización Country Club", "MT-12 Calle 405",
             "Carolina, PR 00982-1926"],
            emails=["geldahr@yahoo.com"], phones=["+1 787 220 3932"],
        ),
        body(
            "ag-an-saint-john-community", "an-mexico", "AG",
            "Antiochian Orthodox Community in Saint John's",
            "Comunidad Ortodoxa Antioquena en la Isla de Antigua",
            "Saint John's", "Community", [ANTIOCH_CARIBBEAN],
            ["Mill Tower Villas #2, Cotton Lane, Crosbies",
             "P.O. Box 793, Saint John's, Antigua and Barbuda"],
            emails=["saerzaitoun@gmail.com"], phones=["+1 268 723 2727"],
        ),
        body(
            "gp-an-pointe-a-pitre-community", "an-mexico", "GP",
            "Antiochian Orthodox Community of Guadeloupe and Martinique",
            "Comunidad Ortodoxa Antioquena de Guadalupe y Martinica",
            "Pointe-à-Pitre", "Community", [ANTIOCH_CARIBBEAN],
            ["23 rue Armand Barbès", "97110 Pointe-à-Pitre, Guadeloupe"],
            emails=["elias.a89@hotmail.com"], phones=["+590 691 239 444"],
        ),
    ],
    "ru-eastern-america-rocor": [
        body(
            "dm-rocor-marigot-holy-protection", "ru-eastern-america-rocor",
            "DM", "Holy Protection Mission in Marigot", "Holy Protection",
            "Marigot", "Mission", [ROCOR_ROSTER, detail(154)],
            ["Tan-tan", "Marigot, Saint Andrew, Dominica"],
            emails=["alexey.sitalo@gmail.com"], phones=["+1 473 537 9646"],
        ),
        body(
            "do-rocor-sosua-kazan-mother-god", "ru-eastern-america-rocor",
            "DO", "Kazan Icon of the Mother of God Mission in Sosúa",
            "Misión de Nuestra Señora Madre de Dios de Kazan", "Sosúa",
            "Mission", [ROCOR_ROSTER, detail(17)],
            ["Calle #1, Edificio #1", "Sosúa, Puerto Plata, Dominican Republic"],
            "https://russianorthodox-dr.org/", ["padre@fe.do"],
            ["+1 809 261 3622"],
        ),
        body(
            "do-rocor-bavaro-saint-seraphim-sarov",
            "ru-eastern-america-rocor", "DO",
            "Saint Seraphim of Sarov Mission in Bávaro",
            "Misión de San Serafín de Sarov", "Bávaro", "Mission",
            [ROCOR_ROSTER, detail(16)],
            ["Calle Las Brisas 451", "Bávaro, La Altagracia, Dominican Republic"],
            "https://seraphimsarovrd.com/", ["padre@fe.do"],
            ["+1 809 261 3622"],
        ),
        body(
            "gd-rocor-saint-georges-saint-george", "ru-eastern-america-rocor",
            "GD", "Saint George the Trophy-Bearer Mission in Saint George's",
            "Saint George the Trophy-Bearer Mission", "Saint George's",
            "Mission", [ROCOR_ROSTER, detail(130)],
            ["Grand Anse Valley Road", "Saint George's, Grenada"],
            "https://grenadaorthodox.org/", ["grenadaorthodox@gmail.com"],
            ["+1 473 537 9646"],
        ),
        body(
            "ht-rocor-port-au-prince-nativity-theotokos",
            "ru-eastern-america-rocor", "HT",
            "Nativity of the Mother of God Parish in Port-au-Prince",
            "Paroisse Notre Dame de la Nativité", "Port-au-Prince",
            "Parish", [ROCOR_ROSTER, detail(18)],
            ["Rue J. Vincent, Clercine 2, Impasse Notre Dame",
             "Port-au-Prince, Ouest, Haiti"],
            emails=["perejean08@yahoo.fr"], phones=["+509 3472 4065"],
        ),
        body(
            "ht-rocor-port-au-prince-saint-moses-black",
            "ru-eastern-america-rocor", "HT",
            "Saint Moses the Black Parish in Port-au-Prince",
            "Paroisse Saint Moïse le Noir", "Port-au-Prince", "Parish",
            [ROCOR_ROSTER, detail(103)],
            ["Route de Carrefour #9, Impasse Tournier, Fontamara 43",
             "Port-au-Prince, Ouest, Haiti"],
            emails=["perejean08@yahoo.fr"], phones=["+509 3472 4065"],
        ),
        body(
            "ht-rocor-jacmel-saint-augustine", "ru-eastern-america-rocor",
            "HT", "Saint Augustine Parish in Jacmel", "Paroisse Saint Augustin",
            "Jacmel", "Parish", [ROCOR_ROSTER, detail(105)],
            ["No. 47, Route de Cyvadier", "Jacmel, Sud-Est, Haiti"],
            emails=["fr.claudypierre@gmail.com"], phones=["+509 3838 4701"],
        ),
        body(
            "ht-rocor-maissade-saint-irenaeus-lyon",
            "ru-eastern-america-rocor", "HT",
            "Saint Irenaeus of Lyon Parish in Maïssade",
            "Paroisse Saint Irénée de Lyon", "Maïssade", "Parish",
            [ROCOR_ROSTER, detail(104)],
            ["18 Paloite", "Maïssade, Centre 5120, Haiti"],
            emails=["a.gesnel@yahoo.fr"],
        ),
        body(
            "ht-rocor-les-cayes-saint-john-shanghai-san-francisco",
            "ru-eastern-america-rocor", "HT",
            "Saint John of Shanghai and San Francisco Parish in Les Cayes",
            "Paroisse Saint Jean de Shanghai et de San Francisco", "Les Cayes",
            "Parish", [ROCOR_ROSTER, detail(102)],
            ["Route de Gelée Plage", "Les Cayes, Sud, Haiti"],
            emails=["perepierrereginaldlaguerre5@gmail.com"],
            phones=["+509 3617 9857"],
        ),
        body(
            "ht-rocor-cap-haitien-saint-nicholas",
            "ru-eastern-america-rocor", "HT",
            "Saint Nicholas Parish in Cap-Haïtien", "Paroisse Saint Nicolas",
            "Cap-Haïtien", "Parish", [ROCOR_ROSTER, detail(101)],
            ["Village Jerusalem / Mazelie Lebrun", "Cap-Haïtien, Nord, Haiti"],
            emails=["perejean08@yahoo.fr"], phones=["+509 3646 7532"],
        ),
        body(
            "ht-rocor-jacmel-holy-trinity", "ru-eastern-america-rocor", "HT",
            "Holy Trinity Parish in Jacmel", "Paroisse Sainte Trinité",
            "Jacmel", "Parish", [ROCOR_ROSTER, detail(181)],
            ["47 Breman", "Jacmel, Sud-Est 9110, Haiti"],
            emails=["a.gesnel@yahoo.fr"],
        ),
        body(
            "ht-rocor-leogane-peter-paul", "ru-eastern-america-rocor", "HT",
            "Saints Peter and Paul Parish in Léogâne",
            "Paroisse Saints Pierre et Paul", "Léogâne", "Parish",
            [ROCOR_ROSTER, detail(106)],
            ["Route Segeuneau, habitation Lantimo",
             "Section de la Grande Rivière, Léogâne, Ouest, Haiti"],
            emails=["djulebert53@gmail.com"], phones=["+509 3835 7307"],
        ),
        body(
            "jm-rocor-falmouth-saint-moses-black",
            "ru-eastern-america-rocor", "JM",
            "Saint Moses the Black Church in Falmouth",
            "Saint Moses the Black Church", "Falmouth", "Church",
            [ROCOR_ROSTER, detail(221)],
            ["46 Rodney Street", "Falmouth, Trelawny, Jamaica"],
            "https://jamaicanorthodoxmission.org/",
            ["info@jamaicanorthodoxmission.org"], ["+1 876 797 5971"],
        ),
        body(
            "jm-rocor-spanish-town-saint-timothy-apostle",
            "ru-eastern-america-rocor", "JM",
            "Saint Timothy the Apostle Church in Spanish Town",
            "Saint Timothy the Apostle Church", "Spanish Town", "Church",
            [ROCOR_ROSTER, detail(220)],
            ["Ellerslie Pen, Spanish Town Bypass Road",
             "Spanish Town, Saint Catherine, Jamaica"],
            "https://jamaicanorthodoxmission.org/",
            ["info@jamaicanorthodoxmission.org"], ["+1 876 797 5971"],
        ),
        body(
            "pr-rocor-san-german-saint-john-climacus",
            "ru-eastern-america-rocor", "PR",
            "Saint John Climacus Mission in San Germán",
            "Misión San Juan Clímaco", "San Germán", "Mission",
            [ROCOR_PR, detail(20)],
            ["Carretera 330, Kilómetro 1.6 Interior", "Barrio Duey Alto",
             "San Germán, PR 00683"],
            "https://misionsanjuanclimaco.org/", ["curagregorio@gmail.com"],
            ["+1 787 892 8267"],
        ),
        body(
            "tt-rocor-valencia-russian-orthodox-mission",
            "ru-eastern-america-rocor", "TT",
            "Russian Orthodox Mission in Valencia",
            "Russian Orthodox Mission", "Valencia", "Mission",
            [ROCOR_ROSTER, detail(175)],
            ["Lot #6 Oropouche Road", "Valencia, Trinidad and Tobago"],
            "https://www.facebook.com/easternorthodoxchurchtt/",
            ["easternorthodoxchurchtt@gmail.com"], ["+1 868 301 8310"],
        ),
    ],
    "russia": [
        body(
            "cu-ru-havana-kazan-icon", "russia", "CU",
            "Kazan Icon of the Mother of God Russian Orthodox Church in Havana",
            "Храм Казанской иконы Пресвятой Богородицы в Гаване",
            "Havana", "Church", [MOSCOW_CUBA_CURRENT, MOSCOW_CUBA_PARISH],
        ),
    ],
}


ROWS['ru-korsun'] = [
    {
        'id': 'mq-ru-korsun-fort-de-france-saint-gabriel',
        'parent': 'ru-korsun',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Saint Gabriel the Archangel Orthodox Church',
        'local': 'Église Saint-Archange-Gabriel',
        'seat': 'Fort-de-France',
        'locality': 'Fort-de-France',
        'country': 'MQ',
        'site': 'https://www.eglise-orthodoxe-saint-gabriel-martinique.com/',
        'checked': '2026-12-16',
        'sources': ['https://www.egliserusse.eu/Eglise-Saint-Archange-Gabriel-Martinique_a1319.html',
         'https://www.eglise-orthodoxe-saint-gabriel-martinique.com/horaires-offices.php',
         'https://orthodoxie.com/annuaire/departement/972'],
        'address': ['5 rue de la Clairière', '97200 Fort-de-France'],
        'address_source': 'https://www.egliserusse.eu/Eglise-Saint-Archange-Gabriel-Martinique_a1319.html',
        'contact_checked': '2026-12-16',
        'contact_sources': ['https://www.egliserusse.eu/Eglise-Saint-Archange-Gabriel-Martinique_a1319.html',
         'https://www.eglise-orthodoxe-saint-gabriel-martinique.com/'],
        'phones': ['+596 696 51 60 69', '+33 9 70 35 78 86'],
        'emails': ['perejeandenysrano@gmail.com'],
    },
]

ROWS['ru-archdiocese-western-europe'] = [
    {
        'id': 'mq-ru-russian-tradition-le-lamentin-axion-estin',
        'parent': 'ru-archdiocese-western-europe',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Axion Estin Orthodox Parish of the Mother of God',
        'local': 'Paroisse de la Mère de Dieu, Axion Estin',
        'seat': 'Le Lamentin',
        'locality': 'Le Lamentin',
        'country': 'MQ',
        'site': 'https://peremenas.fr/paroisse',
        'checked': '2026-12-16',
        'sources': ['https://archeveche.eu/lieux/paroisse-de-la-mere-de-dieu-axion-estin/',
         'https://peremenas.fr/paroisse',
         'https://archeveche.eu/app/uploads/2023/12/Vie-de-lArcheveche.pdf#page=4'],
        'address': ['1442 Bois Carré', '97232 Le Lamentin'],
        'address_source': 'https://peremenas.fr/paroisse',
        'contact_checked': '2026-12-16',
        'contact_sources': ['https://archeveche.eu/lieux/paroisse-de-la-mere-de-dieu-axion-estin/'],
        'phones': ['+596 696 61 54 13'],
        'emails': ['paroisseaxionestin@gmail.com'],
    },
]


EXPECTED = {
    "an-mexico": 3,
    "ep-mexico": 9,
    "goarch": 1,
    "ru-archdiocese-western-europe": 1,
    "ru-eastern-america-rocor": 16,
    "ru-korsun": 1,
    "russia": 1,
}
EXPECTED_COUNTRIES = {
    "AG": 1, "BS": 1, "CU": 8, "DM": 1, "DO": 2, "GD": 1,
    "GP": 1, "HT": 9, "JM": 2, "MQ": 3, "PR": 2, "TT": 1,
}
EXPECTED_TOTAL = 32
ALLOWED_KINDS = {"parish", "monastery"}
ALLOWED_RANKS = {"Church", "Community", "Mission", "Monastery", "Parish"}
FORBIDDEN = ("\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd")

ALL_SOURCE_ROWS = sum(ROWS.values(), [])
DIRECT_RUSSIA_ROWS = ROWS["russia"]
ENGLISH_NAMES = {row["id"]: row["name"] for row in ALL_SOURCE_ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ALL_SOURCE_ROWS}


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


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
    row = {key: value for key, value in source.items()
           if value not in (None, "", [])}
    row_id = row.get("id")
    date.fromisoformat(row["checked"])
    row["sources"] = bounded_https(row.get("sources"), row_id)
    row["cite"] = list(row["sources"])
    if row.get("site") and not row["site"].startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % row_id)
    for field in ("address", "emails", "phones"):
        values = row.get(field)
        if values and (not isinstance(values, list) or
                       not all(isinstance(value, str) for value in values)):
            raise ValueError("%s has invalid %s" % (row_id, field))
    emails = list(row.get("emails") or [])
    phones = list(row.get("phones") or [])
    if len(emails) != len(set(value.casefold() for value in emails)):
        raise ValueError("%s carries duplicate emails" % row_id)
    if any(not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value)
           for value in emails):
        raise ValueError("%s carries an invalid email" % row_id)
    if len(phones) != len(set(phones)):
        raise ValueError("%s carries duplicate phones" % row_id)
    for phone in phones:
        digits = re.sub(r"\D", "", phone)
        if not phone.startswith("+") or not 8 <= len(digits) <= 15:
            raise ValueError("%s carries an invalid phone" % row_id)
    if emails or phones:
        row["contact_sources"] = bounded_https(
            row.get("contact_sources"), "%s contact" % row_id)
        if row.get("contact_checked") != row["checked"]:
            raise ValueError("%s has an undated contact" % row_id)
    elif row.get("contact_sources") or row.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" % row_id)
    serialized = json.dumps(row, ensure_ascii=False)
    if any(mark in serialized for mark in FORBIDDEN):
        raise ValueError("%s contains forbidden punctuation or encoding" % row_id)
    return row


def reserved_ids():
    public = load_json(PUBLIC_INDEX)
    found = {row.get("id") for row in public.get("rows", [])}
    found.update((public.get("branches") or {}).keys())
    for path in PUBLIC_BRANCHES.glob("*.v1.json"):
        payload = load_json(path)
        found.update(row.get("id") for row in payload.get("rows", []))
    return {value for value in found if value}


def validate_ledger(reserved):
    ledger = load_json(LEDGER)
    if (ledger.get("v") != 1 or ledger.get("checked") != CHECKED or
            ledger.get("countries") != sorted(EXPECTED_COUNTRIES)):
        raise ValueError("Caribbean audit ledger header is stale")
    if ledger.get("published_summary", {}).get("total") != EXPECTED_TOTAL:
        raise ValueError("Caribbean audit ledger summary is stale")
    for key in ("candidates", "exclusions", "official_jurisdiction_audit"):
        if not isinstance(ledger.get(key), list):
            raise ValueError("Caribbean audit ledger lacks %s" % key)
    candidate_ids = []
    for item in ledger["candidates"]:
        candidate_id = item.get("candidate_id")
        if not candidate_id or not re.fullmatch(r"[a-z0-9-]+", candidate_id):
            raise ValueError("Caribbean audit carries an invalid candidate id")
        bounded_https(item.get("sources"), candidate_id)
        candidate_ids.append(candidate_id)
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Caribbean audit carries duplicate candidate ids")
    collisions = sorted(set(candidate_ids) & reserved)
    if collisions:
        raise ValueError("Caribbean candidates collide with published ids: %s" %
                         ", ".join(collisions))
    for key in ("exclusions", "official_jurisdiction_audit"):
        for index, item in enumerate(ledger[key]):
            bounded_https(item.get("sources"), "%s item %d" % (key, index))
    serialized = json.dumps(ledger, ensure_ascii=False)
    if any(mark in serialized for mark in FORBIDDEN):
        raise ValueError("Caribbean audit has forbidden punctuation or encoding")
    return ledger


def build():
    payloads = {}
    seen = set(ROWS)
    country_counts = Counter()
    for parent, source_rows in ROWS.items():
        rows = []
        countries = set()
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            if not row_id or row_id in seen:
                raise ValueError("duplicate or missing id: %s" % row_id)
            if row.get("parent") != parent:
                raise ValueError("%s hangs off the wrong parent" % row_id)
            if row.get("kind") not in ALLOWED_KINDS:
                raise ValueError("%s has unsupported kind" % row_id)
            if row.get("rank") not in ALLOWED_RANKS:
                raise ValueError("%s has unsupported rank" % row_id)
            if row.get("country") not in EXPECTED_COUNTRIES:
                raise ValueError("%s is outside the Caribbean scope" % row_id)
            if not row.get("name") or not row.get("local") or not row.get("seat"):
                raise ValueError("%s lacks a name or seat" % row_id)
            seen.add(row_id)
            countries.add(row["country"])
            country_counts[row["country"]] += 1
            rows.append(row)
        payload = {"v": 1, "parent": parent, "rows": rows}
        if len(countries) == 1:
            payload["country"] = next(iter(countries))
        else:
            payload["countries"] = sorted(countries)
        payloads[parent] = payload
    counts = {parent: len(payload["rows"])
              for parent, payload in payloads.items()}
    if counts != EXPECTED:
        raise ValueError("Caribbean parent counts changed: %r" % counts)
    if dict(sorted(country_counts.items())) != EXPECTED_COUNTRIES:
        raise ValueError("Caribbean country counts changed: %r" % country_counts)
    if sum(counts.values()) != EXPECTED_TOTAL:
        raise ValueError("Caribbean total changed")
    if set(ENGLISH_NAMES) != seen - set(ROWS):
        raise ValueError("Caribbean English name coverage changed")
    return payloads


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        ledger = validate_ledger(reserved_ids())
        payloads = build()
    except (KeyError, OSError, TypeError, ValueError) as exc:
        print("directory Caribbean: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        contacts = sum(1 for row in ALL_SOURCE_ROWS
                       if row.get("emails") or row.get("phones"))
        print(
            "Caribbean: %d current worship bodies across %d countries and "
            "territories; %d with direct contact; %d held candidates and %d "
            "exclusions" % (
                EXPECTED_TOTAL, len(EXPECTED_COUNTRIES), contacts,
                len(ledger["candidates"]), len(ledger["exclusions"]),
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
