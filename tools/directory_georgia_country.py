#!/usr/bin/env python3
"""Current officially named Orthodox bodies in the country of Georgia.

The national Patriarchate currently reports more than 2,500 churches and
monasteries but does not expose a complete national body roster. The current
official site of the Eparchy of Kutaisi and Gaenati publishes one exact roster
of 189 lines. One line exactly repeats another, and one line names a dedication
without identifying a church, chapel, or monastery. This module publishes the
remaining 187 exact bodies. The Zugdidi and Tsaishi eparchy guide
separately identifies its functioning churches and monasteries.

    python tools/directory_georgia_country.py --check
    python tools/directory_georgia_country.py --dump
"""

import argparse
import json
from collections import Counter
from pathlib import Path
import re
import sys


CHECKED = "2026-11-15"
ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_LEDGER = (
    ROOT / "tools" / "directory_candidates" / "georgia_country.json"
)

PATRIARCHATE = "https://patriarchate.ge/"
CURRENT_SCALE = "https://patriarchate.ge/news/3429"
KUTAISI_SITE = "https://kutais-gaenati.ge/"
KUTAISI_ROSTER = (
    "https://kutais-gaenati.ge/index.php?page=churches"
)

ROWS = json.loads(r'''[{"id":"ge-kutaisi-001-bagrat-cathedral-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Cathedral","name":"Bagrat Cathedral in Kutaisi","local":"ბაგრატის საკათედრო ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-002-saints-peter-and-paul-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saints Peter and Paul Church in Kutaisi","local":"ქუთაისის პეტრე-პავლეს სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-003-annunciation-of-the-theotokos-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Annunciation of the Theotokos Church in Kutaisi","local":"ქუთაისის ღვთისმშობლის ხარების ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-004-lower-saint-george-church-in-shaumiani-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Lower Saint George Church in Shaumiani, Kutaisi","local":"ქუთაისის ქვედა წმ.გიორგის სახელობის ტაძარი(შაუმიანზე)","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-005-martyrs-david-and-constantine-church-at-kutaisi-university","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Martyrs David and Constantine Church at Kutaisi University","local":"ქუთაისის უნივერსიტეტის მოწამეთა დავით და კონსტანტინეს სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-006-saints-cosmas-and-damian-chapel-in-the-martyrs-david-and-constantine-church","parent":"ge-kutaisi","kind":"parish","rank":"Chapel","name":"Saints Cosmas and Damian Chapel in the Martyrs David and Constantine Church at Kutaisi University","local":"ქუთაისის უნივერსიტეტის მოწამეთა დავით და კონსტანტინეს სახ ტაძრის კოსმა და დამიანეს სახ. ეკვდერი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-007-holy-archangels-church-at-kutaisi-city-hall","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Archangels Church at Kutaisi City Hall","local":"ქუთაისის მერიიის მთავარანგელოზთა სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-008-upper-saint-george-church-on-the-hill-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Upper Saint George Church on the Hill in Kutaisi","local":"ქუთაისის ზედა წმ.გიორგის ტაძარი (გორა)","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-009-holy-archangel-church-at-mtsvane-qvavila-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Archangel Church at Mtsvane Qvavila in Kutaisi","local":"ქუთაისის მწვანეყვავილის მთავარანგელოზის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-010-holy-archangel-church-at-the-mtsvane-qvavila-royal-estate","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Archangel Church at the Mtsvane Qvavila Royal Estate","local":"მწვანეყვავილას მთავარანგელოზის ტაძარი (საუფლისწულო)","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-011-holy-archangels-church-at-the-kutaisi-pantheon","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Archangels Church at the Kutaisi Pantheon","local":"ქუთაისის პანთეონის მთავარანგელოზთა ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-012-dormition-of-the-theotokos-church-in-gochouri-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Dormition of the Theotokos Church in Gochouri, Kutaisi","local":"ქუთაისის გოჭოურის ღვთისმშობლის მიძინების ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-013-iveron-icon-of-the-theotokos-church-on-victory-square-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Iveron Icon of the Theotokos Church on Victory Square in Kutaisi","local":"ქუთაისის ივერიის ღვთისმშობელის ხატის სახელობის ტაძარი(გამარჯვების მოედანზე)","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-014-saint-theodore-the-recruit-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Theodore the Recruit Church in Kutaisi","local":"ქუთაისის თეოდორე ტირონის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-015-miracle-of-archangel-michael-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Miracle of Archangel Michael Church in Kutaisi","local":"ქუთაისის მთავარანგელოზ მიქაელის სასწაულის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-016-virgin-martyr-thecla-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Virgin Martyr Thecla Church in Kutaisi","local":"ქუთაისი წმ. ქალწულმოწამე თეკლეს სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-017-annunciation-of-the-theotokos-church-at-saint-thecla-convent-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Annunciation of the Theotokos Church at Saint Thecla Convent in Kutaisi","local":"ქუთაისი ყოვლადწმინდა ღვთისმშობლის ხარების ეკლესია თეკლეს დედათა მონასტერში","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-018-apostle-paul-chapel-in-the-annunciation-church-at-saint-thecla-convent-in-k","parent":"ge-kutaisi","kind":"parish","rank":"Chapel","name":"Apostle Paul Chapel in the Annunciation Church at Saint Thecla Convent in Kutaisi","local":"ქუთაისი წმ.მოციქულ პავლეს სახელობის ეკვდერი ხარების ტაძარში თეკლეს დედათა მონასტერში","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-019-virgin-martyr-thecla-chapel-in-the-annunciation-church-at-saint-thecla-conv","parent":"ge-kutaisi","kind":"parish","rank":"Chapel","name":"Virgin Martyr Thecla Chapel in the Annunciation Church at Saint Thecla Convent in Kutaisi","local":"ქუთაისი ქალწულმოწამე თეკლეს სახელობის ეკვდერი ხარების ტაძარში თეკლეს დედათა მონასტერში","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-020-archangel-raphael-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Archangel Raphael Church in Kutaisi","local":"ქუთაისის მთავარანგელოზ რაფაელის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-021-holy-trinity-monastery-in-kutaisi","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Holy Trinity Monastery in Kutaisi","local":"ქუთაისის ყოვლადწმიდა სამების მონასტერი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-022-entry-of-the-lord-into-jerusalem-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Entry of the Lord into Jerusalem Church in Kutaisi","local":"ქუთაისის ბზობის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-023-saint-nino-monastery-in-kutaisi","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Saint Nino Monastery in Kutaisi","local":"ქუთაისის ნინოს მონასტერი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-024-saint-nino-church-on-chavchavadze-street-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Nino Church on Chavchavadze Street in Kutaisi","local":"ქუთაისის ნინოს ეკლესია(ჭავჭავაძის ქუჩაზე)","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-025-holy-new-martyrs-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy New Martyrs Church in Kutaisi","local":"ქუთაისის წმ.ახალმოწამეთა სახელობის ეკლესია","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-026-first-martyr-stephen-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"First Martyr Stephen Church in Kutaisi","local":"ქუთაისის წმ.პირველმოწამე სტეფანეს ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-027-martyr-queen-ketevan-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Martyr Queen Ketevan Church in Kutaisi","local":"ქუთაისის წმ. ქეთევან წამებულის სახელობის ეკლესია","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-028-martyr-callistratus-and-patriarch-callistratus-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Martyr Callistratus and Patriarch Callistratus Church in Kutaisi","local":"ქუთაისის კალისტრატე მოწამის და პატრიარქ კალისტრატეს სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-029-nativity-of-the-lord-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Nativity of the Lord Church in Kutaisi","local":"ქუთაისის უფლის შობის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-030-saint-seraphim-of-sarov-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Seraphim of Sarov Church in Kutaisi","local":"ქუთაისის სერაფიმ საროველის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-031-all-saints-of-georgia-chapel-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Chapel","name":"All Saints of Georgia Chapel in Kutaisi","local":"ქუთაისის ყოველთა ქართველთა წმიდათა ეკვდერი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-032-saint-dositheus-of-kutaisi-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Dositheus of Kutaisi Church in Kutaisi","local":"ქუთაისის დოსითეოზ ქუთათელის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-033-saints-cyprian-and-justina-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saints Cyprian and Justina Church in Kutaisi","local":"ქუთაისის კვიპრიანე და იუსტინეს სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-034-saint-spyridon-of-trimythous-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Spyridon of Trimythous Church in Kutaisi","local":"ქუთაისის სპირიდონ ტრიმიფუნტერლის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-035-paliastomi-icon-of-the-theotokos-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Paliastomi Icon of the Theotokos Church in Kutaisi","local":"ქუთაისის პალიასტომის ღვთისმშობლის ხატის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-036-twelve-apostles-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Twelve Apostles Church in Kutaisi","local":"ქუთაისის 12 მოციქულის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-037-nativity-of-saint-john-the-baptist-church-in-balakhvani-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Nativity of Saint John the Baptist Church in Balakhvani, Kutaisi","local":"ქუთაისის იოანე ნათლისმცემლის შობის სახელობის ტაძარი (ბალახვანში)","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-038-saint-george-the-hagiorite-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George the Hagiorite Church in Kutaisi","local":"ქუთაისის გიორგი მთაწმინდელის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-039-venerable-basil-son-of-bagrat-iii-chapel-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Chapel","name":"Venerable Basil, Son of Bagrat III, Chapel in Kutaisi","local":"ქუთაისის ღირსი ბასილის(ბაგრატ III ძის) სახელობის ეკვდერი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-040-three-holy-hierarchs-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Three Holy Hierarchs Church in Kutaisi","local":"ქუთაისის 3 მღვდელმთავრის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-041-saint-george-church-at-kutaisi-cadet-school","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church at Kutaisi Cadet School","local":"ქუთაისის კადეტთა სასწავლებლის წმ.გიორგის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-042-saint-hilarion-the-georgian-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Hilarion the Georgian Church in Kutaisi","local":"ქუთაისის ილარიონ ქართველის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-043-conception-of-saint-john-the-baptist-chapel-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Chapel","name":"Conception of Saint John the Baptist Chapel in Kutaisi","local":"ქუთაისის იოანე ნათლიმცემლის მუცლადღების ეკვდერი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-044-holy-king-solomon-ii-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy King Solomon II Church in Kutaisi","local":"ქუთაისის მეფე სოლომონი II-ის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-045-saint-euthymius-of-gaenati-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Euthymius of Gaenati Church in Kutaisi","local":"ქუთაისის ექვთიმე გაენათელის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-047-one-hundred-thousand-martyrs-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"One Hundred Thousand Martyrs Church in Kutaisi","local":"ქუთაისის 100 000 მოწამის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-048-holy-trinity-church-in-sapichkhia-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Trinity Church in Sapichkhia, Kutaisi","local":"ქუთაისის ყოვლადწმინდა სამების სახელობის ტაძარი საფიჩხიაზე","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-049-saint-gabriel-the-bishop-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Gabriel the Bishop Church in Kutaisi","local":"ქუთაისის გაბრიელ ეპისკოპოსის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-050-holy-king-vakhtang-gorgasali-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy King Vakhtang Gorgasali Church in Kutaisi","local":"ქუთაისის წმ. მეფე ვახტანგ გორგასალის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-051-holy-queen-tamar-church-in-saghoria-forest-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Queen Tamar Church in Saghoria Forest, Kutaisi","local":"ქუთაისის თამარ მეფის სახელობის ტაძარი (საღორიის ტყეში)","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-052-saint-tsotne-the-confessor-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Tsotne the Confessor Church in Kutaisi","local":"ქუთაისის ცოტნე აღმსარებელის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-053-saint-arsen-of-iqalto-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Arsen of Iqalto Church in Kutaisi","local":"ქუთაისის არსენ იყალთოელის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-054-saint-nicholas-church-in-sapichkhia-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Nicholas Church in Sapichkhia, Kutaisi","local":"ქუთაისი საფიჩხიის წმ.ნიკოლოზის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-055-saint-mary-of-egypt-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Mary of Egypt Church in Kutaisi","local":"ქუთაისის მარიამ ეგვიპტელის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-056-apostle-thomas-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Apostle Thomas Church in Kutaisi","local":"ქუთაისის წმ.თომა მოციქულის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-057-holy-trinity-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Trinity Church in Kutaisi","local":"ქუთაისის ყოვლადწმინდა სამების სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-058-entry-of-the-theotokos-into-the-temple-church-in-nikea-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Entry of the Theotokos into the Temple Church in Nikea, Kutaisi","local":"ქუთაისის ყოვლადწმინდა ღვთისმშობლის ტაძრად მიყვანების სახელობის ტაძარი ნიკეაზე","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-059-great-martyr-and-healer-panteleimon-church-at-the-hospital-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Great Martyr and Healer Panteleimon Church at the Hospital in Kutaisi","local":"ქუთაისის წმ. მკურნალმოწამე პანტელეიმონის სახელობის ტაძარი(ქსენონი)","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-060-saint-george-of-chqondidi-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George of Chqondidi Church in Kutaisi","local":"ქუთაისის წმ. მღვდელმთავარ გიორგი ჭყონდიდელის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-061-nativity-of-the-theotokos-church-in-the-gumati-hydroelectric-settlement-kut","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Nativity of the Theotokos Church in the Gumati Hydroelectric Settlement, Kutaisi","local":"ქუთაისის ყოვლადწმინდა ღვთისმშობლის შობის სახელობის ტაძარი გუმათჰესის დასახლებაში","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-062-saint-george-church-on-tskaltubo-road-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church on Tskaltubo Road in Kutaisi","local":"ქუთაისის წმ.გიორგი სახელობის ტაძარი წყალტუბოს გზაზე","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-063-saint-george-church-on-nikea-street-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church on Nikea Street in Kutaisi","local":"ქუთაისის წმ. გიორგის სახ. ტაძარი ნიკეას ქუჩაზე","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-064-resurrection-of-lazarus-convent-in-kutaisi","parent":"ge-kutaisi","kind":"monastery","rank":"Convent","name":"Resurrection of Lazarus Convent in Kutaisi","local":"ქუთაისის წმ.ლაზარეს მკვდრეთით აღდგინების დედათა მონასტერი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-065-holy-myrrh-bearing-women-convent-in-kutaisi","parent":"ge-kutaisi","kind":"monastery","rank":"Convent","name":"Holy Myrrh-bearing Women Convent in Kutaisi","local":"ქუთაისის წმ. მენელსაცხებლე დედათა სახ. მონასტერი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-066-martyr-theodore-stratelates-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Martyr Theodore Stratelates Church in Kutaisi","local":"ქუთაისის წმ. მოწამე თეოდორე სტრატილატის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-067-holy-trinity-monastery-by-the-tower-in-kutaisi","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Holy Trinity Monastery by the Tower in Kutaisi","local":"ქუთაისის ყოვლადწმინდა სამების სახელობის მონასტერი-ანძასთან","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-068-saint-gregory-of-khandzta-monastery-in-kutaisi","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Saint Gregory of Khandzta Monastery in Kutaisi","local":"ქუთაისის წმ.გრიგოლ ხანძთელის სახელობის მონასტერი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-069-virgin-martyr-barbara-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Virgin Martyr Barbara Church in Kutaisi","local":"ქუთაისის წმ. ქალწულმოწამე ბარბარეს სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-070-martyr-gobron-church-in-the-third-brigade-district-of-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Martyr Gobron Church in the Third Brigade District of Kutaisi","local":"ქუთაისის წმ. მოწამე გობრონის სახელობის ტაძარი- III ბრიგადა","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-071-beheading-of-saint-john-the-baptist-church-at-new-fortress-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Beheading of Saint John the Baptist Church at New Fortress in Kutaisi","local":"ქუთაისის იოანე ნათლისმცემლის თავისკვეთის სახელობის ტაძარი- ახალი ციხე","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-072-holy-archangel-church-near-goliaths-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Archangel Church near Goliaths in Kutaisi","local":"ქუთაისის მთავარანგელოზის სახელობის ტაძარი -გოლიათებთან","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-073-ascension-of-the-lord-church-in-sapichkhia-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Ascension of the Lord Church in Sapichkhia, Kutaisi","local":"ქუთაისის უფლის ამაღლების სახელობის ტაძზარი საფიჩხიაზე","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-074-life-giving-cross-church-at-chabuki-cross-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Life-giving Cross Church at Chabuki Cross in Kutaisi","local":"ქუთაისის ცხოველსმყოფელი ჯვრის სახელობის ტაძარი-ჭაბუკის ჯვარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-075-great-martyr-george-church-at-avangardi-school-number-29-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Great Martyr George Church at Avangardi School Number 29 in Kutaisi","local":"ქუთაისის წმ. დიდმოწამე გიორგის სახელობის ტაძარი- ავანგარდის 29-ე სკოლა","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-076-prophet-elijah-church-in-avangardi-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Prophet Elijah Church in Avangardi, Kutaisi","local":"ქუთაისის წმ.ილია თეზბიტელის სახელობის ტაძარი ავანგარდში","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-077-saint-spyridon-of-trimythous-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Spyridon of Trimythous Church in Kutaisi","local":"ქუთაისის წმ. სპირიდონ ტრიმიფუნტელის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-078-righteous-ilia-church-in-nikea-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Righteous Ilia Church in Nikea, Kutaisi","local":"ქუთაისის წმ.ილია მართლის სახელობის ტაძარი ნიკიაზე","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-079-saint-hilarion-the-new-georgian-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Hilarion the New Georgian Church in Kutaisi","local":"ქუთაისის წმ.ილარიონ ქართველი ახლის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-080-prophet-elijah-church-on-chekhov-street-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Prophet Elijah Church on Chekhov Street in Kutaisi","local":"ქუთაისის ილია წინსაწარმეტყველის სახ. ტაძარი ჩეხოვზე","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-081-equal-to-the-apostles-nino-chapel-in-the-prophet-elijah-church-on-chekhov-s","parent":"ge-kutaisi","kind":"parish","rank":"Chapel","name":"Equal-to-the-Apostles Nino Chapel in the Prophet Elijah Church on Chekhov Street in Kutaisi","local":"ქუთაისის ილია წინსაწარმეტყველის სახ. ტაძარის წმ. მოციქულთასწორი ნინოს სახელობის ეკვდერი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-082-holy-king-david-the-builder-church-on-the-square-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy King David the Builder Church on the Square in Kutaisi","local":"ქუთაისის წმ. მეფე დავით აღმაშენებლის სახელობის ტაძარი(მოედანზე)","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-083-holy-king-bagrat-iii-church-on-the-square-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy King Bagrat III Church on the Square in Kutaisi","local":"ქუთაისის წმ.მეფე ბაგრატ III-ის სახელობის ტაძარი(მოედანზე)","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-084-unexpected-joy-icon-of-the-theotokos-church-in-the-automobile-factory-distr","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Unexpected Joy Icon of the Theotokos Church in the Automobile Factory District of Kutaisi","local":"ქუთაისის ყოვლადწმინდა ღვთისმშობლის ხატის მოულოდნელი სიხარულის სახელობის ტაძარი- ავტოქარხანაში","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-085-archangel-gabriel-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Archangel Gabriel Church in Kutaisi","local":"ქუთაისის წმ.მთავარანგელოზ გაბრიელის სახელობის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-086-saint-euthymius-the-man-of-god-church-on-the-hill-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Euthymius the Man of God Church on the Hill in Kutaisi","local":"ქუთისის წმ ექვთიმე ღვთისკაცის ტაძარი(გორაზე)","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-087-saint-nicholas-church-on-asatiani-street-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Nicholas Church on Asatiani Street in Kutaisi","local":"ქუთაისის ნიკოლოზის ტაძარი ასათიანის ქუჩაზე","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-088-saint-gabriel-the-fool-for-christ-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Gabriel the Fool-for-Christ Church in Kutaisi","local":"ქუთაისის წმ. გაბრიელ სალოსის სახ. ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-089-saints-constantine-and-helen-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saints Constantine and Helen Church in Kutaisi","local":"ქუთაისის წმ. კონსტანტინეს და ელენეს სახ. ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-090-saint-demetrius-of-thessaloniki-church-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Demetrius of Thessaloniki Church in Kutaisi","local":"ქუთაისის წმ. დიმიტრი თესალონიკელის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-091-saint-george-church-at-the-western-georgia-logistics-center-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church at the Western Georgia Logistics Center in Kutaisi","local":"ქუთაისში დასავლეთ საქართველოს ლოჯისტიკის ცენტრში წმ. გიორგის ტაძარი","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-092-saint-nicholas-church-on-gregory-of-khandzta-street-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Nicholas Church on Gregory of Khandzta Street in Kutaisi","local":"ქუთაისის წმ. ნიკოლოზის ტაძარი გრ.ხანძთელის ქუჩაზე","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-093-nativity-of-the-theotokos-monastery-in-gelati","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Nativity of the Theotokos Monastery in Gelati","local":"გელათის ღვთისმშობელის შობის სახელობის მამათა მონასტერი","seat":"Gelati","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-094-savior-chapel-at-the-nativity-of-the-theotokos-monastery-in-gelati","parent":"ge-kutaisi","kind":"parish","rank":"Chapel","name":"Savior Chapel at the Nativity of the Theotokos Monastery in Gelati","local":"გელათის ღვთისმშობელის შობის სახელობის მამათა მონასტერის მაცხოვრის ეკვდერი(ნათლისმცემლი)","seat":"Gelati","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-095-saints-joachim-and-anna-chapel-at-the-nativity-of-the-theotokos-monastery-i","parent":"ge-kutaisi","kind":"parish","rank":"Chapel","name":"Saints Joachim and Anna Chapel at the Nativity of the Theotokos Monastery in Gelati","local":"გელათის ღვთისმშობელის შობის სახელობის მამათა მონასტერი იოაკიმე და ანა ეკვდერი","seat":"Gelati","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-096-saint-marina-chapel-at-the-nativity-of-the-theotokos-monastery-in-gelati","parent":"ge-kutaisi","kind":"parish","rank":"Chapel","name":"Saint Marina Chapel at the Nativity of the Theotokos Monastery in Gelati","local":"გელათის ღვთისმშობელის შობის სახელობის მამათა მონასტერი მარინეს ეკვდერი","seat":"Gelati","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-097-apostle-andrew-the-first-called-chapel-at-the-nativity-of-the-theotokos-mon","parent":"ge-kutaisi","kind":"parish","rank":"Chapel","name":"Apostle Andrew the First-Called Chapel at the Nativity of the Theotokos Monastery in Gelati","local":"გელათის ღვთისმშობელის შობის სახელობის მამათა მონასტერი ანდრია პირველწოდებულის სახ ეკვდ. (თამარი)","seat":"Gelati","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-099-saint-george-monastery-in-gelati","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Saint George Monastery in Gelati","local":"გელათის წმ.გიორგის სახელობის მონასტერი","seat":"Gelati","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-100-saint-nicholas-monastery-in-gelati","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Saint Nicholas Monastery in Gelati","local":"გელათის წმ.ნიკოლოზის სახელობის მონასტერი","seat":"Gelati","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-101-saint-nino-monastery-in-gelati","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Saint Nino Monastery in Gelati","local":"გელათი წმ.ნინოს სახელობის მამათა მონასტერი","seat":"Gelati","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-102-iveron-icon-of-the-theotokos-monastery-in-gelati","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Iveron Icon of the Theotokos Monastery in Gelati","local":"გელათის ივერიის ღვთისმშობლის სახელობის მონასტერი","seat":"Gelati","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-103-saint-sabbas-the-sanctified-monastery-in-gelati","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Saint Sabbas the Sanctified Monastery in Gelati","local":"გელათის საბა გამწმენდელის მონასტერი","seat":"Gelati","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-104-prophet-elijah-monastery-in-gelati","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Prophet Elijah Monastery in Gelati","local":"გელათის ილია თეზბიტელის მონასტერი","seat":"Gelati","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-105-life-giving-spring-icon-of-the-theotokos-monastery-in-gelati","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Life-giving Spring Icon of the Theotokos Monastery in Gelati","local":"გელათის ღვთისმშობლის ხატის წყარო ცხოვრებისას მონასტერი","seat":"Gelati","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-106-synaxis-of-the-archangels-monastery-in-gelati","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Synaxis of the Archangels Monastery in Gelati","local":"გელათის მთავარანგელოზთა კრების მონასტერი","seat":"Gelati","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-107-saints-david-and-constantine-monastery-in-motsameta","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Saints David and Constantine Monastery in Motsameta","local":"მოწამეთის დავით და კონსტანტინეს მონასტერი","seat":"Motsameta","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-108-annunciation-of-the-theotokos-monastery-in-motsameta","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Annunciation of the Theotokos Monastery in Motsameta","local":"მოწამეთის ღვთისმშობლის ხარების მონასტერი","seat":"Motsameta","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-109-beheading-of-saint-john-the-baptist-monastery-in-motsameta","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Beheading of Saint John the Baptist Monastery in Motsameta","local":"მოწამეთის იოანე ნათლისმცემლის თავის კვეთის მონასტერი","seat":"Motsameta","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-110-holy-trinity-monastery-in-sormoni","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Holy Trinity Monastery in Sormoni","local":"სორმონის სამების მონასტერი","seat":"Sormoni","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-111-holy-trinity-church-in-sormoni","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Trinity Church in Sormoni","local":"სორმონის სამების ტაძარი","seat":"Sormoni","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-112-saint-george-church-in-cholevi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in Cholevi","local":"ჭოლევის წმ.გიორგის ტაძარი","seat":"Cholevi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-113-saint-ambrose-the-confessor-church-in-tskaltubo","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Ambrose the Confessor Church in Tskaltubo","local":"წყალტუბოს ამბროსი ხელაიას ტაძარი","seat":"Tskaltubo","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-114-meeting-of-the-lord-church-in-tskaltubo","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Meeting of the Lord Church in Tskaltubo","local":"წყალტუბოს მირქმის ტაძარი","seat":"Tskaltubo","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-115-saint-barbara-church-near-the-gymnasium-in-tskaltubo","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Barbara Church near the Gymnasium in Tskaltubo","local":"წყალტუბოს ბარბარეს ტაძარი გიმნაზიასთან","seat":"Tskaltubo","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-116-transfiguration-church-in-tskaltubo","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Transfiguration Church in Tskaltubo","local":"წყალტუბოს ფერიცვალების ტაძარი","seat":"Tskaltubo","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-117-saint-george-church-in-the-second-district","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in the Second District","local":"მეორე უბანის წმ.გიორგის ტაძარი","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-118-saint-marina-church-in-tskaltubo","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Marina Church in Tskaltubo","local":"წყალტუბოს წმ. მარინესის ტაძარი","seat":"Tskaltubo","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-119-saint-george-church-in-jimastaro","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in Jimastaro","local":"ჯიმასტაროს წმ.გიორგის ტაძარი","seat":"Jimastaro","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-120-transfiguration-church-in-rioni","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Transfiguration Church in Rioni","local":"რიონის ფერიცვალების ტაძარი","seat":"Rioni","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-121-saint-george-church-in-rioni","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in Rioni","local":"რიონის წმ.გიორგის ტაძარი","seat":"Rioni","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-122-saint-nicholas-monastery-in-rioni","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Saint Nicholas Monastery in Rioni","local":"რიონის წმ. ნიკოლოზის სახ. მონასტერი","seat":"Rioni","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-123-saint-george-church-in-zarati","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in Zarati","local":"ზარათის წმ.გიორგის ტაძარი","seat":"Zarati","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-124-saints-cyricus-and-julitta-church-in-zarati","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saints Cyricus and Julitta Church in Zarati","local":"ზარათის კვირიკეს და ივლიტეს ტაძარი","seat":"Zarati","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-125-saint-george-church-in-opurchkheti","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in Opurchkheti","local":"ოფურჩხეთის წმ.გიორგის ტაძარი","seat":"Opurchkheti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-126-holy-queen-tamar-church-in-opurchkheti","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Queen Tamar Church in Opurchkheti","local":"ოფურჩხეთის თამარ მეფის ტაძარი","seat":"Opurchkheti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-127-transfiguration-church-in-zhoneti","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Transfiguration Church in Zhoneti","local":"ჟონეთის ფერიცვალების ტაძარი","seat":"Zhoneti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-128-saint-george-church-in-namokhvani","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in Namokhvani","local":"ნამოხვანის წმ.გიორგის ტაძარი","seat":"Namokhvani","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-129-saint-john-the-baptist-monastery-in-derchi","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Saint John the Baptist Monastery in Derchi","local":"დერჩის იოანე ნათლიმცემლის მონასტერი","seat":"Derchi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-130-synaxis-of-saint-john-the-baptist-convent-in-derchi","parent":"ge-kutaisi","kind":"monastery","rank":"Convent","name":"Synaxis of Saint John the Baptist Convent in Derchi","local":"დერჩის იოანე ნათლისმცემლის კრების დედათა მონასტერი","seat":"Derchi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-131-ascension-of-the-lord-church-in-derchi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Ascension of the Lord Church in Derchi","local":"დერჩის ამაღლების სახელობის ტაძარი","seat":"Derchi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-132-exaltation-of-the-cross-monastery-in-chashleti","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Exaltation of the Cross Monastery in Chashleti","local":"ჭაშლეთის ჯვართამაღლების მონასტერი","seat":"Chashleti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-133-saint-george-church-in-dghnorisa","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in Dghnorisa","local":"დღნორისას წმ.გიორგის ტაძარი","seat":"Dghnorisa","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-134-dormition-of-the-theotokos-church-in-dghnorisa","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Dormition of the Theotokos Church in Dghnorisa","local":"დღნორისის ღვთისმშობლის მიძინების ტაძარი","seat":"Dghnorisa","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-135-resurrection-of-christ-church-in-sachkheura","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Resurrection of Christ Church in Sachkheura","local":"საჩხეურას აღდგომის ტაძარი","seat":"Sachkheura","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-136-thomas-sunday-church-in-sachkheura","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Thomas Sunday Church in Sachkheura","local":"საჩხეურას კვირაცხოვლობის ტაძარი","seat":"Sachkheura","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-137-holy-trinity-church-in-lekhidristavi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Trinity Church in Lekhidristavi","local":"ლეხიდრისთავის სამების ტაძარი","seat":"Lekhidristavi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-138-dormition-of-the-theotokos-church-in-vanichala-mekvena","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Dormition of the Theotokos Church in Vanichala, Mekvena","local":"მექვენაში ღვთიმშობლის მიძინების ტაძარი-ვანიჭალა","seat":"Mekvena","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-139-holy-archangels-church-in-upper-mekvena","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Archangels Church in Upper Mekvena","local":"ზედა მექვენაში მთავარანგელოზთა ტაძარი","seat":"Upper Mekvena","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-140-saint-george-stone-church-in-banoja","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Stone Church in Banoja","local":"ბანოჯის წმ.გიორგის ტაძარი (ქვის)","seat":"Banoja","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-141-nativity-of-the-theotokos-church-in-ternali","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Nativity of the Theotokos Church in Ternali","local":"თერნალის ღვთისმშობლის შობის ტაძარი","seat":"Ternali","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-142-saint-barbara-church-in-gumbra","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Barbara Church in Gumbra","local":"გუმბრას წმ. ბარბარეს სახ. ტაძარი","seat":"Gumbra","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-143-saint-moses-the-black-monastery-in-gumbra","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Saint Moses the Black Monastery in Gumbra","local":"გუმბრას წმ. მოსე შავის სახ. მონასტერი","seat":"Gumbra","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-144-saint-george-church-in-gvishtibi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in Gvishtibi","local":"გვიშტიბის წმ.გიორგის ტაძარი","seat":"Gvishtibi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-145-martyr-queen-ketevan-monastery-in-gvishtibi","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Martyr Queen Ketevan Monastery in Gvishtibi","local":"გვიშტიბის წმ.ქეთევან წამებულის მონასტერი","seat":"Gvishtibi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-146-transfiguration-of-the-savior-church-in-gubistsqali","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Transfiguration of the Savior Church in Gubistsqali","local":"გუბისწყალის მაცხოვრის ფერიცვალების ტაძარი","seat":"Gubistsqali","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-147-saint-george-church-in-khomuli","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in Khomuli","local":"ხომულის წმ.გიორგის ტაძარი","seat":"Khomuli","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-148-ascension-of-the-lord-church-in-khomuli","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Ascension of the Lord Church in Khomuli","local":"ხომულის ამაღლების ტაძარი","seat":"Khomuli","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-149-great-martyr-queen-ketevan-church-in-tskaltubo-village","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Great Martyr Queen Ketevan Church in Tskaltubo Village","local":"სოფელ წყალტუბოს წმ. დიდმოწამე ქეთევან დედოფლის ტაძარი","seat":"Tskaltubo Village","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-150-saint-george-church-in-upper-qvilishori","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in Upper Qvilishori","local":"ზედა ქვილიშორის წმ.გიორგის ტაძარი","seat":"Upper Qvilishori","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-151-saint-george-church-in-lower-qvilishori","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in Lower Qvilishori","local":"ქვედა ქვილიშორის წმ.გიორგის ტაძარი","seat":"Lower Qvilishori","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-152-saint-george-monastery-in-chuneshi","parent":"ge-kutaisi","kind":"monastery","rank":"Monastery","name":"Saint George Monastery in Chuneshi","local":"ჩუნეშის წმ.გიორგის მონასტერი","seat":"Chuneshi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-153-first-martyr-stephen-church-in-chuneshi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"First Martyr Stephen Church in Chuneshi","local":"ჩუნეშის წმ.სტეფანე პირველმოწამის ტაძარი","seat":"Chuneshi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-154-saint-george-church-in-kumistavi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in Kumistavi","local":"ყუმისთავის წმ.გიორგის ტაძარი","seat":"Kumistavi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-155-saint-nino-church-in-kumistavi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Nino Church in Kumistavi","local":"ყუმისთავის წმ.ნინოს ტაძარი","seat":"Kumistavi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-156-nativity-of-the-theotokos-church-in-tskhunkuri","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Nativity of the Theotokos Church in Tskhunkuri","local":"ცხუნკურის ღვთისმშობლის შობის ტაძარი","seat":"Tskhunkuri","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-157-nativity-of-the-theotokos-church-in-the-meskhebi-district-of-tskhunkuri","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Nativity of the Theotokos Church in the Meskhebi District of Tskhunkuri","local":"ცხუნკურის ღვთისმშობლის შობის ტაძარი-მესხების უბანი","seat":"Tskhunkuri","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-158-holy-archangels-church-in-saqulia","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Archangels Church in Saqulia","local":"საყულიის მთავარანგელოზთა ტაძარი","seat":"Saqulia","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-159-saint-george-church-in-the-svani-district-of-saqulia","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in the Svani District of Saqulia","local":"საყულიის წმ.გიორგის ტაძარი-სვანების უბანში","seat":"Saqulia","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-160-nativity-of-the-theotokos-church-in-opshkviti","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Nativity of the Theotokos Church in Opshkviti","local":"ოფშკვითის ღვთისმშობლის შობის ტაძარი","seat":"Opshkviti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-161-saint-george-church-in-opshkviti","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in Opshkviti","local":"ოფშკვითის წმ.გიორგის ტაძარი","seat":"Opshkviti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-162-beheading-of-saint-john-the-baptist-church-in-akhali-tskhovreba-opshkviti","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Beheading of Saint John the Baptist Church in Akhali Tskhovreba, Opshkviti","local":"ოფშკვითის იოანე ნათლისმცემლის თავის კვეთის ტაძარი -ახალი ცხოვრება","seat":"Opshkviti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-163-saints-cyricus-and-julitta-church-in-tqachiri","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saints Cyricus and Julitta Church in Tqachiri","local":"ტყაჩირის კვირიკეს და ივლიტეს ტაძარი","seat":"Tqachiri","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-164-saint-george-church-in-patriketi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in Patriketi","local":"პატრიკეთის წმ.გიორგის ტაძარი","seat":"Patriketi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-165-saint-george-church-in-the-bazieri-district-of-geguti","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in the Bazieri District of Geguti","local":"გეგუთის წმ.გიორგი ბაზიერთა უბანის ტაძარი","seat":"Geguti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-166-saint-george-cemetery-church-in-geguti","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Cemetery Church in Geguti","local":"გეგუთის წმ.გიორგის ტაძარი სასაფლაოზე","seat":"Geguti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-167-saint-george-church-at-geguti-fortress","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church at Geguti Fortress","local":"გეგუთის ციხე წმ.გიორგის ტაძარი","seat":"Geguti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-168-saint-nino-church-at-geguti-fortress","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Nino Church at Geguti Fortress","local":"გეგუთის ციხე წმ.ნინოს ტაძარი","seat":"Geguti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-169-holy-queen-tamar-church-in-geguti-colony","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Queen Tamar Church in Geguti Colony","local":"გეგუთის კოლონიაში თამარ მეფის ტაძარი","seat":"Geguti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-170-holy-king-demetrius-damiane-church-in-geguti","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy King Demetrius-Damiane Church in Geguti","local":"გეგუთის მეფე დემეტრე-დამიანეს ტაძარი","seat":"Geguti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-171-saint-george-of-kashueti-church-in-partskhanakanevi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George of Kashueti Church in Partskhanakanevi","local":"ფარცხანაყანების ქაშუეთის წმ.გიორგის ტაძარი","seat":"Partskhanakanevi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-172-saint-matrona-church-in-partskhanakanevi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint Matrona Church in Partskhanakanevi","local":"ფარცხანაყანების წმ.მატრონას ტაძარი","seat":"Partskhanakanevi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-173-prophet-elijah-church-in-kopitnari","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Prophet Elijah Church in Kopitnari","local":"კოპიტნარის ილია წინასწარმეტყველის ტაძარი","seat":"Kopitnari","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-174-nativity-of-the-theotokos-church-in-partskhanakanevi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Nativity of the Theotokos Church in Partskhanakanevi","local":"ფარცხანაყანევის ღვთისმშობლის შობის ტაძარი","seat":"Partskhanakanevi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-175-saint-george-church-in-the-samghebro-district-of-partskhanakanevi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in the Samghebro District of Partskhanakanevi","local":"ფარცხანაყანევის (სამღებრო) წმ.გიორგის ტაძარი","seat":"Partskhanakanevi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-176-saint-george-church-in-the-mindori-district-of-partskhanakanevi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in the Mindori District of Partskhanakanevi","local":"ფარცხანაყანევის(მინდორი) წმ.გიორგის ტაძარი","seat":"Partskhanakanevi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-177-ascension-of-the-lord-church-in-partskhanakanevi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Ascension of the Lord Church in Partskhanakanevi","local":"ფარცხანაყანების ამაღლების ტაძარი","seat":"Partskhanakanevi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-178-thomas-sunday-church-in-mukhiani","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Thomas Sunday Church in Mukhiani","local":"მუხიანის კვირაცხოვლობის ტაძარი","seat":"Mukhiani","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-179-transfiguration-church-in-ukaneti","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Transfiguration Church in Ukaneti","local":"უკანეთის ფერიცვალების ტაძარი","seat":"Ukaneti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-180-saint-george-wooden-convent-in-meskheti","parent":"ge-kutaisi","kind":"monastery","rank":"Convent","name":"Saint George Wooden Convent in Meskheti","local":"მესხეთის წმ.გიორგი(ხის) დედათა მონასტერი","seat":"Meskheti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-181-holy-trinity-wooden-church-in-meskheti","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Trinity Wooden Church in Meskheti","local":"მესხეთის წმ.სამების ხის ტაძარი","seat":"Meskheti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-182-holy-trinity-stone-church-in-meskheti","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Trinity Stone Church in Meskheti","local":"მესხეთის წმ.სამების ქვის ტაძარი","seat":"Meskheti","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-183-thomas-sunday-church-in-qvitiri","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Thomas Sunday Church in Qvitiri","local":"ქვიტირის კვირაცხოვლობის ტაძარი","seat":"Qvitiri","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-184-saint-george-church-in-qvitiri","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Saint George Church in Qvitiri","local":"ქვიტირის წმ.გიორგის ტაძარი","seat":"Qvitiri","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-185-holy-archangel-church-at-shavgulidze-in-qvitiri","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Holy Archangel Church at Shavgulidze in Qvitiri","local":"ქვიტირის მთავარანგელოზის ტაძარი(შავგულიძეები)","seat":"Qvitiri","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-186-prophet-elijah-church-in-maghlaki","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Prophet Elijah Church in Maghlaki","local":"მაღლაკის ილია თეზბიტელის ტაძარი","seat":"Maghlaki","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-187-archangel-michael-church-in-maghlaki","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Archangel Michael Church in Maghlaki","local":"მაღლაკის წმ. მთავარანგელოზ მიქაელის ტაძარი","seat":"Maghlaki","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-188-ascension-of-the-lord-church-in-maghlaki","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Ascension of the Lord Church in Maghlaki","local":"მაღლაკის ამაღლების ტაძარი","seat":"Maghlaki","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"},{"id":"ge-kutaisi-189-three-holy-hierarchs-church-on-nikea-street-in-kutaisi","parent":"ge-kutaisi","kind":"parish","rank":"Church","name":"Three Holy Hierarchs Church on Nikea Street in Kutaisi","local":"ქუთაისის სამი მღვდელმთავრის სახ. ტაძარი ნიკეას ქუჩაზე","seat":"Kutaisi","country":"GE","sources":["https://kutais-gaenati.ge/index.php?page=churches"],"checked":"2026-11-15"}]''')

