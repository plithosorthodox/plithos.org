#!/usr/bin/env python3
"""Validate the official Nafpaktos and Agios Vlasios body catalogue.

    python tools/directory_nafpaktos_country.py --check
    python tools/directory_nafpaktos_country.py --check-live
    python tools/directory_nafpaktos_country.py --dump
"""

import argparse
from collections import Counter
import html
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import urlparse
from urllib.request import Request, urlopen


CHECKED = "2026-11-28"
PARENT = "gr-nafpaktos"
ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "tools" / "directory_candidates" / "nafpaktos_country.json"
OFFICIAL_NAOLOGION = (
    "https://www.parembasis.gr/index.php/el/metropolis/naologion"
)
BLOG = "https://naologionimnab.blogspot.com"
BLOG_FEED = BLOG + "/feeds/posts/default?alt=json&max-results=500"
PLACEHOLDER_PROFILE = BLOG + "/2011/12/blog-post.html"
MONASTERIES = (
    "https://www.parembasis.gr/index.php/el/metropolis/ieres-mones"
)
AMPELAKIOTISSA = MONASTERIES + "/ampelakiotissas"
VOMVOKOU = MONASTERIES + "/vomvokous"
METAMORPHOSIS = MONASTERIES + "/menu-immssn"
HISTORY = "https://www.parembasis.gr/index.php/el/metropolis/history"
CHURCH_OF_GREECE = (
    "https://ecclesiagreece.gr/ecclesiajoomla/index.php/el/metropoleis/"
    "naupaktou-kai-agiou-blasiou"
)


# The Metropolis page embeds this first-party church inventory. The keys below
# preserve its individual profile URLs so every row cites its exact roster
# profile rather than the aggregate feed.
POST_PATHS = {
    "01": "/2012/01/blog-post_17.html",
    "02": "/2012/08/blog-post_10.html",
    "03": "/2012/08/blog-post_9282.html",
    "04": "/2012/08/blog-post_2965.html",
    "05": "/2012/01/blog-post_34.html",
    "06": "/2012/08/blog-post_1441.html",
    "07": "/2012/08/blog-post_9563.html",
    "08": "/2012/08/blog-post_7861.html",
    "09": "/2012/08/blog-post_4635.html",
    "10": "/2012/08/blog-post_495.html",
    "11": "/2012/08/blog-post_3471.html",
    "12": "/2012/08/blog-post_8744.html",
    "13": "/2012/08/blog-post_4642.html",
    "14": "/2012/08/blog-post_4590.html",
    "15": "/2012/01/blog-post_2.html",
    "16": "/2012/08/blog-post_8721.html",
    "17": "/2012/08/blog-post_5723.html",
    "18": "/2012/08/blog-post_2168.html",
    "19": "/2012/08/blog-post_7.html",
    "20": "/2012/08/blog-post.html",
    "21": "/2012/03/blog-post.html",
    "22": "/2012/03/blog-post_5.html",
    "23": "/2012/01/blog-post_64.html",
    "24": "/2012/01/blog-post_5.html",
    "25": "/2012/01/blog-post_57.html",
    "26": "/2012/01/blog-post_0.html",
    "27": "/2012/01/blog-post_78.html",
    "28": "/2012/01/blog-post_94.html",
    "29": "/2012/01/blog-post_77.html",
    "30": "/2012/01/blog-post_40.html",
    "31": "/2012/01/blog-post_56.html",
    "32": "/2012/01/blog-post_67.html",
    "33": "/2012/01/blog-post_4.html",
    "34": "/2012/01/blog-post_87.html",
    "35": "/2012/01/blog-post_10.html",
    "36": "/2012/01/blog-post_11.html",
    "37": "/2012/01/blog-post_30.html",
    "38": "/2012/01/blog-post_58.html",
    "39": "/2012/01/blog-post_86.html",
    "40": "/2012/01/blog-post_49.html",
    "41": "/2012/01/blog-post_7.html",
    "42": "/2012/01/blog-post_03.html",
    "43": "/2012/01/blog-post_3.html",
    "44": "/2012/01/blog-post_74.html",
    "45": "/2012/01/blog-post_23.html",
    "46": "/2012/01/blog-post_46.html",
    "47": "/2012/01/blog-post_79.html",
    "48": "/2012/01/blog-post_90.html",
    "49": "/2012/01/blog-post_38.html",
    "50": "/2012/01/blog-post_59.html",
    "51": "/2012/01/blog-post.html",
    "52": "/2011/12/blog-post_33.html",
    "53": "/2011/12/blog-post_44.html",
    "54": "/2011/12/blog-post_23.html",
    "55": "/2011/12/blog-post_98.html",
    "56": "/2011/12/blog-post_85.html",
    "58": "/2011/12/blog-post_2130.html",
    "59": "/2011/12/blog-post_8390.html",
    "60": "/2011/12/blog-post_2729.html",
    "61": "/2011/12/blog-post_9319.html",
    "62": "/2011/12/blog-post_5192.html",
    "63": "/2011/12/blog-post_3641.html",
    "64": "/2011/12/blog-post_15.html",
    "65": "/2011/12/blog-post_1123.html",
    "66": "/2011/12/blog-post_6903.html",
    "67": "/2011/12/blog-post_7006.html",
    "68": "/2011/12/blog-post_14.html",
    "69": "/2011/12/blog-post_8863.html",
    "70": "/2011/12/blog-post_2408.html",
}


