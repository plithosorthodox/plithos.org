#!/usr/bin/env python3
"""Independent official catalogue snapshot for the Metropolis of Patras.

The regional table and the churches and monasteries lists have different scopes.
Source conflicts and held records are in the accompanying candidate ledger.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import html
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

PARENT = "gr-patrai"
ROSTER = "https://www.i-m-patron.gr/ieroi-naoi"
MONASTERIES = "https://www.i-m-patron.gr/ieres-mones"
REGIONS = "https://www.i-m-patron.gr/arxieratikes-perifereies"
LEDGER = Path(__file__).resolve().parent / "directory_candidates" / "patrai_country.json"
ROWS = json.loads(r'''[
  {
    "id": "gr-patrai-4658",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Metropolitan Cathedral",
    "name": "Evangelistria Metropolitan Cathedral, Patras",
    "local": "Ι.Ν. Ευαγγελιστρίας Πατρών (Μητροπολιτικός)",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4658&detail4337=1",
      "https://evangelistriapatras.gr"
    ],
    "checked": "2026-11-28",
    "dedication": "Ευαγγελισμός της Θεοτόκου",
    "phones": [
      "2610273752"
    ],
    "emails": [
      "evaggelismospatras@gmail.com"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4658&detail4337=1"
    ],
    "contact_checked": "2026-11-28",
    "site": "https://evangelistriapatras.gr",
    "address": [
      "Μαιζώνος 103, 26 221, Πάτρα"
    ],
    "founded": "Ὁ Ναός θεμελιώθηκε τό ἔτος 1842 καί ἐγκαινιάστηκε τό 1846 ἀπό τόν Μητροπολίτη Πατρῶν Γρηγόριο Γ΄ τόν Δενδρινό."
  },
  {
    "id": "gr-patrai-4659",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Andrew Parish Church, Patras (New Church)",
    "local": "Ι.Ν. Αγίου Ανδρέου (Νέος)",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4659&detail4337=1",
      "https://www.agiosandreas.gr/"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Απόστολος Ανδρέας",
    "phones": [
      "2610330644"
    ],
    "emails": [
      "info@agiosandreas.gr"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4659&detail4337=1"
    ],
    "contact_checked": "2026-11-28",
    "site": "https://www.agiosandreas.gr/"
  },
  {
    "id": "gr-patrai-5383",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Church",
    "name": "Saint Andrew Church, Patras (Old Church)",
    "local": "Ι.Ν. Αγίου Ανδρέου (Παλαιός)",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5383&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Απόστολος Ανδρέας"
  },
  {
    "id": "gr-patrai-4706",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Panagia Pantanassa Parish Church, Patras",
    "local": "Ι.Ν. Παντανάσσης",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4706&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Γενέθλιον της Θεοτόκου",
    "phones": [
      "2610273645"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4706&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4707",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Christ Pantokrator Parish Church, Patras",
    "local": "Ι.Ν. Παντοκράτορος",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4707&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Μεταμόρφωση του Σωτήρος",
    "phones": [
      "2610279454"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4707&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4685",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nicholas Church, Patras",
    "local": "Ι.Ν. Αγίου Νικολάου Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4685&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος"
  },
  {
    "id": "gr-patrai-4691",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Sophia Parish Church, Patras",
    "local": "Ι.Ν. Αγίας Σοφίας",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4691&detail4337=1",
      "https://agiasofiapatron.blogspot.com/"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Σοφία",
    "phones": [
      "2610420951"
    ],
    "emails": [
      "agiasofiapatron@gmail.com"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4691&detail4337=1"
    ],
    "contact_checked": "2026-11-28",
    "site": "https://agiasofiapatron.blogspot.com/"
  },
  {
    "id": "gr-patrai-5402",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Athanasius Parish Church, Patras",
    "local": "Ι.Ν. Αγίου Αθανασίου Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5402&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Αθανάσιος"
  },
  {
    "id": "gr-patrai-5517",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Holy Myrrhbearers Parish Chapel, Patras",
    "local": "Ιερός Ναός Αγίων Μυροφόρων",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5517&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιες Μυροφόρες"
  },
  {
    "id": "gr-patrai-5515",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Transfiguration of the Saviour Church, Eglykada, Patras",
    "local": "Ι.Ν. Μεταμορφώσεως Σωτήρος Εγλυκάδας",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5515&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Μεταμόρφωση του Σωτήρος",
    "founded": "Ο νέος ναός θεμελιώθηκε στις 3/5/1973 και εγκαινιάσθηκε στις 27/10/1974 από τον αείμνηστο Μητροπολίτη Πατρών κυρό Νικόδημο."
  },
  {
    "id": "gr-patrai-5460",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Paraskevi Historic Church, Rakita",
    "local": "Ι.Ν. Αγίας Παρασκευής Ρακίτας (Ιστορικός)",
    "seat": "Rakita",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5460&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Παρασκευή"
  },
  {
    "id": "gr-patrai-5459",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Paraskevi New Church, Rakita",
    "local": "Ι.Ν. Αγίας Παρασκευής Ρακίτας (Νέος)",
    "seat": "Rakita",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5459&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Παρασκευή"
  },
  {
    "id": "gr-patrai-5441",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Barbara Parish Church, Neos Erineos",
    "local": "Ι.Ν. Αγίας Βαρβάρας Νέου Ερινεού",
    "seat": "Neos Erineos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5441&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Βαρβάρα"
  },
  {
    "id": "gr-patrai-5438",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Church",
    "name": "Saint John the Forerunner Church, Chrysopigi",
    "local": "Ι.Ν. Αγίου Ιωάννου Προδρόμου Χρυσοπηγής",
    "seat": "Chrysopigi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5438&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Ιωάννης ο Πρόδρομος"
  },
  {
    "id": "gr-patrai-5437",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Alexios Parish Church, Ovrya",
    "local": "Ι.Ν. Αγίου Αλεξίου Φιλοθέης Πατρών",
    "seat": "Ovrya",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5437&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Αλέξιος"
  },
  {
    "id": "gr-patrai-5430",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Church",
    "name": "Saint Demetrius Church, Petrochori",
    "local": "Ι.Ν. Αγίου Δημητρίου Μπάδα (Βυζαντινή εκκλησία)",
    "seat": "Petrochori",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5430&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Δημήτριος"
  },
  {
    "id": "gr-patrai-5582",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Demetrius Parish Church, Lakkopetra",
    "local": "Ι.Ν. Αγίου Δημητρίου Λακκόπετρας",
    "seat": "Lakkopetra",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5582&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Δημήτριος"
  },
  {
    "id": "gr-patrai-5427",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Brotherhood Church",
    "name": "Saint Andrew Church of the Orthodox Mission, Patras",
    "local": "Ι.Ν. Αγίου Ανδρέα Ορθοδόξου Ιεραποστολής \"Ο Πρωτόκλητος\"",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5427&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Απόστολος Ανδρέας"
  },
  {
    "id": "gr-patrai-5413",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Brotherhood Church",
    "name": "Saint Milos Brotherhood Church, Patras",
    "local": "Ι.Ν. Αγίου Μίλου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5413&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Μίλος",
    "phones": [
      "2610431942"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5413&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-5403",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Country Chapel",
    "name": "Saints Constantine and Helen Country Chapel, Lampiri",
    "local": "Ι.Ν. Αγίου Κωνσταντίνου & Ελένης Λαμπιρίου",
    "seat": "Lampiri",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5403&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Κωνσταντίνος & Ελένη"
  },
  {
    "id": "gr-patrai-5377",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Church",
    "name": "Holy Trinity Church, Zarouchleika, Patras",
    "local": "Ι.Ν. Αγίας Τριάδας Ζαρουχλέικων Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5377&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Τριάδα"
  },
  {
    "id": "gr-patrai-5376",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saints Peter and Paul Parish Church, Patras",
    "local": "Ι.Ν. Αγίων Πρωτοκορυφαίων Αποστόλων Πέτρου & Παύλου Μύλων Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5376&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Απόστολοι Πέτρος & Παύλος"
  },
  {
    "id": "gr-patrai-5372",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Church",
    "name": "Saint Vlasios Church, Alepochori",
    "local": "Ι.Ν. Αγίου Βλασσίου Αλεποχωρίου",
    "seat": "Alepochori",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5372&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Βλασσιος"
  },
  {
    "id": "gr-patrai-5365",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Church",
    "name": "Prophet Elijah Church, Mataragka",
    "local": "Ι.Ν. Προφήτη Ηλία Ματαράγκα",
    "seat": "Mataragka",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5365&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Προφήτης Ηλίας"
  },
  {
    "id": "gr-patrai-4852",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Institutional Church",
    "name": "Panagia Voitheia Church at the University Hospital of Patras, Rio",
    "local": "Ι.Ν. Παναγίας Βοήθειας Πανεπιστημιακού Νοσοκομείου Πατρών",
    "seat": "Rio",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4852&detail4337=1",
      "https://panagia-i-voitheia.webnode.gr/"
    ],
    "checked": "2026-11-28",
    "dedication": "Παναγία η Βοήθεια",
    "phones": [
      "2610999808",
      "2610999701"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4852&detail4337=1"
    ],
    "contact_checked": "2026-11-28",
    "site": "https://panagia-i-voitheia.webnode.gr/"
  },
  {
    "id": "gr-patrai-5362",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Country Chapel",
    "name": "Saint John the Forerunner Country Chapel, Elaiochori",
    "local": "I.N. Τιμίου Προδρόμου Ελαιοχωρίου",
    "seat": "Elaiochori",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5362&detail4337=1"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4851",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Institutional Church",
    "name": "Saint Charalambos Church at Saint Andrew Hospital, Patras",
    "local": "Ι.Ν. Αγίου Χαραλάμπους Νοσοκομείου Αγίου Ανδρέα Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4851&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Χαράλαμπος",
    "phones": [
      "6948623158"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4851&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-5359",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Trinity Parish Church, Ano Velitses",
    "local": "Ι.Ν. Αγίας Τριάδας Άνω Βελιτσών",
    "seat": "Ano Velitses",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5359&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Τριάδα"
  },
  {
    "id": "gr-patrai-4853",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Institutional Church",
    "name": "Three Hierarchs Church at the University of Patras, Rio",
    "local": "Ι.Ν. Τριών Ιεραρχών Πανεπιστημίου Πατρών",
    "seat": "Rio",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4853&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Τρεις Ιεράρχες",
    "phones": [
      "2610997649"
    ],
    "emails": [
      "inaos@upatras.gr"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4853&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-5358",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Church",
    "name": "Nativity of the Theotokos Church, Petas",
    "local": "Ι.Ν. Γενεσίου της Θεοτόκου Φιλοκαλίου (Πέττα)",
    "seat": "Petas",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5358&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Γενέθλιον της Θεοτόκου"
  },
  {
    "id": "gr-patrai-4854",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Institutional Church",
    "name": "Three Hierarchs Church at the University of the Peloponnese, Patras",
    "local": "Ι.Ν. Τριών Ιεραρχών Πανεπιστημίου Πελοποννήσου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4854&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Τρεις Ιεράρχες",
    "phones": [
      "6945516800"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4854&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-5357",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Church",
    "name": "Saints Peter and Paul Church, Fragka",
    "local": "Ι.Ν. Αγίων Πρωτοκορυφαίων Αποστόλων Πέτρου & Παύλου Φράγκα",
    "seat": "Fragka",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5357&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Απόστολοι Πέτρος & Παύλος"
  },
  {
    "id": "gr-patrai-4850",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Institutional Church",
    "name": "Saints Constantine and Helen Church at the Konstantopouleio Nursing Home, Patras",
    "local": "Ι.Ν. Αγ. Κωνστανστίνου & Ελένης Κωνσταντοπούλειου Ευγηρείου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4850&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Κωνσταντίνος & Ελένη",
    "phones": [
      "2610221041"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4850&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4842",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Cemetery Church",
    "name": "Holy Angels Church at the First Municipal Cemetery, Patras",
    "local": "Ι.Ν. Αγίων Αγγέλων Α' Δημοτικού Κοιμητηρίου Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4842&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Άγγελοι",
    "phones": [
      "2610422089"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4842&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-5519",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Institutional Church",
    "name": "Saints Paul and Sophia Church at the Karamandaneio Children's Hospital, Patras",
    "local": "I.N. Αγίου Αποστόλου Παύλου & Αγίας Σοφίας Καραμανδάνειου Νοσοκομείου Παίδων Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5519&detail4337=1"
    ],
    "checked": "2026-11-28",
    "founded": "Ο Ναός ιδρύθηκε το 2003 και είναι δωρεά της οικογένειας Παύλου και Σοφίας Πέττα."
  },
  {
    "id": "gr-patrai-5340",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Church",
    "name": "Saint Cyril of Alexandria Church, Patras",
    "local": "Άγιος Κύριλλος Παλαιού Πτωχοκομείου Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5340&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Κύριλλος Αλεξανδρείας"
  },
  {
    "id": "gr-patrai-4849",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Institutional Church",
    "name": "Saint Eleutherios Prison Church, Patras",
    "local": "Ι.Ν. Αγίου Ελευθερίου Καταστήματος Κρατήσεως Πατρών (Φυλακές Αγ. Στεφάνου)",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4849&detail4337=1"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4843",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Cemetery Church",
    "name": "Saint Menas Cemetery Church, Patras",
    "local": "Ι.Ν. Αγίου Μηνά Β' Δημοτικού Κοιμητηρίου Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4843&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Μηνάς",
    "phones": [
      "2610521020"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4843&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-5328",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Catherine Parish Chapel, Patras",
    "local": "Ι.Ν. Αγίας Αικατερίνης Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5328&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Αικατερίνη"
  },
  {
    "id": "gr-patrai-4848",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Institutional Church",
    "name": "Saint Euphrosyne Church at the Incurables Home, Patras",
    "local": "Ι.Ν. Αγίας Ευφροσύνης Ασύλου Ανιάτων Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4848&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Ευφροσύνη",
    "phones": [
      "2610226145"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4848&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-5317",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Paisios Parish Chapel, Patras",
    "local": "Ι.Ν. Αγίου Παϊσίου του Αγιορείτου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5317&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Παΐσιος"
  },
  {
    "id": "gr-patrai-5605",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Cemetery Church",
    "name": "Saint John the Theologian Cemetery Church, Agios Vasileios",
    "local": "Ι.Ν. Αγίου Ιωάννου Θεολόγου κοιμητηρίου Αγίου Βασιλείου",
    "seat": "Agios Vasileios",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5605&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Ιωάννης ο Θεολόγος"
  },
  {
    "id": "gr-patrai-5302",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Country Chapel",
    "name": "Saint Andrew Country Chapel, Leontio",
    "local": "Ι.Ν. Αγίου Ανδρέα Λεοντίου (\"Πάτημα\" του Αγίου Αποστόλου)",
    "seat": "Leontio",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5302&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Απόστολος Ανδρέας"
  },
  {
    "id": "gr-patrai-5120",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Christopher Parish Church, Rio",
    "local": "I.N. Αγίου Χριστοφόρου Ρίου",
    "seat": "Rio",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5120&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Χριστοφόρος"
  },
  {
    "id": "gr-patrai-5116",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Church",
    "name": "Dormition of the Theotokos Church, Platanovrysi",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Πλατανόβρυσης (Μέντζαινα)",
    "seat": "Platanovrysi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5116&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου"
  },
  {
    "id": "gr-patrai-5114",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Church",
    "name": "Holy Cross Church, Kato Achaia",
    "local": "I.N. Τιμίου Σταυρού Κάτω Αχαΐας",
    "seat": "Kato Achaia",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5114&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Τίμιος Σταυρός"
  },
  {
    "id": "gr-patrai-5058",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Holy Fathers of the First Ecumenical Council Parish Chapel, Patras",
    "local": "I.N. Αγίων Πατέρων Α' Οικουμενικής Συνόδου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=5058&detail4337=1"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4928",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Presentation of the Theotokos Parish Chapel, Patras",
    "local": "Ι.Ν. Εισοδίων της Θεοτόκου Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4928&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Εισόδια της Υπεραγίας Θεοτόκου"
  },
  {
    "id": "gr-patrai-4861",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Church",
    "name": "Saint Paraskevi Church, Platani",
    "local": "Ι.Ν. Αγίας Παρασκευής (Πλατάνι)",
    "seat": "Platani",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4861&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Παρασκευή"
  },
  {
    "id": "gr-patrai-4860",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Country Chapel",
    "name": "Life-Giving Spring Country Chapel, Ziria",
    "local": "I.N. Ζωοδόχου Πηγής Ζήριας (Παναγοπούλα)",
    "seat": "Ziria",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4860&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Ζωοδόχος Πηγή"
  },
  {
    "id": "gr-patrai-4847",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Metropolitan Chapel",
    "name": "Holy Cross Metropolitan Chapel, Patras",
    "local": "Ι.Ν. Τιμίου Σταυρού Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4847&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Τίμιος Σταυρός"
  },
  {
    "id": "gr-patrai-4846",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Metropolitan Chapel",
    "name": "Saint Nicholas Church, Lefka, Patras",
    "local": "Ι.Ν. Αγίου Νικολάου Λεύκας",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4846&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος"
  },
  {
    "id": "gr-patrai-4845",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Metropolitan Chapel",
    "name": "Panagia Axion Estin Metropolitan Chapel, Patras",
    "local": "Ι.Ν. Παναγίας \"Άξιον Εστί\"",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4845&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Παναγία \"Άξιον Εστί\"",
    "phones": [
      "2610222781"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4845&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4844",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Metropolitan Chapel",
    "name": "Saint John the Theologian Metropolitan Chapel, Patras",
    "local": "Ι.Ν. Αγίου Ιωάννου Θεολόγου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4844&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Ιωάννης ο Θεολόγος"
  },
  {
    "id": "gr-patrai-4841",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nicholas Parish Church, Charaygi",
    "local": "Ι.Ν. Αγίου Νικολαου Χαραυγής",
    "seat": "Charaygi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4841&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος",
    "phones": [
      "2693091359"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4841&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4840",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Demetrius Parish Church, Chaikali",
    "local": "Ι.Ν. Αγίου Δημητρίου Χαϊκαλίου",
    "seat": "Chaikali",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4840&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Δημήτριος"
  },
  {
    "id": "gr-patrai-4839",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Theodores Parish Church, Fostaina",
    "local": "Ι.Ν. Αγίων Θεοδώρων Φώσταινας",
    "seat": "Fostaina",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4839&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Θεόδωροι",
    "phones": [
      "2610522270"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4839&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4838",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint John the Forerunner Parish Church, Flokas",
    "local": "Ι.Ν. Αγ. Ιωάννου Προδρόμου Φλώκας",
    "seat": "Flokas",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4838&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Ιωάννης ο Πρόδρομος",
    "phones": [
      "2693092116"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4838&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4837",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nicholas Parish Church, Ano Soydenaiika",
    "local": "Ι.Ν. Αγίου Νικολάου Άνω Σουδενέικων",
    "seat": "Ano Soydenaiika",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4837&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος",
    "phones": [
      "2693061074"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4837&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4836",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Archangels Parish Church, Santomeri",
    "local": "Ι.Ν. Ταξιαρχών Σαντομερίου",
    "seat": "Santomeri",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4836&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Παμμέγιστοι Ταξιάρχες"
  },
  {
    "id": "gr-patrai-4835",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Demetrius Parish Church, Portes",
    "local": "Ι.Ν. Αγίου Δημητρίου Πορτών",
    "seat": "Portes",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4835&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Δημήτριος"
  },
  {
    "id": "gr-patrai-4834",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Life-Giving Spring Parish Church, Pigadia Olenias (tzailo)",
    "local": "Ι.Ν. Ζωοδόχου Πηγής Πηγαδίων (Τζαΐλου)",
    "seat": "Pigadia Olenias (tzailo)",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4834&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Ζωοδόχος Πηγή"
  },
  {
    "id": "gr-patrai-4833",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nicholas Parish Church, Peristera",
    "local": "Ι.Ν. Αγίου Νικολάου Περιστέρας",
    "seat": "Peristera",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4833&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος"
  },
  {
    "id": "gr-patrai-4832",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nicholas Parish Church, Mitopoli",
    "local": "Ι.Ν. Αγίου Νικολάου Μιτοπόλεως",
    "seat": "Mitopoli",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4832&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος"
  },
  {
    "id": "gr-patrai-4831",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Basil the Great Parish Church, Mazaraki (ano)",
    "local": "Ι.Ν. Αγίου Βασιλείου Μαζαρακίου",
    "seat": "Mazaraki (ano)",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4831&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Βασίλειος ο Μέγας",
    "phones": [
      "2693091391"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4831&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4830",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Gregory the Theologian Parish Church, Loysika",
    "local": "Ι.Ν. Αγ. Γρηγορίου Θεολόγου Λουσικών",
    "seat": "Loysika",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4830&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γρηγόριος ο Θεολόγος",
    "phones": [
      "2693061041"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4830&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4829",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nicholas Parish Church, Krali",
    "local": "Ι.Ν. Αγίου Νικολάου Κράλιου",
    "seat": "Krali",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4829&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος"
  },
  {
    "id": "gr-patrai-4828",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Athanasius Parish Church, Achaiko",
    "local": "Ι.Ν. Αγίου Αθανασίου Αχαϊκού",
    "seat": "Achaiko",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4828&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Αθανάσιος",
    "phones": [
      "2610527358"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4828&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4827",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Demetrius Parish Church, Arla",
    "local": "Ι.Ν. Αγίου Δημητρίου Άρλας",
    "seat": "Arla",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4827&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Δημήτριος"
  },
  {
    "id": "gr-patrai-4826",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Archangels Parish Church, Chrysopigi",
    "local": "Ι.Ν. Παμμεγίστων Ταξιαρχών Χρυσοπηγής",
    "seat": "Chrysopigi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4826&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Παμμέγιστοι Ταξιάρχες"
  },
  {
    "id": "gr-patrai-4825",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Chalandritsa",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Χαλανδρίτσας",
    "seat": "Chalandritsa",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4825&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου",
    "phones": [
      "2694022226"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4825&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4824",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Athanasius Parish Church, Chalandritsa",
    "local": "Ι.Ν. Αγίου Αθανασίου Χαλανδρίτσας",
    "seat": "Chalandritsa",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4824&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Αθανάσιος",
    "phones": [
      "2694022259"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4824&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4823",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Presentation of the Theotokos Parish Church, Fares",
    "local": "Ι.Ν. Εισοδίων της Θεοτόκου Φαρρών",
    "seat": "Fares",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4823&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Εισόδια της Υπεραγίας Θεοτόκου"
  },
  {
    "id": "gr-patrai-4822",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Demetrius Parish Church, Starochori",
    "local": "Ι.Ν. Αγίου Δημητρίου Σταροχωρίου",
    "seat": "Starochori",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4822&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Δημήτριος",
    "phones": [
      "2694071398"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4822&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4821",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Demetrius Parish Church, Rodia Farron",
    "local": "Ι.Ν. Αγίου Δημητρίου Ροδιάς",
    "seat": "Rodia Farron",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4821&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Δημήτριος"
  },
  {
    "id": "gr-patrai-4820",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Archangels Parish Church, Platanos Farron",
    "local": "Ι.Ν. Παμμεγίστων ταξιαρχών Πλατάνου",
    "seat": "Platanos Farron",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4820&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Παμμέγιστοι Ταξιάρχες"
  },
  {
    "id": "gr-patrai-4818",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nicholas Parish Church, Moiralio",
    "local": "Ι.Ν. Αγίου Νικολάου Μοιραλίου",
    "seat": "Moiralio",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4818&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος"
  },
  {
    "id": "gr-patrai-4817",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Prophet Elijah Parish Church, Leontio",
    "local": "Ι.Ν. Προφήτου Ηλιού Λεοντίου",
    "seat": "Leontio",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4817&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Προφήτης Ηλίας"
  },
  {
    "id": "gr-patrai-4816",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Archangels Parish Church, Lakkomata",
    "local": "Ι.Ν. Παμμεγίστων Ταξιαρχών Λακκωμάτων",
    "seat": "Lakkomata",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4816&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Παμμέγιστοι Ταξιάρχες",
    "phones": [
      "2693024578"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4816&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4815",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Kydonies",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Κυδωνιών",
    "seat": "Kydonies",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4815&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου"
  },
  {
    "id": "gr-patrai-4814",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saints Constantine and Helen Parish Church, Neo Kompigadi",
    "local": "Ι.Ν. Αγ. Κωνσταντίνου & Ελένης Κομπηγαδίου",
    "seat": "Neo Kompigadi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4814&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Κωνσταντίνος & Ελένη",
    "phones": [
      "2694022274"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4814&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4813",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nicholas Parish Church, Katarraktis",
    "local": "Ι.Ν. Αγίου Νικολάου Καταρράκτη",
    "seat": "Katarraktis",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4813&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος",
    "phones": [
      "2610640836"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4813&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4812",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Parish Church, Kaloysi",
    "local": "Ι.Ν. Αγίου Γεωργίου Καλουσίου",
    "seat": "Kaloysi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4812&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεώργιος"
  },
  {
    "id": "gr-patrai-4811",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Athanasius Parish Church, Kalanos",
    "local": "Ι.Ν. Αγίου Αθανασίου Καλάνου",
    "seat": "Kalanos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4811&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Αθανάσιος"
  },
  {
    "id": "gr-patrai-4810",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Charalambos Parish Church, Kalanistra",
    "local": "Ι.Ν. Αγίου Χαραλάμπους Καλάνιστρας",
    "seat": "Kalanistra",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4810&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Χαράλαμπος"
  },
  {
    "id": "gr-patrai-4809",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Demetrius Parish Church, Isoma",
    "local": "Ι.Ν. Αγίου Δημητρίου Ισώματος",
    "seat": "Isoma",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4809&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Δημήτριος"
  },
  {
    "id": "gr-patrai-4808",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Elliniko",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Ελληνικού",
    "seat": "Elliniko",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4808&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου"
  },
  {
    "id": "gr-patrai-4807",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Prophet Elijah Parish Church, Demesticha",
    "local": "Ι.Ν. Προφήτου Ηλιού Δεμέστιχα",
    "seat": "Demesticha",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4807&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Προφήτης Ηλίας"
  },
  {
    "id": "gr-patrai-4806",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Parish Church, Vasiliko",
    "local": "Ι.Ν. Αγίου Γεωργίου Βασιλικού",
    "seat": "Vasiliko",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4806&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεώργιος",
    "phones": [
      "2694062118"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4806&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4805",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Life-Giving Spring Parish Church, Valmantoyra",
    "local": "Ι.Ν. Ζωδόχου Πηγής Βαλμαντούρας",
    "seat": "Valmantoyra",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4805&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Ζωοδόχος Πηγή",
    "phones": [
      "2694091375"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4805&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4804",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Photini Parish Church, Asteri",
    "local": "Ι.Ν. Αγίας Φωτεινής Αστερίου",
    "seat": "Asteri",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4804&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Φωτεινή",
    "phones": [
      "2610320558"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4804&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4803",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nicholas Parish Church, Agrilia",
    "local": "Ι.Ν. Αγίου Νικολάου Αγριλιάς",
    "seat": "Agrilia",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4803&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος",
    "phones": [
      "2694061293"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4803&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4802",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Athanasius Parish Church, Chiona",
    "local": "Ι.Ν. Αγίου Αθανασίου Χιόνα",
    "seat": "Chiona",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4802&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Αθανάσιος",
    "phones": [
      "2624061558"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4802&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4801",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Theodores Parish Church, Stayrodromi",
    "local": "Ι.Ν. Αγίων Θεοδώρων Σταυροδρομίου",
    "seat": "Stayrodromi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4801&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Θεόδωροι",
    "phones": [
      "2610640703"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4801&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4800",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saints Constantine and Helen Parish Church, Spartia",
    "local": "Ι.Ν. Αγ. Κωνσταντίνου & Ελένης Σπαρτιάς",
    "seat": "Spartia",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4800&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Κωνσταντίνος & Ελένη"
  },
  {
    "id": "gr-patrai-4799",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Demetrius Parish Church, Skoyras",
    "local": "Ι.Ν. Αγίου Δημητρίου Σκούρα",
    "seat": "Skoyras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4799&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Δημήτριος"
  },
  {
    "id": "gr-patrai-4798",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint John the Theologian Parish Church, Skiadas",
    "local": "Ι.Ν. Αγίου Ιωάννου Θεολόγου Σκιαδά",
    "seat": "Skiadas",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4798&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Ιωάννης ο Θεολόγος",
    "phones": [
      "2610430331"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4798&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4797",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Andrew Parish Church, Roypakia",
    "local": "Ι.Ν. Αγίου Ανδρέα Ρουπακιάς",
    "seat": "Roypakia",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4797&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Απόστολος Ανδρέας",
    "phones": [
      "2694051216"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4797&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4796",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Parish Church, Manesi",
    "local": "Ι.Ν. Αγίου Γεωργίου Μανεσίου",
    "seat": "Manesi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4796&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεώργιος",
    "phones": [
      "2694053278"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4796&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4795",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Life-Giving Spring Parish Church, Kyparissi Tritaias",
    "local": "Ι.Ν. Ζωοδόχου Πηγής Κυπαρισσίου",
    "seat": "Kyparissi Tritaias",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4795&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Ζωοδόχος Πηγή"
  },
  {
    "id": "gr-patrai-4794",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Archangels Parish Church, Koymperi",
    "local": "Ι.Ν. Ταξιαρχών Κουμπερίου",
    "seat": "Koymperi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4794&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Παμμέγιστοι Ταξιάρχες",
    "phones": [
      "2610640230"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4794&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4793",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint John the Russian Parish Church, Karpeta",
    "local": "Ι.Ν. Αγίου Ιωάννου Ρώσσου Καρπέτα",
    "seat": "Karpeta",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4793&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Ιωάννης ο Ρώσος"
  },
  {
    "id": "gr-patrai-4792",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Parish Church, Kalfas",
    "local": "Ι.Ν. Αγίου Γεωργίου Κάλφα",
    "seat": "Kalfas",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4792&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεώργιος",
    "phones": [
      "2622031647"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4792&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4791",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint John the Forerunner Parish Church, Kalentzi",
    "local": "Ι.Ν. Αγίου Ιωάννου Προδρόμου Καλεντζίου",
    "seat": "Kalentzi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4791&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Ιωάννης ο Πρόδρομος",
    "phones": [
      "2694051681"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4791&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4790",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Parish Church, Kalentzi",
    "local": "Ι.Ν. Αγίου Γεωργίου Καλεντζέικων",
    "seat": "Kalentzi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4790&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεώργιος"
  },
  {
    "id": "gr-patrai-4789",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Erymantheia",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Ερυμάνθειας",
    "seat": "Erymantheia",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4789&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου",
    "phones": [
      "2610527211"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4789&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4788",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Nativity of the Theotokos Parish Church, Drosia",
    "local": "Ι.Ν. Γενεθλίου της Θεοτόκου Δροσιάς",
    "seat": "Drosia",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4788&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Γενέθλιον της Θεοτόκου"
  },
  {
    "id": "gr-patrai-4787",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Parish Church, Galaros",
    "local": "Ι.Ν. Αγίου Γεωργίου Γάλαρου",
    "seat": "Galaros",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4787&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεώργιος"
  },
  {
    "id": "gr-patrai-4786",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Archangels Parish Church, Alepochori",
    "local": "Ι.Ν. Παμμεγίστων Ταξιαρχών Αλεποχωρίου",
    "seat": "Alepochori",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4786&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Παμμέγιστοι Ταξιάρχες"
  },
  {
    "id": "gr-patrai-4785",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Demetrius Parish Church, Agios Dimitrios Tritaias",
    "local": "Ι.Ν. Αγίου Δημητρίου κοινότητας Αγίου Δημητρίου",
    "seat": "Agios Dimitrios Tritaias",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4785&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Δημήτριος"
  },
  {
    "id": "gr-patrai-4784",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saints Constantine and Helen Parish Church, Agia Marina",
    "local": "Ι.Ν Αγ. Κωνσταντίνου & Ελένης Αγίας Μαρίνας",
    "seat": "Agia Marina",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4784&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Κωνσταντίνος & Ελένη",
    "phones": [
      "2694051044"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4784&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4783",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Church",
    "name": "Saint Spyridon Church, Psathopyrgos",
    "local": "Ι.Ν. Αγίου Σπυρίδωνος Ψαθοπύργου",
    "seat": "Psathopyrgos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4783&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Σπυρίδων"
  },
  {
    "id": "gr-patrai-4782",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Trinity Parish Church, Psathopyrgos",
    "local": "Ι.Ν. Αγίας Τριάδας Ψαθοπύργου",
    "seat": "Psathopyrgos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4782&detail4337=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2610931900"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4782&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4781",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Parish Church, Rio",
    "local": "Ι.Ν. Αγίου Γεωργίου Ρίου",
    "seat": "Rio",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4781&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεώργιος",
    "phones": [
      "2610991349"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4781&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4780",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nicholas Parish Church, Platani",
    "local": "Ι.Ν. Αγίου Νικολάου Πλατανίου",
    "seat": "Platani",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4780&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος"
  },
  {
    "id": "gr-patrai-4779",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Archangels Parish Church, Pititsa",
    "local": "Ι.Ν. Ταξιαρχών Πιτίτσας",
    "seat": "Pititsa",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4779&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Παμμέγιστοι Ταξιάρχες"
  },
  {
    "id": "gr-patrai-4778",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Meeting of the Lord Parish Church, Kato Kastritsi",
    "local": "Ι.Ν. Υπαπαντής του Κυρίου Κάτω Καστριτσίου",
    "seat": "Kato Kastritsi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4778&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Υπαπαντή του Κυρίου",
    "phones": [
      "2610910067"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4778&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4777",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Forty Martyrs Parish Church, Ano Kastritsi",
    "local": "Ι.Ν. Αγίων Τεσσαράκοντα Άνω Καστριτσίου",
    "seat": "Ano Kastritsi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4777&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Σαράντα"
  },
  {
    "id": "gr-patrai-4776",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Rio",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Καστελοκάμπου",
    "seat": "Rio",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4776&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου",
    "phones": [
      "2610990580"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4776&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4775",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Drepano",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Δρεπάνου",
    "seat": "Drepano",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4775&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου",
    "phones": [
      "2610931641"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4775&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4774",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Andrew Parish Church, Argyra",
    "local": "Ι.Ν. Αγίου Ανδρέα Αργυρών",
    "seat": "Argyra",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4774&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Απόστολος Ανδρέας",
    "phones": [
      "2610998401"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4774&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4773",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Andrew Parish Church, Arachovitika",
    "local": "Ι.Ν. Αγίου Ανδρέα Αραχωβιτίκων",
    "seat": "Arachovitika",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4773&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Απόστολος Ανδρέας",
    "phones": [
      "2610932030"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4773&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4772",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Barbara Parish Church, Aktaio",
    "local": "Ι.Ν. Αγίας Βαρβάρας Ακταίου",
    "seat": "Aktaio",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4772&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Βαρβάρα",
    "phones": [
      "2610993311"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4772&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4771",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Basil the Great Parish Church, Agios Vasileios",
    "local": "Ι.Ν. Αγίου Βασιλείου κοινότητας Αγίου Βασιλείου",
    "seat": "Agios Vasileios",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4771&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Βασίλειος ο Μέγας",
    "phones": [
      "2610991236"
    ],
    "emails": [
      "agioubasileiouierosnaos@gmail.com"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4771&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4770",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Parish Church, Fragka",
    "local": "Ι.Ν. Αγίου Γεωργίου Φράγκα",
    "seat": "Fragka",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4770&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεώργιος"
  },
  {
    "id": "gr-patrai-4769",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Life-Giving Spring Parish Church, Sagaiika",
    "local": "Ι.Ν. Ζωοδόχου Πηγής Σαγέικων",
    "seat": "Sagaiika",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4769&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Ζωοδόχος Πηγή",
    "phones": [
      "2693041488"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4769&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4768",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saints Constantine and Helen Parish Church, Myrtos",
    "local": "Ι.Ν. Αγ. Κωνσταντίνου & Ελένης Μύρτου",
    "seat": "Myrtos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4768&detail4337=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2693081135"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4768&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4767",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Barbara Parish Church, Kato Limnochori",
    "local": "Ι.Ν. Αγίας Βαρβάρας Κάτω Λιμνοχωρίου",
    "seat": "Kato Limnochori",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4767&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Βαρβάρα",
    "phones": [
      "2693051567"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4767&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4766",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Parish Church, Limnochori",
    "local": "Ι.Ν. Αγίου Γεωργίου Λιμνοχωρίου",
    "seat": "Limnochori",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4766&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεώργιος"
  },
  {
    "id": "gr-patrai-4765",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Krinos",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Κρίνου",
    "seat": "Krinos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4765&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου",
    "phones": [
      "2610338629"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4765&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4764",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Prophet Elijah Parish Church, Karaiika",
    "local": "Ι.Ν. Προφήτου Ηλιού Καρέικων",
    "seat": "Karaiika",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4764&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Προφήτης Ηλίας",
    "phones": [
      "2693081747"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4764&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4763",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Transfiguration of the Saviour Parish Church, Karamesineika",
    "local": "Ι.Ν. Μεταμορφώσεως Σωτήρος Καραμεσηνέικων",
    "seat": "Karamesineika",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4763&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Μεταμόρφωση του Σωτήρος",
    "phones": [
      "2693031102"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4763&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4762",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saints Constantine and Helen Parish Church, Kalamaki Movris",
    "local": "Ι.Ν. Αγ. Κωνσταντίνου & Ελένης Καλαμακίου",
    "seat": "Kalamaki Movris",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4762&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Κωνσταντίνος & Ελένη",
    "phones": [
      "2610314282"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4762&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4761",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint John the Forerunner Parish Church, Gomosto",
    "local": "Ι.Ν. Αγ. Ιωάννου Προδρόμου Γομοστού",
    "seat": "Gomosto",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4761&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Ιωάννης ο Πρόδρομος"
  },
  {
    "id": "gr-patrai-4760",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Apostoloi Achaias (apostoloy)",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Αποστόλου",
    "seat": "Apostoloi Achaias (apostoloy)",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4760&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου",
    "phones": [
      "2693051297"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4760&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4759",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Saravali",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Σαραβαλίου",
    "seat": "Saravali",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4759&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου",
    "phones": [
      "2610521272"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4759&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4758",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Apostles Parish Church, Petroto",
    "local": "Ι.Ν. Αγίων Αποστόλων Πετρωτού",
    "seat": "Petroto",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4758&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Απόστολοι (οι 12)"
  },
  {
    "id": "gr-patrai-4757",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Prophet Elijah Parish Church, Ovrya",
    "local": "Ι.Ν. Προφήτου Ηλιού Οβρυάς",
    "seat": "Ovrya",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4757&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Προφήτης Ηλίας",
    "phones": [
      "2610528398"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4757&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4756",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Ovrya",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Οβρυάς",
    "seat": "Ovrya",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4756&detail4337=1",
      "https://www.i-n-ovrias.gr/"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου",
    "phones": [
      "2610522104"
    ],
    "emails": [
      "ierosnaosovrias@gmail.com"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4756&detail4337=1"
    ],
    "contact_checked": "2026-11-28",
    "site": "https://www.i-n-ovrias.gr/"
  },
  {
    "id": "gr-patrai-4755",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Athanasius Parish Church, Mayromandila",
    "local": "Ι.Ν. Αγίου Αθανασίου Μαυρομανδήλας",
    "seat": "Mayromandila",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4755&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Αθανάσιος",
    "phones": [
      "2610310747"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4755&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4754",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Krystalovrysi",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Κρυσταλλόβρυσης",
    "seat": "Krystalovrysi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4754&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου"
  },
  {
    "id": "gr-patrai-4753",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Athanasius Parish Church, Krini",
    "local": "Ι.Ν. Αγίου Αθανασίου Κρήνης",
    "seat": "Krini",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4753&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Αθανάσιος",
    "phones": [
      "2610528143"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4753&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4752",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Trinity Parish Church, Kallitheokampos",
    "local": "Ι.Ν. Αγίας Τριάδος Καλλιθεόκαμπου",
    "seat": "Kallitheokampos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4752&detail4337=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2610520693"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4752&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4751",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint John Chrysostom Parish Church, Kallithea Patron",
    "local": "Ι.Ν. Αγίου Ιωάννου Χρυσοστόμου Καλλιθέας",
    "seat": "Kallithea Patron",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4751&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Ιωάννης ο Χρυσόστομος",
    "phones": [
      "2610523216"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4751&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4750",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Life-Giving Spring Parish Church, Thea",
    "local": "Ι.Ν. Ζωοδόχου Πηγής Θέας",
    "seat": "Thea",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4750&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Ζωοδόχος Πηγή",
    "phones": [
      "2610429629"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4750&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4749",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Theodores Parish Church, Demenika",
    "local": "Ι.Ν. Αγίων Θεοδώρων Δεμένικων",
    "seat": "Demenika",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4749&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Θεόδωροι",
    "phones": [
      "2610528188"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4749&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4748",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint John the Forerunner Parish Church, Riolos",
    "local": "Ι.Ν. Αγίου Ιωάννου Προδρόμου Ριολού",
    "seat": "Riolos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4748&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Ιωάννης ο Πρόδρομος"
  },
  {
    "id": "gr-patrai-4747",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Demetrius Parish Church, Petas",
    "local": "Ι.Ν. Αγίου Δημητρίου Πέττα",
    "seat": "Petas",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4747&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Δημήτριος"
  },
  {
    "id": "gr-patrai-4746",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Paraskevi Parish Church, Michoio",
    "local": "Ι.Ν. Αγίας Παρασκευής Μιχοΐου",
    "seat": "Michoio",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4746&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Παρασκευή",
    "phones": [
      "2693092020"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4746&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4745",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Lakkopetra",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Λακκόπετρας",
    "seat": "Lakkopetra",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4745&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου",
    "phones": [
      "2693051653"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4745&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4744",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nicholas Parish Church, Kandalos",
    "local": "Ι.Ν. Αγ. Νικολάου Κανδάλου",
    "seat": "Kandalos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4744&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος"
  },
  {
    "id": "gr-patrai-4743",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint John the Theologian Parish Church, Velitses (kato)",
    "local": "Ι.Ν. Αγ. Ιωάννου Θεολόγου Βελιτσών",
    "seat": "Velitses (kato)",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4743&detail4337=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2693092255"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4743&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4742",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saints Constantine and Helen Parish Church, Araxos",
    "local": "Ι.Ν. Αγ. Κωνσταντίνου & Ελένης Αράξου",
    "seat": "Araxos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4742&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Κωνσταντίνος & Ελένη"
  },
  {
    "id": "gr-patrai-4741",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Parish Church, Apideonas",
    "local": "Ι.Ν. Αγίου Γεωργίου Απιδεώνα",
    "seat": "Apideonas",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4741&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεώργιος"
  },
  {
    "id": "gr-patrai-4740",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nicholas Parish Church, Kato Salmeniko",
    "local": "Ι.Ν. Αγίου Νικολάου Κάτω Σαλμενίκου",
    "seat": "Kato Salmeniko",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4740&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος",
    "phones": [
      "2691032551"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4740&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4739",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Paraskevi Parish Church, Ano Salmeniko",
    "local": "Ι.Ν. Αγίας Παρασκευής Άνω Σαλμενίκου",
    "seat": "Ano Salmeniko",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4739&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Παρασκευή"
  },
  {
    "id": "gr-patrai-4738",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint John the Forerunner Parish Church, Myrovrysi",
    "local": "Ι.Ν.  Αγίου Ιωάννου Προδρόμου Μυρόβρυσης",
    "seat": "Myrovrysi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4738&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Ιωάννης ο Πρόδρομος",
    "phones": [
      "2691094384"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4738&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4737",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "All Saints Parish Church, Mageiras",
    "local": "Ι.Ν. Αγίων Πάντων Μάγειρα",
    "seat": "Mageiras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4737&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Πάντες",
    "phones": [
      "2691074287"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4737&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4736",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Athanasius Parish Church, Lakka",
    "local": "Ι.Ν. Αγίου Αθανασίου Λάκκας",
    "seat": "Lakka",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4736&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Αθανάσιος"
  },
  {
    "id": "gr-patrai-4735",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Meeting of the Lord Parish Church, Kamares",
    "local": "Ι.Ν. Υπαπαντής του Κυρίου Καμαρών",
    "seat": "Kamares",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4735&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Υπαπαντή του Κυρίου",
    "phones": [
      "2691031102"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4735&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4734",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nicholas Parish Church, Ziria",
    "local": "Ι.Ν. Αγ. Νικολάου Ζήριας",
    "seat": "Ziria",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4734&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος",
    "phones": [
      "2610332014"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4734&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4733",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Charalambos Parish Church, Neos Erineos",
    "local": "Ι.Ν. Αγίου Χαραλάμπους Νέου Ερινεού",
    "seat": "Neos Erineos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4733&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Χαράλαμπος",
    "phones": [
      "2691061877"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4733&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4732",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saints Constantine and Helen Parish Church, Doykanaiika",
    "local": "Ι.Ν. Αγ. Κωνσταντίνου & Ελένης Δουκανεΐκων",
    "seat": "Doykanaiika",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4732&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Κωνσταντίνος & Ελένη"
  },
  {
    "id": "gr-patrai-4731",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Nativity of the Theotokos Parish Church, Damakini",
    "local": "Ι.Ν. Γενεσίου της Θεοτόκου Δαμακινίου",
    "seat": "Damakini",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4731&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Γενέθλιον της Θεοτόκου"
  },
  {
    "id": "gr-patrai-4730",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Nativity of the Theotokos Parish Church, Verino",
    "local": "Ι.Ν. Γενεσίου της Θεοτόκου Βερίνου",
    "seat": "Verino",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4730&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Γενέθλιον της Θεοτόκου"
  },
  {
    "id": "gr-patrai-4729",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Anna Parish Church, Arravonitsa",
    "local": "Ι.Ν. Αγίας Άννας Αρραβωνίτσας",
    "seat": "Arravonitsa",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4729&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Άννα"
  },
  {
    "id": "gr-patrai-4728",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Parish Church, Petrochori",
    "local": "Ι.Ν. Αγίου Γεωργίου Πετροχωρίου",
    "seat": "Petrochori",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4728&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεώργιος"
  },
  {
    "id": "gr-patrai-4727",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nicholas Parish Church, Niforaiika",
    "local": "Ι.Ν. Αγίου Νικολάου Νιφορέικων",
    "seat": "Niforaiika",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4727&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος"
  },
  {
    "id": "gr-patrai-4726",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Paraskevi Parish Church, Karya Patron",
    "local": "Ι.Ν. Αγίας Παρασκευής Καρυάς",
    "seat": "Karya Patron",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4726&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Παρασκευή"
  },
  {
    "id": "gr-patrai-4725",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Apostle Luke Parish Church, Kamenitsa",
    "local": "Ι.Ν. Αγίου Αποστόλου & Ευαγγελιστού Λουκά Καμενίτσας",
    "seat": "Kamenitsa",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4725&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Απόστολος & Ευαγγελιστής Λουκάς"
  },
  {
    "id": "gr-patrai-4724",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Theodores Parish Church, Elaiochori",
    "local": "Ι.Ν. Αγίων Θεοδώρων Ελαιοχωρίου",
    "seat": "Elaiochori",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4724&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Θεόδωροι"
  },
  {
    "id": "gr-patrai-4723",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint John the Forerunner Parish Church, Kato Achaia",
    "local": "Ι.Ν. Αγ. Ιωάννου Προδρόμου Κάτω Αχαΐας",
    "seat": "Kato Achaia",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4723&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Ιωάννης ο Πρόδρομος",
    "phones": [
      "2693022866"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4723&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4722",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Ano Achaia",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Άνω Αχαΐας",
    "seat": "Ano Achaia",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4722&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου",
    "phones": [
      "2693022322"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4722&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4721",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint John the Forerunner Parish Church, Kato Alissos",
    "local": "Ι.Ν. Αγίου Ιωάννου Κάτω Αλισσού",
    "seat": "Kato Alissos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4721&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Ιωάννης ο Πρόδρομος"
  },
  {
    "id": "gr-patrai-4720",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Trinity Parish Church, Ano Alissos",
    "local": "Ι.Ν. Αγίας Τριάδας Άνω Αλισσού",
    "seat": "Ano Alissos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4720&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Τριάδα",
    "phones": [
      "2693071237"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4720&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4719",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Transfiguration of the Saviour Parish Church, Agiovlassitika",
    "local": "Ι.Ν. Μεταμορφώσεως Σωτήρος Αγιοβλασιτίκων",
    "seat": "Agiovlassitika",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4719&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Μεταμόρφωση του Σωτήρος",
    "phones": [
      "2693024896"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4719&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4718",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Charalambos Parish Church, Tsoykaleika",
    "local": "Ι.Ν. Αγίου Χαραλάμπους Τσουκαλεΐκων",
    "seat": "Tsoykaleika",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4718&detail4337=1",
      "https://inagiouxaralampous.blogspot.com/"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Χαράλαμπος",
    "phones": [
      "2610671939"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4718&detail4337=1"
    ],
    "contact_checked": "2026-11-28",
    "site": "https://inagiouxaralampous.blogspot.com/"
  },
  {
    "id": "gr-patrai-4717",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Athanasius Parish Church, Stayros (dresthena)",
    "local": "Ι.Ν. Αγίου Αθανασίου Σταυρού (Δρεσθενών)",
    "seat": "Stayros (dresthena)",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4717&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Αθανάσιος"
  },
  {
    "id": "gr-patrai-4716",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saints Constantine and Helen Parish Church, Roitika",
    "local": "Ι.Ν. Αγ. Κωνσταντίνου & Ελένης Ρογίτικων",
    "seat": "Roitika",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4716&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Κωνσταντίνος & Ελένη",
    "phones": [
      "2610671257"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4716&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4715",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Nativity of Saint John the Forerunner Church, Paralia Patras",
    "local": "Ι.Ν. Γενεσίου του Προδρόμου Παραλίας",
    "seat": "Paralia Patron",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4715&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Ιωάννης ο Πρόδρομος",
    "phones": [
      "2610523556"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4715&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4714",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Paralia Patron",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Παραλίας",
    "seat": "Paralia Patron",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4714&detail4337=1",
      "https://koimtheotpar.blogspot.com/"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου",
    "phones": [
      "2610520920"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4714&detail4337=1"
    ],
    "contact_checked": "2026-11-28",
    "site": "https://koimtheotpar.blogspot.com/"
  },
  {
    "id": "gr-patrai-4713",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Paraskevi Parish Church, Moiraiika",
    "local": "Ι.Ν. Αγίας Παρασκευής Μοιρεΐκων",
    "seat": "Moiraiika",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4713&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Παρασκευή"
  },
  {
    "id": "gr-patrai-4712",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Parish Church, Mintilogli",
    "local": "Ι.Ν. Αγίου Γεωργίου Μιντιλογλίου",
    "seat": "Mintilogli",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4712&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεώργιος",
    "phones": [
      "2610522315"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4712&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4711",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Spyridon Parish Church, Kaminia",
    "local": "Ι.Ν. Αγίου Σπυρίδωνος Καμινίων",
    "seat": "Kaminia",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4711&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Σπυρίδων",
    "phones": [
      "2610671658"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4711&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4710",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Prophet Elijah Parish Church, Theriano",
    "local": "Ι.Ν. Προφήτου Ηλιού Θεριανού",
    "seat": "Theriano",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4710&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Προφήτης Ηλίας"
  },
  {
    "id": "gr-patrai-4709",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Basil the Great Parish Church, Vrachnaiika",
    "local": "Ι.Ν. Αγίου Βασιλείου Βραχνεΐκων",
    "seat": "Vrachnaiika",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4709&detail4337=1",
      "https://agbasilios.blogspot.com/"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Βασίλειος ο Μέγας",
    "phones": [
      "2610672540"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4709&detail4337=1"
    ],
    "contact_checked": "2026-11-28",
    "site": "https://agbasilios.blogspot.com/"
  },
  {
    "id": "gr-patrai-4708",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Prophet Elijah Parish Church, Patras",
    "local": "Ι.Ν. Προφ. Ηλιού Ανθουπόλεως",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4708&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Προφήτης Ηλίας",
    "phones": [
      "2610425371"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4708&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4704",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Transfiguration of the Saviour Church, Glafkos, Patras",
    "local": "Ι.Ν. Μεταμορφώσεως Σωτήρος Γλαύκου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4704&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Μεταμόρφωση του Σωτήρος",
    "phones": [
      "2610523303"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4704&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4703",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Soyli",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Σουλίου",
    "seat": "Soyli",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4703&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου"
  },
  {
    "id": "gr-patrai-4702",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Moira",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Μοίρας",
    "seat": "Moira",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4702&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου"
  },
  {
    "id": "gr-patrai-4701",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Elikistra",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Ελεκύστρας",
    "seat": "Elikistra",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4701&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου",
    "phones": [
      "2610641563"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4701&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4700",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Life-Giving Spring Church, Proasteio, Patras",
    "local": "Ι.Ν. Ζωοδόχου Πηγής Προαστείου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4700&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Ζωοδόχος Πηγή",
    "phones": [
      "2610433137"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4700&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4699",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Life-Giving Spring Church, Perivola, Patras",
    "local": "Ι.Ν. Ζωοδόχου Πηγής Περιβόλας Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4699&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Ζωοδόχος Πηγή",
    "phones": [
      "2610640392"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4699&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4698",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saints Charalambos and Anthony Church, Iteon, Patras",
    "local": "Ι.Ν. Αγ. Χαραλάμπους & Αγ. Αντωνίου Ιτεών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4698&detail4337=1",
      "https://agiosharalabos.blogspot.com/"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2610340902"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4698&detail4337=1"
    ],
    "contact_checked": "2026-11-28",
    "site": "https://agiosharalabos.blogspot.com/"
  },
  {
    "id": "gr-patrai-4697",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Photini Parish Church, Patras",
    "local": "Ι.Ν. Αγίας Φωτεινής",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4697&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Φωτεινή",
    "phones": [
      "2610325268"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4697&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4696",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Phanourios Parish Church, Patras",
    "local": "Ι.Ν. Αγ. Φανουρίου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4696&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Φανούριος",
    "phones": [
      "2610420596"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4696&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4695",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Trinity Parish Church, Karya Patron",
    "local": "Ι.Ν. Αγίας Τριάδος Καρυάς",
    "seat": "Karya Patron",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4695&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Τριάδα"
  },
  {
    "id": "gr-patrai-4694",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Trinity Parish Church, Glafkos",
    "local": "Ι.Ν. Αγίας Τριάδος Γλαύκου",
    "seat": "Glafkos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4694&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Τριάδα",
    "phones": [
      "2610327217"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4694&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4693",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Trinity Parish Church, Patras",
    "local": "Ι.Ν. Αγίας Τριάδος Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4693&detail4337=1",
      "https://agiatriadapatron.blogspot.com/"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Τριάδα",
    "phones": [
      "2610321122"
    ],
    "emails": [
      "agiatriadapatra@gmail.com"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4693&detail4337=1"
    ],
    "contact_checked": "2026-11-28",
    "site": "https://agiatriadapatron.blogspot.com/"
  },
  {
    "id": "gr-patrai-4692",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Spyridon Parish Church, Patras",
    "local": "Ι.Ν. Αγ. Σπυρίδωνος Λεύκας",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4692&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Σπυρίδων",
    "phones": [
      "2610522525"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4692&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4690",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Apostle Paul Parish Church, Patras",
    "local": "Ι.Ν. Αγίου Αποστόλου Παύλου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4690&detail4337=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2610323414"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4690&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4689",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "All Saints Parish Church, Patras",
    "local": "Ι.Ν. Αγίων Πάντων Περιβόλας",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4689&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Πάντες",
    "phones": [
      "2610318428"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4689&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4688",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Church",
    "name": "Saint Panteleimon Church, Proasteio, Patras",
    "local": "Ι.Ν. Αγ. Παντελεήμονος Προαστίου",
    "seat": "Proasteio, Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4688&detail4337=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2610429619"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4688&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4687",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Paraskevi Parish Church, Patras",
    "local": "I.N. Αγίας Παρασκευής",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4687&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Παρασκευή",
    "phones": [
      "2610275706"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4687&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4686",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nicholas Church, Sychaina, Patras",
    "local": "Ι.Ν. Αγίου Νικολάου Συχαινών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4686&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νικόλαος",
    "phones": [
      "2610426671"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4686&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4684",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nektarios Parish Church, Patras",
    "local": "Ι.Ν. Αγίου Νεκταρίου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4684&detail4337=1",
      "https://i-n-ag-nektariou-patron.blogspot.com/"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Νεκτάριος",
    "phones": [
      "2610322049"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4684&detail4337=1"
    ],
    "contact_checked": "2026-11-28",
    "site": "https://i-n-ag-nektariou-patron.blogspot.com/"
  },
  {
    "id": "gr-patrai-4683",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Marina Parish Church, Patras",
    "local": "Ι.Ν. Αγίας Μαρίνας Μακρυγιάννη",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4683&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Μαρίνα",
    "phones": [
      "2610321131"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4683&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4682",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saints Constantine and Helen Church, Velvitsi and Bala, Patras",
    "local": "Ι.Ν. Αγίων Κωνσταντίνου & Ελένης Βελβιτσίου - Μπάλα",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4682&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Κωνσταντίνος & Ελένη",
    "phones": [
      "2610332574"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4682&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4681",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saints Constantine and Helen Church, Aroi, Patras",
    "local": "Ι.Ν. Αγίων Κωνσταντίνου & Ελένης Αρόης",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4681&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Κωνσταντίνος & Ελένη",
    "phones": [
      "2610274830"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4681&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4680",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saints Constantine and Helen Church, Agyia, Patras",
    "local": "Ι.Ν. Αγίων Κωνσταντίνου & Ελένης Αγυιάς",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4680&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Κωνσταντίνος & Ελένη",
    "phones": [
      "2610428513"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4680&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4679",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint John the Forerunner and Holy Apostles Church, Zavlani, Patras",
    "local": "Ι.Ν. Αγίου Ιωάννου Προδρόμου & Αγίων Αποστόλων Ζαβλανίου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4679&detail4337=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2610437585"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4679&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4678",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint John the Forerunner and Saint John the Russian Church, Patras",
    "local": "Ι.Ν. Αγίου Ιωάννου Προδρόμου & Αγ. Ιωάννου του Ρώσου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4678&detail4337=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2610318930"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4678&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4677",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Joachim of Notena Parish Church, Patras",
    "local": "Ι.Ν. Αγίου Ιωακείμ Νοτενών έξω Αγυιάς",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4677&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Ιωακείμ (Νοτενών)",
    "phones": [
      "6945292565"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4677&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4676",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Irene Parish Church, Patras",
    "local": "Ι.Ν. Αγίας Ειρήνης Ρηγανοκάμπου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4676&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Ειρήνη",
    "phones": [
      "2610641454"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4676&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4675",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Dionysios the Areopagite Parish Church, Patras",
    "local": "Ι.Ν. Αγίου Διονυσίου Αρεοπαγίτου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4675&detail4337=1",
      "https://agiosdionisiosareopagitispatron.blogspot.com/"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Διονύσιος ο Αρεοπαγίτης",
    "phones": [
      "2610324020"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4675&detail4337=1"
    ],
    "contact_checked": "2026-11-28",
    "site": "https://agiosdionisiosareopagitispatron.blogspot.com/"
  },
  {
    "id": "gr-patrai-4674",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Dionysios Parish Church, Patras",
    "local": "I.N. Αγίου Διονυσίου εν Ζακύνθω",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4674&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Διονύσιος",
    "phones": [
      "2610421243"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4674&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4673",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Demetrius Parish Church, Romanos",
    "local": "Ι.Ν. Αγ. Δημητρίου Ρωμανού",
    "seat": "Romanos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4673&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Δημήτριος",
    "phones": [
      "2610641518"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4673&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4672",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Demetrius Church, Proasteio, Patras",
    "local": "Ι.Ν. Αγ. Δημητρίου Προαστίου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4672&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Δημήτριος",
    "phones": [
      "2610426776"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4672&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4671",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Demetrius Parish Church, Skioessa (voynteni)",
    "local": "Ι.Ν. Αγίου Δημητρίου Σκιοέσσας",
    "seat": "Skioessa (voynteni)",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4671&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Δημήτριος",
    "phones": [
      "2610434754"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4671&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4670",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Demetrius Church, Patras",
    "local": "Ι.Ν. Αγ. Δημητρίου Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4670&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Δημήτριος",
    "phones": [
      "2610275195"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4670&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4669",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Church, Langoura, Patras",
    "local": "Ι.Ν. Αγίου Γεωργίου Λάγγουρα",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4669&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεώργιος",
    "phones": [
      "2610328691"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4669&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4668",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Church, Iteon, Patras",
    "local": "Ι.Ν. Αγίου Γεωργίου Ιτεών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4668&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεώργιος",
    "phones": [
      "2610520222"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4668&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4667",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Gerasimos Parish Church, Patras",
    "local": "Ι.Ν. Αγίου Γερασίμου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4667&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεράσιμος",
    "phones": [
      "2610320465"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4667&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4666",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Basil the Great Parish Church, Patras",
    "local": "Ι.Ν. Αγ. Βασιλείου Γλαύκου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4666&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Βασίλειος ο Μέγας",
    "phones": [
      "2610332089"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4666&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4665",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Barbara Parish Church, Patras",
    "local": "Ι.Ν. Αγ. Βαρβάρας",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4665&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Αγία Βαρβάρα",
    "phones": [
      "2610321318"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4665&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4664",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Apostles Church, Begoulaki, Patras",
    "local": "Ι.Ν. Αγ. Αποστόλων Μπεγουλακίου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4664&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Απόστολοι (οι 12)",
    "phones": [
      "2610643764"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4664&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4663",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Apostles Church, Patras",
    "local": "Ι.Ν. Αγ. Αποστόλων",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4663&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Απόστολοι (οι 12)",
    "phones": [
      "2610321129"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4663&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4662",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Aimilianos Parish Church, Patras",
    "local": "Ι.Ν. Αγ. Αιμιλιανού Ταραμπούρας",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4662&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Αιμιλιανός",
    "phones": [
      "2610314173"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4662&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4661",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Ascension of the Lord Parish Church, Patras",
    "local": "Ι.Ν. Αναλήψεως του Κυρίου Ψαροφαΐου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4661&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Ανάληψη του Σωτήρος",
    "phones": [
      "2610323036"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4661&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4660",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Andrew Church, Eglykada, Patras",
    "local": "Ι.Ν. Αγ. Ανδρέου Εγλυκάδος",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4660&detail4337=1",
      "https://www.enoriaeglikadas.gr"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Απόστολος Ανδρέας",
    "phones": [
      "2610641347"
    ],
    "emails": [
      "info@enoriaeglikadas.gr"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4660&detail4337=1"
    ],
    "contact_checked": "2026-11-28",
    "site": "https://www.enoriaeglikadas.gr"
  },
  {
    "id": "gr-patrai-4657",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Parish Church, Alsos",
    "local": "Ι.Ν. Αγίου Γεωργίου Άλσους",
    "seat": "Alsos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4657&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιος Γεώργιος",
    "phones": [
      "2691094022"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4657&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-4656",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "All Saints Parish Church, Kato Rodini",
    "local": "Ι.Ν. Αγίων Πάντων Ροδινής",
    "seat": "Kato Rodini",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4656&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Άγιοι Πάντες"
  },
  {
    "id": "gr-patrai-4487",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Lampiri",
    "local": "Ι.Ν. Κοιμήσεως Θεοτόκου Λαμπιρίου",
    "seat": "Lampiri",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4487&detail4337=1"
    ],
    "checked": "2026-11-28",
    "dedication": "Κοίμηση της Υπεραγίας Θεοτόκου"
  },
  {
    "id": "gr-patrai-4465",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saints Eleutherios and Anthia Parish Church, Patras",
    "local": "Ι.Ν. Αγίου Ελευθερίου Νέου Δρόμου",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4465&detail4337=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2610426775"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4333&language=el_GR&itemid4337=4465&detail4337=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-artemios-girokomeio",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Church",
    "name": "Saint Artemios Church at Girokomeio Monastery, Patras",
    "local": "Ι.Ν. Αγίου Αρτεμίου Μονής Γηροκομείου",
    "seat": "Patras",
    "country": "GR",
    "dedication": "Άγιος Αρτέμιος",
    "sources": [
      "https://www.i-m-patron.gr/ieros-naos-agiou-artemiou-girokomeio-patra"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-panagia-alexiotissa",
    "parent": "gr-patrai",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Panagia Alexiotissa Parish Church, Patras",
    "local": "Ι.Ν. Παναγίας Αλεξιώτισσας",
    "seat": "Patras",
    "country": "GR",
    "dedication": "Σύναξις της Υπεραγίας Θεοτόκου (Χριστουγέννων)",
    "sources": [
      "https://www.i-m-patron.gr/panagia-alexiotissa"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2610274086"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/panagia-alexiotissa"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-mon01",
    "parent": "gr-patrai",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Girokomeio Monastery of the Dormition of the Theotokos, Patras",
    "local": "Ιερά Μονή Γηροκομείου (Κοίμησις Θεοτόκου)",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4881&detail4441=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2610275912"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4881&detail4441=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-mon02",
    "parent": "gr-patrai",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Omblou Monastery of the Presentation of the Theotokos, Patras",
    "local": "Ιερά Μονή Ομπλού (Εισόδια της Θεοτόκου)",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4885&detail4441=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2610672125"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4885&detail4441=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-mon03",
    "parent": "gr-patrai",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "All Saints Monastery, Tritaia",
    "local": "Ιερά Μονή Αγίων Πάντων Τριταίας",
    "seat": "Velimachi",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4886&detail4441=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2694071267"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4886&detail4441=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-mon04",
    "parent": "gr-patrai",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Chrysopodaritissa Monastery of the Dormition, Kalanos",
    "local": "Μονή Χρυσοποδαριτίσσης (Κοίμησις Θεοτόκου)",
    "seat": "Kalanos",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4888&detail4441=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2694091381"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4888&detail4441=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-mon05",
    "parent": "gr-patrai",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Notenon Monastery of the Dormition, Skiadas",
    "local": "Ιερά Μονή Νοτενών (Κοίμησις Θεοτόκου)",
    "seat": "Skiadas",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/iera-moni-koimisews-theotokou-notenwn"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2694770171"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/iera-moni-koimisews-theotokou-notenwn"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-mon06",
    "parent": "gr-patrai",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Panagia Eleousa Monastery, Pititsa",
    "local": "Ιερά Μονή Παναγίας Ελεούσης",
    "seat": "Pititsa",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4894&detail4441=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2610998343"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4894&detail4441=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-mon07",
    "parent": "gr-patrai",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Prophet Elijah Monastery, Patras",
    "local": "Ιερά Μονή Προφήτη Ηλία Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4927&detail4441=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2610274468"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4927&detail4441=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-mon08",
    "parent": "gr-patrai",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Saint Nicholas Monastery, Bala",
    "local": "Ιερά Μονή Αγίου Νικολάου Μπάλα (Παλαιομονάστηρον)",
    "seat": "Bala",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4926&detail4441=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2610459058"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4926&detail4441=1"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-mon09",
    "parent": "gr-patrai",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Holy Cross Monastery, Anthoupoli, Patras",
    "local": "Ιερά Μονή Τιμίου Σταυρού - Ανθούπολη Πατρών",
    "seat": "Patras",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/iera-moni-timiou-stavrou-patrwn"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2610422145"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/iera-moni-timiou-stavrou-patrwn"
    ],
    "contact_checked": "2026-11-28"
  },
  {
    "id": "gr-patrai-mon10",
    "parent": "gr-patrai",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Maritsa Monastery of the Dormition and Saint Marina",
    "local": "Ιερά Μονή Μαρίτσης (Κοίμησις Θεοτόκου & Αγίας Μαρίνας)",
    "seat": "Movri",
    "country": "GR",
    "sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4893&detail4441=1"
    ],
    "checked": "2026-11-28",
    "phones": [
      "2693091374"
    ],
    "contact_sources": [
      "https://www.i-m-patron.gr/?section=4438&language=el_GR&itemid4441=4893&detail4441=1"
    ],
    "contact_checked": "2026-11-28"
  }
]''')

# The detail pages also publish contact details in free text, beyond their
# structured telephone fields. These additions were read from those profiles.
DETAILS = {
    "4659": {"address": ["Αγίου Ανδρέου 201, 26222 Πάτρα Αχαΐας"],
             "founded": "Ο Ναός εγκαινιάσθηκε μεγαλόπρεπα στις 26 Σεπτεμβρίου 1974 και 66 χρόνια μετά την αρχική θεμελίωση του από τον αοίδιμο Μητροπολίτη Πατρών κ. Νικόδημο, προεξάρχοντος του Αρχιεπισκόπου Αθηνών κ. Σεραφείμ και συλλειτουργούντων 30 Αρχιερέων, καθώς και εκπροσώπων των Πατριαρχείων όπως αναφέρει και η εντοιχισμένη αναμνηστική πλάκα που βρίσκεται πάνω από το αριστερό επιτροπικό."},
    "4685": {"address": ["Τέρμα Αγίου Νικολάου 262 25 ΠΑΤΡΑ"],
             "phones": ["2610275022"], "emails": ["agiosnikolaospatron@gmail.com"]},
    "4691": {"address": ["ΙΕΡΑ ΜΗΤΡΟΠΟΛΙΣ ΠΑΤΡΩΝ, ΙΕΡΟΣ ΝΑΟΣ ΑΓΙΑΣ ΣΟΦΙΑΣ, Πλατεία Νίκης 7, Πάτρα Τ.Κ. 26441"]},
    "5437": {"address": ["Σμύρνης & Θουκυδίδου, Φιλοθέη Οβρυάς Πατρών, ΤΚ 26334"],
             "founded": "Ο Ιερός Ναός εθεμελιώθη το 2013 υπό του Σεβασμιωτάτου Μητροπολίτου Πατρών κ.κ. Χρυσοστόμου και οι εργασίες προχωρούν με τις φιλόθεες και φιλάγιες προσπάθειες των ανθρώπων που τέθηκαν επικεφαλής αυτής της προσπάθειας και όλων των κατοίκων της περιοχής."},
    "5413": {"address": ["Μιλτιάδου 20, 26442, Πάτρα"],
             "founded": "Θεμελιώθηκε το έτος 2000 και τα θυρανοίξια έγιναν το 2006 από τον σεβ. Μητροπολίτη Πατρών κ. Χρυσόστομο."},
    "5517": {"founded": "Ο ναός θεμελιώθηκε στις 11/10/1976 και εγκαινιάσθηκε στις 31/7/1977 από τον αείμνηστο Μητροπολίτη Πατρών Κυρό Νικόδημο, επί εφημερίου Δ. Αθανασοπούλου."},
    "5438": {"founded": "Δίπλα από αυτόν το Ναΐσκο ΒΔ κτίστηκε το 1884 ο μεγαλύτερος Ναός του Αγίου Ιωάννου του Προδρόμου που είναι και ο πολιούχος της Χρυσοπηγής (Σποδιάνας)."},
    "4853": {"phones": ["2610997649", "2610996399"],
             "services": ["Κάθε Σάββατο απόγευμα τελείται ο Εσπερινός της Κυριακής (ώρα 18:30 μ.μ.)"]},
    "4928": {"services": ["Στον Ι. Ναό τελείται κάθε Σάββατο η Θεία Λειτουργία, Ιερές Αγρυπνίες καθώς και Ιερές Ακολουθίες των Χαιρετισμών της Παναγίας."],
             "founded": "Παλαιότερη προφορική παράδοση αναφέρει, ότι κτίσθηκε από κάποια γυναίκα σε εκπλήρωση τάματος προς την Παναγία μας."},
    "4756": {"address": ["Ιερός Ναός Κοίμησις της Θεοτόκου, Ὀβρυά ΤΚ. 26500"],
             "founded": "Σύμφωνα με μαρτυρίες κτίσθηκε στα μέσα του 19ου αιώνα, μετά την Ελληνική Επανάσταση του 1821 ως ένα μικρό ναΐδριο."},
    "4718": {"emails": ["inagiouxaralampous@gmail.com"],
             "founded": "Έτσι φτάσαμε στην ευλογημένη ημέρα της θεμελίωσης του ιερού Ναού από τον Σεβασμιότατο Μητροπολίτη Πατρών κ. Χρυσόστομο ο οποίος έκανε τον αγιασμό της θεμελίωσης στις 26 Σεπτεμβρίου 2010 και από τότε ξεκίνησαν οι εργασίες."},
    "4709": {"address": ["Π.Ε.Ο. Πατρών - Πύργου 193 και Ιωάννου & Σοφίας, Stavropoulou, Vrachneika 250 02"]},
    "4698": {"address": ["Φαλήρου και Ύλου, Πάτρα 26333"],
             "emails": ["ioannisdim@hotmail.gr"]},
    "4697": {"address": ["Εφέσου 61 και Νικαίας"]},
    "4693": {"address": ["Αγίας Τριάδος και Μητροδώρου, Πάτρα, 26224"]},
    "4684": {"founded": "O Iερός Ναός του Αγίου Νεκταρίου Πατρών θεμελιώθηκε στις 26 Ιουνίου 1966 υπό του Μητροπολίτου Πατρών κυρού Κωνσταντίνου. Εγκαινιάστηκε στις 9 Νοεμβρίου 1968 υπό του ιδίου Ιεράρχου.",
             "services": ["Καθημερινά 6:45 π.μ. - 8:30 π.μ. - Όρθρος και Θεία Λειτουργία.", "Κάθε Τετάρτη 21:30 - 1:00 π.μ. Ιερά αγρυπνία υπέρ υγείας και ενισχύσως τόσο των αδελφών μας των καρκινοπαθών όσο και των συγγενών αυτών."]},
    "4678": {"address": ["Ελευθερίου Βενιζέλου 50, Τέρψη, Πάτρα"],
             "founded": "Ο Ιερός Ναός του Αγίου Ιωάννη Τερψης, γνωστότερος ως Ναός του Τιμίου Προδρόμου και του Οσίου Ιωάννη του Ρώσου στην Πάτρα, βρίσκεται επί της κεντρικής λεωφόρου Ελευθερίου Βενιζέλου και ανεγέρθηκε κατά την περίοδο 1997-2003."},
    "4676": {"founded": "Ο νέος ναός θεμελιώθηκε στις 5 Μαΐου του 1994, ημέρα της μνήμης της Αγίας μας, παρουσία των πολιτικών, δημοτικών και στρατιωτικών Αρχών της Πόλης μας, αλλά και πλήθους πιστών."},
    "4677": {"address": ["Π.Δέλτα 36 264 42 Πάτρα"],
             "phones": ["6945292565"], "emails": ["inikopoulos@gmail.com"]},
    "4852": {"emails": ["pxariton@gmail.com"]},
    "4666": {"address": ["Μιχαήλ Σούτσου 22, 26 332 ΠΑΤΡΑ"], "emails": ["agiosbasiliospatras@yahoo.gr"]},
    "4465": {"address": ["Νέα Εθνική Οδός Πατρών - Αθηνών 98, Πάτρα, 26443"]},
    "mon01": {"founded": "Πρόκειται για μία από τις παλαιότερες μονές της Ελλάδας, με την ίδρυσή της να τοποθετείται περίπου στον 10ο αιώνα , δηλαδή στην περίοδο που αναπτύσσεται ο μοναχισμός στον ελλαδικό χώρο."},
    "mon02": {"founded": "Η Ιερά Μονή ιδρύθηκε το 1315 από τον ιερομόναχο Ιωακείμ και τους δυο μοναχούς μαθητές του Ιωάσαφ και Παρθένιο."},
    "mon03": {"founded": "Η σημερινή Μονή θα πρέπει να οικοδομήθηκε μεταξύ των ετών 1715 - 1728 από τον ιερομόναχο Νεκτάριο, στον οποίο οι παραδόσεις αποδίδουν σπουδαίες ικανότητες, ακόμα και θαυματουργικές."},
    "mon04": {"founded": "Η Ιερά Μονή Χρυσοποδαριτίσσης ευρίσκεται δίπλα στο χωριό Κάλανος Νεζερών. Κτίστηκε τα τέλη του 12ου αιώνα και περιέχει χειρόγραφα από το 1309, καθώς και έγγραφα του 1635 από το Πατριαρχείο Κων/πόλεως προς το Μοναστήρι."},
    "mon05": {"founded": "Η αρχική μονή των Νοτενών κτίσθηκε μάλλον τον 16ο αι. (1530) πάνω από την σημερινή μονή, κοντά στην κορυφή του βουνού."},
    "mon06": {"founded": "Ο Κοφινιώτης αναφέρει ως έτος ιδρύσεως της Μονής το 1510."},
    "mon10": {"founded": "Η μονή τιμάται επ' ονόματι της Αγίας Μαρίνης, του Αγίου Γεωργίου και της Παναγίας (κοίμηση) και η ίδρυσή της τοποθετείται κατά τον ΙΖ΄ αιώνα"},
}
for _row in ROWS:
    _old_seat = _row["seat"]
    _seat = _old_seat.replace("oy", "ou").replace("ay", "av").replace("ey", "ev")
    _seat = _seat.replace("(ano)", "(Ano)").replace("(tzailo)", "(Tzailo)")
    if _seat != _old_seat:
        _row["seat"] = _seat
        _row["name"] = _row["name"].replace(_old_seat, _seat)
    _extra = DETAILS.get(_row["id"].removeprefix(PARENT + "-"))
    if _extra:
        _row.update(_extra)
        if _row.get("phones") or _row.get("emails"):
            _row["contact_sources"] = [_row["sources"][0]]
            _row["contact_checked"] = "2026-11-28"
ROWS.extend([
    {"id": "gr-patrai-regional-lakkopetra-paraskevi", "parent": PARENT,
     "kind": "parish", "rank": "Church", "name": "Saint Paraskevi Church, Lakkopetra",
     "local": "Αγία Παρασκευή", "seat": "Lakkopetra", "country": "GR",
     "sources": [REGIONS], "checked": "2026-11-28"},
    {"id": "gr-patrai-regional-petroto-george", "parent": PARENT,
     "kind": "parish", "rank": "Church", "name": "Saint George Church, Petroto",
     "local": "Άγιος Γεώργιος", "seat": "Petroto", "country": "GR",
     "sources": [REGIONS], "checked": "2026-11-28"},
])
ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}
EXPECTED_RANKS = {'Brotherhood Church': 2, 'Cemetery Church': 3, 'Church': 17, 'Country Chapel': 4, 'Institutional Church': 8, 'Metropolitan Cathedral': 1, 'Metropolitan Chapel': 4, 'Monastery': 10, 'Parish Chapel': 8, 'Parish Church': 191}

def clean_page(value):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", value)).split())

def fetch(url):
    request = Request(url, headers={"User-Agent": "Mozilla/5.0 Plithos directory audit"})
    with urlopen(request, timeout=35) as response:
        if "html" not in response.headers.get("Content-Type", "").lower():
            raise ValueError("not HTML: " + url)
        return response.read().decode("utf-8", "replace")

def fetch_monastery_category(category):
    url = ("https://www.i-m-patron.gr/action/4891/setFilter?section=4438"
           "&language=el_GR&tmpvars%5B4891%5D%5Bmoduleid%5D=4891")
    body = ("filter4891=" + category).encode("ascii")
    request = Request(url, data=body, headers={"User-Agent": "Mozilla/5.0 Plithos directory audit"})
    with urlopen(request, timeout=35) as response:
        assert "html" in response.headers.get("Content-Type", "").lower()
        return response.read().decode("utf-8", "replace")

def catalog_links(page):
    matches = re.findall(r'<a itemprop="url"[^>]+href="([^\"]+)"><span class="itemname" itemprop="name">', page)
    return {"https://www.i-m-patron.gr" + html.unescape(x) for x in matches}

def regional_rows(page):
    trs = re.findall(r"<tr\b[^>]*>(.*?)</tr>", page, re.I | re.S)
    count = 0
    for tr in trs:
        cells = re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", tr, re.I | re.S)
        if len(cells) >= 2 and clean_page(cells[0]) != "Περιοχή":
            count += 1
    return count

def build():
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    ids, signatures = set(), set()
    rows = []
    for row in ROWS:
        assert row["id"] not in ids and row["parent"] == PARENT
        ids.add(row["id"])
        assert row["name"] and row["local"] and row["seat"] and row["country"] == "GR"
        assert row["sources"] and len(row["sources"]) <= 3
        assert all(u.startswith("https://") for u in row["sources"])
        signature = (row["local"], row["seat"], row["sources"][0])
        assert signature not in signatures, row["id"]
        signatures.add(signature)
        assert not any(c in json.dumps(row, ensure_ascii=False)
                       for c in "\u2013\u2014\u2018\u2019\u201c\u201d")
        assert all(re.fullmatch(r"[0-9]{10}", p) for p in row.get("phones", []))
        if row.get("phones") or row.get("emails"):
            assert row.get("contact_sources") and row.get("contact_checked")
        clean = dict(row)
        clean["cite"] = list(row["sources"])
        rows.append(clean)
    assert len(ROWS) == 248 and sum(r["kind"] == "monastery" for r in ROWS) == 10
    assert Counter(r["rank"] for r in ROWS) == EXPECTED_RANKS
    assert ledger["official_church_links"] == 238 and ledger["published_linked_churches"] == 236
    assert ledger["published_regional_only"] == 2
    assert ledger["official_monastery_links"] == 12 and ledger["published_monasteries"] == 10
    assert ledger["regional_table_body_rows"] == 187 and ledger["published_total"] == 248
    mapped = ledger["regional_mapping"]
    assert len(mapped) == 187 and len({item["id"] for item in mapped}) == 187
    assert {item["id"] for item in mapped} - ids == {"gr-patrai-4819"}
    assert not any(c in json.dumps(ledger, ensure_ascii=False)
                   for c in "\u2013\u2014\u2018\u2019\u201c\u201d")
    return {PARENT: {"v": 1, "parent": PARENT, "country": "GR", "rows": rows}}

def check_live():
    roster, monasteries, regions = (fetch(u) for u in (ROSTER, MONASTERIES, REGIONS))
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    links = catalog_links(roster)
    assert len(links) == 238, "church catalog count changed"
    assert len([u for u in links if "itemid4337=" in u]) == 236
    assert len(catalog_links(monasteries)) == 12, "monastery catalog count changed"
    assert [len(catalog_links(fetch_monastery_category(category)))
            for category in ("4882", "4883", "4884")] == [3, 5, 2]
    assert regional_rows(regions) == 187, "regional table count changed"
    region_pairs = set()
    for tr in re.findall(r"<tr\b[^>]*>(.*?)</tr>", regions, re.I | re.S):
        cells = re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", tr, re.I | re.S)
        if len(cells) >= 2:
            region_pairs.add((clean_page(cells[0]), clean_page(cells[1])))
    assert all((item["place"], item["name"]) in region_pairs
               for item in ledger["regional_mapping"]), "regional roster changed"
    for row in ROWS:
        if row["sources"][0] == REGIONS:
            continue
        catalog = monasteries if row["kind"] == "monastery" else roster
        assert row["sources"][0] in catalog_links(catalog), row["id"]
    urls = {row["sources"][0] for row in ROWS if row["sources"][0] != REGIONS}
    urls.update({u for u in links if "itemid4337=5420" in u or "itemid4337=4819" in u})
    urls = sorted(urls)
    with ThreadPoolExecutor(max_workers=8) as executor:
        pages = dict(zip(urls, executor.map(fetch, urls)))
    pages[REGIONS] = regions
    categories = Counter()
    for url in links:
        match = re.search(r'<span class="label">Είδος Ναού:\s*</span>.*?'
                          r'<span class="group_add_text">(.*?)</span>',
                          pages[url], re.S)
        categories[clean_page(match.group(1)) if match else ""] += 1
    assert categories == {
        "ΕΝΟΡΙΑΚΟΣ ΝΑΟΣ": 192, "ΠΑΡΕΚΚΛΗΣΙΟ": 8,
        "ΝΑΟΣ ΠΕΡΙΣΤΑΣΙΑΚΗΣ ΛΕΙΤΟΥΡΓΙΑΣ": 9, "ΙΔΡΥΜΑΤΙΚΟΣ ΝΑΟΣ": 8,
        "": 6, "ΕΞΩΚΚΛΗΣΙΟ": 4, "ΜΗΤΡΟΠΟΛΙΤΙΚΟ ΠΑΡΕΚΚΛΗΣΙΟ": 4,
        "ΚΟΙΜΗΤΗΡΙΑΚΟΣ ΝΑΟΣ": 3, "ΝΑΟΣ ΑΔΕΛΦΟΤΗΤΑΣ": 2,
        "ΚΑΘΕΔΡΙΚΟΣ / ΜΗΤΡΟΠΟΛΙΤΙΚΟΣ ΝΑΟΣ": 1,
        "ΜΟΝΑΣΤΗΡΙΑΚΟΣ ΝΑΟΣ / ΜΕΤΟΧΙ ΙΕΡΑΣ ΜΟΝΗΣ": 1,
    }, "church categories changed"
    for row in ROWS:
        page = pages[row["sources"][0]]
        text = clean_page(page).replace("\u2013", "-").replace("\u2014", "-")
        assert " ".join(row["local"].split()) in text, row["id"]
        if row["sources"][0] == REGIONS:
            place = "Λακκόπετρα" if row["id"].endswith("paraskevi") else "Πετρωτόν"
            assert any(place in clean_page(tr) and row["local"] in clean_page(tr)
                       for tr in re.findall(r"<tr\b[^>]*>(.*?)</tr>", regions, re.I | re.S))
        # Restrict contact verification to the individual record before the footer.
        body = page.split('id="mod1902')[0]
        digits = re.sub(r"\D", "", clean_page(body))
        assert all(phone in digits for phone in row.get("phones", [])), row["id"]
        assert all(email.lower() in body.lower() for email in row.get("emails", [])), row["id"]
    print("Patras live: 238 church links, 12 monastery links, 187 regional rows,", len(urls), "individual profiles")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    parser.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    data = build()
    if args.check_live: check_live()
    if args.dump: print(json.dumps(data, ensure_ascii=False, indent=2))
    else: print("Patras:", len(ROWS), "unique bodies validated")

if __name__ == "__main__":
    main()