EXPECTED_COUNT = 187
EXPECTED_RANKS = {
    "Cathedral": 1,
    "Church": 148,
    "Chapel": 11,
    "Monastery": 23,
    "Convent": 4,
}
EXPECTED_KINDS = {
    "parish": 160,
    "monastery": 27,
}
ZUGDIDI_ROWS = [{'id': 'ge-zugdidi-iveron-icon-cathedral',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Cathedral',
  'seat': 'Zugdidi',
  'name': 'Iveron Icon of the Mother of God Cathedral in Zugdidi',
  'local': 'ზუგდიდის ივერიის ყოვლადწმინდა ღვთისმშობლის სახელობის საკათედრო ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://mzk.ge/ge/news/90958-mitropolitma-gerasimem-sakatedro-tadzarshi-saghmrto-liturgia-aghavlina',
              'https://madloba.info/ka/zugdidi/kuda-poiti/sobor-iverskoi-ikony-bozhiei-materi-v-zugdidi/'],
  'address': ['3 Spiridon Kedia Street', 'Zugdidi, Georgia'],
  'address_source': 'https://madloba.info/ka/zugdidi/kuda-poiti/sobor-iverskoi-ikony-bozhiei-materi-v-zugdidi/'},
 {'id': 'ge-zugdidi-tsaishi-dormition-cathedral',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Cathedral',
  'seat': 'Tsaishi',
  'name': 'Cathedral of the Dormition of the Theotokos in Tsaishi',
  'local': 'ცაიშის ყოვლადწმინდა ღმრთისმშობლის მიძინების საკათედრო ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://szs.gov.ge/geo/static/213',
              'https://explore-georgia.ge/en/places/tsaishi-cathedral']},
 {'id': 'ge-zugdidi-tsalenjikha-transfiguration-cathedral',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Cathedral',
  'seat': 'Tsalenjikha',
  'name': 'Cathedral of the Transfiguration of Christ in Tsalenjikha',
  'local': 'წალენჯიხის მაცხოვრის ფერისცვალების საკათედრო ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://szs.gov.ge/geo/static/216',
              'https://explore-georgia.ge/en/places/tsalenjikha-cathedral']},
 {'id': 'ge-zugdidi-kortskheli-dormition-church',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Kortskheli',
  'name': 'Dormition of the Theotokos Church in Kortskheli',
  'local': 'კორცხელის ღმრთისმშობლის მიძინების ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://szs.gov.ge/geo/static/210']},
 {'id': 'ge-zugdidi-thomas-sunday-church',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Zugdidi',
  'name': 'Thomas Sunday Church in Zugdidi',
  'local': 'ზუგდიდის კვირაცხოვლობის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://szs.gov.ge/geo/static/222']},
 {'id': 'ge-zugdidi-blachernae-icon-cathedral',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Cathedral',
  'seat': 'Zugdidi',
  'name': 'Cathedral of the Blachernae Icon of the Mother of God in Zugdidi',
  'local': 'ზუგდიდის ვლაქერნის ღმრთისმშობლის ხატის სახელობის საკათედრო ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://szs.gov.ge/geo/static/219',
              'https://madloba.info/en/zugdidi/kuda-poiti/sobor-vlakhernskoi-ikony-bozhiei-materi-v-zugdidi/'],
  'address': ['2 Zviad Gamsakhurdia Avenue', '2100 Zugdidi, Georgia'],
  'address_source': 'https://madloba.info/en/zugdidi/kuda-poiti/sobor-vlakhernskoi-ikony-bozhiei-materi-v-zugdidi/'},
 {'id': 'ge-zugdidi-saint-george-church',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Zugdidi',
  'name': 'Saint George Church in Zugdidi',
  'local': 'ზუგდიდის წმინდა გიორგის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://www.mematiane.ge/church.php?id=1031']},
 {'id': 'ge-zugdidi-tqaia-st-george',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Tqaia',
  'name': 'Saint George Church in Tqaia',
  'local': 'ტყაიის წმინდა გიორგის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832']},
 {'id': 'ge-zugdidi-rukhi-saint-nicholas',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Rukhi',
  'name': 'Saint Nicholas Church in Rukhi',
  'local': 'რუხის წმინდა ნიკოლოზის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832']},
 {'id': 'ge-zugdidi-skuri-nativity-christ',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Skuri',
  'name': 'Nativity of Christ Church in Skuri',
  'local': 'სქურის მაცხოვრის შობის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://www.mematiane.ge/church.php?id=1873']},
 {'id': 'ge-zugdidi-koki-st-george',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Koki',
  'name': 'Saint George Church in Koki',
  'local': 'კოკის წმინდა გიორგის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://www.mematiane.ge/church.php?id=1308']},
 {'id': 'ge-zugdidi-ganmukhuri-dormition',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Ganmukhuri',
  'name': 'Dormition of the Theotokos Church in Ganmukhuri',
  'local': 'განმუხურის ღმრთისმშობლის მიძინების ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832']},
 {'id': 'ge-zugdidi-zeda-etseri-st-george',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Zeda Etseri',
  'name': 'Saint George Church in Zeda Etseri',
  'local': 'ზედაეწერის წმინდა გიორგის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832']},
 {'id': 'ge-zugdidi-darcheli-st-george',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Darcheli',
  'name': 'Saint George Church in Darcheli',
  'local': 'დარჩელის წმინდა გიორგის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832']},
 {'id': 'ge-zugdidi-davitiani-archangels',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Davitiani',
  'name': 'Synaxis of the Archangels Church in Davitiani',
  'local': 'დავითიანის მთავარანგელოზთა დასის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832']},
 {'id': 'ge-zugdidi-anaklia-st-nicholas',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Anaklia',
  'name': 'Saint Nicholas Church in Anaklia',
  'local': 'ანაკლიის წმინდა ნიკოლოზის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://mematiane.ge/church.php?id=1303']},
 {'id': 'ge-zugdidi-kakhati-st-george',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Kakhati',
  'name': 'Saint George Church in Kakhati',
  'local': 'კახათის წმინდა გიორგის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://www.mematiane.ge/church.php?id=1102']},
 {'id': 'ge-zugdidi-nativity-theotokos',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Zugdidi',
  'name': 'Nativity of the Theotokos Church in Zugdidi',
  'local': 'ზუგდიდის ღმრთისმშობლის შობის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://mematiane.ge/church.php?id=1860']},
 {'id': 'ge-zugdidi-jvari-quick-to-hear-icon',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Jvari',
  'name': 'Quick to Hear Icon of the Mother of God Church in Jvari',
  'local': 'ჯვარის ღმრთისმშობლის ხატის "მსწრაფლშემსმენელის" ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832']},
 {'id': 'ge-zugdidi-chitatsqari-annunciation',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Chitatsqari',
  'name': 'Annunciation of the Theotokos Church in Chitatsqari',
  'local': 'ჭითაწყარის ხარების ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832']},
 {'id': 'ge-zugdidi-jvari-all-saints',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Jvari',
  'name': 'All Saints Church in Jvari',
  'local': 'ჯვარის ყოველთა წმინდანთა ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832']},
 {'id': 'ge-zugdidi-jgali-st-george',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Jgali',
  'name': 'Saint George Church in Jgali',
  'local': 'ჯგალის წმინდა გიორგის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832']},
 {'id': 'ge-zugdidi-makharia-st-george',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Makharia',
  'name': 'Saint George Church in Makharia',
  'local': 'მახარიის წმინდა გიორგის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://mematiane.ge/church.php?id=1469']},
 {'id': 'ge-zugdidi-leshamuge-nativity-christ',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Leshamuge',
  'name': 'Nativity of Christ Church in Leshamuge',
  'local': 'ლეშამუგეს მაცხოვრის შობის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832']},
 {'id': 'ge-zugdidi-muzhava-st-george',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Muzhava',
  'name': 'Saint George Church in Muzhava',
  'local': 'მუჟავის წმინდა გიორგის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832']},
 {'id': 'ge-zugdidi-chkaduashi-st-george',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Chkaduashi',
  'name': 'Saint George Church in Chkaduashi',
  'local': 'ჭკადუაშის წმინდა გიორგის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832']},
 {'id': 'ge-zugdidi-saints-peter-paul',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Zugdidi',
  'name': 'Saints Peter and Paul Church in Zugdidi',
  'local': 'ზუგდიდის წმინდა მოციქულთა თავთა პეტრესა და პავლეს ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://zugdidelebi.ge/%E1%83%96%E1%83%A3%E1%83%92%E1%83%93%E1%83%98%E1%83%93%E1%83%A8%E1%83%98-%E1%83%AC%E1%83%9B%E1%83%98%E1%83%9C%E1%83%93%E1%83%90-%E1%83%9B%E1%83%9D%E1%83%AA%E1%83%98%E1%83%A5%E1%83%A3%E1%83%9A%E1%83%94/'],
  'address': ['Konstantine Gamsakhurdia Avenue, former School No. 12 grounds',
              'Zugdidi, Georgia'],
  'address_source': 'https://mematiane.ge/product-details.php?id=10832'},
 {'id': 'ge-zugdidi-narazeni-annunciation',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Narazeni',
  'name': 'Annunciation of the Theotokos Church in Narazeni',
  'local': 'ნარაზენის ხარების ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-riqe-st-george',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Riqe',
  'name': 'Saint George Church in Riqe',
  'local': 'რიყის წმინდა გიორგის ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-etserperdi-saints-cyricus-julitta',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Etserperdi',
  'name': 'Saints Cyricus and Julitta Church in Etserperdi',
  'local': 'ეწერფერდის წმინდა კვირიკესა და ივლიტას ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-jikhaskari-annunciation',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Jikhaskari',
  'name': 'Annunciation of the Theotokos Church in Jikhaskari',
  'local': 'ჯიხაშკარის ხარების ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-ugurqeli-st-george',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Odishi',
  'name': 'Saint George of Ugurqeli Church in Odishi',
  'local': 'უგურყელის (ოდიში) წმინდა გიორგის ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-mazandara-st-nino',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Mazandara',
  'name': 'Saint Nino Church in Mazandara, Tsalenjikha',
  'local': 'მაზანდარის წმინდა ნინოს ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-lejolokhe-holy-queen-tamar',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Lejolokhe',
  'name': 'Saint Queen Tamar Church in Lejolokhe',
  'local': 'ლეჯოლოხეს წმინდა თამარ მეფის ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-obuji-archangels',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Obuji',
  'name': 'Holy Archangels Church in Obuji',
  'local': 'ობუჯის მთავარანგელოზთა ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-chkaduashi-st-nino',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Chkaduashi',
  'name': 'Saint Nino Church in Chkaduashi',
  'local': 'ჭკადუაშის წმინდა ნინოს ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-lia-st-george',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Lia',
  'name': 'Saint George Church in Lia',
  'local': 'ლიის წმინდა გიორგის ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-kolkhida-archangels',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Kolkhida',
  'name': 'Holy Archangels Church in Kolkhida',
  'local': 'კოლხიდის მთავარანგელოზთა ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-odishi-st-gabriel-confessor',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Odishi',
  'name': 'Saint Gabriel the Confessor and Fool for Christ Church in Odishi',
  'local': 'ოდიშის წმინდა გაბრიელ ბერის, აღმსარებლისა და სალოსის ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-naguru-st-george',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Naguru',
  'name': 'Saint George Church in Naguru, Sachino',
  'local': 'ნაგურუს წმინდა გიორგის ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-tsalenjikha-etseri-st-nino',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Etseri',
  'name': 'Saint Nino Church in Saapakio, Etseri',
  'local': 'წალენჯიხის ეწერის (სააფაქიო) წმინდა ნინოს ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-qulishkari-st-george-monastery',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'monastery',
  'rank': 'Monastery',
  'seat': 'Qulishkari',
  'name': 'Saint George Monastery in Qulishkari',
  'local': 'ყულიშკარის წმინდა გიორგის მამათა მონასტერი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://mematiane.ge/church.php?id=1064'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-skuri-transfiguration-monastery',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'monastery',
  'rank': 'Monastery',
  'seat': 'Skuri',
  'name': 'Transfiguration of Christ Monastery in Skuri',
  'local': 'სქურის ფერისცვალების მამათა მონასტერი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://mematiane.ge/church.php?id=1873',
              'https://mzk.ge/ge/news/90514-saukuneebis-shemdeg-skuris-matskhovris-shobis-tadzarshi-mghvdel-monazvnad-kheldaskhma-aghsrulda.html'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-didi-nedzi-st-george-monastery',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'monastery',
  'rank': 'Monastery',
  'seat': 'Didi Nedzi',
  'name': 'Saint George Monastery in Didi Nedzi',
  'local': 'დიდინეძის წმინდა გიორგის მამათა მონასტერი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-kortskheli-iveron-convent',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'monastery',
  'rank': 'Convent',
  'seat': 'Kortskheli',
  'name': 'Iveron Icon of the Mother of God Convent in Kortskheli',
  'local': 'კორცხელის ივერიის ღმრთისმშობლის ხატის დედათა მონასტერი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://szs.gov.ge/geo/static/210'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-ochane-st-nino-convent',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'monastery',
  'rank': 'Convent',
  'seat': 'Jvari',
  'name': 'Saint Nino Convent in Ochane, Jvari',
  'local': 'ოჭანეს წმინდა ნინოს დედათა მონასტერი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://mematiane.ge/church.php?id=1878'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-ochane-st-andrew',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Monastery Church',
  'seat': 'Jvari',
  'name': 'Saint Andrew the First-Called Church in Ochane, Jvari',
  'local': 'ოჭანეს ანდრია პირველწოდებულის ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832',
              'https://mematiane.ge/church.php?id=1878'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-makharia-queen-tamar-convent',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'monastery',
  'rank': 'Convent',
  'seat': 'Makharia',
  'name': 'Saint Queen Tamar Convent in Makharia',
  'local': 'მახარიის თამარ მეფის დედათა მონასტერი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-makharia-myrrhbearers',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Monastery Church',
  'seat': 'Makharia',
  'name': 'Holy Myrrhbearers Church in Makharia',
  'local': 'მახარიის მენელსაცხებლე დედათა ტაძარი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'},
 {'id': 'ge-zugdidi-gubani-convent',
  'parent': 'ge-zugdidi',
  'country': 'GE',
  'kind': 'monastery',
  'rank': 'Convent',
  'seat': 'Gubani',
  'name': 'Gubani Convent',
  'local': 'გუბანის დედათა მონასტერი',
  'sources': ['https://mematiane.ge/product-details.php?id=10832'],
  'checked': '2026-12-16'}]