# profile | kind | rank | English seat | source dedication | English dedication
BODY_ROWS = r'''
01|parish|Parish Church|Stranoma|Ἅγιος Νικόλαος|Saint Nicholas
01|parish|Parish Chapel|Stranoma|Ἅγιος Γεώργιος|Saint George
01|parish|Parish Chapel|Stranoma|Ἅγιος Πολύκαρπος|Saint Polycarp
01|parish|Parish Chapel|Stranoma|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
01|parish|Parish Chapel|Stranoma|Ἀπόδοσις Κοιμήσεως τῆς Θεοτόκου|Apodosis of the Dormition of the Theotokos
01|parish|Country Chapel|Stranoma|Ἅγιος Ἀθανάσιος|Saint Athanasius
01|parish|Country Chapel|Stranoma|Ἅγιος Κοσμᾶς ὁ Αἰτωλός|Saint Kosmas the Aetolian
01|parish|Country Chapel|Stranoma|Ἁγία Παρασκευή|Saint Paraskevi
01|parish|Country Chapel|Stranoma|Προφήτης Ἠλίας|Prophet Elijah
02|parish|Parish Church|Ano Agios Vlasios|Ἅγιος Βλάσιος|Saint Blaise
02|parish|Parish Chapel|Ano Agios Vlasios|Ἅγιος Δημήτριος|Saint Demetrius
02|parish|Parish Chapel|Ano Agios Vlasios|Ἅγιος Νικόλαος|Saint Nicholas
02|parish|Parish Chapel|Ano Agios Vlasios|Ἅγιος Κοσμᾶς ὁ Αἰτωλός|Saint Kosmas the Aetolian
02|parish|Parish Chapel|Ano Agios Vlasios|Γενέσιον Ἰωάννου τοῦ Προδρόμου|Nativity of Saint John the Baptist
02|parish|Country Chapel|Ano Agios Vlasios|Ἀποτομή τῆς Τιμίας Κεφαλῆς Ἰωάννου τοῦ Προδρόμου|Beheading of Saint John the Baptist
02|parish|Country Chapel|Ano Agios Vlasios|Μεταμόρφωσις τοῦ Σωτῆρος|Transfiguration of the Saviour
02|parish|Country Chapel|Ano Agios Vlasios|Προφήτης Ἠλίας|Prophet Elijah
02|parish|Country Chapel|Ano Agios Vlasios|Ἁγία Παρασκευή|Saint Paraskevi
03|parish|Parish Church|Kato Agios Vlasios|Ἅγιος Βλάσιος|Saint Blaise
03|parish|Parish Chapel|Kato Agios Vlasios|Ἅγιος Παντελεήμων|Saint Panteleimon
03|parish|Country Chapel|Kato Agios Vlasios|Ἅγιος Σπυρίδων|Saint Spyridon
03|parish|Country Chapel|Kato Agios Vlasios|Ἅγιος Νικόλαος|Saint Nicholas
03|parish|Country Chapel|Kato Agios Vlasios|Ζωοδόχος Πηγή|Life-Giving Spring
03|parish|Country Chapel|Kato Agios Vlasios|Παμμέγιστοι Ταξιάρχες|Holy Archangels
03|parish|Country Chapel|Kato Agios Vlasios|Ἅγιος Γεώργιος|Saint George
03|parish|Country Chapel|Kato Agios Vlasios|Ἅγιος Ἀθανάσιος|Saint Athanasius
04|parish|Parish Church|Agalianos|Γενέθλιον τῆς Θεοτόκου|Nativity of the Theotokos
05|parish|Parish Church|Kalavrouza|Ἅγιος Ἀθανάσιος|Saint Athanasius
05|parish|Parish Chapel|Kalavrouza|Ἅγιος Νικόλαος|Saint Nicholas
05|parish|Country Chapel|Kalavrouza|Ἁγία Κυριακή|Saint Kyriake
06|parish|Parish Church|Ampelia|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
06|parish|Parish Chapel|Ampelia|Ἅγιοι Ἀπόστολοι Πέτρος καί Παῦλος|Saints Peter and Paul
06|parish|Parish Chapel|Ampelia|Τιμία Ζώνη τῆς Θεοτόκου|Holy Girdle of the Theotokos
06|parish|Parish Chapel|Ampelia|Ἅγιος Χριστοφόρος|Saint Christopher
06|parish|Parish Chapel|Ampelia|Ἅγιος Νεκτάριος|Saint Nektarios
06|parish|Parish Chapel|Ampelia|Ἅγιοι Κωνσταντίνος καί Ἑλένη|Saints Constantine and Helen
06|parish|Country Chapel|Ampelia|Προφήτης Ἐλισαῖος|Prophet Elisha
06|parish|Country Chapel|Ampelia|Ἅγιος Μᾶρκος ὁ Εὐαγγελιστής|Saint Mark the Evangelist
06|parish|Country Chapel|Ampelia|Ἅγιος Δημήτριος|Saint Demetrius
06|parish|Country Chapel|Ampelia|Ἅγιος Ἰωάννης ὁ Θεολόγος|Saint John the Theologian
06|parish|Country Chapel|Ampelia|Ἁγία Τριάδα|Holy Trinity
06|parish|Country Chapel|Ampelia|Παναγία Προυσιώτισσα|Panagia Prousiotissa
07|parish|Parish Church|Kyparissos|Ἁγία Παρασκευή|Saint Paraskevi
07|parish|Parish Chapel|Kyparissos|Ἁγία Τριάδα|Holy Trinity
07|parish|Parish Chapel|Kyparissos|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
07|parish|Parish Chapel|Kyparissos|Ἁγία Μαρίνα|Saint Marina
07|parish|Country Chapel|Kyparissos|Ἅγιοι Ἀπόστολοι Πέτρος καί Παῦλος|Saints Peter and Paul
07|parish|Country Chapel|Kyparissos|Προφήτης Ἠλίας|Prophet Elijah
07|parish|Country Chapel|Kyparissos|Ἅγιος Γεώργιος|Saint George
08|parish|Parish Church|Pentakorfo|Παμμέγιστοι Ταξιάρχες|Holy Archangels
08|parish|Parish Chapel|Pentakorfo|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
08|parish|Parish Chapel|Pentakorfo|Μεταμόρφωσις τοῦ Σωτῆρος|Transfiguration of the Saviour
08|parish|Parish Chapel|Pentakorfo|Ἁγία Δευτέρα|Saint Deftera
08|parish|Parish Chapel|Pentakorfo|Ἁγία Παρασκευή|Saint Paraskevi
08|parish|Country Chapel|Pentakorfo|Προφήτης Ἠλίας|Prophet Elijah
08|parish|Country Chapel|Pentakorfo|Παναγία Ἐλεοῦσα|Panagia Eleousa
08|parish|Country Chapel|Pentakorfo|Ἅγιος Νικόλαος|Saint Nicholas
09|parish|Parish Church|Potamoula|Ἅγιος Γεώργιος|Saint George
09|parish|Parish Chapel|Potamoula|Γέννησις τῆς Θεοτόκου|Nativity of the Theotokos
09|parish|Parish Chapel|Potamoula|Ἅγιος Θεόδωρος ὁ Τήρων|Saint Theodore Tiron
09|parish|Parish Chapel|Potamoula|Μεταμόρφωσις τοῦ Σωτῆρος|Transfiguration of the Saviour
09|parish|Country Chapel|Potamoula|Προφήτης Ἠλίας|Prophet Elijah
09|parish|Country Chapel|Potamoula|Ἅγιος Εὐθύμιος|Saint Euthymius
09|parish|Country Chapel|Potamoula|Ἅγιος Ἀθανάσιος|Saint Athanasius
10|parish|Parish Church|Charavgi|Εἰσόδια τῆς Θεοτόκου|Entrance of the Theotokos
10|parish|Parish Church|Agios Vasileios|Ἅγιος Βασίλειος|Saint Basil
11|parish|Parish Church|Chouni|Ἁγία Παρασκευή|Saint Paraskevi
11|parish|Parish Chapel|Chouni|Ἅγιοι Ἀνάργυροι|Holy Unmercenaries
11|parish|Parish Chapel|Chouni|Ἁγία Παρασκευή Παλαιά|Old Saint Paraskevi
11|parish|Parish Chapel|Chouni|Ἅγιος Θωμᾶς|Saint Thomas
11|parish|Parish Chapel|Chouni|Ἅγιος Κωνσταντίνος|Saint Constantine
11|parish|Country Chapel|Chouni|Προφήτης Ἠλίας|Prophet Elijah
11|parish|Parish Church|Lakkes|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
11|parish|Country Chapel|Palaiochoria Chouni|Ἁγία Βαρβάρα|Saint Barbara
11|parish|Country Chapel|Palaiochoria Chouni|Ἅγιος Νικόλαος|Saint Nicholas
11|parish|Country Chapel|Palaiochoria Chouni|Ἅγιος Χαράλαμπος|Saint Charalambos
11|parish|Country Chapel|Palaiochoria Chouni|Ἅγιος Σάββας|Saint Savvas
11|parish|Country Chapel|Orfano Chouni|Ἅγιος Γεώργιος|Saint George
11|parish|Private Chapel|Orfano Chouni|Μεταμόρφωσις τοῦ Σωτῆρος|Transfiguration of the Saviour
11|parish|Country Chapel|Lakkes|Ἅγιος Ἰωάννης ὁ Πρόδρομος|Saint John the Baptist
12|parish|Parish Church|Psilovrachos|Ἅγιος Γεώργιος|Saint George
12|parish|Parish Chapel|Psilovrachos|Ἁγία Παρασκευή|Saint Paraskevi
12|parish|Parish Chapel|Psilovrachos|Ἁγία Τριάδα|Holy Trinity
12|parish|Country Chapel|Psilovrachos|Ζωοδόχος Πηγή|Life-Giving Spring
13|parish|Parish Church|Kastanoula|Προφήτης Ἠλίας|Prophet Elijah
15|parish|Parish Church|Neochori|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
15|parish|Parish Chapel|Neochori|Ἁγία Παρασκευή|Saint Paraskevi
15|parish|Country Chapel|Neochori|Ἅγιοι Ἀπόστολοι Πέτρος καί Παῦλος|Saints Peter and Paul
15|parish|Country Chapel|Neochori|Ἅγιος Νικόλαος|Saint Nicholas
15|parish|Country Chapel|Neochori|Ἅγιος Ἰωάννης|Saint John
16|parish|Parish Church|Platanos|Ἅγιος Νικόλαος|Saint Nicholas
16|parish|Parish Chapel|Platanos|Παμμέγιστοι Ταξιάρχες|Holy Archangels
16|parish|Country Chapel|Platanos|Προφήτης Ἠλίας|Prophet Elijah
16|parish|Country Chapel|Platanos|Ἁγία Παρασκευή|Saint Paraskevi
16|parish|Country Chapel|Platanos|Ἅγιοι Ἀπόστολοι|Holy Apostles
16|parish|Country Chapel|Platanos|Ἅγιος Γεώργιος|Saint George
17|parish|Parish Church|Sargiada|Παμμέγιστοι Ταξιάρχες|Holy Archangels
17|parish|Parish Chapel|Sargiada|Ἅγιος Δημήτριος|Saint Demetrius
17|parish|Parish Chapel|Sargiada|Ἅγιος Ἀλέξανδρος|Saint Alexander
17|parish|Parish Chapel|Sargiada|Ἁγία Βαρβάρα|Saint Barbara
17|parish|Parish Chapel|Sargiada|Γενέθλιον Ἁγίου Ἰωάννου τοῦ Προδρόμου|Nativity of Saint John the Baptist
17|parish|Country Chapel|Sargiada|Ἁγία Παρασκευή|Saint Paraskevi
17|parish|Country Chapel|Sargiada|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
18|parish|Parish Church|Arachova|Ἅγιος Νικόλαος|Saint Nicholas
18|parish|Cemetery Church|Arachova|Παμμέγιστοι Ταξιάρχες|Holy Archangels
18|parish|Parish Chapel|Arachova|Ἅγιος Γεώργιος|Saint George
18|parish|Parish Chapel|Arachova|Ἅγιος Δημήτριος|Saint Demetrius
18|parish|Country Chapel|Arachova|Γέννησις τῆς Θεοτόκου|Nativity of the Theotokos
18|parish|Country Chapel|Arachova|Ἅγιος Κωνσταντίνος|Saint Constantine
18|parish|Country Chapel|Arachova|Ἅγιος Συμεών ὁ Στυλίτης|Saint Symeon the Stylite
18|parish|Country Chapel|Palaiarachova|Ἅγιος Νικόλαος|Saint Nicholas
18|parish|Historic Monastery Church|Arachova|Προφήτης Ἠλίας|Prophet Elijah
19|parish|Parish Church|Dorvitsa|Ἁγία Παρασκευή|Saint Paraskevi
19|parish|Country Chapel|Dorvitsa|Προφήτης Ἠλίας|Prophet Elijah
19|parish|Country Chapel|Dorvitsa|Ἅγιος Ἀθανάσιος|Saint Athanasius
19|parish|Country Chapel|Dorvitsa|Ἅγιος Νικόλαος|Saint Nicholas
19|parish|Country Chapel|Dorvitsa|Ἁγία Τριάδα|Holy Trinity
19|parish|Country Chapel|Dorvitsa|Παναγία Γερακαριώτισσα|Panagia Gerakariotissa
19|parish|Country Chapel|Dorvitsa|Ἅγιος Κοσμᾶς ὁ Αἰτωλός|Saint Kosmas the Aetolian
20|parish|Parish Church|Klepa, Lower Quarter|Παμμέγιστοι Ταξιάρχες|Holy Archangels
20|parish|Parish Church|Klepa, Upper Quarter|Ἅγιος Γεώργιος|Saint George
20|parish|Parish Chapel|Klepa|Ἅγιος Βλάσιος|Saint Blaise
20|parish|Parish Chapel|Klepa|Ἅγιος Χαράλαμπος|Saint Charalambos
20|parish|Parish Chapel|Klepa|Ἀπόδοσις Κοιμήσεως τῆς Θεοτόκου|Apodosis of the Dormition of the Theotokos
20|parish|Cemetery Church|Klepa|Ἅγιοι Κωνσταντίνος καί Ἑλένη|Saints Constantine and Helen
20|parish|Country Chapel|Klepa|Ἁγία Παρασκευή|Saint Paraskevi
20|parish|Country Chapel|Klepa|Μεταμόρφωσις τοῦ Σωτῆρος|Transfiguration of the Saviour
20|parish|Country Chapel|Klepa, Lower Quarter|Προφήτης Ἠλίας|Prophet Elijah
20|parish|Country Chapel|Klepa|Ἅγιος Ἀθανάσιος|Saint Athanasius
20|parish|Country Chapel|Klepa|Ἅγιος Ἰωάννης ὁ Πρόδρομος|Saint John the Baptist
21|parish|Parish Church|Eleftheriani|Ἅγιος Δημήτριος|Saint Demetrius
21|parish|Parish Chapel|Eleftheriani|Ὑπαπαντή τοῦ Κυρίου|Presentation of the Lord
21|parish|Parish Chapel|Eleftheriani|Ἅγιος Νεκτάριος|Saint Nektarios
21|parish|Country Chapel|Eleftheriani|Ἁγία Παρασκευή|Saint Paraskevi
21|parish|Country Chapel|Eleftheriani|Ἅγιος Γεώργιος|Saint George
22|parish|Parish Church|Chomori|Ἁγία Παρασκευή|Saint Paraskevi
22|parish|Parish Chapel|Chomori|Ἁγία Τριάδα|Holy Trinity
22|parish|Country Chapel|Chomori|Ἅγιος Κωνσταντίνος|Saint Constantine
22|parish|Country Chapel|Chomori|Ἅγιος Χαράλαμπος καί Ἅγιος Φανούριος|Saints Charalambos and Fanourios
22|monastery|Metochion|Chomori|Παναγία Καβαδιώτισσα|Panagia Kavadiotissa
23|parish|Parish Church|Perista|Ἅγιος Ἀθανάσιος|Saint Athanasius
23|parish|Parish Chapel|Perista|Ἅγιος Ἀθανάσιος Παλαιός|Old Saint Athanasius
23|parish|Country Chapel|Perista|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
23|parish|Country Chapel|Perista|Ἅγιοι Ἀπόστολοι|Holy Apostles
23|parish|Country Chapel|Perista|Ἁγία Τριάδα|Holy Trinity
23|parish|Country Chapel|Perista|Ἅγιος Ἰωάννης|Saint John
23|parish|Country Chapel|Perista|Ἁγία Μαρίνα|Saint Marina
23|monastery|Metochion|Perista|Προφήτης Ἠλίας|Prophet Elijah
23|monastery|Metochion|Perista|Μεταμόρφωσις τοῦ Σωτῆρος|Transfiguration of the Saviour
24|parish|Parish Church|Dendrochori|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
24|parish|Country Chapel|Dendrochori|Ἅγιος Γεώργιος|Saint George
24|parish|Country Chapel|Dendrochori|Ἅγιος Νικόλαος|Saint Nicholas
25|parish|Parish Church|Ano Vasiliki|Ἅγιος Κωνσταντίνος|Saint Constantine
25|parish|Country Chapel|Ano Vasiliki|Ἁγία Τριάδα|Holy Trinity
26|parish|Parish Church|Kato Vasiliki|Ἅγιος Γεώργιος|Saint George
26|parish|Cemetery Church|Kato Vasiliki|Ἅγιος Γεώργιος|Saint George
26|parish|Country Chapel|Kato Vasiliki|Ἅγιος Ἀθανάσιος|Saint Athanasius
27|parish|Parish Church|Gavrolimni|Παμμέγιστοι Ταξιάρχες|Holy Archangels
27|parish|Parish Chapel|Gavrolimni|Ἅγιοι Ἀνάργυροι|Holy Unmercenaries
27|parish|Country Chapel|Gavrolimni|Ἁγία Παρασκευή|Saint Paraskevi
27|parish|Historic Monastery Church|Gavrolimni|Κοίμησις τῆς Θεοτόκου Παναξιώτισσα|Dormition of the Theotokos Panaxiotissa
28|parish|Parish Church|Famila|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
28|parish|Parish Chapel|Famila|Μεταμόρφωσις τοῦ Σωτῆρος|Transfiguration of the Saviour
28|parish|Parish Chapel|Famila|Ἁγία Παρασκευή|Saint Paraskevi
28|parish|Country Chapel|Famila|Ἅγιος Κοσμᾶς ὁ Αἰτωλός|Saint Kosmas the Aetolian
28|parish|Country Chapel|Famila|Προφήτης Ἠλίας|Prophet Elijah
29|parish|Parish Church|Stylia|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
29|parish|Parish Chapel|Stylia|Ἁγία Τριάδα|Holy Trinity
29|parish|Parish Chapel|Stylia|Ἅγιοι Κωνσταντίνος καί Ἑλένη|Saints Constantine and Helen
29|parish|Parish Chapel|Stylia|Ἅγιος Γεώργιος|Saint George
29|parish|Country Chapel|Stylia|Ἁγία Παρασκευή|Saint Paraskevi
29|parish|Country Chapel|Stylia|Προφήτης Ἠλίας|Prophet Elijah
30|parish|Parish Church|Pokista|Ἅγιος Νικόλαος|Saint Nicholas
30|parish|Cemetery Church|Pokista|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
31|parish|Parish Church|Palaiopyrgos|Ἁγία Τριάδα|Holy Trinity
31|parish|Parish Chapel|Palaiopyrgos|Παλαιά Ἁγία Τριάδα|Old Holy Trinity
31|parish|Parish Chapel|Perivolia|Ἁγία Παρασκευή|Saint Paraskevi
31|parish|Cemetery Church|Perivolia|Ἅγιος Ἀθανάσιος|Saint Athanasius
31|parish|Parish Chapel|Perivolia|Ἅγιος Δημήτριος|Saint Demetrius
31|parish|Cemetery Church|Palaiopyrgos|Ἅγιος Νικόλαος|Saint Nicholas
31|parish|Cemetery Church|Palaiopyrgos|Ἅγιος Χαράλαμπος|Saint Charalambos
31|parish|Cemetery Church|Lakoumenteika|Προφήτης Ἠλίας|Prophet Elijah
31|parish|Cemetery Church|Prapeika|Ἅγιος Ἰωάννης ὁ Πρόδρομος|Saint John the Baptist
31|parish|Parish Chapel|Palaiopyrgos|Ἁγία Αἰκατερίνη|Saint Catherine
31|parish|Country Chapel|Palaiopyrgos|Γέννησις Θεοτόκου καί Ζωοδόχος Πηγή|Nativity of the Theotokos and Life-Giving Spring
31|parish|Country Chapel|Kyritseika|Ἅγιος Θωμᾶς|Saint Thomas
31|parish|Country Chapel|Palaiopyrgos|Ἅγιοι Ἀπόστολοι|Holy Apostles
31|parish|Country Chapel|Palaiopyrgos|Ἅγιος Γεώργιος|Saint George
31|parish|Country Chapel|Palaiopyrgos|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
31|parish|Country Chapel|Palaiopyrgos, Mountain|Ἅγιος Κωνσταντίνος|Saint Constantine
31|parish|Country Chapel|Palaiopyrgos, Goupato|Ἅγιος Κωνσταντίνος|Saint Constantine
32|parish|Parish Church|Milia|Ἁγία Παρασκευή|Saint Paraskevi
32|parish|Country Chapel|Milia|Προφήτης Ἠλίας|Prophet Elijah
32|parish|Cemetery Church|Milia|Ἅγιος Ἀθανάσιος|Saint Athanasius
33|parish|Parish Church|Gavros|Ἅγιος Δημήτριος|Saint Demetrius
33|parish|Parish Chapel|Golemion|Μεταμόρφωσις τοῦ Σωτῆρος|Transfiguration of the Saviour
33|parish|Parish Chapel|Koutsogiannaiika|Ἅγιος Γεράσιμος|Saint Gerasimos
33|parish|Country Chapel|Koutsogiannaiika|Ἅγιος Χαράλαμπος|Saint Charalambos
33|parish|Country Chapel|Gavros|Ἅγιος Γεώργιος|Saint George
33|parish|Country Chapel|Golemion|Ἁγία Παρασκευή|Saint Paraskevi
34|parish|Parish Church|Kampos Simou|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
35|parish|Parish Church|Simou|Γέννησις τῆς Θεοτόκου|Nativity of the Theotokos
35|parish|Parish Chapel|Simou|Ἅγιος Γεώργιος|Saint George
35|parish|Country Chapel|Simou|Ἅγιος Ἀθανάσιος|Saint Athanasius
35|parish|Country Chapel|Simou|Ἅγιος Ἰωάννης|Saint John
35|parish|Country Chapel|Simou|Ἀνάληψις τοῦ Κυρίου|Ascension of the Lord
35|parish|Country Chapel|Simou|Ἅγιος Νικόλαος|Saint Nicholas
35|parish|Country Chapel|Simou|Ζωοδόχος Πηγή Παναγία Χαϊκαλιώτισσα|Life-Giving Spring Panagia Chaikaliotissa
36|parish|Parish Church|Agios Dimitrios|Ἅγιος Δημήτριος|Saint Demetrius
36|parish|Parish Chapel|Agios Dimitrios|Ἅγιος Ἀθανάσιος|Saint Athanasius
36|parish|Country Chapel|Agios Dimitrios|Γέννησις τῆς Θεοτόκου Παναγούλα|Nativity of the Theotokos Panagoula
36|parish|Parish Chapel|Agios Dimitrios|Ἅγιος Γεώργιος|Saint George
36|parish|Parish Chapel|Agios Dimitrios|Ἁγία Τριάδα|Holy Trinity
36|parish|Parish Chapel|Agios Dimitrios|Προφήτης Ἠλίας|Prophet Elijah
36|parish|Cemetery Church|Agios Dimitrios|Ἁγία Παρασκευή Νέα|New Saint Paraskevi
36|parish|Cemetery Church|Agios Dimitrios|Ἁγία Παρασκευή Παλαιά|Old Saint Paraskevi
37|parish|Parish Church|Kato Platanos|Ἁγία Παρασκευή|Saint Paraskevi
37|parish|Country Chapel|Kato Platanos|Ἅγιος Ἀνδρέας|Saint Andrew
37|parish|Country Chapel|Kato Platanos|Παμμέγιστοι Ταξιάρχες|Holy Archangels
37|parish|Country Chapel|Kato Platanos|Γενέσιον τῆς Θεοτόκου|Nativity of the Theotokos
38|parish|Parish Church|Podos|Ἅγιος Ἀθανάσιος|Saint Athanasius
38|parish|Parish Chapel|Podos|Ἅγιος Γεώργιος|Saint George
38|parish|Cemetery Church|Podos|Ἅγιος Νικόλαος|Saint Nicholas
38|parish|Country Chapel|Podos|Ἁγία Παρασκευή|Saint Paraskevi
39|parish|Parish Church|Limnitsa|Παμμέγιστοι Ταξιάρχες|Holy Archangels
39|parish|Cemetery Church|Limnitsa|Ἅγιος Ἀθανάσιος|Saint Athanasius
39|parish|Country Chapel|Limnitsa|Ἁγία Παρασκευή|Saint Paraskevi
39|parish|Country Chapel|Limnitsa|Ἁγία Φωτεινή|Saint Photini
39|parish|Country Chapel|Limnitsa|Ἅγιος Κωνσταντίνος|Saint Constantine
40|parish|Parish Church|Kryoneria|Ἅγιος Γεώργιος|Saint George
40|parish|Parish Chapel|Kryoneria|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
40|parish|Parish Chapel|Kryoneria|Ἅγιος Νικόλαος|Saint Nicholas
40|parish|Country Chapel|Kryoneria|Γέννησις τῆς Θεοτόκου|Nativity of the Theotokos
40|parish|Country Chapel|Kryoneria|Ἅγιοι Ταξιάρχαι|Holy Archangels
40|parish|Country Chapel|Kryoneria|Προφήτης Ἠλίας|Prophet Elijah
40|parish|Historic Monastery Church|Kryoneria|Ἅγιος Δημήτριος|Saint Demetrius
41|parish|Parish Church|Kokkinoxori|Ἅγιος Γεώργιος|Saint George
41|parish|Country Chapel|Kokkinoxori|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
41|parish|Parish Church|Chrysovo|Ἅγιος Γεώργιος|Saint George
41|parish|Parish Chapel|Chrysovo|Ἅγιος Χαράλαμπος|Saint Charalambos
41|parish|Country Chapel|Chrysovo|Ἅγιοι Ἀπόστολοι Πέτρος καί Παῦλος|Saints Peter and Paul
42|parish|Parish Church|Kato Chora|Ἅγιος Δημήτριος|Saint Demetrius
42|parish|Country Chapel|Kato Chora|Ἁγία Παρασκευή|Saint Paraskevi
42|parish|Country Chapel|Kato Chora|Ἅγιος Κωνσταντίνος|Saint Constantine
42|parish|Country Chapel|Kato Chora|Ἁγία Τριάδα|Holy Trinity
43|parish|Parish Church|Katafygio|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
43|parish|Country Chapel|Katafygio|Ἅγιος Γεώργιος|Saint George
43|parish|Country Chapel|Katafygio|Ἅγιοι Δώδεκα Ἀπόστολοι|Twelve Apostles
43|parish|Country Chapel|Katafygio|Ἅγιος Δημήτριος|Saint Demetrius
43|parish|Country Chapel|Katafygio|Ἅγιος Ἀθανάσιος|Saint Athanasius
43|parish|Country Chapel|Katafygio|Ἅγιοι Κωνσταντίνος καί Ἑλένη|Saints Constantine and Helen
43|parish|Country Chapel|Katafygio|Ζωοδόχος Πηγή|Life-Giving Spring
43|parish|Country Chapel|Katafygio|Ἁγία Τριάδα|Holy Trinity
44|parish|Parish Church|Elatou|Μεταμόρφωσις τοῦ Σωτῆρος|Transfiguration of the Saviour
44|parish|Country Chapel|Elatou|Ἅγιος Ἰωάννης ὁ Πρόδρομος|Saint John the Baptist
44|parish|Country Chapel|Elatou|Παναγία Ζωοδόχος Πηγή Καμάρες|Panagia Life-Giving Spring at Kamares
44|parish|Country Chapel|Elatou|Ἁγία Σοφία|Saint Sophia
44|parish|Country Chapel|Elatou|Προφήτης Ἠλίας|Prophet Elijah
44|parish|Country Chapel|Elatou|Ἅγιος Σπυρίδων|Saint Spyridon
44|parish|Country Chapel|Elatou|Ἁγία Παρασκευή|Saint Paraskevi
44|parish|Private Chapel|Elatou|Ζωοδόχος Πηγή|Life-Giving Spring
45|parish|Parish Church|Elatovrysi|Ἁγία Τριάδα|Holy Trinity
45|parish|Cemetery Church|Elatovrysi|Ἅγιος Χαράλαμπος|Saint Charalambos
45|parish|Country Chapel|Elatovrysi|Ἅγιος Ἀθανάσιος|Saint Athanasius
45|parish|Country Chapel|Elatovrysi|Ἅγιος Γεώργιος|Saint George
45|parish|Country Chapel|Elatovrysi|Ἁγία Παρασκευή|Saint Paraskevi
45|parish|Country Chapel|Elatovrysi|Γενέθλιον τῆς Θεοτόκου Παναγούλα|Nativity of the Theotokos Panagoula
45|monastery|Metochion|Elatovrysi|Παναγία Προυσιώτισσα|Panagia Prousiotissa
46|parish|Parish Church|Grigorio|Ἅγιος Νικόλαος|Saint Nicholas
46|parish|Country Chapel|Grigorio|Ἅγιος Γρηγόριος|Saint Gregory
46|parish|Cemetery Church|Grigorio|Ἅγιος Ἀθανάσιος|Saint Athanasius
46|parish|Country Chapel|Grigorio|Ἁγία Μαρίνα|Saint Marina
47|parish|Parish Church|Ampelakiotissa|Ἅγιος Νικόλαος|Saint Nicholas
47|parish|Parish Chapel|Ampelakiotissa|Ἁγία Βαρβάρα|Saint Barbara
47|parish|Parish Chapel|Ampelakiotissa|Ἅγιος Ἀντώνιος|Saint Anthony
47|parish|Country Chapel|Ampelakiotissa|Ἅγιος Παντελεήμων|Saint Panteleimon
47|parish|Country Chapel|Ampelakiotissa|Ἅγιος Ἰωάννης ὁ Θεολόγος|Saint John the Theologian
48|parish|Parish Church|Kato Platanitis|Ἅγιος Νεκτάριος|Saint Nektarios
48|parish|Cemetery Church|Platanitis|Ζωοδόχος Πηγή|Life-Giving Spring
49|parish|Parish Church|Molykrio|Ἅγιος Νικόλαος|Saint Nicholas
49|parish|Country Chapel|Molykrio|Ἀνάληψις τοῦ Σωτῆρος|Ascension of the Saviour
49|parish|Country Chapel|Molykrio|Ἅγιος Γεώργιος|Saint George
49|parish|Private Chapel|Molykrio|Ἁγία Παρασκευή|Saint Paraskevi
50|parish|Parish Church|Makynia|Ἅγιοι Κωνσταντίνος καί Ἑλένη|Saints Constantine and Helen
50|parish|Country Chapel|Makynia|Ἅγιος Θωμᾶς|Saint Thomas
50|parish|Country Chapel|Makynia|Προφήτης Ἠλίας|Prophet Elijah
51|parish|Parish Church|Antirrio|Ἅγιος Νικόλαος|Saint Nicholas
51|parish|Cemetery Church|Antirrio|Ἅγιος Βασίλειος|Saint Basil
51|parish|Country Chapel|Antirrio|Ἅγιος Παντελεήμων|Saint Panteleimon
52|parish|Parish Church|Skala|Ἅγιος Δημήτριος|Saint Demetrius
52|parish|Cemetery Church|Skala|Ἁγία Τριάδα|Holy Trinity
52|parish|Country Chapel|Skala|Ἅγιος Ἀθανάσιος|Saint Athanasius
53|parish|Parish Church|Rigani|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
53|parish|Parish Chapel|Rigani|Ἅγιοι Κωνσταντίνος καί Ἑλένη|Saints Constantine and Helen
53|parish|Country Chapel|Rigani|Προφήτης Ἠλίας|Prophet Elijah
53|parish|Country Chapel|Rigani|Ἅγιος Γεώργιος|Saint George
54|parish|Parish Church|Kastraki Pitsinaika|Ἅγιος Γεώργιος|Saint George
55|parish|Parish Church|Pitsinaika|Ἁγία Παρασκευή|Saint Paraskevi
55|parish|Parish Chapel|Pitsinaika|Ἅγιος Ἰωάννης ὁ Θεολόγος|Saint John the Theologian
55|parish|Parish Chapel|Pitsinaika|Ἅγιοι Ἀπόστολοι Πέτρος καί Παῦλος|Saints Peter and Paul
56|parish|Parish Church|Xiropigado|Ζωοδόχος Πηγή|Life-Giving Spring
56|parish|Parish Chapel|Xiropigado|Ἅγιος Ἀνδρέας|Saint Andrew
58|parish|Parish Church|Neokastro|Ἅγιος Γεώργιος|Saint George
58|parish|Parish Chapel|Neokastro|Ἁγία Παρασκευή|Saint Paraskevi
58|parish|Parish Chapel|Neokastro|Ἅγιος Ἀθανάσιος|Saint Athanasius
58|parish|Historic Monastery Church|Neokastro|Παναγία Φιλοθέου|Panagia Philotheou
59|parish|Parish Church|Mamoulada|Ἅγιος Πολύκαρπος|Saint Polycarp
59|parish|Parish Chapel|Mamoulada|Ἅγιοι Ἀπόστολοι|Holy Apostles
59|parish|Parish Chapel|Mamoulada|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
59|parish|Country Chapel|Mamoulada|Προφήτης Ἠλίας|Prophet Elijah
60|parish|Parish Church|Lygia|Ἅγιος Θωμᾶς ὁ Ἀπόστολος|Saint Thomas the Apostle
60|parish|Parish Chapel|Lygia|Ἅγιος Κυπριανός|Saint Cyprian
61|parish|Parish Church|Vomvokou|Ἅγιος Νικόλαος|Saint Nicholas
61|parish|Parish Chapel|Lefka Vomvokou|Ἅγιοι Κωνσταντίνος καί Ἑλένη|Saints Constantine and Helen
61|parish|Parish Chapel|Vomvokou|Ἅγιος Βασίλειος|Saint Basil
62|parish|Parish Church|Vlachomandra|Ἅγιος Ἀθανάσιος|Saint Athanasius
62|parish|Cemetery Church|Vlachomandra|Ἅγιος Ἀθανάσιος|Saint Athanasius
62|parish|Parish Chapel|Gefyra Bania|Ἅγιος Κοσμᾶς ὁ Αἰτωλός|Saint Kosmas the Aetolian
63|parish|Parish Church|Afroxylias|Ἅγιος Ἀνδρέας|Saint Andrew
63|parish|Parish Chapel|Afroxylias|Ἀνάληψις τοῦ Σωτῆρος|Ascension of the Saviour
63|parish|Parish Chapel|Afroxylias|Ἁγία Παρασκευή|Saint Paraskevi
63|parish|Country Chapel|Afroxylias|Ἅγιος Ἀθανάσιος|Saint Athanasius
63|parish|Country Chapel|Afroxylias|Ἁγία Τριάδα|Holy Trinity
64|parish|Parish Church|Nafpaktos|Ἅγιοι Ἀπόστολοι|Holy Apostles
65|parish|Parish Church|Palaio Panagia|Κοίμησις τῆς Θεοτόκου|Dormition of the Theotokos
66|parish|Parish Church|Nafpaktos|Ἅγιος Σπυρίδων|Saint Spyridon
67|parish|Parish Church|Lygia, Nafpaktos|Ἅγιος Νικόλαος|Saint Nicholas
68|parish|Metropolitan Cathedral|Nafpaktos|Ἅγιος Δημήτριος|Saint Demetrius
68|parish|Parish Chapel|Nafpaktos|Ἅγιος Διονύσιος|Saint Dionysius
68|parish|Cemetery Church|Nafpaktos|Ἅγιοι Θεμιστοκλῆς καί Εὐδοκία|Saints Themistocles and Eudokia
68|parish|Parish Chapel|Nafpaktos|Ἅγιος Στέφανος|Saint Stephen
69|parish|Parish Church|Nafpaktos|Ἁγία Παρασκευή|Saint Paraskevi
69|parish|Parish Chapel|Nafpaktos|Ἅγιοι Ἀνάργυροι|Holy Unmercenaries
69|parish|Parish Chapel|Nafpaktos Castle|Προφήτης Ἠλίας|Prophet Elijah
70|parish|Parish Church|Nafpaktos|Ἅγιος Γεώργιος|Saint George
mon-amp|monastery|Monastery|Ampelakiotissa|Παναγία Ἀμπελακιώτισσα|Panagia Ampelakiotissa
mon-vom|monastery|Monastery|Vomvokou|Ἅγιος Ἰωάννης ὁ Πρόδρομος|Saint John the Baptist
'''


