#!/usr/bin/env python3
"""Validated directory fragments for canonical Orthodox bodies in North Macedonia.

The current official-source union follows the Macedonian Orthodox Church after
the 2023 reception of the former Orthodox Ohrid Archbishopric. It preserves the
three resulting eparchies that are absent from the older shared spine and does
not duplicate the former Serbian structure as a current jurisdiction.

    python tools/directory_north_macedonia.py --check
    python tools/directory_north_macedonia.py --dump
"""

import argparse
import json
import sys
from pathlib import Path


CHECKED = "2026-11-15"

MOC_2023 = "https://www.m-p-c.org/?p=3933"
MOC_2026 = "https://www.m-p-c.org/?p=4168"
MOC_MONASTERIES = "https://www.m-p-c.org/?page_id=121"
TIVERIOPOL_VODOCHA = (
    "https://www.tiveriopol.mk/"
    "%D0%BC%D0%B0%D0%BD%D0%B0%D1%81%D1%82%D0%B8%D1%80-"
    "%D1%81%D0%B2-%D0%BB%D0%B5%D0%BE%D0%BD%D1%82%D0%B8%D1%98-"
    "%D0%B2%D0%BE%D0%B4%D0%BE%D1%87%D0%B0/"
)

SKOPJE_CHURCHES = (
    "https://mpc-spe.mk/skopskaeparhija/crkvi-vo-eparhijata/"
)
SKOPJE_MONASTERIES = "https://mpc-spe.mk/skopskaeparhija/manastiri/"

DKE_TEMPLES_1 = "https://dke.org.mk/hramovi-i-manastiri/hramovi/"
DKE_TEMPLES_2 = (
    "https://dke.org.mk/hramovi-i-manastiri/hramovi/?query-15-page=2"
)
DKE_MONASTERIES_1 = "https://dke.org.mk/hramovi-i-manastiri/manastiri/"
DKE_MONASTERIES_2 = (
    "https://dke.org.mk/hramovi-i-manastiri/manastiri/?query-15-page=2"
)
DKE_CONTACT = "https://dke.org.mk/kontakt/"

KOE_ROSTER = "https://koe.mk/eparhija/"
TGE_ROSTER = "https://tge.mk/eparhija/all"

BREGALNICA_DEANERIES = (
    "https://www.bregalnickaeparhija.org.mk/?page_id=63"
)
BREGALNICA_STIP = "https://www.bregalnickaeparhija.org.mk/?page_id=332"
BREGALNICA_KOCANI = "https://www.bregalnickaeparhija.org.mk/?page_id=336"
BREGALNICA_VINICA = "https://www.bregalnickaeparhija.org.mk/?page_id=343"
BREGALNICA_RADOVIS = "https://www.bregalnickaeparhija.org.mk/?page_id=348"
BREGALNICA_MONASTERIES = (
    "https://www.bregalnickaeparhija.org.mk/?page_id=161"
)
BREGALNICA_NEWS_2 = (
    "https://novostibregalnickaeparhija.wordpress.com/?page_id=6138"
)
BREGALNICA_NEWS_3 = (
    "https://novostibregalnickaeparhija.wordpress.com/?page_id=8291"
)
BREGALNICA_NEWS_5 = (
    "https://novostibregalnickaeparhija.wordpress.com/?page_id=13591"
)

PPPE_BITOLA = (
    "https://www.pppe.mk/bitolsko-namesnistvo/soboren-hram-sv-dimitrij/"
)
SPC_BITOLA = (
    "https://spc.rs/sr/news/patrijarh/-/11287."
    "patrijarh-porfirije-i-arhiepiskop-stefan-bogosluzili-u-bitolju.html"
)

KRUSHDEM_ORGANIZATION = "https://krushdem.org/organizacija/"
KRUSHDEM_PARISHES = "https://krushdem.org/organizacija/parohii/"
KRUSHDEM_TEMPLES = "https://krushdem.org/organizacija/hramovi/"
KRUSHDEM_MONASTERIES = "https://krushdem.org/organizacija/manastiri/"

DELJADROVO_ENTHRONEMENT = (
    "https://bigorski.org.mk/vesti/svet/"
    "vostolichen-noviot-episkop-deljadrovsko-ilindenski-g-joakim/"
)

DELCHEVO_HOME = "https://www.dkeparhija.eu.mk/"
DELCHEVO_CLERGY = (
    "https://www.dkeparhija.eu.mk/index.php/parohii/"
    "parohiski-svestenici-vo-delcevo"
)
KAMENICA_CLERGY = (
    "https://www.dkeparhija.eu.mk/index.php/parohii/"
    "parohiski-svestenici-vo-makedonska-kamenica"
)
DELCHEVO_MONASTERY = (
    "https://www.dkeparhija.eu.mk/index.php/manstir-balaklija-delcevo"
)

POVARDARIE_CATEGORY = (
    "https://www.povardarska-eparhija.org.mk/pe/index.php?"
    "option=com_content&task=category&sectionid=8&id=20&Itemid=46"
)


def povardarie_article(article_id, item_id=55):
    return (
        "https://www.povardarska-eparhija.org.mk/pe/index.php?"
        "option=com_content&task=view&id=%s&Itemid=%s" %
        (article_id, item_id)
    )


POVARDARIE_GEVGELIJA = povardarie_article(34, 46)
POVARDARIE_VELES = povardarie_article(35, 46)
POVARDARIE_KAVADARCI = povardarie_article(36, 46)


def row(row_id, parent, name, local, rank, kind="parish", sources=None,
        address=None, site=None, founded=None):
    value = {
        "id": row_id,
        "parent": parent,
        "kind": kind,
        "rank": rank,
        "name": name,
        "local": local,
        "country": "MK",
        "sources": list(sources or []),
    }
    if address:
        value["address"] = list(address)
    if site:
        value["site"] = site
    if founded:
        value["founded"] = list(founded)
    return value


def table_rows(text, parent, sources):
    rows = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        fields = [field.strip() for field in line.split("|")]
        if len(fields) != 5:
            raise ValueError("invalid table row: %s" % line)
        row_id, name, local, rank, kind = fields
        rows.append(row(row_id, parent, name, local, rank, kind, sources))
    return rows


NEW_EPARCHY_ROWS = [
    row(
        "mk-krusevo-demir-hisar", "macedonia",
        "Eparchy of Krushevo and Demir Hisar",
        "Крушевско-демирхисарска епархија", "Eparchy", "diocese",
        [MOC_2023, MOC_2026, KRUSHDEM_ORGANIZATION],
        address=["Илинденска б.б.", "7550 Крушево, North Macedonia"],
        site="https://krushdem.org/",
        founded=["The eparchy was established in 2023."],
    ),
    row(
        "mk-deljadrovo-ilinden", "macedonia",
        "Eparchy of Deljadrovo and Ilinden",
        "Дељадровско-илинденска епархија", "Eparchy", "diocese",
        [MOC_2023, MOC_2026, DELJADROVO_ENTHRONEMENT],
        founded=["The eparchy was established in 2023."],
    ),
    row(
        "mk-ilinden-constantine-helen", "mk-deljadrovo-ilinden",
        "Saints Constantine and Helen Church in Ilinden",
        "Храм Свети цар Константин и царица Елена, Илинден",
        "Church", "parish",
        [MOC_2023, DELJADROVO_ENTHRONEMENT],
    ),
    row(
        "mk-delchevo-kamenica", "macedonia",
        "Eparchy of Delchevo and Kamenica",
        "Делчевско-каменичка епархија", "Eparchy", "diocese",
        [MOC_2023, MOC_2026, DELCHEVO_HOME],
        site=DELCHEVO_HOME,
        founded=["The eparchy was established in 2023."],
    ),
]


DELCHEVO_ROWS = table_rows(
    """
mk-delchevo-parish|Delchevo Parish|Делчевска парохија|Parish|parish
mk-kamenica-parish|Kamenica Parish|Каменичка парохија|Parish|parish
mk-zvegor-parish|Zvegor Parish|Ѕвегорска парохија|Parish|parish
mk-trbotivishte-parish|Trbotivishte Parish|Трботивишка парохија|Parish|parish
mk-delchevo-theotokos|Dormition of the Most Holy Theotokos Church in Delchevo|Храм Успение на Пресвета Богородица, Делчево|Church|parish
mk-makedonska-kamenica-elijah|Saint Elijah Church in Makedonska Kamenica|Црква Свети Илија, Македонска Каменица|Church|parish
mk-makedonska-kamenica-dormition|Dormition of the Most Holy Theotokos Church in Makedonska Kamenica|Храм Успение на Пресвета Богородица, Македонска Каменица|Church|parish
mk-zvegor-john-baptist|Saint John the Baptist Church in Zvegor|Црква Свети Јован Крстител, село Ѕвегор|Church|parish
mk-delchevo-balaklija-monastery|Holy Theotokos Balaklija and Life-giving Spring Monastery in Delchevo|Манастир Света Богородица Балаклија - Источен петок, Делчево|Monastery|monastery
""",
    "mk-delchevo-kamenica", [DELCHEVO_HOME, DELCHEVO_MONASTERY],
)

# The first three parish rows and their seat churches are all printed on the
# current diocesan home page. The clergy pages independently confirm the
# Delchevo and Makedonska Kamenica assignments.
for item in DELCHEVO_ROWS:
    if item["id"] in {"mk-delchevo-parish", "mk-delchevo-theotokos"}:
        item["sources"] = [DELCHEVO_HOME, DELCHEVO_CLERGY]
    elif item["id"] == "mk-trbotivishte-parish":
        item["sources"] = [DELCHEVO_CLERGY]
    elif item["id"] in {"mk-kamenica-parish", "mk-makedonska-kamenica-elijah"}:
        item["sources"] = [DELCHEVO_HOME, KAMENICA_CLERGY]
    elif item["id"] == "mk-makedonska-kamenica-dormition":
        item["sources"] = [KAMENICA_CLERGY]
    elif item["id"] == "mk-delchevo-balaklija-monastery":
        item["sources"] = [DELCHEVO_HOME, DELCHEVO_MONASTERY]


KRUSHDEM_PARISH_ROWS = table_rows(
    """
mk-krusevo-first-parish|First Parish of Krushevo|Прва Крушевска парохија|Parish|parish
mk-krusevo-second-parish|Second Parish of Krushevo|Втора Крушевска парохија|Parish|parish
mk-sopotnica-parish|Sopotnica Parish|Сопотничка парохија|Parish|parish
mk-buchin-parish|Buchin Parish|Бучинска парохија|Parish|parish
mk-demir-hisar-parish|Demir Hisar Parish|Демирхисарска парохија|Parish|parish
mk-slepche-parish|Slepche Parish|Слепчанска парохија|Parish|parish
mk-krivogashtani-first-parish|First Parish of Krivogashtani|Прва Кривогаштанска парохија|Parish|parish
mk-krivogashtani-second-parish|Second Parish of Krivogashtani|Втора Кривогаштанска парохија|Parish|parish
""",
    "mk-krusevo-demir-hisar", [KRUSHDEM_PARISHES],
)


KRUSHDEM_CHURCH_ROWS = table_rows(
    """
mk-krusevo-nicholas-cathedral|Saint Nicholas Cathedral in Krushevo|Храм Свети Никола - катедрален храм, Крушево|Cathedral|parish
mk-krusevo-nativity-john|Nativity of Saint John the Baptist Church in Krushevo|Храм Рождество на Свети Јован Крстител, Крушево|Church|parish
mk-krusevo-holy-trinity|Holy Trinity Church in Krushevo|Храм Света Троица, Крушево|Church|parish
mk-krusevo-paraskeva-romana-chapel|Venerable Martyr Paraskeva of Rome Chapel in Krushevo|Параклис Преподобна маченичка Параскева Римјанка, Крушево|Chapel|parish
mk-ostrilci-george|Saint George the Great Martyr Church in Ostrilci|Храм Свети великомаченик Георгиј, село Острилци|Church|parish
mk-aldanci-elijah|Holy Prophet Elijah Church in Aldanci|Храм Свети пророк Илија, село Алданци|Church|parish
mk-birino-elijah|Holy Prophet Elijah Church in Birino|Храм Свети пророк Илија, село Бирино|Church|parish
mk-krusevo-dormition|Dormition of the Most Holy Theotokos Church in Krushevo|Храм Успение на Пресвета Богородица, Крушево|Church|parish
mk-pusta-reka-nicholas|Saint Nicholas Church in Pusta Reka|Храм Свети Никола, село Пуста Река|Church|parish
mk-gorno-divjaci-demetrius|Saint Demetrius the Great Martyr Church in Gorno Divjaci|Храм Свети великомаченик Димитриј, село Горно Дивјаци|Church|parish
mk-dolno-divjaci-nicholas|Saint Nicholas Church in Dolno Divjaci|Храм Свети Никола, село Долно Дивјаци|Church|parish
mk-arilevo-nicholas|Saint Nicholas Church in Arilevo|Храм Свети Никола, село Арилево|Church|parish
mk-selce-paraskeva|Venerable Paraskeva of Epivates Church in Selce|Храм Преподобна Параскева Епиватска, село Селце|Church|parish
mk-belushino-nicholas|Saint Nicholas Church in Belushino|Храм Свети Никола, село Белушино|Church|parish
mk-sopotnica-nicholas|Saint Nicholas Church in Sopotnica|Храм Свети Никола, село Сопотница|Church|parish
mk-zhvan-paraskeva-romana|Martyr Paraskeva of Rome Church in Zhvan|Храм Света маченичка Параскева Римјанка, село Жван|Church|parish
mk-zhvan-demetrius|Saint Demetrius the Great Martyr Church in Zhvan|Храм Свети великомаченик Димитриј, село Жван|Church|parish
mk-zhvan-elijah-chapel|Holy Prophet Elijah Chapel in Zhvan|Параклис Свети пророк Илија, село Жван|Chapel|parish
mk-zhvan-archangel-michael-chapel|Holy Archangel Michael Chapel in Zhvan|Параклис Свети Архангел Михаил, село Жван|Chapel|parish
mk-sloeshtica-dormition|Dormition of the Most Holy Theotokos Church in Sloeshtica|Храм Успение на Пресвета Богородица, село Слоештица|Church|parish
mk-sloeshtica-elijah-nicholas-george|Holy Prophet Elijah, Saint Nicholas, and Saint George Church in Sloeshtica|Храм Свети пророк Илија, Свети Никола и Свети великомаченик Георгиј, село Слоештица|Church|parish
mk-mrenoga-ascension|Ascension of Christ Church in Mrenoga|Храм Вознесение Христово, село Мренога|Church|parish
mk-mrenoga-nativity-theotokos|Nativity of the Most Holy Theotokos Church in Mrenoga|Храм Рождество на Пресвета Богородица, село Мренога|Church|parish
mk-virovo-nicholas|Saint Nicholas Church in Virovo|Храм Свети Никола, село Вирово|Church|parish
mk-bazernik-athanasius|Saint Athanasius the Great Church in Bazernik|Храм Свети Атанасиј Велики, село Базерник|Church|parish
mk-babino-nicholas|Saint Nicholas Church in Babino|Храм Свети Никола, село Бабино|Church|parish
mk-dolenci-dormition|Dormition of the Most Holy Theotokos Church in Dolenci|Храм Успение на Пресвета Богородица, село Доленци|Church|parish
mk-brezovo-george|Saint George the Great Martyr Church in Brezovo|Храм Свети великомаченик Георгиј, село Брезово|Church|parish
mk-golemo-ilino-nicholas|Saint Nicholas Church in Golemo Ilino|Храм Свети Никола, село Големо Илино|Church|parish
mk-malo-ilino-nicholas|Saint Nicholas Church in Malo Ilino|Храм Свети Никола, село Мало Илино|Church|parish
mk-radovo-archangel-michael|Holy Archangel Michael Church in Radovo|Храм Свети Архангел Михаил, село Радово|Church|parish
mk-novo-selo-archangel-michael|Holy Archangel Michael Church in Novo Selo|Храм Свети Архангел Михаил, Ново Село|Church|parish
mk-rastojca-nativity-george|Nativity of the Most Holy Theotokos and Saint George Church in Rastojca|Храм Рождество на Пресвета Богородица и Свети великомаченик Георгиј, село Растојца|Church|parish
mk-rakitnica-demetrius|Saint Demetrius the Great Martyr Church in Rakitnica|Храм Свети великомаченик Димитриј, село Ракитница|Church|parish
mk-kochishta-nicholas|Saint Nicholas Church in Kochishta|Храм Свети Никола, село Кочишта|Church|parish
mk-suvo-grlo-athanasius|Saint Athanasius the Great Church in Suvo Grlo|Храм Свети Атанасиј Велики, село Суво Грло|Church|parish
mk-zheleznec-dormition|Dormition of the Most Holy Theotokos Church in Zheleznec|Храм Успение на Пресвета Богородица, село Железнец|Church|parish
mk-zashle-elijah|Holy Prophet Elijah Church in Zashle|Храм Свети пророк Илија, село Зашле|Church|parish
mk-buchin-nativity-theotokos|Nativity of the Most Holy Theotokos Church in Buchin|Храм Рождество на Пресвета Богородица, село Бучин|Church|parish
mk-vogjani-nicholas|Saint Nicholas Church in Vogjani|Храм Свети Никола, село Воѓани|Church|parish
mk-sveta-panteleimon|Saint Panteleimon the Great Martyr Church in Sveta|Храм Свети великомаченик Пантелејмон, село Света|Church|parish
mk-sveta-peter-paul|Holy Apostles Peter and Paul Church in Sveta|Храм Свети апостоли Петар и Павле, село Света|Church|parish
mk-edinakovci-nicholas|Saint Nicholas Church in Edinakovci|Храм Свети Никола, село Единаковци|Church|parish
mk-demir-hisar-nicholas|Saint Nicholas Church in Demir Hisar|Храм Свети Никола, Демир Хисар|Church|parish
mk-strugovo-athanasius|Saint Athanasius the Great Church in Strugovo|Храм Свети Атанасиј Велики, село Стругово|Church|parish
mk-zagoriche-utovo-nicholas|Saint Nicholas Church serving Zagoriche and Utovo|Храм Свети Никола, села Загориче и Утово|Church|parish
mk-obednik-dormition|Dormition of the Most Holy Theotokos Church in Obednik|Храм Успение на Пресвета Богородица, село Обедник|Church|parish
mk-svinishta-george|Saint George the Great Martyr Church in Svinishta|Храм Свети великомаченик Георгиј, село Свињишта|Church|parish
mk-metimer-nicholas|Saint Nicholas Church in Metimer|Храм Свети Никола, село Метимер|Church|parish
mk-smilevo-george-representative|Saint George the Great Martyr Representative Church in Smilevo|Храм Свети великомаченик Георгиј - репрезентативна црква, село Смилево|Church|parish
mk-smilevo-george-cemetery|Saint George the Great Martyr Cemetery Church in Smilevo|Свети великомаченик Георгиј - гробјанска црква, село Смилево|Cemetery Church|parish
mk-slepche-nicholas|Saint Nicholas Church in Slepche|Храм Свети Никола, село Слепче|Church|parish
mk-vardino-nicholas|Saint Nicholas Church in Vardino|Храм Свети Никола, село Вардино|Church|parish
mk-vardino-constantine-helen|Saints Constantine and Helen Church in Vardino|Храм Свети цареви Константин и Елена, село Вардино|Church|parish
mk-barakovo-nativity-theotokos|Nativity of the Most Holy Theotokos Church in Barakovo|Храм Рождество на Пресвета Богородица, село Бараково|Church|parish
mk-graishte-leontius|Holy Martyr Leontius Church in Graishte|Храм Свети маченик Леонтиј, село Граиште|Church|parish
mk-belche-nicholas|Saint Nicholas Church in Belche|Храм Свети Никола, село Белче|Church|parish
mk-zhurche-dormition|Dormition of the Most Holy Theotokos Church in Zhurche|Храм Успение на Пресвета Богородица, село Журче|Church|parish
mk-sladuevo-elijah|Holy Prophet Elijah Church in Sladuevo|Храм Свети пророк Илија, село Сладуево|Church|parish
mk-pribilci-dormition|Dormition of the Most Holy Theotokos Church in Pribilci|Храм Успение на Пресвета Богородица, село Прибилци|Church|parish
mk-kutretino-suvodol-constantine-helen|Saints Constantine and Helen Church serving Kutretino and Suvodol|Храм Свети цареви Константин и Елена, села Кутретино и Суводол|Church|parish
mk-krivogashtani-nicholas|Saint Nicholas Church in Krivogashtani|Храм Свети Никола, село Кривогаштани|Church|parish
mk-krivogashtani-presentation|Presentation of the Most Holy Theotokos Church in Krivogashtani|Храм Воведение на Пресвета Богородица, село Кривогаштани|Church|parish
mk-sveto-mitrani-ascension|Ascension of Christ Church in Sveto Mitrani|Храм Вознесение Христово, село Свето Митрани|Church|parish
mk-sveto-mitrani-nicholas|Saint Nicholas Church in Sveto Mitrani|Храм Свети Никола, село Свето Митрани|Church|parish
mk-vrboec-nativity-theotokos|Nativity of the Most Holy Theotokos Church in Vrboec|Храм Рождество на Пресвета Богородица, село Врбоец|Church|parish
mk-lokveni-holy-trinity|Holy Trinity Church in Lokveni|Храм Света Троица, село Локвени|Church|parish
mk-podvis-holy-trinity|Holy Trinity Church in Podvis|Храм Света Троица, село Подвис|Church|parish
mk-vrbjani-nicholas|Saint Nicholas Church in Vrbjani|Храм Свети Никола, село Врбјани|Church|parish
mk-krivogashtani-demetrius|Saint Demetrius the Great Martyr Church in Krivogashtani|Храм Свети великомаченик Димитриј, село Кривогаштани|Church|parish
mk-krivogashtani-theodores|Holy Great Martyrs Theodore Tyro and Theodore Stratelates Church in Krivogashtani|Храм Свети великомаченик Теодор Тирон и Свети великомаченик Теодор Стратилат, село Кривогаштани|Church|parish
mk-krusheani-athanasius|Saint Athanasius the Great Church in Krusheani|Храм Свети Атанасиј Велики, село Крушеани|Church|parish
mk-krusheani-nicholas-cemetery|Saint Nicholas Cemetery Church in Krusheani|Храм Свети Никола - гробјанска црква, село Крушеани|Cemetery Church|parish
mk-slavej-elijah|Holy Prophet Elijah Church in Slavej|Храм Свети пророк Илија, село Славеј|Church|parish
mk-godivle-athanasius|Saint Athanasius the Great Church in Godivle|Храм Свети Атанасиј Велики, село Годивле|Church|parish
mk-korenica-nicholas|Saint Nicholas Church in Korenica|Храм Свети Никола, село Кореница|Church|parish
""",
    "mk-krusevo-demir-hisar", [KRUSHDEM_PARISHES],
)


