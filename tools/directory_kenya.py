#!/usr/bin/env python3
"""Current officially named Eastern Orthodox bodies in Kenya.

The current Alexandrian register establishes four Kenyan eparchies. The
official Eldoret diocesan roster supplies sixty-three exact worship-body
names. Patriarchal and local sources identify additional Nairobi and Kisumu
worship sites. The Russian Church's current South African Diocese reports 136
Kenyan parishes across ten named deaneries. Official records identify 83 of
those parishes exactly. Aggregate-only and conflicting records remain in the companion
candidate ledger.

    python tools/directory_kenya.py --check
    python tools/directory_kenya.py --dump
"""

import argparse
import json
import re
import sys


CHECKED = "2026-11-15"
FOLLOWUP_CHECKED = "2026-12-16"

AX_NAIROBI = (
    "https://www.patriarchateofalexandria.com/archdioceses/"
    "holy-archdiocese-of-nairobi/?lang=en"
)
NAIROBI_CATHEDRAL = "https://stsanargyroike.org/metropolis-of-nairobi/"
ELDORET_ROSTER = "https://eldometropolis.org/parishes-clergy/"
AX_ELDORET = (
    "https://www.patriarchateofalexandria.com/archdioceses/"
    "holy-diocese-of-nieri-and-mount-kenya/?lang=en"
)
RU_DIOCESE = (
    "https://exarchate-africa.ru/en/dioceses_cat/south-african-diocese/"
)
RU_DIOCESE_RU = (
    "https://exarchate-africa.ru/dioceses_cat/yuzhno-afrikanskaya-eparhiya/"
)
RU_VISIT = (
    "https://exarchate-africa.ru/en/news/"
    "the-archpastoral-visit-of-the-patriarchal-exarch-of-africa-to-"
    "kenya-has-come-to-an-end/"
)
RU_MERU_GREGORY = (
    "https://exarchate-africa.ru/en/news/"
    "the-patriarchal-exarch-of-africa-celebrated-the-liturgy-at-the-"
    "parish-of-st-gregory-the-theologian-in-the-kenyan-deanery-of-mero/"
)
RU_MERU_JAMES = (
    "https://exarchate-africa.ru/en/news/"
    "metropolitan-konstantin-performed-the-rite-of-laying-the-foundation-"
    "stone-for-the-church-of-st-james-the-apostle-and-administered-the-"
    "sacrament-of-baptism-in-the-kenyan-deanery-of-meru/"
)
RU_NAIROBI = (
    "https://exarchate-africa.ru/en/news/"
    "on-the-11th-sunday-after-pentecost-metropolitan-konstantin-"
    "celebrated-the-liturgy-at-the-parish-of-the-great-martyr-"
    "panteleimon-in-the-capital-of-kenya/"
)
RU_NAIVASHA = (
    "https://exarchate-africa.ru/en/news/"
    "the-patriarchal-exarch-of-africa-celebrated-the-liturgy-at-the-"
    "life-giving-trinity-parish-in-naivasha-kenya/"
)
RU_LUGARI = (
    "https://exarchate-africa.ru/en/news/"
    "the-patriarchal-exarch-of-africa-visited-parishes-in-the-lugari-"
    "deanery-in-kenya/"
)
RU_VIHIGA = (
    "https://exarchate-africa.ru/en/news/"
    "metropolitan-konstantin-consecrated-a-church-dedicated-to-saints-"
    "cosmas-and-damian-the-holy-unmercenaries-in-kenya-and-celebrated-"
    "the-liturgy-there/"
)
RU_KAKAMEGA = (
    "https://exarchate-africa.ru/en/news/"
    "on-the-feast-of-the-transfiguration-of-the-lord-metropolitan-"
    "konstantin-celebrated-the-liturgy-at-the-st-panteleimon-parish-in-"
    "the-village-of-ebuyangu-kenya/"
)
RU_MIGORI = (
    "https://exarchate-africa.ru/en/news/"
    "metropolitan-konstantin-consecrated-a-church-dedicated-to-st-"
    "athanasius-the-great-in-the-village-of-nyabigege-kenya/"
)
RU_MIGORI_MEETING = (
    "https://exarchate-africa.ru/en/news/"
    "the-patriarchal-exarch-of-africa-held-a-meeting-of-the-migori-"
    "deanery-kenya/"
)
RU_HOMA_BAY = (
    "https://exarchate-africa.ru/en/news/"
    "metropolitan-konstantin-celebrated-the-liturgy-at-the-parish-of-"
    "st-mark-the-apostle-in-the-homabay-deanery-kenya/"
)
RU_NYERI = (
    "https://exarchate-africa.ru/en/news/"
    "the-patriarchal-exarch-of-africa-metropolitan-constantine-has-"
    "begun-his-visit-to-kenya/"
)
RU_MBOLOLO = (
    "https://exarchate-africa.ru/novosti/"
    "v-s-mbololo-keniya-osvyashhen-novyj-uchastok-pod-stroitelstvo-"
    "hrama-prepodobnogo-pimena-velikogo/"
)


def body(row_id, parent, name, local, seat, rank, sources, address=None,
         site=None, founded=None):
    row = {
        "id": row_id,
        "parent": parent,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "country": "KE",
        "sources": sources,
    }
    if seat:
        row["seat"] = seat
    if address:
        row["address"] = address
    if site:
        row["site"] = site
    if founded:
        row["founded"] = founded
    return row


NAIROBI_ROWS = [
    body(
        "ke-ax-nairobi-anargyroi-cathedral",
        "ax-nairobi",
        "Patriarchal Cathedral of Sts Anargyroi Greek Orthodox Church",
        "Patriarchal Cathedral of Sts Anargyroi Greek Orthodox Church",
        "Nairobi",
        "Cathedral",
        [NAIROBI_CATHEDRAL, AX_NAIROBI],
        ["6 Valley Rd", "Nairobi, Kenya"],
        "https://stsanargyroike.org/",
        ["Our parish was founded in 1953."],
    ),
    dict(body(
        "ke-ax-dagoretti-corner-saints-nektarios-irene",
        "ax-nairobi",
        "Saints Nektarios and Irene Orthodox Church",
        "Saints Nektarios and Irene Orthodox Church",
        "Dagoretti Corner, Nairobi",
        "Parish",
        [
            "https://orthodoxmission.org.gr/2026/12/i-orthodoxia-in-western-kenya/",
            "https://orthodox-world.org/en/i/27206/kenya/nairobi-area/nairobi/church/sts.-nectarios-and-irene-orthodox-church",
        ],
        ["Dagoretti Corner", "Nairobi, Kenya"],
    ), checked="2026-12-16"),
]

KISUMU_ROWS = [
    dict(body(
        "ke-ax-gimengwa-saint-andrew",
        "ax-kisumu",
        "Saint Andrew the Apostle Orthodox Church",
        "Saint Andrew the Apostle Orthodox Church",
        "Gimengwa",
        "Parish",
        [
            "https://www.patriarchateofalexandria.com/"
            "o-patriarchis-alexandreias-enthronise-ton-neon-eparchioycho-"
            "episkopo-kisoymoy-kai-dytikis-kenyas/",
            "https://orthochristian.com/117751.html",
            "https://www.youtube.com/watch?v=STC-pL2CQ9A",
        ],
        ["Gimengwa", "Vihiga County, Kenya"],
    ), checked=FOLLOWUP_CHECKED),
    dict(body(
        "ke-ax-igonyi-dormition-cathedral", "ax-kisumu",
        "Dormition of the Theotokos Orthodox Cathedral",
        "Dormition of the Theotokos Orthodox Cathedral", "Igonyi", "Cathedral",
        [
            "https://www.patriarchateofalexandria.com/"
            "the-patriarch-of-alexandria-on-a-missionary-journey-through-west-kenya/?lang=en",
            "https://saltalas.com/salt-issues/1-22a17/",
            "https://eldometropolis.org/"
            "patriarch-theodoros-ii-leads-trisagion-service-for-bishop-athanasios/",
        ],
        ["Igonyi, Vihiga County, Kenya"],
    ), checked=FOLLOWUP_CHECKED),
    dict(body(
        "ke-ax-panagia-tricherousa-monastery", "ax-kisumu",
        "Holy Monastery of Panagia Tricherousa",
        "Ἱερὰ Μονὴ Παναγίας Τριχερούσης", None, "Monastery",
        [
            "https://impanagiatriherusa18.blogspot.com/",
            "https://orthodoxprojects.org/h-m-panagia-triherousa-1",
            "https://www.orthodoxianewsagency.gr/patriarxeia/"
            "patriarxio_aleksandrias/o-patriarxis-alenadreias-stin-notioanatoliki-kenya/",
        ],
        ["P.O. Box 36-50311", "Wodanga, Kenya"],
        "https://impanagiatriherusa18.blogspot.com/",
    ), kind="monastery", checked=FOLLOWUP_CHECKED,
        emails=["i.m.panagias.triheroysis.kenya@gmail.com"],
        phones=["+254 716 852124"],
        contact_sources=["https://impanagiatriherusa18.blogspot.com/p/18.html"],
        contact_checked=FOLLOWUP_CHECKED),
]