ZUGDIDI_ROSTER = "https://mematiane.ge/product-details.php?id=10832"
ZUGDIDI_RANKS = {
    "Cathedral": 4,
    "Church": 37,
    "Convent": 4,
    "Monastery": 3,
    "Monastery Church": 2,
}
POTI_ROWS = [{'id': 'ge-poti-resurrection-cathedral',
  'parent': 'ge-poti',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Cathedral',
  'seat': 'Poti',
  'name': 'Cathedral of the Resurrection of Christ in Poti',
  'local': 'ფოთის მაცხოვრის ბრწყინვალე აღდგომის სახელობის საკათედრო ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mzk.ge/ge/news/90827-potshi-sakatedro-tadzris-sadzirkvlis-kurtkhevidan-120-tslis-iubile-aghinishna',
              'https://georgia.travel/ka/%E1%83%AA%E1%83%94%E1%83%9C%E1%83%A2%E1%83%A0%E1%83%98%E1%83%A1-%E1%83%A3%E1%83%91%E1%83%90%E1%83%9C%E1%83%98-%E1%83%A4%E1%83%9D%E1%83%97%E1%83%98',
              'https://georgiantravelguide.com/en/fotis-sakatedro-tadzari'],
  'address': ['შოთა რუსთაველის რკალი', 'ფოთი'],
  'address_source': 'https://georgia.travel/ka/%E1%83%AA%E1%83%94%E1%83%9C%E1%83%A2%E1%83%A0%E1%83%98%E1%83%A1-%E1%83%A3%E1%83%91%E1%83%90%E1%83%9C%E1%83%98-%E1%83%A4%E1%83%9D%E1%83%97%E1%83%98'},
 {'id': 'ge-poti-iveron-icon-island',
  'parent': 'ge-poti',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Poti',
  'name': 'Iveron Icon of the Mother of God Church in the Island District of Poti',
  'local': 'ფოთის ივერიის ყოვლადწმინდა ღვთისმშობლის ხატის სახელობის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://patriarchate.ge/news/1319',
              'https://mzk.ge/ge/news/90460-gardaitsvala-potisa-da-khobis-eparkiis-mghvdelmsakhuri-dekanozi-ioseb-khurtsilava.html']},
 {'id': 'ge-poti-st-nicholas-ninoshvili',
  'parent': 'ge-poti',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Poti',
  'name': 'Saint Nicholas Church in the Ninoshvili District of Poti',
  'local': 'ფოთის წმინდა ნიკოლოზის ტაძარი ნინოშვილის უბანში',
  'checked': '2026-12-16',
  'sources': ['https://patriarchate.ge/news/1319',
              'https://ngu.edu.ge/ka/about-university/academic-personnel/mghvdeli-svimon-bukia-staff']},
 {'id': 'ge-poti-st-gregory-theologian-monastery',
  'parent': 'ge-poti',
  'country': 'GE',
  'kind': 'monastery',
  'rank': 'Monastery',
  'seat': 'Poti',
  'name': 'Saint Gregory the Theologian Monastery in Poti',
  'local': 'ფოთის წმინდა გრიგოლ ღვთისმეტყველის სახელობის მონასტერი',
  'checked': '2026-12-16',
  'sources': ['https://mzk.ge/ge/news/90370-chekhetis-elchi-potisa-da-khobis-eparkias-etsvia/',
              'https://www.khobi.ge/index.php?id=526&lang=&slave=318']},
 {'id': 'ge-poti-nojikhevi-dormition-convent',
  'parent': 'ge-poti',
  'country': 'GE',
  'kind': 'monastery',
  'rank': 'Convent',
  'seat': 'Nojikhevi',
  'name': 'Dormition of the Theotokos Convent of Khobi in Nojikhevi',
  'local': 'ნოჯიხევის ყოვლადწმინდა ღვთისმშობლის მიძინების დედათა მონასტერი',
  'checked': '2026-12-16',
  'sources': ['https://mzk.ge/ge/news/90461-khobis-ghvtismshoblis-monastershi-tsminda-tsotne-aghmsareblis-khsenebis-dghe-aghinishna',
              'https://visit-samegrelo.ge/ka/discover/khobi-monastery',
              'https://mematiane.ge/church.php?id=1719'],
  'address': ['ნოჯიხევის გზა', 'ხობი'],
  'address_source': 'https://visit-samegrelo.ge/ka/discover/khobi-monastery'},
 {'id': 'ge-poti-pirveli-khorga-john-the-baptist-monastery',
  'parent': 'ge-poti',
  'country': 'GE',
  'kind': 'monastery',
  'rank': 'Monastery',
  'seat': 'Pirveli Khorga',
  'name': 'Saint John the Baptist Monastery in Pirveli Khorga',
  'local': 'პირველი ხორგის იოანე ნათლისმცემლის სახელობის მონასტერი',
  'checked': '2026-12-16',
  'sources': ['https://patriarchate.ge/news/1319',
              'https://matsne.gov.ge/ka/document/download/6703866/0/ge/pdf#page=14',
              'https://khorga.blogspot.com/2013/']},
 {'id': 'ge-poti-khobi-holy-trinity',
  'parent': 'ge-poti',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Khobi',
  'name': 'Holy Trinity Church in Khobi',
  'local': 'ხობის წმინდა სამების სახელობის ეკლესია',
  'checked': '2026-12-16',
  'sources': ['https://patriarchate.ge/news/1319',
              'https://georgiantravelguide.com/ka/khobis-tsm-samebis-sakhelobis-eklesia',
              'https://madloba.info/ka/khobi/kuda-poiti/tserkov-sviatoi-troitsy/']},
 {'id': 'ge-poti-sajijao-japishaqari-st-george',
  'parent': 'ge-poti',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Sajijao',
  'name': 'Saint George Church at Japishaqari Cemetery in Sajijao',
  'local': 'საჯიჯაოს ჯაპიშაქრის წმინდა გიორგის სახელობის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://patriarchate.ge/news/1319',
              'https://www.khobi.ge/index.php?id=526&lang=&slave=318'],
  'address': ['ჯაპიშაქრის სასაფლაო', 'საჯიჯაო, ხობის მუნიციპალიტეტი'],
  'address_source': 'https://patriarchate.ge/news/1319'},
 {'id': 'ge-poti-kheta-archangels',
  'parent': 'ge-poti',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Kheta',
  'name': 'Holy Archangels Church in Kheta',
  'local': 'ხეთის მთავარანგელოზთა სახელობის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://patriarchate.ge/news/1319',
              'https://www.khobi.ge/index.php?id=526&lang=&slave=318',
              'https://www.khobi.ge/index.php?id=607&slave=694'],
  'address': ['ოხვამეკარის სასაფლაო', 'ხეთა, ხობის მუნიციპალიტეტი'],
  'address_source': 'https://patriarchate.ge/news/1319'},
 {'id': 'ge-poti-khamiskuri-nativity-theotokos',
  'parent': 'ge-poti',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Khamiskuri',
  'name': 'Nativity of the Theotokos Church in Khamiskuri',
  'local': 'ხამისკურის ყოვლადწმინდა ღვთისმშობლის შობის სახელობის ეკლესია',
  'checked': '2026-12-16',
  'sources': ['https://patriarchate.ge/news/1319',
              'https://www.khobi.ge/index.php?id=526&lang=&slave=318'],
  'address': ['ნალანგერი, საქირიოს სასაფლაოსთან', 'ხამისკური, ხობის მუნიციპალიტეტი'],
  'address_source': 'https://patriarchate.ge/news/1319'},
 {'id': 'ge-poti-sagvichio-entry-theotokos',
  'parent': 'ge-poti',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Sagvichio',
  'name': 'Entry of the Theotokos into the Temple Church in Sagvichio',
  'local': 'საგვიჩიოს ღვთისმშობლის ტაძრად მიყვანების ეკლესია',
  'checked': '2026-12-16',
  'sources': ['https://patriarchate.ge/news/1319', 'https://www.khobi.ge/index.php?id=616'],
  'address': ['სასაფლაო', 'საგვიჩიო, ხობის მუნიციპალიტეტი'],
  'address_source': 'https://patriarchate.ge/news/1319'},
 {'id': 'ge-poti-chaladidi-st-nino',
  'parent': 'ge-poti',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Chaladidi',
  'name': 'Saint Nino Church in Chaladidi',
  'local': 'ჭალადიდის წმინდა ნინოს სახელობის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://patriarchate.ge/news/1319',
              'https://www.khobi.ge/index.php?id=526&lang=&slave=318',
              'https://www.khobi.ge/index.php?id=605'],
  'address': ['ცენტრი', 'ჭალადიდი, ხობის მუნიციპალიტეტი'],
  'address_source': 'https://patriarchate.ge/news/1319'},
 {'id': 'ge-poti-pirveli-maisi-entry-theotokos-monastery',
  'parent': 'ge-poti',
  'country': 'GE',
  'kind': 'monastery',
  'rank': 'Monastery',
  'seat': 'Pirveli Maisi',
  'name': 'Entry of the Theotokos into the Temple Monastery in Pirveli Maisi',
  'local': 'პირველი მაისის ყოვლადწმინდა ღვთისმშობლის ტაძრად მიყვანების მონასტერი',
  'checked': '2026-12-16',
  'sources': ['https://patriarchate.ge/news/1319',
              'https://www.khobi.ge/index.php?date=2013-08-29&month=8&news=1&year=2013',
              'https://sashonio.blogspot.com/2026/?m=1']}]