KRUSHDEM_MONASTERY_ROWS = table_rows(
    """
mk-krusevo-ascension-monastery|Ascension of Christ Monastery in Krushevo|Манастир Свето Вознесение Христово, Крушево|Monastery|monastery
mk-krusevo-transfiguration-monastery|Transfiguration of Christ Monastery in Krushevo|Манастир Свето Преображение Христово, Крушево|Monastery|monastery
mk-trstenik-basil-monastery|Saint Basil the Great Monastery in Trstenik|Манастир Свети Василиј Велики, село Трстеник|Monastery|monastery
mk-arilevo-athanasius-monastery|Saint Athanasius the Great Monastery in Arilevo|Манастир Свети Атанасиј Велики, село Арилево|Monastery|monastery
mk-strugovo-anthony-monastery|Saint Anthony Monastery in Strugovo|Манастир Свети Антониј, село Стругово|Monastery|monastery
mk-smilevo-peter-paul-monastery|Holy Apostles Peter and Paul Monastery in Smilevo|Манастир Свети апостоли Петар и Павел, село Смилево|Monastery|monastery
mk-toplica-sloeshtica-nicholas-monastery|Saint Nicholas Monastery at Toplica and Sloeshtica|Манастир Свети Никола, села Топлица и Слоештица|Monastery|monastery
mk-zashle-george-monastery|Saint George the Great Martyr Monastery in Zashle|Манастир Свети великомаченик Георгиј, село Зашле|Monastery|monastery
mk-slepche-life-giving-spring-monastery|Life-giving Spring Monastery in Slepche|Манастир Живоприемен извор, село Слепче|Monastery|monastery
mk-zhurche-elijah-monastery|Holy Prophet Elijah Monastery in Zhurche|Манастир Свети пророк Илија, село Журче|Monastery|monastery
mk-kutretino-suvodol-dormition-monastery|Dormition of the Most Holy Theotokos Monastery at Kutretino and Suvodol|Манастир Успение на Пресвета Богородица, села Кутретино и Суводол|Monastery|monastery
mk-buchin-george-monastery|Saint George the Great Martyr Monastery in Buchin|Манастир Свети великомаченик Георгиј, село Бучин|Monastery|monastery
""",
    "mk-krusevo-demir-hisar", [KRUSHDEM_MONASTERIES],
)


SKOPJE_CHURCH_ROWS = table_rows(
    """
mk-skopje-center-nativity-theotokos|Nativity of the Most Holy Theotokos Church in central Skopje|Рождество на Пресвета Богородица, Центар|Church|parish
mk-skopje-center-demetrius|Saint Demetrius the Great Martyr Church in central Skopje|Свети великомаченик Димитриј, Центар|Church|parish
mk-skopje-avtokomanda-michael|Holy Archangel Michael Church in Avtokomanda|Свети архангел Михаил, Автокоманда|Church|parish
mk-skopje-madzari-savior|Holy Savior Church in Madzari|Свети Спас, Маџари|Church|parish
mk-skopje-chair-george|Saint George the Great Martyr Church in Chair|Свети великомаченик Георгиј, Чаир|Church|parish
mk-skopje-north-nicholas|Saint Nicholas Church in Skopje North|Свети Николај, Скопје Север|Church|parish
mk-butel-nativity-john|Nativity of Saint John the Baptist Church in Butel|Раѓање на свети Јован Крстител, Бутел|Church|parish
mk-vizbegovo-savior|Holy Savior Church in Vizbegovo|Свети Спас, Визбегово|Church|parish
mk-chento-george|Saint George the Great Martyr Church in Chento|Свети великомаченик Георгиј, Ченто|Church|parish
mk-stajkovci-cyril-methodius|Saints Cyril and Methodius Church in Stajkovci|Свети Кирил и Методиј, Стајковци|Church|parish
mk-smiljkovci-kyriake|Saint Kyriake Church in Smiljkovci|Света Недела, Смиљковци|Church|parish
mk-smiljkovci-forty-martyrs|Holy Forty Martyrs of Sebaste Church in Smiljkovci|Свети 40 севастиски маленици, Смиљковци|Church|parish
mk-rashtak-savior|Holy Savior Church in Rashtak|Свети Спас, Раштак|Church|parish
mk-bulachani-john-baptist|Saint John the Baptist Church in Bulachani|Свети Јован Крстител, Булачани|Church|parish
mk-creshevo-savior|Holy Savior Church in Creshevo|Свети Спас, Црешево|Church|parish
mk-viniche-elijah|Holy Prophet Elijah Church in Viniche|Свети Илија, Виниче|Church|parish
mk-gjorche-petrov-peter-paul|Holy Apostles Peter and Paul Church in Gjorche Petrov|Свети апостоли Петар и Павле, Ѓорче Петров|Church|parish
mk-orizari-athanasius|Saint Athanasius Church in Orizari|Свети Атанасиј, Оризари|Church|parish
mk-bardovci-trinity|Holy Trinity Church in Bardovci|Света Троица, Бардовци|Church|parish
mk-radishani-nicholas|Saint Nicholas Church in Radishani|Свети Николај, Радишани|Church|parish
mk-radishani-george|Saint George the Great Martyr Church in Radishani|Свети великомаченик Георгиј, Радишани|Church|parish
mk-radishani-naum|Saint Naum of Ohrid Church in Radishani|Свети Наум Охридски, Радишани|Church|parish
mk-marino-trinity|Holy Trinity Church in Marino|Света Троица, Марино|Church|parish
mk-hotel-belvi-petka-balaklija|Saint Petka and Life-giving Spring Church at Hotel Belvi|Света Петка и Источен петок - Балаклија, хотел Белви|Church|parish
mk-petrovec-george|Saint George the Great Martyr Church in Petrovec|Свети великомаченик Георгиј, Петровец|Church|parish
mk-katlanovo-kyriake|Saint Kyriake Church in Katlanovo|Света Недела, Катланово|Church|parish
mk-letevci-savior|Holy Savior Church in Letevci|Свети Спас, Летевци|Church|parish
mk-bader-athanasius|Saint Athanasius Church in Bader|Свети Атанасиј, Бадер|Church|parish
mk-ognjanci-george|Saint George Church in Ognjanci|Свети Георгиј, Огњанци|Church|parish
mk-blace-george|Saint George Church in Blace|Свети Георгиј, Блаце|Church|parish
mk-katlanovo-nicholas|Saint Nicholas Church in Katlanovo|Свети Николај, Катланово|Church|parish
mk-rzhanichino-trinity|Holy Trinity Church in Rzhanichino|Света Троица, Ржаничино|Church|parish
mk-chojlija-trinity|Holy Trinity Church in Chojlija|Света Троица, Чојлија|Church|parish
mk-kadino-elijah|Holy Prophet Elijah Church in Kadino|Свети Илија, Кадино|Church|parish
mk-bunardzhik-savior|Holy Savior Church in Bunardzhik|Свети Спас, Бунарџик|Church|parish
mk-mralino-theotokos|Church of the Theotokos in Mralino|Света Богородица, Мралино|Church|parish
mk-ajvatovci-tryphon|Saint Tryphon Church in Ajvatovci|Свети Трифун, Ајватовци|Church|parish
mk-jurumleri-peter-paul|Holy Apostles Peter and Paul Church in Jurumleri|Свети Петар и Павле, Јурумлери|Church|parish
mk-trubarevo-george|Saint George Church in Trubarevo|Свети Георгиј, Трубарево|Church|parish
mk-volkovo-athanasius|Saint Athanasius Church in Volkovo|Свети Атанасиј, Волково|Church|parish
mk-mirkovci-petka|Saint Petka Church in Mirkovci|Света Петка, Мирковци|Church|parish
mk-mirkovci-nicholas|Saint Nicholas Church in Mirkovci|Свети Николај, Мирковци|Church|parish
mk-mirkovci-mercury|Saint Mercury Church in Mirkovci|Свети Меркјури, Мирковци|Church|parish
mk-mirkovci-george|Saint George the Great Martyr Church in Mirkovci|Свети великомаченик Георгиј, Мирковци|Church|parish
mk-banjani-george|Saint George Church in Banjani|Свети Георгиј, Бањани|Church|parish
mk-gluvo-nicholas|Saint Nicholas Church in Gluvo|Свети Николај, Глуво|Church|parish
mk-gorno-orizari-petka|Saint Petka Church in Gorno Orizari|Светка Петка, Горно Оризари|Church|parish
mk-chucher-sandevo-trinity|Holy Trinity Church in Chucher Sandevo|Света Троица, Чучер Сандево|Church|parish
mk-brazda-theotokos|Church of the Theotokos in Brazda|Света Богородица, Бразда|Church|parish
mk-kuchevishte-savior|Holy Savior Church in Kuchevishte|Свети Спас, Кучевиште|Church|parish
mk-ljubanci-nicholas|Saint Nicholas Church in Ljubanci|Свети Николај, Љубанци|Church|parish
mk-ljubanci-theotokos|Church of the Theotokos in Ljubanci|Света Богородица, Љубанци|Church|parish
mk-ljuboten-nicholas|Saint Nicholas Church in Ljuboten|Свети Николај, Љуботен|Church|parish
mk-pobozhje-petka|Saint Petka Church in Pobozhje|Света Петка, Побожје|Church|parish
mk-kuchevishte-athanasius|Saint Athanasius Church in Kuchevishte|Свети Атанасиј, Кучевиште|Church|parish
mk-kuchevishte-petka|Saint Petka Church in Kuchevishte|Света Петка, Кучевиште|Church|parish
mk-kuchevishte-kyriake|Saint Kyriake Church in Kuchevishte|Света Недела, Кучевиште|Church|parish
mk-skopje-clement-cathedral|Archiepiscopal Cathedral of Saint Clement of Ohrid in central Skopje|Архиепископски соборен храм Свети Климент Охридски, Центар|Cathedral|parish
mk-kapishtec-john-baptist|Saint John the Baptist Church in Kapishtec|Свети Јован Крстител, Капиштец|Church|parish
mk-crniche-petka|Saint Petka Church in Crniche, Kisela Voda|Света Петка, Црниче, Кисела Вода|Church|parish
mk-sredno-vodno-nativity-theotokos|Nativity of the Most Holy Theotokos Church in Sredno Vodno|Рождество на Пресвета Богородица, Средно Водно|Church|parish
mk-aerodrom-elijah|Holy Prophet Elijah Church in Jane Sandanski, Aerodrom|Свети Илија, Јане Сандански, Аеродром|Church|parish
mk-michurin-three-hierarchs|Holy Three Hierarchs Church in Michurin|Свети Три Ерарси, Мичурин|Church|parish
mk-kisela-voda-george|Saint George Church in Kisela Voda|Свети Георгиј, Кисела Вода|Church|parish
mk-usje-athanasius|Saint Athanasius Church in Usje|Свети Атанасиј, Усје|Church|parish
mk-drachevo-savior|Holy Savior Church in Drachevo|Свети Спас, Драчево|Church|parish
mk-zelenikovo-gabriel|Holy Archangel Gabriel Church in Zelenikovo|Свети архангел Гаврил, Зелениково|Church|parish
mk-zelenikovo-george|Saint George Church in Zelenikovo|Свети Георгиј, Зелениково|Church|parish
mk-pakoshevo-peter-paul|Holy Apostles Peter and Paul Church in Pakoshevo|Свети Петар и Павле, Пакошево|Church|parish
mk-novo-selo-nicholas-skopje|Saint Nicholas Church in Novo Selo|Свети Николај, Ново Село|Church|parish
mk-gradovci-george|Saint George Church in Gradovci|Свети Георгиј, Градовци|Church|parish
mk-oreshani-athanasius|Saint Athanasius Church in Oreshani|Свети Атанасиј, Орешани|Church|parish
mk-morani-theotokos|Church of the Theotokos in Morani|Света Богородица, Морани|Church|parish
mk-taor-elijah|Holy Prophet Elijah Church in Taor, Zelenikovo|Свети Илија, Таор, Зелениково|Church|parish
mk-tri-krushi-petka|Saint Petka Church at Tri Krushi|Света Петка, Три Круши|Church|parish
mk-drachevo-lazarus|Raising of Lazarus Church in Drachevo|Воскресение Лазарево, Драчево|Church|parish
mk-dolno-lisiche-trinity|Holy Trinity Church in Dolno Lisiche|Света Троица, Долно Лисиче|Church|parish
mk-gorno-lisiche-peter-paul|Holy Apostles Peter and Paul Church in Gorno Lisiche|Свети апостоли Петар и Павле, Горно Лисиче|Church|parish
mk-sopishte-mina|Saint Menas Church in Sopishte|Свети Мина, Сопиште|Church|parish
mk-rakotinci-theotokos|Church of the Theotokos in Rakotinci|Света Богородица, Ракотинци|Church|parish
mk-govrlevo-nicholas|Saint Nicholas Church in Govrlevo|Свети Николај, Говрлево|Church|parish
mk-pusta-breznica-nicholas|Saint Nicholas Church in Pusta Breznica|Свети Николај, Пуста Брезница|Church|parish
mk-gorno-sonje-nicholas|Saint Nicholas Church in Gorno Sonje|Свети Николај, Горно Соње|Church|parish
mk-dolno-sonje-savior|Holy Savior Church in Dolno Sonje|Свети Спас, Долно Соње|Church|parish
mk-markova-sushica-nicholas|Saint Nicholas Church in Markova Sushica|Свети Николај, Маркова Сушица|Church|parish
mk-varvara-barbara|Holy Martyr Barbara Church in Varvara|Света маченичка Варвара, Варвара|Church|parish
mk-govrlevo-elijah|Holy Prophet Elijah Church in Govrlevo|Свети Илија, Говрлево|Church|parish
mk-dolno-nerezi-panteleimon|Saint Panteleimon Church in Dolno Nerezi|Свети Пантелејмон, Долно Нрези|Church|parish
mk-ajvatovci-peter-paul-chapel|Holy Apostles Peter and Paul Chapel in Ajvatovci|Параклис Свети Петар и Павле, Ајватовци|Chapel|parish
mk-kuchkovo-tryphon-chapel|Saint Tryphon Chapel in Kuchkovo|Параклис Свети Трифун, Кучково|Chapel|parish
mk-pelenica-mid-pentecost-chapel|Mid-Pentecost Chapel in Pelenica|Параклис Преполовение, Пеленица|Chapel|parish
mk-clinical-center-annunciation-chapel|Annunciation Chapel at the Clinical Center in Skopje|Параклис Свето Благовештение, Клинички центар|Chapel|parish
""",
    "mk-skopje", [SKOPJE_CHURCHES],
)


SKOPJE_MONASTERY_ROWS = table_rows(
    """
mk-skopje-savior-monastery|Holy Savior Monastery in central Skopje|Манастир Свети Спас, Центар|Monastery|monastery
mk-gornjani-nikita-monastery|Saint Nikita Monastery in Gornjani|Манастир Свети Никита, Горњани|Monastery|monastery
mk-kuchkovo-george-monastery|Saint George the Great Martyr Monastery in Kuchkovo|Манастир Свети великомаченик Георгиј, Кучково|Monastery|monastery
mk-ljubanci-nicholas-monastery|Saint Nicholas Monastery in Ljubanci|Манастир Свети Николај, Љубанци|Monastery|monastery
mk-kuchevishte-archangels-monastery|Holy Archangels Michael and Gabriel Monastery in Kuchevishte|Манастир Свети архангели Михаил и Гаврил, Кучевиште|Monastery|monastery
mk-krivi-dol-george-monastery|Saint George the Great Martyr Monastery in Krivi Dol|Манастир Свети великомаченик Георгиј, Криви Дол|Monastery|monastery
mk-mirkovci-chardak-elijah-monastery|Saint Elijah Chardak Monastery in Mirkovci|Манастир Свети Илија Чардак, Мирковци, Чучер Сандево|Monastery|monastery
mk-gornjani-gorni-elijah-monastery|Saint Elijah Gorni Monastery in Gornjani|Манастир Свети Илија Горни, Горњани|Monastery|monastery
mk-banjani-elijah-monastery|Holy Prophet Elijah Monastery in Banjani|Манастир Свети Илија, Бањани|Monastery|monastery
mk-banjani-annunciation-monastery|Annunciation Monastery in Banjani|Манастир Свето Благовештение, Бањани|Monastery|monastery
mk-banjani-dormition-monastery|Dormition of the Most Holy Theotokos Monastery in Banjani|Манастир Успение на Пресвета Богородица, Бањани|Monastery|monastery
mk-ljubanci-john-baptist-monastery|Saint John the Baptist Monastery in Ljubanci|Манастир Свети Јован Крстител, Љубанци|Monastery|monastery
mk-pobozhje-theotokos-monastery|Monastery of the Theotokos in Pobozhje|Манастир Света Богородица, Побожје|Monastery|monastery
mk-gluvo-athanasius-monastery|Saint Athanasius Monastery in Gluvo|Манастир Свети Атанасиј, Глуво|Monastery|monastery
mk-kozhle-theotokos-monastery|Monastery of the Theotokos in Kozhle|Манастир Света Богородица, Кожле|Monastery|monastery
mk-gorno-nerezi-panteleimon-monastery|Saint Panteleimon Monastery in Gorno Nerezi|Манастир Свети Пантелејмон, Горно Нерези|Monastery|monastery
mk-markova-sushica-demetrius-monastery|Saint Demetrius the Great Martyr Monastery in Markova Sushica|Манастир Свети великомаченик Димитриј, Маркова Сушица|Monastery|monastery
mk-matka-dormition-monastery|Dormition of the Most Holy Theotokos Monastery in Matka|Манастир Успение на Пресвета Богородица, Матка|Monastery|monastery
mk-matka-andrew-monastery|Saint Andrew Monastery in Matka|Манастир Свети Андреј, Матка|Monastery|monastery
mk-shishevo-nicholas-monastery|Saint Nicholas Monastery in Shishevo|Манастир Свети Николај, Шишево|Monastery|monastery
""",
    "mk-skopje", [SKOPJE_MONASTERIES],
)


DKE_TEMPLE_ROWS = table_rows(
    """
mk-ohrid-perivlepta|Holy Theotokos Perivlepta Church in Ohrid|Света Богородица Перивлепта, Охрид|Church|parish
mk-ohrid-holy-wisdom-cathedral|Holy Wisdom Cathedral in Ohrid|Света Софија, Охрид|Cathedral|parish
mk-ohrid-nicholas-gerakomija|Saint Nicholas Gerakomija Church in Ohrid|Свети Никола Геракомија, Охрид|Church|parish
mk-ohrid-john-kaneo|Saint John the Theologian Church at Kaneo|Свети Јован Богослов - Канео, Охрид|Church|parish
mk-ohrid-demetrius|Saint Demetrius Church in Ohrid|Свети Димитриј, Охрид|Church|parish
mk-ohrid-nativity-theotokos|Nativity of the Most Holy Theotokos Church in Ohrid|Рождество на Пресвета Богородица, Охрид|Church|parish
mk-ohrid-great-unmercenaries|Great Holy Unmercenaries Cosmas and Damian Church in Ohrid|Големи Свети Врачи - Козма и Дамјан, Охрид|Church|parish
mk-ohrid-nicholas-wonderworker|Saint Nicholas the Wonderworker Church in Ohrid|Свети Никола Чудотворец, Охрид|Church|parish
mk-ohrid-nicholas-dolna-maala|Saint Nicholas Church in Dolna Maala, Ohrid|Свети Никола - Долна Маала, Охрид|Church|parish
mk-ohrid-barbara|Saint Barbara Church in Ohrid|Света Варвара, Охрид|Church|parish
mk-ohrid-theotokos-pandanos|Holy Theotokos Pandanos Church in Ohrid|Света Богородица Панданос, Охрид|Church|parish
mk-ohrid-little-unmercenaries|Little Holy Unmercenaries Cosmas and Damian Church in Ohrid|Мали Свети Врачи - Козма и Дамјан, Охрид|Church|parish
mk-ohrid-nicholas-bolnichki|Saint Nicholas Bolnichki Church in Ohrid|Свети Никола Болнички, Охрид|Church|parish
mk-ohrid-theotokos-bolnichka|Holy Theotokos Bolnichka Church in Ohrid|Света Богородица Болничка, Охрид|Church|parish
mk-ohrid-little-clement|Little Saint Clement of Ohrid Church in Ohrid|Свети Климент Охридски - Мал Свети Климент, Охрид|Church|parish
mk-ohrid-constantine-helen|Saints Constantine and Helen Church in Ohrid|Свети Константин и Елена, Охрид|Church|parish
mk-ohrid-theotokos-chelnica|Holy Theotokos Chelnica Church in Ohrid|Света Богородица - Челница, Охрид|Church|parish
mk-ohrid-kamensko-dormition|Dormition of the Most Holy Theotokos Church at Kamensko, Ohrid|Успение на Пресвета Богородица - Каменско, Охрид|Church|parish
mk-ohrid-george|Saint George the Great Martyr Church in Ohrid|Свети Великомаченик Георгиј, Охрид|Church|parish
mk-ohrid-radojca-trinity|Holy Trinity Church in Radojca Novichikj, Ohrid|Света Троица, населба Радојца Новичиќ, Охрид|Church|parish
mk-velgoshti-panteleimon|Saint Panteleimon Church in Velgoshti|Свети Пантелејмон, Велгошти|Church|parish
mk-peshtani-unmercenaries|Holy Unmercenaries Cosmas and Damian Church in Peshtani|Свети безсребреници Кузман и Дамјан, Пештани|Church|parish
mk-kicevo-peter-paul|Holy Apostles Peter and Paul Church in Kichevo|Свети апостоли Петар и Павле, Кичево|Church|parish
mk-struga-george|Saint George the Great Martyr Church in Struga|Свети великомаченик Ѓорѓи, Струга|Church|parish
mk-vevchani-nicholas|Saint Nicholas Church in Vevchani|Свети Никола, Вевчани|Church|parish
""",
    "mk-debar-kicevo", [DKE_TEMPLES_1, DKE_TEMPLES_2, DKE_CONTACT],
)