# Exact current roster labels. Most carry their locality in the label itself.
# The locality-free and grouped labels remain locality-free rather than being
# expanded from copied template fields on their individual pages.
ELDORET_LIST = [
    ("archangel-michael-community", "Archangel Michael Community", None,
     "Community"),
    ("archangels-michael-and-gabriel-kabasgei",
     "Archangels Michael And Gabriel Kabasgei", "Kabasgei", "Parish"),
    ("holy-announciation-kisarich", "Holy Announciation Kisarich",
     "Kisarich", "Parish"),
    ("holy-apostles-eldoret-town", "Holy Apostles Eldoret Town", "Eldoret",
     "Parish"),
    ("holy-ascension-kapkoros", "Holy Ascension Kapkoros", "Kapkoros",
     "Parish"),
    ("holy-cross-chepkakwen", "Holy Cross Chepkakwen", "Chepkakwen",
     "Parish"),
    ("holy-dormition-chepchori", "Holy Dormition Chepchori", "Chepchori",
     "Parish"),
    ("holy-resurrection-koromait", "Holy Resurrection Koromait", "Koromait",
     "Parish"),
    ("holy-resurrection-serem", "Holy Resurrection Serem", "Serem",
     "Parish"),
    ("holy-transfiguration-kipchekwen", "Holy Transfiguration Kipchekwen",
     "Kipchekwen", "Parish"),
    ("holy-trinity-sarura", "Holy Trinity Sarura", "Sarura", "Parish"),
    ("st-andreas-chemelil", "St. Andreas Chemelil", "Chemelil", "Parish"),
    ("st-andrews-community", "St.Andrews Community", None, "Community"),
    ("st-anne-chepkor", "St.Anne Chepkor", "Chepkor", "Parish"),
    ("st-anthimos-enego", "St. Anthimos Enego", "Enego", "Parish"),
    ("st-anthony-kapkechui", "St. Anthony Kapkechui", "Kapkechui",
     "Parish"),
    ("st-athanasios-bomet", "St. Athanasios Bomet", "Bomet", "Parish"),
    ("st-athanasios-chepsaita", "St. Athanasios Chepsaita", "Chepsaita",
     "Parish"),
    ("st-barnabas-nyinyira", "St. Barnabas Nyinyira", "Nyinyira",
     "Parish"),
    ("st-basil-chepkenduon", "St. Basil Chepkenduon", "Chepkenduon",
     "Parish"),
    ("st-catherine-and-photini-napetit", "St. Catherine And Photini Napetit",
     "Napetit", "Parish"),
    ("st-cyril-and-methodios-kamobon", "St. Cyril And Methodios Kamobon",
     "Kamobon", "Parish"),
    ("st-dionysios-kemeloi", "St. Dionysios Kemeloi", "Kemeloi", "Parish"),
    ("st-ephraim-mubare", "St. Ephraim Mubare", "Mubare", "Parish"),
    ("st-george-and-cosmas-kitaor", "St. George And Cosmas Kitaor", "Kitaor",
     "Parish"),
    ("st-george-community", "St.George Community", None, "Community"),
    ("st-george-kamogoywo", "St. George Kamogoywo", "Kamogoywo", "Parish"),
    ("st-hellen-and-constantine-chemogong",
     "St. Hellen And Constantine Chemogong'", "Chemogong'", "Parish"),
    ("st-hellen-and-constantine-kereri",
     "St. Hellen And Constantine Kereri", "Kereri", "Parish"),
    ("st-herman-of-alaska-ngechepcha", "St. Herman Of Alaska Ng'echepcha",
     "Ng'echepcha", "Parish"),
    ("st-irine-chemase", "St. Irine Chemase", "Chemase", "Parish"),
    ("st-irine-kamaitgok", "St. Irine Kamaitgok", "Kamaitgok", "Parish"),
    ("st-james-chemonoi", "St. James Chemonoi", "Chemonoi", "Parish"),
    ("st-john-the-baptist-lodwar", "St. John The Baptist Lodwar", "Lodwar",
     "Parish"),
    ("st-john-the-baptist-siginwai", "St. John The Baptist Siginwai",
     "Siginwai", "Parish"),
    ("st-katherine-kamasia", "St. Katherine Kamasia", "Kamasia", "Parish"),
    ("st-kyriaki-chepkiwis", "St. Kyriaki Chepkiwis", "Chepkiwis", "Parish"),
    ("st-luke-chepterit", "St. Luke Chepterit", "Chepterit", "Parish"),
    ("st-marina-kiboine", "St. Marina Kiboine", "Kiboine", "Parish"),
    ("st-mark-cathedral-kapsabet", "St. Mark Cathedral Kapsabet", "Kapsabet",
     "Cathedral"),
    ("st-mark-nakuutan", "St. Mark Nakuutan", "Nakuutan", "Parish"),
    ("st-marys-kaborok", "St. Marys Kaborok", "Kaborok", "Parish"),
    ("st-marys-st-george-st-andrew-communities",
     "St. Marys /St. George/St.Andrew Communities", None, "Parish Group"),
    ("st-nektarios-chebugundi", "St. Nektarios Chebugundi", "Chebugundi",
     "Parish"),
    ("st-nektarios-lemook", "St. Nektarios Lemook", "Lemook", "Parish"),
    ("st-nicholas-kiptaruswo", "St. Nicholas Kiptaruswo", "Kiptaruswo",
     "Parish"),
    ("st-nicholas-lokichar", "St.Nicholas Lokichar", "Lokichar", "Parish"),
    ("st-nicodemus-kamarich", "St. Nicodemus Kamarich", "Kamarich",
     "Parish"),
    ("st-nina-kesengei", "St. Nina Kesengei", "Kesengei", "Parish"),
    ("st-paisios-iboe", "St. Paisios Iboe", "Iboe", "Parish"),
    ("st-paisios-the-athonite-lebelen", "St. Paisios The Athonite Lebelen",
     "Lebelen", "Parish"),
    ("st-panteleimon-kenyor", "St. Panteleimon Kenyor", "Kenyor", "Parish"),
    ("st-paul-community", "St. Paul Community", None, "Community"),
    ("st-paul-kobos", "St. Paul Kobos", "Kobos", "Parish"),
    ("st-peter-and-paul-chebarus", "St. Peter And Paul Chebarus", "Chebarus",
     "Parish"),
    ("st-peter-loupwala", "St. Peter Loupwala", "Loupwala", "Parish"),
    ("st-peters", "St. Peters", None, "Parish"),
    ("st-peters-kapkechui", "St. Peters Kapkechui", "Kapkechui", "Parish"),
    ("st-sarvas-chepkuny", "St. Sarvas Chepkuny", "Chepkuny", "Parish"),
    ("st-stephen-chemororoch", "St. Stephen Chemororoch", "Chemororoch",
     "Parish"),
    ("st-styllianos-morongiot", "St. Styllianos Morong'iot", "Morong'iot",
     "Parish"),
    ("virgin-mary-ratinwet", "Virgin Mary Ratinwet", "Ratinwet", "Parish"),
    ("virgin-mary-students-chapel",
     "Virgin Mary - Bishop Makarios Secondary Chapel", None, "Chapel"),
]


