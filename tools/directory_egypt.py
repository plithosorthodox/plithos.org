#!/usr/bin/env python3
"""Current officially named Eastern Orthodox bodies in Egypt.

The current first-party records of the Patriarchate of Alexandria, the
Church of Sinai, and the Moscow Patriarchate establish the bodies below.
The existing autonomous Church, patriarchal, metropolitan, and eparchial
rows are not duplicated here.

    python tools/directory_egypt.py --check
    python tools/directory_egypt.py --dump
"""

import argparse
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = ROOT / "tools" / "directory_candidates" / "egypt.json"
CHECKED = "2026-11-15"

AX_COMMISSIONS = (
    "https://www.patriarchateofalexandria.com/to-patriarcheio/"
    "dioikitiki-organosi/patriarchikes-epitropeies/"
)
AX_SAVVAS = (
    "https://www.patriarchateofalexandria.com/the-patriarchate/"
    "patriarchiki-moni-osioy-savva/?lang=en"
)
AX_GEORGE = (
    "https://www.patriarchateofalexandria.com/the-patriarchate/"
    "patriarchiki-moni-agioy-georgioy/?lang=en"
)
AX_NICHOLAS_WOMEN = (
    "https://www.patriarchateofalexandria.com/"
    "idrysi-gynaikeias-ieras-patriarchikis-monis-kai-monachiki-koyra-dyo-"
    "neon-monazoyson/"
)
AX_NEW_CAPITAL = (
    "https://www.patriarchateofalexandria.com/"
    "o-patriarchis-theodoros-v-chtizei-to-ayrio-toy-patriarcheioy-stin-aigypto/"
)
AX_PELUSIUM = (
    "https://www.patriarchateofalexandria.com/archdioceses/"
    "iera-mitropoli-piloysioy/"
)
AX_PORT_SAID = (
    "https://www.patriarchateofalexandria.com/"
    "patriarchiki-theia-leitoyrgia-stin-kathedra-tis-i-mitropoleos-piloysioy/"
)
AX_PORT_SAID_CURRENT = (
    "https://www.patriarchateofalexandria.com/"
    "enthronisi-toy-sev-mitropolitoy-piloysioy-k-nifonos-ypo-tis-athm/"
)

SINAI_CAIRO_EN = (
    "https://www.sinaimonastery.com/index.php/en/description/"
    "shrines-dependencies/cairo-dependency"
)
SINAI_CAIRO_EL = (
    "https://www.sinaimonastery.com/index.php/el/"
    "%CF%80%CE%B5%CF%81%CE%B9%CE%B3%CF%81%CE%B1%CF%86%CE%B7/"
    "%CE%BC%CE%B5%CF%84%CE%BF%CF%87%CE%B9%CE%B1-%CE%BA%CE%B1%CE%B9-"
    "%CE%BA%CE%B1%CE%B8%CE%B9%CF%83%CE%BC%CE%B1%CF%84%CE%B1/"
    "%CE%BC%CE%B5%CF%84%CE%BF%CF%87%CE%B9-%CF%84%CE%BF%CF%85-"
    "%CE%BA%CE%B1%CF%8A%CF%81%CE%BF%CF%85"
)
SINAI_RAITHO_EN = (
    "https://www.sinaimonastery.com/st-catherine/index.php/en/description/"
    "shrines-dependencies/raitho-el-tur"
)
SINAI_RAITHO_EL = (
    "https://www.sinaimonastery.com/index.php/el/"
    "%CF%80%CE%B5%CF%81%CE%B9%CE%B3%CF%81%CE%B1%CF%86%CE%B7/"
    "%CE%BC%CE%B5%CF%84%CE%BF%CF%87%CE%B9%CE%B1-%CE%BA%CE%B1%CE%B9-"
    "%CE%BA%CE%B1%CE%B8%CE%B9%CF%83%CE%BC%CE%B1%CF%84%CE%B1/"
    "%CF%81%CE%B1%CF%8A%CE%B8%CF%89"
)
SINAI_PHARAN_EN = (
    "https://www.sinaimonastery.com/index.php/en/description/"
    "shrines-dependencies/pharan"
)
SINAI_PHARAN_EL = (
    "https://www.sinaimonastery.com/index.php/el/"
    "%CF%80%CE%B5%CF%81%CE%B9%CE%B3%CF%81%CE%B1%CF%86%CE%B7/"
    "%CE%BC%CE%B5%CF%84%CE%BF%CF%87%CE%B9%CE%B1-%CE%BA%CE%B1%CE%B9-"
    "%CE%BA%CE%B1%CE%B8%CE%B9%CF%83%CE%BC%CE%B1%CF%84%CE%B1/"
    "%CF%86%CE%B1%CF%81%CE%B1%CE%BD"
)
SINAI_TARFA_EN = (
    "https://sinaimonastery.com/index.php/en/description/"
    "shrines-dependencies/tarfa"
)
SINAI_TARFA_EL = (
    "https://sinaimonastery.com/st-catherine/index.php/el/"
    "%CF%80%CE%B5%CF%81%CE%B9%CE%B3%CF%81%CE%B1%CF%86%CE%B7/"
    "%CE%BC%CE%B5%CF%84%CE%BF%CF%87%CE%B9%CE%B1-%CE%BA%CE%B1%CE%B9-"
    "%CE%BA%CE%B1%CE%B8%CE%B9%CF%83%CE%BC%CE%B1%CF%84%CE%B1/"
    "%CF%84%CE%B1%CF%81%CF%86%CE%B1"
)

RU_EGYPT = "https://exarchate-africa.ru/dioceses_cat/egipet/"
RU_CAIRO = "https://exarchate-africa.ru/dioceses/prihod-v-kaire/"
RU_CAIRO_CURRENT = (
    "https://exarchate-africa.ru/novosti/"
    "v-den-pamyati-prepodobnogo-sergiya-radonezhskogo-mitropolit-konstantin-"
    "vozglavil-prestolnye-torzhestva-v-kaire/"
)
RU_GIZA = "https://exarchate-africa.ru/dioceses/hram-sv-vmch-miny/"
RU_GIZA_DECR = "https://mospat.ru/en/news/90331/"
RU_HURGHADA = "https://exarchate-africa.ru/dioceses/prihod-v-hurgade/"
RU_HURGHADA_CURRENT = (
    "https://exarchate-africa.ru/novosti/"
    "vikarij-patriarshego-ekzarhata-afriki-episkop-evfimij-sovershil-liturgiyu-"
    "na-prihode-svyatyh-zhen-mironosicz-v-hurgade/"
)
RU_MADINA = (
    "https://exarchate-africa.ru/dioceses/"
    "prihod-prp-serafima-sarovskogo-v-pos-madina/"
)
RU_MADINA_CURRENT = (
    "https://exarchate-africa.ru/novosti/"
    "prestolnyj-prazdnik-otmetili-na-prihode-prepodobnogo-serafima-sarovskogo-"
    "v-poselke-madina-egipet/"
)
RU_EL_DABAA = (
    "https://exarchate-africa.ru/novosti/"
    "episkop-luhoviczkij-evfimij-sovershil-pervuyu-liturgiyu-v-hrame-vseh-"
    "svyatyh-v-zemle-egipetskoj-prosiyavshih-v-g-el-dabaa-egipet/"
)
RU_EL_DABAA_CONSECRATION = (
    "https://exarchate-africa.ru/en/news/"
    "the-chairman-of-the-decr-attended-the-minor-consecration-of-a-church-at-"
    "the-construction-site-of-the-el-dabaa-nuclear-power-plant-in-egypt/"
)


def body(row_id, parent, name, local, seat, rank, sources,
         kind="parish", address=None):
    return {
        "id": row_id,
        "parent": parent,
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "EG",
        "address": address,
        "sources": sources,
    }


