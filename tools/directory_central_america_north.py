#!/usr/bin/env python3
"""Validated Eastern Orthodox directory fragments for four countries.

This standalone module covers Guatemala, Belize, El Salvador, and Honduras.
Only exact current worship bodies supported by competent first-party Church
sources are emitted. Ambiguous, historical, independent, pastoral-visit, and
search-only leads remain in the four companion candidate ledgers.

    python tools/directory_central_america_north.py --check
    python tools/directory_central_america_north.py --dump
"""

import argparse
import json
import re
import unicodedata
from pathlib import Path


CHECKED = "2026-11-28"
ROOT = Path(__file__).resolve().parent.parent
COUNTRIES = {"GT": "Guatemala", "BZ": "Belize", "SV": "El Salvador",
             "HN": "Honduras"}
LEDGERS = {
    "GT": ROOT / "tools" / "directory_candidates" / "guatemala.json",
    "BZ": ROOT / "tools" / "directory_candidates" / "belize.json",
    "SV": ROOT / "tools" / "directory_candidates" / "el_salvador.json",
    "HN": ROOT / "tools" / "directory_candidates" / "honduras.json",
}
PUBLIC_INDEX = ROOT / "data" / "directory.v1.json"
PARENTS = ("ep-mexico", "an-mexico", "sr-buenos-aires")
PUBLIC_BRANCHES = {
    parent: ROOT / "data" / "directory" / (parent + ".v1.json")
    for parent in PARENTS
}
PUBLIC_BRANCH_URLS = {
    parent: "/data/directory/%s.v1.json" % parent for parent in PARENTS
}

EP_DIRECTORY = (
    "https://arzobispado.org/church-directory/"
    "church-directory-central-america/"
)
EP_DIRECTORY_ROOT = "https://arzobispado.org/church-directory/"
EP_MONASTERY_SITE = "https://www.monasteriosantatrinidad.com/"
EP_MONASTERY_HISTORY = "https://www.monasteriosantatrinidad.com/historia"
EP_MONASTERY_CONTACT = "https://www.monasteriosantatrinidad.com/contacto"

ANTIOCH_GT_DIRECTORY = (
    "https://iglesiaortodoxa.org.mx/informacion/arquidiocesis/"
    "parroquias/guatelmala/"
)
ANTIOCH_CLERGY = (
    "https://iglesiaortodoxa.org.mx/informacion/arquidiocesis/el-clero/"
)
ANTIOCH_GT_2025 = (
    "https://iglesiaortodoxa.org.mx/informacion/2025/11/"
    "consagracion-de-la-catedral-ortodoxa-antioquena-de-san-demetrio-"
    "en-la-ciudad-de-guatemala/"
)
ANTIOCH_GT_2026 = (
    "https://iglesiaortodoxa.org.mx/informacion/2026/01/"
    "visita-pastoral-de-s-e-metropolita-ignacio-a-guatemala-2/"
)
ANTIOCH_GT_SITE = "https://iglesia-ortodoxa-de-guatemala.webnode.es"
ANTIOCH_HN_DIRECTORY = (
    "https://iglesiaortodoxa.org.mx/informacion/arquidiocesis/"
    "parroquias/honduras/"
)

SERBIAN_DIRECTORY = (
    "https://www.iglesiaortodoxaserbiasca.org/_files/ugd/"
    "e8757a_bcd3fd85dc81441196589a1b3065f8bd.pdf"
)
SERBIAN_DIOCESE = "https://www.iglesiaortodoxaserbiasca.org/diocesis"


def body(row_id, parent, name, local, seat, country, rank, dedication,
         sources, address=None, site=None, emails=None, phones=None,
         contact_sources=None, kind="parish"):
    row = {
        "id": row_id,
        "parent": parent,
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": country,
        "checked": CHECKED,
        "sources": sources,
    }
    if dedication:
        row["dedication"] = dedication
    if address:
        row["address"] = address
    if site:
        row["site"] = site
    if emails:
        row["emails"] = emails
    if phones:
        row["phones"] = phones
    if emails or phones:
        row["contact_checked"] = CHECKED
        row["contact_sources"] = contact_sources or sources
    return row