POTI_RANKS = {'Cathedral': 1, 'Church': 8, 'Monastery': 3, 'Convent': 1}
NIKORTSMINDA_ROWS = [{'id': 'ge-nikortsminda-nikortsminda-st-nicholas-cathedral',
  'parent': 'ge-nikortsminda',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Cathedral',
  'seat': 'Nikortsminda',
  'name': 'Saint Nicholas Cathedral in Nikortsminda',
  'local': 'ნიკორწმინდის წმინდა ნიკოლოზის სახელობის საკათედრო ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mzk.ge/ge/news/--88472',
              'https://georgia.travel/ka/%E1%83%9C%E1%83%98%E1%83%99%E1%83%9D%E1%83%A0%E1%83%AC%E1%83%9B%E1%83%98%E1%83%9C%E1%83%93%E1%83%98%E1%83%A1-%E1%83%A1%E1%83%90%E1%83%99%E1%83%90%E1%83%97%E1%83%94%E1%83%93%E1%83%A0%E1%83%9D-%E1%83%A2%E1%83%90%E1%83%AB%E1%83%90%E1%83%A0%E1%83%98',
              'https://mematiane.ge/church.php?id=1539']},
 {'id': 'ge-nikortsminda-ambrolauri-iveron-cathedral',
  'parent': 'ge-nikortsminda',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Cathedral',
  'seat': 'Ambrolauri',
  'name': 'Cathedral of the Iveron Icon of the Mother of God in Ambrolauri',
  'local': 'ამბროლაურის ივერიის ყოვლადწმინდა ღვთისმშობლის ხატის სახელობის საკათედრო ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mzk.ge/ge/news/88864-nikortsmindelma-episkoposma-vakhtangma-eparkiis-sasuliero-pirebi-daajildova',
              'https://madloba.info/ka/ambrolauri/kuda-poiti/iveria-icon-church-ambrolauri/']},
 {'id': 'ge-nikortsminda-chrebalo-st-nicholas',
  'parent': 'ge-nikortsminda',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Chrebalo',
  'name': 'Saint Nicholas Church in Chrebalo',
  'local': 'ჭრებალოს წმინდა ნიკოლოზის სახელობის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mzk.ge/ge/news/88864-nikortsmindelma-episkoposma-vakhtangma-eparkiis-sasuliero-pirebi-daajildova']},
 {'id': 'ge-nikortsminda-utsera-st-george-monastery',
  'parent': 'ge-nikortsminda',
  'country': 'GE',
  'kind': 'monastery',
  'rank': 'Monastery',
  'seat': 'Utsera',
  'name': 'Saint George Monastery in Utsera',
  'local': 'უწერის წმინდა გიორგის სახელობის მამათა მონასტერი',
  'checked': '2026-12-16',
  'sources': ['https://mzk.ge/ge/news/88864-nikortsmindelma-episkoposma-vakhtangma-eparkiis-sasuliero-pirebi-daajildova']},
 {'id': 'ge-nikortsminda-tsesi-barakoni-dormition',
  'parent': 'ge-nikortsminda',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Tsesi',
  'name': 'Barakoni Church of the Dormition of the Mother of God',
  'local': 'ბარაკონის ღვთისმშობლის მიძინების სახელობის ტაძარი',
  'checked': '2026-12-16',
  'sources': ['https://mzk.ge/ge/news/90564-mariamobis-dghesastsaulze-episkoposi-vakhtangi-sadghesastsaulo-liturgias-aghavlens',
              'https://imedinews.ge/ge/regioni/450867/mariamoba-rachashi--sadgesastsaulo-liturgia-barakonis-tadzarshi-da-khelisuplebis-pirveli-pirebis-milotsva-qronikis-reportaji',
              'https://explore-georgia.ge/ka/adgilebi/barakonis-ghvtismshoblis-tadzari']},
 {'id': 'ge-nikortsminda-mravaldzali-st-george',
  'parent': 'ge-nikortsminda',
  'country': 'GE',
  'kind': 'parish',
  'rank': 'Church',
  'seat': 'Mravaldzali',
  'name': 'Saint George Church in Mravaldzali',
  'local': 'მრავალძალის წმინდა გიორგის ეკლესია',
  'checked': '2026-12-16',
  'sources': ['https://explore-georgia.ge/ka/adgilebi/mravaldzalis-tsminda-giorgis-eklesia',
              'https://spnews.io/ka/news/shalva-papuashvili-morwmuneebs-aghdgomis-brwyinvale-dghesaswauls-rachidan-ulocavs-41688',
              'https://oni.gov.ge/%E1%83%9D%E1%83%9C%E1%83%98%E1%83%A1-%E1%83%A6%E1%83%98%E1%83%A0%E1%83%A1%E1%83%A8%E1%83%94%E1%83%A1%E1%83%90%E1%83%9C%E1%83%98%E1%83%A8%E1%83%9C%E1%83%90%E1%83%9D%E1%83%91%E1%83%94%E1%83%91%E1%83%98/amp/']}]
