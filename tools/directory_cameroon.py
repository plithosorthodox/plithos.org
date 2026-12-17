#!/usr/bin/env python3
"""Current officially named Eastern Orthodox bodies in Cameroon.

The Moscow Patriarchate's North African Diocese recognizes two deaneries.
Current reports establish 25 parishes by name and place. The Alexandrian
Patriarchate names two established places of worship corroborated by local
records. Unverified mission locations stay in the candidate ledger.

    python tools/directory_cameroon.py --check
    python tools/directory_cameroon.py --dump
"""

import argparse
import json
import re
import sys


CHECKED = "2026-11-15"

RU_ROSTER = (
    "https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/"
)
RU_YAOUNDE_PASCHA = (
    "https://exarchate-africa.ru/novosti/"
    "v-prazdnik-svyatoj-pashi-v-stolicze-kameruna-soversheny-"
    "bogosluzheniya-i-tainstvo-kreshheniya/"
)
RU_DEMETRIUS = (
    "https://exarchate-africa.ru/novosti/"
    "prestolnyj-prazdnik-otmetili-na-prihode-velikomuchenika-"
    "dimitriya-solunskogo-v-stolicze-kameruna/"
)
RU_SERAPHIM = (
    "https://exarchate-africa.ru/novosti/"
    "priobreteny-eshhe-dva-tenta-dlya-prihodov-v-kenii-i-kamerune/"
)
RU_BENEDICT = (
    "https://exarchate-africa.ru/novosti/"
    "v-nedelyu-vseh-svyatyh-v-zemle-egipetskoj-prosiyavshih-v-"
    "stolicze-kameruna-krestilis-12-chelovek/"
)
RU_RAPHAEL = (
    "https://exarchate-africa.ru/bez-rubriki/"
    "v-stolicze-kameruna-k-czerkvi-hristovoj-prisoedinilis-"
    "shestnadczat-chelovek/"
)
RU_ANNUNCIATION = (
    "https://exarchate-africa.ru/novosti/"
    "v-prazdnik-blagoveshheniya-presvyatoj-bogorodiczy-sostoyalsya-"
    "prestolnyj-prazdnik-na-blagoveshhenskom-prihode-v-kamerune/"
)
RU_NICHOLAS = (
    "https://exarchate-africa.ru/novosti/"
    "37-zhitelej-kamerunskogo-seleniya-ntui-stali-chadami-czerkvi-"
    "hristovoj/"
)
RU_FAR_NORTH = (
    "https://exarchate-africa.ru/novosti/"
    "sostoyalas-poezdka-svyashhennika-georgiya-maksimova-v-region-"
    "krajnij-sever-kameruna/"
)
RU_FAR_NORTH_WATER = (
    "https://exarchate-africa.ru/novosti/"
    "obustroeny-skvazhiny-na-prihodah-svyatitelya-nektariya-i-"
    "svyatitelya-aleksiya-v-kamerune/"
)
RU_FAR_NORTH_PASCHA = (
    "https://exarchate-africa.ru/novosti/"
    "v-regione-krajnij-sever-kameruna-24-zhitelya-prinyali-"
    "tainstvo-kreshheniya/"
)
RU_PETER_PAUL = (
    "https://exarchate-africa.ru/novosti/"
    "provedena-beseda-po-osnovam-pravoslavnoj-very-v-obshhine-"
    "svyatyh-apostolov-petra-i-pavla-na-severe-kameruna/"
)
RU_JOHN_BABLA = (
    "https://exarchate-africa.ru/novosti/"
    "v-prazdnik-pokrova-presvyatoj-bogorodiczy-na-severe-kameruna-"
    "25-zhitelej-prinyali-tainstvo-kreshheniya/"
)
RU_TRINITY = (
    "https://exarchate-africa.ru/novosti/"
    "v-prazdnik-uspeniya-presvyatoj-bogorodiczy-v-kamerune-v-"
    "czerkov-hristovu-vstupili-10-chelovek/"
)
RU_NATIVITY_JOHN = (
    "https://exarchate-africa.ru/novosti/"
    "na-prihode-rozhdestva-ioanna-predtechi-v-kamerune-proshli-"
    "prestolnye-torzhestva/"
)
RU_ALL_SAINTS = (
    "https://exarchate-africa.ru/novosti/"
    "prazdnik-uspeniya-presvyatoj-bogorodiczy-otmetili-na-prihode-"
    "vseh-svyatyh-v-g-bertua-kamerun/"
)
RU_DORMITION_EBOLOWA = (
    "https://exarchate-africa.ru/novosti/"
    "na-uspenskom-prihode-na-yuge-kameruna-sostoyalos-tainstvo-"
    "kreshheniya/"
)
RU_WESTERN_2024 = (
    "https://exarchate-africa.ru/novosti/"
    "eshhe-46-chelovek-byli-prinyaty-v-russkuyu-pravoslavnuyu-"
    "czerkov-v-kamerun/"
)