ELDORET_MARABA_DEANERY = {
    "id": "ke-ax-eldoret-maraba-deanery",
    "parent": "ax-eldoret",
    "kind": "diocese",
    "rank": "Deanery",
    "name": "Maraba Deanery",
    "local": "Maraba Deanery",
    "seat": "Maraba",
    "country": "KE",
    "checked": "2026-12-16",
    "sources": [
        "https://eldometropolis.org/archdiocese-to-host-students-retreat-2026/",
        "https://ampelonas-trygetes.blogspot.com/2023/09/?m=0",
        "https://www.iebc.or.ke/uploads/resources/e7qk2EzbkX.pdf#page=134"
    ]
}
ELDORET_UPDATES = {
    "ke-ax-eldoret-st-mark-cathedral-kapsabet": {
        "name": "Saint Mark Orthodox Cathedral in Kapsabet",
        "local": "St. Mark Orthodox Cathedral Kapsabet",
        "dedication": "Saint Mark the Apostle and Evangelist",
        "checked": "2026-12-16",
        "address": [
            "Kapsabet, Nandi County, Kenya"
        ],
        "sources": [
            "https://www.patriarchateofalexandria.com/enthronisi-toy-protoy-mitropolitoy-elntoret-kai-oloklirosi-tis-patriarchikis-poimantikis-episkepseos-stin-kenya/",
            "https://eldometropolis.org/mr-julius-ordained-to-the-holy-diaconate/"
        ]
    },
    "ke-ax-eldoret-virgin-mary-ratinwet": {
        "parent": "ke-ax-eldoret-maraba-deanery",
        "address": [
            "Ratinwet, Kemeloi-Maraba, Aldai, Nandi County, Kenya"
        ],
        "checked": "2026-12-16",
        "sources": [
            "https://eldometropolis.org/branch/virgin-mary-ratinwet/",
            "https://www.iebc.or.ke/uploads/resources/e7qk2EzbkX.pdf#page=134",
            "https://ampelonas-trygetes.blogspot.com/2023/09/?m=0"
        ]
    }
}


def eldoret_rows():
    rows = [ELDORET_MARABA_DEANERY]
    for slug, name, seat, rank in ELDORET_LIST:
        detail = "https://eldometropolis.org/branch/%s/" % slug
        entry = body(
            "ke-ax-eldoret-%s" % slug,
            "ax-eldoret",
            name,
            name,
            seat,
            rank,
            [ELDORET_ROSTER, detail, AX_ELDORET],
        )
        entry.update(ELDORET_UPDATES.get(entry["id"], {}))
        rows.append(entry)
    return rows


def ru(row_id, name, seat, sources, rank="Parish"):
    # Official English records supply the default local form. Exact Russian
    # forms from Russian-only records replace it below.
    return body(
        "ke-ru-%s" % row_id,
        "ru-south-africa",
        name,
        name,
        seat,
        rank,
        sources,
    )