# id suffix | English dedication | exact directory title | exact community
# location. The location is retained as the seat because the competent source
# labels it as the community rather than as a postal address.
EP_GT_DATA = """
aguacate-annunciation|Annunciation to the Most Holy Mother of God|Catedral Ortodoxa, La Anunciación a la Santísima Madre de Dios|El Aguacate, Nentón, Huehuetenango|Cathedral Parish|+502 5329 3279
yuxquen-matthias|Apostle Matthias|Iglesia Ortodoxa, Apóstol Matías|Yuxquén, Nentón, Huehuetenango|Church|+502 5329 3279
subajasun-matthew|Apostle Matthew|Iglesia Ortodoxa, San Mateo Apóstol|Subajasún, Nentón, Huehuetenango|Church|+502 5329 3279
yichcakchin-matthew|Apostle Matthew|Iglesia Ortodoxa, San Mateo Apóstol|Yichcakchin, San Mateo Ixtatán, Huehuetenango|Church|+502 5329 3279
pocobastic-joel|Prophet Joel|Iglesia Ortodoxa, Profeta Joel|Pocobastic, Nentón, Huehuetenango|Church|+502 5329 3279
canquintic-titus|Apostle Titus|Iglesia Ortodoxa, Apóstol Tito|Canquintic, Nentón, Huehuetenango|Church|+502 5329 3279
guaxacana-transfiguration|Transfiguration of the Lord|Iglesia Ortodoxa, La Transfiguración del Señor|Guaxacaná, Nentón, Huehuetenango|Church|+502 5329 3279
jutal-cosmas-damian|Saints Cosmas and Damian of Rome|Iglesia Ortodoxa, Santos Cosmes y Damián de Roma|Jutal, La Democracia, Huehuetenango|Church|+502 5329 3279
yalanhuitz-peter-paul|Saints Peter and Paul|Iglesia Ortodoxa, San Pedro y San Pablo|Yalanhuitz, San Mateo Ixtatán, Huehuetenango|Church|+502 5329 3279
inchewex-pentecost|Pentecost|Iglesia Ortodoxa, Pentecostés|Inchewex, Jacaltenango, Huehuetenango|Church|+502 5329 3279
las-palmas-michael|Archangel Michael|Iglesia Ortodoxa, San Miguel Arcángel|Las Palmas, Nentón, Huehuetenango|Church|+502 5329 3279
naranjal-quixabaj-luke|Apostle Luke|Iglesia Ortodoxa, Apóstol San Lucas|Barrio Naranjal Quixabaj, Santa Eulalia, Huehuetenango|Church|+502 5329 3279
el-progreso-tuila-dormition|Dormition of the Theotokos|Iglesia Ortodoxa, La Dormición de la Teotokos|El Progreso Tuilá, Cahabón, Alta Verapaz|Church|+502 5329 3279
ixcansan-athanasius|Saint Athanasius the Great, Patriarch of Alexandria|Iglesia Ortodoxa, San Atanasio el Grande, Patriarca de Alejandría|Ixcansan, San Mateo Ixtatán, Huehuetenango|Church|+502 5329 3279
campamento-salamay-joseph|Saint Joseph the Patriarch|Iglesia Ortodoxa, San José el Patriarca|Campamento Salamay, Nentón, Huehuetenango|Church|+502 5329 3279
buena-vista-james|Apostle James|Iglesia Ortodoxa, Santiago Apóstol|Buena Vista, La Democracia, Huehuetenango|Church|+502 5329 3279
nuevo-triunfo-jeremiah|Prophet Jeremiah|Iglesia Ortodoxa, Profeta Jeremías|Nuevo Triunfo, San Mateo Ixtatán, Huehuetenango|Church|+502 5329 3279
yalambojoch-matthew|Apostle Matthew|Iglesia Ortodoxa, Apóstol San Mateo|Yalambojoch, Nentón, San Mateo Ixtatán, Huehuetenango|Church|+502 5329 3279
el-jabali-joseph|Saint Joseph the Betrothed|Iglesia Ortodoxa, San José el Prometido|El Jabalí, Santa Lucia Cotzumalguapa, Escuintla|Church|+502 5329 3279
nuevo-amanecer-nativity-john|Nativity of Saint John the Baptist|Iglesia Ortodoxa, Natividad de San Juan Bautista|Nuevo Amanecer, Nentón, Huehuetenango|Church|+502 5329 3279
cienega-yalcastan-mark|Saint Mark the Evangelist|Iglesia Ortodoxa, San Marcos Evangelista|Ciénega Yalcastán, Nentón, San Mateo Ixtatán, Huehuetenango|Church|+502 5329 3279
yalcastan-pachomius|Saint Pachomius the Great|Iglesia Ortodoxa, San Pacomio el Grande|Yalcastán, Buena Vista, Nentón, Huehuetenango|Church|+502 5329 3279
bendicion-dios-cyril-turov|Saint Cyril, Bishop of Turov|Iglesia Ortodoxa, San Cirilo Obispo de Turov|La Bendición de Dios, Nentón, San Mateo Ixtatán, Huehuetenango|Church|+502 5329 3279
guisna-theodore-general|Martyr Theodore, General of the Armies|Santo Mártir Teodoro, el General de los Ejércitos|Aldea Guaisná, San Mateo Ixtatán, Huehuetenango|Church|+502 5329 3279
san-jose-frontera-joseph|Saint Joseph the Betrothed|Iglesia Ortodoxa, San José el Prometido|San José la Frontera, Nentón, San Mateo Ixtatán, Huehuetenango|Church|+502 5329 3279
san-jose-bulej-mark|Saint Mark the Evangelist|Iglesia Ortodoxa, San Marcos Evangelista|San José Bulej, San Mateo Ixtatán, Huehuetenango|Church|+502 5329 3279
tres-caminos-mark|Saint Mark the Evangelist|Parroquia Ortodoxa San Marcos Evangelista|Tres Caminos, Agua Alegre, Chiantla, Huehuetenango|Parish|+502 5329 3279
vega-seca-matthew|Apostle Matthew the Evangelist|Iglesia Ortodoxa, Apóstol San Mateo Evangelista|Vega Seca, Chiantla, Huehuetenango|Church|+502 5329 3279
el-rosario-luke|Apostle Luke the Evangelist|Iglesia Ortodoxa, Apóstol San Lucas Evangelista|El Rosario, Chiantla, Huehuetenango|Church|+502 5329 3279
nueva-esperanza-chiantla-john|Saint John the Theologian|Iglesia Ortodoxa, San Juan el Teólogo|Nueva Esperanza, Chiantla, Huehuetenango|Church|+502 5329 3279
chochal-holy-cross|Holy Cross|Iglesia Ortodoxa, La Santa Cruz|Chochal, Chiantla, Huehuetenango|Church|+502 5329 3279
tojquia-sabbas|Martyr Sabbas, General of the Army|Iglesia Ortodoxa, Santo Mártir Sabas, general de ejército|Tojquia, San Juan Ixcoy, Huehuetenango|Church|+502 5329 3279
el-potrerillo-joseph|Saint Joseph the Betrothed|Iglesia Ortodoxa, San José el Prometido|El Potrerillo, Chiantla, Huehuetenango|Church|+502 5329 3279
todos-santos-john-baptist|Saint John the Baptist|Parroquia Ortodoxa San Juan Bautista|Todos Santos Cuchumatán, Huehuetenango|Parish|+502 5329 3279
rio-ocho-peter-paul|Saints Peter and Paul|Iglesia Ortodoxa, San Pedro y San Pablo|Caserío Rio Ocho, Todos Santos, Huehuetenango|Church|+502 5329 3279
tui-cuxlaj-justin|Saint Justin the Martyr|Iglesia Ortodoxa, San Justino el Mártir|Caserío Tui Cuxlaj, Todos Santos, Huehuetenango|Church|+502 5329 3279
la-ventosa-ascension|Ascension of the Lord|Iglesia Ortodoxa, La Ascensión del Señor|Caserío La Ventosa, Todos Santos, Huehuetenango|Church|+502 5329 3279
chiabal-isaiah|Prophet Isaiah|Iglesia Ortodoxa, Profeta Isaías|Chiabal, Todos Santos, Huehuetenango|Church|+502 5329 3279
tuisquizal-nicholas|Saint Nicholas the Wonderworker|Iglesia Ortodoxa, San Nicolás el Milagroso|Tuisquizal San Sebastián, Huehuetenango|Church|+502 5329 3279
cojton-presentation-theotokos|Entrance of the Theotokos into the Temple|Iglesia Ortodoxa, La Presentación de la Santísima Madre de Dios en el templo|Cojton San Juan Atitán, Huehuetenango|Church|+502 5329 3279
chichim-stephen|Saint Stephen|Iglesia Ortodoxa, San Esteban|Chichim, Todos Santos, Huehuetenango|Church|+502 5329 3279
osman-cyril-methodius|Saints Cyril and Methodius, Equals to the Apostles|Iglesia Ortodoxa, San Cirilo y San Metodio, Iguales a los Apóstoles|Osman, Todos Santos, Huehuetenango|Church|+502 5329 3279
tuiwoch-andrew|Apostle Andrew|Iglesia Ortodoxa, San Andrés Apóstol|Tuiwoch, Todos Santos, Huehuetenango|Church|+502 5329 3279
teogal-pentecost|Pentecost|Iglesia Ortodoxa, Pentecostés|Teogal, Todos Santos, Huehuetenango|Church|+502 5329 3279
llano-san-miguel-cyril|Saint Cyril, Patriarch of Alexandria|Iglesia Ortodoxa, San Cirilo, Patriarca de Alejandría|Llano San Miguel, Todos Santos, Huehuetenango|Church|+502 5329 3279
tzunul-james|Apostle James|Iglesia Ortodoxa, Santiago Apóstol|Caserío Tzunul, Todos Santos, Huehuetenango|Church|+502 5329 3279
nueva-esperanza-todos-santos-luke|Apostle Luke|Iglesia Ortodoxa, Apóstol San Lucas|Nueva Esperanza, Todos Santos, Huehuetenango|Church|+502 5329 3279
chanjon-symeon|Saint Symeon the New Theologian|Iglesia Ortodoxa, San Simeón el nuevo Teólogo|Chanjón, Todos Santos, Huehuetenango|Church|+502 5329 3279
coate-matthew|Apostle Matthew|Iglesia Ortodoxa, Apóstol San Mateo|Aldea Coate, Todos Santos, Huehuetenango|Church|+502 5329 3279
maxh-herman|Saint Herman of Alaska|Iglesia Ortodoxa, San Germán de Alaska|Maxh, Todos Santos, Huehuetenango|Church|+502 5329 3279
chemal-michael|Archangel Michael|Iglesia Ortodoxa, San Miguel Arcangel|Chemal, Todos Santos, Huehuetenango|Church|+502 5329 3279
mayaland-protection|Protection of the Mother of God|Parroquia Ortodoxa La Santa Protección de la Madre de Dios|Aldea Mayaland, Ixcán, Quiché|Parish|+502 5329 3279
los-angeles-nativity-john|Nativity of Saint John the Baptist|Iglesia Ortodoxa, La Natividad de San Juan Bautista|Los Ángeles, Ixcán, Quiché|Church|+502 5329 3279
pueblo-nuevo-john-chrysostom|Saint John Chrysostom|Iglesia Ortodoxa, San Juan Crisóstomo|Pueblo Nuevo, Ixcán, Quiché|Church|+502 5329 3279
santa-rosa-morelia-agrippina|Martyr Agrippina|Iglesia Ortodoxa, Santa Mártir Agripina|Santa Rosa Morelia, Chajul, Quiché|Church|+502 5329 3279
pebil-pam-ascension|Ascension of the Lord Jesus Christ|Parroquia Ortodoxa La Ascensión del Señor Jesús Cristo|Aldea Pebil Pam, Jacaltenango, Huehuetenango|Parish|+502 5781 2380
agoma-dormition|Dormition of the Mother of God|Iglesia Ortodoxa, La Dormición de la Madre de Dios|Ago´má, Jacaltenango, Huehuetenango|Church|+502 5781 2380
ajul-nativity-theotokos|Nativity of the Mother of God|Iglesia Ortodoxa, La Natividad de la Madre de Dios|Ajul, Concepción Huista, Huehuetenango|Church|+502 5781 2380
ap-presentation-theotokos|Entrance of the Theotokos into the Temple|Iglesia Ortodoxa, La Presentación de la Teotokos en el Templo|Ap, Concepción Huista, Huehuetenango|Church|+502 5781 2380
buxup-luke|Holy Apostle and Evangelist Luke|Iglesia Ortodoxa, El Santo Apóstol Evangelista Lucas|Buxup, Jacaltenango, Huehuetenango|Church|+502 5781 2380
carbonero-pentecost|Pentecost|Iglesia Ortodoxa, Pentecostés|Carbonero, Santa Bárbara, Huehuetenango|Church|+502 5781 2380
chacaj-exaltation|Exaltation of the Holy Cross|Iglesia Ortodoxa, La Exaltación de la Santa Cruz|Chacaj, Nentón, Huehuetenango|Church|+502 5781 2380
com-annunciation|Annunciation to the Most Holy Mother of God|Iglesia Ortodoxa, La Anunciación a la Santísima Madre de Dios|Com, Jacaltenango, Huehuetenango|Church|+502 5781 2380
huitzobal-john|Saint John the Theologian|Iglesia Ortodoxa, San Juan el Teólogo|Huitzobal, Jacaltenango, Huehuetenango|Church|+502 5781 2380
ixcanchilupe-peter-paul|Saints Peter and Paul|Iglesia Ortodoxa, San Pedro y San Pablo|Ixcanchilupe, Huehuetenango|Church|+502 5781 2380
limonar-theophany|Theophany of the Lord|Iglesia Ortodoxa, La Teofanía del Señor|Limonar, Jacaltenango, Huehuetenango|Church|+502 5781 2380
lucerna-matthew|Apostle and Evangelist Matthew|Iglesia Ortodoxa, El Apóstol y Evangelista Mateo|Lucerna Tziquinalá, Escuintla|Church|+502 5781 2380
paya-gabriel|Archangel Gabriel|Iglesia Ortodoxa, El Arcángel San Gabriel|Paya, Concepción Huista, Huehuetenango|Church|+502 5781 2380
pajal-nativity-john|Nativity of the Forerunner Saint John the Baptist|Iglesia Ortodoxa, La Natividad del Precursor San Juan Bautista|Pajal, San Antonio Huista, Huehuetenango|Church|+502 5781 2380
santiago-petatan-dormition-anna|Dormition of Saint Anna, Mother of the Theotokos|Iglesia Ortodoxa, La Dormición de Santa Ana, la madre de la Teotokos|Santiago Petatán, Huehuetenango|Church|+502 5781 2380
rancho-viejo-philip|Holy Apostle Philip|Iglesia Ortodoxa, El Santo Apóstol Felipe|Rancho Viejo, San Antonio Huista, Huehuetenango|Church|+502 5781 2380
san-andres-huista-andrew|Apostle Andrew|Iglesia Ortodoxa, Apóstol San Andrés|San Andrés Huista, Jacaltenango, Huehuetenango|Church|+502 5781 2380
sacbech-mark|Apostle and Evangelist Mark|Iglesia Ortodoxa, El Apóstol y Evangelista San Marcos|Sacbech, Santa Bárbara, Huehuetenango|Church|+502 5781 2380
terrero-pinalito-pentecost|Pentecost|Iglesia Ortodoxa, Pentecostés|Terrero Pinalito, Santa Ana Huista, Huehuetenango|Church|+502 5781 2380
tierra-blanca-presentation|Presentation of the Lord in the Temple|Iglesia Ortodoxa, La Presentación del Señor en el Templo|Tierra Blanca, Santa Bárbara, Huehuetenango|Church|+502 5781 2380
tzamixnam-archangels|Archangels Michael and Gabriel and All the Heavenly Powers|Iglesia Ortodoxa, Los Arcángeles; Miguel, Gabriel y todos los príncipes y poderes celestiales|Tzamixnám, Totonicapán|Church|+502 5781 2380
tzujan-nativity-theotokos|Nativity of the Mother of God|Iglesia Ortodoxa, La Natividad de la Madre de Dios|Tzujan, Concepción Huista, Huehuetenango|Church|+502 5781 2380
taj-buxup-presentation|Presentation of the Lord in the Temple|Iglesia Ortodoxa, La Presentación del Señor en el Templo|Taj Buxup, Jacaltenango, Huehuetenango|Church|+502 5781 2380
tojchiguel-transfiguration|Transfiguration of the Lord in the Temple|Iglesia Ortodoxa, La Transfiguración del Señor en el Templo|Tojchíguel, Santa Bárbara, Huehuetenango|Church|+502 5781 2380
tajumulco-perpetual-help|Our Lady of Perpetual Help|Parroquia Ortodoxa, Nuestra Señora del Perpetuo Socorro|Tajumulco, Unión Cantinil, Huehuetenango|Parish|+502 4047 0089
nueva-libertad-lucian|Martyr Lucian, Presbyter of the Church of Antioch|Iglesia Ortodoxa, Santo Mártir Luciano, Presbítero de la Iglesia de Antioquía|Nueva Libertad, Nentón, Huehuetenango|Church|+502 5329 3279
santa-elena-constantine-helen|Saints Constantine and Helen|Iglesia Ortodoxa, San Constantino y Santa Elena|Santa Elena, Nentón, Huehuetenango|Church|+502 5329 3279
nuevo-mayapan-john|Saint John the Theologian|Iglesia Ortodoxa, San Juan el Teólogo|Nuevo Mayapán, Barillas, Huehuetenango|Church|+502 5329 3279
padre-conrado-dormition|Dormition of the Mother of God|Parroquia Ortodoxa La Dormición de la Madre de Dios|Comunidad Padre Conrado de la Cruz, Santo Domingo, Suchitepéquez|Parish|+502 5766 2726
padre-willy-woods-andrew|Apostle Andrew|Iglesia Ortodoxa, San Andrés Apóstol|Comunidad Padre Willy Woods, Santo Domingo, Suchitepéquez|Church|+502 5766 2726
nueva-venecia-anthony|Saint Anthony the Great|Iglesia Ortodoxa, San Antonio El Grande|Aldea Nueva Venecia, Santo Domingo, Suchitepéquez|Church|+502 5766 2726
el-jardin-cosmas-damian|Saints Cosmas and Damian|Iglesia Ortodoxa, Santos Cosmés y Damián|Aldea El Jardín, Santo Domingo, Suchitepéquez|Church|+502 5766 2726
chicago-sylvester|Saint Sylvester, Pope of Rome|Iglesia Ortodoxa, San Silvestre Papa de Roma|Aldea Chicago, Mazatenango, Suchitepéquez|Church|+502 5766 2726
la-felicidad-sabinus|Saint Sabinus, Bishop of Catania|Iglesia Ortodoxa, San Sabino Obispo de Catania|Aldea La Felicidad Sector 4, Coatepeques, San Marcos|Church|+502 5766 2726
vista-frontera-gregory|Saint Gregory of Nicaea|Iglesia Ortodoxa, San Gregorio de Nicea|Aldea Vista Frontera, Tajumulco, San Marcos|Church|+502 5766 2726
toquian-grande-james|Apostle James|Iglesia Ortodoxa, Santiago Apóstol|Aldea Toquián Grande, Tajumulco, San Marcos|Church|+502 5766 2726
la-union-catherine|Saint Catherine of Alexandria|Iglesia Ortodoxa, Santa Catalina de Alejandría|Aldea La Unión, Malacatán, San Marcos|Church|+502 5766 2726
""".strip().splitlines()