def row(row_id, name, local, sources):
    return {
        "id": row_id,
        "parent": "ru-north-africa",
        "kind": "parish",
        "rank": "Parish",
        "name": name,
        "local": local,
        "country": "CM",
        "sources": sources,
    }


ROWS = [
    row(
        "cm-ru-yaounde-resurrection-christ",
        "Parish of the Resurrection of Christ in Yaounde",
        "Приход Воскресения Христова в Яунде",
        [RU_ROSTER, RU_YAOUNDE_PASCHA],
    ),
    row(
        "cm-ru-yaounde-demetrius-thessalonica",
        "Parish of the Great Martyr Demetrius of Thessalonica in Yaounde",
        "Приход великомученика Димитрия Солунского в Яунде",
        [RU_DEMETRIUS],
    ),
    row(
        "cm-ru-yaounde-seraphim-sarov",
        "Parish of Saint Seraphim of Sarov in Yaounde",
        "Приход преподобного Серафима Саровского в Яунде",
        [RU_SERAPHIM],
    ),
    row(
        "cm-ru-yaounde-benedict-nursia",
        "Parish of Saint Benedict of Nursia in Yaounde",
        "Приход преподобного Венедикта Нурсийского в Яунде",
        [RU_BENEDICT],
    ),
    row(
        "cm-ru-yaounde-archangel-raphael",
        "Parish of the Archangel Raphael in Yaounde",
        "Приход Архангела Рафаила в Яунде",
        [RU_RAPHAEL],
    ),
    row(
        "cm-ru-mbalmayo-annunciation",
        "Parish of the Annunciation in Mbalmayo",
        "Благовещенский приход в Мбальмайо",
        [RU_ANNUNCIATION],
    ),
    row(
        "cm-ru-ntui-nicholas",
        "Parish of Saint Nicholas the Wonderworker in Ntui",
        "Приход святителя Николая Чудотворца в Нтуи",
        [RU_NICHOLAS],
    ),
    row(
        "cm-ru-gadissou-nectarios-aegina",
        "Parish of Saint Nectarios of Aegina in Gadissou",
        "Приход святителя Нектария Эгинского в Гадиссу",
        [RU_FAR_NORTH, RU_FAR_NORTH_WATER],
    ),
    row(
        "cm-ru-varkalak-gerasimos-jordan",
        "Parish of Saint Gerasimos of the Jordan in Varkalak",
        "Приход преподобного Герасима Иорданского в Варкалаке",
        [RU_FAR_NORTH],
    ),
    row(
        "cm-ru-gangalang-alexius-moscow",
        "Parish of Saint Alexius of Moscow in Gangalang",
        "Приход святителя Алексия Московского в Гангаланге",
        [RU_FAR_NORTH, RU_FAR_NORTH_WATER],
    ),
    row(
        "cm-ru-mulwudaye-demetrius-rostov",
        "Parish of Saint Demetrius of Rostov in Mulwudaye",
        "Приход святителя Димитрия Ростовского в Мулвудайе",
        [RU_FAR_NORTH, RU_FAR_NORTH_PASCHA],
    ),
    row(
        "cm-ru-doukoulah-sergius-radonezh",
        "Parish of Saint Sergius of Radonezh in Doukoulah",
        "Приход преподобного Сергия Радонежского в Дукуле",
        [RU_FAR_NORTH, RU_FAR_NORTH_PASCHA],
    ),
    row(
        "cm-ru-djawar-cyril",
        "Parish of Saint Cyril in Djawar",
        "Приход равноапостольного Кирилла в Джаваре",
        [RU_FAR_NORTH],
    ),
    row(
        "cm-ru-dikdim-macarius-moscow",
        "Parish of Saint Macarius of Moscow in Dikdim",
        "Приход святителя Макария Московского в Дикдиме",
        [RU_FAR_NORTH, RU_FAR_NORTH_WATER],
    ),
    row(
        "cm-ru-tungui-george",
        "Parish of the Great Martyr George in Tungui",
        "Приход великомученика Георгия Победоносца в Тунгуи",
        [RU_FAR_NORTH, RU_FAR_NORTH_WATER],
    ),
    row(
        "cm-ru-kourbi-panteleimon",
        "Parish of the Great Martyr Panteleimon in Kourbi",
        "Приход великомученика Пантелеимона в Курби",
        [RU_FAR_NORTH_WATER],
    ),
    row(
        "cm-ru-dobinga-peter-paul",
        "Parish of the Holy Apostles Peter and Paul in Dobinga",
        "Приход святых апостолов Петра и Павла в Добинге",
        [RU_PETER_PAUL],
    ),
    row(
        "cm-ru-babla-john-baptist",
        "Parish of Saint John the Baptist in Babla",
        "Приход святого Иоанна Предтечи в Бабле",
        [RU_JOHN_BABLA],
    ),
    row(
        "cm-ru-douala-life-giving-trinity",
        "Parish of the Life-Giving Trinity in Douala",
        "Приход Живоначальной Троицы в Дуале",
        [RU_ROSTER, RU_TRINITY],
    ),
    row(
        "cm-ru-douala-nativity-john-baptist",
        "Parish of the Nativity of Saint John the Baptist in Douala",
        "Приход Рождества Иоанна Предтечи в Дуале",
        [RU_NATIVITY_JOHN],
    ),
    row(
        "cm-ru-bertoua-all-saints",
        "Parish of All Saints in Bertoua",
        "Приход Всех святых в Бертуа",
        [RU_ALL_SAINTS],
    ),
    row(
        "cm-ru-ebolowa-dormition",
        "Parish of the Dormition of the Theotokos in Ebolowa",
        "Приход Успения Пресвятой Богородицы в Эболове",
        [RU_DORMITION_EBOLOWA],
    ),
    row(
        "cm-ru-bivong-bane-dormition",
        "Parish of the Dormition of the Theotokos in Bivong-Bane",
        "Приход Успения Пресвятой Богородицы в Бивонг-Бане",
        [RU_WESTERN_2024],
    ),
    row(
        "cm-ru-bikok-constantine-helen",
        "Parish of Saints Constantine and Helen in Bikok",
        "Приход равноапостольных Константина и Елены в Бикоке",
        [RU_WESTERN_2024],
    ),
]