MONASTIC_SOURCES = {
    "mon-amp": [MONASTERIES, AMPELAKIOTISSA],
    "mon-vom": [MONASTERIES, VOMVOKOU],
}


LOCAL_RANKS = {
    "Parish Church": "Ἐνοριακός Ναός",
    "Metropolitan Cathedral": "Μητροπολιτικός Καθεδρικός Ναός",
    "Parish Chapel": "Παρεκκλήσιο",
    "Country Chapel": "Ἐξωκκλήσιο",
    "Private Chapel": "Ἰδιωτικό Παρεκκλήσιο",
    "Cemetery Church": "Κοιμητηριακός Ναός",
    "Historic Monastery Church": "Πρώην Μοναστηριακός Ναός",
    "Metochion": "Μετόχιο",
    "Monastery": "Ἱερά Μονή",
}


# Exact details are carried only where the body profile publishes them.
DETAILS = {
    ("68", "Ἅγιος Δημήτριος"): {
        "phones": ["2634028244"],
        "address": ["Ἰλάρχου Τζαβέλλα 29, Ναύπακτος"],
        "founded": (
            "Θεμελιώθηκε τό 1979 καί ἐγκαινιάσθηκε τόν Ὀκτώβριο "
            "τοῦ 1981."
        ),
    },
    ("69", "Ἁγία Παρασκευή"): {
        "phones": ["2634027301"],
        "address": ["Μπότσαρη, Ἰντζέ καί Ψαροῦ, Ναύπακτος"],
    },
    ("70", "Ἅγιος Γεώργιος"): {
        "phones": ["2634028479"],
        "founded": (
            "Θεμελιώθηκε στίς 24 Μαρτίου 1964 καί ἐγκαινιάσθηκε "
            "στίς 5 Ἀπριλίου 1970."
        ),
    },
}