def ep_guatemala_rows():
    rows = []
    for line in EP_GT_DATA:
        suffix, dedication, local, seat, rank, phone = line.split("|")
        locality = seat.split(",", 1)[0]
        if rank == "Cathedral Parish":
            noun = "Cathedral"
        elif rank == "Parish":
            noun = "Orthodox Parish"
        else:
            noun = "Orthodox Church"
        rows.append(body(
            "gt-ep-" + suffix, "ep-mexico",
            "%s %s in %s" % (dedication, noun, locality),
            local, seat, "GT", rank, dedication, [EP_DIRECTORY],
            phones=[phone], contact_sources=[EP_DIRECTORY],
        ))
    return rows


EP_ROWS = ep_guatemala_rows() + [
    body(
        "gt-ep-amatitlan-holy-trinity-lavra-mambre", "ep-mexico",
        "Holy Trinity Orthodox Monastery, Lavra Mambré, in Amatitlán",
        "Monasterio Ortodoxo de la Santa Trinidad - Lavra Mambré",
        "Amatitlán", "GT", "Monastery", "Holy Trinity",
        [EP_MONASTERY_HISTORY, EP_MONASTERY_SITE],
        ["Calle Mayan Golf", "Lago de Amatitlán, Guatemala"],
        site=EP_MONASTERY_SITE, emails=["abbines@gmail.com"],
        phones=["+502 5200 0579"], kind="monastery",
        contact_sources=[EP_MONASTERY_CONTACT],
    ),
]