_UPDATES = {'cm-ru-yaounde-resurrection-christ': {'emails': ['paulaime79@gmail.com'],
                                       'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/',
                                                           'https://exarchate-africa.ru/fr/dioceses_cat/diocese-dafrique-du-nord/'],
                                       'contact_checked': '2026-12-16',
                                       'address': ['Yaoundé, Cameroun'],
                                       'sources': ['https://exarchate-africa.ru/en/news/officials-from-cameroons-ministry-of-territorial-administration-visit-holy-resurrection-parish-in-yaounde/',
                                                   'https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/',
                                                   'https://exarchate-africa.ru/documents/kamerunskoe-blagochinie-razdeleno-na-czentralnoe-i-zapadnoe-blagochiniya/'],
                                       'checked': '2026-12-16'},
 'cm-ru-douala-life-giving-trinity': {'emails': ['germainawana49@gmail.com'],
                                      'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/',
                                                          'https://exarchate-africa.ru/fr/dioceses_cat/diocese-dafrique-du-nord/'],
                                      'contact_checked': '2026-12-16',
                                      'address': ['Douala, Cameroun'],
                                      'sources': ['https://mospat.ru/fr/news/94094/',
                                                  'https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/',
                                                  'https://exarchate-africa.ru/documents/kamerunskoe-blagochinie-razdeleno-na-czentralnoe-i-zapadnoe-blagochiniya/'],
                                      'checked': '2026-12-16'},
 'cm-ru-mbalmayo-annunciation': {'address': ["Mbalmayo, Nyong-et-So'o, Cameroun"],
                                 'sources': ['https://exarchate-africa.ru/novosti/dvadczat-chelovek-na-blagoveshhenskom-prihode-v-kamerune-prinyali-tainstvo-kreshheniya/',
                                             'https://exarchate-africa.ru/documents/kamerunskoe-blagochinie-razdeleno-na-czentralnoe-i-zapadnoe-blagochiniya/'],
                                 'checked': '2026-12-16'},
 'cm-ru-ntui-nicholas': {'address': ['Ntui, Mbam-et-Kim, Cameroun'],
                         'sources': ['https://exarchate-africa.ru/fr/actualite/37-habitants-de-la-ville-de-ntui-au-cameroun-sont-devenus-membres-de-leglise-du-christ/',
                                     'https://exarchate-africa.ru/bez-rubriki/na-nikolskom-prihode-v-kamerunskom-s-ntui-postroen-baptisterij/',
                                     'https://exarchate-africa.ru/documents/kamerunskoe-blagochinie-razdeleno-na-czentralnoe-i-zapadnoe-blagochiniya/'],
                         'checked': '2026-12-16'}}