NIKORTSMINDA_RANKS = {'Cathedral': 2, 'Church': 3, 'Monastery': 1}
EPARCHY_ROWS = {
    "ge-nikortsminda": (NIKORTSMINDA_ROWS, NIKORTSMINDA_RANKS),
    "ge-zugdidi": (ZUGDIDI_ROWS, ZUGDIDI_RANKS),
    "ge-poti": (POTI_ROWS, POTI_RANKS),
}
ALL_ROWS = ROWS + [row for sources, _ in EPARCHY_ROWS.values() for row in sources]
ENGLISH_NAMES = {row["id"]: row["name"] for row in ALL_ROWS}
ENGLISH_SEATS = {
    row["seat"]: row["seat"] for row in ALL_ROWS if row.get("seat")
}
FORBIDDEN_PUNCTUATION = re.compile(r"[\u2013\u2014]")


def walk_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            for text in walk_strings(item):
                yield text
    elif isinstance(value, dict):
        for item in value.values():
            for text in walk_strings(item):
                yield text


def clean(source):
    row = {
        key: value for key, value in source.items()
        if value not in (None, "", [])
    }
    row.setdefault("checked", CHECKED)
    sources = list(row.get("sources") or [])
    if row.get("parent") == "ge-kutaisi" and sources != [KUTAISI_ROSTER]:
        raise ValueError("%s carries an unapproved source" % row.get("id"))
    if row.get("parent") == "ge-zugdidi" and (
            not 1 <= len(sources) <= 3
            or not all(source.startswith("https://") for source in sources)
            or ZUGDIDI_ROSTER not in [source.split("#", 1)[0] for source in sources]):
        raise ValueError("%s lacks evidence from the diocesan roster" % row.get("id"))
    row["sources"] = sources
    row["cite"] = list(sources)
    return row