DKE_MONASTERY_ROWS = table_rows(
    """
mk-bigorski-john-baptist-monastery|Saint John the Baptist Bigorski Monastery|Манастир Свети Јован Крстител - Бигорски|Monastery|monastery
mk-knezhino-george-monastery|Saint George Monastery in Knezhino, Kichevo|Манастир Свети Георгиј - Кнежино, Кичевско|Monastery|monastery
mk-plaoshnik-clement-panteleimon-monastery|Saints Clement and Panteleimon Monastery at Plaoshnik|Манастир Свети Климент и Пантелејмон - Плаошник|Monastery|monastery
mk-gorni-manastirec-nativity-monastery|Nativity of the Most Holy Theotokos Monastery in Gorni Manastirec|Манастир Рождество на Пресвета Богородица - Горни Манастирец, Македонски Брод|Monastery|monastery
mk-rajchica-george-monastery|Saint George the Victorious Monastery in Rajchica|Манастир Свети Георгиј Победоносец - Рајчица|Monastery|monastery
mk-leshani-all-saints-monastery|All Saints Monastery in Leshani|Манастир Сите Светии - Си Свети - Лешани, Охридско|Monastery|monastery
mk-ohrid-naum-monastery|Saint Naum of Ohrid Monastery in Ohrid|Манастир Свети Наум Охридски - Охрид|Monastery|monastery
mk-ohrid-stephen-monastery|Saint Stephen Monastery in Ohrid|Манастир Свети Стефан - Охрид|Monastery|monastery
mk-ohrid-zaum-theotokos-monastery|Holy Theotokos Zaum Monastery in Ohrid|Манастир Света Богородица Заумска - Охрид|Monastery|monastery
mk-kicevo-prechista-monastery|Holy Theotokos Prechista Monastery in Kichevo|Манастир Света Богородица Пречиста - Кичево|Monastery|monastery
mk-ohrid-erasmus-monastery|Saint Erasmus of Ohrid Monastery in Ohrid|Манастир Свети Еразмо Охридски - Охрид|Monastery|monastery
mk-velgoshti-petka-monastery|Saint Petka Monastery in Velgoshti|Манастир Света Петка - Велгошти, Охридско|Monastery|monastery
mk-gorno-lakocerej-ascension-monastery|Ascension of Christ and Holy Savior Monastery in Gorno Lakocerej|Манастир Вознесение Христово - Свети Спас - Горно Лакочереј, Охридско|Monastery|monastery
""",
    "mk-debar-kicevo", [DKE_MONASTERIES_1, DKE_MONASTERIES_2],
)


KOE_ROWS = table_rows(
    """
mk-koe-kumanovo-kratovo-deanery|Kumanovo and Kratovo Deanery|Кумановско-кратовско архиерејско намесништво|Deanery|diocese
mk-koe-kriva-palanka-deanery|Kriva Palanka Deanery|Кривопаланечко архиерејско намесништво|Deanery|diocese
mk-kumanovo-first-parish|First Parish of Kumanovo|Прва парохија, Куманово|Parish|parish
mk-kumanovo-second-parish|Second Parish of Kumanovo|Втора парохија, Куманово|Parish|parish
mk-kumanovo-third-parish|Third Parish of Kumanovo|Трета парохија, Куманово|Parish|parish
mk-kumanovo-fourth-parish|Fourth Parish of Kumanovo|Четврта парохија, Куманово|Parish|parish
mk-kumanovo-fifth-parish|Fifth Parish of Kumanovo|Петта парохија, Куманово|Parish|parish
mk-kumanovo-sixth-parish|Sixth Parish of Kumanovo|Шеста парохија, Куманово|Parish|parish
mk-kumanovo-seventh-parish|Seventh Parish of Kumanovo|Седма парохија, Куманово|Parish|parish
mk-kumanovo-eighth-parish|Eighth Parish of Kumanovo|Осма парохија, Куманово|Parish|parish
mk-kumanovo-ninth-parish|Ninth Parish of Kumanovo|Деветта парохија, Куманово|Parish|parish
mk-kumanovo-tenth-parish|Tenth Parish of Kumanovo|Десетта парохија, Куманово|Parish|parish
mk-kumanovo-eleventh-parish|Eleventh Parish of Kumanovo|Единаесетта парохија, Куманово|Parish|parish
mk-kumanovo-twelfth-parish|Twelfth Parish of Kumanovo|Дванаесетта парохија, Куманово|Parish|parish
mk-kumanovo-thirteenth-parish|Thirteenth Parish of Kumanovo|Тринаесетта парохија, Куманово|Parish|parish
mk-kumanovo-fourteenth-parish|Fourteenth Parish of Kumanovo|Четиринаесетта парохија, Куманово|Parish|parish
mk-kumanovo-fifteenth-parish|Fifteenth Parish of Kumanovo|Петнаесетта парохија, Куманово|Parish|parish
mk-kumanovo-sixteenth-parish|Sixteenth Parish of Kumanovo|Шеснаесетта парохија, Куманово|Parish|parish
mk-karpino-zheglane-parish|Karpino and Zheglane Parish|Карпинско-жегљанска парохија|Parish|parish
mk-staro-nagorichane-parish|Staro Nagorichane Parish|Старонагоричка парохија|Parish|parish
mk-mlado-nagorichane-parish|Mlado Nagorichane Parish|Младонагоричка парохија|Parish|parish
mk-orashac-parish|Orashac Parish|Орашачка парохија|Parish|parish
mk-tabanovce-parish|Tabanovce Parish|Табановачка парохија|Parish|parish
mk-pchinja-parish|Pchinja Parish|Пчињска парохија|Parish|parish
mk-klechovce-parish|Klechovce Parish|Клечовска парохија|Parish|parish
mk-kumanovo-nicholas-cathedral|Saint Nicholas Metropolitan Cathedral in Kumanovo|Митрополитски соборен храм Свети Никола, Куманово|Cathedral|parish
mk-osogovo-joachim-monastery|Saint Joachim of Osogovo Monastery|Манастир Свети Јоаким Осоговски|Monastery|monastery
mk-karpino-presentation-monastery|Karpino Presentation of the Most Holy Theotokos Monastery|Карпински Воведенски манастир|Monastery|monastery
mk-staro-nagorichane-george-monastery|Saint George the Great Martyr Monastery in Staro Nagorichane|Манастир Свети великомаченик Георгиј - Старо Нагоричане|Monastery|monastery
mk-psacha-nicholas-monastery|Saint Nicholas the Wonderworker Monastery in Psacha|Манастир Свети Николај Чудотворец - Псача|Monastery|monastery
""",
    "mk-kumanovo-osogovo", [KOE_ROSTER],
)


TGE_ROWS = table_rows(
    """
mk-tetovo-petka-kyriake|Saint Petka and Saint Kyriake Church in Tetovo|Црква Свети Петка и Света Недела, Тетово|Church|parish
mk-tetovo-demetrius|Saint Demetrius Church in Tetovo|Црква Свети Димитриј, Тетово|Church|parish
mk-tetovo-theotokos|Church of the Theotokos in Tetovo|Црква Света Богородица, Тетово|Church|parish
mk-tetovo-athanasius|Saint Athanasius Church in Tetovo|Црква Свети Атанасиј, Тетово|Church|parish
mk-gostivar-petka|Saint Petka Church in Gostivar|Црква Света Петка, Гостивар|Church|parish
mk-gostivar-demetrius|Saint Demetrius Church in Gostivar|Црква Свети Димитрија, Гостивар|Church|parish
""",
    "mk-tetovo-gostivar", [TGE_ROSTER],
)


BREGALNICA_ROWS = table_rows(
    """
mk-bregalnica-stip-deanery|Stip Deanery|Штипско архиерејско намесништво|Deanery|diocese
mk-bregalnica-kochani-deanery|Kochani Deanery|Кочанско архиерејско намесништво|Deanery|diocese
mk-bregalnica-radovish-deanery|Radovish Deanery|Радовишко архиерејско намесништво|Deanery|diocese
mk-bregalnica-vinica-deanery|Vinica Deanery|Виничко архиерејско намесништво|Deanery|diocese
mk-krupishte-lakavica-parish|Krupishte and Lakavica Parish|Крупишко-лакавичка парохија|Parish|parish
mk-karbin-parish|Karbin Parish|Карбинска парохија|Parish|parish
mk-orizari-parish-bregalnica|Orizari Parish|Оризари|Parish|parish
mk-obleshevo-parish|Obleshevo Parish|Облешево|Parish|parish
mk-zrnovci-parish|Zrnovci Parish|Зрновци|Parish|parish
mk-sokolarci-spanchevo-parish|Sokolarci and Spanchevo Parish|Соколарци и Спанчево|Parish|parish
mk-grdovci-parish|Grdovci Parish|Грдовци|Parish|parish
mk-injevo-konche-parish|Injevo and Konche Parish|Ињевско-конченска парохија|Parish|parish
mk-voislavci-parish|Voislavci Parish|Воиславска парохија|Parish|parish
mk-podaresh-parish|Podaresh Parish|Подарешка парохија|Parish|parish
mk-stip-nicholas-cathedral|Saint Nicholas Cathedral in Stip|Соборен храм Свети Николај, Штип|Cathedral|parish
mk-stip-clement|Saint Clement of Ohrid Church in Stip|Храм Свети Климент Охридски, Штип|Church|parish
mk-stip-petka|Saint Petka Church in Stip|Храм Света Петка, Штип|Church|parish
mk-novo-selo-dormition-stip|Dormition of the Most Holy Theotokos Church in Novo Selo, Stip|Храм Успение на Пресвета Богородица, Ново Село, Штип|Church|parish
mk-sveti-nikole-lydia|Saint Lydia of Macedonia Church in Sveti Nikole|Храм Света Лидија Македонска, Свети Николе|Church|parish
mk-radovish-elijah|Holy Prophet Elijah Church in Radovish|Храм Свети пророк Илија, Радовиш|Church|parish
""",
    "mk-bregalnica", [BREGALNICA_DEANERIES],
)

for item in BREGALNICA_ROWS:
    if item["id"].startswith("mk-stip-") or item["id"] in {
        "mk-krupishte-lakavica-parish", "mk-karbin-parish",
        "mk-sveti-nikole-lydia", "mk-novo-selo-dormition-stip",
    }:
        item["sources"] = [BREGALNICA_STIP]
    elif item["id"] in {
        "mk-orizari-parish-bregalnica", "mk-obleshevo-parish",
        "mk-zrnovci-parish", "mk-sokolarci-spanchevo-parish",
        "mk-grdovci-parish",
    }:
        item["sources"] = [BREGALNICA_KOCANI]
    elif item["id"] in {
        "mk-injevo-konche-parish", "mk-voislavci-parish",
        "mk-podaresh-parish", "mk-radovish-elijah",
    }:
        item["sources"] = [BREGALNICA_RADOVIS]
    elif item["id"] == "mk-bregalnica-vinica-deanery":
        item["sources"] = [BREGALNICA_VINICA]


STRUMICA_ROWS = table_rows(
    """
mk-strumica-fifteen-martyrs-monastery|Holy Fifteen Hieromartyrs of Tiberiopolis Monastery in Strumica|Манастир Свети Петнаесет Тиверополски свештено-маченици, Струмица|Monastery|monastery
mk-strumica-elijah-monastery|Holy Prophet Elijah Monastery in Strumica|Манастир Свети Илија, Струмица|Monastery|monastery
mk-veljusa-eleusa-monastery|Most Holy Theotokos Eleusa Monastery in Veljusa|Манастир Пресвета Богородица Елеуса, село Вељуса|Monastery|monastery
mk-vodocha-leontius-monastery|Protection of the Most Holy Theotokos and Saint Leontius Monastery in Vodocha|Манастир Покров на Пресвета Богородица и Свети Леонтиј, село Водоча|Monastery|monastery
mk-star-dojran-parthenius-monastery|Saint Parthenius Zograf Monastery in Star Dojran|Манастир Свети Партениј Зографски, Стар Дојран|Monastery|monastery
mk-bansko-forty-martyrs-monastery|Holy Forty Martyrs Monastery in Bansko|Манастир Свети 40 маченици, село Банско|Monastery|monastery
""",
    "mk-strumica", [MOC_MONASTERIES],
)

for item in STRUMICA_ROWS:
    if item["id"] == "mk-vodocha-leontius-monastery":
        item["sources"] = [MOC_MONASTERIES, TIVERIOPOL_VODOCHA]


PRESPA_ROWS = table_rows(
    """
mk-bitola-demetrius-cathedral|Saint Demetrius Cathedral in Bitola|Соборен храм Свети Димитриј, Битола|Cathedral|parish
mk-bitola-cathedral-first-parish|First Parish at Saint Demetrius Cathedral in Bitola|Прва парохија при Соборниот храм Свети Димитриј, Битола|Parish|parish
mk-bitola-cathedral-second-parish|Second Parish at Saint Demetrius Cathedral in Bitola|Втора парохија при Соборниот храм Свети Димитриј, Битола|Parish|parish
mk-bitola-cathedral-third-parish|Third Parish at Saint Demetrius Cathedral in Bitola|Трета парохија при Соборниот храм Свети Димитриј, Битола|Parish|parish
mk-bitola-cathedral-fourth-parish|Fourth Parish at Saint Demetrius Cathedral in Bitola|Четврта парохија при Соборниот храм Свети Димитриј, Битола|Parish|parish
""",
    "mk-prespa-pelagonia", [PPPE_BITOLA, SPC_BITOLA],
)


BREGALNICA_ACTIVE_MONASTERY_ROWS = table_rows(
    """
mk-lesnovo-archangel-michael-gabriel-monastery|Holy Archangel Michael and Saint Gabriel of Lesnovo Monastery in Lesnovo|Манастир Свети Архангел Михаил и Свети Гаврил Лесновски, село Лесново|Monastery|monastery
mk-pantelej-panteleimon-monastery|Saint Panteleimon Monastery in Pantelej, Kochani|Манастир Свети Пантелејмон, село Пантелеј, Кочанско|Monastery|monastery
mk-berovo-archangel-michael-monastery|Holy Archangel Michael Monastery in Berovo|Манастир Свети Архангел Михаил, Берово|Monastery|monastery
mk-oraovica-george-monastery|Saint George the Victorious Monastery in Oraovica|Манастир Свети Ѓорѓи Победоносец, Ораовица, Радовишко|Monastery|monastery
mk-stip-kyriake-monastery|Saint Kyriake Monastery in Stip|Манастир Света Недела, Штип|Monastery|monastery
mk-djurishte-theotokos-monastery|Holy Theotokos Monastery at Djurishte|Манастир Света Богородица, Ѓуриште, Светиниколско|Monastery|monastery
mk-probishtip-elijah-monastery|Holy Prophet Elijah Monastery in Probishtip|Манастир Свети Илија, Пробиштип|Monastery|monastery
mk-zletovo-spyridon-monastery|Saint Spyridon Monastery in Zletovo|Манастир Свети Спиридон, Злетово|Monastery|monastery
""",
    "mk-bregalnica", [MOC_MONASTERIES],
)
for item in BREGALNICA_ACTIVE_MONASTERY_ROWS:
    if item["id"] == "mk-lesnovo-archangel-michael-gabriel-monastery":
        item["sources"] = [MOC_MONASTERIES, "https://www.m-p-c.org/?p=3741"]


BREGALNICA_NEWS_MONASTERY_ROWS = [
    row(
        "mk-orizari-dobra-voda-life-giving-spring-monastery",
        "mk-bregalnica",
        "Life-giving Spring of the Most Holy Theotokos Monastery at "
        "Dobra Voda in Orizari",
        "Манастир Пресвета Богородица - Источен Петок, Балаклија, "
        "Добра Вода, село Оризари, Кочанско",
        "Monastery", "monastery", [BREGALNICA_NEWS_5],
    ),
    row(
        "mk-ponikva-basil-monastery", "mk-bregalnica",
        "Saint Basil the Great Monastery at Ponikva",
        "Манастир Свети Василиј Велики, Пониква, Кочанско",
        "Monastery", "monastery", [BREGALNICA_NEWS_5],
    ),
    row(
        "mk-zletovo-marena-life-giving-spring-monastery",
        "mk-bregalnica",
        "Life-giving Spring of the Most Holy Theotokos Monastery at "
        "Marena in Zletovo",
        "Манастир Пресвета Богородица - Животоносен извор, Марена, "
        "село Злетово",
        "Monastery", "monastery",
        [BREGALNICA_NEWS_3, BREGALNICA_NEWS_2],
    ),
    row(
        "mk-blatec-george-monastery", "mk-bregalnica",
        "Saint George the Great-Martyr Monastery in Blatec",
        "Манастир Свети великомаченик Георгиј, село Блатец, Виничко",
        "Monastery", "monastery", [BREGALNICA_NEWS_5],
    ),
]


PRESPA_ACTIVE_MONASTERY_ROWS = table_rows(
    """
mk-novaci-nativity-theotokos-monastery|Nativity of the Most Holy Theotokos Monastery in Novaci|Манастир Рождество на Пресвета Богородица, село Новаци|Monastery|monastery
mk-zrze-transfiguration-monastery|Transfiguration of Christ Monastery in Zrze|Манастир Преображение Господово, село Зрзе|Monastery|monastery
mk-kurbinovo-george-monastery|Saint George the Victorious Monastery in Kurbinovo|Манастир Свети Ѓорѓи Победоносец, Курбиново, Преспа|Monastery|monastery
mk-slivnica-nativity-theotokos-monastery|Nativity of the Most Holy Theotokos Monastery in Slivnica|Манастир Рождество на Пресвета Богородица, Сливница, Преспа|Monastery|monastery
mk-varosh-nicholas-monastery|Saint Nicholas Monastery in Varosh, Prilep|Манастир Свети Никола, Варош, Прилепско|Monastery|monastery
mk-treskavec-dormition-monastery|Dormition of the Most Holy Theotokos Treskavec Monastery|Манастир Успение на Пресвета Богородица - Трескавец, Прилепско|Monastery|monastery
mk-crnec-peter-paul-monastery|Holy Apostles Peter and Paul Monastery in Crnec|Манастир Свети апостоли Петар и Павле, село Црнеец|Monastery|monastery
""",
    "mk-prespa-pelagonia", [MOC_MONASTERIES],
)
for item in PRESPA_ACTIVE_MONASTERY_ROWS:
    if item["id"] == "mk-crnec-peter-paul-monastery":
        item["sources"] = [
            MOC_MONASTERIES,
            "https://www.pppe.mk/2023/"
            "sveti-apostoli-petar-i-pavle-praznichna-vecherna-"
            "bogosluzhba-vo-manastirot-sveti-apostoli-petar-i-pavle-"
            "vo-tsrneets-2/",
        ]

PRESPA_NEWS_MONASTERY_ROWS = [
    row(
        "mk-mariovo-manastir-nicholas-monastery",
        "mk-prespa-pelagonia",
        "Saint Nicholas Monastery in Manastir, Mariovo",
        "Манастир Свети Никола, село Манастир, Мариово",
        "Monastery", "monastery", [BREGALNICA_NEWS_2],
    ),
]


POVARDARIE_ACTIVE_MONASTERY_ROWS = [
    row(
        "mk-sermenin-elijah-monastery", "mk-povardarie",
        "Holy Prophet Elijah Monastery in Sermenin",
        "Манастир Свети пророк Илија, Серменин",
        "Monastery", "monastery",
        [
            MOC_MONASTERIES,
            "https://www.povardarska-eparhija.org.mk/pe//index.php?"
            "Itemid=32&id=1482&option=com_content&task=view",
        ],
    ),
]


TGE_ACTIVE_MONASTERY_ROWS = [
    row(
        "mk-leshok-athanasius-dormition-monastery", "mk-tetovo-gostivar",
        "Saint Athanasius the Great and Dormition of the Most Holy "
        "Theotokos Leshok Monastery",
        "Лешочки манастир Свети Атанасиј Велики и Успение на "
        "Пресвета Богородица, Лешок",
        "Monastery", "monastery",
        [
            "https://tge.mk/product/prepodobniot-kiril-leshochki",
            "https://tge.mk/vecerna-bogosluzba-vo-lesockiot-manastir-na-"
            "praznikot-uspenie-na-presveta-bogorodica",
        ],
    ),
]


POVARDARIE_HIERARCHY_ROWS = (
    table_rows(
        """
mk-povardarie-gevgelija-deanery|Gevgelija Deanery|Гевгелиско архиерејско намесништво|Deanery|diocese
mk-bogdanci-parish|Bogdanci Parish|Богданска парохија|Parish|parish
mk-negorci-parish|Negorci Parish|Негорска парохија|Parish|parish
mk-valandovo-parish|Valandovo Parish|Валандовска парохија|Parish|parish
mk-miravci-parish|Miravci Parish|Миравска парохија|Parish|parish
mk-pirava-parish|Pirava Parish|Пиравска парохија|Parish|parish
mk-stojakovo-parish|Stojakovo Parish|Стојаковска парохија|Parish|parish
""",
        "mk-povardarie", [POVARDARIE_CATEGORY, POVARDARIE_GEVGELIJA],
    )
    + table_rows(
        """
mk-povardarie-veles-deanery|Veles Deanery|Велешко архиерејско намесништво|Deanery|diocese
mk-bashino-selo-parish|Bashino Selo Parish|Башиноселска парохија|Parish|parish
mk-karatmanovo-lozovo-parish|Karatmanovo and Lozovo Parish|Каратмановско-лозовска парохија|Parish|parish
mk-gradsko-parish|Gradsko Parish|Градска парохија|Parish|parish
mk-izvor-parish|Izvor Parish|Изворска парохија|Parish|parish
mk-bogomila-parish|Bogomila Parish|Богомилска парохија|Parish|parish
mk-chashka-parish|Chashka Parish|Чашка парохија|Parish|parish
""",
        "mk-povardarie", [POVARDARIE_CATEGORY, POVARDARIE_VELES],
    )
    + table_rows(
        """
mk-povardarie-kavadarci-deanery|Kavadarci Deanery|Кавадаречко архиерејско намесништво|Deanery|diocese
mk-vatasha-parish|Vatasha Parish|Ваташка парохија|Parish|parish
mk-rosoman-parish|Rosoman Parish|Росоманска парохија|Parish|parish
mk-demir-kapija-parish|Demir Kapija Parish|Демиркаписка парохија|Parish|parish
mk-timjanik-parish|Timjanik Parish|Тимјаничка парохија|Parish|parish
mk-marena-parish|Marena Parish|Маренска парохија|Parish|parish
""",
        "mk-povardarie", [POVARDARIE_CATEGORY, POVARDARIE_KAVADARCI],
    )
)