for _row in ROWS:
    _row.update(_UPDATES.get(_row["id"], {}))

ROWS_BY_PARENT = {'ru-north-africa': [{'id': 'cm-ru-central-deanery',
                      'parent': 'ru-north-africa',
                      'country': 'CM',
                      'kind': 'diocese',
                      'rank': 'Deanery',
                      'name': 'Central Deanery of the Republic of Cameroon',
                      'local': 'Doyenné central de la République du Cameroun',
                      'seat': 'Yaoundé',
                      'sources': ['https://exarchate-africa.ru/documents/kamerunskoe-blagochinie-razdeleno-na-czentralnoe-i-zapadnoe-blagochiniya/',
                                  'https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/',
                                  'https://exarchate-africa.ru/fr/dioceses_cat/diocese-dafrique-du-nord/'],
                      'checked': '2026-12-16',
                      'emails': ['paulaime79@gmail.com'],
                      'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/',
                                          'https://exarchate-africa.ru/fr/dioceses_cat/diocese-dafrique-du-nord/'],
                      'contact_checked': '2026-12-16'},
                     {'id': 'cm-ru-western-deanery',
                      'parent': 'ru-north-africa',
                      'country': 'CM',
                      'kind': 'diocese',
                      'rank': 'Deanery',
                      'name': 'Western Deanery of the Republic of Cameroon',
                      'local': "Doyenné de l'Ouest de la République du Cameroun",
                      'seat': 'Douala',
                      'sources': ['https://exarchate-africa.ru/documents/kamerunskoe-blagochinie-razdeleno-na-czentralnoe-i-zapadnoe-blagochiniya/',
                                  'https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/',
                                  'https://exarchate-africa.ru/fr/dioceses_cat/diocese-dafrique-du-nord/'],
                      'checked': '2026-12-16',
                      'emails': ['germainawana49@gmail.com'],
                      'contact_sources': ['https://exarchate-africa.ru/en/dioceses_cat/diocese-of-north-africa/',
                                          'https://exarchate-africa.ru/fr/dioceses_cat/diocese-dafrique-du-nord/'],
                      'contact_checked': '2026-12-16'},
                     {'id': 'cm-ru-ngoumou-great-martyr-george',
                      'parent': 'ru-north-africa',
                      'country': 'CM',
                      'kind': 'parish',
                      'rank': 'Parish',
                      'name': 'Parish of the Great Martyr George in Ngoumou',
                      'local': 'Paroisse Saint-Georges-le-Victorieux à Ngoumou',
                      'seat': 'Ngoumou',
                      'address': ['Ngoumou, Cameroun'],
                      'sources': ['https://exarchate-africa.ru/fr/actualite/dans-la-ville-camerounaise-de-ngoumou-la-premiere-pierre-de-la-future-eglise-dediee-au-grand-martyr-saint-georges-le-victorieux-a-ete-benie/',
                                  'https://exarchate-africa.ru/novosti/v-novoj-obshhine-v-g-ngumu-kamerun-k-czerkvi-hristovoj-prisoedinilis-16-chelovek/',
                                  'https://exarchate-africa.ru/novosti/v-nedelyu-vseh-svyatyh-sovershena-liturgiya-na-novom-prihode-na-yuge-kameruna/'],
                      'checked': '2026-12-16'}],
 'ax-cameroon': [{'id': 'cm-ax-yaounde-annunciation-cathedral',
                  'parent': 'ax-cameroon',
                  'country': 'CM',
                  'kind': 'parish',
                  'rank': 'Cathedral',
                  'name': 'Cathedral of the Annunciation of the Theotokos in Yaoundé',
                  'local': "Cathédrale orthodoxe de l'Annonciation de la Mère de Dieu",
                  'seat': 'Yaoundé',
                  'sources': ['https://www.patriarchateofalexandria.com/functions-for-the-fiftieth-anniversary-of-the-holy-metropolis-of-the-cameroon-in-the-presence-f-his-beatitude/?lang=en&print=print',
                              'https://orthodoxtimes.com/sunday-of-orthodoxy-restoration-of-holy-icon-solemnly-celebrated-on-african-continent/',
                              'https://new.armp.cm/details?id_publication=15666&type_publication=ADDITIF'],
                  'checked': '2026-12-16',
                  'address': ['Quartier Bastos', 'Yaoundé, Cameroun']},
                 {'id': 'cm-ax-douala-constantine-helen',
                  'parent': 'ax-cameroon',
                  'country': 'CM',
                  'kind': 'parish',
                  'rank': 'Parish',
                  'name': 'Church of Saints Constantine and Helen in Douala',
                  'local': 'Église orthodoxe des Saints Constantin et Hélène',
                  'seat': 'Douala',
                  'sources': ['https://www.patriarchateofalexandria.com/the-cameroon-receives-the-blessing-of-the-patriarch/?lang=en&print=print',
                              'https://www.cameroon-tribune.cm/article.html/66591/fr.html/obseques-du-chef-bonamikengue-au-bout-du-voyage-royal',
                              'https://www.osidimbea.cm/collectivites/littoral/douala-histoire-religion/'],
                  'checked': '2026-12-16',
                  'address': ['Carrefour des Deux Églises, Akwa', 'Douala, Cameroun']}]}