RU_ROWS = [
    # The nine exact contact parishes in the current 136-parish roster.
    ru("buyangu-nectarios", "Parish of St. Nectarios of Aegina", "Buyangu",
       [RU_DIOCESE, RU_VIHIGA]),
    ru("mbololo-pimen", "Parish of St. Pimen the Great", "Mbololo",
       [RU_DIOCESE, RU_MBOLOLO]),
    ru("gombe-andrew", "Parish of the Apostle Andrew", "Gombe",
       [RU_DIOCESE]),
    ru("kipkaren-james", "Parish of the Apostle James", "Kipkaren",
       [RU_DIOCESE]),
    ru("mworoga-tikhon",
       "Parish of St. Tikhon, Patriarch of Moscow and All Russia", "Mworoga",
       [RU_DIOCESE]),
    ru("oyani-alexander-nevsky",
       "Parish of the Holy Right-Believing Prince Alexander Nevsky", "Oyani",
       [RU_DIOCESE, RU_MIGORI]),
    ru("tilolwo-constantine-helena",
       "Parish of the Equal-to-the-Apostles Constantine and Helena", "Tilolwo",
       [RU_DIOCESE, RU_VISIT]),
    ru("gitima-sophia", "Parish of the Martyr Sophia", "Gitima",
       [RU_DIOCESE, RU_NYERI]),
    ru("malunge-macarius-kalyazin", "Parish of St. Macarius of Kalyazin",
       "Malunge", [RU_DIOCESE]),

    # Exact bodies named during the current August 2026 Kenya visitation.
    ru("ngarendare-gregory", "Parish of St. Gregory the Theologian",
       "Ngarendare", [RU_VISIT, RU_MERU_GREGORY]),
    ru("gitongo-john-nativity",
       "Parish of the Nativity of St. John the Forerunner", "Gitongo",
       [RU_VISIT, RU_MERU_GREGORY]),
    ru("kiambogo-nicholas", "Parish of St. Nicholas the Wonderworker",
       "Kiambogo", [RU_VISIT, RU_MERU_GREGORY]),
    ru("igembe-james-alphaeus",
       "Parish of the Apostle James the Son of Alphaeus", "Igembe",
       [RU_VISIT, RU_MERU_JAMES]),
    ru("antuamvuo-athanasius", "Parish of St. Athanasius the Great",
       "Antuamvuo", [RU_VISIT, RU_MERU_JAMES]),
    ru("naivasha-trinity", "Life-Giving Trinity Parish", "Naivasha",
       [RU_VISIT, RU_NAIVASHA]),
    ru("nyabini-nectarios", "Parish of St. Nektarios of Aegina", "Nyabini",
       [RU_VISIT, RU_NAIVASHA]),
    ru("mutonyora-mary-egypt", "Parish of the Venerable Mary of Egypt",
       "Mutonyora", [RU_VISIT, RU_NAIVASHA]),
    ru("nairobi-panteleimon",
       "Parish of the Great Martyr and Healer Panteleimon", "Nairobi",
       [RU_VISIT, RU_NAIROBI]),
    ru("ngamba-george", "Parish of St. George the Victorious", "Ngamba",
       [RU_VISIT, RU_NAIROBI]),
    ru("baringo-john-alexander",
       "Parish of St. John the Forerunner and Hieromartyr Alexander Parusnikov",
       "Nginian", [RU_VISIT, RU_LUGARI]),
    ru("marakusi-paul", "Parish of the Apostle Paul", "Marakusi",
       [RU_VISIT, RU_LUGARI]),
    ru("mulovol-cosmas-damian",
       "Church of Saints Cosmas and Damian, Martyrs of Rome", "Mulovol",
       [RU_VISIT, RU_VIHIGA], rank="Church"),
    ru("kapsayon-cyprian", "Parish of St. Cyprian of Carthage", "Kapsayon",
       [RU_VISIT,
        "https://exarchate-africa.ru/donations/"
        "postroim-hram-v-chest-svyatitelya-kipriana-karfagenskogo-v-kenii/"]),
    ru("kapasianga-elijah", "Parish of the Prophet Elijah", "Kapasianga",
       [RU_VISIT, RU_VIHIGA]),
    ru("ebuyangu-panteleimon",
       "Parish of the Great Martyr and Healer Panteleimon", "Ebuyangu",
       [RU_VISIT, RU_KAKAMEGA]),
    ru("essaba-john-kalita", "Parish of the Righteous Prince John Kalita",
       "Essaba", [RU_VISIT, RU_KAKAMEGA]),
    ru("ramula-mary-egypt", "Parish of St. Mary of Egypt", "Ramula",
       [RU_VISIT, RU_KAKAMEGA]),
    ru("ketim-peter", "Parish of the Apostle Peter", "Ketim", [RU_VISIT]),
    ru("kisarich-james-zebedee",
       "Parish of St. James the Son of Zebedee", "Kisarich", [RU_VISIT]),
    ru("chemelil-zosima", "Parish of St. Zosima of Solovki", "Chemelil",
       [RU_VISIT]),
    ru("nyabigege-athanasius", "Parish of St. Athanasius the Great",
       "Nyabigege", [RU_VISIT, RU_MIGORI]),
    ru("manyatta-john-baptist", "Parish of St. John the Baptist", "Manyatta",
       [RU_VISIT, RU_MIGORI]),
    ru("bvare-philotheus", "Parish of the Martyr Philotheus of Samosata",
       "Bvare", [RU_VISIT, RU_MIGORI_MEETING]),
    ru("sanjweru-mark", "Parish of the Apostle Mark", "Sanjweru",
       [RU_VISIT, RU_HOMA_BAY]),
    ru("kibwer-barnabas", "Parish of the Apostle Barnabas", "Kibwer",
       [RU_VISIT, RU_HOMA_BAY]),
    ru("godkeyo-nectarios", "Parish of St. Nektarios of Aegina", "Godkeyo",
       [RU_VISIT, RU_HOMA_BAY]),

    # Other exact bodies with direct official activity in 2026.
    ru("nairobi-sergius", "Parish of St. Sergius of Radonezh", "Nairobi", [
        "https://exarchate-africa.ru/novosti/"
        "sovershena-liturgiya-na-novom-prihode-v-chest-prepodobnogo-sergiya-"
        "radonezhskogo-v-stolicze-kenii/"
    ]),
    ru("maseno-irene", "Parish of the Great Martyr Irene", "Maseno", [
        "https://exarchate-africa.ru/en/news/"
        "father-alexander-otoli-rector-of-the-parishes-of-the-great-martyr-"
        "irene-and-the-first-martyr-stephen-in-the-kakamega-deanery-in-"
        "kenya-has-passed-away/"
    ]),
    ru("ebaya-stephen", "Parish of the First Martyr and Archdeacon Stephen",
       "Ebaya", [
        "https://exarchate-africa.ru/en/news/"
        "father-alexander-otoli-rector-of-the-parishes-of-the-great-martyr-"
        "irene-and-the-first-martyr-stephen-in-the-kakamega-deanery-in-"
        "kenya-has-passed-away/"
    ]),
    ru("nyamilu-basil", "Parish of St. Basil the Great", "Nyamilu", [
        "https://exarchate-africa.ru/novosti/"
        "postroeno-novoe-uchebnoe-zdanie-v-obrazovatelnom-czentre-"
        "svyatitelya-vasiliya-velikogo-v-kenii/"
    ]),
    ru("tumaini-john-shanghai", "Parish of St. John of Shanghai", "Tumaini",
       ["https://exarchate-africa.ru/novosti/"
        "v-blagochinii-nieri-keniya-osvyashhen-novyj-zemelnyj-uchastok-pod-"
        "prihodskuyu-fermu/"]),
    ru("kahuho-nicholas", "Church of St. Nicholas the Wonderworker", "Kahuho",
       ["https://exarchate-africa.ru/novosti/"
        "pashalnye-torzhestva-i-tainstvo-kreshheniya-sostoyalis-na-"
        "nikolskom-prihode-v-kenijskom-blagochinii-nieri/"], rank="Church"),
    ru("kinangop-joseph", "Parish of St. Joseph the Betrothed", "Kinangop", [
        "https://exarchate-africa.ru/en/news/"
        "easter-celebrations-and-charity-events-held-in-the-central-"
        "deanery-of-kenya/"
    ]),
    ru("ndenderu-gerasimos", "Parish of St. Gerasimos of the Jordan",
       "Ndenderu", ["https://exarchate-africa.ru/novosti/"
        "v-czentralnom-blagochinii-kenii-provedeno-sobranie-molodezhnogo-"
        "aktiva-i-pedagogov-voskresnyh-shkol/"]),
    ru("panpaper-community", "Orthodox Community in Panpaper", "Panpaper", [
        "https://exarchate-africa.ru/novosti/"
        "sovershena-pervaya-liturgiya-v-novoj-obshhine-v-s-panpejper-na-"
        "zapade-kenii/"
    ], rank="Community"),
    ru("mlimani-demetrius",
       "Church of the Great Martyr Demetrius of Thessaloniki", "Mlimani", [
        "https://exarchate-africa.ru/novosti/"
        "ierej-georgij-maksimov-sovershil-poezdku-v-keniyu/"
    ], rank="Church"),
    ru("indagalasia-vladimir",
       "Parish of the Equal-to-the-Apostles Prince Vladimir", "Indagalasia", [
        "https://exarchate-africa.ru/novosti/"
        "v-blagochinii-kakamega-keniya-sostoyalos-obshhee-sobranie-"
        "duhovenstva/"
    ]),
    ru("bukura-mark", "Parish of the Apostle Mark", "Bukura", [
        "https://exarchate-africa.ru/novosti/"
        "na-prihode-apostola-marka-v-kenijskom-blagochinii-kakamega-"
        "sostoyalos-obshhee-sobranie-duhovenstva/"
    ]),

    # Exact official bodies confirmed by direct activity in 2024 or 2025.
    ru("zimmerman-catherine", "Parish of the Great Martyr Catherine",
       "Zimmerman", ["https://exarchate-africa.ru/novosti/"
        "patriarshij-ekzarh-afriki-sovershil-liturgiyu-na-prihode-"
        "velikomucheniczy-ekateriny-v-prigorode-stoliczy-kenii/"]),
    ru("kikuyu-george", "Parish of the Great Martyr George the Victory-Bearer",
       "Kikuyu", ["https://exarchate-africa.ru/en/news/"
        "the-rector-of-the-parish-of-the-great-martyr-george-the-victory-"
        "bearer-in-the-central-deanery-of-kenya-priest-ephraim-kimani-has-"
        "reposed-in-the-lord/"]),
    ru("limuru-lazarus", "Parish of St. Lazarus", "Limuru", [
        "https://exarchate-africa.ru/en/news/"
        "patriarchal-exarch-of-africa-visits-central-deanery-parishes-in-"
        "kenya/"
    ]),
    ru("munzasti-moses-black", "Parish of St. Moses the Black", "Munzasti", [
        "https://exarchate-africa.ru/novosti/"
        "v-blagochinii-vihiga-keniya-zavershilsya-dvuhdnevnyj-obuchayushhij-"
        "seminar-dlya-miryan/"
    ]),
    ru("kaptendje-vladimir",
       "Parish of the Equal-to-the-Apostles Prince Vladimir", "Kaptendje", [
        "https://exarchate-africa.ru/novosti/"
        "v-den-poprazdnstva-preobrazheniya-gospodnya-mitropolit-konstantin-"
        "sovershil-liturgiyu-v-blagochinii-vihiga-keniya/"
    ]),
    ru("siyakuti-james-brother",
       "Parish of the Apostle James, Brother of the Lord", "Siyakuti", [
        "https://exarchate-africa.ru/novosti/"
        "zavershilas-poezdka-patriarshego-ekzarha-afriki-v-keniyu-2/"
    ]),
    ru("siala-gerasimos", "Parish of St. Gerasimos of the Jordan", "Siala", [
        "https://exarchate-africa.ru/en/news/"
        "the-rector-of-the-parish-of-st-gerasimos-of-the-jordan-in-kenya-"
        "priest-charles-otieno-has-departed-unto-the-lord/"
    ]),
    ru("sio-port-paul", "Parish of the Apostle Paul", "Sio Port", [
        "https://exarchate-africa.ru/novosti/"
        "sostoyalos-sobranie-duhovenstva-na-prihode-apostola-pavla-v-"
        "blagochinii-kakamega-keniya/"
    ]),
    ru("bukura-george", "Parish of the Great Martyr George the Victory-Bearer",
       "Bukura", [
        "https://exarchate-africa.ru/en/news/"
        "metropolitan-konstantin-of-zaraysk-consecrates-a-church-in-kenyan-"
        "village-of-bukura/",
        "https://exarchate-africa.ru/novosti/"
        "priobreten-uchastok-zemli-dlya-prihoda-velikomuchenika-georgiya-"
        "pobedonoscza-v-blagochinii-kakamega-keniya/"
    ]),
    ru("ugundja-anastasia",
       "Parish of the Great Martyr Anastasia the Deliverer from Potions",
       "Ugundja", ["https://exarchate-africa.ru/novosti/"
        "zavershilas-poezdka-patriarshego-ekzarha-afriki-v-keniyu-2/"]),
    ru("lugari-dormition", "Parish of the Dormition of the Most Holy Theotokos",
       "Lugari", ["https://exarchate-africa.ru/novosti/"
        "patriarshij-ekzarh-afriki-posetil-prihody-blagochiniya-lugari-"
        "keniya/"]),
    ru("kaluli-entrance-theotokos",
       "Parish of the Entrance of the Most Holy Theotokos into the Temple",
       "Kaluli", ["https://exarchate-africa.ru/novosti/"
        "zavershilas-poezdka-patriarshego-ekzarha-afriki-v-keniyu-2/"]),
    ru("kirindine-mark", "Parish of the Apostle Mark", "Kirindine", [
        "https://exarchate-africa.ru/novosti/"
        "zavershilas-poezdka-patriarshego-ekzarha-afriki-v-keniyu-2/"
    ]),
    ru("kaongo-archangel-michael",
       "Church of the Archangel Michael and the Other Bodiless Powers",
       "Kaongo", ["https://exarchate-africa.ru/novosti/"
        "zavershilas-poezdka-patriarshego-ekzarha-afriki-v-keniyu-2/"],
       rank="Church Under Construction"),
    ru("kairune-theotokos", "Parish of the Most Holy Theotokos", "Kairune", [
        "https://exarchate-africa.ru/novosti/"
        "v-novogodnyuyu-noch-sovershena-liturgiya-na-prihode-presvyatoj-"
        "bogorodiczy-v-blagochinii-meru-keniya/"
    ]),
    ru("giti-macarius", "Parish of St. Macarius", "Giti", [
        "https://exarchate-africa.ru/novosti/"
        "v-pyatniczu-pervoj-sedmiczy-velikogo-posta-v-blagochinii-meru-"
        "keniya-sovershena-liturgiya-prezhdeosvyashhennyh-darov/"
    ]),
    ru("michiamikuru-john-theologian", "Church of the Apostle John the Theologian",
       "Michiamikuru", ["https://exarchate-africa.ru/en/news/"
        "a-new-temporary-church-built-for-the-growing-orthodox-community-in-"
        "the-kenyan-village-of-michiamikuru/"], rank="Church"),
    ru("mikinduri-john-climacus", "Parish of St. John Climacus", "Mikinduri", [
        "https://exarchate-africa.ru/novosti/"
        "v-nedelyu-vseh-svyatyh-v-voskresnyh-shkolah-v-kenijskom-meru-"
        "proshli-zanyatiya-dlya-detej-i-podrostkov/"
    ]),
    ru("aito-james", "Parish of the Apostle James", "Aito", [
        "https://exarchate-africa.ru/novosti/"
        "sostoyalos-ocherednoe-sobranie-duhovenstva-blagochiniya-meru/"
    ]),
    ru("migori-gregory", "Parish of St. Gregory the Theologian", "Migori", [
        "https://exarchate-africa.ru/novosti/"
        "otoshel-ko-gospodu-nastoyatel-prihoda-svyatitelya-grigoriya-"
        "bogoslova-v-g-migori-keniya-ierej-timofej-opino/"
    ]),
    ru("kamaichkok-irene", "Parish of the Great Martyr Irene", "Kamaichkok", [
        "https://exarchate-africa.ru/novosti/"
        "na-prihode-velikomucheniczy-ekateriny-v-blagochinii-nandi-keniya-"
        "kreshheny-semero-mestnyh-zhitelej/"
    ]),
    ru("matara-catherine", "Parish of the Great Martyr Catherine", "Matara", [
        "https://exarchate-africa.ru/novosti/"
        "na-prihode-velikomucheniczy-ekateriny-v-blagochinii-nandi-keniya-"
        "kreshheny-semero-mestnyh-zhitelej/"
    ]),
    ru("chemobo-stylianos", "Parish of St. Stylianos of Paphlagonia", "Chemobo",
       ["https://exarchate-africa.ru/novosti/"
        "na-prihode-velikomucheniczy-ekateriny-v-blagochinii-nandi-keniya-"
        "kreshheny-semero-mestnyh-zhitelej/"]),
    ru("kibora-luke", "Parish of the Apostle Luke", "Kibora", [
        "https://exarchate-africa.ru/novosti/"
        "sostoyalis-prosvetitelskie-besedy-na-prihode-apostola-luki-v-"
        "kenijskom-blagochinii-nandi/"
    ]),
    ru("sokosik-seraphim", "Parish of St. Seraphim of Sarov", "Sokosik", [
        "https://exarchate-africa.ru/novosti/"
        "priobreten-tent-dlya-prihoda-prepodobnogo-serafima-v-s-sokosik-"
        "keniya/"
    ]),
    ru("serem-vladimir", "Parish of the Equal-to-the-Apostles Prince Vladimir",
       "Serem", ["https://exarchate-africa.ru/novosti/"
        "v-kenijskom-blagochinii-nandi-sostoyalsya-seminar-dlya-"
        "pravoslavnyh-zhenshhin/"]),
    ru("kapsagawat-dormition",
       "Parish of the Dormition of the Most Holy Theotokos", "Kapsagawat", [
        "https://exarchate-africa.ru/novosti/"
        "v-prazdnik-vvedeniya-vo-hram-presvyatoj-bogorodiczy-v-"
        "blagochinii-nandi-keniya-soborno-sovershena-bozhestvennaya-"
        "liturgiya/"
    ]),
    ru("taunet-andrew", "Church of the Apostle Andrew", "Taunet", [
        "https://exarchate-africa.ru/novosti/"
        "duhovno-prosvetitelskij-czentr-apostola-marka-patriarshego-"
        "ekzarhata-afriki-provel-ryad-obrazovatelnyh-meropriyatij-v-"
        "blagochinii-nandi-keniya/"
    ], rank="Church"),
    ru("kirondio-olga",
       "Parish of the Equal-to-the-Apostles Grand Princess Olga", "Kirondio", [
        "https://exarchate-africa.ru/novosti/"
        "v-kenijskom-blagochinii-nandi-sostoyalis-liturgiya-i-sobranie-"
        "soyuza-pravoslavnyh-materej/"
    ]),
    ru("kiamuiru-tryphon", "Parish of the Martyr Tryphon", "Kiamuiru", [
        "https://exarchate-africa.ru/novosti/"
        "na-prihode-muchenika-trifona-v-blagochinii-nieri-keniya-"
        "priobreten-tent-dlya-bogosluzhenij/"
    ]),
    ru("kigoto-maximus", "Parish of St. Maximus the Confessor", "Kigoto", [
        "https://exarchate-africa.ru/novosti/"
        "v-prazdnik-uspeniya-presvyatoj-bogorodiczy-patriarshij-ekzarh-"
        "afriki-sovershil-liturgiyu-v-g-nakuru-keniya/",
        "https://exarchate-africa.ru/novosti/"
        "prazdnik-svetlogo-hristova-voskreseniya-otmetili-na-prihode-sv-"
        "maksima-v-kenii/"
    ]),
    ru("ochiro-macarius-great", "Parish of St. Macarius the Great", "Ochiro", [
        "https://exarchate-africa.ru/novosti/"
        "v-prazdnik-uspeniya-presvyatoj-bogorodiczy-patriarshij-ekzarh-"
        "afriki-sovershil-liturgiyu-v-g-nakuru-keniya/",
        "https://exarchate-africa.ru/novosti/"
        "20-zhitelej-okruga-homa-bej-keniya-prinyali-svyatoe-kreshhenie/"
    ]),
]