ANTIOCH_ROWS = [
    body(
        "gt-an-guatemala-city-demetrios-cathedral", "an-mexico",
        "Saint Demetrios Antiochian Orthodox Cathedral in Guatemala City",
        "Catedral Ortodoxa Antioquena de San Demetrio", "Guatemala City",
        "GT", "Cathedral Parish", "Saint Demetrios",
        [ANTIOCH_GT_2025, ANTIOCH_GT_2026, ANTIOCH_GT_DIRECTORY],
        ["16 Calle 3-61, Zona 1", "Ciudad de Guatemala 01001, Guatemala"],
        site=ANTIOCH_GT_SITE, emails=["gyazajy@gmail.com"],
        phones=["+502 5627 4372", "+963 947 315 057"],
        contact_sources=[ANTIOCH_CLERGY, ANTIOCH_GT_DIRECTORY],
    ),
    body(
        "hn-an-san-pedro-sula-john-baptist-cathedral", "an-mexico",
        "Saint John the Baptist Antiochian Orthodox Cathedral in San Pedro Sula",
        "Catedral de San Juan Bautista", "San Pedro Sula", "HN",
        "Cathedral Parish", "Saint John the Baptist",
        [ANTIOCH_HN_DIRECTORY, ANTIOCH_CLERGY],
        ["26 Avenida, 9 Calle, Colonia Dubon, Apartado Postal 887",
         "San Pedro Sula, Honduras"],
        emails=["fatheryiorgos@hotmail.com", "fatherantoniobandy@gmail.com"],
        phones=["+504 3310 7000", "+504 550 2440", "+504 9283 8066"],
        contact_sources=[ANTIOCH_HN_DIRECTORY, ANTIOCH_CLERGY],
    ),
]