ROWS_BY_PARENT["ru-north-africa"] = ROWS + ROWS_BY_PARENT["ru-north-africa"]
ENGLISH_NAMES = {item["id"]: item["name"] for rows in ROWS_BY_PARENT.values() for item in rows}
ENGLISH_SEATS = {item["seat"]: item["seat"] for rows in ROWS_BY_PARENT.values() for item in rows if item.get("seat")}

EXPECTED = {"ru-north-africa": 27, "ax-cameroon": 2}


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
    if item.get("emails"):
        contacts = item.get("contact_sources") or []
        if not 1 <= len(contacts) <= 3 or not all(
                url.startswith("https://") for url in contacts):
            raise ValueError("%s lacks valid contact sources" % item.get("id"))
        if item.get("contact_checked") != item["checked"]:
            raise ValueError("%s lacks a matching contact date" % item.get("id"))
    rendered = json.dumps(item, ensure_ascii=False)
    if any(mark in rendered for mark in ("\u2013", "\u2014", "\ufffd")):
        raise ValueError("%s carries forbidden punctuation or encoding" %
                         item.get("id"))
    return item


def build():
    payloads = {}
    seen = set(ROWS_BY_PARENT)
    for parent, source_rows in ROWS_BY_PARENT.items():
        rows = []
        for source in source_rows:
            item = clean(source)
            row_id = item.get("id")
            if not row_id or row_id in seen:
                raise ValueError("duplicate or missing id: %s" % row_id)
            if not re.fullmatch(r"[a-z0-9-]+", row_id):
                raise ValueError("%s is not a stable ASCII id" % row_id)
            if item.get("parent") != parent:
                raise ValueError("%s hangs off the wrong parent" % row_id)
            if item.get("country") != "CM":
                raise ValueError("%s is outside Cameroon" % row_id)
            if item.get("kind") != ("diocese" if item["rank"] == "Deanery" else "parish"):
                raise ValueError("%s has an unsupported kind" % row_id)
            if not item.get("name") or not item.get("local"):
                raise ValueError("%s lacks a usable name" % row_id)
            seen.add(row_id)
            rows.append(item)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s must contain exactly %d Cameroon rows" % (parent, EXPECTED[parent]))
        payloads[parent] = {"v": 1, "parent": parent, "country": "CM", "rows": rows}
    if set(ENGLISH_NAMES) != seen - set(ROWS_BY_PARENT):
        raise ValueError("Cameroon English name map is out of sync")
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
        print("directory Cameroon: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("Cameroon: 25 Moscow parishes and 2 deaneries, 2 Alexandrian places of worship")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