# The official Russian pages use inflected forms in prose. These local labels
# preserve their terminology while normalizing the body name to nominative
# case, as elsewhere in the directory.
RU_LOCAL = {
    "ke-ru-nairobi-sergius":
        "Приход в честь преподобного Сергия Радонежского",
    "ke-ru-nyamilu-basil": "Приход святителя Василия Великого",
    "ke-ru-tumaini-john-shanghai":
        "Приход святителя Иоанна Шанхайского",
    "ke-ru-kahuho-nicholas": "Храм святителя Николая Чудотворца",
    "ke-ru-ndenderu-gerasimos":
        "Приход преподобного Герасима Иорданского",
    "ke-ru-panpaper-community": "Община в с. Панпейпер",
    "ke-ru-mlimani-demetrius":
        "Храм великомученика Димитрия Солунского",
    "ke-ru-indagalasia-vladimir":
        "Приход равноапостольного князя Владимира",
    "ke-ru-bukura-mark": "Приход апостола Марка",
    "ke-ru-zimmerman-catherine":
        "Приход великомученицы Екатерины",
    "ke-ru-munzasti-moses-black": "Приход преподобного Моисея Мурина",
    "ke-ru-kaptendje-vladimir":
        "Приход равноапостольного князя Владимира",
    "ke-ru-siyakuti-james-brother":
        "Приход апостола Иакова, брата Господня",
    "ke-ru-sio-port-paul": "Приход апостола Павла",
    "ke-ru-ugundja-anastasia":
        "Приход великомученицы Анастасии Узорешительницы",
    "ke-ru-lugari-dormition":
        "Приход Успения Пресвятой Богородицы",
    "ke-ru-kaluli-entrance-theotokos":
        "Приход в честь праздника Введения во храм Пресвятой Богородицы",
    "ke-ru-kirindine-mark": "Приход апостола Марка",
    "ke-ru-kaongo-archangel-michael":
        "Храм Архистратига Божия Михаила и прочих Небесных Сил бесплотных",
    "ke-ru-kairune-theotokos": "Приход Пресвятой Богородицы",
    "ke-ru-giti-macarius": "Приход святого Макария",
    "ke-ru-mikinduri-john-climacus":
        "Приход преподобного Иоанна Лествичника",
    "ke-ru-aito-james": "Приход апостола Иакова",
    "ke-ru-migori-gregory": "Приход святителя Григория Богослова",
    "ke-ru-kamaichkok-irene": "Приход великомученицы Ирины",
    "ke-ru-matara-catherine": "Приход великомученицы Екатерины",
    "ke-ru-chemobo-stylianos":
        "Приход преподобного Стилиана Пафлагонского",
    "ke-ru-kibora-luke": "Приход апостола Луки",
    "ke-ru-sokosik-seraphim":
        "Приход преподобного Серафима Саровского",
    "ke-ru-serem-vladimir": "Приход равноапостольного Владимира",
    "ke-ru-kapsagawat-dormition":
        "Приход Успения Пресвятой Богородицы",
    "ke-ru-taunet-andrew": "Храм апостола Андрея",
    "ke-ru-kirondio-olga":
        "Приход святой равноапостольной великой княгини Ольги",
    "ke-ru-kiamuiru-tryphon": "Приход в честь мученика Трифона",
    "ke-ru-kigoto-maximus":
        "Приход преподобного Максима Исповедника",
    "ke-ru-ochiro-macarius-great":
        "Приход преподобного Макария Великого",
}
RUSSIAN_ONLY_ROWS = {
    row["id"] for row in RU_ROWS
    if not any("/en/" in url for url in row["sources"])
}
if set(RU_LOCAL) != RUSSIAN_ONLY_ROWS:
    raise ValueError("Russian local-name map is out of sync")