AX_ROWS = [
    body(
        "eg-ax-alexandria-savvas-monastery", "alexandria",
        "Patriarchal Monastery of Saint Savvas the Sanctified in Alexandria",
        "Ιερά Πατριαρχική Μονή Οσίου Σάββα του Ηγιασμένου Αλεξανδρείας",
        "Alexandria", "Patriarchal Monastery", [AX_COMMISSIONS, AX_SAVVAS],
        kind="monastery",
    ),
    body(
        "eg-ax-alexandria-savvas-patriarchal-church",
        "eg-ax-alexandria-savvas-monastery",
        "Patriarchal Church of Saint Savvas the Sanctified at Saint Savvas Monastery",
        "Ιερός Πατριαρχικός Ναός Οσίου Σάββα του Ηγιασμένου",
        "Alexandria", "Patriarchal Church", [AX_COMMISSIONS, AX_SAVVAS],
    ),
    body(
        "eg-ax-alexandria-annunciation", "alexandria",
        "Church of the Annunciation of the Theotokos in Alexandria",
        "Ιερός Ναός Ευαγγελισμού της Θεοτόκου", "Alexandria", "Church",
        [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-alexandria-nicholas-womens-monastery", "alexandria",
        "Women's Patriarchal Monastery of Saint Nicholas in Ibrahimiya",
        "Ιερά Μονή Αγίου Νικολάου Ιμβραημίας",
        "Alexandria", "Patriarchal Monastery",
        [AX_COMMISSIONS, AX_NICHOLAS_WOMEN], kind="monastery",
    ),
    body(
        "eg-ax-alexandria-dormition-arabic-community", "alexandria",
        "Church of the Dormition of the Theotokos of the Arabic-speaking Community",
        "Ιερός Ναός Κοιμήσεως της Θεοτόκου", "Alexandria", "Church",
        [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-alexandria-archangels", "alexandria",
        "Church of the Holy Archangels in Alexandria",
        "Ιερός Ναός Παμμεγίστων Ταξιαρχών", "Alexandria", "Church",
        [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-sidi-bishr-paraskevi", "alexandria",
        "Patriarchal Church of Saint Paraskevi in Sidi Bishr",
        "Ιερός Πατριαρχικός Ναός Αγίας Παρασκευής Σίντι Μπίσρ",
        "Sidi Bishr", "Patriarchal Church", [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-alexandria-anthony-arabic-community", "alexandria",
        "Church of Saint Anthony of the Arabic-speaking Community",
        "Ιερός Ναός Αγίου Αντωνίου", "Alexandria", "Church",
        [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-aboukir-unmercenaries", "alexandria",
        "Patriarchal Church of the Holy Unmercenaries in Aboukir",
        "Ιερός Πατριαρχικός Ναός Αγίων Αναργύρων Αμπουκίρ",
        "Aboukir", "Patriarchal Church", [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-alexandria-george-retirement-home", "alexandria",
        "Church of Saint George in the Antoniades-Kaniskereios Retirement Home",
        "Ιερός Ναός Αγίου Γεωργίου",
        "Alexandria", "Church", [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-alexandria-catherine-consulate", "alexandria",
        "Church of Saint Catherine in the Consulate General of Greece in Alexandria",
        "Ιερός Ναός Αγίας Αικατερίνης εντός του Γενικού Ελληνικού Προξενείου Αλεξανδρείας",
        "Alexandria", "Church", [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-alexandria-john-forerunner-hospital", "alexandria",
        "Church of Saint John the Forerunner in the Kotsikeion Hospital",
        "Ιερός Ναός Τιμίου Προδρόμου",
        "Alexandria", "Church", [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-alexandria-dormition-greek-cemetery", "alexandria",
        "Church of the Dormition of the Theotokos in the Greek Community Cemetery",
        "Ιερός Ναός Κοιμήσεως της Θεοτόκου εντός του Κοιμητηρίου της Ελληνικής Κοινότητας Αλεξανδρείας",
        "Alexandria", "Church", [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-alexandria-joseph-arimathea-cemetery", "alexandria",
        "Church of Joseph of Arimathea in the Arabic-speaking Community Cemetery",
        "Ιερός Ναός Ιωσήφ του από Αριμαθαίας εντός του Κοιμητηρίου της Κοινότητας Αραβοφώνων",
        "Alexandria", "Church", [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-alexandria-holy-theodores-chapel", "alexandria",
        "Chapel of the Holy Theodores in the Patriarchal Mansion",
        "Ιερό Παρεκκλήσιο Αγίων Θεοδώρων",
        "Alexandria", "Chapel", [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-alexandria-mark-nectarios-chapel",
        "eg-ax-alexandria-savvas-monastery",
        "Chapel of Saint Mark the Evangelist and Saint Nectarios at Saint Savvas Monastery",
        "Ιερό Παρεκκλήσιο Αποστόλου και Ευαγγελιστού Μάρκου και Αγίου Νεκταρίου εντός της Ιεράς Πατριαρχικής Μονής Αγίου Σάββα",
        "Alexandria", "Chapel", [AX_COMMISSIONS, AX_SAVVAS],
    ),
    body(
        "eg-ax-cairo-nicholas-monastery", "alexandria",
        "Patriarchal Monastery of Saint Nicholas in Cairo",
        "Ιερά Πατριαρχική Μονή Αγίου Νικολάου Καΐρου", "Cairo",
        "Patriarchal Monastery", [AX_COMMISSIONS], kind="monastery",
    ),
    body(
        "eg-ax-cairo-nicholas-patriarchal-church",
        "eg-ax-cairo-nicholas-monastery",
        "Patriarchal Church of Saint Nicholas at Saint Nicholas Monastery",
        "Ιερός Πατριαρχικός Ναός του Αγίου Νικολάου",
        "Cairo", "Patriarchal Church", [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-cairo-constantine-helen", "alexandria",
        "Church of Saints Constantine and Helen in Cairo",
        "Ιερός Ναός των Αγίων Κωνσταντίνου και Ελένης", "Cairo", "Church",
        [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-cairo-michael-gabriel", "alexandria",
        "Church of the Archangels Michael and Gabriel in Cairo",
        "Ιερός Ναός των Αρχαγγέλων Μιχαήλ και Γαβριήλ", "Cairo", "Church",
        [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-cairo-unmercenaries", "alexandria",
        "Patriarchal Church of the Holy Unmercenaries in Cairo",
        "Ιερός Πατριαρχικός Ναός των Αγίων Αναργύρων", "Cairo",
        "Patriarchal Church", [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-heliopolis-flight-egypt-cathedral", "alexandria",
        "Cathedral of the Theotokos in Heliopolis, the Flight into Egypt",
        "Ιερός Καθεδρικός Ναός Θεοτόκου εν Ηλιουπόλει (Η φυγή εις Αίγυπτον)",
        "Heliopolis", "Cathedral", [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-helwan-spyridon", "alexandria",
        "Patriarchal Church of Saint Spyridon in Helwan",
        "Ιερός Πατριαρχικός Ναός του Αγίου Σπυρίδωνος",
        "Helwan", "Patriarchal Church", [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-zeitoun-demetrius", "alexandria",
        "Church of Saint Demetrius in Zeitoun",
        "Ιερός Ναός του Αγίου Δημητρίου", "Zeitoun", "Church",
        [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-cairo-nicholas-arabic-retirement-home", "alexandria",
        "Church of Saint Nicholas in the Arabic-speaking Community Retirement Home",
        "Ιερός Ναός Αγίου Νικολάου εντός του Γηροκομείου της Ελληνορθοδόξου Κοινότητος των Αραβοφώνων Καΐρου",
        "Cairo", "Church", [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-cairo-panteleimon-hospital", "alexandria",
        "Church of Saint Panteleimon in the Greek Community Hospital",
        "Ιερός Ναός του Αγίου Παντελεήμονος",
        "Cairo", "Church", [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-heliopolis-entry-theotokos-orphanage", "alexandria",
        "Church of the Entry of the Theotokos in the Spetseropouleion Orphanage",
        "Ιερός Ναός των Εισοδίων της Θεοτόκου",
        "Heliopolis", "Church", [AX_COMMISSIONS],
    ),
    body(
        "eg-ax-old-cairo-george-monastery", "alexandria",
        "Patriarchal Monastery of Saint George in Old Cairo",
        "Ιερά Πατριαρχική Μονή Αγίου Γεωργίου Παλαιού Καΐρου",
        "Old Cairo", "Patriarchal Monastery", [AX_COMMISSIONS, AX_GEORGE],
        kind="monastery",
    ),
    body(
        "eg-ax-old-cairo-dormition-monastery-cemetery",
        "eg-ax-old-cairo-george-monastery",
        "Church of the Dormition of the Theotokos in the Cemetery of Saint George Monastery",
        "Ιερός Ναός της Κοιμήσεως της Θεοτόκου",
        "Old Cairo", "Church", [AX_COMMISSIONS, AX_GEORGE],
    ),
    body(
        "eg-ax-new-capital-john-merciful-construction", "alexandria",
        "Church of Saint John the Merciful in the New Administrative Capital",
        "Ιερού Ναού του Αγίου Ιωάννου του Ελεήμονος, Πατριάρχου Αλεξανδρείας",
        "New Administrative Capital", "Church Under Construction",
        [AX_NEW_CAPITAL],
    ),
]

PELUSIUM_ROWS = [
    body(
        "eg-ax-port-said-transfiguration-cathedral", "ax-pelusium",
        "Cathedral of the Transfiguration of the Saviour in Port Said",
        "Ιερό Καθεδρικό Ναό Μεταμορφώσεως του Σωτήρος",
        "Port Said", "Cathedral",
        [AX_PELUSIUM, AX_PORT_SAID, AX_PORT_SAID_CURRENT],
    ),
]

SINAI_ROWS = [
    body(
        "eg-sinai-cairo-dependency", "sinai",
        "Cairo Dependency", "ΜΕΤΟΧΙ ΤΟΥ ΚΑΪΡΟΥ",
        "Cairo", "Dependency", [SINAI_CAIRO_EL, SINAI_CAIRO_EN],
        kind="monastery",
    ),
    body(
        "eg-sinai-cairo-catherine-chapel", "eg-sinai-cairo-dependency",
        "Chapel of Saint Catherine at the Cairo Dependency",
        "Ναὸς τῆς ἁγίας Αἰκατερίνης", "Cairo", "Chapel",
        [SINAI_CAIRO_EL, SINAI_CAIRO_EN],
    ),
    body(
        "eg-sinai-raitho-george-dependency", "sinai",
        "Sinai Dependency of Saint George at Raitho",
        "Τὸ Μετόχι τοῦ ἁγίου Γεωργίου",
        "Raitho", "Dependency", [SINAI_RAITHO_EL, SINAI_RAITHO_EN],
        kind="monastery",
    ),
    body(
        "eg-sinai-pharan-womens-hermitage", "sinai",
        "Women's Hermitage of Pharan",
        "Τὸ γυναικεῖο ἡσυχαστήριο τῆς Φαράν",
        "Pharan", "Hermitage", [SINAI_PHARAN_EL, SINAI_PHARAN_EN],
        kind="monastery",
    ),
    body(
        "eg-sinai-pharan-prophet-moses-church",
        "eg-sinai-pharan-womens-hermitage",
        "Church of the Prophet Moses at the Women's Hermitage of Pharan",
        "Ὁ Ναὸς τοῦ προφήτου Μωυσέως τοῦ Ἡσυχαστηρίου τῆς Φαράν",
        "Pharan", "Church", [SINAI_PHARAN_EL, SINAI_PHARAN_EN],
    ),
    body(
        "eg-sinai-tarfa-hermitage", "sinai",
        "Hermitage of Tarfa", "τὸ ἡσυχαστήριο τῆς Τάρφας",
        "Tarfa", "Hermitage", [SINAI_TARFA_EL, SINAI_TARFA_EN],
        kind="monastery",
    ),
]

RUSSIAN_ROWS = [
    body(
        "eg-ru-cairo-sergius", "ru-north-africa",
        "Parish of Saint Sergius of Radonezh in Cairo",
        "Приход прп. Сергия Радонежского", "Cairo", "Parish",
        [RU_EGYPT, RU_CAIRO, RU_CAIRO_CURRENT],
        address=[
            "г. Каир, район Замалек",
            "ул. Мохаммед Мазхар Паша, д. 35",
        ],
    ),
    body(
        "eg-ru-giza-parish", "ru-north-africa",
        "Parish in Giza", "Приход в Гизе", "Giza", "Parish",
        [RU_EGYPT, RU_GIZA, RU_GIZA_DECR],
    ),
    body(
        "eg-ru-hurghada-myrrhbearers", "ru-north-africa",
        "Parish of the Holy Myrrh-bearing Women in Hurghada",
        "Приход в Хургаде", "Hurghada", "Parish",
        [RU_EGYPT, RU_HURGHADA, RU_HURGHADA_CURRENT],
    ),
    body(
        "eg-ru-madina-seraphim", "ru-north-africa",
        "Parish of Saint Seraphim of Sarov in Madina",
        "Приход прп. Серафима Саровского в пос. Мадина",
        "Madina", "Parish", [RU_EGYPT, RU_MADINA, RU_MADINA_CURRENT],
        address=[
            "19А, Сан Сити (Мадина)",
            "Эль-Дабаа, провинция Матрух, 5004440",
        ],
    ),
    body(
        "eg-ru-el-dabaa-all-egypt-saints", "ru-north-africa",
        "Church of All Saints Who Shone Forth in the Land of Egypt in El Dabaa",
        "Храм Всех святых, в земле Египетской просиявших",
        "El Dabaa", "Church", [RU_EL_DABAA, RU_EL_DABAA_CONSECRATION],
    ),
]

for row in PELUSIUM_ROWS:
    if row["id"] == "eg-ax-port-said-transfiguration-cathedral":
        row.update({'address': ['Al-Thalathini Street at Salah Salem Street, Al-Sharq',
             'Port Said, Port Said Governorate, Egypt'],
 'sources': ['https://www.patriarchateofalexandria.com/archdioceses/iera-mitropoli-piloysioy/',
             'https://www.aldawlanews.com/print~1276945',
             'https://ahram.org.eg/daily/NewsPrint/1018392.aspx']})
PELUSIUM_ROWS.extend([{'id': 'eg-ax-port-said-saint-nicholas',
  'parent': 'ax-pelusium',
  'country': 'EG',
  'name': 'Church of Saint Nicholas in Port Said',
  'local': 'كنيسة القديس نيقولاوس للروم الأرثوذكس ببورسعيد',
  'seat': 'Port Said',
  'rank': 'Church',
  'kind': 'parish',
  'address': ['Al-Mashriq Street at Saad Zaghloul Street, Al-Sharq',
              'Port Said, Port Said Governorate, Egypt'],
  'sources': ['https://www.patriarchateofalexandria.com/ekato-chronia-ekklisiastikis-zois-kai-martyrias-sto-port-saint-i-ekatontaetirida-toy-ieroy-naoy-agioy-nikolaoy/',
              'https://www.elbalad.news/7205551',
              'https://www.coptstoday.com/amp/detail.php?Id=224924'],
  'checked': '2026-12-16'},
 {'id': 'eg-ax-damietta-saints-nicholas-george',
  'parent': 'ax-pelusium',
  'country': 'EG',
  'name': 'Metropolitan Church of Saints Nicholas and George in Damietta',
  'local': 'كنيسة القديسين نيقولاوس وجاورجيوس للروم الأرثوذكس بدمياط',
  'seat': 'Damietta',
  'rank': 'Church',
  'kind': 'parish',
  'address': ['Greek Orthodox Church Street', 'Damietta, Damietta Governorate, Egypt'],
  'sources': ['https://www.patriarchateofalexandria.com/episkepsi-kai-theia-leitoyrgia-ypo-toy-patriarchoy-alexandreias-stin-damietti/?print=print',
              'https://web.aldawlanews.com/1324200',
              'https://lighthousedirectory.org/damietta-egy/index.html'],
  'checked': '2026-12-16'},
 {'id': 'eg-ax-mansoura-saint-nicholas',
  'parent': 'ax-pelusium',
  'country': 'EG',
  'name': 'Church of Saint Nicholas in Mansoura',
  'local': 'كنيسة القديس نيقولاوس العجائبي للروم الأرثوذكس بالمنصورة',
  'seat': 'Mansoura',
  'rank': 'Church',
  'kind': 'parish',
  'address': ['Mansoura, Dakahlia Governorate, Egypt'],
  'sources': ['https://www.copts-united.com/Article.php?A=886769&I=6487',
              'https://www.elwatannews.com/news/details/7035475',
              'https://www.stnicholascenter.org/gazetteer/mansoura'],
  'checked': '2026-12-16'}])


SINAI_ROWS.extend([{'id': 'eg-sinai-saint-catherine-monastery',
  'parent': 'sinai',
  'country': 'EG',
  'name': 'Holy Monastery of Saint Catherine at Mount Sinai',
  'local': 'Ιερά Μονή Αγίας Αικατερίνης Θεοβαδίστου Όρους Σινά',
  'kind': 'monastery',
  'rank': 'Monastery',
  'seat': 'Mount Sinai',
  'address': ["Saint Catherine's Monastery, at the foot of Mount Sinai",
              'Saint Catherine, South Sinai Governorate, Egypt'],
  'sources': ['https://www.sinaimonastery.com/st-catherine/index.php/en/description/the-monastery',
              'https://en.jerusalem-patriarchate.info/announcements/statement-regarding-the-enthronement-of-his-eminence-archbishop-symeon-of-sinai-pharan-and-raitho/',
              'https://egymonuments.gov.eg/archaeological-sites/saint-catherine-s-monastery/'],
  'checked': '2026-12-16',
  'site': 'https://www.sinaimonastery.com/index.php/en/',
  'phones': ['+20693470349', '+20693470345', '+20693470346'],
  'contact_sources': ['https://www.sinaimonastery.com/st-catherine/index.php/en/the-pilgrimage/contact-the-monastery',
                      'https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=188'],
  'contact_checked': '2026-12-16',
  'emails': ['secretariat@sinaimonastery.com']},
 {'id': 'eg-sinai-transfiguration-basilica',
  'parent': 'eg-sinai-saint-catherine-monastery',
  'country': 'EG',
  'name': "Basilica of the Transfiguration at Saint Catherine's Monastery",
  'local': 'Καθολικό της Μεταμορφώσεως του Σωτήρος της Μονής Σινά',
  'kind': 'parish',
  'rank': 'Basilica',
  'seat': 'Mount Sinai',
  'address': ["Saint Catherine's Monastery, at the foot of Mount Sinai",
              'Saint Catherine, South Sinai Governorate, Egypt'],
  'sources': ['https://www.sinaimonastery.com/st-catherine/index.php/en/description/the-monastery',
              'https://www.orthodoxtimes.gr/episkepsi-tou-mitropoliti-veroias-sto-patriarcheio-alexandreias-kai-to-sina/',
              'https://english.ahram.org.eg/NewsContent/1/1238/585509/Egypt/Tourism/International-pilgrims-travel-to-Egypt%E2%80%99s-South-Sin.aspx'],
  'checked': '2026-12-16'},
 {'id': 'eg-sinai-burning-bush-chapel',
  'parent': 'eg-sinai-saint-catherine-monastery',
  'country': 'EG',
  'name': "Chapel of the Burning Bush at Saint Catherine's Monastery",
  'local': 'Παρεκκλήσιο της Αγίας Βάτου της Μονής Σινά',
  'kind': 'parish',
  'rank': 'Chapel',
  'seat': 'Mount Sinai',
  'address': ["Saint Catherine's Monastery, at the foot of Mount Sinai",
              'Saint Catherine, South Sinai Governorate, Egypt'],
  'sources': ['https://www.sinaimonastery.com/index.php/en/description/the-monastery/holy-bush',
              'https://www.sinaimonastery.com/st-catherine/index.php/en/description/the-monastery',
              'https://english.ahram.org.eg/NewsContent/1/1238/585509/Egypt/Tourism/International-pilgrims-travel-to-Egypt%E2%80%99s-South-Sin.aspx'],
  'checked': '2026-12-16'},
 {'id': 'eg-sinai-holy-summit-trinity-chapel',
  'parent': 'eg-sinai-saint-catherine-monastery',
  'country': 'EG',
  'name': 'Chapel of the Holy Trinity on the Summit of Mount Sinai',
  'local': 'Παρεκκλήσιο της Αγίας Τριάδος στην Αγία Κορυφή του Σινά',
  'kind': 'parish',
  'rank': 'Chapel',
  'seat': 'Mount Sinai',
  'address': ['Holy Summit of Mount Sinai (Jebel Musa)',
              'Saint Catherine, South Sinai Governorate, Egypt'],
  'sources': ['https://www.sinaimonastery.com/st-catherine/index.php/en/description/mount-horeb/holy-summit',
              'https://www.orthodoxtimes.gr/episkepsi-tou-mitropoliti-veroias-sto-patriarcheio-alexandreias-kai-to-sina/',
              'https://www.hcg.gr/el/epikairothta/episkepsh-sto-oros-sina/'],
  'checked': '2026-12-16'}])

ERMOUPOLIS_ROWS = [{'id': 'eg-ax-tanta-presentation',
  'parent': 'ax-ermoupolis',
  'country': 'EG',
  'name': 'Church of the Presentation of the Lord in Tanta',
  'local': 'كنيسة دخول السيد إلى الهيكل للروم الأرثوذكس بطنطا',
  'rank': 'Church',
  'kind': 'parish',
  'seat': 'Tanta',
  'address': ['Tanta, Gharbia Governorate, Egypt'],
  'sources': ['https://www.patriarchateofalexandria.com/me-lamprotita-ta-thyranoixia-toy-i-n-tis-ypapantis-stin-tanta/',
              'https://www.albawabhnews.com/5380623',
              'https://www.patriarchateofalexandria.com/archdioceses/iera-mitropoli-ermoypoleos/'],
  'checked': '2026-12-16'},
 {'id': 'eg-ax-tanta-saint-george',
  'parent': 'ax-ermoupolis',
  'country': 'EG',
  'name': 'Church of Saint George in Tanta',
  'local': 'كنيسة القديس جاورجيوس للروم الأرثوذكس بطنطا',
  'rank': 'Church',
  'kind': 'parish',
  'seat': 'Tanta',
  'address': ['Tanta, Gharbia Governorate, Egypt'],
  'sources': ['https://www.albawabhnews.com/5183454',
              'https://www.dostor.org/5589812',
              'https://www.dostor.org/4987376'],
  'checked': '2026-12-16'},
 {'id': 'eg-ax-tanta-saint-nicholas-cemetery',
  'parent': 'ax-ermoupolis',
  'country': 'EG',
  'name': 'Church of Saint Nicholas in the Arabic Orthodox Cemetery in Tanta',
  'local': 'كنيسة القديس نيقولاوس بمقبرة الروم الأرثوذكس بطنطا',
  'rank': 'Church',
  'kind': 'parish',
  'seat': 'Tanta',
  'address': ['Arabic Orthodox Community Cemetery', 'Tanta, Gharbia Governorate, Egypt'],
  'sources': ['https://josephzeitoun.com/%D9%86%D8%A8%D8%B0%D8%A9-%D8%B9%D9%86-%D8%A5%D8%A8%D8%B1%D8%B4%D9%8A%D8%A9-%D8%A5%D8%B1%D9%85%D9%88%D8%A8%D9%88%D9%84%D9%8A%D8%B3-%D9%88%D8%AA%D9%88%D8%A7%D8%A8%D8%B9%D9%87%D8%A7-%D8%A8%D8%B7/',
              'https://www.wataninet.com/2021/11/%D8%A7%D9%84%D9%85%D8%B7%D8%B1%D8%A7%D9%86-%D9%86%D9%82%D9%88%D9%84%D8%A7-%D9%8A%D8%AA%D8%B1%D8%A3%D8%B3-%D9%82%D8%AF%D8%A7%D8%B3-%D8%B9%D9%8A%D8%AF-%D8%A7%D9%84%D9%82%D8%AF%D9%8A%D8%B3-%D9%86%D9%8A/',
              'https://www.patriarchateofalexandria.com/archdioceses/iera-mitropoli-ermoypoleos/'],
  'checked': '2026-12-16'}]

LEONTOPOLIS_REVIEW_ADDITIONS = [{'id': 'eg-ax-suez-catherine',
  'parent': 'ax-leontopolis',
  'country': 'EG',
  'name': 'Church of Saint Catherine in Suez',
  'local': 'كنيسة القديسة كاترينا للروم الأرثوذكس بالسويس',
  'rank': 'Church',
  'kind': 'parish',
  'seat': 'Suez',
  'address': ['Saad Zaghloul Street, Suez District', 'Suez, Suez Governorate, Egypt'],
  'sources': ['https://www.patriarchateofalexandria.com/thyranoixia-toy-i-n-agias-aikaterinis-soyez-apo-ton-patriarchi-alexandreias/?lang=en',
              'https://www.almasryalyoum.com/news/details/2751297',
              'https://www.patriarchateofalexandria.com/archdioceses/iera-mitropoli-leontopoleos/'],
  'checked': '2026-12-16'}]

ROWS = {
    "alexandria": AX_ROWS,
    "ax-pelusium": PELUSIUM_ROWS,
    "ax-ermoupolis": ERMOUPOLIS_ROWS,
    "ax-leontopolis": [{'id': 'eg-ax-ismailia-saint-menas',
  'parent': 'ax-leontopolis',
  'country': 'EG',
  'name': 'Cathedral of Saint Menas in Ismailia',
  'local': 'كنيسة القديس مار مينا للروم الأرثوذكس بالإسماعيلية',
  'seat': 'Ismailia',
  'rank': 'Cathedral',
  'kind': 'parish',
  'address': ['Ismailia, Ismailia Governorate, Egypt'],
  'sources': ['https://www.patriarchateofalexandria.com/archdioceses/iera-mitropoli-leontopoleos/',
              'https://www.patriarchateofalexandria.com/enthronisi-toy-sev-mitropolitoy-leontopoleos-k-gavriil-apo-tin-athm/',
              'https://www.almasryalyoum.com/news/details/3027761'],
  'checked': '2026-12-16'}] + LEONTOPOLIS_REVIEW_ADDITIONS,
    "sinai": SINAI_ROWS,
    "ru-north-africa": RUSSIAN_ROWS,
}
PUBLISHED_CONTACTS = {'eg-ax-alexandria-savvas-monastery': {'address': ['Fouad Street',
                                                   'Alexandria, Alexandria Governorate, Egypt'],
                                       'phones': ['+2034861744'],
                                       'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                       'contact_checked': '2026-12-16'},
 'eg-ax-alexandria-savvas-patriarchal-church': {'address': ['Fouad Street',
                                                            'Alexandria, Alexandria Governorate, '
                                                            'Egypt'],
                                                'phones': ['+2034868595', '+201095931648'],
                                                'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                                'contact_checked': '2026-12-16'},
 'eg-ax-alexandria-annunciation': {'phones': ['+201104038739'],
                                   'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                   'contact_checked': '2026-12-16'},
 'eg-ax-alexandria-nicholas-womens-monastery': {'phones': ['+201276718372', '+201552002431'],
                                                'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                                'contact_checked': '2026-12-16'},
 'eg-ax-alexandria-dormition-arabic-community': {'phones': ['+201228137117'],
                                                 'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                                 'contact_checked': '2026-12-16'},
 'eg-ax-alexandria-archangels': {'phones': ['+201500667380'],
                                 'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                 'contact_checked': '2026-12-16'},
 'eg-ax-sidi-bishr-paraskevi': {'phones': ['+201276718372'],
                                'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                'contact_checked': '2026-12-16'},
 'eg-ax-alexandria-anthony-arabic-community': {'phones': ['+201276718372'],
                                               'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                               'contact_checked': '2026-12-16'},
 'eg-ax-aboukir-unmercenaries': {'phones': ['+201276718372', '+201552002431'],
                                 'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                 'contact_checked': '2026-12-16'},
 'eg-ax-alexandria-george-retirement-home': {'phones': ['+201276718372'],
                                             'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                             'contact_checked': '2026-12-16'},
 'eg-ax-alexandria-catherine-consulate': {'phones': ['+201276718372'],
                                          'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                          'contact_checked': '2026-12-16'},
 'eg-ax-alexandria-john-forerunner-hospital': {'phones': ['+201276718372'],
                                               'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                               'contact_checked': '2026-12-16'},
 'eg-ax-alexandria-dormition-greek-cemetery': {'phones': ['+201276718372'],
                                               'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                               'contact_checked': '2026-12-16'},
 'eg-ax-alexandria-joseph-arimathea-cemetery': {'phones': ['+201228137117'],
                                                'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                                'contact_checked': '2026-12-16'},
 'eg-ax-cairo-nicholas-monastery': {'address': ['7 Al-Azhar Street, Hamzawi al-Kabir',
                                                'Cairo, Cairo Governorate, Egypt'],
                                    'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                'https://www.patriarchateofalexandria.com/the-feast-of-st-nicholas-in-hamzawi/?lang=en'],
                                    'phones': ['+20225103516'],
                                    'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                    'contact_checked': '2026-12-16'},
 'eg-ax-cairo-nicholas-patriarchal-church': {'address': ['7 Al-Azhar Street, Hamzawi al-Kabir',
                                                         'Cairo, Cairo Governorate, Egypt'],
                                             'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                         'https://www.patriarchateofalexandria.com/the-feast-of-st-nicholas-in-hamzawi/?lang=en'],
                                             'phones': ['+20225103516'],
                                             'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                             'contact_checked': '2026-12-16'},
 'eg-ax-cairo-constantine-helen': {'address': ['Al-Galaa Street, Downtown Cairo',
                                               'Cairo, Cairo Governorate, Egypt'],
                                   'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                               'https://www.patriarchateofalexandria.com/historic-consecration-of-the-holy-church-of-ss-constantine-and-helen-in-the-heart-of-cairo/?lang=en',
                                               'https://www.dostor.org/2820548'],
                                   'phones': ['+20225933372'],
                                   'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                   'contact_checked': '2026-12-16'},
 'eg-ax-cairo-michael-gabriel': {'phones': ['+20225904418', '+20225904263'],
                                 'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                 'contact_checked': '2026-12-16'},
 'eg-ax-cairo-unmercenaries': {'phones': ['+20225763255'],
                               'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                               'contact_checked': '2026-12-16'},
 'eg-ax-heliopolis-flight-egypt-cathedral': {'phones': ['+20222404515'],
                                             'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                             'contact_checked': '2026-12-16'},
 'eg-ax-cairo-nicholas-arabic-retirement-home': {'phones': ['+20222433365'],
                                                 'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                                 'contact_checked': '2026-12-16'},
 'eg-ax-old-cairo-george-monastery': {'address': ['Mar Girgis, Old Cairo',
                                                  'Cairo, Cairo Governorate, Egypt'],
                                      'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                  'https://www.patriarchateofalexandria.com/the-patriarchate/patriarchiki-moni-agioy-georgioy/?lang=en'],
                                      'phones': ['+20223631340'],
                                      'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                      'contact_checked': '2026-12-16'},
 'eg-sinai-cairo-catherine-chapel': {'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                 'https://www.sinaimonastery.com/st-catherine/index.php/en/description/shrines-dependencies/cairo-dependency'],
                                     'phones': ['+20224828513'],
                                     'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                     'contact_checked': '2026-12-16'}}
for _branch in ROWS.values():
    for _row in _branch:
        _row.update(PUBLISHED_CONTACTS.get(_row["id"], {}))

ROWS["alexandria"].extend([{'id': 'eg-ax-old-cairo-fanourios-catacomb-chapel',
  'parent': 'eg-ax-old-cairo-george-monastery',
  'name': 'Catacomb Chapel of Saint Fanourios at Saint George Monastery',
  'local': 'Ιερό Παρεκκλήσιο του Αγίου Φανουρίου',
  'seat': 'Old Cairo',
  'kind': 'parish',
  'rank': 'Chapel',
  'country': 'EG',
  'address': ['Mar Girgis, Old Cairo', 'Cairo, Cairo Governorate, Egypt'],
  'sources': ['https://www.patriarchateofalexandria.com/page/26/?m=&print=print-search',
              'https://www.ekklisiaonline.gr/nea/eorti-tou-agiou-fanouriou-sto-parekklisi-tis-ieras-monis-agiou-georgiou-paleou-kairou/',
              'https://www.ekklisiaonline.gr/nea/filoxenia-aravorthodoxon-neon-tou-patriarchiou-ierosolymon-sto-kairo-foto/'],
  'checked': '2026-12-16'},
 {'id': 'eg-ax-old-cairo-catherine-cemetery-chapel',
  'parent': 'eg-ax-old-cairo-george-monastery',
  'name': 'Cemetery Chapel of Saint Catherine at Saint George Monastery',
  'local': 'Κοιμητηριακό Παρεκκλήσιο της Αγίας Αικατερίνης',
  'seat': 'Old Cairo',
  'kind': 'parish',
  'rank': 'Chapel',
  'country': 'EG',
  'address': ['Greek Orthodox Cemetery of the Monastery of Saint George, Mar Girgis',
              'Old Cairo, Cairo Governorate, Egypt'],
  'sources': ['https://www.patriarchateofalexandria.com/thyranoixia-parekklisioy-toy-i-n-ag-aikaterinis-apo-ton-patriarchi-alexandreias/',
              'https://ekkairo.org/2020/04/24/im-agiou-georgiou-thiranoixia-apo-ton-patriarxi-theodoro-ston-nao-tis-agias-aikaterinis-kai-ta-apokaliptiria-tis-protomis-tou-igoumenou-agathagelou-video-photos/',
              'https://www.patriarchateofalexandria.com/dioikitikes-anakatataxeis-stin-edra-toy-presvygenoys-patriarcheioy-alexandreias/?print=print'],
  'checked': '2026-12-16'}])

SINAI_OVERSEAS_ROWS = [{'id': 'gr-sinai-athens-saint-catherine-metochion',
  'parent': 'sinai',
  'country': 'GR',
  'name': 'Sinai Metochion of Saint Catherine in Athens',
  'local': 'Σιναϊτικό Μετόχιο Αγίας Αικατερίνης Αθηνών',
  'kind': 'monastery',
  'rank': 'Metochion',
  'seat': 'Athens',
  'address': ['26 Dorileou Street', 'Athens 115 21, Attica, Greece'],
  'sources': ['https://en.jerusalem-patriarchate.info/administrative-structure/holy-monastery-of-the-god-trodden-mount-sinai/',
              'https://www.romfea.gr/diafora/73284-i-eorti-tis-agias-aikaterinis-sto-sinaitiko-metoxi-ton-athinon-foto'],
  'checked': '2026-12-16',
  'phones': ['+302106444766', '+302106461401'],
  'contact_sources': ['https://en.jerusalem-patriarchate.info/administrative-structure/holy-monastery-of-the-god-trodden-mount-sinai/',
                      'https://www.sinaimonastery.com/st-catherine/index.php/en/the-pilgrimage/contact-the-monastery'],
  'contact_checked': '2026-12-16'},
 {'id': 'gr-sinai-ioannina-saint-catherine-metochion',
  'parent': 'sinai',
  'country': 'GR',
  'name': 'Sinai Metochion of Saint Catherine in Ioannina',
  'local': 'Σιναϊτικό Μετόχιο Αγίας Αικατερίνης Ιωαννίνων',
  'kind': 'monastery',
  'rank': 'Metochion',
  'seat': 'Ioannina',
  'address': ['Valaoritou Street at Archimandreiou Street', 'Ioannina, Epirus, Greece'],
  'sources': ['https://imioanninon.gr/epikairotita/%CE%BF-%CE%BC%CE%B5%CE%B3%CE%B1%CF%83-%CE%B5%CF%83%CF%80%CE%B5%CF%81%CE%B9%CE%BD%CE%BF%CF%83-%CF%84%CE%B7%CF%83-%CE%B1%CE%B3%CE%B9%CE%B1%CF%83-%CE%B1%CE%B9%CE%BA%CE%B1%CF%84%CE%B5%CF%81%CE%B9%CE%BD/',
              'https://epirusonline.gr/eidiseis/ipeiros/koryfothikan-oi-ekdiloseis-sto-sina-tiko-metochi-tis-ag-aikaterinis/',
              'https://proseuxi.gr/lampra-eortase-sinaitiko-metoxi-agias-aikaterinis-ioannina/'],
  'checked': '2026-12-16'},
 {'id': 'gr-sinai-emporio-saint-catherine-metochion',
  'parent': 'sinai',
  'country': 'GR',
  'name': 'Sinai Metochion of Saint Catherine in Emporio, Santorini',
  'local': 'Σιναϊτικό Μετόχιο Αγίας Αικατερίνης Εμπορείου Θήρας',
  'kind': 'monastery',
  'rank': 'Metochion',
  'seat': 'Emporio',
  'address': ['Emporio, Santorini, South Aegean, Greece'],
  'sources': ['https://www.imsyrou.gr/index.php/el/eidiseis-ieras-mitropoleos/eidiseis/arxeio-eidiseon-2021/ston-iero-nao-tis-agias-aikaterinis-metoxio-tis-omonymou-ieras-monis-sina-sto-emporeio-tis-thiras-ierourgise-o-sevasmiotatos-k-dorotheos-v',
              'https://www.ekklisiaonline.gr/nea/i-eorti-tis-agias-aikaterinis-sti-santorini/',
              'https://emporiosantorini.com/castles/agia-aikaterini/'],
  'checked': '2026-12-16'},
 {'id': 'gr-sinai-heraklion-saint-matthew-metochion',
  'parent': 'sinai',
  'country': 'GR',
  'name': 'Sinai Metochion of Saint Matthew in Heraklion',
  'local': 'Σιναϊτικό Μετόχιο Αγίου Ματθαίου Ηρακλείου',
  'kind': 'monastery',
  'rank': 'Metochion',
  'seat': 'Heraklion',
  'address': ['Taxiarchou Markopoulou Street', 'Heraklion 712 01, Crete, Greece'],
  'sources': ['https://www.cretalive.gr/kriti/agios-matthaios-panigyrizei-o-istorikos-naos-sto-irakleio',
              'https://mapcarta.com/W584130404',
              'https://www.parakritika.gr/30/05/2025/para-kritika/vinteo-poia-metochia-stin-kriti-anikoyn-stin-i-m-agias-aikaterinis-toy-sina/'],
  'checked': '2026-12-16'},
 {'id': 'gr-sinai-perivolia-holy-trinity-metochion',
  'parent': 'sinai',
  'country': 'GR',
  'name': 'Sinai Metochion of the Holy Trinity of the Gardens in Perivolia, Chania',
  'local': 'Σιναϊτικό Μετόχιο Αγίας Τριάδος των Κήπων Περιβολίων Χανίων',
  'kind': 'monastery',
  'rank': 'Metochion',
  'seat': 'Perivolia',
  'address': ['Between Perivolia and Mournies', 'Chania, Crete, Greece'],
  'sources': ['https://imka.gr/d-mones-metochia/',
              'https://www.ekklisiaonline.gr/nea/i-eorti-tou-agiou-pnevmatos-sto-sinaitiko-metochi-sta-chania/',
              'https://www.parakritika.gr/30/05/2025/para-kritika/vinteo-poia-metochia-stin-kriti-anikoyn-stin-i-m-agias-aikaterinis-toy-sina/'],
  'checked': '2026-12-16'}]
ROWS["sinai"].extend(SINAI_OVERSEAS_ROWS)

ROWS["ru-north-africa"].insert(0, {'id': 'eg-ru-egypt-deanery',
 'parent': 'ru-north-africa',
 'country': 'EG',
 'kind': 'diocese',
 'rank': 'Deanery',
 'name': 'Egyptian Deanery of the Diocese of North Africa',
 'local': 'Египетское благочиние Северо-Африканской епархии',
 'sources': ['https://exarchate-africa.ru/pressa-o-nas/egipet-kak-portal-v-afriku/',
             'https://exarchate-africa.ru/dioceses_cat/severo-afrikanskaya-eparhiya/',
             'https://t.me/Egypt_blago'],
 'checked': '2026-12-16'})

ROWS["ax-ermoupolis"].extend([{'id': 'eg-ax-tanta-greek-cemetery-dormition',
  'parent': 'ax-ermoupolis',
  'country': 'EG',
  'kind': 'parish',
  'rank': 'Church',
  'name': 'Church of the Dormition of the Theotokos in the Greek Cemetery in Tanta',
  'local': 'كنيسة رقاد العذراء مريم في مقبرة اليونانيين بطنطا',
  'seat': 'Tanta',
  'address': ['Greek Community Cemetery', 'Tanta, Gharbia Governorate, Egypt'],
  'sources': ['https://josephzeitoun.com/%D9%86%D8%A8%D8%B0%D8%A9-%D8%B9%D9%86-%D8%A5%D8%A8%D8%B1%D8%B4%D9%8A%D8%A9-%D8%A5%D8%B1%D9%85%D9%88%D8%A8%D9%88%D9%84%D9%8A%D8%B3-%D9%88%D8%AA%D9%88%D8%A7%D8%A8%D8%B9%D9%87%D8%A7-%D8%A8%D8%B7/',
              'https://ekkairo.org/2019/04/09/stelios-chalkias-ergazomaste-adialeipta-gia-ti-diatitirisi-ton-akiniton-tis-ekk/',
              'https://www.patriarchateofalexandria.com/archdioceses/iera-mitropoli-ermoypoleos/'],
  'checked': '2026-12-16'},
 {'id': 'eg-ax-kafr-el-zayat-george',
  'parent': 'ax-ermoupolis',
  'country': 'EG',
  'kind': 'parish',
  'rank': 'Church',
  'name': 'Church of Saint George in Kafr El Zayat',
  'local': 'كنيسة القديس جيورجيوس في كفر الزيات',
  'seat': 'Kafr El Zayat',
  'sources': ['https://josephzeitoun.com/%D9%86%D8%A8%D8%B0%D8%A9-%D8%B9%D9%86-%D8%A5%D8%A8%D8%B1%D8%B4%D9%8A%D8%A9-%D8%A5%D8%B1%D9%85%D9%88%D8%A8%D9%88%D9%84%D9%8A%D8%B3-%D9%88%D8%AA%D9%88%D8%A7%D8%A8%D8%B9%D9%87%D8%A7-%D8%A8%D8%B7/',
              'https://www.patriarchateofalexandria.com/archdioceses/iera-mitropoli-ermoypoleos/',
              'https://mc.dlib.nyu.edu/files/books/aub_aco003764/aub_aco003764_hi.pdf#page=71'],
  'checked': '2026-12-16'}])

VENUE_REVIEW = {'eg-sinai-cairo-dependency': {'address': ['18 Midan El-Daher',
                                           'Cairo 11271, Cairo Governorate, Egypt'],
                               'sources': ['https://www.sinaimonastery.com/st-catherine/index.php/en/description/shrines-dependencies/cairo-dependency',
                                           'https://ar.jerusalem-patriarchate.info/wp-content/uploads/2026/02/arabic_2026.pdf#page=188']},
 'eg-sinai-cairo-catherine-chapel': {'address': ['18 Midan El-Daher',
                                                 'Cairo 11271, Cairo Governorate, Egypt'],
                                     'sources': ['https://www.sinaimonastery.com/st-catherine/index.php/en/description/shrines-dependencies/cairo-dependency',
                                                 'https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                 'https://ekkairo.org/2026/11/25/%CF%83%CF%84%CE%BF-%CF%83%CE%B9%CE%BD%CE%B1%CF%8A%CE%BA%CF%8C-%CE%BC%CE%B5%CF%84%CF%8C%CF%87%CE%B9-%CF%83%CF%84%CE%BF-%CE%BD%CF%84%CE%AC%CF%87%CE%B5%CF%81-%CE%B5%CE%BF%CF%81%CF%84%CE%AC%CF%83%CE%B8/'],
                                     'phones': ['+20224828513'],
                                     'contact_sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                     'contact_checked': '2026-12-16',
                                     'checked': '2026-12-16'},
 'eg-ax-alexandria-anthony-arabic-community': {'address': ['Aristofan Street off Alexander the '
                                                           'Great Street, El Shatby',
                                                           'Alexandria, Alexandria Governorate, '
                                                           'Egypt'],
                                               'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                           'https://www.elwatannews.com/data/iframe/pdf/10869853421582835571.pdf#page=13',
                                                           'https://orthodoxtimes.com/patriarch-of-alexandria-presides-over-divine-liturgy-at-the-feast-of-saint-anthony-the-great/'],
                                               'checked': '2026-12-16'},
 'eg-ax-heliopolis-entry-theotokos-orphanage': {'address': ['22A Othman Ibn Affan Street, '
                                                            'Spetseropouleion Mansion, Heliopolis',
                                                            'Cairo, Cairo Governorate, Egypt'],
                                                'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                            'https://ekkairo.org/2023/05/17/ekloges_cairo_2023/',
                                                            'https://ekkairo.org/wp-content/uploads/2024/12/1202.pdf#page=1'],
                                                'checked': '2026-12-16'},
 'eg-ru-cairo-sergius': {'emails': ['egyptblago@exarchate-africa.ru'],
                         'contact_sources': ['https://exarchate-africa.ru/dioceses/prihod-v-kaire/'],
                         'contact_checked': '2026-12-16',
                         'address': ['35B Mohammed Mazhar Pasha Street, Zamalek',
                                     'Cairo, Cairo Governorate, Egypt'],
                         'sources': ['https://t.me/Egypt_blago',
                                     'https://t.me/Egypt_blago/4035',
                                     'https://exarchate-africa.ru/dioceses/prihod-v-kaire/'],
                         'checked': '2026-12-16',
                         'parent': 'eg-ru-egypt-deanery'},
 'eg-ru-giza-parish': {'emails': ['egyptblago@exarchate-africa.ru'],
                       'contact_sources': ['https://exarchate-africa.ru/dioceses/hram-sv-vmch-miny/'],
                       'contact_checked': '2026-12-16',
                       'address': ['Saint Menas Church, Hadayek al-Ahram (Pyramid Gardens)',
                                   'Giza, Giza Governorate, Egypt'],
                       'sources': ['https://exarchate-africa.ru/dioceses/hram-sv-vmch-miny/',
                                   'https://mospat.ru/ru/news/91328/',
                                   'https://www.copticfinder.com/c/5376409?lang=ar'],
                       'checked': '2026-12-16'},
 'eg-ru-hurghada-myrrhbearers': {'emails': ['pravhurgada@exarchate-africa.ru'],
                                 'contact_sources': ['https://exarchate-africa.ru/dioceses/prihod-v-hurgade/'],
                                 'contact_checked': '2026-12-16',
                                 'address': ['Saint Menas (Mar Mina) Church Complex, Al-Hijaz Road',
                                             'Hurghada 2, Red Sea Governorate, Egypt'],
                                 'sources': ['https://t.me/Egypt_blago/4071',
                                             'https://t.me/Egypt_blago/3956',
                                             'https://exarchate-africa.ru/dioceses/prihod-v-hurgade/'],
                                 'checked': '2026-12-16',
                                 'parent': 'eg-ru-egypt-deanery'},
 'eg-ru-madina-seraphim': {'emails': ['egyptblago@exarchate-africa.ru'],
                           'contact_sources': ['https://exarchate-africa.ru/dioceses_cat/egipet/'],
                           'contact_checked': '2026-12-16'},
 'eg-ax-cairo-michael-gabriel': {'address': ['32 El Daher Street, El Waili',
                                             'Cairo, Cairo Governorate, Egypt'],
                                 'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                             'https://www.cairo24.com/Upload/libfiles/96/5/840.pdf#page=15',
                                             'https://gate.ahram.org.eg/daily/NewsPrint/752453.aspx'],
                                 'checked': '2026-12-16'},
 'eg-ax-cairo-constantine-helen': {'address': ['2 Al-Galaa Street, Bulaq Abu al-Ila',
                                               'Cairo, Cairo Governorate, Egypt'],
                                   'sources': ['https://www.patriarchateofalexandria.com/episkepsi-toy-patriarchi-alexandreias-ston-i-n-konstantinoy-kai-elenis-kairoy/?print=print',
                                               'https://www.almasdar.com/Upload/libfiles/41/0/888.jpg',
                                               'https://ekkairo.org/2026/11/20/%CE%BA%CE%BB%CE%B5%CE%AF%CE%BD%CE%B5%CE%B9-%CE%B3%CE%B9%CE%B1-%CE%AD%CE%BD%CE%B1%CE%BD-%CF%87%CF%81%CF%8C%CE%BD%CE%BF-%CE%BB%CF%8C%CE%B3%CF%89-%CE%B1%CE%BD%CE%B1%CE%BA%CE%B1%CE%AF%CE%BD%CE%B9%CF%83/'],
                                   'services': ['Temporarily closed for restoration. Services are '
                                                'held at Saint Nicholas Church in Hamzaoui.'],
                                   'checked': '2026-12-16',
                                   'name': 'Church of Saints Constantine and Helen in Cairo',
                                   'local': 'Ιερός Ναός των Αγίων Κωνσταντίνου και Ελένης',
                                   'parent': 'ax-memphis'},
 'eg-ax-cairo-nicholas-patriarchal-church': {'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                         'https://www.patriarchateofalexandria.com/the-feast-of-st-nicholas-in-hamzawi/?lang=en',
                                                         'https://ekkairo.org/2026/11/20/%CE%BA%CE%BB%CE%B5%CE%AF%CE%BD%CE%B5%CE%B9-%CE%B3%CE%B9%CE%B1-%CE%AD%CE%BD%CE%B1%CE%BD-%CF%87%CF%81%CF%8C%CE%BD%CE%BF-%CE%BB%CF%8C%CE%B3%CF%89-%CE%B1%CE%BD%CE%B1%CE%BA%CE%B1%CE%AF%CE%BD%CE%B9%CF%83/'],
                                             'checked': '2026-12-16'},
 'eg-sinai-saint-catherine-monastery': {'sources': ['https://www.sinaimonastery.com/st-catherine/index.php/en/description/the-monastery',
                                                    'https://www.sinaimonastery.com/st-catherine/index.php/en/the-pilgrimage/contact-the-monastery',
                                                    'https://ekkairo.org/2026/12/09/%CE%BF-%CF%80%CE%B1%CF%84%CF%81%CE%B9%CE%AC%CF%81%CF%87%CE%B7%CF%82-%CE%B9%CE%B5%CF%81%CE%BF%CF%83%CE%BF%CE%BB%CF%8D%CE%BC%CF%89%CE%BD-%CF%83%CF%84%CE%BF%CE%BD-%CE%B5%CE%BF%CF%81%CF%84%CE%B1%CF%83/'],
                                        'checked': '2026-12-16'},
 'eg-ax-zeitoun-demetrius': {'address': ['45 Al-Maseeri Street, Zeitoun',
                                         'Cairo, Cairo Governorate, Egypt'],
                             'sources': ['https://ekkairo.org/2023/10/27/%CE%B1%CF%81%CF%87%CE%B9%CE%B5%CF%81%CE%B1%CF%84%CE%B9%CE%BA%CF%8C%CF%82-%CF%80%CE%B1%CE%BD%CE%B7%CE%B3%CF%85%CF%81%CE%B9%CE%BA%CF%8C%CF%82-%CE%B5%CE%BF%CF%81%CF%84%CE%B1%CF%83%CE%BC%CF%8C%CF%82/',
                                         'https://ekkairo.org/2026/10/24/%CE%B8%CF%85%CF%81%CE%B1%CE%BD%CE%BF%CE%AF%CE%BE%CE%B9%CE%B1-%CF%84%CE%BF%CF%85-%CE%B9-%CE%BD-%CE%B1%CE%B3%CE%AF%CE%BF%CF%85-%CE%B4%CE%B7%CE%BC%CE%B7%CF%84%CF%81%CE%AF%CE%BF%CF%85-%CF%84%CE%BF%CF%85/',
                                         'https://book.ivran.ru/f/122koptskaya-cerkov.pdf#page=153'],
                             'checked': '2026-12-16',
                             'name': 'Church of Saint Demetrius in Zeitoun',
                             'local': 'Ιερός Ναός του Αγίου Δημητρίου',
                             'parent': 'ax-memphis'},
 'eg-ax-heliopolis-flight-egypt-cathedral': {'name': 'Cathedral of the Theotokos in Heliopolis, '
                                                     'the Flight into Egypt',
                                             'local': 'Ιερός Καθεδρικός Ναός Θεοτόκου εν '
                                                      'Ηλιουπόλει (Η φυγή εις Αίγυπτον)',
                                             'address': ['1 Shebin Street, Salah al-Din Square, '
                                                         'Heliopolis',
                                                         'Cairo, Cairo Governorate, Egypt'],
                                             'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                         'https://www.patriarchateofalexandria.com/page/8/?m=&print=pdf#page=6',
                                                         'https://www.patriarchateofalexandria.com/archdioceses/iera-mitropoli-memfidos/'],
                                             'parent': 'ax-memphis',
                                             'checked': '2026-12-16'},
 'eg-ax-helwan-spyridon': {'name': 'Patriarchal Church of Saint Spyridon in Helwan',
                           'local': 'Ιερός Πατριαρχικός Ναός του Αγίου Σπυρίδωνος',
                           'address': ['Sherif Street, Helwan', 'Cairo Governorate, Egypt'],
                           'sources': ['https://www.dostor.org/3093565',
                                       'https://www.albawabhnews.com/2639269',
                                       'https://ekkairo.org/2025/09/24/panagia_mirtidiotisa_hellouan/'],
                           'parent': 'ax-memphis',
                           'checked': '2026-12-16'},
 'eg-ax-aboukir-unmercenaries': {'kind': 'monastery',
                                 'rank': 'Skete',
                                 'name': 'Skete of the Holy Unmercenaries Cyrus and John in '
                                         'Aboukir',
                                 'local': 'Ιερά Σκήτη Αγίων Αναργύρων Κύρου και Ιωάννου Αμπουκύρ',
                                 'sources': ['https://www.patriarchateofalexandria.com/theodoros-patriarch-of-alexandria-the-miracle-of-the-holy-unmercenaries-in-abu-qir-aboukir-will-last-for-centuries/?lang=en',
                                             'https://www.patriarchateofalexandria.com/archdioceses/iera-episkopi-mpoyzoympoyras-kai-mpoyroynti/',
                                             'https://ekalexandria.org/el/2026/10/29/%CE%B9%CE%B5%CF%81%CE%B1-%CF%80%CE%B1%CE%BD%CE%B7%CE%B3%CF%85%CF%81%CE%B9%CF%83-%CF%84%CF%89%CE%BD-%CE%B1%CE%B3%CE%B9%CF%89%CE%BD-%CE%B1%CE%BD%CE%B1%CF%81%CE%B3%CF%85%CF%81%CF%89%CE%BD-%CF%83%CF%84/'],
                                 'checked': '2026-12-16'},
 'eg-ru-el-dabaa-all-egypt-saints': {'parent': 'eg-ru-egypt-deanery',
                                     'sources': ['https://exarchate-africa.ru/pressa-o-nas/egipet-kak-portal-v-afriku/',
                                                 'https://exarchate-africa.ru/novosti/episkop-luhoviczkij-evfimij-sovershil-pervuyu-liturgiyu-v-hrame-vseh-svyatyh-v-zemle-egipetskoj-prosiyavshih-v-g-el-dabaa-egipet/',
                                                 'https://exarchate-africa.ru/en/news/the-chairman-of-the-decr-attended-the-minor-consecration-of-a-church-at-the-construction-site-of-the-el-dabaa-nuclear-power-plant-in-egypt/'],
                                     'checked': '2026-12-16'},
 'eg-ax-alexandria-annunciation': {'name': 'Cathedral of the Annunciation of the Theotokos in '
                                           'Alexandria',
                                   'local': 'Καθεδρικός Ιερός Ναός Ευαγγελισμού της Θεοτόκου',
                                   'rank': 'Cathedral',
                                   'address': ['Al Atarin Mosque Street, Al Attarin',
                                               'Alexandria, Alexandria Governorate, Egypt'],
                                   'services': ['Temporarily closed for restoration. Reopening is '
                                                'planned for early 2027.'],
                                   'sources': ['https://ekalexandria.org/el/2026/10/19/%CE%B1%CF%80%CE%BF%CF%84%CE%B5%CE%BB%CE%B5%CF%83%CE%BC%CE%B1%CF%84%CE%B9%CE%BA%CE%AE-%CE%BA%CE%B9-%CE%B5%CF%80%CE%B9%CF%84%CF%85%CF%87%CE%AE%CF%82-%CE%B7-%CF%84%CE%B1%CE%BA%CF%84%CE%B9%CE%BA%CE%AE/',
                                               'https://www.patriarchateofalexandria.com/i-kyriaki-tis-orthodoxias-sto-patriarcheio-alexandreias/?lang=en',
                                               'https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=31.19522&lon=29.89597&zoom=18&addressdetails=1&accept-language=en'],
                                   'checked': '2026-12-16'},
 'eg-ax-alexandria-catherine-consulate': {'name': 'Chapel of Saint Catherine at the Benakeio '
                                                  'Complex in Alexandria',
                                          'local': 'Ιερό Παρεκκλήσιο Αγίας Αικατερίνης του '
                                                   'Ελληνικού Τετραγώνου',
                                          'rank': 'Chapel',
                                          'address': ['Benakeio Complex, 63 Alexander the Great '
                                                      'Street, Shatby',
                                                      'Alexandria, Alexandria Governorate, Egypt'],
                                          'sources': ['https://ekalexandria.org/el/2026/11/26/%CF%84%CE%B9%CE%BC%CE%AE%CE%B8%CE%B7%CE%BA%CE%B5-%CE%B7-%CE%B1%CE%B3%CE%AF%CE%B1-%CE%B1%CE%B9%CE%BA%CE%B1%CF%84%CE%B5%CF%81%CE%AF%CE%BD%CE%B7-%CF%83%CF%84%CE%BF-%CE%B5%CE%BB%CE%BB%CE%B7%CE%BD%CE%B9/',
                                                      'https://ekalexandria.org/el/2026/05/20/%CE%B1%CF%81%CF%87%CE%B9%CE%B5%CF%81%CE%B1%CF%84%CE%B9%CE%BA%CE%AE-%CE%B8%CE%B5%CE%AF%CE%B1-%CE%BB%CE%B5%CE%B9%CF%84%CE%BF%CF%85%CF%81%CE%B3%CE%AF%CE%B1-%CF%83%CF%84%CE%B7%CE%BD-%CE%B1%CE%B3%CE%AF/',
                                                      'https://www.mfa.gr/egypt/en/consulate-general-alexandria/'],
                                          'checked': '2026-12-16'},
 'eg-ax-alexandria-george-retirement-home': {'name': 'Chapel of Saint George at the Kaniskereio '
                                                     'Foundation in Alexandria',
                                             'local': 'Ιερό Παρεκκλήσιο Αγίου Γεωργίου του '
                                                      'Κανισκερείου Ιδρύματος',
                                             'rank': 'Chapel',
                                             'address': ['Kaniskereio Foundation, Abd Al Hamid '
                                                         'Ahmed Abou Hif Street, Shatby',
                                                         'Alexandria, Alexandria Governorate, '
                                                         'Egypt'],
                                             'sources': ['https://ekalexandria.org/el/%CE%BA%CE%BF%CE%B9%CE%BC%CE%B7%CF%84%CE%AE%CF%81%CE%B9%CE%B1/%CE%B5%CE%BA%CE%BA%CE%BB%CE%B7%CF%83%CE%AF%CE%B5%CF%82/%CE%AC%CE%B3%CE%B9%CE%BF%CF%82-%CE%B3%CE%B5%CF%8E%CF%81%CE%B3%CE%B9%CE%BF%CF%82-%CE%BA%CE%B1%CE%BD%CE%B9%CF%83%CE%BA%CE%AD%CF%81%CE%B5%CE%B9%CE%BF/',
                                                         'https://ekalexandria.org/el/2025/04/22/%CE%BF-%CE%B5%CF%83%CF%80%CE%B5%CF%81%CE%B9%CE%BD%CF%8C%CF%82-%CF%84%CE%BF%CF%85-%CE%B1%CE%B3-%CE%B3%CE%B5%CF%89%CF%81%CE%B3%CE%AF%CE%BF%CF%85-%CF%83%CF%84%CE%BF-%CE%BA%CE%B1%CE%BD%CE%B9%CF%83%CE%BA/',
                                                         'https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=31.208713&lon=29.914745&zoom=18&addressdetails=1&accept-language=en'],
                                             'checked': '2026-12-16'},
 'eg-ax-alexandria-archangels': {'address': ['Greek school compound, Ibrahimiya',
                                             'Alexandria, Alexandria Governorate, Egypt'],
                                 'services': ['Divine Liturgy on Sundays and major feasts.'],
                                 'sources': ['https://ekalexandria.org/el/%CE%BA%CE%BF%CE%B9%CE%BC%CE%B7%CF%84%CE%AE%CF%81%CE%B9%CE%B1/%CE%B5%CE%BA%CE%BA%CE%BB%CE%B7%CF%83%CE%AF%CE%B5%CF%82/%CF%80%CE%B1%CE%BC%CE%BC%CE%B5%CE%B3%CE%AF%CF%83%CF%84%CF%89%CE%BD-%CF%84%CE%B1%CE%BE%CE%B9%CE%B1%CF%81%CF%87%CF%8E%CE%BD-%CE%B9%CE%BC%CF%80%CF%81%CE%B1%CE%B7%CE%BC%CE%AF%CE%B1/',
                                             'https://ekalexandria.org/el/2026/11/09/%CE%B7-%CE%B5%CE%BF%CF%81%CF%84%CE%AE-%CF%84%CE%B7%CF%82-%CF%83%CF%85%CE%BD%CE%AC%CE%BE%CE%B5%CF%89%CF%82-%CF%84%CF%89%CE%BD-%CF%80%CE%B1%CE%BC%CE%BC%CE%AD%CE%B3%CE%B9%CF%83%CF%84%CF%89%CE%BD-%CF%84/'],
                                 'checked': '2026-12-16'},
 'eg-ax-alexandria-dormition-greek-cemetery': {'address': ['Greek Community Cemetery, Shatby',
                                                           'Alexandria, Alexandria Governorate, '
                                                           'Egypt'],
                                               'sources': ['https://ekalexandria.org/el/%CE%BA%CE%BF%CE%B9%CE%BC%CE%B7%CF%84%CE%AE%CF%81%CE%B9%CE%B1/%CE%B5%CE%BA%CE%BA%CE%BB%CE%B7%CF%83%CE%AF%CE%B5%CF%82/%CE%BA%CE%BF%CE%B9%CE%BC%CE%AE%CF%83%CE%B5%CF%89%CF%82-%CF%84%CE%B7%CF%82-%CE%B8%CE%B5%CE%BF%CF%84%CF%8C%CE%BA%CE%BF%CF%85-%CE%BA%CE%BF%CE%B9%CE%BC%CE%B7%CF%84%CE%AE%CF%81%CE%B9%CE%B1-%CE%B5-%CE%BA/',
                                                           'https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                               'checked': '2026-12-16'},
 'eg-ax-cairo-panteleimon-hospital': {'address': ['Greek Community Hospital, 15 El Sarayat Street, '
                                                  'Abbassia',
                                                  'Cairo, Cairo Governorate, Egypt'],
                                      'sources': ['https://ekkairo.org/2026/04/10/megali_paraskevi_cairo-3/',
                                                  'https://ekkairo.org/%CE%B5%CF%80%CE%B9%CE%BA%CE%BF%CE%B9%CE%BD%CF%89%CE%BD%CE%AF%CE%B1/',
                                                  'https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/'],
                                      'checked': '2026-12-16'},
 'eg-ax-alexandria-nicholas-womens-monastery': {'sources': ['https://www.patriarchateofalexandria.com/idrysi-gynaikeias-ieras-patriarchikis-monis-kai-monachiki-koyra-dyo-neon-monazoyson/',
                                                            'https://ekalexandria.org/el/2026/12/07/%CE%B7-%CE%B5%CE%BF%CF%81%CF%84%CE%AE-%CF%84%CE%BF%CF%85-%CE%B1%CE%B3%CE%AF%CE%BF%CF%85-%CE%BD%CE%B9%CE%BA%CE%BF%CE%BB%CE%AC%CE%BF%CF%85-%CF%83%CF%84%CE%BF%CE%BD-%CE%B9%CE%B5%CF%81%CF%8C-%CE%BD%CE%B1/',
                                                            'https://copts-united.com/Article.php?A=566941&I=4095'],
                                                'checked': '2026-12-16',
                                                'address': ['Saint Nicholas Street, Ibrahimiya',
                                                            'Alexandria, Alexandria Governorate, '
                                                            'Egypt']},
 'eg-ax-alexandria-john-forerunner-hospital': {'address': ['Gamal Abdel Nasser Hospital, Abu Qir '
                                                           'Street, opposite the Faculty of '
                                                           'Engineering, Al Hadara',
                                                           'Alexandria, Alexandria Governorate, '
                                                           'Egypt'],
                                               'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                           'https://ekalexandria.org/el/2026/01/07/%CE%B5%CE%BF%CF%81%CF%84%CE%AC%CF%83%CE%B8%CE%B7%CE%BA%CE%B5-%CE%BF-%CE%AC%CE%B3%CE%B9%CE%BF%CF%82-%CE%B9%CF%89%CE%AC%CE%BD%CE%BD%CE%B7%CF%82-%CF%83%CF%84%CE%BF-%CE%BA%CE%BF%CF%84%CF%83%CE%AF%CE%BA/',
                                                           'https://www.mohp.gov.eg/DynamicPages.aspx?page_id=58'],
                                               'checked': '2026-12-16'},
 'eg-ax-alexandria-holy-theodores-chapel': {'address': ['Patriarchal Mansion, Al Attarin',
                                                        'Alexandria, Alexandria Governorate, '
                                                        'Egypt'],
                                            'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                        'https://www.patriarchateofalexandria.com/media/patriarxiko-megaro/',
                                                        'https://ekalexandria.org/el/2025/12/21/%CF%80%CF%81%CF%8C%CE%B3%CF%81%CE%B1%CE%BC%CE%BC%CE%B1-%CE%B1%CE%B3%CE%AF%CE%BF%CF%85-%CE%B4%CF%89%CE%B4%CE%B5%CE%BA%CE%B1%CE%B7%CE%BC%CE%AD%CF%81%CE%BF%CF%85-%CF%84%CE%BF%CF%85-%CE%BC%CE%B1%CE%BA/'],
                                            'checked': '2026-12-16'},
 'eg-ax-alexandria-mark-nectarios-chapel': {'address': ['Saint Savvas Monastery, 6-7 Greek '
                                                        'Patriarchate Street, Raml Station, Al '
                                                        'Attarin',
                                                        'Alexandria, Alexandria Governorate, '
                                                        'Egypt'],
                                            'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                        'https://www.elwatannews.com/data/iframe/pdf/20890146281552486563.pdf#page=8',
                                                        'https://www.patriarchateofalexandria.com/alexandreias-ton-eforon-nektarion-timisomen-pistoi-os-entheon-theraponta-christoy/'],
                                            'checked': '2026-12-16'},
 'eg-ax-cairo-unmercenaries': {'name': 'Patriarchal Church of the Holy Unmercenaries in Shubra',
                               'address': ['Greek compound, Shubra',
                                           'Cairo, Cairo Governorate, Egypt'],
                               'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                           'https://ekkairo.org/2026/11/01/%CE%B5%CE%BF%CF%81%CF%84%CE%AC%CF%83%CE%B8%CE%B7%CE%BA%CE%B1%CE%BD-%CE%BF%CE%B9-%CE%B1%CE%B3-%CE%B1%CE%BD%CE%AC%CF%81%CE%B3%CF%85%CF%81%CE%BF%CE%B9-%CF%83%CF%84%CE%BF%CE%BD-%CE%BF%CE%BC/',
                                           'https://ekkairo.org/wp-content/uploads/2017/11/0619.pdf#page=3'],
                               'checked': '2026-12-16'},
 'eg-ax-cairo-nicholas-arabic-retirement-home': {'seat': 'Heliopolis',
                                                 'address': ['Arabic-speaking Orthodox Community '
                                                             'Retirement Home, 12 Abu Simbel '
                                                             'Street, Heliopolis',
                                                             'Cairo, Cairo Governorate, Egypt'],
                                                 'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                             'https://www.romfea.gr/patriarxeia-ts/patriarxeio-alexandreias/12611-sunantiseis-patriarxi-alejandreias-sto-ka',
                                                             'https://mediadr.sis.gov.eg/xmlui/bitstream/handle/123456789/22305/WQ58_20230311_1106.pdf?isAllowed=y&sequence=1#page=17'],
                                                 'checked': '2026-12-16'},
 'eg-ax-old-cairo-dormition-monastery-cemetery': {'address': ['Greek Orthodox Cemetery of the '
                                                              'Monastery of Saint George, Mar '
                                                              'Girgis',
                                                              'Old Cairo, Cairo Governorate, '
                                                              'Egypt'],
                                                  'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                              'https://www.patriarchateofalexandria.com/the-patriarchate/patriarchiki-moni-agioy-georgioy/?lang=en',
                                                              'https://m.akhbarelyom.com/news/newdetails/3522616/1/%D8%A3%D8%B3%D8%B3-%D9%81%D9%89-%D8%A7%D9%84%D9%82%D8%B1%D9%88%D9%86-%D8%A7%D9%84%D8%A3%D9%88%D9%84%D9%89-%D9%84%D9%84%D9%85%D8%B3%D9%8A%D8%AD%D9%8A%D8%A9-%D8%AA%D8%B9%D8%B1%D9%81-%D8%B9%D9%84%D9%89-%D8%AF'],
                                                  'checked': '2026-12-16'},
 'eg-ax-sidi-bishr-paraskevi': {'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                            'https://www.patriarchateofalexandria.com/patriarchis-alexandreias-aytoi-poy-meiname-den-egkataleipoyme-tis-ekklisies-mas/?print=print'],
                                'services': ['Friday Bible study.'],
                                'checked': '2026-12-16'},
 'eg-ax-alexandria-dormition-arabic-community': {'address': ['17-19 El Qaed Gohar Street, El '
                                                             'Labban',
                                                             'Alexandria, Alexandria Governorate, '
                                                             'Egypt'],
                                                 'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                             'https://www.elwatannews.com/data/iframe/pdf/20890146281552486563.pdf#page=8',
                                                             'https://www.mecc.org/regionalar/2025/8/13/-'],
                                                 'checked': '2026-12-16'},
 'eg-ax-alexandria-joseph-arimathea-cemetery': {'address': ['Arabic-speaking Orthodox Community '
                                                            'Cemetery, Shatby',
                                                            'Alexandria, Alexandria Governorate, '
                                                            'Egypt'],
                                                'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                            'https://www.dostor.org/4227262'],
                                                'checked': '2026-12-16'},
 'eg-ax-alexandria-savvas-monastery': {'address': ['6-7 Greek Patriarchate Street, Raml Station, '
                                                   'Al Attarin',
                                                   'Alexandria, Alexandria Governorate, Egypt'],
                                       'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                   'https://www.patriarchateofalexandria.com/the-patriarchate/patriarchiki-moni-osioy-savva/?lang=en',
                                                   'https://www.elwatannews.com/data/iframe/pdf/20890146281552486563.pdf#page=8'],
                                       'checked': '2026-12-16'},
 'eg-ax-alexandria-savvas-patriarchal-church': {'address': ['6-7 Greek Patriarchate Street, Raml '
                                                            'Station, Al Attarin',
                                                            'Alexandria, Alexandria Governorate, '
                                                            'Egypt'],
                                                'sources': ['https://www.patriarchateofalexandria.com/to-patriarcheio/dioikitiki-organosi/patriarchikes-epitropeies/',
                                                            'https://www.patriarchateofalexandria.com/the-patriarchate/patriarchiki-moni-osioy-savva/?lang=en',
                                                            'https://www.elwatannews.com/data/iframe/pdf/20890146281552486563.pdf#page=8'],
                                                'checked': '2026-12-16'}}
for _branch in ROWS.values():
    for _row in _branch:
        _row.update(VENUE_REVIEW.get(_row["id"], {}))

# Four sites belong to the Metropolis of Memphis. Keep their listing IDs
# and public contacts while moving the records into the serving branch.
_memphis = [row for row in ROWS["alexandria"] if row["parent"] == "ax-memphis"]
ROWS["ax-memphis"] = _memphis
ROWS["alexandria"] = [row for row in ROWS["alexandria"] if row["parent"] != "ax-memphis"]

EXPECTED = {
    "ax-memphis": 4,
    "ax-ermoupolis": 5,
    "alexandria": 28,
    "ax-pelusium": 4,
    "ax-leontopolis": 2,
    "sinai": 15,
    "ru-north-africa": 6,
}
EXPECTED_TOTAL = 64
ALLOWED_KINDS = {"parish", "monastery", "diocese"}
ALLOWED_RANKS = {
    "Parish", "Church", "Patriarchal Church", "Cathedral", "Chapel",
    "Patriarchal Monastery", "Dependency", "Hermitage",
    "Church Under Construction", "Monastery", "Basilica", "Metochion", "Deanery", "Skete",
}
ENGLISH_NAMES = {
    item["id"]: item["name"]
    for rows in ROWS.values()
    for item in rows
}
ENGLISH_SEATS = {
    item["seat"]: item["seat"]
    for rows in ROWS.values()
    for item in rows if item.get("seat")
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


def build():
    payloads = {}
    seen = set(ROWS)
    names = {}
    for parent, source_rows in ROWS.items():
        rows = []
        branch_seen = {parent}
        for source in source_rows:
            item = clean(source)
            row_id = item.get("id")
            if not row_id or row_id in seen:
                raise ValueError("duplicate or missing id: %s" % row_id)
            if not re.fullmatch(r"[a-z0-9-]+", row_id):
                raise ValueError("%s is not a stable ASCII id" % row_id)
            if item.get("parent") not in branch_seen:
                raise ValueError("%s hangs off an unknown branch parent: %s" % (
                    row_id, item.get("parent"),
                ))
            if item.get("country") != "EG" and not (
                    parent == "sinai" and item.get("country") == "GR"
                    and item.get("rank") == "Metochion"):
                raise ValueError("%s is outside the documented branch scope" % row_id)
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
            rendered = json.dumps(item, ensure_ascii=False)
            if any(mark in rendered for mark in (
                    "\u2013", "\u2014", "\ufffd", "\u2018", "\u2019",
                    "\u201c", "\u201d")):
                raise ValueError("%s has forbidden punctuation or encoding" % row_id)
            seen.add(row_id)
            branch_seen.add(row_id)
            names[name_key] = row_id
            rows.append(item)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s count changed: %d" % (parent, len(rows)))
        scope = {"countries": ["EG", "GR"]} if parent == "sinai" else {"country": "EG"}
        payloads[parent] = {"v": 1, "parent": parent, "rows": rows, **scope}
    row_ids = {
        item["id"] for payload in payloads.values() for item in payload["rows"]
    }
    if set(ENGLISH_NAMES) != row_ids or len(ENGLISH_NAMES) != EXPECTED_TOTAL:
        raise ValueError("Egypt English name map is out of sync")
    if sum(len(payload["rows"]) for payload in payloads.values()) != EXPECTED_TOTAL:
        raise ValueError("Egypt branch total must remain %d" % EXPECTED_TOTAL)
    return payloads


def validate_candidate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if ledger.get("v") != 1 or ledger.get("country") != "EG":
        raise ValueError("Egypt candidate ledger has the wrong schema or country")
    if ledger.get("checked") != CHECKED:
        raise ValueError("Egypt candidate ledger check date is out of sync")
    summary = ledger.get("published_summary") or {}
    if (summary.get("new_subordinate_bodies") != EXPECTED_TOTAL - len(SINAI_OVERSEAS_ROWS) or
            summary.get("sinai_overseas_metochia") != len(SINAI_OVERSEAS_ROWS) or
            summary.get("alexandria") != EXPECTED["alexandria"] or
            summary.get("ax-pelusium") != EXPECTED["ax-pelusium"] or
            summary.get("ax-leontopolis") != EXPECTED["ax-leontopolis"] or
            summary.get("ax-ermoupolis") != EXPECTED["ax-ermoupolis"] or
            summary.get("ax-memphis") != EXPECTED["ax-memphis"] or
            summary.get("sinai") != EXPECTED["sinai"] or
            summary.get("ru-north-africa") != EXPECTED["ru-north-africa"]):
        raise ValueError("Egypt candidate ledger totals are out of sync")
    required_lists = (
        "candidates", "reconciliation", "exclusions",
        "official_jurisdiction_audit",
    )
    for key in required_lists:
        if not isinstance(ledger.get(key), list) or not ledger[key]:
            raise ValueError("Egypt candidate ledger lacks %s" % key)
    candidate_ids = []
    for item in ledger["candidates"]:
        candidate_id = item.get("candidate_id")
        if not candidate_id or not re.fullmatch(r"[a-z0-9-]+", candidate_id):
            raise ValueError("candidate ledger carries an invalid id")
        if item.get("country") != "EG":
            raise ValueError("%s is outside Egypt" % candidate_id)
        candidate_ids.append(candidate_id)
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Egypt candidate ledger has duplicate ids")
    for section in required_lists:
        for item in ledger[section]:
            sources = item.get("sources") or []
            if not sources or len(sources) > 3:
                raise ValueError("Egypt ledger item must cite one to three sources")
            if not all(str(url).startswith("https://") for url in sources):
                raise ValueError("Egypt ledger item carries a non-HTTPS source")
    rendered = json.dumps(ledger, ensure_ascii=False)
    if any(mark in rendered for mark in (
            "\u2013", "\u2014", "\ufffd", "\u2018", "\u2019",
            "\u201c", "\u201d")):
        raise ValueError("Egypt candidate ledger has forbidden punctuation")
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
        print("directory Egypt: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print(
            f"Egypt: {EXPECTED_TOTAL - len(SINAI_OVERSEAS_ROWS)} current officially named subordinate bodies and "
            f"{len(SINAI_OVERSEAS_ROWS)} Sinai dependencies in Greece across "
            f"{len(ROWS)} existing parent branches"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