SERBIAN_ROWS = [
    body(
        "sv-sr-san-salvador-james-just", "sr-buenos-aires",
        "Saint James the Just, Brother of the Lord Mission Parish in San Salvador",
        "Parroquia Misionera San Santiago el Justo, Hermano del Señor",
        "San Salvador", "SV", "Mission Parish",
        "Saint James the Just, Brother of the Lord",
        [SERBIAN_DIRECTORY, SERBIAN_DIOCESE],
        emails=["pe.alexis@uol.com.br"], phones=["+55 81 8886 1259"],
        contact_sources=[SERBIAN_DIRECTORY],
    ),
]


ROWS = {
    "ep-mexico": EP_ROWS,
    "an-mexico": ANTIOCH_ROWS,
    "sr-buenos-aires": SERBIAN_ROWS,
}
EXPECTED = {"ep-mexico": 93, "an-mexico": 2, "sr-buenos-aires": 1}
EXPECTED_TOTAL = 96
EXPECTED_SUMMARY = {
    "ep-mexico": 93,
    "an-mexico": 2,
    "sr-buenos-aires": 1,
    "worship_bodies": 96,
    "contact_bodies": 96,
    "email_bodies": 4,
    "phone_bodies": 96,
    "public_email_values": 5,
    "public_phone_values": 99,
    "body_owned_sites": 2,
    "address_bodies": 3,
}
EXPECTED_COUNTRY_SUMMARIES = {
    "GT": {
        "ep-mexico": 93, "an-mexico": 1, "worship_bodies": 94,
        "contact_bodies": 94, "email_bodies": 2, "phone_bodies": 94,
        "public_email_values": 2, "public_phone_values": 95,
        "body_owned_sites": 2, "address_bodies": 2,
    },
    "BZ": {
        "worship_bodies": 0, "contact_bodies": 0, "email_bodies": 0,
        "phone_bodies": 0, "public_email_values": 0,
        "public_phone_values": 0, "body_owned_sites": 0,
        "address_bodies": 0,
    },
    "SV": {
        "sr-buenos-aires": 1, "worship_bodies": 1, "contact_bodies": 1,
        "email_bodies": 1, "phone_bodies": 1, "public_email_values": 1,
        "public_phone_values": 1, "body_owned_sites": 0,
        "address_bodies": 0,
    },
    "HN": {
        "an-mexico": 1, "worship_bodies": 1, "contact_bodies": 1,
        "email_bodies": 1, "phone_bodies": 1, "public_email_values": 2,
        "public_phone_values": 3, "body_owned_sites": 0,
        "address_bodies": 1,
    },
}
ALLOWED_KINDS = {"parish", "monastery"}
ALLOWED_RANKS = {
    "Church", "Parish", "Mission Parish", "Cathedral Parish", "Monastery",
}
FORBIDDEN = (
    "\u2013", "\u2014", "\u2018", "\u2019", "\u201c", "\u201d", "\ufffd",
)

