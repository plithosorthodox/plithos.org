#!/usr/bin/env python3
"""Current officially named Eastern Orthodox bodies in Tanzania.

Three existing Alexandrian diocesan parents remain in the directory spine.
Current official sources establish four Alexandrian subordinate bodies and
two Russian Church deaneries with seventeen individually reconciled parishes
or church projects. The live Russian roster reports thirty-one parishes, so
the fourteen aggregate-only positions remain in the candidate ledger.

    python tools/directory_tanzania.py --check
    python tools/directory_tanzania.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path


CHECKED = "2026-11-15"
FOLLOWUP_CHECKED = "2026-12-16"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools/directory_candidates/tanzania.json"
AX = "https://www.patriarchateofalexandria.com/"
RU = "https://exarchate-africa.ru/"


def ax(path):
    return AX + path


def ru(path):
    return RU + path


AX_IRINOPOLIS = ax(
    "archdioceses/holy-archdiocese-of-irinopolis/?lang=en")
AX_PARASKEVI = ax(
    "i-kardia-tis-tanzanias-ypodechthike-ton-patriarchi-alexandreias/")
AX_ARUSHA = ax(
    "archdioceses/holy-diocese-of-arusha-and-central-tanzania/?lang=en")
AX_BUKOBA = ax(
    "archdioceses/holy-diocese-of-bukoba-and-west-tanzania/?lang=en")
AX_BUKOBA_VISIT = ax("anastaseos-imera-stin-episkopi-mpoykompas/")
RU_ROSTER_EN = ru("en/dioceses_cat/south-african-diocese/")
RU_ROSTER_RU = ru("dioceses_cat/yuzhno-afrikanskaya-eparhiya/")
RU_VISIT = ru(
    "novosti/zavershilas-poezdka-patriarshego-ekzarha-afriki-"
    "mitropolita-konstantina-v-tanzaniyu/")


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
        "country": "TZ",
        "sources": sources,
        "emails": emails,
        "phones": phones,
        "contact_sources": contact_sources if has_contacts else None,
        "contact_checked": CHECKED if has_contacts else None,
    }


ROWS = {
    "ax-irinopolis": [
        row(
            "tz-ax-dar-es-salaam-paraskevi-cathedral",
            "ax-irinopolis", "parish", "Metropolitan Cathedral",
            "Saint Paraskevi Metropolitan Cathedral in Dar es Salaam",
            "Ιερός Μητροπολιτικός Ναός Αγίας Παρασκευής Ντάρ Ες Σαλάμ",
            [AX_PARASKEVI, AX_IRINOPOLIS], "Dar es Salaam"),
    ],
    "ax-arusha": [
        {
            "id": "tz-ax-arusha-annunciation-cathedral",
            "parent": "ax-arusha",
            "name": "Annunciation of the Theotokos Cathedral in Arusha",
            "local": "Καθεδρικός Ιερός Ναός Ευαγγελισμού της Θεοτόκου Αρούσας",
            "kind": "parish",
            "rank": "Cathedral",
            "country": "TZ",
            "seat": "Arusha",
            "address": [
                "Saint Constantine's International School, Dodoma Road, Burka, Arusha, Tanzania"
            ],
            "services": [
                "Services on a Sunday morning for the local community."
            ],
            "dedication": "Annunciation of the Theotokos",
            "checked": "2026-12-16",
            "sources": [
                "https://www.patriarchateofalexandria.com/arrival-of-the-alexandrian-primate-in-tanzania/?lang=en&print=print",
                "https://ierapostolikistegi.gr/en/our-work/orthodox-testimony/mission-center-of-arusha/",
                "https://scis.sc.tz/faq/faq-swahili-english/"
            ]
        },
        {
            "id": "tz-ax-dodoma-nala-holy-trinity",
            "parent": "ax-arusha",
            "name": "Holy Trinity Orthodox Church in Dodoma",
            "local": "Ιερός Ναός Αγίας Τριάδος Ντοντόμας",
            "kind": "parish",
            "rank": "Parish",
            "country": "TZ",
            "seat": "Dodoma",
            "checked": "2026-12-16",
            "address": [
                "Nala, Dodoma, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/blessing-of-the-opening-of-the-first-orthodox-church-in-tanzanias-new-capital/",
                "https://orthodoxmission.org.gr/2026/10/i-mission-in-central-tanzania-4/",
                "https://www.oag.go.tz/uploads/documents/en-1773033342-6%20March%202026%20%281%29.pdf#page=188"
            ],
            "dedication": "Holy Trinity"
        },
        {
            "id": "tz-ax-iringa-episcopal-district",
            "parent": "ax-arusha",
            "name": "Episcopal District of Iringa",
            "local": "Αρχιερατική Περιφέρεια Ιρίγκα",
            "kind": "diocese",
            "rank": "Episcopal District",
            "country": "TZ",
            "seat": "Iringa",
            "checked": "2026-12-16",
            "address": [
                "Kidamali, Nzihi, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/the-nativity-of-the-theotokos-in-the-heart-of-africa/",
                "https://ierapostolikistegi.gr/en/our-work/orthodox-testimony/mission-center-of-iringa/",
                "https://ierapostolikistegi.gr/en/the-first-feast-of-venerable-chrysostomos-the-missionary-in-tanzania/"
            ]
        },
        {
            "id": "tz-ax-kidamali-saints-george-our-lady-kykkos",
            "parent": "ax-arusha",
            "name": "Church of Saint George and Our Lady of Kykkos in Kidamali",
            "local": "Ιερός Ναός Αγίου Γεωργίου και Παναγίας του Κύκκου",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Kidamali",
            "checked": "2026-12-16",
            "address": [
                "Kidamali, Nzihi, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/our-work/orthodox-testimony/mission-center-of-iringa/",
                "https://ierapostolikistegi.gr/en/the-first-feast-of-venerable-chrysostomos-the-missionary-in-tanzania/",
                "https://www.oag.go.tz/uploads/documents/en-1773033342-6%20March%202026%20%281%29.pdf#page=158"
            ],
            "dedication": "Saint George and Our Lady of Kykkos"
        },
        {
            "id": "tz-ax-kidamali-andronicus-athanasia",
            "parent": "ax-arusha",
            "name": "Church of Saints Andronicus and Athanasia in Kidamali",
            "local": "Ιερός Ναός Αγίων Ανδρονίκου και Αθανασίας",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Kidamali",
            "checked": "2026-12-16",
            "address": [
                "Kidamali, Nzihi, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/our-work/orthodox-testimony/mission-center-of-iringa/",
                "https://www.patriarchateofalexandria.com/enthronisi-toy-theofil-episkopoy-aroysas-kai-kentrikis-tanzanias/",
                "https://www.oag.go.tz/uploads/documents/en-1773033342-6%20March%202026%20%281%29.pdf#page=158"
            ],
            "dedication": "Saints Andronicus and Athanasia"
        },
        {
            "id": "tz-ax-kidamali-archangel-michael-monastery",
            "parent": "ax-arusha",
            "name": "Monastery of the Holy Archangel Michael in Kidamali",
            "local": "Ιερά Μονή Αρχαγγέλου Μιχαήλ Κινταμάλι",
            "kind": "monastery",
            "rank": "Monastery",
            "country": "TZ",
            "seat": "Kidamali",
            "checked": "2026-12-16",
            "address": [
                "Kidamali, Nzihi, Iringa, Tanzania"
            ],
            "sources": [
                "https://orthodoxmission.org.gr/2026/12/cathedral-church-and-monastery-in-central-tanzania/",
                "https://ierapostolikistegi.gr/en/the-feast-of-the-synaxis-of-the-holy-archangels-at-the-holy-monastery-of-archangel-michael-in-central-tanzania/",
                "https://ierapostolikistegi.gr/en/our-work/orthodox-testimony/mission-center-of-iringa/"
            ],
            "dedication": "Holy Archangel Michael"
        },
        {
            "id": "tz-ax-nduli-saint-anthony",
            "parent": "ax-arusha",
            "name": "Church of Saint Anthony the Great in Nduli",
            "local": "Ιερός Ναός Αγίου Αντωνίου στο Ντούλι",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Nduli",
            "checked": "2026-12-16",
            "address": [
                "Nduli, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/the-holy-church-of-saint-anthony-in-nduli-restored-to-the-dignity-befitting-the-house-of-god/",
                "https://ajutorpentrutanzania.ro/cum-este-biserica-ortodoxa-din-tanzania"
            ],
            "dedication": "Saint Anthony the Great"
        },
        {
            "id": "tz-ax-singida-saint-nektarios",
            "parent": "ax-arusha",
            "name": "Church of Saint Nektarios in Singida",
            "local": "Ιερός Ναός Αγίου Νεκταρίου στη Σιγκίντα",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Singida",
            "checked": "2026-12-16",
            "address": [
                "Singida, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/missionary-journey-to-singida/",
                "https://ierapostolikistegi.gr/en/meals-of-love-on-pascha-sunday/",
                "https://ierapostolikistegi.gr/en/pastoral-visit-of-his-eminence-metropolitan-agathonikos-of-arusha-to-singida-for-the-feast-of-the-transfiguration-of-our-saviour/"
            ],
            "dedication": "Saint Nektarios"
        },
        {
            "id": "tz-ax-isakalilo-saint-nectarios",
            "parent": "ax-arusha",
            "kind": "parish",
            "rank": "Parish",
            "name": "Saint Nectarios Orthodox Church",
            "local": "Ιερός Ναός Αγίου Νεκταρίου Ισακαλίλο",
            "seat": "Isakalilo, Iringa",
            "address": ["Isakalilo", "Iringa, Tanzania"],
            "country": "TZ",
            "checked": FOLLOWUP_CHECKED,
            "sources": [
                "https://www.orthodoxianewsagency.gr/patriarxeia/"
                "patriarxio_aleksandrias/"
                "i-eorti-tou-agiou-nektariou-stin-iera-mitropoli-arousas/",
                "https://ajutorpentrutanzania.ro/cum-este-biserica-ortodoxa-din-tanzania",
            ],
        },
        {
            "id": "tz-ax-matalawe-holy-apostles-peter-paul",
            "parent": "ax-arusha",
            "name": "Parish of the Holy Apostles Peter and Paul in Matalawe",
            "local": "Ενορία Αγίων Αποστόλων Πέτρου και Παύλου στο Ματαλάουε",
            "kind": "parish",
            "rank": "Parish",
            "country": "TZ",
            "seat": "Matalawe",
            "checked": "2026-12-16",
            "address": [
                "Matalawe, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/the-feast-of-the-holy-apostles-peter-and-paul-celebrated-in-a-thatched-hut-in-central-tanzania-an-appeal-for-the-construction-of-a-new-orthodox-church/",
                "https://orthodoxmission.org.gr/2026/08/i-the-logic-of-orthodox-witness-in-the-heart-of-africa/",
                "https://ierapostolikistegi.gr/en/divine-liturgy-in-a-humble-thatched-hut-in-matalawe-central-tanzania/"
            ],
            "dedication": "Holy Apostles Peter and Paul"
        },
        {
            "id": "tz-ax-makambako-saint-george-karslides",
            "parent": "ax-arusha",
            "name": "Church of Saint George Karslides in Makambako",
            "local": "Ιερός Ναός Αγίου Γεωργίου Καρσλίδη στο Μακαμπάκο",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Makambako",
            "checked": "2026-12-16",
            "address": [
                "Makambako, Njombe, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/the-feast-of-saint-george-of-karslidis-in-makambako-tanzania/",
                "https://orthodox-world.org/es/dt/400/2/diocese-of-arusha"
            ],
            "dedication": "Saint George Karslides"
        },
        {
            "id": "tz-ax-kipera-constantine-helena",
            "parent": "ax-arusha",
            "name": "Church of Saints Constantine and Helen in Kipera",
            "local": "Ιερός Ναός Αγίων Κωνσταντίνου και Ελένης στην Κιπέρα",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Kipera",
            "checked": "2026-12-16",
            "address": [
                "Kipera, Nzihi, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/water-once-again-for-the-thirsty-lips-of-the-children/",
                "https://vema.com.au/the-feast-of-christmas-celebrated-in-tanzania/",
                "https://www.oag.go.tz/uploads/documents/en-1773033342-6%20March%202026%20%281%29.pdf#page=158"
            ],
            "dedication": "Saints Constantine and Helen"
        },
        {
            "id": "tz-ax-makota-life-giving-spring",
            "parent": "ax-arusha",
            "name": "Church of the Life-Giving Spring in Makota",
            "local": "Ιερός Ναός Ζωοδόχου Πηγής στη Μακότα",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Makota",
            "checked": "2026-12-16",
            "address": [
                "Makota, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/the-feast-of-the-life-giving-spring-and-the-beautification-of-a-church-in-the-holy-metropolis-of-arusha/",
                "https://doxologia.ro/satele-makota-nyamahana-sarbatoare-de-izvorul-tamaduirii",
                "https://www.dfc.gov/sites/default/files/esia/2014/makota/ESIA_Report_Makota.pdf#page=62"
            ],
            "dedication": "Life-Giving Spring"
        },
        {
            "id": "tz-ax-nyamahana-life-giving-spring",
            "parent": "ax-arusha",
            "name": "Church of the Life-Giving Spring in Nyamahana",
            "local": "Ιερός Ναός Ζωοδόχου Πηγής στη Νιαμαχάνα",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Nyamahana",
            "checked": "2026-12-16",
            "address": [
                "Nyamahana, Mlowa, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/the-feast-of-the-life-giving-spring-and-the-beautification-of-a-church-in-the-holy-metropolis-of-arusha/",
                "https://doxologia.ro/satele-makota-nyamahana-sarbatoare-de-izvorul-tamaduirii",
                "https://documents1.worldbank.org/curated/en/099020124121522488/pdf/P1656601ec8e2503f1b8e8128f396c53d97.pdf#page=173"
            ],
            "dedication": "Life-Giving Spring"
        },
        {
            "id": "tz-ax-iringa-ipwasi-annunciation",
            "parent": "tz-ax-iringa-episcopal-district",
            "name": "Church of the Annunciation of the Theotokos in Ipwasi",
            "local": "Ιερός Ναός Ευαγγελισμού της Θεοτόκου στο Ιποάσι",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Ipwasi",
            "checked": "2026-12-16",
            "address": [
                "Ipwasi, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/the-nativity-of-the-theotokos-in-the-heart-of-africa/",
                "https://ajutorpentrutanzania.ro/cum-este-biserica-ortodoxa-din-tanzania",
                "https://mapcarta.com/N1489195795"
            ],
            "dedication": "Annunciation of the Theotokos"
        },
        {
            "id": "tz-ax-kitisi-saint-stylianos",
            "parent": "ax-arusha",
            "name": "Church of Saint Stylianos in Kitisi",
            "local": "Ιερός Ναός Αγίου Στυλιανού στο Κιτίσι",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Kitisi",
            "checked": "2026-12-16",
            "address": [
                "Kitisi, Idodi, Iringa, Tanzania"
            ],
            "sources": [
                "https://orthodoxmission.org.gr/2026/08/nea-geotrisi-a-poor-village-in-tanzania/",
                "https://ajutorpentrutanzania.ro/cum-este-biserica-ortodoxa-din-tanzania",
                "https://www.nbs.go.tz/nbs/takwimu/census2012/Village_Statistics%28ondoa%29.pdf#page=205"
            ],
            "dedication": "Saint Stylianos"
        },
        {
            "id": "tz-ax-idodi-saint-paraskevi",
            "parent": "ax-arusha",
            "name": "Church of Saint Paraskevi of Epivates in Idodi",
            "local": "Ιερός Ναός Αγίας Παρασκευής της Επιβατινής στο Ιντόντι",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Idodi",
            "checked": "2026-12-16",
            "address": [
                "Idodi, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/new-borehole-constructed-by-the-holy-metropolis-of-arusha-in-idodi-village/",
                "https://ierapostolikistegi.gr/en/for-i-was-hungry-and-you-gave-me-food-to-eat-matthew-2535/",
                "https://ajutorpentrutanzania.ro/cum-este-biserica-ortodoxa-din-tanzania"
            ],
            "dedication": "Saint Paraskevi of Epivates"
        },
        {
            "id": "tz-ax-tungamalenga-saint-john-baptist",
            "parent": "ax-arusha",
            "name": "Church of Saint John the Forerunner in Tungamalenga",
            "local": "Ιερός Ναός Τιμίου Προδρόμου στην Τουνγκαμαλένγκα",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Tungamalenga",
            "checked": "2026-12-16",
            "address": [
                "Tungamalenga, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/inauguration-of-our-new-borehole-in-tanzania/",
                "https://ajutorpentrutanzania.ro/cum-este-biserica-ortodoxa-din-tanzania"
            ],
            "dedication": "Saint John the Forerunner"
        },
        {
            "id": "tz-ax-iringa-igangidungu-transfiguration",
            "parent": "ax-arusha",
            "name": "Church of the Transfiguration of the Saviour in Igangidung'u",
            "local": "Ιερός Ναός Μεταμορφώσεως του Σωτήρος",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Igangidung'u",
            "checked": "2026-12-16",
            "address": [
                "Igangidung'u, Kihanga, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/pastoral-visit-of-his-eminence-metropolitan-agathonikos-of-arusha-to-singida-for-the-feast-of-the-transfiguration-of-our-saviour/",
                "https://ajutorpentrutanzania.ro/cum-este-biserica-ortodoxa-din-tanzania",
                "https://hfrs.moh.go.tz/web/index.php?facility_code=101529-6&r=portal%2Fpdf-facility-detail#page=1"
            ],
            "dedication": "Transfiguration of the Saviour"
        },
        {
            "id": "tz-ax-ilala-simba-saint-panteleimon",
            "parent": "ax-arusha",
            "name": "Church of Saint Panteleimon in Ilalasimba",
            "local": "Ιερός Ναός Αγίου Παντελεήμονος στην Ιλαλασίμπα",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Ilalasimba",
            "checked": "2026-12-16",
            "address": [
                "Ilalasimba, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/our-new-borehole-in-ilalasimba/",
                "https://ierapostolikistegi.gr/en/solemn-feast-of-saint-panteleimon-in-ilalasimba/",
                "https://www.oag.go.tz/uploads/documents/en-1773033342-6%20March%202026%20%281%29.pdf#page=158"
            ],
            "dedication": "Saint Panteleimon"
        },
        {
            "id": "tz-ax-masege-paisios-luke",
            "parent": "ax-arusha",
            "name": "Church of Saints Paisios the Athonite and Luke the Physician in Masege",
            "local": "Ιερός Ναός Αγίων Παϊσίου του Αγιορείτου και Λουκά του Ιατρού στο Μασέγκε",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Masege",
            "checked": "2026-12-16",
            "address": [
                "Masege, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/the-sunday-of-the-samaritan-woman-in-the-holy-metropolis-of-arusha-divine-liturgy-baptisms-and-meals-of-love-charity-meals/",
                "https://ierapostolikistegi.gr/en/holy-church-of-st-paisios-the-athonite-and-st-luke-the-surgeon-in-mashege/",
                "https://ierapostolikistegi.gr/en/divine-liturgy-in-honor-of-saint-paisios-at-the-highest-altitude-church-dedicated-to-his-memory-in-the-world/"
            ],
            "dedication": "Saints Paisios the Athonite and Luke the Physician"
        },
        {
            "id": "tz-ax-mlowa-holy-archangels",
            "parent": "ax-arusha",
            "name": "Church of the Holy Archangels in Mlowa",
            "local": "Ιερός Ναός Αγίων Αρχαγγέλων",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Mlowa",
            "checked": "2026-12-16",
            "address": [
                "Mlowa, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/christmas-in-tanzania-2/",
                "https://ajutorpentrutanzania.ro/cum-este-biserica-ortodoxa-din-tanzania",
                "https://orthodoxmission.org.gr/2012/10/%CE%B4%CE%B9%CE%B1%CE%B2%CE%AC%CF%82-%CE%B5%CE%B9%CF%82-%CF%84%CE%B1%CE%BD%CE%B6%CE%B1%CE%BD%CE%AF%CE%B1%CE%BD-%CE%B2%CE%BF%CE%AE%CE%B8%CE%B7%CF%83%CE%BF%CE%BD-%CE%B7%CE%BC%CE%AF%CE%BD/"
            ],
            "dedication": "Holy Archangels Michael and Gabriel"
        },
        {
            "id": "tz-ax-kiwele-saints-evlambios-evlambia",
            "parent": "ax-arusha",
            "name": "Church of Saints Evlambios and Evlambia in Kiwele",
            "local": "Ιερός Ναός Αγίων Ευλαμπίου και Ευλαμπίας",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Kiwele",
            "checked": "2026-12-16",
            "address": [
                "Kiwele, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/for-i-was-hungry-and-you-gave-me-food-to-eat-matthew-2535/",
                "https://ajutorpentrutanzania.ro/cum-este-biserica-ortodoxa-din-tanzania"
            ],
            "dedication": "Saints Evlambios and Evlambia"
        },
        {
            "id": "tz-ax-msisina-saint-christodoulos",
            "parent": "ax-arusha",
            "name": "Church of Saint Christodoulos in Msisina",
            "local": "Ιερός Ναός Αγίου Χριστοδούλου",
            "kind": "parish",
            "rank": "Church",
            "country": "TZ",
            "seat": "Msisina",
            "checked": "2026-12-16",
            "address": [
                "Msisina, Iringa, Tanzania"
            ],
            "sources": [
                "https://ierapostolikistegi.gr/en/for-i-was-hungry-and-you-gave-me-food-to-eat-matthew-2535/",
                "https://ajutorpentrutanzania.ro/cum-este-biserica-ortodoxa-din-tanzania",
                "https://polis.bunge.go.tz/members/608/contributions"
            ],
            "dedication": "Saint Christodoulos"
        },
        {
            "id": "tz-ax-makombe-saint-parthenius",
            "parent": "ax-arusha",
            "name": "Parish of Saint Parthenius in Makombe",
            "local": "Parohia Ortodoxă Sfântul Partenie din Makombe",
            "kind": "parish",
            "rank": "Parish",
            "country": "TZ",
            "seat": "Makombe",
            "checked": "2026-12-16",
            "address": [
                "Makombe, Iringa, Tanzania"
            ],
            "sources": [
                "https://basilica.ro/en/romanian-orthodox-well-project-makombe-tanzania/",
                "https://www.nbs.go.tz/nbs/takwimu/census2012/Village_Statistics%28ondoa%29.pdf#page=205"
            ],
            "dedication": "Saint Parthenius"
        },
    ],
    "ax-bukoba": [
        row(
            "tz-ax-bukoba-holy-apostles-cathedral",
            "ax-bukoba", "parish", "Metropolitan Cathedral",
            "Holy Apostles Metropolitan Cathedral in Bukoba",
            "Μητροπολιτικός Ναός Αγίων Αποστόλων Μπουκόμπας",
            [AX_BUKOBA, AX_BUKOBA_VISIT], "Bukoba"),
        row(
            "tz-ax-kibuye-macrina-monastery",
            "ax-bukoba", "monastery", "Monastery",
            "Monastery of Saint Macrina in Kibuye",
            "Ιερά Μονή Αγίας Μακρίνας Κιμπούγιε",
            [AX_BUKOBA_VISIT, AX_BUKOBA], "Kibuye"),
    ],
    "ru-south-africa": [
        row(
            "tz-ru-central-deanery", "ru-south-africa", "diocese",
            "Deanery", "Central Deanery of the United Republic of Tanzania",
            "Центральное благочиние Объединенной Республики Танзания",
            [RU_ROSTER_RU, RU_ROSTER_EN, ru(
                "novosti/naznachen-novyj-blagochinnyj-czentralnogo-"
                "okruga-v-tanzanii/")],
            emails=["filaretoskimaro@gmail.com"],
            contact_sources=[RU_ROSTER_EN, RU_ROSTER_RU]),
        row(
            "tz-ru-northern-deanery", "ru-south-africa", "diocese",
            "Deanery", "Northern Deanery of the United Republic of Tanzania",
            "Северное благочиние Объединенной Республики Танзания",
            [RU_ROSTER_RU, RU_ROSTER_EN, ru(
                "novosti/mitropolit-konstantin-vozglavil-sobranie-"
                "duhovenstva-severnogo-blagochiniya-tanzanii-3/")],
            emails=["petermajuni@gmail.com"],
            contact_sources=[RU_ROSTER_EN, RU_ROSTER_RU]),
        row(
            "tz-ru-dar-es-salaam-matrona", "tz-ru-central-deanery",
            "parish", "Parish",
            "Parish of Blessed Matrona of Moscow in Dar es Salaam",
            "Приход блаженной Матроны Московской в г. Дар-эс-Салам",
            [ru("novosti/v-nedelyu-o-bludnom-syne-glava-patriarshego-"
                "ekzarhata-afriki-sovershil-liturgiyu-v-dar-es-salame-"
                "tanzaniya/"), RU_ROSTER_RU], "Dar es Salaam",
            emails=["filaretoskimaro@gmail.com"],
            contact_sources=[RU_ROSTER_EN, RU_ROSTER_RU]),
        row(
            "tz-ru-kisarawe-nina", "tz-ru-central-deanery", "parish",
            "Parish", "Parish of Saint Nina Equal-to-the-Apostles in Kisarawe",
            "Приход святой равноапостольной Нины в г. Кисараве",
            [ru("novosti/v-prazdnik-ikony-bozhiej-materi-troeruchicza-"
                "mitropolit-konstantin-sovershil-liturgiyu-na-prihode-"
                "svyatoj-niny-v-tanzanii-2/"), RU_VISIT], "Kisarawe"),
        row(
            "tz-ru-kimamba-nicholas", "tz-ru-central-deanery", "parish",
            "Church", "Saint Nicholas the Wonderworker Church in Kimamba",
            "Храм святителя Николая Чудотворца в с. Кимамба",
            [ru("novosti/v-nikolskom-hrame-v-s-kimamba-tanzaniya-pyat-"
                "chelovek-prinyali-tainstvo-kreshheniya/"),
             ru("novosti/mitropolit-konstantin-osvyatil-hram-svyatitelya-"
                "nikolaya-chudotvorcza-v-tanzanii-i-sovershil-liturgiyu-"
                "v-novoosvyashhennom-hrame-2/"), RU_VISIT],
            "Kimamba, Morogoro Region"),
        row(
            "tz-ru-melela-vladimir", "tz-ru-central-deanery", "parish",
            "Parish", "Parish of Saint Vladimir Equal-to-the-Apostles in Melela",
            "Приход святого равноапостольного великого князя Владимира в с. Мелела",
            [ru("novosti/provedena-beseda-po-osnovam-pravoslavnoj-very-v-"
                "obshhine-plemeni-masai-v-tanzanii/")], "Melela"),
        row(
            "tz-ru-nyamahana-catherine", "tz-ru-central-deanery",
            "parish", "Parish",
            "Parish of Saint Catherine the Great Martyr in Nyamahana",
            "Приход великомученицы Екатерины в с. Ньямахана",
            [ru("novosti/sem-chelovek-prinyali-tainstvo-kreshheniya-na-"
                "prihode-velikomucheniczy-ekateriny-v-tanzanii/")],
            "Nyamahana"),
        row(
            "tz-ru-venda-theotokos-construction", "tz-ru-central-deanery",
            "parish", "Church Under Construction",
            "Church of the Most Holy Theotokos Under Construction in Venda",
            "Строящийся храм в честь Пресвятой Богородицы в с. Венда",
            [ru("donations/pomozhem-postroit-hram-presvyatoj-bogorodiczy-"
                "v-tanzanii/")], "Venda, Iringa Region"),
        row(
            "tz-ru-mafuluto-cyril-alexandria", "tz-ru-central-deanery",
            "parish", "Parish", "Parish of Saint Cyril of Alexandria in Mafuluto",
            "Приход святителя Кирилла Александрийского в с. Мафулуто",
            [ru("novosti/27-chelovek-kreshheny-v-okruge-iringa-tanzaniya/")],
            "Mafuluto, Iringa Region"),
        row(
            "tz-ru-imamba-cyril", "tz-ru-northern-deanery", "parish",
            "Parish", "Parish of Saint Cyril Equal-to-the-Apostles in Imamba",
            "Приход равноапостольного Кирилла, учителя Словенского, в с. Имамба",
            [RU_ROSTER_RU, ru("fotoalbomy/na-prihode-ravnoapostolnogo-"
                "kirilla-v-tanzanii-soversheno-tainstvo-kreshheniya/")],
            "Imamba", emails=["petermajuni@gmail.com"],
            contact_sources=[RU_ROSTER_EN, RU_ROSTER_RU]),
        row(
            "tz-ru-kikatiti-seraphim-sarov", "tz-ru-northern-deanery",
            "parish", "Parish", "Parish of Saint Seraphim of Sarov in Kikatiti",
            "Приход преподобного Серафима Саровского в г. Кикатити",
            [ru("novosti/mitropolit-konstantin-posetil-prihod-"
                "prepodobnogo-serafima-sarovskogo-na-severe-tanzanii/"),
             RU_VISIT], "Kikatiti, Arusha Region"),
        row(
            "tz-ru-runyinya-george", "tz-ru-northern-deanery", "parish",
            "Parish", "Parish of Saint George the Victory-Bearer in Runyinya",
            "Приход великомученика Георгия Победоносца в с. Руньинья",
            [ru("novosti/sostoyalos-sobranie-duhovenstva-severnogo-"
                "blagochiniya-tanzanii/")], "Runyinya"),
        row(
            "tz-ru-silayo-nicholas", "tz-ru-northern-deanery", "parish",
            "Parish", "Parish of Saint Nicholas the Wonderworker in Silayo",
            "Приход святителя Николая Чудотворца в с. Силайо",
            [ru("novosti/v-severnom-blagochinii-tanzanii-prinyali-"
                "tainstvo-kreshheniya-16-mestnyh-zhitelej/")], "Silayo"),
        row(
            "tz-ru-butengo-nicholas", "tz-ru-northern-deanery", "parish",
            "Parish", "Parish of Saint Nicholas the Wonderworker in Butengo",
            "Приход святителя Николая Чудотворца в с. Бутенго",
            [ru("novosti/v-nedelyu-8-yu-po-pyatidesyatnicze-patriarshij-"
                "ekzarh-afriki-sovershil-liturgiyu-na-nikolskom-prihode-"
                "v-tanzanii-2/"), RU_VISIT], "Butengo"),
        row(
            "tz-ru-musoma-demetrius", "tz-ru-northern-deanery", "parish",
            "Parish", "Parish of Saint Demetrius the Great Martyr in Musoma",
            "Приход великомученика Димитрия Солунского в г. Мусома",
            [ru("novosti/priobreten-tent-dlya-prihoda-velikomuchenika-"
                "dimitriya-solunskogo-v-tanzanii/"), RU_VISIT], "Musoma"),
        row(
            "tz-ru-mwanza-annunciation", "tz-ru-northern-deanery",
            "parish", "Parish", "Annunciation Parish in Mwanza",
            "Благовещенский приход в г. Мванза",
            [ru("novosti/patriarshij-ekzarh-afriki-sovershil-tainstvo-"
                "kreshheniya-v-vodah-ozera-viktoriya/"), RU_VISIT], "Mwanza"),
        row(
            "tz-ru-bugaza-peter-paul", "tz-ru-northern-deanery",
            "parish", "Parish",
            "Parish of the Holy Apostles Peter and Paul in Bugaza",
            "Приход святых апостолов Петра и Павла в с. Бугаза",
            [ru("novosti/episkop-konstantin-sovershil-liturgiyu-i-"
                "kreshhenie-na-prihode-app-petra-i-pavla-v-tanzanii/")],
            "Bugaza"),
        row(
            "tz-ru-mgajwale-cosmas-damian", "tz-ru-northern-deanery",
            "parish", "Parish", "Parish of Saints Cosmas and Damian in Mgajwale",
            "Приход святых бессребреников Космы и Дамиана в с. Мгаджвале",
            [ru("novosti/i-o-patriarshego-ekzarha-afriki-sovershil-"
                "moleben-na-prihode-svv-kosmy-i-damiana-v-tanzanii/")],
            "Mgajwale"),
        row(
            "tz-ru-nyakahama-anthony-great", "tz-ru-northern-deanery",
            "parish", "Parish", "Parish of Saint Anthony the Great in Nyakahama",
            "Приход преподобного Антония Великого в с. Ньякахама",
            [ru("novosti/episkop-konstantin-sovershil-moleben-na-"
                "prihode-v-chest-prp-antoniya-velikogo-v-tanzanii/")],
            "Nyakahama"),
    ],
}

EXPECTED = {"ax-irinopolis": 1, "ax-arusha": 25, "ax-bukoba": 2,
            "ru-south-africa": 19}
EXPECTED_TOTAL = 47
EXPECTED_RUSSIAN_DEANERIES = 2
EXPECTED_RUSSIAN_PARISHES = 17
EXPECTED_RUSSIAN_ROSTER_PARISHES = 31
ALLOWED_KINDS = {"diocese", "parish", "monastery"}
ALLOWED_RANKS = {
    "Deanery", "Parish", "Church", "Cathedral",
    "Metropolitan Cathedral", "Monastery", "Church Under Construction",
    "Episcopal District",
}
ENGLISH_NAMES = {r["id"]: r["name"] for rows in ROWS.values() for r in rows}
ENGLISH_SEATS = {
    r["seat"]: r["seat"] for rows in ROWS.values() for r in rows
    if r.get("seat")
}


def clean(source):
    item = {k: v for k, v in source.items() if v not in (None, "", [])}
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
        raise ValueError("%s carries forbidden punctuation" % item.get("id"))
    return item


def validate_row(item, branch_parent, branch_seen):
    row_id = item.get("id")
    if not row_id or not re.fullmatch(r"[a-z0-9-]+", row_id):
        raise ValueError("invalid or missing id: %s" % row_id)
    if item.get("parent") not in branch_seen:
        raise ValueError("%s hangs off an unknown parent" % row_id)
    if item.get("country") != "TZ":
        raise ValueError("%s is outside Tanzania" % row_id)
    if item.get("kind") not in ALLOWED_KINDS:
        raise ValueError("%s has an unsupported kind" % row_id)
    if item.get("rank") not in ALLOWED_RANKS:
        raise ValueError("%s has an unsupported rank" % row_id)
    if item.get("rank") in {"Deanery", "Episcopal District"}:
        if item.get("kind") != "diocese" or item.get("parent") != branch_parent:
            raise ValueError("%s has malformed deanery hierarchy" % row_id)
    elif item.get("kind") == "diocese":
        raise ValueError("%s uses diocese kind for a non-deanery" % row_id)
    if item.get("kind") == "monastery" and item.get("rank") != "Monastery":
        raise ValueError("%s has malformed monastery rank" % row_id)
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
            row_id = item["id"]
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
            "v": 1, "parent": branch_parent, "country": "TZ", "rows": rows,
        }
    if total != EXPECTED_TOTAL:
        raise ValueError("Tanzania must publish exactly %d rows" % EXPECTED_TOTAL)
    russian = ROWS["ru-south-africa"]
    if sum(r["rank"] == "Deanery" for r in russian) != \
            EXPECTED_RUSSIAN_DEANERIES:
        raise ValueError("Tanzania Russian deanery total is out of sync")
    if sum(r["kind"] == "parish" for r in russian) != \
            EXPECTED_RUSSIAN_PARISHES:
        raise ValueError("Tanzania Russian parish total is out of sync")
    if EXPECTED_RUSSIAN_ROSTER_PARISHES - EXPECTED_RUSSIAN_PARISHES != 14:
        raise ValueError("Tanzania Russian roster remainder is out of sync")
    if set(ENGLISH_NAMES) != all_seen - set(ROWS):
        raise ValueError("Tanzania English name map is out of sync")
    return payloads


def validate_candidate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if ledger.get("v") != 1 or ledger.get("country") != "TZ":
        raise ValueError("Tanzania candidate ledger has the wrong schema")
    if ledger.get("checked") != FOLLOWUP_CHECKED:
        raise ValueError("Tanzania candidate ledger check date is out of sync")
    expected = {
        "existing_alexandrian_parents": 3,
        "alexandrian_subordinate_bodies": EXPECTED_TOTAL - EXPECTED["ru-south-africa"],
        "ru-south-africa": 19,
        "russian_named_deaneries": 2,
        "russian_named_parishes": 17,
        "russian_roster_total_parishes": 31,
        "russian_aggregate_only_remainder": 14,
        "new_subordinate_bodies": EXPECTED_TOTAL,
    }
    if ledger.get("published_summary") != expected:
        raise ValueError("Tanzania candidate ledger totals are out of sync")
    sections = ("candidates", "reconciliation",
                "official_jurisdiction_audit", "exclusions")
    for key in sections:
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Tanzania candidate ledger lacks %s" % key)
    ids = []
    for item in ledger["candidates"]:
        candidate_id = item.get("candidate_id")
        if not candidate_id or not re.fullmatch(r"[a-z0-9-]+", candidate_id):
            raise ValueError("candidate ledger carries an invalid id")
        if item.get("country") != "TZ":
            raise ValueError("%s is outside Tanzania" % candidate_id)
        ids.append(candidate_id)
    if len(ids) != len(set(ids)):
        raise ValueError("Tanzania candidate ledger has duplicate ids")
    for section in sections:
        for item in ledger[section]:
            sources = item.get("sources") or []
            if not sources or len(sources) > 3:
                raise ValueError("Tanzania ledger item has bad source count")
            if not all(str(url).startswith("https://") for url in sources):
                raise ValueError("Tanzania ledger carries a non-HTTPS source")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in (
            "\u2013", "\u2014", "\ufffd", "\u2018", "\u2019",
            "\u201c", "\u201d")):
        raise ValueError("Tanzania candidate ledger has forbidden punctuation")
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
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Tanzania: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print("Tanzania: %d current officially named subordinate bodies "
              "across 4 existing parent branches" % EXPECTED_TOTAL)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