for ru_row in RU_ROWS:
    if ru_row["id"] in RU_LOCAL:
        ru_row["local"] = RU_LOCAL[ru_row["id"]]


# The diocesan roster supplies a current role contact for each named office
# except Eastern, where the transition is recorded in the candidate ledger.
RU_DEANERY_INFO = [
    ('central', 'Central Deanery of Kenya',
     'Центральное благочиние Республики Кения', 'Nairobi', 'matumbisam99@gmail.com'),
    ('vihiga', 'Vihiga Deanery of Kenya',
     'Благочиние Вихига Республики Кения', 'Buyangu', 'cosmasbidali20@gmail.com'),
    ('eastern', 'Eastern Deanery of Kenya',
     'Восточное благочиние Республики Кения', 'Mbololo', None),
    ('kakamega', 'Kakamega Deanery of Kenya',
     'Благочиние Какамега Республики Кения', 'Gombe', 'ronaldchitwa2020@gmail.com'),
    ('lugari', 'Lugari Deanery of Kenya',
     'Благочиние Лугари Республики Кения', 'Kipkaren', 'lutomiad@gmail.com'),
    ('meru', 'Meru Deanery of Kenya',
     'Благочиние Меру Республики Кения', 'Mworoga', 'gkmberia@yahoo.com'),
    ('migori', 'Migori Deanery of Kenya',
     'Благочиние Мигори Республики Кения', 'Oyani', 'patapiosrev@gmail.com'),
    ('nandi', 'Nandi Deanery of Kenya',
     'Благочиние Нанди Республики Кения', 'Tilolwo', 'tituskip25@gmail.com'),
    ('nyeri', 'Nyeri Deanery of Kenya',
     'Благочиние Ниери Республики Кения', 'Mukurweini', 'erastuswaicha2@gmail.com'),
    ('homa-bay', 'Homa Bay Deanery of Kenya',
     'Благочиние Хомабэй Республики Кения', 'Malunge', 'andoribe70@gmail.com'),
]

RU_CENTRAL_OFFICE = (
    "https://exarchate-africa.ru/novosti/"
    "sovershena-liturgiya-na-novom-prihode-v-chest-prepodobnogo-sergiya-"
    "radonezhskogo-v-stolicze-kenii/"
)
RU_DEANERY_LOCATION_SOURCES = {
    "central": RU_CENTRAL_OFFICE,
    "eastern": RU_MBOLOLO,
}
RU_DEANERIES = []
for slug, name, local, seat, email in RU_DEANERY_INFO:
    deanery = body(
        "ke-ru-%s-deanery" % slug, "ru-south-africa", name, local, seat,
        "Deanery", [RU_DIOCESE, RU_DIOCESE_RU],
    )
    deanery.update(kind="diocese", checked=FOLLOWUP_CHECKED)
    if slug in RU_DEANERY_LOCATION_SOURCES:
        deanery["sources"].append(RU_DEANERY_LOCATION_SOURCES[slug])
    if email:
        deanery.update(
            emails=[email], contact_sources=[RU_DIOCESE],
            contact_checked=FOLLOWUP_CHECKED,
        )
    RU_DEANERIES.append(deanery)

RU_DEANERY_IDS = {row["id"] for row in RU_DEANERIES}

# Existing parishes with an immediate deanery expressly identified in sources.
RU_PARISH_DEANERIES = {
    'central': (
        'naivasha-trinity nyabini-nectarios mutonyora-mary-egypt '
        'nairobi-panteleimon nairobi-sergius kinangop-joseph ndenderu-gerasimos '
        'zimmerman-catherine kikuyu-george limuru-lazarus'
    ),
    'vihiga': (
        'buyangu-nectarios mulovol-cosmas-damian kapasianga-elijah '
        'munzasti-moses-black kaptendje-vladimir siyakuti-james-brother'
    ),
    'eastern': (
        'mbololo-pimen'
    ),
    'kakamega': (
        'gombe-andrew ebuyangu-panteleimon essaba-john-kalita ramula-mary-egypt '
        'maseno-irene ebaya-stephen indagalasia-vladimir bukura-mark '
        'siala-gerasimos sio-port-paul bukura-george ugundja-anastasia'
    ),
    'lugari': (
        'kipkaren-james baringo-john-alexander marakusi-paul lugari-dormition'
    ),
    'meru': (
        'mworoga-tikhon ngarendare-gregory gitongo-john-nativity '
        'kiambogo-nicholas igembe-james-alphaeus antuamvuo-athanasius '
        'kaluli-entrance-theotokos kirindine-mark kaongo-archangel-michael '
        'kairune-theotokos giti-macarius michiamikuru-john-theologian '
        'mikinduri-john-climacus aito-james'
    ),
    'migori': (
        'oyani-alexander-nevsky nyabigege-athanasius manyatta-john-baptist '
        'bvare-philotheus nyamilu-basil migori-gregory'
    ),
    'nandi': (
        'tilolwo-constantine-helena kamaichkok-irene matara-catherine '
        'chemobo-stylianos kibora-luke sokosik-seraphim serem-vladimir '
        'kapsagawat-dormition taunet-andrew kirondio-olga'
    ),
    'nyeri': (
        'gitima-sophia tumaini-john-shanghai kahuho-nicholas kiamuiru-tryphon'
    ),
    'homa-bay': (
        'malunge-macarius-kalyazin sanjweru-mark kibwer-barnabas '
        'godkeyo-nectarios ochiro-macarius-great'
    ),
}