ALL_SOURCE_ROWS = sum(ROWS.values(), [])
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


def normalized_address(values):
    text = unicodedata.normalize("NFKD", " ".join(values)).casefold()
    return "".join(character for character in text if character.isalnum())


def clean(source):
    row = {key: value for key, value in source.items()
           if value not in (None, "", [])}
    row_id = row.get("id")
    if row.get("checked") != CHECKED:
        raise ValueError("%s has a stale check date" % row_id)
    row["sources"] = bounded_https(row.get("sources"), row_id)
    row["cite"] = list(row["sources"])
    if row.get("site") and not row["site"].startswith("https://"):
        raise ValueError("%s carries a non-HTTPS site" % row_id)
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
            row.get("contact_sources"), "%s contact" % row_id
        )
        if row.get("contact_checked") != CHECKED:
            raise ValueError("%s has an undated contact" % row_id)
    elif row.get("contact_sources") or row.get("contact_checked"):
        raise ValueError("%s has contact metadata without a contact" % row_id)
    return row


def validate_rows(source_rows, parent, all_seen, all_names, identities,
                  addresses):
    rows = []
    for source in source_rows:
        row = clean(source)
        row_id = row.get("id")
        if not row_id or row_id in all_seen:
            raise ValueError("duplicate or missing id: %s" % row_id)
        if not re.fullmatch(r"[a-z0-9-]+", row_id):
            raise ValueError("%s is not a stable ASCII id" % row_id)
        if row.get("parent") != parent or row.get("country") not in COUNTRIES:
            raise ValueError("%s belongs to the wrong parent or country" % row_id)
        if (row.get("kind") not in ALLOWED_KINDS or
                row.get("rank") not in ALLOWED_RANKS):
            raise ValueError("%s has an unsupported kind or rank" % row_id)
        if not all(row.get(key) for key in ("name", "local", "seat")):
            raise ValueError("%s lacks a required field" % row_id)
        name_key = row["name"].casefold().strip()
        if name_key in all_names:
            raise ValueError("duplicate reader-facing name: %s and %s" %
                             (all_names[name_key], row_id))
        identity = (row["country"], row["local"].casefold().strip(),
                    row["seat"].casefold().strip())
        if identity in identities:
            raise ValueError("duplicate local identity: %s and %s" %
                             (identities[identity], row_id))
        address = row.get("address") or []
        if address and (not isinstance(address, list) or
                        not all(isinstance(value, str) and value.strip()
                                for value in address)):
            raise ValueError("%s has an invalid address" % row_id)
        address_key = normalized_address(address) if address else ""
        if address_key and address_key in addresses:
            raise ValueError("duplicate address: %s and %s" %
                             (addresses[address_key], row_id))
        if any(mark in json.dumps(row, ensure_ascii=False)
               for mark in FORBIDDEN):
            raise ValueError("%s has forbidden punctuation or encoding" % row_id)
        all_seen.add(row_id)
        all_names[name_key] = row_id
        identities[identity] = row_id
        if address_key:
            addresses[address_key] = row_id
        rows.append(row)
    return rows