EXPECTED_TOTAL = 337
EXPECTED_KINDS = {"monastery": 6, "parish": 331}
EXPECTED_RANKS = {
    "Cemetery Church": 21,
    "Country Chapel": 144,
    "Historic Monastery Church": 4,
    "Metochion": 4,
    "Metropolitan Cathedral": 1,
    "Monastery": 2,
    "Parish Chapel": 87,
    "Parish Church": 71,
    "Private Chapel": 3,
}
EXPECTED_CONTACT_BODIES = 3
EXPECTED_PHONE_BODIES = 3
EXPECTED_PHONE_VALUES = 3
EXPECTED_EMAIL_BODIES = 0
EXPECTED_EMAIL_VALUES = 0
EXPECTED_SITE_BODIES = 0
EXPECTED_ADDRESS_BODIES = 2
EXPECTED_FOUNDED_BODIES = 2
EXPECTED_SERVICE_BODIES = 0
EXPECTED_SERVICE_LANGUAGE_BODIES = 0


def source_url(key):
    if key in MONASTIC_SOURCES:
        return list(MONASTIC_SOURCES[key])
    return [BLOG + POST_PATHS[key]]


def slug(value):
    value = unicodedata.normalize("NFKD", value)
    value = "".join(char for char in value if ord(char) < 128)
    value = re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")
    return value or "body"