def validate_ledger():
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    if ledger.get("v") != 1 or ledger.get("countries") != ["GE"]:
        raise ValueError("Georgia candidate ledger metadata drifted")
    summary = ledger.get("published_summary") or {}
    expected = {"ge-kutaisi": EXPECTED_COUNT}
    expected.update({parent: sum(ranks.values())
                     for parent, (_, ranks) in EPARCHY_ROWS.items()})
    if any(summary.get(parent) != count for parent, count in expected.items()):
        raise ValueError("Georgia candidate ledger count drifted")
    held = {
        item.get("candidate_id") for item in ledger.get("candidates") or []
    }
    if held != {
        "ge-kutaisi-source-row-46-typeless",
        "ge-kutaisi-source-row-98-duplicate",
        "ge-national-complete-body-roster",
    }:
        raise ValueError("Georgia candidate ledger holdings drifted")
    return ledger


def build():
    rows = []
    seen = {"ge-kutaisi"}
    rank_counts = {}
    kind_counts = {}
    local_seen = set()
    for source in ROWS:
        row = clean(source)
        row_id = row.get("id")
        if not row_id or row_id in seen:
            raise ValueError("duplicate or missing id: %s" % row_id)
        if row.get("parent") != "ge-kutaisi":
            raise ValueError("%s hangs off an unexpected parent" % row_id)
        if row.get("country") != "GE":
            raise ValueError("%s carries the wrong country" % row_id)
        if row.get("kind") not in {"parish", "monastery"}:
            raise ValueError("%s carries an unsupported kind" % row_id)
        if row.get("rank") not in EXPECTED_RANKS:
            raise ValueError("%s carries an unsupported rank" % row_id)
        if not row.get("name") or not row.get("local"):
            raise ValueError("%s lacks a usable English or local name" % row_id)
        if any("\u10a0" <= char <= "\u10ff" for char in row["name"]):
            raise ValueError("%s carries Georgian text in its English name" % row_id)
        if not any("\u10a0" <= char <= "\u10ff" for char in row["local"]):
            raise ValueError("%s does not preserve the Georgian source name" % row_id)
        if row["local"] in local_seen:
            raise ValueError("%s repeats a published local source line" % row_id)
        if row.get("site") or row.get("emails") or row.get("phones"):
            raise ValueError("%s invents body-level contact data" % row_id)
        if any(FORBIDDEN_PUNCTUATION.search(text)
               for text in walk_strings(row)):
            raise ValueError("%s contains forbidden dash punctuation" % row_id)
        seen.add(row_id)
        local_seen.add(row["local"])
        rank_counts[row["rank"]] = rank_counts.get(row["rank"], 0) + 1
        kind_counts[row["kind"]] = kind_counts.get(row["kind"], 0) + 1
        rows.append(row)
    if len(rows) != EXPECTED_COUNT:
        raise ValueError("expected %d bodies, found %d" %
                         (EXPECTED_COUNT, len(rows)))
    if rank_counts != EXPECTED_RANKS:
        raise ValueError("Georgia rank counts drifted: %r" % rank_counts)
    if kind_counts != EXPECTED_KINDS:
        raise ValueError("Georgia kind counts drifted: %r" % kind_counts)
    branches = {"ge-kutaisi": rows}
    for parent, (sources, ranks) in EPARCHY_ROWS.items():
        branches[parent] = build_eparchy(parent, sources, ranks, seen)
    validate_ledger()
    return {
        parent: {"v": 1, "parent": parent, "country": "GE", "rows": entries}
        for parent, entries in branches.items()
    }