RU_PUBLISHED_CONTACT_PARISHES = {
    'ke-ru-buyangu-nectarios': 'cosmasbidali20@gmail.com',
    'ke-ru-gombe-andrew': 'ronaldchitwa2020@gmail.com',
    'ke-ru-kipkaren-james': 'lutomiad@gmail.com',
    'ke-ru-mworoga-tikhon': 'gkmberia@yahoo.com',
    'ke-ru-oyani-alexander-nevsky': 'patapiosrev@gmail.com',
    'ke-ru-tilolwo-constantine-helena': 'tituskip25@gmail.com',
    'ke-ru-gitima-sophia': 'erastuswaicha2@gmail.com',
    'ke-ru-malunge-macarius-kalyazin': 'andoribe70@gmail.com',
}

RU_OL_KALOU_PHILIP = (
    "https://exarchate-africa.ru/novosti/"
    "kreshheny-shest-chelovek-na-prihode-svyatitelya-filippa-v-kenijskom-blagochinii-nieri/"
)
RU_KAKAMEGA_PARISHES = (
    "https://exarchate-africa.ru/novosti/"
    "skonchalsya-nastoyatel-dvuh-prihodov-v-kenijskom-blagochinii-"
    "kakamega-ierej-miron-likoti-2/"
)
RU_FOLLOWUP_SOURCES = {
    "ke-ru-limuru-lazarus": [
        "https://exarchate-africa.ru/novosti/"
        "sostoyalos-sobranie-klirikov-czentralnogo-blagochiniya-kenii/"
    ],
    "ke-ru-ugundja-anastasia": [RU_KAKAMEGA_PARISHES],
    "ke-ru-michiamikuru-john-theologian": [
        "https://exarchate-africa.ru/novosti/"
        "na-prihode-apostola-ioanna-bogoslova-v-s-kajlune-keniya-"
        "osvyashhen-novopriobretennyj-zemelnyj-uchastok/",
        "https://exarchate-africa.ru/donations/"
        "pomozhem-kenijskomu-hramu-v-chest-sv-ioanna-bogoslova-"
        "kupit-uchastok-dlya-stroitelstva-hrama/",
    ],
    "ke-ru-tumaini-john-shanghai": [RU_OL_KALOU_PHILIP],
}

ru_parishes_by_id = {row["id"]: row for row in RU_ROWS}
for slug, row_ids in RU_PARISH_DEANERIES.items():
    for row_id in row_ids.split():
        parish = ru_parishes_by_id["ke-ru-%s" % row_id]
        parish["parent"] = "ke-ru-%s-deanery" % slug

for row_id, email in RU_PUBLISHED_CONTACT_PARISHES.items():
    ru_parishes_by_id[row_id].update(
        emails=[email], contact_sources=[RU_DIOCESE],
        contact_checked=FOLLOWUP_CHECKED,
    )

for row_id, sources in RU_FOLLOWUP_SOURCES.items():
    parish = ru_parishes_by_id[row_id]
    parish["sources"] += sources
    parish["checked"] = FOLLOWUP_CHECKED
ru_parishes_by_id["ke-ru-mbololo-pimen"].update(
    address=["Mbololo, Taita-Taveta County, Kenya"], checked=FOLLOWUP_CHECKED,
)

RU_ROWS.extend([
    dict(body(
        "ke-ru-kitiri-saint-nicholas", "ke-ru-central-deanery",
        "Parish of Saint Nicholas the Wonderworker",
        "Приход святителя Николая Чудотворца", "Kitiri", "Parish",
        [
            "https://exarchate-africa.ru/novosti/"
            "v-czentralnom-blagochinii-kenii-sostoyalas-konferencziya-dlya-"
            "pravoslavnyh-materej/",
            "https://kmhfr.health.go.ke/public/chu/b23af5e3-4ffd-4702-9a21-7c9f832f0e33",
        ],
        ["Kitiri, Nyandarua County, Kenya"],
    ), checked=FOLLOWUP_CHECKED),
    dict(body(
        "ke-ru-ol-kalou-saint-philip", "ke-ru-nyeri-deanery",
        "Parish of Saint Philip, Metropolitan of Moscow",
        "Приход святителя Филиппа, митрополита Московского", "Ol Kalou", "Parish",
        [
            RU_OL_KALOU_PHILIP,
            "https://exarchate-africa.ru/novosti/"
            "v-blagochinii-nieri-v-kenii-otkryt-novyj-prihod-v-chest-"
            "svyatitelya-filippa-mitropolita-moskovskogo-i-vseya-rossii/",
        ],
        ["Ol Kalou, Nyandarua County, Kenya"],
    ), checked=FOLLOWUP_CHECKED),
    dict(body(
        "ke-ru-kakamega-saint-nectarios-optina", "ke-ru-kakamega-deanery",
        "Parish of Saint Nectarios of Optina",
        "Приход преподобного Нектария Оптинского", None, "Parish",
        [RU_KAKAMEGA_PARISHES],
    ), checked=FOLLOWUP_CHECKED),
])