POVARDARIE_GEVGELIJA_ROWS = (
    table_rows(
        """
mk-gevgelija-ascension|Ascension of Christ and Holy Savior Church in Gevgelija|Црква Вознесение Христово - Свети Спас, Гевгелија|Church|parish
mk-gevgelija-cyril-methodius|Saints Cyril and Methodius Church in Gevgelija|Црква Свети Кирил и Методиј, Гевгелија|Church|parish
mk-moin-archangel-michael|Holy Archangel Michael Church in Moin|Црква Свети Архангел Михаил, Моин|Church|parish
mk-mrzenci-constantine-helen|Saints Constantine and Helen Church in Mrzenci|Црква Свети Константин и Елена, Мрзенци|Church|parish
""",
        "mk-povardarie", [povardarie_article(367), POVARDARIE_GEVGELIJA],
    )
    + table_rows(
        """
mk-negorci-athanasius|Saint Athanasius the Great Church in Negorci|Црква Свети Атанасиј Велики, Негорци|Church|parish
mk-prdejci-petka|Saint Petka Church in Prdejci|Црква Света Петка, Прдејци|Church|parish
mk-smokvica-demetrius|Saint Demetrius Church in Smokvica|Црква Свети Димитриј, Смоквица|Church|parish
mk-kovanec-demetrius|Saint Demetrius Church in Kovanec|Црква Свети Димитриј, Кованец|Church|parish
mk-sermenin-george|Saint George Church in Sermenin|Црква Свети Ѓорѓи, Серменин|Church|parish
""",
        "mk-povardarie", [povardarie_article(365), POVARDARIE_GEVGELIJA],
    )
    + table_rows(
        """
mk-bogdanci-athanasius|Saint Athanasius Church in Bogdanci|Црква Свети Атанасиј, Богданци|Church|parish
mk-gjavoto-dormition|Dormition of the Most Holy Theotokos Church in Gjavoto|Црква Успение на Пресвета Богородица, Ѓавото|Church|parish
""",
        "mk-povardarie", [povardarie_article(366), POVARDARIE_GEVGELIJA],
    )
    + table_rows(
        """
mk-valandovo-george-monastery|Saint George Monastery in Valandovo|Манастир Свети Ѓорѓи, Валандово|Monastery|monastery
mk-valandovo-demetrius|Saint Demetrius Church in Valandovo|Црква Свети Димитриј, Валандово|Church|parish
mk-brajkovci-george|Saint George Church in Brajkovci|Црква Свети Ѓорѓи, Брајковци|Church|parish
mk-balinci-demetrius|Saint Demetrius Church in Balinci|Црква Свети Димитриј, Балинци|Church|parish
mk-marvinci-petka|Saint Petka Church in Marvinci|Црква Света Петка, Марвинци|Church|parish
mk-grchishte-archangel-michael|Holy Archangel Michael Church in Grchishte|Црква Свети Архангел Михаил, Грчиште|Church|parish
mk-gradec-demetrius|Saint Demetrius Church in Gradec|Црква Свети Димитриј, Градец|Church|parish
mk-gradec-athanasius-monastery|Saint Athanasius Monastery in Gradec|Манастир Свети Атанасиј, Градец|Monastery|monastery
""",
        "mk-povardarie", [povardarie_article(364), POVARDARIE_GEVGELIJA],
    )
    + table_rows(
        """
mk-miravci-constantine-helen|Saints Constantine and Helen Church in Miravci|Црква Свети Константин и Елена, Миравци|Church|parish
mk-davidovo-nativity-theotokos|Nativity of the Most Holy Theotokos Church in Davidovo|Црква Рождество на Пресвета Богородица, Давидово|Church|parish
mk-petrovo-ascension|Ascension of Christ Church in Petrovo|Црква Вознесение Христово, Петрово|Church|parish
mk-miletkovo-petka|Saint Petka Church in Miletkovo|Црква Света Петка, Милетково|Church|parish
mk-gabrovo-athanasius|Saint Athanasius the Great Church in Gabrovo|Црква Свети Атанасиј Велики, Габрово|Church|parish
mk-davidovo-elijah-monastery|Saint Elijah Monastery in Davidovo|Манастир Свети Илија, Давидово|Monastery|monastery
""",
        "mk-povardarie", [povardarie_article(363), POVARDARIE_GEVGELIJA],
    )
    + table_rows(
        """
mk-pirava-george|Saint George Church in Pirava|Црква Свети Ѓорѓи, Пирава|Church|parish
mk-josifovo-dormition|Dormition of the Most Holy Theotokos Church in Josifovo|Црква Успение на Пресвета Богородица, Јосифово|Church|parish
mk-udovo-athanasius|Saint Athanasius the Great Church in Udovo|Црква Свети Атанасиј Велики, Удово|Church|parish
""",
        "mk-povardarie", [povardarie_article(362), POVARDARIE_GEVGELIJA],
    )
    + table_rows(
        """
mk-stojakovo-kyriake|Saint Kyriake Church in Stojakovo|Црква Света Недела, Стојаково|Church|parish
mk-bogorodica-nativity-theotokos|Nativity of the Most Holy Theotokos Church in Bogorodica|Црква Рождество на Пресвета Богородица, Богородица|Church|parish
""",
        "mk-povardarie", [povardarie_article(361), POVARDARIE_GEVGELIJA],
    )
)


POVARDARIE_VELES_ROWS = (
    table_rows(
        """
mk-veles-panteleimon-cathedral|Holy Great-Martyr Panteleimon Cathedral in Veles|Соборен храм Свети великомаченик Пантелејмон, Велес|Cathedral|parish
mk-veles-panteleimon-demetrius-chapel|Saint Demetrius Chapel in Holy Great-Martyr Panteleimon Cathedral|Параклис Свети Димитриј во Соборниот храм Свети великомаченик Пантелејмон, Велес|Chapel|parish
mk-veles-panteleimon-menas-chapel|Saint Menas Chapel in Holy Great-Martyr Panteleimon Cathedral|Параклис Свети Мина во Соборниот храм Свети великомаченик Пантелејмон, Велес|Chapel|parish
mk-veles-dormition|Dormition of the Most Holy Theotokos Church in Veles|Црква Успение на Пресвета Богородица, Велес|Church|parish
mk-veles-ascension|Ascension of Christ and Holy Savior Church in Veles|Црква Вознесение Христово - Свети Спас, Велес|Church|parish
mk-veles-john-baptist|Saint John the Baptist Church in Veles|Црква Свети Јован Крстител, Велес|Church|parish
mk-veles-cyril-methodius|Saints Cyril and Methodius Church in Veles|Црква Свети Кирил и Методиј, Велес|Church|parish
mk-veles-cosmas-damian-hospital|Saints Cosmas and Damian Hospital Church in Veles|Болнички храм Свети Козма и Дамјан, Велес|Hospital Church|parish
mk-veles-george-chapel|Saint George Chapel in Veles|Параклис Свети Ѓорѓи, Велес|Chapel|parish
mk-veles-gabriel-velika-chapel|Saint Gabriel of Velika Chapel in Veles|Параклис Свети Гаврил Велички, Велес|Chapel|parish
mk-veles-naum-ohrid-chapel|Saint Naum of Ohrid Chapel in Veles|Параклис Свети Наум Охридски, Велес|Chapel|parish
mk-veles-elijah-ridot-monastery|Saint Elijah at Ridot Monastery in Veles|Манастир Свети Илија - Ридот, Велес|Monastery|monastery
mk-veles-demetrius-monastery|Holy Great-Martyr Demetrius Monastery in Veles|Манастир Свети великомаченик Димитриј, Велес|Monastery|monastery
mk-veles-petka|Saint Petka Church in Veles|Црква Света Петка, Велес|Church|parish
mk-veles-nicholas-chapel|Saint Nicholas Chapel in Veles|Параклис Свети Никола, Велес|Chapel|parish
mk-veles-john-chapel|Saint John Chapel in Veles|Параклис Свети Јован, Велес|Chapel|parish
mk-veles-kyriake-chapel|Saint Kyriake Chapel in Veles|Параклис Света Недела, Велес|Chapel|parish
mk-veles-anna-chapel|Saint Anna Chapel in Veles|Параклис Света Ана, Велес|Chapel|parish
mk-otovica-george-victorious|Saint George the Victorious Church in Otovica|Црква Свети Георгиј Победоносец, Отовица|Church|parish
""",
        "mk-povardarie", [povardarie_article(35, 46), povardarie_article(47)],
    )
    + table_rows(
        """
mk-bashino-selo-nicholas|Saint Nicholas Church in Bashino Selo|Црква Свети Никола, Башино Село|Church|parish
mk-karatmanovo-protection-theotokos|Protection of the Most Holy Theotokos Church in Karatmanovo|Црква Покров на Пресвета Богородица, Каратманово|Church|parish
mk-novachani-athanasius|Saint Athanasius Church in Novachani|Црква Свети Атанасиј, Новачани|Church|parish
mk-karabunishte-elijah-monastery|Saint Elijah Monastery in Karabunishte|Манастир Свети Илија, Карабуниште|Monastery|monastery
mk-vetersko-john-baptist-monastery|Saint John the Baptist Monastery in Vetersko|Манастир Свети Јован Крстител, Ветерско|Monastery|monastery
""",
        "mk-povardarie", [povardarie_article(382), POVARDARIE_VELES],
    )
    + table_rows(
        """
mk-gradsko-george|Saint George Church in Gradsko|Црква Свети Ѓорѓи, Градско|Church|parish
mk-ulanci-nicholas|Saint Nicholas Church in Ulanci|Црква Свети Никола, Уланци|Church|parish
mk-nogaevci-ascension|Ascension of Christ Church in Nogaevci|Црква Вознесение Христово, Ногаевци|Church|parish
mk-dolno-chichevo-athanasius|Saint Athanasius Church in Dolno Chichevo|Црква Свети Атанасиј, Долно Чичево|Church|parish
mk-podles-trinity|Holy Trinity Church in Podles|Црква Света Троица, Подлес|Church|parish
mk-skachinci-trinity|Holy Trinity Church in Skachinci|Црква Света Троица, Скачинци|Church|parish
mk-svekjani-constantine-helen|Saints Constantine and Helen Church in Svekjani|Црква Свети Константин и Елена, Свеќани|Church|parish
mk-chichevo-archangel-michael-monastery|Holy Archangel Michael Monastery in Chichevo|Манастир Свети Архангел Михаил, Чичево|Monastery|monastery
""",
        "mk-povardarie", [povardarie_article(381), POVARDARIE_VELES],
    )
    + table_rows(
        """
mk-bogomila-athanasius|Saint Athanasius Church in Bogomila|Црква Свети Атанасиј, Богомила|Church|parish
mk-oreshe-dormition|Dormition of the Most Holy Theotokos Church in Oreshe|Црква Успение на Пресвета Богородица, Ореше|Church|parish
mk-nezhilovo-stephen|Saint Stephen Church in Nezhilovo|Црква Свети Стефан, Нежилово|Church|parish
mk-teovo-athanasius|Saint Athanasius Church in Teovo|Црква Свети Атанасиј, Теово|Church|parish
mk-martolci-george|Saint George Church in Martolci|Црква Свети Ѓорѓи, Мартолци|Church|parish
mk-papradishte-peter-paul|Saints Peter and Paul Church in Papradishte|Црква Свети Петар и Павле, Папрадиште|Church|parish
mk-omorani-constantine-helen|Saints Constantine and Helen Church in Omorani|Црква Свети Константин и Елена, Оморани|Church|parish
mk-oraov-dol-savior|Holy Savior Church in Oraov Dol|Црква Свети Спас, Ораов Дол|Church|parish
mk-mokreni-nicholas|Saint Nicholas Church in Mokreni|Црква Свети Никола, Мокрени|Church|parish
mk-kapinovo-elijah|Saint Elijah Church in Kapinovo|Црква Свети Илија, Капиново|Church|parish
mk-bogomila-ascension-monastery|Ascension of Christ and Holy Savior Monastery in Bogomila|Манастир Вознесение Христово - Свети Спас, Богомила|Monastery|monastery
mk-oreshe-george-monastery|Saint George Monastery in Oreshe|Манастир Свети Ѓорѓи, Ореше|Monastery|monastery
mk-oreshe-john-monastery|Saint John Monastery in Oreshe|Манастир Свети Јован, Ореше|Monastery|monastery
mk-teovo-archangel-michael-monastery|Holy Archangel Michael Monastery in Teovo|Манастир Свети Архангел Михаил, Теово|Monastery|monastery
mk-mokreni-savior-monastery|Holy Savior Monastery in Mokreni|Манастир Свети Спас, Мокрени|Monastery|monastery
mk-sogle-nativity-theotokos-monastery|Nativity of the Most Holy Theotokos Monastery in Sogle|Манастир Рождество на Пресвета Богородица, Согле|Monastery|monastery
""",
        "mk-povardarie", [povardarie_article(380), POVARDARIE_VELES],
    )
    + table_rows(
        """
mk-chashka-clement-ohrid|Saint Clement of Ohrid Church in Chashka|Црква Свети Климент Охридски, Чашка|Church|parish
mk-drenovo-theotokos|Holy Theotokos Church in Drenovo|Црква Света Богородица, Дреново|Church|parish
mk-kriva-krusha-theotokos|Holy Theotokos Church in Kriva Krusha|Црква Света Богородица, Крива Круша|Church|parish
mk-rakovec-nicholas|Saint Nicholas Church in Rakovec|Црква Свети Никола, Раковец|Church|parish
mk-rlevci-ascension|Ascension of Christ Church in R'levci|Црква Вознесение Христово, Р'левци|Church|parish
mk-elovec-resurrection|Resurrection of Christ Church in Elovec|Црква Воскресение Христово, Еловец|Church|parish
mk-slp-elijah|Saint Elijah Church in S'lp|Црква Свети Илија, С'лп|Church|parish
mk-lisiche-elijah-monastery|Saint Elijah Monastery in Lisiche|Манастир Свети Илија, Лисиче|Monastery|monastery
""",
        "mk-povardarie", [povardarie_article(379), POVARDARIE_VELES],
    )
)


POVARDARIE_KAVADARCI_ROWS = (
    table_rows(
        """
mk-kavadarci-demetrius-cathedral|Saint Demetrius Cathedral in Kavadarci|Соборен храм Свети Димитриј, Кавадарци|Cathedral|parish
mk-kavadarci-petka|Saint Petka Church in Kavadarci|Црква Света Петка, Кавадарци|Church|parish
mk-negotino-athanasius|Saint Athanasius Church in Negotino|Црква Свети Атанасиј, Неготино|Church|parish
mk-negotino-george-monastery|Saint George Monastery in Negotino|Манастир Свети Ѓорѓи, Неготино|Monastery|monastery
""",
        "mk-povardarie", [POVARDARIE_KAVADARCI, povardarie_article(53)],
    )
    + table_rows(
        """
mk-vatasha-dormition|Dormition of the Most Holy Theotokos Church in Vatasha|Црква Успение на Пресвета Богородица, Ваташа|Church|parish
mk-kumanichevo-demetrius|Saint Demetrius Church in Kumanichevo|Црква Свети Димитриј, Куманичево|Church|parish
mk-mrezhichko-demetrius|Saint Demetrius Church in Mrezhichko|Црква Свети Димитриј, Мрежичко|Church|parish
mk-chemersko-savior|Holy Savior Church in Chemersko|Црква Свети Спас, Чемерско|Church|parish
mk-bohula-athanasius|Saint Athanasius Church in Bohula|Црква Свети Атанасиј, Бохула|Church|parish
mk-konopishte-stephen|Saint Stephen Church in Konopishte|Црква Свети Стефан, Конопиште|Church|parish
mk-grbavec-petka|Saint Petka Church in Grbavec|Црква Света Петка, Грбавец|Church|parish
mk-vatasha-moklishte-nicholas-monastery|Saint Nicholas at Moklishte Monastery in Vatasha|Манастир Свети Никола - Моклиште, Ваташа|Monastery|monastery
mk-boshava-archangel-michael-monastery|Holy Archangel Michael of Boshava Monastery|Манастир Свети Архангел Михаил - Бошавски, Бошава|Monastery|monastery
""",
        "mk-povardarie", [povardarie_article(170), POVARDARIE_KAVADARCI],
    )
    + table_rows(
        """
mk-marena-theotokos|Holy Theotokos Church in Marena|Црква Света Богородица, Марена|Church|parish
mk-begnishte-theotokos|Holy Theotokos Church in Begnishte|Црква Света Богородица, Бегниште|Church|parish
mk-brushani-trinity|Holy Trinity Church in Brushani|Црква Света Троица, Брушани|Church|parish
mk-vozarci-theotokos|Holy Theotokos Church in Vozarci|Црква Света Богородица, Возарци|Church|parish
mk-galishte-athanasius|Saint Athanasius Church in Galishte|Црква Свети Атанасиј, Галиште|Church|parish
mk-dobrotino-demetrius|Saint Demetrius Church in Dobrotino|Црква Свети Димитриј, Добротино|Church|parish
mk-kjesendre-demetrius|Saint Demetrius Church in Kjesendre|Црква Свети Димитриј, Ќесендре|Church|parish
mk-resava-archangel-michael|Holy Archangel Michael Church in Resava|Црква Свети Архангел Михаил, Ресава|Church|parish
mk-sopot-athanasius|Saint Athanasius Church in Sopot|Црква Свети Атанасиј, Сопот|Church|parish
mk-sheshkovo-theotokos|Holy Theotokos Church in Sheshkovo|Црква Света Богородица, Шешково|Church|parish
mk-shivec-stephen|Saint Stephen Church in Shivec|Црква Свети Стефан, Шивец|Church|parish
mk-palikura-nicholas|Saint Nicholas Church in Palikura|Црква Свети Никола, Паликура|Church|parish
mk-poloshki-george-monastery|Saint George Poloshki Monastery on Tikvesh Lake|Манастир Свети Ѓорѓи - Полошки, Праведник, Тиквешко Езеро|Monastery|monastery
""",
        "mk-povardarie", [povardarie_article(378), POVARDARIE_KAVADARCI],
    )
    + table_rows(
        """
mk-rosoman-trinity|Holy Trinity Church in Rosoman|Црква Света Троица, Росоман|Church|parish
mk-sirkovo-old-george|Old Saint George Church in Sirkovo|Стара црква Свети Ѓорѓи, Сирково|Church|parish
mk-sirkovo-new-george|New Saint George Church in Sirkovo|Нова црква Свети Ѓорѓи, Сирково|Church|parish
mk-farish-theotokos|Holy Theotokos Church in Farish|Црква Света Богородица, Фариш|Church|parish
""",
        "mk-povardarie", [povardarie_article(375), POVARDARIE_KAVADARCI],
    )
    + table_rows(
        """
mk-demir-kapija-dormition|Dormition of the Most Holy Theotokos Church in Demir Kapija|Црква Успение на Пресвета Богородица, Демир Капија|Church|parish
mk-przhdevo-athanasius|Saint Athanasius Church in Przhdevo|Црква Свети Атанасиј, Прждево|Church|parish
mk-bistrenici-petka|Saint Petka Church in Bistrenici|Црква Света Петка, Бистренци|Church|parish
mk-koreshnica-ascension|Ascension of Christ Church in Koreshnica|Црква Вознесение Христово, Корешница|Church|parish
mk-klisura-nicholas|Saint Nicholas Church in Klisura|Црква Свети Никола, Клисура|Church|parish
mk-chiflik-athanasius|Saint Athanasius Church in Chiflik|Црква Свети Атанасиј, Чифлик|Church|parish
mk-dren-nicholas|Saint Nicholas Church in Dren|Црква Свети Никола, Дрен|Church|parish
mk-koprishnica-george|Saint George Church in Koprishnica|Црква Свети Ѓорѓи, Копришница|Church|parish
mk-barovo-theotokos|Holy Theotokos Church in Barovo|Црква Света Богородица, Барово|Church|parish
mk-veshje-elijah|Saint Elijah Church in Veshje|Црква Свети Илија, Вешје|Church|parish
""",
        "mk-povardarie", [povardarie_article(376), POVARDARIE_KAVADARCI],
    )
    + table_rows(
        """
mk-timjanik-nativity-theotokos|Nativity of the Most Holy Theotokos Church in Timjanik|Црква Рождество на Пресвета Богородица, Тимјаник|Church|parish
mk-pepelishte-elijah|Saint Elijah Church in Pepelishte|Црква Свети Илија, Пепелиште|Church|parish
mk-krivolak-ascension|Ascension of Christ Church in Krivolak|Црква Вознесение Христово, Криволак|Church|parish
mk-dolni-disan-archangel-michael|Holy Archangel Michael Church in Dolni Disan|Црква Свети Архангел Михаил, Долни Дисан|Church|parish
mk-vojshanci-petka|Saint Petka Church in Vojshanci|Црква Света Петка, Војшанци|Church|parish
mk-tremnik-trinity|Holy Trinity Church in Tremnik|Црква Света Троица, Тремник|Church|parish
mk-gorni-disan-jeremiah|Prophet Jeremiah Church in Gorni Disan|Црква Свети Еремија, Горни Дисан|Church|parish
""",
        "mk-povardarie", [povardarie_article(377), POVARDARIE_KAVADARCI],
    )
)


ROWS = {
    "macedonia": (
        NEW_EPARCHY_ROWS + DELCHEVO_ROWS + KRUSHDEM_PARISH_ROWS
        + KRUSHDEM_CHURCH_ROWS + KRUSHDEM_MONASTERY_ROWS
    ),
    "mk-bregalnica": (
        BREGALNICA_ROWS + BREGALNICA_ACTIVE_MONASTERY_ROWS
        + BREGALNICA_NEWS_MONASTERY_ROWS
    ),
    "mk-debar-kicevo": DKE_TEMPLE_ROWS + DKE_MONASTERY_ROWS,
    "mk-kumanovo-osogovo": KOE_ROWS,
    "mk-povardarie": (
        POVARDARIE_HIERARCHY_ROWS + POVARDARIE_GEVGELIJA_ROWS
        + POVARDARIE_VELES_ROWS + POVARDARIE_KAVADARCI_ROWS
        + POVARDARIE_ACTIVE_MONASTERY_ROWS
    ),
    "mk-prespa-pelagonia": (
        PRESPA_ROWS + PRESPA_ACTIVE_MONASTERY_ROWS
        + PRESPA_NEWS_MONASTERY_ROWS
    ),
    "mk-skopje": SKOPJE_CHURCH_ROWS + SKOPJE_MONASTERY_ROWS,
    "mk-strumica": STRUMICA_ROWS,
    "mk-tetovo-gostivar": TGE_ROWS + TGE_ACTIVE_MONASTERY_ROWS,
}


