# -*- coding: utf-8 -*-
"""The eparchies of the Church of Serbia.

Read on 14 September 2026 from the Patriarchate's own list of its eparchies,
which is published at spc.rs and answers here only from the Church's own
archive host over plain http:

    http://arhiva.spc.rs/sr/linkovi/linkovi_eparhija.html

That archived list holds 39 sees - one archbishopric, four metropolitanates
and thirty-four eparchies - each with the address of its own site where it
keeps one. The Holy Assembly divided two of those eparchies into four in May
2024, making forty-one current sees. Three are already published from North
America (Eastern America, Western America, New Gracanica and Midwestern
America), so 38 rows are written here.

WHY THE ARCHIVE HOST. spc.rs refuses the request from this network: the
connection is opened and then closed with nothing sent, over http and https
alike, and its certificate arrives without its issuer besides. arhiva.spc.rs
is the same Church's own host, it answers over plain http, and the page it
serves at the address above carries the same 39 sees in the same order as the
Patriarchate's live page. Every row cites it. Nothing here was read off
another Church's directory.

THE SEES' OWN SITES. Each was requested at the address the Patriarchate
prints for it. Twenty-six answered and carry their own link; a further two
answer at an address the Patriarchate does not print - Branicevo at
sabornost.org, which the Patriarchate's list gives no link for at all, and
Zagreb and Ljubljana at its bare domain, where the www form returns 404.
Seven did not answer here and carry no link: Belgrade and Karlovci, Backa,
Srem, Sabac, Osijek-Polje and Baranja, Banja Luka, Timisoara. They are to be
tried again, not written off. The London see, which the Patriarchate's list
gives no link for at all, was found at eparhija.uk and is described below.

Two of the addresses the Patriarchate prints must not be followed and the row
does not publish them. eparhija-slavonska.com now redirects to a German
physiotherapy practice, and spc.org.uk - which is not on the Patriarchate's
list but is the obvious address to try for Britain - answers with a page of
casino advertising. Both domains have been lost.

ADDRESSES are the lines each see prints on its own contact page, in the words
it prints them in, set out as an envelope wants them and translated nowhere.
The country line is dropped, because the page writes it in the reader's
language. Twenty-two of the thirty-eight publish one; the other sixteen rows
carry a name, a country and a citation, which is a whole row.

NAMES. The Patriarchate publishes this list in Serbian only, so `local` is its
own wording and `name` is the English a reader of this site is given. `seat`
is written only where an address was read for it.

Raska and Prizren is filed under Serbia because that is where its own Church
lists it. A country code is a claim about a border and this site does not
make one.

THE COUNT WAS TAKEN AGAIN ON 14 NOVEMBER 2026. The Patriarchate's archived
list still names the two undivided eparchies and therefore still names
thirty-nine sees. The Holy Assembly's own communique of May 2024 names the
four bodies formed from those two, with their seats. Replacing two with four
makes forty-one; less the three published from North America is the
thirty-eight rows here.

THE LONDON SEE was read again from its own site that day and is now the
Eparchy of Britain and Ireland. The Holy Assembly of Bishops divided the
Eparchy of Britain and Scandinavia in May 2024 into that see at London and the
Eparchy of Scandinavia at Stockholm, and the London eparchy publishes itself
under the new name at eparhija.uk, with its own parishes, its own address and
its own correspondence. A body's own door is the best evidence there is about
what it is called, so the row carries what it says and keeps its id.

THE TWO NEW SEES are read from the Holy Assembly's own communique in Serbian
and English. It names the Eparchy of Scandinavia at Stockholm and the Eparchy
of Switzerland at Zurich. Neither publishes an eparchial address or a site
that could be confirmed here, so each carries the official act as its door.

THE AUSTRIAN ROW keeps its stable id and its Vienna address, but now carries
the name the Holy Assembly gave the body in 2024. crkva.at still carries the
old combined title across its masthead while its recent pages write of the
Eparchy of Austria. The Assembly's act settles the body's name; the contact
page still supplies the address.

RANK, ADDED 14 SEPTEMBER 2026. The Patriarchate's list puts a word in front of
every see and uses three of them - archbishopric for Belgrade and Karlovci,
metropolitanate for four, eparchy for the rest - and each row now carries the
English of the word standing in front of its own name on that list. Nothing is
inferred: where the list says eparchy the row says Eparchy.

THE SEVEN DOORS THAT DID NOT ANSWER WERE TRIED AGAIN THAT DAY AND STILL DO NOT.
Belgrade and Karlovci at arhiepiskopija.rs, Backa, Srem, Sabac, Osijek-Polje
and Baranja, and the Banja Luka diocesan office resolve to nothing or answer a
503 from here; Timisoara the Patriarchate gives no link for at all. Each keeps
its one citation, which is honest: there is no second page of this Church that
names it and can be read from here, and a second citation stretched to fit
would be worth less than the one.

TWO SEES ANSWER DIFFERENTLY NOW THAN THEY DID. Valjevo, which did not answer
at all, answers at its own domain and prints its own name across the page, so
its row is confirmed as it stands. Sumadija answers a 403 - a refusal, not a
silence - which is what spc.rs itself does to this network, and its link is
the one the Patriarchate prints for it, so the row keeps it: a door shut to
one machine is not a door shut."""