def parse_rows():
    columns = ("source", "kind", "rank", "seat", "local_dedication",
               "dedication")
    result = []
    sequence = Counter()
    for raw_line in BODY_ROWS.strip().splitlines():
        values = [value.strip() for value in raw_line.split("|")]
        if len(values) != len(columns):
            raise ValueError("invalid Nafpaktos source row: %s" % raw_line)
        record = dict(zip(columns, values))
        key = record["source"]
        sequence[key] += 1
        row_id = "gr-nafpaktos-%s-%02d" % (key, sequence[key])
        sources = source_url(key)
        local = "%s %s" % (
            LOCAL_RANKS[record["rank"]], record["local_dedication"]
        )
        name = "%s %s, %s" % (
            record["dedication"], record["rank"], record["seat"]
        )
        item = {
            "id": row_id,
            "parent": PARENT,
            "kind": record["kind"],
            "rank": record["rank"],
            "name": name,
            "local": local,
            "seat": record["seat"],
            "country": "GR",
            "sources": sources,
            "cite": list(sources),
            "checked": CHECKED,
            "dedication": record["local_dedication"],
        }
        details = DETAILS.get((key, record["local_dedication"]), {})
        for field in ("phones", "emails", "address", "founded", "site"):
            if details.get(field):
                value = details[field]
                item[field] = list(value) if isinstance(value, list) else value
        if item.get("phones") or item.get("emails") or item.get("site"):
            item["contact_sources"] = list(sources)
            item["contact_checked"] = CHECKED
        result.append(item)
    return result