ROWS['mk-debar-kicevo'].extend([
    {
        'id': 'mk-draslajca-dormition',
        'parent': 'mk-debar-kicevo',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Dormition of the Theotokos Church in Draslajca',
        'local': 'Успение на Пресвета Богородица, Драслајца',
        'seat': 'Draslajca',
        'sources': ['https://dke.org.mk/eparhija/sveshtenstvo/'],
        'checked': '2026-12-16',
        'phones': ['+389 76 260 090'],
        'contact_checked': '2026-12-16',
        'contact_sources': ['https://dke.org.mk/eparhija/sveshtenstvo/'],
    },
    {
        'id': 'mk-velmej-nicholas',
        'parent': 'mk-debar-kicevo',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Nicholas Church in Velmej',
        'local': 'Свети Никола, Велмеј',
        'seat': 'Velmej',
        'sources': ['https://dke.org.mk/eparhija/sveshtenstvo/'],
        'checked': '2026-12-16',
        'phones': ['+389 71 698 002'],
        'contact_checked': '2026-12-16',
        'contact_sources': ['https://dke.org.mk/eparhija/sveshtenstvo/'],
    },
    {
        'id': 'mk-slatino-presentation-theotokos',
        'parent': 'mk-debar-kicevo',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Entrance of the Theotokos into the Temple Church in Slatino',
        'local': 'Воведение на Пресвета Богородица, Слатино',
        'seat': 'Slatino',
        'sources': ['https://dke.org.mk/eparhija/sveshtenstvo/'],
        'checked': '2026-12-16',
        'phones': ['+389 71 698 002'],
        'contact_checked': '2026-12-16',
        'contact_sources': ['https://dke.org.mk/eparhija/sveshtenstvo/'],
    },
    {
        'id': 'mk-misleshevo-john-baptist',
        'parent': 'mk-debar-kicevo',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint John the Baptist Church in Misleshevo',
        'local': 'Свети Јован Крстител, Мислешево',
        'seat': 'Misleshevo',
        'sources': ['https://dke.org.mk/eparhija/sveshtenstvo/?query-15-page=2'],
        'checked': '2026-12-16',
        'phones': ['+389 72 699 244'],
        'contact_checked': '2026-12-16',
        'contact_sources': ['https://dke.org.mk/eparhija/sveshtenstvo/?query-15-page=2'],
    },
    {
        'id': 'mk-belchishta-nicholas',
        'parent': 'mk-debar-kicevo',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Nicholas Church in Belchishta',
        'local': 'Свети Никола, Белчишта',
        'seat': 'Belchishta',
        'sources': ['https://dke.org.mk/eparhija/sveshtenstvo/?query-15-page=2'],
        'checked': '2026-12-16',
        'phones': ['+389 78 330 411'],
        'contact_checked': '2026-12-16',
        'contact_sources': ['https://dke.org.mk/eparhija/sveshtenstvo/?query-15-page=2'],
    },
    {
        'id': 'mk-lozhani-blaise',
        'parent': 'mk-debar-kicevo',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Blaise Church in Lozhani',
        'local': 'Свети Власиј, Ложани',
        'seat': 'Lozhani',
        'sources': ['https://dke.org.mk/eparhija/sveshtenstvo/?query-15-page=3'],
        'checked': '2026-12-16',
        'phones': ['+389 70 836 173'],
        'contact_checked': '2026-12-16',
        'contact_sources': ['https://dke.org.mk/eparhija/sveshtenstvo/?query-15-page=3'],
    },
    {
        'id': 'mk-mesheishta-peter-paul',
        'parent': 'mk-debar-kicevo',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Holy Apostles Peter and Paul Church in Mesheishta',
        'local': 'Свети Петар и Павле, Мешеишта',
        'seat': 'Mesheishta',
        'sources': ['https://dke.org.mk/eparhija/sveshtenstvo/?query-15-page=3'],
        'checked': '2026-12-16',
        'phones': ['+389 78 425 268'],
        'contact_checked': '2026-12-16',
        'contact_sources': ['https://dke.org.mk/eparhija/sveshtenstvo/?query-15-page=3'],
    },
    {
        'id': 'mk-makedonski-brod-dormition',
        'parent': 'mk-debar-kicevo',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Dormition of the Theotokos Church in Makedonski Brod',
        'local': 'Успение на Пресвета Богородица, Македонски Брод',
        'seat': 'Makedonski Brod',
        'sources': ['https://dke.org.mk/eparhija/sveshtenstvo/?query-15-page=3'],
        'checked': '2026-12-16',
        'phones': ['+389 78 328 937'],
        'contact_checked': '2026-12-16',
        'contact_sources': ['https://dke.org.mk/eparhija/sveshtenstvo/?query-15-page=3'],
    },
    {
        'id': 'mk-debar-paraskeva',
        'parent': 'mk-debar-kicevo',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Paraskeva Church in Debar',
        'local': 'Света Петка, Дебар',
        'seat': 'Debar',
        'sources': ['https://dke.org.mk/eparhija/sveshtenstvo/?query-15-page=2'],
        'checked': '2026-12-16',
    },
])