READ = "2026-09-14"

SPC = "http://arhiva.spc.rs/sr/linkovi/linkovi_eparhija.html"
ASSEMBLY_2024 = ("https://spc.rs/sr/news/3/"
                 "11107.saopstenje-za-javnost-svetog-arhijerejskog-"
                 "sabora-srpske-pravoslavne-crkve.html")
ASSEMBLY_2024_EN = ("https://spc.rs/en/news/news-release/"
                    "12586.communique-of-the-holy-assembly-of-bishops-of-"
                    "the-serbian-orthodox-church.html")

ROWS = [

 dict(id="sr-belgrade-karlovci", parent="serbia",
      name="Archbishopric of Belgrade and Karlovci",
      rank="Archbishopric",
      local=u"Архиепископија београдско-карловачка",
      seat="Belgrade", country="RS",
      sources=[SPC]),

 dict(id="sr-australia-new-zealand", parent="serbia",
      phones=["(02) 9601 1215", "(02) 9517 9700"],
      emails=["secretary@soc.org.au"],
      contact_checked="2026-12-13",
      contact_sources=["https://soc.org.au/contact-us/"],
      name="Metropolitanate of Australia and New Zealand",
      rank="Metropolitanate",
      local=u"Митрополија аустралијско-новозеландска",
      seat="Cabramatta, New South Wales", country="AU",
      address=["3A Nance Avenue, Cabramatta, NSW 2166"],
      site="https://soc.org.au/",
      sources=["https://soc.org.au/contact-us/", SPC]),

 dict(id="sr-dabar-bosna", parent="serbia",
      name="Metropolitanate of Dabar-Bosna",
      rank="Metropolitanate",
      local=u"Митрополија дабробосанска",
      seat="Sarajevo", country="BA",
      address=[u"Зелених беретки 3", u"71000 Сарајево"],
      site="https://www.mitropolijadabrobosanska.org/",
      founded=u"Дабарску епархију – са седиштем у манастиру Бањи код Прибоја на Лиму – основао је Св. Сава 1220. године.",
      sources=["https://www.mitropolijadabrobosanska.org/mitropolija.html",
               "https://www.mitropolijadabrobosanska.org/kontakt.html", SPC]),

 dict(id="sr-zagreb-ljubljana", parent="serbia",
      name="Metropolitanate of Zagreb and Ljubljana",
      rank="Metropolitanate",
      local=u"Митрополија загребачко-љубљанска",
      seat="Zagreb", country="HR",
      address=[u"Илица 7/II", u"10000 Загреб"],
      site="https://mitropolija-zagrebacka.org/",
      founded=u"Ово јединство остало је до 1931. године, када је основана Епархија загребачка са сједиштем у Загребу.",
      sources=["https://mitropolija-zagrebacka.org/istorijat-mitropolije-zagrebacko-ljubljanske/",
               "https://mitropolija-zagrebacka.org/kontakti/", SPC]),

 dict(id="sr-montenegro-littoral", parent="serbia",
      name="Metropolitanate of Montenegro and the Littoral",
      rank="Metropolitanate",
      local=u"Митрополија црногорско-приморска",
      seat="Cetinje", country="ME",
      address=[u"Дворски трг бр. 6", u"81250 Цетиње"],
      site="https://mitropolija.com/",
      sources=["https://mitropolija.com/kontakt/", SPC]),

 dict(id="sr-austria-switzerland", parent="serbia",
      name="Eparchy of Austria",
      rank="Eparchy",
      local=u"Епархија аустријска",
      seat="Vienna", country="AT",
      address=["Veithgasse 3, 1030 Wien"],
      site="http://www.crkva.at/",
      sources=[ASSEMBLY_2024, "http://www.crkva.at/de/kontakt-sr/"],
      checked="2026-11-14"),

 dict(id="sr-switzerland", parent="serbia",
      name="Eparchy of Switzerland",
      rank="Eparchy",
      local=u"Епархија швајцарска",
      seat="Zurich", country="CH",
      sources=[ASSEMBLY_2024, ASSEMBLY_2024_EN],
      checked="2026-11-14"),

 dict(id="sr-banat", parent="serbia",
      name="Eparchy of Banat",
      rank="Eparchy",
      local=u"Епархија банатска",
      country="RS",
      site="https://www.eparhijabanatska.rs/",
      founded=u"Такво стање је трајало све до 1931. године када је дана 29. децембра, на основу новодонесеног Устава Српске православне цркве, Свети архијерејски синод Наредбом 4507., део темишварске и део вршачке епархије у Југословенском делу Баната (осим Панчева које је тада било прикључено београдско-карловачкој архиепископији) спојио у једну новоосновану епархију банатску чије ће седиште бити у Вршцу.",
      sources=["https://www.eparhijabanatska.rs/istorija/",
               "https://www.eparhijabanatska.rs/", SPC]),

 dict(id="sr-banja-luka", parent="serbia",
      name="Eparchy of Banja Luka",
      rank="Eparchy",
      local=u"Епархија бањалучка",
      country="BA",
      sources=[SPC]),

 dict(id="sr-backa", parent="serbia",
      name="Eparchy of Backa",
      rank="Eparchy",
      local=u"Епархија бачка",
      country="RS",
      sources=[SPC]),

 dict(id="sr-bihac-petrovac", parent="serbia",
      name="Eparchy of Bihac and Petrovac",
      rank="Eparchy",
      local=u"Епархија бихаћко-петровачка",
      seat="Bosanski Petrovac", country="BA",
      address=[u"ул. Марка Јокића бр. 51.", u"Бос. Петровац, 77250, Ф БиХ"],
      site="https://www.eparhijabihackopetrovacka.org/",
      sources=["https://www.eparhijabihackopetrovacka.org/kontakt/", SPC]),

 dict(id="sr-branicevo", parent="serbia",
      name="Eparchy of Branicevo",
      rank="Eparchy",
      local=u"Епархија браничевска",
      seat=u"Pozarevac", country="RS",
      address=[u"ул. Страхињића Бана ББ", u"12000 Пожаревац"],
      site="https://www.sabornost.org/global/",
      sources=["https://www.sabornost.org/global/kontakt", SPC]),

 # Read from the body's own site on 14 September 2026, under the name it
 # publishes for itself since the Assembly divided the see in May 2024. The
 # Patriarchate's list still prints the older name and is cited beside it.
 dict(id="sr-britain-scandinavia", parent="serbia",
      name="Eparchy of Britain and Ireland",
      rank="Eparchy",
      local=u"Епархија британско-ирска",
      seat="London", country="GB",
      address=["89 Lancaster Rd", "London W11 1QQ"],
      site="https://eparhija.uk/",
      sources=["https://eparhija.uk/kontakt/", "https://eparhija.uk/", SPC],
      checked="2026-09-14"),

 dict(id="sr-scandinavia", parent="serbia",
      name="Eparchy of Scandinavia",
      rank="Eparchy",
      local=u"Епархија скандинавска",
      seat="Stockholm", country="SE",
      sources=[ASSEMBLY_2024, ASSEMBLY_2024_EN],
      checked="2026-11-14"),

 dict(id="sr-buda", parent="serbia",
      name="Eparchy of Buda",
      rank="Eparchy",
      local=u"Епархија будимска",
      seat="Szentendre", country="HU",
      address=[u"Pátriárka u. 5.", u"2000 Szentendre, Pf. 22"],
      site="https://www.serbdiocese.hu/",
      sources=["https://www.serbdiocese.hu/kontakt/", SPC]),

 dict(id="sr-budimlja-niksic", parent="serbia",
      name="Eparchy of Budimlja and Niksic",
      rank="Eparchy",
      local=u"Епархија будимљанско-никшићка",
      seat="Berane", country="ME",
      address=[u"84300 Беране"],
      site="https://www.eparhija.me/",
      sources=["https://www.eparhija.me/index.php/contact", SPC]),

 dict(id="sr-buenos-aires", parent="serbia",
      name="Eparchy of Buenos Aires",
      rank="Eparchy",
      local=u"Епархија буенос-ајреска",
      seat="Buenos Aires", country="AR",
      address=[u"calle 15 de Noviembre de 1889 - N° 1536",
               u"(1130) Ciudad Autónoma de Buenos Aires"],
      site="https://www.iglesiaortodoxaserbiasca.org/",
      sources=["https://www.iglesiaortodoxaserbiasca.org/", SPC]),

 dict(id="sr-valjevo", parent="serbia",
      name="Eparchy of Valjevo",
      rank="Eparchy",
      local=u"Епархија ваљевска",
      seat="Valjevo", country="RS",
      address=[u"Трг Св. Владике Николаја бр.2", u"14000 Ваљево"],
      site="https://www.eparhijavaljevska.rs/",
      sources=["https://www.eparhijavaljevska.rs/index.php/kontakt/", SPC]),

 dict(id="sr-vranje", parent="serbia",
      name="Eparchy of Vranje",
      rank="Eparchy",
      local=u"Епархија врањска",
      country="RS",
      site="http://www.eparhijavranjska.org/",
      founded=[
          u"Државне власти желеле су по сваку цену да се део Митрополије скопске која се налазила на територији Народне Републике Србије угаси, тако је дошло до обнове Епархије врањске, што се и десило 1975. године.",
          u"На основу члана 16. Устава Српске Православне Цркве „Свети Архијерејски Сабор оснива, односно обнавља Епархију врањску, са седиштем у Врању.“",
      ],
      sources=["http://www.eparhijavranjska.org/Siteview.asp?ID=423",
               "http://www.eparhijavranjska.org/", SPC]),

 dict(id="sr-gornji-karlovac", parent="serbia",
      name="Eparchy of Gornji Karlovac",
      rank="Eparchy",
      local=u"Епархија горњокарловачка",
      seat="Karlovac", country="HR",
      address=[u"Вјекослава Клаића 4а", u"47000 Карловац"],
      site="https://www.eparhija-gornjokarlovacka.hr/",
      sources=["https://www.eparhija-gornjokarlovacka.hr/adresar/", SPC]),

 dict(id="sr-dalmatia", parent="serbia",
      name="Eparchy of Dalmatia",
      rank="Eparchy",
      local=u"Епархија далматинска",
      country="HR",
      site="http://www.eparhija-dalmatinska.hr/",
      sources=["http://www.eparhija-dalmatinska.hr/", SPC]),

 dict(id="sr-dusseldorf-germany", parent="serbia",
      name="Eparchy of Duesseldorf and Germany",
      rank="Eparchy",
      local=u"Епархија диселдорфска и немачка",
      country="DE",
      site="https://eparhija-nemacka.com/",
      founded=[
          u"1990. Од Западноевроспке епархије основане две. Британско-скандинавска са седиштем у Штокхолму и Средњоевропска са седиштен у Химелстиру.",
          u"2015. Епархија средњоевропска одлуком Св. Архијерејског Сабора мења име у епархија франкфуртска и све Немачке.",
      ],
      sources=["https://eparhija-nemacka.com/istorija/",
               "https://eparhija-nemacka.com/", SPC]),

 dict(id="sr-zica", parent="serbia",
      name="Eparchy of Zica",
      rank="Eparchy",
      local=u"Епархија жичка",
      seat="Kraljevo", country="RS",
      address=[u"ул. Доситејева 5е", u"36000 Краљево"],
      site="https://eparhija-zicka.rs/",
      founded=[
          u"Поред постојећих епархија у Расу, Липљану и Призрену, Архиепископ Сава оснива у Приморју две епархије: хумску и зетску, а у унутрашњости Србије шест нових: жичку, хвостанску, будимску, дабарску, моравичку и топличку.",
          u"Дакле, оснивач жичке епархије је Свети Сава, а манастир Жича постаје и седиште Епархије жичке.",
      ],
      sources=["https://eparhija-zicka.rs/eparhija/istorijat/",
               "https://eparhija-zicka.rs/kontakt3/", SPC]),

 dict(id="sr-western-europe", parent="serbia",
      name="Eparchy of Western Europe",
      rank="Eparchy",
      local=u"Епархија западноевропска",
      seat="Paris", country="FR",
      address=[u"23 rue du Simplon", u"75018 Paris"],
      site="https://dioceseserbe.org/",
      sources=["https://dioceseserbe.org/kontakt/", SPC]),

 dict(id="sr-zahumlje-herzegovina", parent="serbia",
      name="Eparchy of Zahumlje and Herzegovina",
      rank="Eparchy",
      local=u"Епархија захумско-херцеговачка",
      seat="Trebinje", country="BA",
      address=[u"Епархијски дом, ул. Светосавска бр. 4", u"89101 Требиње"],
      site="https://eparhija-zahumskohercegovacka.org/",
      founded=u"Када је Српска Црква као аутокефална Архиепископија организована самостално, тада је Епископија Хумска (касније као Митрополија, звана још Захумска, Херцеговачка, Требињска, Херцеговачко-захумска) основана 1219. године од стране Светога Саве, Архиепископа свих српских и приморских земаља.",
      sources=["https://eparhija-zahumskohercegovacka.org/istorija/",
               "https://eparhija-zahumskohercegovacka.org/kontakt/", SPC]),

 dict(id="sr-zvornik-tuzla", parent="serbia",
      name="Eparchy of Zvornik and Tuzla",
      rank="Eparchy",
      local=u"Епархија зворничко-тузланска",
      seat="Bijeljina", country="BA",
      address=[u"Улица Патријарха Павла број 40", u"76300 Бијељина"],
      site="https://www.eparhijazt.com/",
      founded=u"Заједно са митрополијом дабробосанском и епархијом захумско-херцеговачком, епархија зворничко-тузланска, према времену у коме је устројена и њеном организационом поријеклу, потиче из средњег вијека.",
      sources=["https://www.eparhijazt.com/sr/1522.istorijat.html",
               "https://www.eparhijazt.com/sr/12.kontakt.html", SPC]),

 dict(id="sr-canada", parent="serbia",
      name="Eparchy of Canada",
      rank="Eparchy",
      local=u"Епархија канадска",
      country="CA",
      site="https://istocnik.ca/sr/",
      sources=["https://istocnik.ca/sr/", SPC]),

 dict(id="sr-krusevac", parent="serbia",
      name="Eparchy of Krusevac",
      rank="Eparchy",
      local=u"Епархија крушевачка",
      seat="Krusevac", country="RS",
      address=[u"ул. Доситејева бр. 1", u"37000 Крушевац"],
      site="http://www.eparhijakrusevacka.com/",
      sources=["http://www.eparhijakrusevacka.com/", SPC]),

 dict(id="sr-milesevo", parent="serbia",
      name="Eparchy of Mileseva",
      rank="Eparchy",
      local=u"Епархија милешевска",
      country="RS",
      site="http://milesevskaeparhija.rs/",
      sources=["http://milesevskaeparhija.rs/", SPC]),

 dict(id="sr-nis", parent="serbia",
      name="Eparchy of Nis",
      rank="Eparchy",
      local=u"Епархија нишка",
      seat="Nis", country="RS",
      address=[u"Епископска бр.3", u"18105 Ниш"],
      site="https://eparhijaniska.rs/",
      sources=["https://eparhijaniska.rs/eparhija/kontakt-informacije", SPC]),

 dict(id="sr-osijek-baranja", parent="serbia",
      name="Eparchy of Osijek-Polje and Baranja",
      rank="Eparchy",
      local=u"Епархија осечкопољска и барањска",
      country="HR",
      sources=[SPC]),

 dict(id="sr-raska-prizren", parent="serbia",
      name="Eparchy of Raska and Prizren",
      rank="Eparchy",
      local=u"Епархија рашко-призренска",
      seat="Gracanica", country="RS",
      address=[u"Улица Цара Лазара бб", u"38 205 Грачаница"],
      site="https://eparhija-prizren.com/sr/",
      sources=["https://eparhija-prizren.com/sr/kontakt/", SPC]),

 dict(id="sr-slavonia", parent="serbia",
      name="Eparchy of Slavonia",
      rank="Eparchy",
      local=u"Епархија славонска",
      country="HR",
      sources=[SPC]),

 dict(id="sr-srem", parent="serbia",
      name="Eparchy of Srem",
      rank="Eparchy",
      local=u"Епархија сремска",
      country="RS",
      sources=[SPC]),

 dict(id="sr-timok", parent="serbia",
      name="Eparchy of Timok",
      rank="Eparchy",
      local=u"Епархија тимочка",
      seat="Zajecar", country="RS",
      address=[u"ул. Тимочке буне бр. 6", u"19000 Зајечар"],
      site="https://eparhija-timocka.org/",
      sources=["https://eparhija-timocka.org/kontakt/", SPC]),

 dict(id="sr-timisoara", parent="serbia",
      name="Eparchy of Timisoara",
      rank="Eparchy",
      local=u"Епархија темишварска",
      country="RO",
      sources=[SPC]),

 dict(id="sr-sabac", parent="serbia",
      name="Eparchy of Sabac",
      rank="Eparchy",
      local=u"Епархија шабачка",
      country="RS",
      sources=[SPC]),

 dict(id="sr-sumadija", parent="serbia",
      name="Eparchy of Sumadija",
      rank="Eparchy",
      local=u"Епархија шумадијска",
      seat="Kragujevac", country="RS",
      address=[u"ул. Краља Александра I Карађорђевића 31а", u"34000 Крагујевац"],
      site="https://www.eparhija-sumadijska.org.rs/",
      founded=u"На предлог патријарха српског Гаврила, Свети архијерејски сабор у седници својој одржаној 24. априла / 7. маја 1947. донео је следећу одлуку: „Оснива се самостална Епархија шумадијска са седиштем у Крагујевцу.“",
      sources=["https://www.eparhija-sumadijska.org.rs/index.php/eparhija/istorija/osnivanje",
               "https://www.eparhija-sumadijska.org.rs/index.php/kontakt/eparhija",
               SPC]),
]