ROWS = parse_rows()
ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}


def normalize_signature(value):
    value = unicodedata.normalize("NFD", value)
    value = "".join(
        char for char in value if unicodedata.category(char) != "Mn"
    )
    return re.sub(r"[^a-z0-9]+", "", value.casefold())


def validate_ledger():
    data = json.loads(LEDGER.read_text(encoding="utf-8"))
    if data.get("v") != 1 or data.get("checked") != CHECKED:
        raise ValueError("Nafpaktos candidate ledger version drifted")
    expected_summary = {
        PARENT: EXPECTED_TOTAL,
        "total": EXPECTED_TOTAL,
        "embedded_roster_profiles": 70,
        "substantive_roster_profiles": 69,
        "exact_profile_rows": EXPECTED_TOTAL - 2,
        "parish_kind_rows": EXPECTED_KINDS["parish"],
        "monastery_kind_rows": EXPECTED_KINDS["monastery"],
        "parish_churches": EXPECTED_RANKS["Parish Church"],
        "metropolitan_cathedrals": EXPECTED_RANKS["Metropolitan Cathedral"],
        "parish_chapels": EXPECTED_RANKS["Parish Chapel"],
        "country_chapels": EXPECTED_RANKS["Country Chapel"],
        "private_chapels": EXPECTED_RANKS["Private Chapel"],
        "cemetery_churches": EXPECTED_RANKS["Cemetery Church"],
        "historic_monastery_churches": (
            EXPECTED_RANKS["Historic Monastery Church"]
        ),
        "metochia": EXPECTED_RANKS["Metochion"],
        "current_monasteries": EXPECTED_RANKS["Monastery"],
        "contact_bodies": EXPECTED_CONTACT_BODIES,
        "phone_bodies": EXPECTED_PHONE_BODIES,
        "public_phone_values": EXPECTED_PHONE_VALUES,
        "email_bodies": EXPECTED_EMAIL_BODIES,
        "public_email_values": EXPECTED_EMAIL_VALUES,
        "body_owned_sites": EXPECTED_SITE_BODIES,
        "address_bodies": EXPECTED_ADDRESS_BODIES,
        "founded_bodies": EXPECTED_FOUNDED_BODIES,
        "regular_service_bodies": EXPECTED_SERVICE_BODIES,
        "service_language_bodies": EXPECTED_SERVICE_LANGUAGE_BODIES,
    }
    if data.get("published_summary") != expected_summary:
        raise ValueError("Nafpaktos candidate ledger summary drifted")
    for key in ("candidates", "source_reconciliations",
                "official_parent_audit", "exclusions"):
        if not isinstance(data.get(key), list) or not data[key]:
            raise ValueError("Nafpaktos candidate ledger lacks %s" % key)
    candidate_ids = set()
    for candidate in data["candidates"]:
        candidate_id = candidate.get("candidate_id")
        if not candidate_id or candidate_id in candidate_ids:
            raise ValueError("Nafpaktos candidate id drifted")
        candidate_ids.add(candidate_id)
        if (candidate.get("parent") != PARENT or
                candidate.get("country") != "GR" or
                candidate.get("status") not in ("held", "reconciled") or
                not candidate.get("reason") or not candidate.get("sources")):
            raise ValueError("Nafpaktos candidate record drifted: %s" %
                             candidate_id)
    if re.search("[\u2013\u2014\u2018\u2019\u201c\u201d]",
                 json.dumps(data, ensure_ascii=False)):
        raise ValueError("Nafpaktos candidate ledger has forbidden punctuation")