def build():
    all_seen = set(ROWS)
    all_names = {}
    identities = {}
    addresses = {}
    payloads = {}
    for parent, source_rows in ROWS.items():
        rows = validate_rows(source_rows, parent, all_seen, all_names,
                             identities, addresses)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s count changed: %d" % (parent, len(rows)))
        countries = sorted({row["country"] for row in rows})
        payload = {"v": 1, "parent": parent, "rows": rows}
        if len(countries) == 1:
            payload["country"] = countries[0]
        else:
            payload["countries"] = countries
        payloads[parent] = payload
    if sum(len(payload["rows"]) for payload in payloads.values()) != EXPECTED_TOTAL:
        raise ValueError("Central America north total must remain %d" % EXPECTED_TOTAL)
    row_ids = {row["id"] for row in flattened(payloads)}
    if set(ENGLISH_NAMES) != row_ids or len(ENGLISH_NAMES) != EXPECTED_TOTAL:
        raise ValueError("English name map is out of sync")
    if set(ENGLISH_SEATS) != {row["seat"] for row in ALL_SOURCE_ROWS}:
        raise ValueError("English seat map is out of sync")
    return payloads


def flattened(payloads):
    return [row for payload in payloads.values() for row in payload["rows"]]


def summary_for_rows(rows):
    summary = {}
    for row in rows:
        summary[row["parent"]] = summary.get(row["parent"], 0) + 1
    summary.update({
        "worship_bodies": len(rows),
        "contact_bodies": sum(
            1 for row in rows if row.get("emails") or row.get("phones")
        ),
        "email_bodies": sum(1 for row in rows if row.get("emails")),
        "phone_bodies": sum(1 for row in rows if row.get("phones")),
        "public_email_values": sum(len(row.get("emails") or []) for row in rows),
        "public_phone_values": sum(len(row.get("phones") or []) for row in rows),
        "body_owned_sites": sum(1 for row in rows if row.get("site")),
        "address_bodies": sum(1 for row in rows if row.get("address")),
    })
    return summary


def published_summary(payloads):
    return summary_for_rows(flattened(payloads))


def collision_maps(rows):
    ids = {}
    names = {}
    identities = {}
    addresses = {}
    for row in rows:
        row_id = row.get("id")
        if row_id:
            ids[row_id] = row_id
        if row.get("name"):
            names[row["name"].casefold().strip()] = row_id
        if row.get("local") and row.get("seat"):
            identity = (row.get("country"), row["local"].casefold().strip(),
                        row["seat"].casefold().strip())
            identities[identity] = row_id
        address = row.get("address") or []
        if isinstance(address, list) and address:
            key = normalized_address(
                [value for value in address if isinstance(value, str)]
            )
            if key:
                addresses[key] = row_id
    return ids, names, identities, addresses