# Orthodox military pastoral care in Bosnia and Herzegovina.
ROWS.append({'id': 'sr-bosnia-military-chaplaincy',
 'parent': 'serbia',
 'kind': 'diocese',
 'rank': 'Military Chaplaincy',
 'name': 'Serbian Orthodox Military Chaplaincy of Bosnia and Herzegovina',
 'local': 'Канцеларија православног душебрижништва',
 'seat': 'Sarajevo',
 'country': 'BA',
 'address': ['Hamdije Kreševljakovića 98', '71000 Sarajevo, Bosnia and Herzegovina'],
 'site': 'https://www.mod.gov.ba/MO_BiH/Struktura/Vjerska_sluzba/Kancelarija_pravoslavnog_dusebriznistva/default.aspx?id=21864&pageIndex=1&template_id=144',
 'sources': ['https://www.mod.gov.ba/MO_BiH/Struktura/Vjerska_sluzba/Kancelarija_pravoslavnog_dusebriznistva/default.aspx?id=21864&pageIndex=1&template_id=144',
             'https://www.mod.gov.ba/MO_BiH/Struktura/Vjerska_sluzba/Kancelarija_pravoslavnog_dusebriznistva/default.aspx?id=119193&pageIndex=1&template_id=144',
             'https://www.spc.rs/sr/news/17775.sveti-novomucenici-jasenovacki---slava-paraklisa-u-kasarni-kozara-u-banja-luci.html'],
 'checked': '2026-12-16',
 'phones': ['+387 33 285 598'],
 'emails': ['pravoslavno.svestenstvo@mod.gov.ba'],
 'contact_sources': ['https://www.mod.gov.ba/o_nama/adresar/?id=21735'],
 'contact_checked': '2026-12-16'})