def build():
    ids = set()
    signatures = {}
    kinds = Counter()
    ranks = Counter()
    profile_counts = Counter()
    allowed_hosts = {"www.parembasis.gr", "naologionimnab.blogspot.com"}
    forbidden = re.compile("[\u2013\u2014\u2018\u2019\u201c\u201d]")
    for item in ROWS:
        row_id = item["id"]
        if row_id in ids:
            raise ValueError("duplicate Nafpaktos id: %s" % row_id)
        if item["parent"] != PARENT or item["country"] != "GR":
            raise ValueError("%s carries the wrong parent or country" % row_id)
        if item["kind"] not in ("parish", "monastery"):
            raise ValueError("%s carries an unsupported kind" % row_id)
        if ((item["rank"] in ("Monastery", "Metochion")) !=
                (item["kind"] == "monastery")):
            raise ValueError("%s carries an inconsistent kind and rank" %
                             row_id)
        if not item.get("name") or not item.get("local") or not item.get("seat"):
            raise ValueError("%s lacks a required identity field" % row_id)
        if item.get("cite") != item.get("sources"):
            raise ValueError("%s cite does not match sources" % row_id)
        if item.get("checked") != CHECKED:
            raise ValueError("%s checked date drifted" % row_id)
        for source in item["sources"]:
            parsed = urlparse(source)
            if parsed.scheme != "https" or parsed.netloc not in allowed_hosts:
                raise ValueError("%s carries an unapproved source" % row_id)
        if item.get("phones"):
            for phone in item["phones"]:
                if not re.fullmatch(r"\d{10}", phone):
                    raise ValueError("%s carries malformed phone %s" %
                                     (row_id, phone))
        if (item.get("phones") or item.get("emails") or item.get("site")) and (
                item.get("contact_sources") != item.get("sources") or
                item.get("contact_checked") != CHECKED):
            raise ValueError("%s contact provenance drifted" % row_id)
        text = json.dumps(item, ensure_ascii=False)
        if forbidden.search(text):
            raise ValueError("%s contains forbidden punctuation" % row_id)
        signature = (
            item["parent"], normalize_signature(item["name"]),
            normalize_signature(item["seat"]), item["rank"]
        )
        if signature in signatures:
            raise ValueError("%s duplicates %s after normalization" %
                             (row_id, signatures[signature]))
        signatures[signature] = row_id
        ids.add(row_id)
        kinds[item["kind"]] += 1
        ranks[item["rank"]] += 1
        source_key = row_id[len("gr-nafpaktos-"):].rsplit("-", 1)[0]
        if source_key in POST_PATHS:
            profile_counts[source_key] += 1
    if (set(POST_PATHS) - set(profile_counts) != {"14"} or
            set(profile_counts) - set(POST_PATHS) or
            sum(profile_counts.values()) != EXPECTED_TOTAL - 2):
        raise ValueError("Nafpaktos exact profile reconciliation drifted")
    if len(ROWS) != EXPECTED_TOTAL:
        raise ValueError("expected %d bodies, found %d" %
                         (EXPECTED_TOTAL, len(ROWS)))
    if set(ENGLISH_NAMES) != ids or len(ENGLISH_NAMES) != len(ROWS):
        raise ValueError("Nafpaktos English name coverage drifted")
    if set(ENGLISH_SEATS) != {row["seat"] for row in ROWS}:
        raise ValueError("Nafpaktos English seat coverage drifted")
    if dict(sorted(kinds.items())) != EXPECTED_KINDS:
        raise ValueError("Nafpaktos kind totals drifted: %r" % dict(kinds))
    if dict(sorted(ranks.items())) != EXPECTED_RANKS:
        raise ValueError("Nafpaktos rank totals drifted: %r" % dict(ranks))
    coverage = (
        sum(bool(row.get("phones") or row.get("emails") or row.get("site"))
            for row in ROWS),
        sum(bool(row.get("phones")) for row in ROWS),
        sum(len(row.get("phones") or []) for row in ROWS),
        sum(bool(row.get("emails")) for row in ROWS),
        sum(len(row.get("emails") or []) for row in ROWS),
        sum(bool(row.get("site")) for row in ROWS),
        sum(bool(row.get("address")) for row in ROWS),
        sum(bool(row.get("founded")) for row in ROWS),
        sum(bool(row.get("services")) for row in ROWS),
        sum(bool(row.get("service_languages")) for row in ROWS),
    )
    expected = (
        EXPECTED_CONTACT_BODIES, EXPECTED_PHONE_BODIES,
        EXPECTED_PHONE_VALUES, EXPECTED_EMAIL_BODIES,
        EXPECTED_EMAIL_VALUES, EXPECTED_SITE_BODIES,
        EXPECTED_ADDRESS_BODIES, EXPECTED_FOUNDED_BODIES,
        EXPECTED_SERVICE_BODIES, EXPECTED_SERVICE_LANGUAGE_BODIES,
    )
    if coverage != expected:
        raise ValueError("Nafpaktos contact coverage drifted: %r" %
                         (coverage,))
    validate_ledger()
    return {
        PARENT: {
            "v": 1,
            "parent": PARENT,
            "country": "GR",
            "rows": [dict(row) for row in ROWS],
        }
    }


