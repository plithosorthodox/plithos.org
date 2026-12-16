#!/usr/bin/env python3
"""
The directory of Churches.

Builds data/directory.v1.json from the table below. The table is the
sourced record: every row carries the address it was read from and the day
it was read, and both are shown to the reader on the page.

The rule the table obeys is written in docs/DIRECTORY.md and is not
restated here, except for the one line that governs every edit to this
file: a body appears because an autocephalous Church lists it among its
own, and where Churches differ the row says who lists it rather than which
is right.

    python3 tools/directory.py --check
    python3 tools/directory.py --write
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import directory_rows
import directory_branches
import directory_brazil
import directory_moldova

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "directory.v1.json"
OFFICE_CONTACTS = Path(__file__).with_name("directory_rows") / "_office_contacts.json"

# The day the spine was read. Every row below was confirmed on it.
READ = "2026-09-13"

# The two lists the rows were read from. A row names whichever it came
# from, so a reader can see for himself.
OCA_LIST = "https://www.oca.org/directories/world-churches"
ASSEMBLY = "https://www.assemblyofbishops.org/directories/jurisdictions"
EP_EUROPE = "https://ec-patr.org/en/other-eparchies-in-europe/"
EP_ASIA = "https://ec-patr.org/en/eparchies-of-the-throne/eparchies-in-asia/"
SPC_EPARHIJE = "http://arhiva.spc.rs/sr/linkovi/linkovi_eparhija.html"
RO_DIOC = "https://patriarhia.ro/en/organization-of-the-romanian-orthodox-church/dioceses/"
# The same list in the Patriarchate's own language. The English edition names
# each see and the Romanian one names it as it names itself, so a row read
# from both carries its own name without anything being transliterated here.
RO_DIOC_RO = "https://patriarhia.ro/organizarea-bisericii-ortodoxe-romane/eparhii/"
RO_MITR_RO = "https://patriarhia.ro/organizarea-bisericii-ortodoxe-romane/mitropolii/"

# ---------------------------------------------------------------- the rows
#
# `name` is as the source prints it in its list, so the twenty rows read
# from one list read alike. `styled` is the body's own English designation
# where its own site was read here, and `local` its own language. Four
# sites refused the request from here - Serbia, Cyprus, the Czech Lands and
# Macedonia - so those rows carry the list as their source and say so.
#
# The Patriarchate of Jerusalem writes its own title with a Latin v where the
# Greek nu belongs - Patriarcheiov - which is a slip of a keyboard and not a
# spelling. The row carries the letter the title plainly means. Nothing else
# on any row is altered from what the body prints.
#
# Public institutional email addresses and telephone numbers may be recorded
# as `emails` and `phones` when the body or its Church publishes them for
# contact. They keep a separate `contact_checked` date and
# `contact_sources`, because refreshing a telephone number does not establish
# that every other fact on the row was read again.

CHURCHES = [
 dict(id="constantinople", order=1, kind="church",
      name="The Church of Constantinople",
      styled="Ecumenical Patriarchate",
      local="Οικουμενικό Πατριαρχείο",
      seat="Istanbul", country="TR",
      address=["Rum Patrikliği", "Dr. Sadık Ahmet Cad. No. 19", "34083 Fatih-İstanbul"],
      site="https://ec-patr.org/",
      sources=["https://ec-patr.org/",
               "https://ec-patr.org/en/ecumenical-patriarchate/history/"
               "brief-historical-note/"]),

 dict(id="alexandria", order=2, kind="church",
      name="The Church of Alexandria",
      styled="Patriarchate of Alexandria",
      local="Πατριαρχείο Αλεξανδρείας",
      seat="Alexandria", country="EG",
      address=["PO Box 2006", "Alexandria"],
      site="https://www.patriarchateofalexandria.com/", checked="2026-09-14",
      sources=["https://www.patriarchateofalexandria.com/",
               "https://www.patriarchateofalexandria.com/to-patriarcheio/"
               "patriarcheio-istorika-stoicheia/"]),

 dict(id="antioch", order=3, kind="church",
      name="The Church of Antioch",
      styled="Greek Orthodox Patriarchate of Antioch and All the East",
      seat="Damascus", country="SY",
      address=["BP 0009", "Damascus"],
      local=u"\u0628\u0637\u0631\u064a\u0631\u0643\u064a\u0651\u0629 "
            u"\u0623\u0646\u0637\u0627\u0643\u064a\u0629 "
            u"\u0648\u0633\u0627\u0626\u0631 "
            u"\u0627\u0644\u0645\u0634\u0631\u0642",
      site="https://antiochpatriarchate.org/", checked="2026-09-14",
      sources=["https://antiochpatriarchate.org/",
               "https://antiochpatriarchate.org/ar/home/",
               "https://antiochpatriarchate.org/en/home/"]),

 dict(id="jerusalem", order=4, kind="church",
      name="The Church of Jerusalem",
      local=u"Πατριαρχείον Ιεροσολύμων",
      styled="Greek Orthodox Patriarchate of Jerusalem",
      seat="Jerusalem", country="IL",
      address=["P.O. Box 19632", "91190 Jerusalem"],
      site="https://jerusalem-patriarchate.info/", checked="2026-09-14",
      sources=["https://jerusalem-patriarchate.info/",
               "https://en.jerusalem-patriarchate.info/"]),

 dict(id="russia", order=5, kind="church",
      name="The Church of Russia",
      styled="Russian Orthodox Church",
      local="Русская Православная Церковь",
      seat="Moscow", country="RU",
      address=["5 Chisty Pereulok", "Moscow 119034"],
      site="https://patriarchia.ru/", checked="2026-09-14",
      sources=["https://patriarchia.ru/",
               "https://mospat.ru/ru/"]),

 # Read at last from its own hand. patriarchate.ge answers with two hundred
 # kilobytes that carry no text, which had been taken for a cyber-security
 # interstitial; it is a Laravel application that hands its whole content to
 # the browser as JSON in one data-page attribute, and plain curl reads it.
 # The Church writes its own name in its own running text on the page of its
 # Holy Synod, and that page also carries the Patriarchate's street, in
 # Georgian, where the row had been keeping a transliteration read off
 # another Church's directory.
 dict(id="georgia", order=6, kind="church",
      name="The Church of Georgia",
      local=u"საქართველოს სამოციქულო ავტოკეფალური მართლმადიდებელი ეკლესია",
      seat="Tbilisi", country="GE",
      address=[u"ერეკლე II-ის მოედანი #1", u"ქ. თბილისი"],
      site="https://patriarchate.ge/", checked="2026-09-14",
      sources=["https://patriarchate.ge/",
               "https://patriarchate.ge/sinodi/members/all"]),

 dict(id="serbia", order=7, kind="church",
      name="The Church of Serbia",
      styled="Serbian Orthodox Church",
      local=u"\u0421\u0440\u043f\u0441\u043a\u0430 "
            u"\u041f\u0440\u0430\u0432\u043e\u0441\u043b\u0430\u0432\u043d\u0430 "
            u"\u0426\u0440\u043a\u0432\u0430",
      seat="Belgrade", country="RS", checked="2026-09-14",
      address=["Kralja Petra 5", "11000 Belgrade"],
      site="https://spc.rs/",
      sources=["http://arhiva.spc.rs/eng/contact",
               "http://arhiva.spc.rs/sr/kontakt.html", SPC_EPARHIJE]),

 dict(id="romania", order=8, kind="church",
      name="The Church of Romania",
      styled="Romanian Orthodox Church",
      local="Biserica Ortodoxă Română",
      seat="Bucharest", country="RO",
      address=["Aleea Patriarhiei 2", "Bucharest"],
      site="https://patriarhia.ro/", checked="2026-09-14",
      founded=[u"Patriarhia Ecumenică a acordat autocefalia Bisericii Ortodoxe Române, la data de 25 aprilie 1885.",
               u"La 25 februarie 1925 a fost promulgată Legea pentru înființarea Patriarhiei Române, la 6 mai 1925 au fost promulgate Legea și Statutul de organizare a Bisericii Ortodoxe Române, cu aplicarea principiilor Statutului Organic Șaguna, iar la 1 noiembrie 1925 a avut loc investitura și întronizarea primului patriarh, Miron Cristea (1925-1939)."],
      sources=["https://patriarhia.ro/", RO_DIOC_RO,
               "https://patriarhia.ro/istoria-bisericii-ortodoxe-romane/"]),

 dict(id="bulgaria", order=9, kind="church",
      name="The Church of Bulgaria",
      styled="Bulgarian Orthodox Church - Bulgarian Patriarchate",
      local="Българска Православна Църква - Българска Патриаршия",
      seat="Sofia", country="BG",
      address=["Oborishte 4", "1000 Sofia"],
      site="https://bg-patriarshia.bg/", checked="2026-09-14",
      founded=[u"на 27 февруари 1870г. султан Абдул Азис подписва ферман за учредяването на самостоятелна българска църковна структура под формата на екзархия, полузависима от Вселенската цариградска патриаршия",
               u"Така на 10 май 1953г. БПЦ официално е провъзгласена за патриаршия, а за патриарх е избран Пловдивският митрополит Кирил."],
      sources=["https://bg-patriarshia.bg/",
               "https://bg-patriarshia.bg/statute",
               "https://bg-patriarshia.bg/dioceses"]),

 dict(id="cyprus", order=10, kind="church",
      name="The Church of Cyprus",
      local=u"Ἐκκλησία τῆς Κύπρου",
      seat="Nicosia", country="CY",
      address=[u"Τ.Θ. 21130", u"1502 Λευκωσία"],
      site="https://churchofcyprus.org.cy/",
      sources=["https://churchofcyprus.org.cy/stoicheia-epikoinonias",
               "https://churchofcyprus.org.cy/diikitiki_diathrosi"]),

 dict(id="greece", order=11, kind="church",
      name="The Church of Greece",
      local="Η Εκκλησία της Ελλάδος",
      seat="Athens", country="GR",
      address=["Ag. Philotheis 21", "10556 Athens"],
      site="https://ecclesiagreece.gr/",
      sources=["https://ecclesiagreece.gr/", OCA_LIST]),

 dict(id="albania", order=12, kind="church",
      name="The Church of Albania",
      local="Kisha Orthodhokse Autoqefale e Shqipërisë",
      seat="Tirana", country="AL",
      address=["Rruga e Kavajës 151", "Tirana"],
      site="https://orthodoxalbania.org/", checked="2026-09-14",
      founded=[u"Kisha Orthodhokse e Shqipërisë u shpall Autoqefale fillimisht nga Kongresi i Beratit, më 10-12 shtator 1922.",
               u"Më 12 prill 1937 u dha Tomos-i Patriarkal dhe Sinodal \"mbi bekimin e Autoqefalisë së Kishës Orthodhokse në Shqipëri\"."],
      sources=["https://orthodoxalbania.org/",
               "https://orthodoxalbania.org/2026/contact-us/",
               "https://orthodoxalbania.org/2026/kisha-jone/historia-e-kishes/"]),

 dict(id="poland", order=13, kind="church",
      name="The Church of Poland",
      local="Polski Autokefaliczny Kościół Prawosławny",
      seat="Warsaw", country="PL",
      address=["Al. Solidarności 52", "03-402 Warszawa"],
      site="https://www.orthodox.pl/", checked="2026-09-14",
      sources=["https://www.orthodox.pl/", "https://www.orthodox.pl/kontakt/"]),

 dict(id="czech-slovakia", order=14, kind="church",
      name="The Church of the Czech Lands and Slovakia",
      local=u"Pravoslávna cirkev v českých krajinách a na Slovensku",
      seat="Prešov", country="SK",
      address=["Bayerova 8", "08001 Prešov"],
      site="https://orthodox.sk/", checked="2026-09-14",
      founded=[u"patriarcha Alexij v roku 1951 autokefalitu udelil",
               u"Po nadviazaní bližších vzťahov Jeho Blaženosť metropolita Dorotej písomne požiadal Ekumenický patriarchát o potvrdenie autokefality. Tejto žiadosti bolo vyhovené vydaním Patriaršieho a synodálneho Tomosu č. 1058 dňa 27. augusta 1998."],
      sources=["https://orthodox.sk/kontakt/", "https://orthodox.sk/",
               "https://orthodox.sk/pravoslavna-cirkev/historia/"]),

 dict(id="oca", order=15, kind="church",
      name="The Orthodox Church in America",
      seat="Syosset, New York", country="US",
      address=["PO Box 675", "Syosset, NY 11791-0675"],
      site="https://www.oca.org/",
      sources=["https://www.oca.org/", "https://www.oca.org/dioceses"],
      founded="Founded in 1794 - Granted Autocephaly in 1970",
      checked="2026-09-14",
      standing="Autocephaly was granted by the Church of Russia on 10 April 1970.",
      standing_source="https://www.oca.org/history-archives/tomos-of-autocephaly"),

 dict(id="macedonia", order=16, kind="church",
      name="The Macedonian Orthodox Church - Ohrid Archbishopric",
      local="Македонска Православна Црква - Охридска Архиепископија",
      seat="Skopje", country="MK",
      address=["Партизански одреди 12", "1000 Скопје"],
      site="http://www.mpc.org.mk/", sources=["http://www.mpc.org.mk/", OCA_LIST],
      standing="The Church of Serbia handed it a Tomos confirming its autocephaly on 5 June 2022.",
      standing_source="http://arhiva.spc.rs/sr/patrijarh_srpski_porfirije_uruchio_arhiepiskopu_stefanu_tomos_kojim_se_potvrdjuje_autekefalnost_make.html"),

 dict(id="ukraine-uoc", order=17, kind="church",
      name="The Church of Ukraine",
      local=u"Українська Православна Церква",
      styled="Ukrainian Orthodox Church",
      seat="Kyiv", country="UA",
      address=["Sichnevoho Povstannia 25, korp. 49", "01015 Kyiv"],
      site="https://church.ua/",
      sources=["https://church.ua/", OCA_LIST],
      standing="Its Council of 27 May 2022 amended the Statute in terms it says testify to the full independence and autonomy of the Ukrainian Orthodox Church.",
      standing_source="https://uoc-news.church/2022/05/28/resolutions-council-ukrainian-orthodox-church-may-27-2022/?lang=en"),

 dict(id="ukraine-ocu", order=18, kind="church",
      name="Orthodox Church of Ukraine",
      local="Православна Церква України",
      seat="Kyiv", country="UA",
      address=["Triokhsviatytelska 8", "01001 Kyiv"],
      site="https://www.pomisna.info/",
      source="https://www.pomisna.info/",
      standing="The Ecumenical Patriarchate bestowed autocephaly by Patriarchal and Synodal Tomos in January 2019.",
      standing_source="https://ec-patr.org/en/patriarchal-and-synodal-tomos-for-the-bestowal-of-the-ecclesiastical-status-of-autocephaly-to-the-orthodox-church-in-ukraine/"),

 dict(id="sinai", order=19, kind="autonomous",
      name="The Church of Sinai",
      local=u"Ιερά Μονή Θεοβαδίστου Όρους Σινά, Αγίας Αικατερίνης",
      seat="Mount Sinai", country="EG",
      address=["Monastery of Saint Catherine at Mount Sinai", "c/o Midan el-Daher", "11271 Cairo"],
      site="https://www.sinaimonastery.com/index.php/en/", checked="2026-09-14",
      founded=["The Augusta Helen went to Jerusalem in the year AD 327, and the monks of "
               "Sinai appealed to her for the construction of a church at the site of the "
               "Burning Bush. This chapel is sometimes referred to as the Chapel of Saint "
               "Helen, and is dated to the year AD 330.",
               "The flourishing of Sinai monasticism was greatly aided by the command of "
               "the Emperor Justinian (who reigned from 527-565 AD) to construct a great "
               "basilica at the site of the Burning Bush, and high surrounding walls."],
      sources=["https://www.sinaimonastery.com/index.php/en/history/sinai-monasticism",
               "https://www.sinaimonastery.com/index.php/en/history",
               "https://www.sinaimonastery.com/index.php/en/history/"
               "the-sinai-monastery-today"]),

 dict(id="finland", order=20, kind="autonomous",
      name="The Autonomous Church of Finland",
      local=u"Suomen Ortodoksinen Kirkko",
      seat="Helsinki", country="FI",
      address=["Liisankatu 29 A", "00170 Helsinki"],
      site="https://ort.fi/", checked="2026-09-14",
      founded=[u"In 1892, the independent Archbishopric of Finland and Vyborg was established, also thus becoming the first Orthodox bishopric in Finland.",
               u"In 1923, the Church transferred from the authority of the Moscow Patriarchate to the Ecumenical Patriarchate of Constantinople."],
      sources=["https://ort.fi/", "https://ort.fi/yhteystiedot/",
               "https://ort.fi/en/finnish-orthodox-church"]),

 dict(id="japan", order=21, kind="autonomous",
      name="The Church of Japan",
      local=u"日本ハリストス正教会",
      seat="Tokyo", country="JP",
      address=["Nicholai-do, 1-4 Surugadai", "Kanda, Chiyoda-ku", "Tokyo 101"],
      site="https://www.orthodoxjapan.jp/", checked="2026-09-14",
      founded=[u"文久元年（1861年）、日本への伝道を決意した聖ニコライが函館にやってきました。",
               u"1970（昭和45）年、米ソの冷戦の緩和に伴い対話がよみがえり、「メトロポリア」がロシア正教会から独立して「独立教会」（アフトケファリア）となるのに伴い、日本正教会もモスクワ総主教の祝福を受け「自治教会」（アフトノモス）となりました。"],
      sources=["https://www.orthodoxjapan.jp/",
               "https://www.orthodoxjapan.jp/seikyoukai.html",
               "https://www.orthodoxjapan.jp/h-n.html"]),

 dict(id="estonia-eaok", order=22, kind="autonomous",
      name="Orthodox Church of Estonia",
      local="Eesti Apostlik-Õigeusu Kirik",
      seat="Tallinn", country="EE",
      site="https://www.eoc.ee/", checked="2026-09-14",
      founded=[u"1923 aastal Konstantinoopoli patriarhaadi poolt antud Tomos e. "
               u"iseseisvusakt sai Eesti Apostlik-\u00d5igeusu Kiriku autonoomia aluseks.",
               u"1996. aasta 20. veebruaril taastas Konstantinoopoli patriarh "
               u"Bartholomeos 1923. aastal EA\u00d5K-le antud Tomose."],
      sources=["https://www.eoc.ee/",
               "https://www.eoc.ee/eesti-apostlik-oigeusu-kirik/ajalugu/"],
      standing="The Ecumenical Patriarchate names it among the autonomous Churches of the Throne.",
      standing_source="https://ec-patr.org/en/eparchies-of-the-throne/autonomous-churches/"),
]


# ------------------------------------------------------------- the dioceses
#
# North America first, and complete: every canonical jurisdiction on the
# continent and every diocese of the one autocephalous Church that is of it.
# It is the largest Orthodox population outside the traditional lands, it is
# where most readers of this site are, and - the reason it could be done
# first - the bishops of all of these Churches sit in one Assembly which
# publishes one list of them. That list is what a register wants: not one
# Church's view of who is here, but the view they hold together.
#
# The rest of the world follows. The Ecumenical Patriarchate's eparchies in
# Europe, Asia and Oceania are named on its own site but without addresses,
# and the metropolises of Greece and Turkey run to a hundred more; those are
# the next pass, not this one.

DIOCESES = [
 # The Orthodox Church in America's own fourteen dioceses stood here and are
 # now in directory_rows/oca.py, a file to a Church like every other. Nothing
 # about them changed in the move, the date each was read included.

 # Under the Ecumenical Patriarchate.
 dict(id="goarch", parent="constantinople",
      name="Greek Orthodox Archdiocese of America",
      local="Ἱερά Ἀρχιεπισκοπή Ἀμερικῆς",
      rank="Archdiocese",
      seat="New York", country="US", checked="2026-09-14",
      address=["8 E. 79th St", "New York, NY 10021"],
      founded=(
       "Ἱδρύθη τό ἔτος 1922 ὡς Ἀρχιεπισκοπή Βορείου καί Νοτίου Ἀμερικῆς, "
       "ἔχουσα τόν Ἀρχιεπίσκοπον καί τούς περί αὐτόν Ἐπισκόπους"),
      site="https://www.goarch.org/",
      sources=["https://ec-patr.org/en/eparchies-of-the-throne/eparchies-in-america/",
               "https://ec-patr.org/en/entities/holy-archdiocese-of-america/",
               "https://ec-patr.org/entities/iera-archiepiskopi-ipa/"]),
 dict(id="acrod", parent="constantinople",
      name="American Carpatho-Russian Orthodox Diocese of North America",
      rank="Diocese",
      seat="Johnstown, Pennsylvania", country="US", checked="2026-09-14",
      address=["312 Garfield Street", "Johnstown, PA 15906"],
      site="https://www.acrod.org/",
      sources=["https://www.acrod.org/about/contact/",
               "https://ec-patr.org/entities/orthodoksoi-karpathorosoi-stis-ipa/"]),
 dict(id="uoc-usa", parent="constantinople",
      name="Ukrainian Orthodox Church of the USA",
      seat="Somerset, New Jersey", country="US", checked="2026-09-14",
      address=["Metropolia Center", "135 Davidson Avenue", "Somerset, NJ 08873"],
      site="https://uocofusa.org/",
      sources=["https://uocofusa.org/",
               "https://ec-patr.org/entities/orthodoksoi-oykranoi-stis-ipa/"]),
 dict(id="uocc", parent="constantinople",
      name="Ukrainian Orthodox Church of Canada",
      seat="Winnipeg, Manitoba", country="CA", checked="2026-09-14",
      address=["9 St. John's Avenue", "Winnipeg, MB R2W 1G8"],
      site="https://www.uocc.ca/",
      sources=["https://www.uocc.ca/contact/",
               "https://ec-patr.org/entities/ukrainian-orthodox-church-in-canada/"]),
 dict(id="albanian-americas", parent="constantinople",
      name="Albanian Orthodox Diocese of the Americas",
      local="Dioqeza Ortodokse Shqiptare e Amerikave",
      rank="Diocese",
      seat="Boston, Massachusetts", country="US", checked="2026-09-14",
      address=["PO Box 224", "245 D Street", "South Boston, MA 02127-0003"],
      site="https://albaniandiocese-ep.org/",
      sources=["https://albaniandiocese-ep.org/",
               "https://ec-patr.org/entities/albanian-orthodox-diocese-in-america/"]),

 # Under Antioch.
 dict(id="antiochian-na", parent="antioch",
      name="Antiochian Orthodox Christian Archdiocese of North America",
      seat="Englewood, New Jersey", country="US",
      address=["PO Box 5238", "Englewood, NJ 07631-5238"],
      local=u"\u0646\u064a\u0648\u064a\u0648\u0631\u0643 "
            u"\u0648\u0633\u0627\u0626\u0631 \u0623\u0645\u064a\u0631\u0643\u0627 "
            u"\u0627\u0644\u0634\u0645\u0627\u0644\u064a\u0651\u0629",
      rank="Archdiocese", checked="2026-09-14",
      site="https://www.antiochian.org/",
      sources=["https://www.antiochian.org/", OCA_LIST,
               "https://antiochpatriarchate.org/ar/category/archdioceses/64/"]),

 # Under Russia. The Russian Orthodox Church Outside of Russia stood here
 # and no longer does: the Statute of the Russian Orthodox Church names it a
 # self-governing part of that Church with its own dioceses, and a body with
 # dioceses is not one. Its row is in directory_rows/_churches.py.
 dict(id="mp-parishes-usa", parent="russia",
      name="The Patriarchal Parishes in the USA",
      seat="New York", country="US",
      address=["15 E. 97th Street", "New York, NY 10029"],
      site="https://mospatusa.com/", checked="2026-09-14",
      founded=u"1970 \u0433.",
      sources=["https://mospatusa.com/",
               "https://patriarchia.ru/org/286"]),

 # Under Serbia.
 # Eastern and Western America publish their own names in English and in no
 # other language, so neither carries a name in its own language and none is
 # invented for it here. New Gracanica and Midwestern America prints its own
 # across its own front page in Serbian, and that is what its row carries.
 dict(id="serbian-eastern", parent="serbia", name="Diocese of Eastern America",
      styled="Serbian Orthodox Diocese of Eastern America",
      rank="Diocese",
      seat="New Rochelle, New York", country="US", checked="2026-09-14",
      address=["65 Overlook Circle", "New Rochelle, NY 10804-4501"],
      site="https://www.easterndiocese.org/",
      sources=["https://www.easterndiocese.org/",
               "https://www.serborth.org/easternamerica", SPC_EPARHIJE]),
 dict(id="serbian-western", parent="serbia", name="Diocese of Western America",
      rank="Diocese",
      seat="Alhambra, California", country="US", checked="2026-09-14",
      address=["1621 W Garvey Avenue", "Alhambra, CA 91803"],
      site="https://westsrbdio.org/",
      sources=["https://westsrbdio.org/",
               "https://www.serborth.org/westernamerica", SPC_EPARHIJE]),
 dict(id="serbian-midwestern", parent="serbia",
      name="Diocese of New Gracanica and Midwestern America",
      local=u"\u0415\u043f\u0430\u0440\u0445\u0438\u0458\u0430 "
            u"\u043d\u043e\u0432\u043e\u0433\u0440\u0430\u0447\u0430\u043d\u0438"
            u"\u0447\u043a\u043e-\u0441\u0440\u0435\u0434\u045a\u0435\u0437\u0430"
            u"\u043f\u0430\u0434\u043d\u043e\u0430\u043c\u0435\u0440\u0438\u0447"
            u"\u043a\u0430",
      rank="Diocese",
      seat="Third Lake, Illinois", country="US", checked="2026-09-14",
      address=["35240 W Grant Ave", "Third Lake, IL 60046"],
      site="https://newgracanica.org/",
      sources=["https://newgracanica.org/",
               "https://www.serborth.org/newgracanica", SPC_EPARHIJE]),

 # Under Romania.
 # As with Germany, the Romanian list of eparchies names the Archdiocese of
 # the United States of America and the English list names the Metropolia over
 # it. The Romanian name here is the one the Patriarchate's own list of
 # metropolises prints.
 dict(id="romanian-americas", parent="romania",
      name="Romanian Orthodox Metropolia of the Americas",
      local=u"Mitropolia Ortodox\u0103 Rom\u00e2n\u0103 a celor dou\u0103 Americi",
      rank="Metropolia",
      seat="Chicago, Illinois", country="US", checked="2026-09-14",
      address=["5410 N. Newland Ave", "Chicago, IL 60656-2026"],
      site="https://www.mitropolia.us/index.php/en/",
      sources=[RO_DIOC, RO_MITR_RO, "https://www.mitropolia.us/index.php/en/"]),

 # Under Bulgaria.
 dict(id="bulgarian-usa", parent="bulgaria",
      name="Bulgarian Eastern Orthodox Diocese of the USA, Canada and Australia",
      seat="New York", country="US",
      address=["550A W. 50th St", "New York, NY 10019"],
      local=u"\u0411\u044a\u043b\u0433\u0430\u0440\u0441\u043a\u0430 "
            u"\u0438\u0437\u0442\u043e\u0447\u043d\u043e\u043f\u0440\u0430\u0432"
            u"\u043e\u0441\u043b\u0430\u0432\u043d\u0430 \u0435\u043f\u0430\u0440"
            u"\u0445\u0438\u044f \u0432 \u0421\u0410\u0429, "
            u"\u041a\u0430\u043d\u0430\u0434\u0430 \u0438 "
            u"\u0410\u0432\u0441\u0442\u0440\u0430\u043b\u0438\u044f",
      styled="Bulgarian Orthodox Diocese of the USA, Canada, and Australia",
      rank="Diocese", checked="2026-09-14",
      site="https://www.bulgariandiocese.org/",
      sources=["https://www.bulgariandiocese.org/contact",
               "https://bg-patriarshia.bg/dioceses",
               "https://bg-patriarshia.bg/statute"]),

 # The Ecumenical Patriarchate's eparchies beyond North America, from its
 # own pages for each. Where the address it publishes for an eparchy did not
 # answer, the row keeps the postal address - which is the part a reader can
 # still use - and offers no link rather than a dead one.
 dict(id="ep-thyateira", parent="constantinople",
      name="Archdiocese of Thyateira and Great Britain",
      local="Ἱερά Ἀρχιεπισκοπή Θυατείρων καί Μεγάλης Βρεταννίας",
      rank="Archdiocese",
      seat="London", country="GB", checked="2026-09-14",
      address=["Thyateira House", "5 Craven Hill", "London W2 3EN"],
      founded=(
       "Ἱδρύθη τό ἔτος 1922. Ἀνεδείχθη εἰς Ἀρχιεπισκοπήν τό πρῶτον τό 1954. "
       "Διαιρεθεῖσα εἰς 4 Μητροπόλεις τό 1962, ἀνεδείχθη ἐκ νέου εἰς "
       "Ἀρχιεπισκοπήν τόν Φεβρουάριον τοῦ ἔτους 1968"),
      site="https://www.thyateira.org.uk/",
      sources=["https://ec-patr.org/en/entities/holy-archdiocese-of-thyatira-and-great-britain/",
               "https://ec-patr.org/entities/iera-arxiepiskopi-thyateiron-megalis-vretanias/"]),
 dict(id="ep-france", parent="constantinople",
      name="Greek Orthodox Metropolis of France",
      local="Metropole grecque-orthodoxe de France",
      rank="Metropolis",
      seat="Paris", country="FR", checked="2026-09-14",
      address=["7 Rue Georges Bizet", "75116 Paris"],
      founded=(
       "Ἱδρύθη τό ἔτος 1963, δι' ἀποσπάσεως ἐκ τῆς μέχρι τότε Ἀρχιεπισκοπῆς "
       "Θυατείρων καί Μεγάλης Βρεταννίας"),
      sources=["https://ec-patr.org/en/entities/metropolis-of-france/",
               "https://ec-patr.org/entities/iera-mitropoli-gallias/"]),
 dict(id="ep-germany", parent="constantinople",
      name="Greek Orthodox Metropolis of Germany",
      local="Griechisch-Orthodoxe Metropolie von Deutschland",
      rank="Metropolis",
      seat="Bonn", country="DE", checked="2026-09-14",
      address=["Dietrich-Bonhoeffer-Str. 2", "53227 Bonn"],
      founded=(
       "Ἱδρύθη τῇ 5ῃ Φεβρουαρίου 1963, δι' ἀποσπάσεως ἐκ τῆς Ἀρχιεπισκοπῆς "
       "Θυατείρων καί Μεγάλης Βρεταννίας, δι' ἐκδοθέντος Ἱδρυτικοῦ "
       "Πατριαρχικοῦ καί Συνοδικοῦ Τόμου"),
      site="https://www.orthodoxie.net/",
      sources=["https://ec-patr.org/en/entities/holy-metropolis-of-germany/",
               "https://ec-patr.org/entities/iera-mitropoli-germanias/"]),
 dict(id="ep-ukrainian-western-europe", parent="constantinople",
      kind="diocese", rank="Diocese",
      name="Ukrainian Orthodox Diocese of Western Europe",
      local="Ukrainische Orthodoxe Diözese von Westeuropa",
      country="DE", checked="2026-11-14",
      site="https://www.uokd.de/",
      sources=["https://www.uokd.de/",
               "https://www.uokd.de/gemeinden"]),
 {'id': 'ep-ukrainian-great-britain',
  'parent': 'constantinople',
  'kind': 'diocese',
  'rank': 'Eparchy',
  'name': 'Ukrainian Orthodox Eparchy in Great Britain',
  'local': 'Українська Автокефальна Православна Церква у Великій Британії',
  'country': 'GB',
  'sources': ['https://www.uocofusa.org/news/2362/archpastoral-visitation-to-the-ukrainian-orthodox/',
              'https://uocofusa.org/files/publications/Calendar/Calendar2019web.pdf#page=198',
              'https://www.ukrainiansintheuk.info/ukr/03/uapts-u.htm'],
  'checked': '2026-12-16',
  'seat': 'London',
  'address': ['1a Newton Avenue', 'Acton, London W3 8AJ'],
  'phones': ['07957 236755'],
  'emails': ['protopresbyterbohdan.matwijczuk@uaocingb.org.uk'],
  'contact_sources': ['https://www.augb.co.uk/about-us-and-our-community/uaoc'],
  'contact_checked': '2026-12-16'},
 {'id': 'uoc-british-deanery',
  'parent': 'ukraine-uoc',
  'kind': 'diocese',
  'rank': 'Deanery',
  'name': 'British Deanery of the Western European Vicariate of the Ukrainian Orthodox '
          'Church',
  'local': 'Британське благочиння Західноєвропейського вікаріатства Української '
           'Православної Церкви',
  'country': 'GB',
  'sources': ['https://vzcz.church.ua/2026/11/26/jepiskop-boyarskij-veniamin-vidvidav-parafiji-britanskogo-blagochinnya-upc/',
              'https://vzcz.church.ua/2024/05/24/parafiya-upc-u-velikobritaniji-provela-koncert-i-blagodijnu-yarmarku/',
              'https://vzcz.church.ua/2023/01/05/u-velikobritaniji-pochali-diyati-gromadi-upc/'],
  'checked': '2026-12-16',
  'phones': ['+447377728661'],
  'contact_sources': ['https://orthodoxua-bristol.org/eparhii/',
                      'https://vzcz.church.ua/2023/01/05/u-velikobritaniji-pochali-diyati-gromadi-upc/',
                      'https://vzcz.church.ua/2024/05/24/parafiya-upc-u-velikobritaniji-provela-koncert-i-blagodijnu-yarmarku/'],
  'contact_checked': '2026-12-16'},
 dict(id="ep-austria", parent="constantinople",
      name="Holy Metropolis of Austria",
      local="Ἱερά Μητρόπολις Αὐστρίας",
      rank="Metropolis",
      seat="Vienna", country="AT", checked="2026-09-14",
      address=["Fleischmarkt 13", "1010 Wien"],
      founded=(
       "Ἵδρυσις ὑπό τοῦ Οἰκουμενικοῦ Πατριαρχείου τήν 17ην Φεβρουαρίου 1963"),
      site="https://www.metropolisaustria.at/",
      sources=["https://ec-patr.org/en/entities/holy-metropolis-of-austria/",
               "https://ec-patr.org/entities/iera-mitropoli-aystrias/"]),
 dict(id="ep-sweden", parent="constantinople",
      name="Metropolis of Sweden and All Scandinavia",
      local="Ἱερά Μητρόπολις Σουηδίας καί πάσης Σκανδιναυΐας",
      rank="Metropolis",
      seat="Stockholm", country="SE", checked="2026-09-14",
      address=["Birger Jarlsgatan 92", "114 20 Stockholm"],
      founded=(
       "Ἱδρύθη τῇ 12ῃ Αὐγούστου 1969, δι' ἐκδοθέντος Ἱδρυτικοῦ Πατριαρχικοῦ "
       "καί Συνοδικοῦ Τόμου"),
      sources=["https://ec-patr.org/en/entities/holy-metropolis-of-sweden-and-all-scandinavia/",
               "https://ec-patr.org/entities/iera-mitropoli-soyidias/"]),
 dict(id="ep-belgium", parent="constantinople",
      name="Metropolis of Belgium",
      local="Ἱερά Μητρόπολις Βελγίου",
      rank="Metropolis",
      seat="Brussels", country="BE", checked="2026-09-14",
      address=["Avenue Charbo 71", "1030 Brussels"],
      founded=(
       "Ἱδρύθη τῇ 12ῃ Αὐγούστου 1969, δι' ἐκδοθέντος Ἱδρυτικοῦ Πατριαρχικοῦ "
       "καί Συνοδικοῦ Τόμου"),
      site="https://orthodoxia.be/",
      sources=["https://ec-patr.org/en/entities/holy-metropolis-of-belgium/",
               "https://ec-patr.org/entities/iera-mitropoli-velgioy/"]),
 dict(id="ep-switzerland", parent="constantinople",
      name="Metropolis of Switzerland",
      local="Ἱερά Μητρόπολις Ἑλβετίας",
      rank="Metropolis",
      seat="Chambesy", country="CH", checked="2026-09-14",
      address=["Route de Lausanne 282", "CH-1292 Chambesy"],
      founded=(
       "Ἱδρύθη τήν 2αν Ὀκτωβρίου 1982, διά Πατριαρχικοῦ καί Συνοδικοῦ Τόμου, "
       "δι' ἀποσπάσεως ἐκ τῆς μέχρι τότε Ἱ. Μητροπόλεως Αὐστρίας"),
      site="https://dioceseorthodoxe.org/",
      sources=["https://ec-patr.org/en/entities/holy-metropolis-of-switzerland/",
               "https://ec-patr.org/entities/iera-mitropoli-elvetias/"]),
 dict(id="ep-italy", parent="constantinople",
      name="Sacred Orthodox Archdiocese of Italy and Malta",
      local="Sacra Arcidiocesi Ortodossa d'Italia e Malta",
      seat="Venice", country="IT", checked="2026-09-14",
      address=["Castello 3422", "Campo dei Greci", "30122 Venezia"],
      founded=(
       "Ἱδρύθη διά Πατριαρχικοῦ καί Συνοδικοῦ Τόμου τήν 5ην Νοεμβρίου 1991 "
       "δι' ἀποσπάσεως ἐκ τῆς μέχρι τότε Ἱερᾶς Μητροπόλεως Αὐστρίας καί "
       "Ἐξαρχίας Ἰταλίας καί Οὑγγαρίας"),
      site="https://ortodossia.it/",
      sources=["https://ec-patr.org/en/entities/holy-metropolis-of-italy/",
               "https://ec-patr.org/entities/iera-mitropoli-italias-melitis/"]),
 dict(id="ep-spain", parent="constantinople",
      name="Holy Metropolis of Spain and Portugal",
      local="Arzobispado Ortodoxo de Espana y Portugal",
      rank="Metropolis",
      seat="Madrid", country="ES", checked="2026-09-14",
      address=["Calle Nicaragua 12", "28016 Madrid"],
      founded=(
       "Ἱδρύθη τήν 20ήν Ἰανουαρίου 2003 δι' ἀποσπάσεως ἐκ τῆς μέχρι τότε "
       "Ἱερᾶς Μητροπόλεως Γαλλίας καί Ἐξαρχίας πάσης Ἰβηρίας"),
      sources=["https://ec-patr.org/en/entities/holy-metropolis-of-spain-and-portugal/",
               "https://ec-patr.org/entities/iera-mitropoli-ispanias/"]),
 dict(id="ep-hongkong", parent="constantinople",
      name="Orthodox Metropolitanate of Hong Kong and South East Asia",
      local="Ἱερά Μητρόπολις Χόνγκ Κόνγκ",
      rank="Metropolis",
      seat="Hong Kong", country="HK", checked="2026-09-14",
      address=["704 Universal Trade Center", "3 Arbuthnot Rd", "Hong Kong"],
      founded=(
       "Ἱδρύθη τό ἔτος 1996 δι' ἀποσπάσεως ἐκ τῆς μέχρι τότε Μητροπόλεως "
       "Νέας Ζηλανδίας καί ἀνεγνωρίσθη τό αὐτό ἔτος ὑπό τῆς Κυβερνήσεως τοῦ "
       "Χόνγκ Κόνγκ"),
      sources=["https://ec-patr.org/en/entities/holy-metropolis-of-hong-kong/",
               "https://ec-patr.org/entities/iera-mitropoli-xongk-kongk/"]),
 dict(id="ep-korea", parent="constantinople",
      name="Holy Metropolis of Korea",
      local="Ἱερά Μητρόπολις Κορέας",
      rank="Metropolis",
      seat="Seoul", country="KR", checked="2026-09-14",
      address=["424-1 Ahyeon-dong", "Mapo-gu, Seoul"],
      founded=(
       "Ἱδρύθη διά Πράξεως τῆς Ἁγίας καί Ἱερᾶς Συνόδου τοῦ Οἰκουμενικοῦ "
       "Πατριαρχείου τῇ 20ῇ Ἀπριλίου 2004, ἐντός τῶν ὁρίων τῆς μέχρι τότε "
       "«Ἐξαρχίας τοῦ Οἰκουμενικοῦ Πατριαρχείου ἐν Κορέᾳ», ἥτις ὑπήγετο εἰς "
       "τήν Ἱεράν Μητρόπολιν Νέας Ζηλανδίας"),
      sources=["https://ec-patr.org/en/entities/holy-metropolis-of-korea/",
               "https://ec-patr.org/entities/iera-mitropoli-koreas/"]),
 # The Holy Mountain. The Patriarchate names it among its own under
 # Patriarchal and Stavropegic Monasteries and calls it a Holy Patriarchal
 # Exarchy. It publishes no postal address for it.
 dict(id="athos", parent="constantinople",
      name="Monastic Community of the Holy Mountain",
      local="Άγιον Όρος",
      country="GR", checked="2026-09-14",
      sources=["https://ec-patr.org/en/entities/monastic-community-of-the-holy-mountain/",
               "https://ec-patr.org/en/eparchies-of-the-throne/patriarchal-and-stavropegic-monasteries/",
               "https://ec-patr.org/entities/monastiki-politeia-agioy-oroys/"]),

 dict(id="ep-singapore", parent="constantinople",
      name="Orthodox Metropolitanate of Singapore and South Asia",
      local="Ἱερά Μητρόπολις Σιγκαπούρης",
      rank="Metropolis",
      seat="Singapore", country="SG", checked="2026-09-14",
      address=["16 Raffles Quay, #41-07", "Hong Leong Building", "Singapore"],
      founded=(
       "Ἱδρύθη διά Πράξεως τῆς Ἱερᾶς Συνόδου τοῦ Οἰκουμενικοῦ Πατριαρχείου, "
       "κατά τήν συνεδρίαν τῆς 9ης Ἰανουαρίου 2008, ἐξ ἀποσπάσεως ἐκ τῆς "
       "Ἱερᾶς Μητροπόλεως Χόνγκ Κόνγκ"),
      site="https://omsgsa.org/",
      sources=["https://ec-patr.org/en/entities/holy-metropolis-of-singapore/",
               "https://ec-patr.org/entities/iera-mitropoli-sigkapoyris/"]),

 # The Romanian Patriarchate's own eparchies, from its own list of them. Its
 # metropolitan sees, which is what that list gives; the suffragan bishoprics
 # under each are a further pass.
 dict(id="ro-bucharest", parent="romania", name="Archdiocese of Bucharest",
      local=u"Arhiepiscopia Bucure\u015ftilor", rank="Archdiocese",
      seat="Bucharest", country="RO", checked="2026-09-14",
      address=["Intrarea Miron Cristea 9", "RO-040162 Bucharest 4"],
      site="https://arhiepiscopiabucurestilor.ro/",
      sources=[RO_DIOC, RO_DIOC_RO, "https://arhiepiscopiabucurestilor.ro/"]),
 dict(id="ro-iasi", parent="romania", name="Archdiocese of Jassy",
      local=u"Arhiepiscopia Ia\u015filor", rank="Archdiocese",
      seat="Jassy", country="RO", checked="2026-09-14",
      address=["Stefan cel Mare si Sfant 16", "RO-700064 Jassy, Jassy County"],
      site="https://mmb.ro/",
      sources=[RO_DIOC, RO_DIOC_RO, "https://mmb.ro/"]),
 dict(id="ro-sibiu", parent="romania", name="Archdiocese of Sibiu",
      local=u"Arhiepiscopia Sibiului", rank="Archdiocese",
      seat="Sibiu", country="RO", checked="2026-09-14",
      address=["Strada Mitropoliei 24", "RO-550179 Sibiu, Sibiu County"],
      site="https://mitropolia-ardealului.ro/",
      sources=[RO_DIOC, RO_DIOC_RO, "https://mitropolia-ardealului.ro/"]),
 dict(id="ro-cluj", parent="romania", name="Archdiocese of Vad, Feleac and Cluj",
      local=u"Arhiepiscopia Vadului, Feleacului \u015fi Clujului",
      rank="Archdiocese",
      seat="Cluj-Napoca", country="RO", checked="2026-09-14",
      address=["Piata Avram Iancu 18", "RO-400117 Cluj-Napoca, Cluj"],
      site="https://mitropolia-clujului.ro/",
      sources=[RO_DIOC, RO_DIOC_RO, "https://mitropolia-clujului.ro/"]),
 dict(id="ro-craiova", parent="romania", name="Archdiocese of Craiova",
      local=u"Arhiepiscopia Craiovei", rank="Archdiocese",
      seat="Craiova", country="RO", checked="2026-09-14",
      address=["Strada Mitropolitul Firmilian 3", "RO-200381 Craiova, Dolj"],
      site="https://mitropoliaolteniei.ro/",
      sources=[RO_DIOC, RO_DIOC_RO, "https://mitropoliaolteniei.ro/"]),
 dict(id="ro-timisoara", parent="romania", name="Archdiocese of Timisoara",
      local=u"Arhiepiscopia Timi\u015foarei", rank="Archdiocese",
      seat="Timisoara", country="RO", checked="2026-09-14",
      address=["Strada C.D. Loga 7", "RO-300021 Timisoara, Timis"],
      site="https://mitropolia-banatului.ro/",
      sources=[RO_DIOC, RO_DIOC_RO, "https://mitropolia-banatului.ro/"]),
 dict(id="ro-tomis", parent="romania", name="Archdiocese of Tomis",
      local=u"Arhiepiscopia Tomisului", rank="Archdiocese",
      seat="Constanta", country="RO", checked="2026-09-14",
      address=["Strada Arhiepiscopiei 23", "RO-900732 Constanta"],
      site="https://arhiepiscopiatomisului.ro/",
      sources=[RO_DIOC, RO_DIOC_RO, "https://arhiepiscopiatomisului.ro/"]),
 dict(id="ro-chisinau", parent="romania", name="Archdiocese of Chisinau",
      local=u"Arhiepiscopia Chi\u015fin\u0103ului", rank="Archdiocese",
      seat="Chisinau", country="MD", checked="2026-09-14",
      address=["Strada 31 August 161", "MD-2004 Chisinau"],
      site="https://mitropoliabasarabiei.md/",
      sources=[RO_DIOC, RO_DIOC_RO, "https://mitropoliabasarabiei.md/"]),
 dict(id="ro-western-europe", parent="romania",
      name="Romanian Orthodox Archdiocese of Western Europe",
      local=u"Arhiepiscopia Ortodox\u0103 Rom\u00e2n\u0103 a Europei Occidentale",
      rank="Archdiocese",
      seat="Limours", country="FR", checked="2026-09-14",
      address=["1 Boulevard du General Leclerc", "91470 Limours"],
      site="https://www.mitropolia.eu/",
      sources=[RO_DIOC, RO_DIOC_RO, "https://www.mitropolia.eu/"]),
 # The Patriarchate's Romanian list of eparchies names the Archdiocese of
 # Germany, Austria and Luxembourg where its English list names the Metropolis
 # over it, so this row's own name in its own language is taken from its list
 # of metropolises and from the Metropolis's own site, which print the same.
 dict(id="ro-germany", parent="romania",
      name="Romanian Orthodox Metropolis of Germany, Central and Northern Europe",
      local=u"Mitropolia Ortodox\u0103 Rom\u00e2n\u0103 a Germaniei, "
            u"Europei Centrale \u015fi de Nord",
      rank="Metropolis",
      seat="Nuremberg", country="DE", checked="2026-09-14",
      address=["Fuertherstrasse 166-168", "D-90429 Nuernberg"],
      site="https://mitropolia-ro.de/",
      sources=[RO_DIOC, RO_MITR_RO, "https://mitropolia-ro.de/"]),
]

# The countries a row can name, written out so the page has a word to show
# and a key to filter on. English here; the page carries the rest.
COUNTRIES = {
    "AQ": "Antarctica",
    "GU": "Guam",
    "MP": "Northern Mariana Islands",
    "PF": "French Polynesia",
    "AM": "Armenia", "AZ": "Azerbaijan", "BY": "Belarus", "ID": "Indonesia", "KG": "Kyrgyzstan", "KH": "Cambodia", "KZ": "Kazakhstan", "LA": "Laos", "LI": "Liechtenstein", "LT": "Lithuania", "LU": "Luxembourg", "LV": "Latvia", "MN": "Mongolia", "MT": "Malta", "NL": "Netherlands", "NZ": "New Zealand", "PH": "Philippines", "QA": "Qatar", "TH": "Thailand", "TJ": "Tajikistan", "TM": "Turkmenistan", "UZ": "Uzbekistan", "VN": "Vietnam",
    "BA": "Bosnia and Herzegovina", "HR": "Croatia", "ME": "Montenegro",
    "AD": "Andorra", "AL": "Albania", "AT": "Austria", "MD": "Moldova", "BE": "Belgium", "BG": "Bulgaria",
    "BA": "Bosnia and Herzegovina", "CZ": "Czechia", "HR": "Croatia",
    "ME": "Montenegro",
    "CA": "Canada", "CH": "Switzerland", "CY": "Cyprus", "DE": "Germany", "DK": "Denmark",
    "EE": "Estonia", "ES": "Spain", "FO": "Faroe Islands", "FR": "France", "GB": "United Kingdom", "GL": "Greenland",
    "GI": "Gibraltar", "HK": "Hong Kong", "IS": "Iceland", "IT": "Italy", "KR": "South Korea", "MC": "Monaco", "MX": "Mexico", "NO": "Norway", "PT": "Portugal",
    "MY": "Malaysia", "SE": "Sweden", "SG": "Singapore", "SI": "Slovenia",
    "EG": "Egypt", "FI": "Finland", "GE": "Georgia", "GR": "Greece",
    "IL": "Israel", "JP": "Japan", "MK": "North Macedonia", "PL": "Poland",
    "RO": "Romania", "RS": "Serbia", "RU": "Russia", "SK": "Slovakia",
    "SJ": "Svalbard and Jan Mayen", "SM": "San Marino", "SY": "Syria", "TR": "Turkey", "UA": "Ukraine", "US": "United States",
    "AU": "Australia", "CN": "China", "HU": "Hungary", "IE": "Ireland",
    "AE": "United Arab Emirates", "AG": "Antigua and Barbuda", "AR": "Argentina", "AX": "Åland Islands", "BH": "Bahrain", "BO": "Bolivia", "BR": "Brazil", "BS": "Bahamas", "CL": "Chile", "CO": "Colombia", "CR": "Costa Rica", "CU": "Cuba",
    "DM": "Dominica", "DO": "Dominican Republic", "EC": "Ecuador", "GD": "Grenada", "GP": "Guadeloupe", "GT": "Guatemala", "HN": "Honduras", "HT": "Haiti", "IQ": "Iraq", "IR": "Iran",
    "JM": "Jamaica", "JO": "Jordan", "KW": "Kuwait", "LB": "Lebanon", "MQ": "Martinique", "NI": "Nicaragua", "OM": "Oman", "PA": "Panama", "PE": "Peru", "PR": "Puerto Rico", "PS": "Palestine", "PY": "Paraguay", "SV": "El Salvador", "TT": "Trinidad and Tobago", "UY": "Uruguay", "VE": "Venezuela",
    "BI": "Burundi", "BJ": "Benin", "BW": "Botswana", "CD": "Congo-Kinshasa",
    "CG": "Congo-Brazzaville", "CM": "Cameroon", "ET": "Ethiopia",
    "GH": "Ghana", "GN": "Guinea", "KE": "Kenya", "LY": "Libya",
    "MG": "Madagascar", "MW": "Malawi", "NG": "Nigeria", "RW": "Rwanda",
    "SD": "Sudan", "SS": "South Sudan", "TN": "Tunisia", "TZ": "Tanzania",
    "UG": "Uganda", "ZA": "South Africa", "ZM": "Zambia", "ZW": "Zimbabwe",
}


def sources_of(r):
    """One to three URLs, however the row wrote them.

    A row used to carry one source, which made a dead link a dead end: a
    reader who could not reach the one address the site gave him had nowhere
    else to go. Three is the cap, because a list of citations a reader will
    not follow is not provenance, it is decoration."""
    v = r.get("sources") or r.get("source") or []
    if isinstance(v, str):
        v = [v]
    v = [u for u in v if str(u).startswith("http")]
    if len(v) > 3:
        raise SystemExit("%s cites %d sources; three is the cap"
                         % (r.get("id"), len(v)))
    return v


def build(branch_payloads=None):
    # The Churches read after the spine live in directory_rows/_churches.py,
    # and their dioceses in a file named for each, the same as every other
    # Church. A row that carries its own reading date keeps it: rows read
    # today were publishing the spine's date because one global stamped them
    # all.
    mod = directory_rows._mod("_churches")
    more = list(getattr(mod, "ROWS", [])) if mod else []
    moldova_structure = directory_moldova.structural_rows()
    more.extend(row for row in moldova_structure
                if row.get("kind") == "autonomous")
    rows = []
    for c in sorted(CHURCHES + more, key=lambda r: r["order"]):
        r = {k: v for k, v in c.items() if v not in (None, "", [])}
        r.setdefault("checked", READ)
        rows.append(r)
    order = dict((r["id"], r["order"]) for r in rows)
    every = (DIOCESES + directory_rows.all_rows() +
             list(directory_brazil.build_all()[1]) +
             [row for row in moldova_structure
              if row.get("kind") != "autonomous"] +
             list(directory_moldova.EXTERNAL_ROWS))
    for c in more:
        if c["id"] not in directory_rows.CHURCHES:
            every = every + directory_rows.rows(c["id"])
    every = [
        dict(c, parent=directory_moldova.PARENT_CHANGES[c["id"]])
        if c["id"] in directory_moldova.PARENT_CHANGES else c
        for c in every
    ]
    # A diocese hangs off a Church, and some hang off a body that is itself
    # under a Church: the Church of Russia names among its own the Patriarchal
    # Exarchate of Africa, and the eparchies in Africa are the Exarchate's
    # rather than Moscow's directly. `parent` is always the body immediately
    # above, so the register can say which of the two a see belongs to, and
    # the Church it finally answers to is walked up to here.
    kin = dict((c["id"], c["parent"]) for c in every)
    def church_of(i):
        seen = set()
        while i in kin:
            if i in seen:
                raise SystemExit("%s sits inside itself" % i)
            seen.add(i)
            i = kin[i]
        return i
    for c in sorted(every, key=lambda r: (order.get(church_of(r["id"]), 99),
                                          r["name"])):
        r = {k: v for k, v in c.items() if v not in (None, "", [])}
        r.setdefault("kind", "diocese")
        r.setdefault("checked", READ)
        if r["parent"] not in order and r["parent"] not in kin:
            raise SystemExit("%s hangs off nobody: %s"
                             % (r["id"], r["parent"]))
        if church_of(r["id"]) not in order:
            raise SystemExit("%s hangs off no Church: %s"
                             % (r["id"], church_of(r["id"])))
        if r.get("admin") and r["admin"] not in order:
            raise SystemExit("%s is administered by no Church: %s"
                             % (r["id"], r["admin"]))
        rows.append(r)
    offices = json.loads(OFFICE_CONTACTS.read_text(encoding="utf-8"))
    unmatched = set(offices)
    seen_ids = set()
    for r in rows:
        office = offices.get(r["id"])
        if office:
            if r["kind"] not in {"church", "autonomous", "diocese"}:
                raise SystemExit("%s is not a church office" % r["id"])
            unmatched.remove(r["id"])
            r.update({k: v for k, v in office.items() if k != "address_source"})
        if r["id"] in seen_ids:
            raise SystemExit("duplicate id: " + r["id"])
        seen_ids.add(r["id"])
        if r["country"] not in COUNTRIES:
            raise SystemExit("no country name for " + r["country"])
        r["sources"] = sources_of(r)
        if office and "address_source" in office:
            address_source = office["address_source"]
            if address_source not in r["sources"] and len(r["sources"]) < 3:
                r["sources"].append(address_source)
            elif address_source not in r["sources"] + r.get("contact_sources", []):
                raise SystemExit("%s: cannot cite its office address" % r["id"])
        r.pop("source", None)
        if not r["sources"]:
            raise SystemExit("%s: cites nothing" % r["id"])
        # A seat is not required. A see this site can name and point at is
        # worth a row even where nobody publishes where it sits, and a row
        # that says a body exists and where to read about it is the whole
        # minimum. Name, country and a citation are that minimum.
        for f in ("name", "country"):
            if not r.get(f):
                raise SystemExit("%s: missing %s" % (r["id"], f))
        # An address is the lines it is printed on, not a sentence. The page
        # sets them one under another, the way an envelope wants them.
        if r.get("address") and not isinstance(r["address"], list):
            raise SystemExit("%s: address is not a list of lines" % r["id"])
        # What a body says about its own beginning, in its own words - a
        # year, or a phrase like "1219, restored 1992". It is written only
        # where the body or its Church publishes it, and it is never reduced
        # to a bare number the source did not print.
        # One string, or a list of them where a body gives more than one
        # date. Two dates are almost never two answers to one question: the
        # Cherkasy eparchy was founded in 1898, went under in the repressions
        # of the thirties, and was re-established in 1992 after a seventy-year
        # interruption, and its own history page says all of that. Printing
        # one of the two would have been a choice; printing neither, which is
        # what was done first, threw away the part that matters.
        if r.get("founded"):
            f = r["founded"]
            if isinstance(f, str):
                f = [f]
            if not isinstance(f, list) or not all(isinstance(x, str)
                                                  for x in f):
                raise SystemExit("%s: founded is not what the source printed"
                                 % r["id"])
            r["founded"] = f
        # Who administers a see that belongs to somebody else. The thirty-six
        # metropolises of the New Lands are the Ecumenical Throne's and are
        # administered by the Church of Greece, which both Churches publish
        # in as many words, and a reader looking at the Church of Greece saw
        # forty-six sees with no sign that it administers eighty-two. The row
        # stays where it belongs and is shown under the other as well, saying
        # on its face whose it is. It is never written without a `standing`
        # naming the act and who did it.
        if r.get("admin") and not r.get("standing"):
            raise SystemExit("%s: administered by %s on nobody's authority"
                             % (r["id"], r["admin"]))
        # What the body is called, in the word its own Church uses for it.
        # Not a classification of ours: the Statute of the Church of Russia
        # says self-governing part of that Church, the Ecumenical Patriarchate
        # says autonomous, Moscow says exarchate and metropolitan district,
        # and those four are different things that the page was showing as
        # two. A see is a metropolis or an eparchy or an archdiocese or a
        # bishopric because its Church says so, and where its Church says
        # nothing the field is absent rather than guessed.
        if r.get("rank") and not isinstance(r["rank"], str):
            raise SystemExit("%s: rank is not a word" % r["id"])
        # The languages a body says it worships in. Taken only where it says
        # so; a body that publishes none simply has none here, and nothing is
        # inferred from where it sits or what it is called.
        if r.get("languages") is not None:
            if not isinstance(r["languages"], list) or \
                    not all(isinstance(x, str) for x in r["languages"]):
                raise SystemExit("%s: languages is not a list of names"
                                 % r["id"])
        # Every row answers with a link. Where the body's own site did not
        # answer, the row gives the list it was read from - which is the next
        # level up and says where the entry came from. Which of the two it is
        # is remembered here and said on the page: two hundred and forty rows
        # were being given their Patriarchate's address under the plain word
        # Website, which tells a reader the body has a site of its own when
        # what it has is a page on somebody else's.
        r["mine"] = bool(r.get("site"))
        r.setdefault("site", r["sources"][0])

    # A row cites the body itself or the Church it belongs to, and nobody
    # else. Reading the Church of Serbia's address off another Church's
    # directory is how the entry was got, and printing that other Church on
    # the row makes it look like an authority over this one. So the page
    # shows the source only when it belongs to the row, and rows that would
    # cite a stranger are listed here to be read again from their own.
    where = dict((x["id"], x.get("site", "")) for x in rows)

    # Whose a domain is, and only whose it really is. A body that borrowed its
    # link cannot lend it on: the Transbaikal Metropolia has no site and falls
    # back to the register, and its eparchy at Chita fell back to the same
    # page - so the nearest ancestor sharing that domain was the Metropolia,
    # and the page credited it with patriarchia.ru, which belongs to the Church
    # of Russia. Only a body that declared a site of its own is a candidate.
    doors = dict((x["id"], x.get("site", "")) for x in rows
                 if x.get("mine") and not x.get("site_of"))

    # A Church and its own archive are the same Church. Comparing whole
    # hostnames made arhiva.spc.rs a stranger to spc.rs, and the Serbian
    # Patriarchate's own contact page was refused as a citation for the
    # Serbian Patriarchate. What matters is the registrable domain, which is
    # the last two labels except under a second level like org.uk or com.mk,
    # where it is the last three.
    SECOND = {"co", "com", "org", "net", "gov", "edu", "ac", "or", "ne"}

    def dom(u):
        host = re.sub(r"^https?://", "", u or "").split("/")[0].lower()
        bits = [b for b in host.split(".") if b]
        if len(bits) > 2 and bits[-2] in SECOND:
            return ".".join(bits[-3:])
        return ".".join(bits[-2:])

    up = dict((x["id"], x.get("parent") or x.get("within")) for x in rows)
    for r in rows:
        # The body itself, the Church it belongs to, and the Church that one
        # belongs to. The chain matters because a Church can sit inside a
        # Church: the Russian Orthodox Church Outside of Russia is
        # self-governing and its dioceses are its own, but the register that
        # publishes them is Moscow's, and Moscow is not a stranger to them.
        # Beyond a grandparent it would be, so the walk stops there.
        own = {dom(r.get("site"))}
        seen, p = set(), r.get("parent") or r.get("within")
        while p and p not in seen:
            seen.add(p)
            own.add(dom(where.get(p)))
            p = up.get(p)
        address_source = offices.get(r["id"], {}).get("address_source")
        r["cite"] = [u for u in r["sources"] if dom(u) in own or u == address_source]

        # Whose door the link is. A row that never had a site of its own,
        # and a row whose site is word for word the site of the Church above
        # it, are both answered by that Church, and the page names it rather
        # than printing the link bare. A row may say whose it is itself,
        # which is the only way to get it right where a Church answers on
        # more than one domain: the two churches in China are published by
        # Moscow at mospat.ru, and the Church of Russia's own site is
        # patriarchia.ru, so nothing here could have matched them up.
        here = (r.get("site") or "").rstrip("/")
        p = r.get("parent") or r.get("within")
        seen = set()
        while p and not r.get("site_of") and p not in seen:
            seen.add(p)
            there = (doors.get(p) or "").rstrip("/")
            if there and (not r["mine"] and dom(there) == dom(here)
                          or here == there):
                r["site_of"] = p
                break
            p = up.get(p)
        if r.get("site_of") and r["site_of"] not in order and \
                r["site_of"] not in seen_ids:
            raise SystemExit("%s: site_of names nobody: %s"
                             % (r["id"], r["site_of"]))
        r.pop("mine", None)
    if unmatched:
        raise SystemExit("contacts for unknown church offices: " + ", ".join(sorted(unmatched)))
    branch_payloads = branch_payloads or directory_branches.build()
    ranks = {r["rank"] for r in rows if r.get("rank")}
    for payload in branch_payloads.values():
        ranks.update(r["rank"] for r in payload.get("rows", [])
                     if r.get("rank"))
    return {"v": 1, "read": READ, "countries": COUNTRIES,
            "ranks": sorted(ranks),
            "branches": directory_branches.manifest(branch_payloads),
            "rows": rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    branch_payloads = directory_branches.build()
    d = build(branch_payloads)
    text = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
    if a.write:
        OUT.write_text(text, encoding="utf-8")
        directory_branches.write(branch_payloads)
        print("wrote %s  (%d rows, %d countries, %d KB)"
              % (OUT.relative_to(ROOT), len(d["rows"]), len(d["countries"]),
                 len(text.encode("utf-8")) // 1024 or 1))
        return 0
    have = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if have != text:
        print("data/directory.v1.json is out of date", file=sys.stderr)
        return 1
    branch_errors = directory_branches.problems(branch_payloads)
    if branch_errors:
        for error in branch_errors:
            print(error, file=sys.stderr)
        return 1
    print("%d rows, %d countries, all sourced and dated"
          % (len(d["rows"]), len(d["countries"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