ROWS['mk-bregalnica'].extend([
    {
        'id': 'mk-kochani-george',
        'parent': 'mk-bregalnica-kochani-deanery',
        'country': 'MK',
        'kind': 'parish',
        'name': 'Great-Martyr Saint George Church in Kochani',
        'local': 'Храм Свети великомаченик Георгиј, Кочани',
        'rank': 'Church',
        'seat': 'Kochani',
        'sources': ['https://www.bregalnickaeparhija.org.mk/?p=4671',
         'https://www.kovz.gov.mk/content/Stav/Strategija/StrategijaFin.pdf#page=143',
         'https://radiokocani.mk/23745/'],
        'checked': '2026-12-16',
        'address': ['Десен брег на Кочанска Река, централно градско подрачје', 'Кочани'],
        'address_source': 'https://www.kovz.gov.mk/content/Stav/Strategija/StrategijaFin.pdf#page=143',
    },
    {
        'id': 'mk-kochani-john-baptist-chapel',
        'parent': 'mk-bregalnica-kochani-deanery',
        'country': 'MK',
        'kind': 'parish',
        'name': 'Saint John the Baptist Chapel in Kochani',
        'local': 'Параклис Свети Јован Крстител, Кочани',
        'rank': 'Chapel',
        'seat': 'Kochani',
        'sources': ['https://novostibregalnickaeparhija.wordpress.com/',
         'https://radiokocani.mk/17694/',
         'https://radiokocani.mk/24758/'],
        'checked': '2026-12-16',
        'address': ['Зад зградата на Поштата', 'Кочани'],
        'address_source': 'https://radiokocani.mk/24758/',
    },
    {
        'id': 'mk-vinica-archangel-michael',
        'parent': 'mk-bregalnica-vinica-deanery',
        'country': 'MK',
        'kind': 'parish',
        'name': 'Holy Archangel Michael Church in Vinica',
        'local': 'Храм Свети Архангел Михаил, Виница',
        'rank': 'Church',
        'seat': 'Vinica',
        'sources': ['https://www.bregalnickaeparhija.org.mk/?p=4291',
         'https://abv.mk/biz/sv-arhangel-mihail-vinica',
         'https://povrzise.mk/firma/sv-arhangel-mihail-vinica'],
        'checked': '2026-12-16',
        'address': ['Борис Кидрич 43', '2310 Виница'],
        'address_source': 'https://abv.mk/biz/sv-arhangel-mihail-vinica',
        'phones': ['+389 33 361 175'],
        'contact_sources': ['https://abv.mk/biz/sv-arhangel-mihail-vinica',
         'https://povrzise.mk/firma/sv-arhangel-mihail-vinica'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-vinica-luke',
        'parent': 'mk-bregalnica-vinica-deanery',
        'country': 'MK',
        'kind': 'parish',
        'name': 'Saint Luke the Apostle and Evangelist Church in Vinica',
        'local': 'Храм Свети апостол и евангелист Лука, Виница',
        'rank': 'Church',
        'seat': 'Vinica',
        'sources': ['https://www.bregalnickaeparhija.org.mk/?p=4038',
         'https://religija.mk/osveten-hramot-na-sveti-luka-vo-vinica/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-stip-clinical-center-cosmas-damian',
        'parent': 'mk-bregalnica-stip-deanery',
        'country': 'MK',
        'kind': 'parish',
        'name': 'Holy Unmercenaries Cosmas and Damian Church at the Stip Clinical Centre',
        'local': 'Храм Свети бесребреници Козма и Дамјан при Клиничкиот центар во Штип',
        'rank': 'Church',
        'seat': 'Stip',
        'sources': ['https://www.bregalnickaeparhija.org.mk/?p=4233', 'https://aspi.mk/imateli/30368/'],
        'checked': '2026-12-16',
        'address': ['Двор на Клиничката болница', 'Ул. Љубен Иванов бр. 25', '2000 Штип'],
        'address_source': 'https://aspi.mk/imateli/30368/',
    },
    {
        'id': 'mk-radovish-holy-trinity',
        'parent': 'mk-bregalnica-radovish-deanery',
        'country': 'MK',
        'kind': 'parish',
        'name': 'Holy Trinity Cathedral in Radovish',
        'local': 'Соборен храм Света Троица, Радовиш',
        'rank': 'Cathedral',
        'seat': 'Radovish',
        'sources': ['https://www.bregalnickaeparhija.org.mk/?p=734',
         'https://radovis.gov.mk/wp-content/uploads/2025/01/sl.18-24.pdf#page=58',
         'https://www.kovz.gov.mk/content/Stav/StrategijaFinPages.pdf#page=169'],
        'checked': '2026-12-16',
    },
])

ROWS['mk-debar-kicevo'][0:0] = [
    {
        'id': 'mk-dke-ohrid-deanery',
        'parent': 'mk-debar-kicevo',
        'kind': 'diocese',
        'rank': 'Deanery',
        'name': 'Ohrid Deanery',
        'local': 'Охридско архиерејско намесништво',
        'country': 'MK',
        'seat': 'Ohrid',
        'sources': ['https://dke.org.mk/eparhija/istorijat/',
         'https://arhiva.dke.org.mk/index.php/namesnistva'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-dke-struga-deanery',
        'parent': 'mk-debar-kicevo',
        'kind': 'diocese',
        'rank': 'Deanery',
        'name': 'Struga Deanery',
        'local': 'Струшко архиерејско намесништво',
        'country': 'MK',
        'seat': 'Struga',
        'sources': ['https://dke.org.mk/eparhija/istorijat/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-dke-kicevo-deanery',
        'parent': 'mk-debar-kicevo',
        'kind': 'diocese',
        'rank': 'Deanery',
        'name': 'Kichevo Deanery',
        'local': 'Кичевско архиерејско намесништво',
        'country': 'MK',
        'seat': 'Kichevo',
        'sources': ['https://dke.org.mk/eparhija/istorijat/',
         'https://dke.org.mk/vesti/sveti-velikomachenik-georgij-gjurgjic/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-dke-debar-deanery',
        'parent': 'mk-debar-kicevo',
        'kind': 'diocese',
        'rank': 'Deanery',
        'name': 'Debar Deanery',
        'local': 'Дебарско архиерејско намесништво',
        'country': 'MK',
        'seat': 'Debar',
        'sources': ['https://dke.org.mk/eparhija/istorijat/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-dke-brod-deanery',
        'parent': 'mk-debar-kicevo',
        'kind': 'diocese',
        'rank': 'Deanery',
        'name': 'Makedonski Brod Deanery',
        'local': 'Бродско архиерејско намесништво',
        'country': 'MK',
        'seat': 'Makedonski Brod',
        'sources': ['https://dke.org.mk/eparhija/istorijat/'],
        'checked': '2026-12-16',
    },
]

ROWS['mk-debar-kicevo'][5:5] = [
    {
        'id': 'mk-dke-ohrid-eighth-parish',
        'parent': 'mk-dke-ohrid-deanery',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Eighth Parish in Ohrid',
        'local': 'Осма охридска парохија',
        'seat': 'Ohrid',
        'country': 'MK',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://ohrid1.com/archives/102117',
         'https://dke.org.mk/kontakt/'],
        'phones': ['+389 46 260 425'],
        'contact_sources': ['https://dke.org.mk/kontakt/'],
        'contact_checked': '2026-12-16',
        'checked': '2026-12-16',
        'address': ['ул. 130, населба Радојца Новичиќ', '6000 Охрид'],
        'address_source': 'https://dke.org.mk/kontakt/',
    },
    {
        'id': 'mk-dke-ohrid-first-parish',
        'parent': 'mk-dke-ohrid-deanery',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'First Parish in Ohrid',
        'local': 'Прва охридска парохија',
        'seat': 'Ohrid',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://ohridpress.com.mk/%D1%86%D1%80%D0%BA%D0%B2%D0%B0-%D1%80%D0%BE%D0%B6%D0%B4%D0%B5%D1%81%D1%82%D0%B2%D0%BE-%D0%BD%D0%B0-%D0%BF%D1%80%D0%B5%D1%81%D0%B2%D0%B5%D1%82%D0%B0-%D0%B1%D0%BE%D0%B3%D0%BE%D1%80%D0%BE%D0%B4-5/'],
        'country': 'MK',
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-dke-belchishta-parish',
        'parent': 'mk-dke-ohrid-deanery',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Belchishta Parish',
        'local': 'Белчишка парохија',
        'seat': 'Belchishta',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://dke.org.mk/eparhija/sveshtenstvo/?query-15-page=2'],
        'country': 'MK',
        'checked': '2026-12-16',
        'phones': ['+389 78 330 411'],
        'contact_sources': ['https://dke.org.mk/eparhija/sveshtenstvo/?query-15-page=2'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-dke-velgoshti-parish',
        'parent': 'mk-dke-ohrid-deanery',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Velgoshti Parish',
        'local': 'Велгошка парохија',
        'seat': 'Velgoshti',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://dke.org.mk/svestenstvo/pavel-krcoski/'],
        'country': 'MK',
        'checked': '2026-12-16',
        'phones': ['+389 70 471 571'],
        'contact_sources': ['https://dke.org.mk/svestenstvo/pavel-krcoski/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-dke-velmej-parish',
        'parent': 'mk-dke-ohrid-deanery',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Velmej Parish',
        'local': 'Велмејска парохија',
        'seat': 'Velmej',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://dke.org.mk/svestenstvo/dimko-dimkovski/'],
        'country': 'MK',
        'checked': '2026-12-16',
        'phones': ['+389 71 698 002'],
        'contact_sources': ['https://dke.org.mk/svestenstvo/dimko-dimkovski/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-dke-mesheishta-parish',
        'parent': 'mk-dke-ohrid-deanery',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Mesheishta Parish',
        'local': 'Мешеишка парохија',
        'seat': 'Mesheishta',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://dke.org.mk/svestenstvo/romeo-petreski-2/'],
        'country': 'MK',
        'checked': '2026-12-16',
        'phones': ['+389 78 425 268'],
        'contact_sources': ['https://dke.org.mk/svestenstvo/romeo-petreski-2/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-dke-peshtani-parish',
        'parent': 'mk-dke-ohrid-deanery',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Peshtani Parish',
        'local': 'Пештанска парохија',
        'seat': 'Peshtani',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://dke.org.mk/svestenstvo/atanas-kazandzhiski/'],
        'country': 'MK',
        'checked': '2026-12-16',
        'phones': ['+389 70 593 553'],
        'contact_sources': ['https://dke.org.mk/svestenstvo/atanas-kazandzhiski/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-dke-slatino-parish',
        'parent': 'mk-dke-ohrid-deanery',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Slatino Parish',
        'local': 'Слатинска парохија',
        'seat': 'Slatino',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://dke.org.mk/svestenstvo/dimko-dimkovski/'],
        'country': 'MK',
        'checked': '2026-12-16',
        'phones': ['+389 71 698 002'],
        'contact_sources': ['https://dke.org.mk/svestenstvo/dimko-dimkovski/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-dke-vevchani-parish',
        'parent': 'mk-debar-kicevo',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Vevchani Parish',
        'local': 'Вевчанска парохија',
        'seat': 'Vevchani',
        'sources': ['https://dke.org.mk/eparhija/sveshtenstvo/',
         'https://dke.org.mk/svestenstvo/dragan-shuminoski/'],
        'country': 'MK',
        'checked': '2026-12-16',
        'phones': ['+389 78 329 019'],
        'contact_sources': ['https://dke.org.mk/svestenstvo/dragan-shuminoski/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-dke-draslajca-parish',
        'parent': 'mk-debar-kicevo',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Draslajca Parish',
        'local': 'Драслајчка парохија',
        'seat': 'Draslajca',
        'sources': ['https://dke.org.mk/eparhija/sveshtenstvo/',
         'https://dke.org.mk/svestenstvo/dimitrij-pavleski/'],
        'country': 'MK',
        'checked': '2026-12-16',
        'phones': ['+389 76 260 090'],
        'contact_sources': ['https://dke.org.mk/svestenstvo/dimitrij-pavleski/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-dke-misleshevo-parish',
        'parent': 'mk-debar-kicevo',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Misleshevo Parish',
        'local': 'Мислешевска парохија',
        'seat': 'Misleshevo',
        'sources': ['https://dke.org.mk/eparhija/sveshtenstvo/',
         'https://dke.org.mk/svestenstvo/gjorgji-naumoski/'],
        'country': 'MK',
        'checked': '2026-12-16',
        'phones': ['+389 72 699 244'],
        'contact_sources': ['https://dke.org.mk/svestenstvo/gjorgji-naumoski/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-dke-lozhani-parish',
        'parent': 'mk-debar-kicevo',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Lozhani Parish',
        'local': 'Ложанска парохија',
        'seat': 'Lozhani',
        'sources': ['https://dke.org.mk/eparhija/sveshtenstvo/',
         'https://dke.org.mk/svestenstvo/riste-naumoski/'],
        'country': 'MK',
        'checked': '2026-12-16',
        'phones': ['+389 70 836 173'],
        'contact_sources': ['https://dke.org.mk/svestenstvo/riste-naumoski/'],
        'contact_checked': '2026-12-16',
    },
]

ROWS['mk-debar-kicevo'].extend([
    {
        'id': 'mk-dke-leshani-nicholas',
        'parent': 'mk-dke-belchishta-parish',
        'name': 'Saint Nicholas Church in Leshani',
        'local': 'Црква Свети Никола, Лешани',
        'seat': 'Leshani',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/1848'],
    },
    {
        'id': 'mk-dke-leshani-dormition',
        'parent': 'mk-dke-belchishta-parish',
        'name': 'Dormition of the Theotokos Church in Leshani',
        'local': 'Црква Успение на Пресвета Богородица, Лешани',
        'seat': 'Leshani',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/1848'],
    },
    {
        'id': 'mk-dke-zlesti-george',
        'parent': 'mk-dke-belchishta-parish',
        'name': 'Saint George Church in Zlesti',
        'local': 'Црква Свети Ѓорѓи, Злести',
        'seat': 'Zlesti',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/1815'],
        'address': ['Селски гробишта', 'Злести'],
        'address_source': 'https://arhiva.debrca.gov.mk/archives/1815',
    },
    {
        'id': 'mk-dke-zlesti-nativity',
        'parent': 'mk-dke-belchishta-parish',
        'name': 'Nativity of the Theotokos Monastery Church in Zlesti',
        'local': 'Манастирска црква Рождество на Пресвета Богородица, Злести',
        'seat': 'Zlesti',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Monastery Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/1815',
         'https://arhiva.debrca.gov.mk/archives/8234'],
    },
    {
        'id': 'mk-dke-botun-theotokos-cemetery',
        'parent': 'mk-dke-belchishta-parish',
        'name': 'Holy Theotokos Cemetery Church in Botun',
        'local': 'Црква Света Богородица кај гробиштата, Ботун',
        'seat': 'Botun',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/8234'],
        'address': ['Селски гробишта', 'Ботун'],
        'address_source': 'https://arhiva.debrca.gov.mk/archives/8234',
    },
    {
        'id': 'mk-dke-botun-archangel-michael',
        'parent': 'mk-dke-belchishta-parish',
        'name': 'Holy Archangel Michael Church in Botun',
        'local': 'Црква Свети Архангел Михаил, Ботун',
        'seat': 'Botun',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/8234'],
    },
    {
        'id': 'mk-dke-botun-theotokos-monastery-church',
        'parent': 'mk-dke-belchishta-parish',
        'name': 'Holy Theotokos Monastery Church in Botun',
        'local': 'Манастирска црква Света Богородица, Ботун',
        'seat': 'Botun',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Monastery Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/8234'],
    },
    {
        'id': 'mk-dke-pesochani-cyril-methodius',
        'parent': 'mk-dke-belchishta-parish',
        'name': 'Saints Cyril and Methodius Church in Pesochani',
        'local': 'Црква Свети Кирил и Методиј, Песочани',
        'seat': 'Pesochani',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/8234'],
    },
    {
        'id': 'mk-dke-velmej-george',
        'parent': 'mk-dke-velmej-parish',
        'name': 'Saint George Church in Velmej',
        'local': 'Црква Свети Ѓорѓи, Велмеј',
        'seat': 'Velmej',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/1774'],
    },
    {
        'id': 'mk-dke-velmej-kelija-theotokos',
        'parent': 'mk-dke-velmej-parish',
        'name': 'Holy Theotokos of Kelija Church near Velmej',
        'local': 'Црква Света Богородица Пречиста - Ќелија, Велмеј',
        'seat': 'Velmej',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/1774'],
    },
    {
        'id': 'mk-dke-velmej-ascension',
        'parent': 'mk-dke-velmej-parish',
        'name': 'Ascension of Christ Church in Velmej',
        'local': 'Црква Вознесение Христово, Велмеј',
        'seat': 'Velmej',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/1774',
         'https://arhiva.debrca.gov.mk/archives/8234'],
    },
    {
        'id': 'mk-dke-velmej-basil',
        'parent': 'mk-dke-velmej-parish',
        'name': 'Saint Basil Church in Velmej',
        'local': 'Црква Свети Василиј, Велмеј',
        'seat': 'Velmej',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/8234'],
    },
    {
        'id': 'mk-dke-slatino-john-monastery',
        'parent': 'mk-dke-slatino-parish',
        'name': 'Saint John Monastery in Slatino',
        'local': 'Манастир Свети Јован, Слатино',
        'seat': 'Slatino',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'monastery',
        'rank': 'Monastery',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/8234',
         'https://arhiva.debrca.gov.mk/archives/3278'],
    },
    {
        'id': 'mk-dke-volino-dormition',
        'parent': 'mk-dke-mesheishta-parish',
        'name': 'Dormition of the Theotokos Church in Volino',
        'local': 'Црква Успение на Пресвета Богородица, Волино',
        'seat': 'Volino',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/1946',
         'https://arhiva.debrca.gov.mk/archives/8234'],
    },
    {
        'id': 'mk-dke-volino-kyriake',
        'parent': 'mk-dke-mesheishta-parish',
        'name': 'Great-Martyr Saint Kyriake Church in Volino',
        'local': 'Црква Света Недела, Волино',
        'seat': 'Volino',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/1946'],
    },
    {
        'id': 'mk-dke-klimeshtani-clement',
        'parent': 'mk-dke-mesheishta-parish',
        'name': 'Saint Clement Church in Klimeshtani',
        'local': 'Црква Свети Климент, Климештани',
        'seat': 'Klimeshtani',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/8234'],
    },
    {
        'id': 'mk-dke-trebenishta-nicholas',
        'parent': 'mk-dke-ohrid-deanery',
        'name': 'Saint Nicholas Church in Trebenishta',
        'local': 'Црква Свети Никола, Требеништа',
        'seat': 'Trebenishta',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/1979'],
    },
    {
        'id': 'mk-dke-trebenishta-kyriake',
        'parent': 'mk-dke-ohrid-deanery',
        'name': 'Saint Kyriake Church in Trebenishta',
        'local': 'Црква Света Недела, Требеништа',
        'seat': 'Trebenishta',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://arhiva.debrca.gov.mk/archives/1979',
         'https://arhiva.debrca.gov.mk/archives/8234'],
    },
    {
        'id': 'mk-dke-gorno-lakocerej-athanasius',
        'parent': 'mk-dke-ohrid-eighth-parish',
        'name': 'Saint Athanasius of Alexandria Church in Gorno Lakocerej',
        'local': 'Црква Свети Атанасиј Александриски, Горно Лакочереј',
        'seat': 'Gorno Lakocerej',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://www.ohridnews.com/foto-reportazha-osvetena-czrkvata-sv-atanasi%D1%98-vo-gorno-lakochere%D1%98-prva-na-noviot-mitropolit-georgi%D1%98/'],
    },
    {
        'id': 'mk-dke-peshtani-holy-trinity',
        'parent': 'mk-dke-peshtani-parish',
        'name': 'Holy Trinity Church in Peshtani',
        'local': 'Црква Света Троица, Пештани',
        'seat': 'Peshtani',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://commons.wikimedia.org/wiki/Category%3AChurch_of_the_Holy_Trinity_%28Pe%C5%A1tani%29'],
    },
    {
        'id': 'mk-dke-peshtani-nicholas',
        'parent': 'mk-dke-peshtani-parish',
        'name': 'Saint Nicholas Church in Peshtani',
        'local': 'Црква Свети Никола, Пештани',
        'seat': 'Peshtani',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://www.ohridnews.com/osvetena-tsrkvata-sv-nikola-vo-peshtani/'],
    },
    {
        'id': 'mk-dke-peshtani-cave-theotokos',
        'parent': 'mk-dke-peshtani-parish',
        'name': 'Holy Theotokos Cave Church at Peshtani',
        'local': 'Пештерна црква Света Богородица Пештанска',
        'seat': 'Peshtani',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://portal.mdt.gov.mk/post-body-files/komisijata-za-upravuvanje-so-prirodnoto-i-kulturnoto-nasledstvo-na-oxridskiot-region-file-Fo9Y.pdf#page=251'],
    },
])

ROWS['mk-debar-kicevo'].extend([
    {
        'id': 'mk-dke-lazarus-resurrection-ohrid',
        'parent': 'mk-dke-ohrid-deanery',
        'name': 'Resurrection of Lazarus Church in Ohrid',
        'local': 'Црква Лазарево Воскресение, Охрид',
        'seat': 'Ohrid',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://dke.org.mk/vesti/s/',
         'https://arhiva.dke.org.mk/index.php/namesnistva',
         'https://gradskigrobistaohrid.mk/contact.html'],
        'address': ['Градски гробишта', '15-ти Корпус бб', 'Охрид'],
        'address_source': 'https://gradskigrobistaohrid.mk/contact.html',
    },
    {
        'id': 'mk-dke-laktinje-elijah',
        'parent': 'mk-dke-ohrid-deanery',
        'name': 'Holy Prophet Elijah Church in Laktinje',
        'local': 'Црква Свети пророк Илија, Лактиње',
        'seat': 'Laktinje',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://dke.org.mk/vesti/spomen-na-svetiot-prorok-ilija-i-na-prepodobnite-prechistanski-novomachenici-vo-s-laktinje/',
         'https://arhiva.dke.org.mk/index.php/namesnistva'],
    },
    {
        'id': 'mk-dke-bezovo-demetrius',
        'parent': 'mk-dke-struga-deanery',
        'name': 'Saint Demetrius Church in Bezovo',
        'local': 'Црква Свети Димитриј, Безово',
        'seat': 'Bezovo',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://dke.org.mk/vesti/duhovno-torzhestvo-po-povod-osvetuvanjeto-na-hramot-sveti-dimitrij-vo-s-bezovo/'],
    },
    {
        'id': 'mk-dke-vishni-athanasius',
        'parent': 'mk-dke-struga-deanery',
        'name': 'Saint Athanasius the Great Church in Vishni',
        'local': 'Црква Свети Атанасиј Велики, Вишни',
        'seat': 'Vishni',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://dke.org.mk/vesti/vecherna-na-spasovden/'],
    },
    {
        'id': 'mk-dke-orovnik-kyriake-monastery',
        'parent': 'mk-dke-ohrid-deanery',
        'name': 'Saint Kyriake Monastery in Orovnik',
        'local': 'Манастир Света Великомаченица Недела, Оровник',
        'seat': 'Orovnik',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'monastery',
        'rank': 'Monastery',
        'sources': ['https://dke.org.mk/vesti/praznichno-i-molitveno-torzhestvo-vo-chest-na-sv-vmch-nedela-vo-nedelata-na-zhenite-mironosici/',
         'https://arhiva.debrca.gov.mk/archives/8234'],
    },
    {
        'id': 'mk-dke-orovnik-elijah',
        'parent': 'mk-dke-ohrid-deanery',
        'name': 'Holy Prophet Elijah Church in Orovnik',
        'local': 'Црква Свети пророк Илија, Оровник',
        'seat': 'Orovnik',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://dke.org.mk/vesti/praznichno-i-molitveno-torzhestvo-vo-chest-na-sv-vmch-nedela-vo-nedelata-na-zhenite-mironosici/',
         'https://arhiva.dke.org.mk/index.php/namesnistva'],
    },
    {
        'id': 'mk-dke-godivje-bartholomew',
        'parent': 'mk-dke-ohrid-deanery',
        'name': 'Holy Apostle Bartholomew Church in Godivje',
        'local': 'Храм Свети апостол Вартоломеј, Годивје',
        'seat': 'Godivje',
        'country': 'MK',
        'checked': '2026-12-16',
        'kind': 'parish',
        'rank': 'Church',
        'sources': ['https://dke.org.mk/vesti/evharistisko-sobranie-vo-chest-na-svetite-apostoli-vartolomej-i-varnava/',
         'https://arhiva.debrca.gov.mk/archives/8234'],
    },
])

ROWS['mk-strumica'].extend([
    {
        'id': 'mk-strumica-cyril-methodius',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saints Cyril and Methodius Church in Strumica',
        'local': 'Храм Свети Кирил и Методиј, Струмица',
        'seat': 'Strumica',
        'checked': '2026-12-16',
        'sources': ['https://www.tiveriopol.mk/kampanja-za-donacii-za-hramot-na-sveti-kiril-i-metodij-vo-strumica/',
         'https://www.abv.mk/details/sv-kiril-i-metodij-strumica',
         'https://povrzise.mk/firma/sv-kiril-i-metodij-strumica'],
        'address': ['Кирил и Методиј 24', 'Струмица'],
        'address_source': 'https://www.abv.mk/details/sv-kiril-i-metodij-strumica',
        'phones': ['+389 34 326 552'],
        'contact_sources': ['https://www.abv.mk/details/sv-kiril-i-metodij-strumica',
         'https://povrzise.mk/firma/sv-kiril-i-metodij-strumica'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-strumica-gregory-palamas-demetrius',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saints Gregory Palamas and Demetrius Church in Strumica',
        'local': 'Црква Свети Григориј Палама и Свети Димитриј Мироточив, Струмица',
        'seat': 'Strumica',
        'checked': '2026-12-16',
        'sources': ['https://www.povardarska-eparhija.org.mk/pe/index.php?id=795&option=com_content&task=view',
         'https://mapcarta.com/W248662336'],
    },
    {
        'id': 'mk-novo-selo-strumica-george',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint George the Victorious Church in Novo Selo',
        'local': 'Парохиски храм Свети великомаченик Георгиј Победоносец, Ново Село',
        'seat': 'Novo Selo (Strumica)',
        'checked': '2026-12-16',
        'sources': ['https://www.tiveriopol.mk/zapocna-ureduvanjeto-na-parohiskiot-hram-vo-novo-selo/'],
    },
    {
        'id': 'mk-bosilovo-athanasius',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Athanasius Church in Bosilovo',
        'local': 'Храм Свети Атанасиј, Босилово',
        'seat': 'Bosilovo',
        'checked': '2026-12-16',
        'sources': ['https://svatanasij.mk/',
         'https://svatanasij.mk/%D1%86%D1%80%D0%BA%D0%BE%D0%B2%D0%B5%D0%BD-%D0%BE%D0%B4%D0%B1%D0%BE%D1%80/'],
        'site': 'https://svatanasij.mk/',
        'address': ['Централен дел на селото', 'Босилово'],
        'address_source': 'https://svatanasij.mk/%D1%86%D1%80%D0%BA%D0%BE%D0%B2%D0%B5%D0%BD-%D0%BE%D0%B4%D0%B1%D0%BE%D1%80/',
    },
    {
        'id': 'mk-spikovo-elijah',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Holy Prophet Elijah Church in Spikovo',
        'local': 'Црква Свети Илија, Спиково',
        'seat': 'Spikovo',
        'checked': '2026-12-16',
        'sources': ['https://sitel.com.mk/osvetena-crkvata-sveti-ilija-vo-pehchevsko-spikovo'],
    },
])

ROWS['mk-tetovo-gostivar'][0:0] = [
    {
        'id': 'mk-tetovo-deanery',
        'parent': 'mk-tetovo-gostivar',
        'name': 'Tetovo Deanery',
        'local': 'Тетовско архиерејско намесништво',
        'seat': 'Tetovo',
        'country': 'MK',
        'kind': 'diocese',
        'rank': 'Deanery',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/28-ma-nedela-po-pedesetnica-1',
         'https://tge.mk/dvanaesetta-nedela-po-pedesetnica'],
    },
]

ROWS['mk-tetovo-gostivar'].extend([
    {
        'id': 'mk-tetovo-cyril-methodius-cathedral',
        'parent': 'mk-tetovo-gostivar',
        'name': 'Saints Cyril and Methodius Cathedral in Tetovo',
        'local': 'Соборен храм Свети Кирил и Методиј, Тетово',
        'seat': 'Tetovo',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Cathedral',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/prva-sreda-od-velikiot-post-vo-soborniot-xram-sv-kiril-i-metodij-tetovo',
         'https://abv.mk/biz/sv-kiril-tetovo',
         'https://yellowpages.com.mk/firma/30447/%D0%A1%D0%92-%D0%9A%D0%98%D0%A0%D0%98%D0%9B-%D0%98-%D0%9C%D0%95%D0%A2%D0%9E%D0%94%D0%98%D0%88'],
        'address': ['Гоце Делчев бб', '1200 Тетово'],
        'address_source': 'https://abv.mk/biz/sv-kiril-tetovo',
        'phones': ['+389 44 339 600'],
        'contact_sources': ['https://abv.mk/biz/sv-kiril-tetovo',
         'https://yellowpages.com.mk/firma/30447/%D0%A1%D0%92-%D0%9A%D0%98%D0%A0%D0%98%D0%9B-%D0%98-%D0%9C%D0%95%D0%A2%D0%9E%D0%94%D0%98%D0%88'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-gostivar-dormition-cathedral',
        'parent': 'mk-tetovo-gostivar',
        'name': 'Dormition of the Theotokos Cathedral in Gostivar',
        'local': 'Соборен храм Успение на Пресвета Богородица, Гостивар',
        'seat': 'Gostivar',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Cathedral',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/sveta-vasilieva-liturgija-vo-soborniot-khram-uspenie-na-presveta-bogoroditsa-vo-gostivar',
         'https://tge.mk/vesnici/ogledalo2.pdf#page=32'],
    },
    {
        'id': 'mk-tetovo-koltuk-nicholas',
        'parent': 'mk-tetovo-deanery',
        'name': 'Saint Nicholas Church in Koltuk, Tetovo',
        'local': 'Храм Свети Никола во Колтук, Тетово',
        'seat': 'Tetovo',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/eparhija/tsrkva-sv-petka-i-sv-nedela-tetovo',
         'https://utro.mk/republika/nekolku-pati-vo-istorijata-rushena-i-palena-denes-gordo-go-krasi-tetovo-tsrkvata-sveti-nikola-vo-koltuk-d8e91'],
        'address': ['Населба Колтук, стар дел на Тетово', 'Тетово'],
        'address_source': 'https://tge.mk/eparhija/tsrkva-sv-petka-i-sv-nedela-tetovo',
    },
    {
        'id': 'mk-tetovo-theotokos-sisoes-chapel',
        'parent': 'mk-tetovo-theotokos',
        'name': 'Saint Sisoes the Great Chapel in Tetovo',
        'local': 'Параклис Свети Сисој Велики при храмот Пресвета Богородица, Тетово',
        'seat': 'Tetovo',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Chapel',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/sedma-nedela-po-pedesetnica'],
    },
    {
        'id': 'mk-tudence-george-monastery',
        'parent': 'mk-tetovo-gostivar',
        'name': 'Saint George the Victorious Monastery in Tudence',
        'local': 'Манастир Свети Георгиј Победоносец, Туденце',
        'seat': 'Tudence',
        'country': 'MK',
        'kind': 'monastery',
        'rank': 'Monastery',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/sv-georgij-pobedonosec-proslaven-vo-s-tudence'],
    },
    {
        'id': 'mk-stenche-catherine-monastery',
        'parent': 'mk-tetovo-gostivar',
        'name': 'Saint Catherine Monastery in Stenche',
        'local': 'Манастир Света великомаченичка Екатерина, Стенче',
        'seat': 'Stenche',
        'country': 'MK',
        'kind': 'monastery',
        'rank': 'Monastery',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/cveta-vmc-ekaterina'],
    },
    {
        'id': 'mk-miletino-george',
        'parent': 'mk-tetovo-gostivar',
        'name': 'Saint George the Victorious Church in Miletino',
        'local': 'Храм Свети Георгиј Победоносец, Милетино',
        'seat': 'Miletino',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/cv-georgij-pobedonosec-vo-s-miletino-tetovo'],
    },
    {
        'id': 'mk-tearce-demetrius',
        'parent': 'mk-tetovo-deanery',
        'name': 'Saint Demetrius Church in Tearce',
        'local': 'Храм Свети Димитриј, Теарце',
        'seat': 'Tearce',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/dvanaesetta-nedela-po-pedesetnica'],
    },
    {
        'id': 'mk-jeloshnik-ascension',
        'parent': 'mk-tetovo-deanery',
        'name': 'Ascension of Christ Church in Jeloshnik',
        'local': 'Храм Вознесение Христово, Јелошник',
        'seat': 'Jeloshnik',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/voznesenie-na-gospod-isus-xristos-spasovden'],
    },
    {
        'id': 'mk-mavrovi-anovi-cyril-methodius',
        'parent': 'mk-tetovo-gostivar',
        'name': 'Saints Cyril and Methodius Church in Mavrovi Anovi',
        'local': 'Храм Свети Кирил и Методиј, Маврови Анови',
        'seat': 'Mavrovi Anovi',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/sveti-ramnoapostolni-kiril-i-metodij'],
    },
    {
        'id': 'mk-duf-dormition',
        'parent': 'mk-tetovo-gostivar',
        'name': 'Dormition of the Theotokos Church in Duf',
        'local': 'Храм Успение на Пресвета Богородица, Дуф',
        'seat': 'Duf',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/sestnaesetata-nedela-po-pedesetnica'],
    },
    {
        'id': 'mk-tumchevishte-demetrius',
        'parent': 'mk-tetovo-gostivar',
        'name': 'Saint Demetrius Church in Tumchevishte',
        'local': 'Храм Свети великомаченик Димитриј, Тумчевиште',
        'seat': 'Tumchevishte',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/sv-vmc-dimitrij-mitrovden'],
    },
    {
        'id': 'mk-zubovce-marina',
        'parent': 'mk-tetovo-gostivar',
        'name': 'Great-Martyr Saint Marina Church in Zubovce',
        'local': 'Храм Света великомаченичка Марина, Зубовце',
        'seat': 'Zubovce',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/cveta-velikomacenica-marina'],
    },
    {
        'id': 'mk-galate-dormition-monastery',
        'parent': 'mk-tetovo-gostivar',
        'name': 'Dormition of the Theotokos Monastery in Galate',
        'local': 'Манастир Успение на Пресвета Богородица, Галате',
        'seat': 'Galate',
        'country': 'MK',
        'kind': 'monastery',
        'rank': 'Monastery',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/osvetuvanje-na-kupolniot-krst-i-kambana-za-xramot-uspenie-na-presveta-bogorodica-s-galate-gostivar'],
    },
    {
        'id': 'mk-leshok-athanasius-church',
        'parent': 'mk-leshok-athanasius-dormition-monastery',
        'name': 'Saint Athanasius the Great Monastery Church in Leshok',
        'local': 'Манастирски храм Свети Атанасиј Велики, Лешок',
        'seat': 'Leshok',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Monastery Church',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/sveti-atanasij-1'],
    },
    {
        'id': 'mk-leshok-dormition-church',
        'parent': 'mk-leshok-athanasius-dormition-monastery',
        'name': 'Dormition of the Theotokos Monastery Church in Leshok',
        'local': 'Манастирска црква Успение на Пресвета Богородица, Лешок',
        'seat': 'Leshok',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Monastery Church',
        'checked': '2026-12-16',
        'sources': ['https://tge.mk/uspenie-na-presveta-bogorodica-vo-lesockiot-manastir'],
    },
])

ROWS['mk-prespa-pelagonia'][0:0] = [
    {
        'id': 'mk-bitola-deanery',
        'parent': 'mk-prespa-pelagonia',
        'country': 'MK',
        'kind': 'diocese',
        'rank': 'Deanery',
        'name': 'Bitola Deanery',
        'local': 'Битолско архиерејско намесништво',
        'seat': 'Bitola',
        'sources': ['https://www.pppe.mk/bitolsko-namesnistvo/soboren-hram-sv-dimitrij/',
         'https://www.pppe.mk/bitolsko-namesnistvo/dobrusevsko-dedebalska-parohija/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-prilep-deanery',
        'parent': 'mk-prespa-pelagonia',
        'country': 'MK',
        'kind': 'diocese',
        'rank': 'Deanery',
        'name': 'Prilep Deanery',
        'local': 'Прилепско архиерејско намесништво',
        'seat': 'Prilep',
        'sources': ['https://www.pppe.mk/prilepsko-namesnistvo/topolcanska-parohija/',
         'https://www.pppe.mk/2026/%d0%b2%d0%be%d0%b2%d0%b5%d0%b4%d0%b5%d0%bd%d0%b8%d0%b5-%d0%bd%d0%b0-%d0%bf%d1%80%d0%b5%d1%81%d0%b2%d0%b5%d1%82%d0%b0-%d0%b1%d0%be%d0%b3%d0%be%d1%80%d0%be%d0%b4%d0%b8%d1%86%d0%b0-%d0%b2%d0%be-%d1%85/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-resen-deanery',
        'parent': 'mk-prespa-pelagonia',
        'country': 'MK',
        'kind': 'diocese',
        'rank': 'Deanery',
        'name': 'Resen Deanery',
        'local': 'Ресенско архиерејско намесништво',
        'seat': 'Resen',
        'sources': ['https://www.pppe.mk/resensko-namesnistvo/prva-gradska-parohija/',
         'https://www.pppe.mk/2026/%d0%b4%d0%b2%d0%b0%d0%b5%d1%81%d0%b5%d1%82-%d0%b8-%d1%87%d0%b5%d1%82%d0%b2%d1%80%d1%82%d0%b0-%d0%bd%d0%b5%d0%b4%d0%b5%d0%bb%d0%b0-%d0%bf%d0%be-%d0%bf%d0%b5%d0%b4%d0%b5%d1%81%d0%b5%d1%82%d0%bd%d0%b8/'],
        'checked': '2026-12-16',
    },
]

ROWS['mk-prespa-pelagonia'].extend([
    {
        'id': 'mk-bitola-constantine-helen',
        'parent': 'mk-bitola-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saints Constantine and Helen Church in Bitola',
        'local': 'Храм Свети Константин и Елена, Битола',
        'seat': 'Bitola',
        'sources': ['https://www.pppe.mk/bitolsko-namesnistvo/hram-sveti-konstantin-i-elena/',
         'https://babambitola.mk/crkvata-sveti-konstantin-i-elena-go-ima-nekogashniot-izgled-kako-istoimenata-crkva-kaj-epinal/'],
        'checked': '2026-12-16',
        'address_source': 'https://babambitola.mk/crkvata-sveti-konstantin-i-elena-go-ima-nekogashniot-izgled-kako-istoimenata-crkva-kaj-epinal/',
        'address': ['Стара Болница', 'Битола'],
        'phones': ['+389 75 471 365'],
        'contact_sources': ['https://www.pppe.mk/bitolsko-namesnistvo/hram-sveti-konstantin-i-elena/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-bitola-archangel-gabriel',
        'parent': 'mk-bitola-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Monastery Church',
        'name': 'Holy Archangel Gabriel Monastery Church in Bitola',
        'local': 'Манастирска црква Свети Архангел Гаврил, Битола',
        'seat': 'Bitola',
        'sources': ['https://www.pppe.mk/bitolsko-namesnistvo/manastirska-crkva-sv-arhangel-gavril/',
         'https://povrzise.mk/firma/sv-arhangel-gavril-bitola'],
        'checked': '2026-12-16',
        'phones': ['+389 47 229 474'],
        'contact_sources': ['https://www.pppe.mk/bitolsko-namesnistvo/manastirska-crkva-sv-arhangel-gavril/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-bitola-panteleimon',
        'parent': 'mk-bitola-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Panteleimon Church in Bitola',
        'local': 'Храм Свети Пантелејмон, Битола',
        'seat': 'Bitola',
        'sources': ['https://www.pppe.mk/bitolsko-namesnistvo/hram-sv-pantelejmon/'],
        'checked': '2026-12-16',
        'phones': ['+389 75 856 644'],
        'contact_sources': ['https://www.pppe.mk/bitolsko-namesnistvo/hram-sv-pantelejmon/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-bitola-nativity-theotokos',
        'parent': 'mk-bitola-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Nativity of the Theotokos Church in Bitola',
        'local': 'Храм Рождество на Пресвета Богородица, Битола',
        'seat': 'Bitola',
        'sources': ['https://www.pppe.mk/bitolsko-namesnistvo/hram-rozdestvo-na-presveta-bogorodica/',
         'https://www.pppe.mk/2026/%d0%b4%d0%b2%d0%b0%d0%b5%d1%81%d0%b5%d1%82-%d0%b8-%d1%81%d0%b5%d0%b4%d0%bc%d0%b0-%d0%bd%d0%b5%d0%b4%d0%b5%d0%bb%d0%b0-%d0%bf%d0%be-%d0%bf%d0%b5%d0%b4%d0%b5%d1%81%d0%b5%d1%82%d0%bd%d0%b8%d1%86%d0%b0/'],
        'checked': '2026-12-16',
        'phones': ['+389 47 236 287'],
        'contact_sources': ['https://www.pppe.mk/bitolsko-namesnistvo/hram-rozdestvo-na-presveta-bogorodica/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-bitola-kyriake',
        'parent': 'mk-bitola-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Great-Martyr Saint Kyriake Church in Bitola',
        'local': 'Храм Света великомаченица Недела, Битола',
        'seat': 'Bitola',
        'sources': ['https://www.pppe.mk/bitolsko-namesnistvo/hram-sv-nedela/',
         'https://www.pppe.mk/2026/%d0%b4%d0%b2%d0%b0%d0%b5%d1%81%d0%b5%d1%82-%d0%b8-%d0%bf%d0%b5%d1%82%d1%82%d0%b0-%d0%bd%d0%b5%d0%b4%d0%b5%d0%bb%d0%b0-%d0%bf%d0%be-%d0%bf%d0%b5%d0%b4%d0%b5%d1%81%d0%b5%d1%82%d0%bd%d0%b8%d1%86%d0%b0/',
         'https://www.abv.mk/details/hram-crkva-sveta-nedela-bitola'],
        'checked': '2026-12-16',
        'phones': ['+389 47 228 403'],
        'contact_sources': ['https://www.pppe.mk/bitolsko-namesnistvo/hram-sv-nedela/'],
        'contact_checked': '2026-12-16',
        'address_source': 'https://www.abv.mk/details/hram-crkva-sveta-nedela-bitola',
        'address': ['Захарија Шумљанска 65', 'Битола'],
    },
    {
        'id': 'mk-dobrushevo-dedebalca-parish',
        'parent': 'mk-bitola-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Dobrushevo and Dedebalca Parish',
        'local': 'Добрушевско-дедебалска парохија',
        'seat': 'Dobrushevo',
        'sources': ['https://www.pppe.mk/bitolsko-namesnistvo/dobrusevsko-dedebalska-parohija/'],
        'checked': '2026-12-16',
        'phones': ['+389 75 818 379'],
        'contact_sources': ['https://www.pppe.mk/bitolsko-namesnistvo/dobrusevsko-dedebalska-parohija/'],
        'contact_checked': '2026-12-16',
    },
    {
        'id': 'mk-dobrushevo-ascension',
        'parent': 'mk-dobrushevo-dedebalca-parish',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Ascension of Christ Church in Dobrushevo',
        'local': 'Храм Свето Вознесение (Свети Спас), Добрушево',
        'seat': 'Dobrushevo',
        'sources': ['https://www.pppe.mk/bitolsko-namesnistvo/dobrusevsko-dedebalska-parohija/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-topolchani-parish',
        'parent': 'mk-prilep-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Parish',
        'name': 'Topolchani Parish',
        'local': 'Тополчанска парохија',
        'seat': 'Topolchani',
        'sources': ['https://www.pppe.mk/prilepsko-namesnistvo/topolcanska-parohija/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-topolchani-ascension',
        'parent': 'mk-topolchani-parish',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Ascension of Christ Church in Topolchani',
        'local': 'Храм Свето Вознесение, Тополчани',
        'seat': 'Topolchani',
        'sources': ['https://www.pppe.mk/prilepsko-namesnistvo/topolcanska-parohija/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-prilep-annunciation',
        'parent': 'mk-prilep-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Annunciation Church in Prilep',
        'local': 'Храм Свето Благовештение, Прилеп',
        'seat': 'Prilep',
        'sources': ['https://www.pppe.mk/2026/%d0%b2%d0%be%d0%b2%d0%b5%d0%b4%d0%b5%d0%bd%d0%b8%d0%b5-%d0%bd%d0%b0-%d0%bf%d1%80%d0%b5%d1%81%d0%b2%d0%b5%d1%82%d0%b0-%d0%b1%d0%be%d0%b3%d0%be%d1%80%d0%be%d0%b4%d0%b8%d1%86%d0%b0-%d0%b2%d0%be-%d1%85/',
         'https://www.pppe.mk/prilepsko-namesnistvo/hram-sveto-blagovestenie/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-prilep-cyril-methodius',
        'parent': 'mk-prilep-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saints Cyril and Methodius Church in Prilep',
        'local': 'Храм Свети Кирил и Методиј, Прилеп',
        'seat': 'Prilep',
        'sources': ['https://www.pppe.mk/prilepsko-namesnistvo/hram-sveti-kiril-i-metodij/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-resen-george',
        'parent': 'mk-resen-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Great-Martyr Saint George Church in Resen',
        'local': 'Храм Свети великомаченик Георгиј, Ресен',
        'seat': 'Resen',
        'sources': ['https://www.pppe.mk/2026/%d0%b4%d0%b2%d0%b0%d0%b5%d1%81%d0%b5%d1%82-%d0%b8-%d1%87%d0%b5%d1%82%d0%b2%d1%80%d1%82%d0%b0-%d0%bd%d0%b5%d0%b4%d0%b5%d0%bb%d0%b0-%d0%bf%d0%be-%d0%bf%d0%b5%d0%b4%d0%b5%d1%81%d0%b5%d1%82%d0%bd%d0%b8/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-baresani-mercury-monastery',
        'parent': 'mk-bitola-deanery',
        'country': 'MK',
        'kind': 'monastery',
        'rank': 'Monastery',
        'name': 'Great-Martyr Saint Mercury Monastery in Bareshani',
        'local': 'Манастир Свети великомаченик Меркуриј, Барешани',
        'seat': 'Bareshani',
        'sources': ['https://www.pppe.mk/2026/%d1%81%d0%b2%d0%b5%d1%82%d0%b0-%d0%b0%d1%80%d1%85%d0%b8%d0%b5%d1%80%d0%b5%d1%98%d1%81%d0%ba%d0%b0-%d0%bb%d0%b8%d1%82%d1%83%d1%80%d0%b3%d0%b8%d1%98%d0%b0-%d0%b2%d0%be-%d0%bc%d0%b0%d0%bd%d0%b0%d1%81/',
         'https://www.bitola.gov.mk/%D0%B7%D0%B0%D0%BF%D0%BE%D1%87%D0%BD%D0%B0-%D0%B8%D0%B7%D0%B3%D1%80%D0%B0%D0%B4%D0%B1%D0%B0%D1%82%D0%B0-%D0%BD%D0%B0-%D0%BF%D0%B0%D1%82ot-%D0%B4%D0%BE-%D0%BC%D0%B0%D0%BD%D0%B0%D1%81%D1%82%D0%B8%D1%80/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-bitola-peter-paul',
        'parent': 'mk-bitola-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saints Peter and Paul Church in Bitola',
        'local': 'Храм Свети апостоли Петар и Павле, Битола',
        'seat': 'Bitola',
        'sources': ['https://www.pppe.mk/2026/%d0%b4%d0%b2%d0%b0%d0%b5%d1%81%d0%b5%d1%82-%d0%b8-%d1%88%d0%b5%d1%81%d1%82%d0%b0-%d0%bd%d0%b5%d0%b4%d0%b5%d0%bb%d0%b0-%d0%bf%d0%be-%d0%bf%d0%b5%d0%b4%d0%b5%d1%81%d0%b5%d1%82%d0%bd%d0%b8%d1%86%d0%b0/'],
        'checked': '2026-12-16',
    },
])

ROWS['mk-kumanovo-osogovo'].extend([
    {
        'id': 'mk-koe-kriva-palanka-demetrius',
        'parent': 'mk-koe-kriva-palanka-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Demetrius Church in Kriva Palanka',
        'local': 'Храм Свети великомаченик Димитриј',
        'seat': 'Kriva Palanka',
        'sources': ['https://koe.mk/novosti/vesti/dvaeset-i-sedma-nedela-po-pedesetnica/',
         'https://koe.mk/eparhija/',
         'https://kumanovo.gov.mk/wp-content/uploads/2018/12/3Dturizam-catologue.pdf#page=10'],
        'checked': '2026-12-16',
        'address': ['Во центарот, до градскиот парк', 'Крива Паланка'],
        'address_source': 'https://kumanovo.gov.mk/wp-content/uploads/2018/12/3Dturizam-catologue.pdf#page=10',
    },
    {
        'id': 'mk-koe-kratovo-john-baptist',
        'parent': 'mk-koe-kumanovo-kratovo-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint John the Baptist Church in Kratovo',
        'local': 'Храм Свети Јован Крстител',
        'seat': 'Kratovo',
        'sources': ['https://koe.mk/novosti/vesti/otsekuvanje-na-glavata-na-sv-jovan-krstitel/',
         'https://koe.mk/eparhija/',
         'https://www.academia.edu/90176525/%D0%A1%D1%82%D1%80%D0%B0%D1%82%D0%B5%D0%B3%D0%B8%D1%98%D0%B0_%D0%B7%D0%B0_%D1%80%D0%B0%D0%B7%D0%B2%D0%BE%D1%98_%D0%BD%D0%B0_%D1%82%D1%83%D1%80%D0%B8%D0%B7%D0%BC%D0%BE%D1%82_%D0%B2%D0%BE_%D0%9E%D0%BF%D1%88%D1%82%D0%B8%D0%BD%D0%B0_%D0%9A%D1%80%D0%B0%D1%82%D0%BE%D0%B2%D0%BE_2020_2024'],
        'checked': '2026-12-16',
        'address': ['Јосиф Даскалов, кај Радиниот мост', 'Кратово'],
        'address_source': 'https://www.academia.edu/90176525/%D0%A1%D1%82%D1%80%D0%B0%D1%82%D0%B5%D0%B3%D0%B8%D1%98%D0%B0_%D0%B7%D0%B0_%D1%80%D0%B0%D0%B7%D0%B2%D0%BE%D1%98_%D0%BD%D0%B0_%D1%82%D1%83%D1%80%D0%B8%D0%B7%D0%BC%D0%BE%D1%82_%D0%B2%D0%BE_%D0%9E%D0%BF%D1%88%D1%82%D0%B8%D0%BD%D0%B0_%D0%9A%D1%80%D0%B0%D1%82%D0%BE%D0%B2%D0%BE_2020_2024',
    },
    {
        'id': 'mk-koe-kratovo-george',
        'parent': 'mk-koe-kumanovo-kratovo-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint George of Kratovo Church in Kratovo',
        'local': 'Храм Свети Георгиј Кратовски',
        'seat': 'Kratovo',
        'sources': ['https://koe.mk/novosti/vesti/24-02-2024-liturgija-sveti-georgij-kratovski/',
         'https://koe.mk/eparhija/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-koe-shlegovo-presentation',
        'parent': 'mk-koe-kumanovo-kratovo-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Presentation of the Theotokos Church in Shlegovo',
        'local': 'Храм Воведение на Пресвета Богородица',
        'seat': 'Shlegovo',
        'sources': ['https://koe.mk/novosti/vesti/vovedenie-na-presveta-bogorodica-vo-hramot/',
         'https://koe.mk/eparhija/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-koe-kumanovo-archangels',
        'parent': 'mk-koe-kumanovo-kratovo-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Holy Archangels Michael and Gabriel Church in Kumanovo',
        'local': 'Храм Свети Архангели Михаил и Гаврил',
        'seat': 'Kumanovo',
        'sources': ['https://koe.mk/novosti/vesti/dvaeset-i-shesta-nedela-po-pedesetnica/',
         'https://koe.mk/eparhija/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-koe-kumanovo-holy-trinity',
        'parent': 'mk-koe-kumanovo-kratovo-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Holy Trinity Church in Kumanovo',
        'local': 'Храм Света Троица',
        'seat': 'Kumanovo',
        'sources': ['https://koe.mk/novosti/vesti/dvaeset-i-petta-nedela-po-pedesetnica/',
         'https://koe.mk/eparhija/',
         'https://www.abv.mk/details/sv-troica-kumanovo'],
        'checked': '2026-12-16',
        'address': ['Моша Пијаде бб', 'Куманово'],
        'address_source': 'https://www.abv.mk/details/sv-troica-kumanovo',
    },
    {
        'id': 'mk-koe-proevce-menas',
        'parent': 'mk-koe-kumanovo-kratovo-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Menas Church in Proevce',
        'local': 'Храм Свети Мина',
        'seat': 'Proevce, Kumanovo',
        'sources': ['https://koe.mk/novosti/vesti/dvaeset-i-chetvrta-nedela-po-pedesetnica/',
         'https://koe.mk/eparhija/',
         'https://abv.mk/biz/sv-mina-kumanovo'],
        'checked': '2026-12-16',
        'address': ['Проевце бб', 'Куманово'],
        'address_source': 'https://abv.mk/biz/sv-mina-kumanovo',
    },
    {
        'id': 'mk-koe-bedinje-paraskeva',
        'parent': 'mk-kumanovo-fifteenth-parish',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Paraskeva Church in Bedinje',
        'local': 'Храм Света Петка',
        'seat': 'Bedinje, Kumanovo',
        'sources': ['https://koe.mk/novosti/vesti/sveti-slavni-i-sefalni-apostoli-petar-i-pavle-petrovden/',
         'https://koe.mk/eparhija/',
         'https://www.abv.mk/details/sv-petka-kumanovo'],
        'checked': '2026-12-16',
        'address': ['11. Ноември бб, Бедиње', 'Куманово'],
        'address_source': 'https://www.abv.mk/details/sv-petka-kumanovo',
    },
    {
        'id': 'mk-koe-kumanovo-resurrection',
        'parent': 'mk-koe-kumanovo-kratovo-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Resurrection of Christ Church in Kumanovo',
        'local': 'Храм Воскресение Христово',
        'seat': 'Kumanovo',
        'sources': ['https://koe.mk/novosti/vesti/se-upokoi-vo-gospoda-jerej-dragan-spasovski-od-kumanovo-na-9-juli-2026-g-vo-hramot-voskresenie-hristovo-vo-kumanovonegovoto-visokopreosveshtenstvo-mitropolitot-kumanovsko-osogovski-g-grigorij-v-2/',
         'https://koe.mk/eparhija/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-koe-matejche-nativity',
        'parent': 'mk-kumanovo-osogovo',
        'country': 'MK',
        'kind': 'monastery',
        'rank': 'Monastery',
        'name': 'Nativity of the Theotokos Monastery in Matejche',
        'local': 'Манастир Рождество на Пресвета Богородица',
        'seat': 'Matejche',
        'sources': ['https://koe.mk/novosti/vesti/rozhdestvo-na-presveta-bogorodica/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-koe-orashac-elijah',
        'parent': 'mk-orashac-parish',
        'country': 'MK',
        'kind': 'monastery',
        'rank': 'Monastery',
        'name': 'Prophet Elijah Monastery in Orashac',
        'local': 'Манастир Свети пророк Илија',
        'seat': 'Orashac',
        'sources': ['https://koe.mk/novosti/vesti/sveti-prorok-ilija-3/', 'https://koe.mk/eparhija/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-koe-dolno-kojnare-ascension',
        'parent': 'mk-koe-kumanovo-kratovo-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Ascension of Christ Church in Dolno Kojnare',
        'local': 'Храм Вознесение Христово',
        'seat': 'Dolno Kojnare',
        'sources': ['https://koe.mk/novosti/vesti/voznesenie-hristovo-3/', 'https://koe.mk/eparhija/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-koe-romanovce-ascension',
        'parent': 'mk-kumanovo-fourteenth-parish',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Ascension of Christ Church in Romanovce',
        'local': 'Храм Вознесение Христово',
        'seat': 'Romanovce',
        'sources': ['https://koe.mk/novosti/vesti/vecherna-bogosluzhba-za-praznikot-voznesenie-hristovo-spasovden/',
         'https://koe.mk/eparhija/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-koe-tromegja-george',
        'parent': 'mk-koe-kumanovo-kratovo-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint George Church in Tromegja',
        'local': 'Храм Свети Георгиј',
        'seat': 'Tromegja',
        'sources': ['https://koe.mk/novosti/vesti/sveti-velikomachenik-georgij-pobedonosec/',
         'https://koe.mk/eparhija/'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-koe-biljanovce-george',
        'parent': 'mk-koe-kumanovo-kratovo-deanery',
        'country': 'MK',
        'kind': 'monastery',
        'rank': 'Monastery',
        'name': 'Saint George Monastery in Biljanovce',
        'local': 'Манастир Свети великомаченик Георгиј',
        'seat': 'Biljanovce',
        'sources': ['https://koe.mk/novosti/vesti/vecherna-za-praznikot-na-sv-velikomachenik-georgij-pobedonosec/',
         'https://koe.mk/eparhija/'],
        'checked': '2026-12-16',
    },
])

ROWS['mk-povardarie'].extend([
    {
        'id': 'mk-veles-agathangel-bitola',
        'parent': 'mk-povardarie-veles-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Agathangel of Bitola Church in Veles',
        'local': 'Храм Свети Агатангел Битолски',
        'seat': 'Veles',
        'checked': '2026-12-16',
        'sources': ['https://www.povardarska-eparhija.org.mk/pe/index.php?Itemid=32&id=3&limit=13&limitstart=52&option=com_content&task=blogcategory',
         'https://koe.mk/novosti/vesti/nedela-na-samarijankata/',
         'https://lighthousedirectory.org/veles-mkd/index.html'],
        'address': ['Прохор Пчињски', 'Велес'],
        'address_source': 'https://lighthousedirectory.org/veles-mkd/index.html',
    },
    {
        'id': 'mk-ivankovci-holy-trinity',
        'parent': 'mk-povardarie-veles-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Holy Trinity Church in Ivankovci',
        'local': 'Храм Света Троица',
        'seat': 'Ivankovci',
        'checked': '2026-12-16',
        'sources': ['https://www.povardarska-eparhija.org.mk/pe/index.php?Itemid=32&id=3&limit=4&limitstart=120&option=com_content&task=blogcategory',
         'https://www.povardarska-eparhija.org.mk/pe/index.php?option=com_content&task=view&id=2090'],
    },
    {
        'id': 'mk-mrezhichko-apostle-peter',
        'parent': 'mk-povardarie-kavadarci-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saint Apostle Peter Church in Mrezhichko',
        'local': 'Храм Свети апостол Петар',
        'seat': 'Mrezhichko',
        'checked': '2026-12-16',
        'sources': ['https://www.povardarska-eparhija.org.mk/pe/index.php?Itemid=32&id=3&limit=13&limitstart=52&option=com_content&task=blogcategory',
         'https://www.povardarska-eparhija.org.mk/pe/index.php?option=com_content&task=view&id=36'],
    },
])

ROWS['mk-skopje'].extend([
    {
        'id': 'mk-skopje-centar-constantine-helen',
        'parent': 'mk-skopje',
        'kind': 'parish',
        'rank': 'Church',
        'name': 'Saints Constantine and Helen Church in central Skopje',
        'local': 'Храм Свети Константин и Елена, Центар',
        'country': 'MK',
        'seat': 'Skopje',
        'address': ['Улица Македонија', 'Центар, Скопје'],
        'address_source': 'https://religija.mk/osvetena-tsrkvata-sveti-konstantin-i-elena-vo-tsentarot-na-skopje/',
        'checked': '2026-12-16',
        'sources': ['https://mpc-spe.mk/arhiepiskop/aktivnosti/soopshteniepo-do-mediumite-2026/',
         'https://religija.mk/osvetena-tsrkvata-sveti-konstantin-i-elena-vo-tsentarot-na-skopje/',
         'https://gjorgeivanov.mk/osvetuvanje-na-noviot-hram-sv-konstantin-i-elena/'],
    },
])

ROWS['mk-strumica'].extend([
    {
        'id': 'mk-berovo-nativity-theotokos',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Berovo',
        'name': 'Nativity of the Theotokos Church in Berovo',
        'local': 'Црква Рождество на Пресвета Богородица, Берово',
        'checked': '2026-12-16',
        'sources': ['https://visitberovo.mk/aktivnosti/crkva-rozhdestvo-na-presveta-bogorodica',
         'https://berovo.gov.mk/wp-content/uploads/2024/12/Integriran-lokalen-razvoen-plan-na-Opshtina-Berovo-2024-2027.pdf#page=142',
         'https://povrzise.mk/firma/sv-bogorodica-berovo'],
        'address': ['Центар, Берово'],
        'address_source': 'https://visitberovo.mk/aktivnosti/crkva-rozhdestvo-na-presveta-bogorodica',
        'phones': ['+389 33 470 362'],
        'contact_checked': '2026-12-16',
        'contact_sources': ['https://povrzise.mk/firma/sv-bogorodica-berovo'],
    },
    {
        'id': 'mk-berovo-dormition-monastery',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'monastery',
        'rank': 'Monastery',
        'seat': 'Berovo',
        'name': 'Dormition of the Theotokos Monastery in Berovo',
        'local': 'Манастир Успение на Пресвета Богородица, Берово',
        'checked': '2026-12-16',
        'sources': ['https://visitberovo.mk/aktivnosti/manastir-uspenie-na-presveta-bogorodica',
         'https://berovo.gov.mk/wp-content/uploads/2024/12/Integriran-lokalen-razvoen-plan-na-Opshtina-Berovo-2024-2027.pdf#page=142',
         'https://www.m-p-c.org/?page_id=121'],
        'address': ['Лев брег на Брегалница, кај Беровско Езеро, Берово'],
        'address_source': 'https://visitberovo.mk/aktivnosti/manastir-uspenie-na-presveta-bogorodica',
    },
    {
        'id': 'mk-smojmirovo-dormition',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Smojmirovo',
        'name': 'Dormition of the Theotokos Church in Smojmirovo',
        'local': 'Црква Успение на Пресвета Богородица, Смојмирово',
        'checked': '2026-12-16',
        'sources': ['https://berovo.gov.mk/wp-content/uploads/2025/12/2.SLUZHBEN-GLASNIK-NA-OPSHTINA-BEROVO-BR.3.pdf#page=50',
         'https://berovo.gov.mk/wp-content/uploads/2024/12/Integriran-lokalen-razvoen-plan-na-Opshtina-Berovo-2024-2027.pdf#page=143',
         'https://berovo.gov.mk/wp-content/uploads/2021/02/Sluzhben-glasnik-na-Opshtina-Berovo-br.34.pdf#page=4'],
    },
    {
        'id': 'mk-budinarci-saint-george',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Budinarci',
        'name': 'Saint George Church in Budinarci',
        'local': 'Црква Свети Ѓорѓи, Будинарци',
        'checked': '2026-12-16',
        'sources': ['https://berovo.gov.mk/wp-content/uploads/2024/12/Integriran-lokalen-razvoen-plan-na-Opshtina-Berovo-2024-2027.pdf#page=143',
         'https://maleshnet.mk/1646/',
         'https://mk.orthodoxwiki.org/index.php?title=%D0%A1%D1%82%D1%80%D1%83%D0%BC%D0%B8%D1%87%D0%BA%D0%B0_%D0%95%D0%BF%D0%B0%D1%80%D1%85%D0%B8%D1%98%D0%B0'],
    },
    {
        'id': 'mk-budinarci-saint-george-chapel',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Chapel',
        'seat': 'Budinarci',
        'name': 'Saint George Chapel west of Budinarci',
        'local': 'Капелна црква Свети Ѓорѓи, Будинарци',
        'checked': '2026-12-16',
        'sources': ['https://berovo.gov.mk/wp-content/uploads/2024/12/Integriran-lokalen-razvoen-plan-na-Opshtina-Berovo-2024-2027.pdf#page=143',
         'https://berovo.gov.mk/wp-content/uploads/2026/03/2.SLUZHBEN-GLASNIK-NA-OPSHTINA-BEROVO-BR.7.pdf#page=69',
         'https://maleshnet.mk/1646/'],
        'address': ['Западно од с. Будинарци, Општина Берово'],
        'address_source': 'https://berovo.gov.mk/wp-content/uploads/2024/12/Integriran-lokalen-razvoen-plan-na-Opshtina-Berovo-2024-2027.pdf#page=143',
    },
    {
        'id': 'mk-ratevo-peter-paul',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Ratevo',
        'name': 'Saints Peter and Paul Church in Ratevo',
        'local': 'Црква Свети апостоли Петар и Павле, Ратево',
        'checked': '2026-12-16',
        'sources': ['https://berovo.gov.mk/wp-content/uploads/2024/12/Integriran-lokalen-razvoen-plan-na-Opshtina-Berovo-2024-2027.pdf#page=143',
         'https://maleshnet.mk/1646/',
         'https://mk.orthodoxwiki.org/index.php?title=%D0%A1%D1%82%D1%80%D1%83%D0%BC%D0%B8%D1%87%D0%BA%D0%B0_%D0%95%D0%BF%D0%B0%D1%80%D1%85%D0%B8%D1%98%D0%B0'],
    },
    {
        'id': 'mk-suvi-laki-cyril-methodius',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Suvi Laki',
        'name': 'Saints Cyril and Methodius Church in Suvi Laki',
        'local': 'Црква Свети Кирил и Методиј, Суви Лаки',
        'checked': '2026-12-16',
        'sources': ['https://berovo.gov.mk/wp-content/uploads/2020/11/sl.32-20.pdf#page=70',
         'https://kajak.mk/post/cda4418f-vikendica-na-suvi-laki-dostapna-za-rezervacii',
         'https://mk.orthodoxwiki.org/index.php?title=%D0%A1%D1%82%D1%80%D1%83%D0%BC%D0%B8%D1%87%D0%BA%D0%B0_%D0%95%D0%BF%D0%B0%D1%80%D1%85%D0%B8%D1%98%D0%B0'],
        'address': ['Суви Лаки, пат Берово - Струмица'],
        'address_source': 'https://kajak.mk/post/cda4418f-vikendica-na-suvi-laki-dostapna-za-rezervacii',
    },
    {
        'id': 'mk-mitrashinci-elijah-historic',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Mitrashinci',
        'name': 'Historic Prophet Elijah Church in Mitrashinci',
        'local': 'Стара црква Свети пророк Илија, Митрашинци',
        'checked': '2026-12-16',
        'sources': ['https://berovo.gov.mk/wp-content/uploads/2024/12/Integriran-lokalen-razvoen-plan-na-Opshtina-Berovo-2024-2027.pdf#page=144',
         'https://www.uni-vt.bg/userinfo/1858/pub/29846/scientific%2026.6%20%283%29.pdf#page=117',
         'https://mk.orthodoxwiki.org/index.php?title=%D0%A1%D1%82%D1%80%D1%83%D0%BC%D0%B8%D1%87%D0%BA%D0%B0_%D0%95%D0%BF%D0%B0%D1%80%D1%85%D0%B8%D1%98%D0%B0'],
    },
    {
        'id': 'mk-mitrashinci-elijah-elisha',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Mitrashinci',
        'name': 'Holy Prophets Elijah and Elisha Church in Mitrashinci',
        'local': 'Црква Свети пророци Илија и Елисеј, Митрашинци',
        'checked': '2026-12-16',
        'sources': ['https://www.preminportal.com.mk/vesti/19251-rozhdestvo-na-presveta-bogorodica-mala-bogorodica',
         'https://berovo.gov.mk/wp-content/uploads/2020/11/sl.32-20.pdf#page=65'],
    },
    {
        'id': 'mk-rusinovo-saint-paraskeva',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Rusinovo',
        'name': 'Saint Paraskeva Church in Rusinovo',
        'local': 'Црква Света Петка, Русиново',
        'checked': '2026-12-16',
        'sources': ['https://berovo.gov.mk/wp-content/uploads/2024/12/Integriran-lokalen-razvoen-plan-na-Opshtina-Berovo-2024-2027.pdf#page=143',
         'https://kanal5.com.mk/chestvuvanje-za-vojvodite-dame-gruev-i-nikola-rusinski/a222353',
         'https://mk.orthodoxwiki.org/index.php?title=%D0%A1%D1%82%D1%80%D1%83%D0%BC%D0%B8%D1%87%D0%BA%D0%B0_%D0%95%D0%BF%D0%B0%D1%80%D1%85%D0%B8%D1%98%D0%B0'],
        'address': ['На излезот од Русиново, пат кон Владимирово'],
        'address_source': 'https://berovo.gov.mk/wp-content/uploads/2024/12/Integriran-lokalen-razvoen-plan-na-Opshtina-Berovo-2024-2027.pdf#page=143',
    },
    {
        'id': 'mk-machevo-athanasius',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Machevo',
        'name': 'Saint Athanasius Church in Machevo',
        'local': 'Црква Свети Атанасиј, Мачево',
        'checked': '2026-12-16',
        'sources': ['https://berovo.gov.mk/wp-content/uploads/2024/12/Integriran-lokalen-razvoen-plan-na-Opshtina-Berovo-2024-2027.pdf#page=143',
         'https://maleshnet.mk/1646/',
         'https://mk.orthodoxwiki.org/index.php?title=%D0%A1%D1%82%D1%80%D1%83%D0%BC%D0%B8%D1%87%D0%BA%D0%B0_%D0%95%D0%BF%D0%B0%D1%80%D1%85%D0%B8%D1%98%D0%B0'],
    },
    {
        'id': 'mk-vladimirovo-ascension',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Vladimirovo',
        'name': 'Ascension of Christ Church in Vladimirovo',
        'local': 'Црква Вознесение Христово, Владимирово',
        'checked': '2026-12-16',
        'sources': ['https://berovo.gov.mk/wp-content/uploads/2020/11/sl.32-20.pdf#page=67',
         'https://berovo.gov.mk/wp-content/uploads/2024/12/Integriran-lokalen-razvoen-plan-na-Opshtina-Berovo-2024-2027.pdf#page=143',
         'https://maleshnet.mk/1646/'],
    },
    {
        'id': 'mk-dvorishte-nativity-theotokos',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Dvorishte',
        'name': 'Nativity of the Theotokos Church in Dvorishte',
        'local': 'Црква Рождество на Пресвета Богородица, Двориште',
        'checked': '2026-12-16',
        'sources': ['https://berovo.gov.mk/wp-content/uploads/2020/11/sl.32-20.pdf#page=73',
         'https://berovo.gov.mk/wp-content/uploads/2024/12/Integriran-lokalen-razvoen-plan-na-Opshtina-Berovo-2024-2027.pdf#page=144',
         'https://maleshnet.mk/1646/'],
    },
    {
        'id': 'mk-pehchevo-peter-paul',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Pehchevo',
        'name': 'Saints Peter and Paul Church in Pehchevo',
        'local': 'Црква Свети апостоли Петар и Павле, Пехчево',
        'checked': '2026-12-16',
        'sources': ['https://pehcevo.gov.mk/wp-content/uploads/2025/12/%D0%A1%D0%BB%D1%83%D0%B6%D0%B1%D0%B5%D0%BD-%D0%B3%D0%BB%D0%B0%D1%81%D0%BD%D0%B8%D0%BA-%D0%B1%D1%80.09-2025-%D0%B3%D0%BE%D0%B4%D0%B8%D0%BD%D0%B0.pdf#page=23',
         'https://abv.mk/biz/sv-petar-i-pavle-mpc-pehchevo',
         'https://mk.orthodoxwiki.org/index.php?title=%D0%A1%D1%82%D1%80%D1%83%D0%BC%D0%B8%D1%87%D0%BA%D0%B0_%D0%95%D0%BF%D0%B0%D1%80%D1%85%D0%B8%D1%98%D0%B0'],
        'phones': ['+389 33 441 770'],
        'contact_checked': '2026-12-16',
        'contact_sources': ['https://abv.mk/biz/sv-petar-i-pavle-mpc-pehchevo'],
    },
])

ROWS['mk-strumica'].extend([
    {
        'id': 'mk-ednokukjevo-cyril-methodius',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Ednokukjevo',
        'name': 'Saints Cyril and Methodius Church in Ednokukjevo',
        'local': 'Црква Свети Кирил и Методиј, Еднокуќево',
        'sources': ['https://svatanasij.mk/%D0%B1%D0%BE%D0%B3%D0%BE%D1%81%D0%BB%D1%83%D0%B6%D0%B1%D0%B8/',
         'https://www.povardarska-eparhija.org.mk/pe/index.php?id=44&option=com_content&task=view',
         'https://commons.wikimedia.org/wiki/File%3ASts._Cyril_and_Methodius_Church_%28Ednokukjevo%29_%284%29.jpg'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-kuklish-athanasius',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Kuklish',
        'name': 'Saint Athanasius Church in Kuklish',
        'local': 'Црква Свети Атанасиј, Куклиш',
        'sources': ['https://arhiva.strumica.gov.mk/%D0%B3%D1%80%D0%B0%D0%B4%D0%BE%D0%BD%D0%B0%D1%87%D0%B0%D0%BB%D0%BD%D0%B8%D0%BA%D0%BE%D1%82-%D0%BF%D0%B5%D1%82%D0%B0%D1%80-%D1%98%D0%B0%D0%BD%D0%BA%D0%BE%D0%B2-%D0%BF%D1%80%D0%B8%D1%81%D1%83%D1%81/',
         'https://ifmc.ukim.mk/wp-content/uploads/2022/03/00._%D0%9C%D0%A4_%D0%B1%D1%80._81.pdf#page=205',
         'https://jewishcommunitybitola.mk/documents/doc_view/80-verski-almanah-na-republika-makedonija.html#page=19'],
        'checked': '2026-12-16',
    },
    {
        'id': 'mk-kosturino-demetrius',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Kosturino',
        'name': 'Saint Demetrius Church in Kosturino',
        'local': 'Црква Свети Димитриј, Костурино',
        'sources': ['https://abv.mk/biz/sv-dimitrija-strumica',
         'https://jewishcommunitybitola.mk/documents/doc_view/80-verski-almanah-na-republika-makedonija.html#page=19'],
        'checked': '2026-12-16',
        'contact_sources': ['https://abv.mk/biz/sv-dimitrija-strumica'],
        'contact_checked': '2026-12-16',
        'phones': ['+389 34 369 706'],
    },
    {
        'id': 'mk-zubovo-saint-george',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Zubovo',
        'name': 'Saint George Church in Zubovo',
        'local': 'Црква Свети Ѓорѓи, Зубово',
        'sources': ['https://arhiva.mn.mk/iselenici-region/16711-MITROPOLITOT-KIRIL-I-NEGOVATA-DUHOVNO-NACIONALNA-I-CRKOVNA-MISIJA-VO-TATKOVINATA--30',
         'https://povrzise.mk/firma/sv-gjorgji-strumica',
         'https://jewishcommunitybitola.mk/documents/doc_view/80-verski-almanah-na-republika-makedonija.html#page=19'],
        'checked': '2026-12-16',
        'contact_sources': ['https://povrzise.mk/firma/sv-gjorgji-strumica'],
        'contact_checked': '2026-12-16',
        'phones': ['+389 34 356 232'],
    },
    {
        'id': 'mk-sushica-saint-george',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Sushica',
        'name': 'Saint George Church in Sushica',
        'local': 'Црква Свети Ѓорѓи, Сушица',
        'sources': ['https://strumicadenes.mk/opstini/strumica/selo-sushica-sv-gjorgji-crkva-so-golema-istorija-i-duhovno-znachene/',
         'https://povrzise.mk/firma/sv-gjorgji-strumica-s-sushica',
         'https://jewishcommunitybitola.mk/documents/doc_view/80-verski-almanah-na-republika-makedonija.html#page=19'],
        'checked': '2026-12-16',
        'contact_sources': ['https://povrzise.mk/firma/sv-gjorgji-strumica-s-sushica'],
        'contact_checked': '2026-12-16',
        'phones': ['+389 34 361 373'],
    },
    {
        'id': 'mk-hamzali-clement-naum-monastery',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'monastery',
        'rank': 'Monastery',
        'seat': 'Hamzali',
        'name': 'Saints Clement and Naum of Ohrid Monastery in Hamzali',
        'local': 'Манастир Свети Климент и Наум Охридски, Хамзали',
        'sources': ['https://libblagoevgrad.org/sbornici/sbor_2025.pdf#page=36',
         'https://www.macedonianorthodoxdiocese.org.au/sekavanje-od-posetata-na-avstralija-intervju-naseto-poklonicko-patuvanje-so-igumanija-ilijana/',
         'https://jewishcommunitybitola.mk/documents/doc_view/80-verski-almanah-na-republika-makedonija.html#page=19'],
        'checked': '2026-12-16',
    },
])

ROWS['mk-strumica'][0:0] = [
    {
        'id': 'mk-strumica-regional-deanery',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'diocese',
        'rank': 'Deanery',
        'seat': 'Strumica',
        'name': 'Orthodox Deanery of Strumica',
        'local': 'Струмичко архиерејско намесништво',
        'checked': '2026-12-16',
        'sources': ['https://gevgelijanet.com/2025/06/03/%D0%B2%D0%B8%D0%B4%D0%B5%D0%BE-o%D1%81%D0%B2%D0%B5%D1%82%D0%B5%D0%BD-%D1%81%D0%B2%D0%B5%D1%82%D0%B8%D0%BE%D1%82-%D0%BA%D1%80%D1%81%D1%82-%D0%BA%D0%B0%D1%98-%D1%81%D0%B5%D0%BB%D0%BE-%D0%BD%D0%B8%D0%BA/',
         'https://jewishcommunitybitola.mk/documents/doc_view/80-verski-almanah-na-republika-makedonija.html#page=19'],
    },
]

ROWS['mk-strumica'].extend([
    {
        'id': 'mk-star-dojran-prophet-elijah',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Cathedral',
        'seat': 'Star Dojran',
        'name': 'Holy Prophet Elijah Cathedral in Star Dojran',
        'local': 'Соборна црква Свети пророк Илија, Стар Дојран',
        'checked': '2026-12-16',
        'sources': ['https://www.preminportal.com.mk/vesti/26194-bozhestvena-liturgija-vo-star-dojran-02-08-2023',
         'https://kovz.gov.mk/content/Stav/Strategija/StrategijaFin.pdf#page=170',
         'https://mapcarta.com/W1230559149'],
        'address': ['Маршал Тито, 1487 Стар Дојран'],
        'address_source': 'https://mapcarta.com/W1230559149',
    },
    {
        'id': 'mk-nov-dojran-george',
        'parent': 'mk-strumica-regional-deanery',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Nov Dojran',
        'name': 'Saint George Church in Nov Dojran',
        'local': 'Црква Свети Ѓорѓи, Нов Дојран',
        'checked': '2026-12-16',
        'sources': ['https://gevgelijanet.com/2025/06/03/%D0%B2%D0%B8%D0%B4%D0%B5%D0%BE-o%D1%81%D0%B2%D0%B5%D1%82%D0%B5%D0%BD-%D1%81%D0%B2%D0%B5%D1%82%D0%B8%D0%BE%D1%82-%D0%BA%D1%80%D1%81%D1%82-%D0%BA%D0%B0%D1%98-%D1%81%D0%B5%D0%BB%D0%BE-%D0%BD%D0%B8%D0%BA/',
         'https://dojran.gov.mk/wp-content/uploads/2024/02/Nacrt-SOZS_PSOV-Nov-Dojran_pri.pdf#page=44',
         'https://www.kovz.gov.mk/content/Stav/Strategija/StrategijaFin.pdf#page=171'],
    },
    {
        'id': 'mk-nikolic-paraskeva',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Nikolic',
        'name': 'Saint Paraskeva Church in Nikolic',
        'local': 'Црква Света Петка, Николиќ',
        'checked': '2026-12-16',
        'sources': ['https://gevgelijanet.com/2025/06/03/%D0%B2%D0%B8%D0%B4%D0%B5%D0%BE-o%D1%81%D0%B2%D0%B5%D1%82%D0%B5%D0%BD-%D1%81%D0%B2%D0%B5%D1%82%D0%B8%D0%BE%D1%82-%D0%BA%D1%80%D1%81%D1%82-%D0%BA%D0%B0%D1%98-%D1%81%D0%B5%D0%BB%D0%BE-%D0%BD%D0%B8%D0%BA/',
         'https://mapcarta.com/W1547299672',
         'https://jewishcommunitybitola.mk/documents/doc_view/80-verski-almanah-na-republika-makedonija.html#page=19'],
        'address': ['Над с. Николиќ, Општина Дојран'],
        'address_source': 'https://mapcarta.com/W1547299672',
    },
    {
        'id': 'mk-nikolic-george',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Nikolic',
        'name': 'Saint George Church in Nikolic',
        'local': 'Црква Свети Ѓорѓи, Николиќ',
        'checked': '2026-12-16',
        'sources': ['https://hossgwebdisk.preminportal.com.mk/vesti/15840-crkva-sveti-ilija-star-dojran',
         'https://mapcarta.com/W1546945794',
         'https://jewishcommunitybitola.mk/documents/doc_view/80-verski-almanah-na-republika-makedonija.html#page=19'],
    },
    {
        'id': 'mk-furka-prophet-elijah',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Furka',
        'name': 'Holy Prophet Elijah Church in Furka',
        'local': 'Црква Свети пророк Илија, Фурка',
        'checked': '2026-12-16',
        'sources': ['https://arhiva.mn.mk/kultura/9711-Furka---selo-vo-Opstina-Dojran',
         'https://commons.wikimedia.org/wiki/Category%3ASt._Elijah_Church_%28Furka%29',
         'https://jewishcommunitybitola.mk/documents/doc_view/80-verski-almanah-na-republika-makedonija.html#page=19'],
    },
    {
        'id': 'mk-novo-selo-anthony-monastery',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'monastery',
        'rank': 'Monastery',
        'seat': 'Novo Selo',
        'name': 'Saint Anthony the Great Monastery in Novo Selo',
        'local': 'Манастир Свети Антониј Велики, Ново Село',
        'checked': '2026-12-16',
        'sources': ['https://preminportal.mk/vesti/22707-bozhestvena-liturgija-vo-manastirot-na-sv-antonij-n-selo-09-02-2020',
         'https://religija.mk/pimen-se-vrati-vo-strumichkata-eparhija/',
         'https://jewishcommunitybitola.mk/documents/doc_view/80-verski-almanah-na-republika-makedonija.html#page=19'],
    },
    {
        'id': 'mk-vasilevo-dormition',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Vasilevo',
        'name': 'Dormition of the Theotokos Church in Vasilevo',
        'local': 'Црква Успение на Пресвета Богородица, Василево',
        'checked': '2026-12-16',
        'sources': ['https://www.kovz.gov.mk/content/Stav/Strategija/StrategijaFin.pdf#page=171',
         'https://jewishcommunitybitola.mk/documents/doc_view/80-verski-almanah-na-republika-makedonija.html#page=19'],
    },
    {
        'id': 'mk-dabilje-holy-trinity',
        'parent': 'mk-strumica',
        'country': 'MK',
        'kind': 'parish',
        'rank': 'Church',
        'seat': 'Dabilje',
        'name': 'Holy Trinity Church in Dabilje',
        'local': 'Црква Света Троица, Дабиље',
        'checked': '2026-12-16',
        'sources': ['https://commons.wikimedia.org/wiki/Category%3AHoly_Trinity_Church_%28Dabilje%29',
         'https://strumicadenes.mk/author/strumicadenes/page/77/',
         'https://jewishcommunitybitola.mk/documents/doc_view/80-verski-almanah-na-republika-makedonija.html#page=19'],
    },
])

CONTACT_REVIEW = json.loads(Path(__file__).with_name(
    "directory_north_macedonia_contacts.json").read_text(encoding="utf-8"))
_contact_rows = {row["id"]: row for rows in ROWS.values() for row in rows}
if CONTACT_REVIEW.keys() - _contact_rows.keys():
    raise ValueError("North_macedonia contact review references unknown locations")
for _id, _update in CONTACT_REVIEW.items():
    _contact_rows[_id].update(_update)


# The church property register and monastery research identify Strumica.
_berovo_monastery = _contact_rows["mk-berovo-archangel-michael-monastery"]
ROWS["mk-bregalnica"].remove(_berovo_monastery)
_berovo_monastery["parent"] = "mk-strumica"
ROWS["mk-strumica"].append(_berovo_monastery)


ENGLISH_NAMES = {
    item["id"]: item["name"]
    for source_rows in ROWS.values()
    for item in source_rows
}


EXPECTED = {
    "macedonia": 109,
    "mk-bregalnica": 37,
    "mk-debar-kicevo": 93,
    "mk-kumanovo-osogovo": 45,
    "mk-povardarie": 157,
    "mk-prespa-pelagonia": 30,
    "mk-skopje": 113,
    "mk-strumica": 41,
    "mk-tetovo-gostivar": 24,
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
    for key in ("address", "services", "founded"):
        if out.get(key) and (not isinstance(out[key], list) or
                             not all(isinstance(item, str)
                                     for item in out[key])):
            raise ValueError("%s has invalid %s" % (out.get("id"), key))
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
                raise ValueError("%s hangs off an unknown branch parent: %s" %
                                 (row_id, item.get("parent")))
            if item.get("kind") not in {"diocese", "parish", "monastery"}:
                raise ValueError("%s has unsupported kind" % row_id)
            if not item.get("local"):
                raise ValueError("%s has no local name" % row_id)
            if item.get("site") and not item["site"].startswith("http"):
                raise ValueError("%s carries a non-URL site" % row_id)
            seen.add(row_id)
            branch_seen.add(row_id)
            rows.append(item)
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "country": "MK",
            "rows": rows,
        }
    counts = {parent: len(payload["rows"])
              for parent, payload in payloads.items()}
    if counts != EXPECTED:
        raise ValueError("North Macedonia counts changed: %r" % counts)
    if set(ENGLISH_NAMES) != {
            item["id"] for payload in payloads.values()
            for item in payload["rows"]}:
        raise ValueError("English name coverage changed")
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
        print("directory North Macedonia: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    total = sum(len(payload["rows"]) for payload in payloads.values())
    print("North Macedonia: %d verified bodies across %d canonical parents" %
          (total, len(payloads)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