def build_eparchy(parent, sources, ranks, seen):
    rows = [clean(source) for source in sources]
    for row in rows:
        row_id = row["id"]
        if not row_id or row_id in seen or row["parent"] != parent or row["country"] != "GE":
            raise ValueError("%s has an invalid identity under %s" % (row_id, parent))
        if not row["name"] or not any("\u10a0" <= char <= "\u10ff" for char in row["local"]):
            raise ValueError("%s lacks the published Georgian name" % row_id)
        if row["kind"] not in {"parish", "monastery"}:
            raise ValueError("%s carries an unsupported kind" % row_id)
        if not 1 <= len(row["sources"]) <= 3 or not all(
                source.startswith("https://") for source in row["sources"]):
            raise ValueError("%s lacks an eparchial or locality source" % row_id)
        if any(FORBIDDEN_PUNCTUATION.search(value) for value in walk_strings(row)):
            raise ValueError("%s contains forbidden dash punctuation" % row_id)
        seen.add(row_id)
    if Counter(row["rank"] for row in rows) != ranks:
        raise ValueError("%s roster does not match the documented ranks" % parent)
    if len({row["local"] for row in rows}) != len(rows):
        raise ValueError("%s roster repeats a local source name" % parent)
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    payloads = build()
    if args.dump:
        print(json.dumps(payloads, ensure_ascii=False, indent=2))
    if args.check or not args.dump:
        print(
            "Georgia: %d bodies across %d eparchies"
            % (sum(len(payload["rows"]) for payload in payloads.values()), len(payloads))
        )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        raise SystemExit(1)