def validate_public_collisions(payloads):
    public = load_json(PUBLIC_INDEX)
    public_rows = public.get("rows") or []
    if not isinstance(public_rows, list):
        raise ValueError("public directory rows are malformed")
    parent_ids = {row.get("id") for row in public_rows}
    missing = set(payloads) - parent_ids
    if missing:
        raise ValueError("unknown public parent ids: %s" %
                         ", ".join(sorted(missing)))
    branches = public.get("branches") or {}
    if not isinstance(branches, dict):
        raise ValueError("public branch manifest is malformed")
    branch_rows = []
    for parent, path in PUBLIC_BRANCHES.items():
        spec = branches.get(parent)
        if not isinstance(spec, dict):
            raise ValueError("public parent lacks branch manifest: %s" % parent)
        if spec.get("url") != PUBLIC_BRANCH_URLS[parent]:
            raise ValueError("public parent points at unexpected branch: %s" % parent)
        branch = load_json(path)
        if (branch.get("v") != 1 or branch.get("parent") != parent or
                not isinstance(branch.get("rows"), list)):
            raise ValueError("existing public branch is malformed: %s" % parent)
        if spec.get("count") != len(branch["rows"]):
            raise ValueError("public branch count differs from manifest: %s" % parent)
        branch_rows.extend(branch["rows"])
    proposed = flattened(payloads)
    existing = public_rows + branch_rows
    existing_by_id = {row.get("id"): row for row in existing if row.get("id")}
    ids, names, identities, addresses = collision_maps(existing)
    for row in proposed:
        row_id = row["id"]
        if row_id in ids:
            if existing_by_id[row_id] != row:
                raise ValueError("public id collides with different row: %s" % row_id)
            continue
        name_key = row["name"].casefold().strip()
        if name_key in names:
            raise ValueError("public name collision: %s and %s" %
                             (names[name_key], row_id))
        identity = (row["country"], row["local"].casefold().strip(),
                    row["seat"].casefold().strip())
        if identity in identities:
            raise ValueError("public local identity collision: %s and %s" %
                             (identities[identity], row_id))
        address = row.get("address") or []
        address_key = normalized_address(address) if address else ""
        if address_key and address_key in addresses:
            raise ValueError("public address collision: %s and %s" %
                             (addresses[address_key], row_id))


def validate_ledgers(payloads):
    rows = flattened(payloads)
    published_ids = {row["id"] for row in rows}
    candidate_ids = set()
    for code, path in LEDGERS.items():
        ledger = load_json(path)
        if (ledger.get("v") != 1 or ledger.get("country") != code or
                ledger.get("checked") != CHECKED):
            raise ValueError("%s candidate ledger header is stale" %
                             COUNTRIES[code])
        expected = EXPECTED_COUNTRY_SUMMARIES[code]
        if ledger.get("published_summary") != expected:
            raise ValueError("%s ledger summary is out of sync" % COUNTRIES[code])
        current = summary_for_rows([row for row in rows if row["country"] == code])
        if current != expected:
            raise ValueError("%s module summary is out of sync" % COUNTRIES[code])
        for key in ("candidates", "exclusions", "official_jurisdiction_audit"):
            if not isinstance(ledger.get(key), list) or not ledger[key]:
                raise ValueError("%s ledger lacks %s" % (COUNTRIES[code], key))
            for offset, item in enumerate(ledger[key]):
                if not isinstance(item, dict):
                    raise ValueError("%s %s item %d is malformed" %
                                     (COUNTRIES[code], key, offset))
                bounded_https(item.get("sources"), "%s %s item %d" %
                              (COUNTRIES[code], key, offset))
        for item in ledger["candidates"]:
            candidate_id = item.get("candidate_id")
            if (not candidate_id or
                    not re.fullmatch(r"[a-z0-9-]+", candidate_id)):
                raise ValueError("%s ledger carries invalid candidate id" %
                                 COUNTRIES[code])
            if item.get("country") != code:
                raise ValueError("%s candidate belongs to wrong country" %
                                 candidate_id)
            if candidate_id in candidate_ids or candidate_id in published_ids:
                raise ValueError("duplicate candidate or published id: %s" %
                                 candidate_id)
            candidate_ids.add(candidate_id)
        if any(mark in json.dumps(ledger, ensure_ascii=False)
               for mark in FORBIDDEN):
            raise ValueError("%s ledger has forbidden punctuation" %
                             COUNTRIES[code])
    return True


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        validate_public_collisions(payloads)
        validate_ledgers(payloads)
        totals = published_summary(payloads)
        if totals != EXPECTED_SUMMARY:
            raise ValueError("combined summary is out of sync")
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Central America north: %s" % exc)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print(
            "Central America north: %d current unique worship bodies across "
            "%d canonical branches; Guatemala %d, Belize %d, El Salvador %d, "
            "Honduras %d; %d public email values and %d public phone values" %
            (
                totals["worship_bodies"], len(payloads),
                EXPECTED_COUNTRY_SUMMARIES["GT"]["worship_bodies"],
                EXPECTED_COUNTRY_SUMMARIES["BZ"]["worship_bodies"],
                EXPECTED_COUNTRY_SUMMARIES["SV"]["worship_bodies"],
                EXPECTED_COUNTRY_SUMMARIES["HN"]["worship_bodies"],
                totals["public_email_values"], totals["public_phone_values"],
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