ROWS = {
    "ax-nairobi": NAIROBI_ROWS,
    "ax-kisumu": KISUMU_ROWS,
    "ax-nieri": [{'id': 'ke-ax-kihuti-apostle-luke',
  'parent': 'ax-nieri',
  'kind': 'parish',
  'rank': 'Church',
  'name': 'Church of the Apostle Luke',
  'local': 'St. Luke Orthodox Church',
  'dedication': 'Apostle Luke',
  'seat': 'Kihuti',
  'address': ['Kihuti, Kiharo, Nyeri County, Kenya'],
  'country': 'KE',
  'sources': ['https://www.patriarchateofalexandria.com/completion-of-the-alexandrian-patriarch-s-pastoral-tour-to-kenya/?lang=en',
              'https://orthodox-world.org/en/i/27160/kenya/central/kiharo/church/st.-luke-orthodox-church',
              'https://ampelonas-trygetes.blogspot.com/2022/11/after-renovation-of-historical-st-luke.html?m=0'],
  'checked': '2026-12-16'},
 {'id': 'ke-ax-gachika-saint-nicodemus',
  'parent': 'ax-nieri',
  'kind': 'parish',
  'rank': 'Church',
  'name': 'Saint Nicodemus of the Holy Mountain Orthodox Church',
  'local': 'St. Nicodemus Orthodox Church',
  'dedication': 'Saint Nicodemus of the Holy Mountain',
  'seat': 'Gachika',
  'address': ['Gachika, Nyeri County, Kenya'],
  'country': 'KE',
  'sources': ['https://www.findglocal.com/KE/Nyeri/983473428184575/Orthodox-Diocese-of-Nyeri-and-Mount-Kenya',
              'https://orthodoxmission.org.gr/2024/04/a-centre-of-love-in-the-heart-of-kenya/',
              'https://orthodox-world.org/en/i/27156/kenya/central/gachika/church/st.-nicodemus-orthodox-church'],
  'checked': '2026-12-16'},
 {'id': 'ke-ax-gatuanyaga-saint-mark',
  'parent': 'ax-nieri',
  'kind': 'parish',
  'rank': 'Church',
  'name': 'Saint Mark Orthodox Church',
  'local': 'St. Mark Orthodox Church',
  'dedication': 'Saint Mark',
  'seat': 'Gatuanyaga',
  'address': ['Gatuanyaga, Kiambu County, Kenya'],
  'country': 'KE',
  'sources': ['https://www.findglocal.com/KE/Nyeri/983473428184575/Orthodox-Diocese-of-Nyeri-and-Mount-Kenya',
              'https://orthodox-world.org/en/i/27153/kenya/central/gatuanyaga/church/st.-mark-orthodox-church'],
  'checked': '2026-12-16'},
 {'id': 'ke-ax-ichamara-saint-anthony',
  'parent': 'ax-nieri',
  'kind': 'parish',
  'rank': 'Church',
  'name': 'Saint Anthony Orthodox Church',
  'local': 'St. Anthony Orthodox Church',
  'dedication': 'Saint Anthony',
  'seat': 'Ichamara',
  'address': ['Ichamara, Nyeri County, Kenya'],
  'country': 'KE',
  'sources': ['https://www.findglocal.com/KE/Nyeri/983473428184575/Orthodox-Diocese-of-Nyeri-and-Mount-Kenya',
              'https://www.patriarchateofalexandria.com/synecheia-periodeias-patriarchoy-alexandreias-stin-kenya/?lang=en',
              'https://orthodox-world.org/en/i/27158/kenya/central/ichamara/church/st.-anthony-orthodox-church'],
  'checked': '2026-12-16'},
 {'id': 'ke-ax-kahiga-saint-stephen',
  'parent': 'ax-nieri',
  'kind': 'parish',
  'rank': 'Church',
  'name': 'Saint Stephen Orthodox Church',
  'local': 'St. Stephen Orthodox Church',
  'dedication': 'Saint Stephen',
  'seat': 'Kahiga',
  'address': ['Kahiga, Kenya'],
  'country': 'KE',
  'sources': ['https://www.findglocal.com/KE/Nyeri/983473428184575/Orthodox-Diocese-of-Nyeri-and-Mount-Kenya',
              'https://orthodox-world.org/en/i/27159/kenya/central/kahiga/church/st.-stephen-orthodox-church'],
  'checked': '2026-12-16'},
 {'id': 'ke-ax-makengi-saint-matthew',
  'parent': 'ax-nieri',
  'kind': 'parish',
  'rank': 'Church',
  'name': 'Saint Matthew Orthodox Church',
  'local': 'St. Matthew Orthodox Church',
  'dedication': 'Saint Matthew',
  'seat': 'Makengi',
  'address': ['Makengi, Embu County, Kenya'],
  'country': 'KE',
  'sources': ['https://orthodoxiapost.com/index.php/2025/04/22/celebration-resurrection-orthodox-kenya/',
              'https://orthodox-world.org/en/i/27157/kenya/eastern/makengi/church/st.-matthew-orthodox-church'],
  'checked': '2026-12-16'},
 {'id': 'ke-ax-thangathi-saint-george',
  'parent': 'ax-nieri',
  'kind': 'parish',
  'rank': 'Church',
  'name': 'Saint George Orthodox Church',
  'local': 'Saint George Orthodox Church',
  'dedication': 'Saint George',
  'seat': 'Thangathi',
  'address': ['Thangathi, Nyeri County, Kenya'],
  'country': 'KE',
  'sources': ['https://orthodoxiapost.com/index.php/2025/04/22/celebration-resurrection-orthodox-kenya/',
              'https://orthodox-world.org/en/i/27167/kenya/central/thangathi/church/st.-george-orthodox-church'],
  'checked': '2026-12-16'},
 {'id': 'ke-ax-githongo-prophet-elias',
  'parent': 'ax-nieri',
  'kind': 'parish',
  'rank': 'Church',
  'name': 'Prophet Elias Orthodox Church',
  'local': 'Prophet Elias Orthodox Church',
  'dedication': 'Prophet Elias',
  'seat': 'Githongo',
  'address': ['Ganceke area, Githongo township, Meru, Kenya'],
  'country': 'KE',
  'sources': ['https://orthodox-world.org/en/i/27149/kenya/eastern/meru/church/prophet-elias-orthodox-church',
              'https://orthodoxdeaconess.org/african-womens-grant/',
              'https://ampelonas-trygetes.blogspot.com/2021/06/blog-post_91.html'],
  'checked': '2026-12-16'},
 {'id': 'ke-ax-gwakungu-john-baptist-mission',
  'parent': 'ax-nieri',
  'kind': 'parish',
  'rank': 'Mission',
  'name': 'Saint John the Baptist Orthodox Mission',
  'local': 'St John the Baptist Church',
  'dedication': 'Saint John the Baptist',
  'seat': 'Gwakungu',
  'address': ['Gwakungu, Ndaragwa, Nyandarua County, Kenya'],
  'country': 'KE',
  'sources': ['https://orthodox-world.org/en/i/27166/kenya/central/ndaragwa/mission/st.-john-the-baptist-orthodox-mission',
              'https://www.lambroscharalambousorphanage.com/',
              'https://ngntipkolamrenang.twstalker.com/fr_papadopoulos'],
  'checked': '2026-12-16'}],
    "ax-eldoret": eldoret_rows(),
    "ru-south-africa": RU_DEANERIES + RU_ROWS,
}
EXPECTED = {
    "ax-nairobi": 2,
    "ax-kisumu": 3,
    "ax-nieri": 9,
    "ax-eldoret": 64,
    "ru-south-africa": 93,
}
EXPECTED_TOTAL = 171
EXPECTED_RUSSIAN_DEANERIES = 10
EXPECTED_RUSSIAN_PARISHES = 83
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
    for forbidden in ("bishop", "priest", "clergy", "phone", "email"):
        if forbidden in row:
            raise ValueError("%s carries forbidden personnel or singular contact data" %
                             row.get("id"))
    for field, pattern in (
            ("emails", r"[^\s@]+@[^\s@]+\.[^\s@]+"),
            ("phones", r"\+254[ \d]+")):
        values = row.get(field)
        if values and not all(re.fullmatch(pattern, value) for value in values):
            raise ValueError("%s has malformed %s" % (row["id"], field))
    if row.get("emails") or row.get("phones"):
        contact_sources = row.get("contact_sources", [])
        if not contact_sources or not all(
                url.startswith("https://") for url in contact_sources
        ) or not row.get("contact_checked"):
            raise ValueError("%s lacks public contact provenance" % row["id"])
    return row


def build():
    payloads = {}
    seen = set(ROWS)
    total = 0
    for parent, source_rows in ROWS.items():
        rows = []
        branch_seen = {parent}
        for source in source_rows:
            row = clean(source)
            row_id = row.get("id")
            if not row_id or row_id in seen:
                raise ValueError("duplicate or missing id: %s" % row_id)
            if not re.fullmatch(r"[a-z0-9-]+", row_id):
                raise ValueError("%s is not a stable ASCII id" % row_id)
            if row.get("parent") not in branch_seen:
                raise ValueError("%s hangs off the wrong parent" % row_id)
            if row.get("country") != "KE":
                raise ValueError("%s is outside Kenya" % row_id)
            if row.get("kind") == "diocese":
                permitted = (RU_DEANERY_IDS if parent == "ru-south-africa"
                             else {ELDORET_MARABA_DEANERY["id"]})
                if (row_id not in permitted or row.get("rank") != "Deanery"
                        or row.get("parent") != parent):
                    raise ValueError("%s has an unsupported deanery" % row_id)
                branch_seen.add(row_id)
            elif row.get("kind") == "monastery":
                if row.get("rank") != "Monastery":
                    raise ValueError("%s has a malformed monastery rank" % row_id)
            elif row.get("kind") != "parish":
                raise ValueError("%s has an unsupported kind" % row_id)
            if not row.get("name") or not row.get("local"):
                raise ValueError("%s lacks a usable name" % row_id)
            seen.add(row_id)
            rows.append(row)
        if len(rows) != EXPECTED[parent]:
            raise ValueError("%s must publish exactly %d rows" %
                             (parent, EXPECTED[parent]))
        total += len(rows)
        payloads[parent] = {
            "v": 1,
            "parent": parent,
            "country": "KE",
            "rows": rows,
        }
    if total != EXPECTED_TOTAL:
        raise ValueError("Kenya must publish exactly %d rows" % EXPECTED_TOTAL)
    if len(RU_DEANERY_IDS) != EXPECTED_RUSSIAN_DEANERIES:
        raise ValueError("the Kenyan Russian roster must contain ten deaneries")
    if len(RU_ROWS) != EXPECTED_RUSSIAN_PARISHES:
        raise ValueError("the Kenyan Russian parish total is out of sync")
    if len(ELDORET_LIST) != 63:
        raise ValueError("the current Eldoret roster must contain 63 labels")
    if set(ENGLISH_NAMES) != seen - set(ROWS):
        raise ValueError("Kenya English name map is out of sync")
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
        print("directory Kenya: %s" % exc, file=sys.stderr)
        return 1
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    print("Kenya: %d current officially named bodies under 5 existing "
          "Alexandrian and Russian diocesan parents" % EXPECTED_TOTAL)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