def fetch_source(url):
    request = Request(url, headers={
        "User-Agent": "Mozilla/5.0 Plithos directory source audit",
        "Connection": "close",
    })
    with urlopen(request, timeout=90) as response:
        if response.status >= 400:
            raise ValueError("%s returned HTTP %s" % (url, response.status))
        return (
            response.headers.get("Content-Type", "").lower(),
            response.read(), response.geturl(),
        )


def visible_text(payload):
    value = html.unescape(re.sub(r"<[^>]+>", " ", payload))
    return re.sub(r"\s+", " ", value).strip()


def check_live_sources():
    content_type, payload, unused = fetch_source(OFFICIAL_NAOLOGION)
    if "html" not in content_type:
        raise ValueError("official Naologion returned a non-HTML response")
    page = payload.decode("utf-8", "replace")
    if "https://naologionimnab.blogspot.com/" not in page:
        raise ValueError("official Naologion no longer embeds the roster")
    content_type, payload, unused = fetch_source(BLOG_FEED)
    if "json" not in content_type:
        raise ValueError("embedded roster feed returned a non-JSON response")
    feed = json.loads(payload.decode("utf-8"))
    entries = feed.get("feed", {}).get("entry", [])
    if len(entries) != 70:
        raise ValueError("embedded roster expected 70 profiles, found %d" %
                         len(entries))
    live_urls = set()
    for entry in entries:
        for link in entry.get("link", []):
            if link.get("rel") == "alternate":
                live_urls.add(link.get("href", ""))
    expected_urls = {BLOG + path for path in POST_PATHS.values()}
    missing = sorted(expected_urls - live_urls)
    if missing:
        raise ValueError("embedded roster lost profile URLs: %r" % missing[:5])
    if live_urls - expected_urls != {PLACEHOLDER_PROFILE}:
        raise ValueError("embedded roster extra profile set drifted")
    feed_text = json.dumps(feed, ensure_ascii=False)
    for marker in (
        "2634028244", "2634027301", "2634028479",
        "Ἰλάρχου Τζαβέλλα 29", "Μπότσαρη, Ἰντζέ καί Ψαροῦ",
    ):
        if marker not in feed_text:
            raise ValueError("embedded roster detail drifted: %s" % marker)
    content_type, payload, unused = fetch_source(MONASTERIES)
    if "html" not in content_type:
        raise ValueError("monastery roster returned a non-HTML response")
    text = visible_text(payload.decode("utf-8", "replace"))
    for marker in ("Μονὴ Ἀμπελακιώτισσας", "Μονὴ Βομβοκοῦς",
                   "Μονὴ Μεταμορφώσεως"):
        if marker not in text:
            raise ValueError("monastery roster marker drifted: %s" % marker)
    for url, marker in (
        (AMPELAKIOTISSA, "Ἀμπελακιώτισσας"),
        (VOMVOKOU, "Ἱερὰ Μονὴ Ἁγίου Ἰωάννου Προδρόμου Βομβοκοῦς"),
        (METAMORPHOSIS, "πρώην Ἱερᾶς Μονῆς Μεταμορφώσεως"),
    ):
        content_type, payload, unused = fetch_source(url)
        if "html" not in content_type or marker not in visible_text(
                payload.decode("utf-8", "replace")):
            raise ValueError("monastery source marker drifted: %s" % marker)
    content_type, payload, unused = fetch_source(HISTORY)
    if "html" not in content_type:
        raise ValueError("Metropolis history returned a non-HTML response")
    text = visible_text(payload.decode("utf-8", "replace"))
    for marker in (
        "Ἐνοριακοὶ Ναοὶ 92",
        "Παρεκκλήσια καὶ Ἐξωκκλήσια 200",
        "Μοναστηριακοὶ Ναοὶ 4",
        "Ἱερὸ Ἡσυχαστήριο Παναγίας Γοργοεπηκόου",
    ):
        if marker not in text:
            raise ValueError("Metropolis history marker drifted: %s" % marker)
    content_type, payload, unused = fetch_source(CHURCH_OF_GREECE)
    if "html" not in content_type or "Ναυπάκτου και Αγίου Βλασίου" not in (
            visible_text(payload.decode("utf-8", "replace"))):
        raise ValueError("Church of Greece parent marker drifted")


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--check-live", action="store_true")
    mode.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    payloads = build()
    if args.check_live:
        check_live_sources()
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2,
                         sort_keys=True))
    else:
        print(
            "Nafpaktos and Agios Vlasios: %d exact current worship bodies; "
            "%d carry public body-associated phone routes" %
            (EXPECTED_TOTAL, EXPECTED_PHONE_BODIES)
        )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("directory Nafpaktos: %s" % exc, file=sys.stderr)
        raise SystemExit(1)
