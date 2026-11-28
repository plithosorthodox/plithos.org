#!/usr/bin/env python3
"""Standalone source snapshot for the Metropolis of Nea Ionia."""
import argparse
from collections import Counter
import copy
import html
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

PARENT = "gr-nea-ionia"
ROSTER = "https://www.nif.gr/enories/"
LEDGER = Path(__file__).resolve().parent / "directory_candidates" / "nea_ionia_country.json"
ROWS = json.loads(r'''[
  {
    "id": "gr-nea-ionia-p01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Stephen Parish Church, Nea Ionia",
    "local": "Ιερός Ναός Αγίου Στεφάνου",
    "seat": "Nea Ionia",
    "country": "GR",
    "address": [
      "Αγίας Όλγας και Παλαιολόγου 1, 142 33, Νέα Ιωνία"
    ],
    "phones": [
      "2102791739"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-naos-agiou-stefanou/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-naos-agiou-stefanou/",
      "https://www.nif.gr/enories/",
      "https://agios-ste-anos-sa-rampoleos-neas-ionias-attikis1.webnode.gr/"
    ],
    "checked": "2026-11-28",
    "site": "https://agios-ste-anos-sa-rampoleos-neas-ionias-attikis1.webnode.gr/"
  },
  {
    "id": "gr-nea-ionia-p02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Cathedral Church",
    "name": "Saints Constantine and Helen Cathedral Church, Nea Ionia",
    "local": "Ιερός Καθεδρικός Ναός Αγίων Κωνσταντίνου & Ελένης",
    "seat": "Nea Ionia",
    "country": "GR",
    "address": [
      "Πλατ. Αγίου Κωνσταντίνου 18, 14231, Νέα Ιωνία"
    ],
    "phones": [
      "2102798235"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-kathedrikos-naos-agion-konstantinou-elenis/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-kathedrikos-naos-agion-konstantinou-elenis/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p02-c01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Kosmas of Aetolia Chapel at Saints Constantine and Helen Church, Nea Ionia",
    "local": "Αγίου Κοσμά Αιτωλού",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-kathedrikos-naos-agion-konstantinou-elenis/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p02-c02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Seraphim of Sarov Chapel at Saints Constantine and Helen Church, Nea Ionia",
    "local": "Οσίου Σεραφείμ Σάρωφ",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-kathedrikos-naos-agion-konstantinou-elenis/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p03",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Spyridon Parish Church, Nea Ionia",
    "local": "Ιερός Ναός Αγίου Σπυρίδωνος",
    "seat": "Nea Ionia",
    "country": "GR",
    "address": [
      "Ελευθερίου Βενιζέλου 132, 142 31, Νέα Ιωνία"
    ],
    "phones": [
      "2102791310"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-naos-agiou-spuridonos/",
      "https://agiosspyridonneasionias.wordpress.com/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-naos-agiou-spuridonos/",
      "https://www.nif.gr/enories/",
      "https://agiosspyridonneasionias.wordpress.com/"
    ],
    "checked": "2026-11-28",
    "site": "https://agiosspyridonneasionias.wordpress.com/",
    "emails": [
      "agiosspyridonneasionias@gmail.com"
    ]
  },
  {
    "id": "gr-nea-ionia-p03-c01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Holy Apostles Chapel at Saint Spyridon Church, Nea Ionia",
    "local": "Αγίων Αποστόλων",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-naos-agiou-spuridonos/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p03-c02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Meeting of the Lord Chapel at Saint Spyridon Church, Nea Ionia",
    "local": "Υπαπαντής",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-naos-agiou-spuridonos/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p04",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Parish Church, Nea Ionia",
    "local": "Ιερός Ναός Αγίου Γεωργίου",
    "seat": "Nea Ionia",
    "country": "GR",
    "address": [
      "Πατριάρχου Ιωακείμ 3, 142 34, Νέα Ιωνία"
    ],
    "phones": [
      "2102799110"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-naos-agiou-georgiou/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-naos-agiou-georgiou/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p04-c01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Panteleimon Chapel at Saint George Church, Nea Ionia",
    "local": "Αγίου Παντελεήμονος",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-naos-agiou-georgiou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p04-c02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Nektarios of Vryoula Chapel at Saint George Church, Nea Ionia",
    "local": "Αγίου Νεκταρίου εκ Βρυούλων",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-naos-agiou-georgiou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p04-c03",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Demetrius Chapel at Saint George Church, Nea Ionia",
    "local": "Αγίου Δημητρίου",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-naos-agiou-georgiou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p05",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Metropolitan Church",
    "name": "Holy Unmercenaries Metropolitan Church, Nea Ionia",
    "local": "Ιερός Μητροπολιτικός Ναός Αγίων Αναργύρων",
    "seat": "Nea Ionia",
    "country": "GR",
    "address": [
      "Πλατ. Αγίων Αναργύρων, 142 31, Νέα Ιωνία"
    ],
    "phones": [
      "2102791112"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-mitropolitikos-naos-agion-anarguron/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-mitropolitikos-naos-agion-anarguron/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p05-c01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Lawrence Chapel at Holy Unmercenaries Church, Nea Ionia",
    "local": "Αγίου Λαυρεντίου",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-mitropolitikos-naos-agion-anarguron/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p05-c02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Phanourios Chapel at Holy Unmercenaries Church, Nea Ionia",
    "local": "Αγιου Φανουρίου",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-mitropolitikos-naos-agion-anarguron/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p05-c03",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Three Hierarchs Chapel at Holy Unmercenaries Church, Nea Ionia",
    "local": "Τριών Ιεραρχών",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-mitropolitikos-naos-agion-anarguron/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p06",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Life-Giving Spring Parish Church, Nea Ionia",
    "local": "Ιερός Ναός Ζωοδόχου Πηγής",
    "seat": "Nea Ionia",
    "country": "GR",
    "address": [
      "Πλατ. Ζωοδόχου Πηγής, 142 34, Νέα Ιωνία"
    ],
    "phones": [
      "2102792111"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-zoodoxou-pigis/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-zoodoxou-pigis/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p06-c01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Barbara Chapel at Life-Giving Spring Church, Nea Ionia",
    "local": "Αγίας Βαρβάρας",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-zoodoxou-pigis/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p06-c02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saints Gerasimos and Arsenios of Cappadocia Chapel at Life-Giving Spring Church, Nea Ionia",
    "local": "Οσίων Γερασίμου και Αρσενίου του Καππαδόκου",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-zoodoxou-pigis/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p06-c03",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Charalambos Chapel at Life-Giving Spring Church, Nea Ionia",
    "local": "Αγίου Χαραλάμπους",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-zoodoxou-pigis/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p06-c04",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Holy Theodores Chapel at Life-Giving Spring Church, Nea Ionia",
    "local": "Αγίων Θεοδώρων",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-zoodoxou-pigis/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p07",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Nea Ionia",
    "local": "Ιερός Ναός Κοιμήσεως Θεοτόκου",
    "seat": "Nea Ionia",
    "country": "GR",
    "address": [
      "Τριαντ. Αυγερινού 16, 142 33, Νέα Ιωνία"
    ],
    "phones": [
      "2102792900"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-koimiseos-theotokou/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-koimiseos-theotokou/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p07-c01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Eleutherios Chapel at Dormition of the Theotokos Church, Nea Ionia",
    "local": "Αγίου Ελευθερίου",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-koimiseos-theotokou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p07-c02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Demetrius Chapel at Dormition of the Theotokos Church, Nea Ionia",
    "local": "Αγίου Δημητρίου",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-koimiseos-theotokou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p08",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Annunciation of the Theotokos Parish Church, Nea Ionia",
    "local": "Ιερός Ναός Ευαγγελισμού Θεοτόκου",
    "seat": "Nea Ionia",
    "country": "GR",
    "address": [
      "Πλατ. Ελευθερίας, 142 33, Νέα Ιωνία"
    ],
    "phones": [
      "2102750408"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-euaggelismou-theotokou/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-euaggelismou-theotokou/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p08-c01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Nicholas Chapel at Annunciation of the Theotokos Church, Nea Ionia",
    "local": "Αγίου Νικολάου",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-euaggelismou-theotokou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p08-c02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Catherine Chapel at Annunciation of the Theotokos Church, Nea Ionia",
    "local": "Αγίας Αικατερίνης",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-euaggelismou-theotokou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p09",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Eustathios Parish Church, Nea Ionia",
    "local": "Ιερός Ναός Αγίου Ευσταθίου",
    "seat": "Nea Ionia",
    "country": "GR",
    "address": [
      "Πλατ. Αγίου Ευσταθίου, 142 33, Νέα Ιωνία"
    ],
    "phones": [
      "2102794282"
    ],
    "contact_sources": [
      "https://www.nif.gr/enories/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-agiou-efstathiou/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p10",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Anastasia the Deliverer from Potions Parish Church, Nea Ionia",
    "local": "Ιερός Ναός Αγίας Αναστασίας Φαρμακολυτρίας",
    "seat": "Nea Ionia",
    "country": "GR",
    "address": [
      "Πλατεία Αγίας Αναστασίας, 142 32, Νέα Ιωνία"
    ],
    "phones": [
      "2102516655"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-agias-anastasias-farmakolutrias/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-agias-anastasias-farmakolutrias/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p10-c01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Paraskevi Chapel at Saint Anastasia the Deliverer from Potions Church, Nea Ionia",
    "local": "Αγίας Παρασκευής",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-agias-anastasias-farmakolutrias/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p10-c02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Phanourios Chapel at Saint Anastasia the Deliverer from Potions Church, Nea Ionia",
    "local": "Αγίου Φανουρίου",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-agias-anastasias-farmakolutrias/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p11",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Euphemia Parish Church, Nea Chalkidona",
    "local": "Ιερός Ναός Αγίας Ευφημίας",
    "seat": "Nea Chalkidona",
    "country": "GR",
    "address": [
      "Αγίας Ευφημίας, 143 43, Νέα Χαλκηδόνα"
    ],
    "phones": [
      "2102511058"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agias-effimias/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agias-effimias/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p12",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Annunciation of the Theotokos Parish Church, Nea Chalkidona",
    "local": "Ιερός Ναός Ευαγγελισμού Θεοτόκου",
    "seat": "Nea Chalkidona",
    "country": "GR",
    "address": [
      "Σουλίου και Καραολή, 143 43, Νέα Χαλκηδόνα"
    ],
    "phones": [
      "2102518718"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-tou-euaggelismou-theotokou/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-tou-euaggelismou-theotokou/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p13",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Basil the Great and Saint Kosmas of Aetolia Parish Church, Nea Philadelphia",
    "local": "Ιερός Ναός Αγίων Βασιλείου Μεγάλου και Κοσμά Αιτωλού",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "address": [
      "Θεμιστοκλή Σοφούλη 24, 143 42, Νέα Φιλαδέλφεια"
    ],
    "phones": [
      "2102527723"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agion-basileiou-megalou-kai-kosma-aitolou/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agion-basileiou-megalou-kai-kosma-aitolou/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p13-c01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Menas Chapel at Saint Basil the Great and Saint Kosmas of Aetolia Church, Nea Philadelphia",
    "local": "Αγίου Μηνά",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agion-basileiou-megalou-kai-kosma-aitolou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p13-c02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Nektarios Chapel at Saint Basil the Great and Saint Kosmas of Aetolia Church, Nea Philadelphia",
    "local": "Αγίου Νεκταρίου",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agion-basileiou-megalou-kai-kosma-aitolou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p13-c03",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Demetrius Chapel at Saint Basil the Great and Saint Kosmas of Aetolia Church, Nea Philadelphia",
    "local": "Αγίου Δημητρίου",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agion-basileiou-megalou-kai-kosma-aitolou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p13-c04",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Gregory V of Constantinople Chapel at Saint Basil the Great and Saint Kosmas of Aetolia Church, Nea Philadelphia",
    "local": "Αγίου Γρηγορίου του Ε' Κωνσταντινουπόλεως",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agion-basileiou-megalou-kai-kosma-aitolou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p13-c05",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Paraskevi Chapel at Saint Basil the Great and Saint Kosmas of Aetolia Church, Nea Philadelphia",
    "local": "Αγίας Παρασκευής",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agion-basileiou-megalou-kai-kosma-aitolou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p14",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Marina Parish Church, Nea Philadelphia",
    "local": "Ιερός Ναός Αγίας Μαρίνης",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "address": [
      "Αγίας Μαρίνης, 143 42, Νέα Φιλαδέλφεια"
    ],
    "phones": [
      "2102752136"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agias-marinis/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agias-marinis/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p14-c01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Demetrius Chapel at Saint Marina Church, Nea Philadelphia",
    "local": "Αγίου Δημητρίου",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agias-marinis/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p14-c02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saints Constantine and Helen Chapel at Saint Marina Church, Nea Philadelphia",
    "local": "Αγίων Κωνσταντίνου και Ελένης",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agias-marinis/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p15",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint John Parish Church, Nea Philadelphia",
    "local": "Ιερός Ναός Αγίου Ιωάννου",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "address": [
      "Αγίου Ιωάννου 53, 143 42, Νέα Φιλαδέλφεια"
    ],
    "phones": [
      "2102520744"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agiou-ioannou/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agiou-ioannou/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p16",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Holy Trinity Parish Church, Nea Philadelphia",
    "local": "Ιερός Ναός Αγίας Τριάδος",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "address": [
      "Σμύρνης, 143 41, Νέα Φιλαδέλφεια"
    ],
    "phones": [
      "2102510284"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agias-triados/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agias-triados/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p16-c01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Athanasius the Great Chapel at Holy Trinity Church, Nea Philadelphia",
    "local": "Αγίου Αθανασίου του Μεγάλου",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agias-triados/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p16-c02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Catherine Chapel at Holy Trinity Church, Nea Philadelphia",
    "local": "Αγίας Αικατερίνης",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agias-triados/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p17",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Cathedral Church",
    "name": "Dormition of the Theotokos Cathedral Church, Nea Philadelphia",
    "local": "Ιερός Καθεδρικός Ναός Κοιμήσεως Θεοτόκου",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "address": [
      "Κοιμήσεως Θεοτόκου 24, 14341, Νέα Φιλαδέλφεια"
    ],
    "phones": [
      "2102511296"
    ],
    "contact_sources": [
      "https://www.panagiafiladelfeias.gr/pages/contact"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-kathedrikos-naos-koimiseos-theotokou/",
      "https://www.panagiafiladelfeias.gr/pages/contact",
      "https://www.panagiafiladelfeias.gr/"
    ],
    "checked": "2026-11-28",
    "site": "https://www.panagiafiladelfeias.gr/"
  },
  {
    "id": "gr-nea-ionia-p17-c01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Anastasia the Deliverer from Potions Chapel at Dormition of the Theotokos Church, Nea Philadelphia",
    "local": "Αγίας Αναστασίας Φαρμακολυτρίας",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-kathedrikos-naos-koimiseos-theotokou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p17-c02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Photini Chapel at Dormition of the Theotokos Church, Nea Philadelphia",
    "local": "Αγίας Φωτεινή",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-kathedrikos-naos-koimiseos-theotokou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p17-c03",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Phanourios Chapel at Dormition of the Theotokos Church, Nea Philadelphia",
    "local": "Αγίου Φανουρίου",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-kathedrikos-naos-koimiseos-theotokou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p17-c04",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Luke the Physician Chapel at Dormition of the Theotokos Church, Nea Philadelphia",
    "local": "Αγίου Λουκά του Ιατρού",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-kathedrikos-naos-koimiseos-theotokou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p18",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Transfiguration of the Saviour Parish Church, Nea Ionia",
    "local": "Ιερός Ναός Μεταμορφώσεως του Σωτήρος",
    "seat": "Nea Ionia",
    "country": "GR",
    "address": [
      "Τήνου καί Ρούμελης, 142 36, Νέα Ιωνία"
    ],
    "phones": [
      "2102791190"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-metamorfoseos-tou-sotiros/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-metamorfoseos-tou-sotiros/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p18-c01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Charalambos Chapel at Transfiguration of the Saviour Church, Nea Ionia",
    "local": "Αγίου Χαραλάμπους",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-metamorfoseos-tou-sotiros/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p18-c02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Dionysios Chapel at Transfiguration of the Saviour Church, Nea Ionia",
    "local": "Αγίου Διονυσίου",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-metamorfoseos-tou-sotiros/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p18-c03",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Nektarios Chapel at Transfiguration of the Saviour Church, Nea Ionia",
    "local": "Αγίου Νεκταρίου",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-metamorfoseos-tou-sotiros/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p19",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint George Parish Church, Neo Irakleio",
    "local": "Ιερός Ναός Αγίου Γεωργίου",
    "seat": "Neo Irakleio",
    "country": "GR",
    "address": [
      "Πλατ. Αγίου Γεωργίου, 141 22, Νέο Ηράκλειο"
    ],
    "phones": [
      "2102816701"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-tou-agiou-georgiou/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-tou-agiou-georgiou/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p20",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Saint Nektarios Parish Church, Neo Irakleio",
    "local": "Ιερός Ναός Αγίου Νεκταρίου",
    "seat": "Neo Irakleio",
    "country": "GR",
    "address": [
      "Αγίου Νεκταρίου 38, 141 21, Νέο Ηράκλειο"
    ],
    "phones": [
      "2102826198"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-agiou-nektariou/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-agiou-nektariou/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p20-c01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saints Raphael, Nicholas and Irene Chapel at Saint Nektarios Church, Neo Irakleio",
    "local": "Αγίων Ραφαήλ Νικολάου και Ειρήνης",
    "seat": "Neo Irakleio",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-agiou-nektariou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p20-c02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Savvas of Kalymnos Chapel at Saint Nektarios Church, Neo Irakleio",
    "local": "Οσίου Σάββα του εν Καλύμνῳ",
    "seat": "Neo Irakleio",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-agiou-nektariou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p20-c03",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Apostle Paul Chapel at Saint Nektarios Church, Neo Irakleio",
    "local": "Αποστόλου Παύλου (εις το υπόγειο Παρεκκλήσιο)",
    "seat": "Neo Irakleio",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-agiou-nektariou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p21",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Dormition of the Theotokos Parish Church, Neo Irakleio",
    "local": "Ιερός Ναός Κοιμήσεως Θεοτόκου",
    "seat": "Neo Irakleio",
    "country": "GR",
    "address": [
      "Ευτυχίας 28, 141 22, Νέο Ηράκλειο"
    ],
    "phones": [
      "2102820143"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-koimiseos-tis-theotokou/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-koimiseos-tis-theotokou/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p21-c01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Private Chapel",
    "name": "Saint Spyridon Chapel at Dormition of the Theotokos Church, Neo Irakleio",
    "local": "Αγίου Σπυρίδωνος",
    "seat": "Neo Irakleio",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-koimiseos-tis-theotokou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p21-c02",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Private Chapel",
    "name": "Saint Paraskevi Chapel at Dormition of the Theotokos Church, Neo Irakleio",
    "local": "Αγίας Παρασκευής (επί της οδού Ματρώζου αμφότερα)",
    "seat": "Neo Irakleio",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-koimiseos-tis-theotokou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p22",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Cathedral Church",
    "name": "Holy Trinity Cathedral Church, Neo Irakleio",
    "local": "Ιερός Καθεδρικός Ναός Αγίας Τριάδος",
    "seat": "Neo Irakleio",
    "country": "GR",
    "address": [
      "Πλατ. Αγίας Τριάδος, 141 21, Νέο Ηράκλειο"
    ],
    "phones": [
      "2102798970"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-kathedrikos-naos-agias-triados/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-kathedrikos-naos-agias-triados/",
      "https://www.nif.gr/enories/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-mon01",
    "parent": "gr-nea-ionia",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Monastery of Panagia Panachrantos, Neo Irakleio",
    "local": "Ανδρώα Ιερά Μονή Παναγίας Πανάχραντου",
    "seat": "Neo Irakleio",
    "country": "GR",
    "address": [
      "Μακρυγιάννη 10, 141 21, Νέο Ηράκλειο"
    ],
    "phones": [
      "2102790780"
    ],
    "contact_sources": [
      "https://www.nif.gr/mitropoli/ieres-mones/androa-iera-moni-panagias-panaxrantou/"
    ],
    "contact_checked": "2026-11-28",
    "sources": [
      "https://www.nif.gr/mitropoli/ieres-mones/androa-iera-moni-panagias-panaxrantou/",
      "https://www.nif.gr/ieres-mones/",
      "https://www.nif.gr/ta-nea-mas/themata-pisteos/i-idrysi-kai-i-istoria-tis-i-m-neas-ionias-filadelfeias-irakleiou-kai-xalkidonos/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-mon01-c01",
    "parent": "gr-nea-ionia",
    "kind": "monastery",
    "rank": "Monastery Chapel",
    "name": "Saint Barbara Chapel at Panagia Panachrantos Monastery, Neo Irakleio",
    "local": "Αγίας Βαρβάρας",
    "seat": "Neo Irakleio",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/ieres-mones/androa-iera-moni-panagias-panaxrantou/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-mon02",
    "parent": "gr-nea-ionia",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Monastery of Saint Jerome and Panagia Fovera Prostasia, Skourta",
    "local": "Ιερά Γυναικεία Μονή Οσίου Ιερωνύμου - Παναγίας Φοβεράς Προστασίας εις Σκούρτα Βοιωτίας",
    "seat": "Skourta",
    "country": "GR",
    "sources": [
      "https://www.nif.gr/mitropoli/ieres-mones/iera-gunaikeia-moni-osiou-ieronumou-panagias-foberas-prostasias-eis-skourta-boiotias/",
      "https://www.ecclesiagreece.gr/ecclesiajoomla/index.php/el/metropoleis/neas-ionias-kai-philadelpheias"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-chapel01",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Private Chapel",
    "name": "Saint George Chapel, Nea Philadelphia",
    "local": "Παρεκκλήσιον Αγίου Γεωργίου Ν. Φιλαδέλφειας",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "address": [
      "Θεμ. Σοφούλη 11 και Φιλαδελφείας, Νέα Φιλαδέλφεια"
    ],
    "founded": "Το επί της οδού Θεμ .Σοφούλη 11 και Φιλαδελφείας Παρεκκλήσιο του Aγίου Γεωργίου ιδρύθηκε το έτος 1862 στα κτήματα της οικογενείας Καραντινού στην ιδιοκτησία της οποίας παραμένει μέχρι σήμερα.",
    "sources": [
      "https://www.nif.gr/mitropoli/parekklisia/parekklision-agiou-georgiou-n-filadelfeias/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-george-ioniko",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Institutional Church",
    "name": "Saint George of Neapolis Church at the Ionian Centre, Nea Ionia",
    "local": "Ιερού Ναού Αγίου Γεωργίου του Νεαπολίτου",
    "seat": "Nea Ionia",
    "country": "GR",
    "address": [
      "Λεωφ. Ηρακλείου 141, Νέα Ιωνία"
    ],
    "services": [
      "Καθημερινά",
      "Ώρες 07:30-09:30π.μ: Θεία Λειτουργία",
      "Ώρα 6:00μ.μ.: Εσπερινός και Ιερά Παράκληση.",
      "Κάθε Κυριακή",
      "Ώρες 07:00-10:00π.μ.: Θεία Λειτουργία",
      "Κάθε Τετάρτη",
      "Ώρα 7:00 μ.μ.: Εσπερινή Θεία Λειτουργία"
    ],
    "sources": [
      "https://www.nif.gr/ta-nea-mas/anakoinoseis/programma-akolouthion-ierou-naou-agiou-georgiou-tou-neapolitou-sto-ioniko-kentro-2026/",
      "https://www.nif.gr/ta-nea-mas/anakoinoseis/metakomidi-ierou-skinomatos-agiou-georgiou-tou-neapolitou-kai-thyranoixia-neou-ierou-naou-sto-ioniko-kentro-tis-i-m-neas-ionias-2026/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-metropolitan-paraskevi",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Metropolitan Chapel",
    "name": "Saint Paraskevi Metropolitan Chapel, Nea Ionia",
    "local": "Μητροπολιτικό Παρεκκλήσιο Αγίας Παρασκευής",
    "seat": "Nea Ionia",
    "country": "GR",
    "address": ["Ηρακλείου 340, Νέα Ιωνία"],
    "sources": [
      "https://www.nif.gr/ta-nea-mas/anakoinoseis/agrypnia-agion-theopatoron-ioakeim-kai-annis-sto-mitropolitiko-parekklisio-agias-paraskeuis-sti-n-ionia-2026/",
      "https://www.nif.gr/ta-nea-mas/omilies-imerides-sunedrion/xrysoun-iobilaion-i-m-neas-ionias-filadelfeias-irakleiou-kai-xalkidonos-1974-2024/"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p01-olga",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Parish Chapel",
    "name": "Saint Olga Chapel at Saint Stephen Church, Nea Ionia",
    "local": "Αγίας Όλγας της Ισαποστόλου",
    "seat": "Nea Ionia",
    "country": "GR",
    "sources": ["https://www.nif.gr/mitropoli/a-arxieratiki-periferia/ieros-naos-agiou-stefanou/"],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p13-private-nicholas",
    "parent": "gr-nea-ionia",
    "kind": "parish",
    "rank": "Private Chapel",
    "name": "Saint Nicholas Private Chapel in the Parish of Saints Basil and Kosmas, Nea Philadelphia",
    "local": "Αγίου Νικολάου",
    "seat": "Nea Philadelphia",
    "country": "GR",
    "sources": ["https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agion-basileiou-megalou-kai-kosma-aitolou/"],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p09-c01", "parent": "gr-nea-ionia", "kind": "parish", "rank": "Parish Chapel",
    "name": "Saint Irene Chrysovalantou Chapel at Saint Eustathios Church, Nea Ionia",
    "local": "Οσίας Ειρήνης Χρυσοβαλάντου", "seat": "Nea Ionia", "country": "GR",
    "sources": ["https://www.nif.gr/mitropoli/b-arxieratiki-periferia/ieros-naos-agiou-efstathiou/"], "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p11-c01", "parent": "gr-nea-ionia", "kind": "parish", "rank": "Parish Chapel",
    "name": "Saint Nektarios Chapel at Saint Euphemia Church, Nea Chalkidona",
    "local": "Αγίου Νεκταρίου", "seat": "Nea Chalkidona", "country": "GR",
    "sources": ["https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-agias-effimias/"], "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p12-c01", "parent": "gr-nea-ionia", "kind": "parish", "rank": "Parish Chapel",
    "name": "Saint Sophia Chapel at Annunciation Church, Nea Chalkidona",
    "local": "Αγίας Σοφίας", "seat": "Nea Chalkidona", "country": "GR",
    "sources": ["https://www.nif.gr/mitropoli/c-arxieratiki-periferia/ieros-naos-tou-euaggelismou-theotokou/"], "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-p19-c01", "parent": "gr-nea-ionia", "kind": "parish", "rank": "Parish Chapel",
    "name": "Saint Phanourios Chapel at Saint George Church, Neo Irakleio",
    "local": "Αγίου Φανουρίου", "seat": "Neo Irakleio", "country": "GR",
    "sources": ["https://www.nif.gr/mitropoli/d-arxieratiki-periferia/ieros-naos-tou-agiou-georgiou/"], "checked": "2026-11-28"
  },
  {
    "id": "gr-nea-ionia-panachrantos-nicholas-metochion", "parent": "gr-nea-ionia", "kind": "monastery", "rank": "Monastery Metochion",
    "name": "Saint Nicholas Hesychasterion, Panachrantos Monastery Metochion, Aianteio",
    "local": "Ησυχαστήριον Αγίου Νικολάου εις Αιάντειον Σαλαμίνος",
    "seat": "Aianteio", "country": "GR", "phones": ["2104662033"],
    "contact_sources": ["https://www.nif.gr/mitropoli/ieres-mones/androa-iera-moni-panagias-panaxrantou/"],
    "contact_checked": "2026-11-28",
    "sources": ["https://www.nif.gr/mitropoli/ieres-mones/androa-iera-moni-panagias-panaxrantou/"], "checked": "2026-11-28"
  }
]''')

# Founding statements are quoted from the same individual parish profiles.
FOUNDING = {
    "p01": "Ο παλαιός ξύλινος Ναός ανεγέρθη το 1924 και χρησιμοποιήθηκε έως 1936. Το 1926 εθεμελιώθη ο νυν Ναός και ενεκαινιάσθη την 4ην Ιουνίου 1950 υπό του Επισκόπου Ευρίπου Αλεξίου.",
    "p02": "Ο Ιερός Ναός Αγίου Κωνσταντίνου καί Ελένης ιδρύθηκε το 1964.",
    "p03": "Ο παλαιός τσιμεντόλιθος Ναός ανεγέρθη το 1958. Ο νυν εθεμελιώθη την 29η Ιουνίου 1988 και ενεκαινιάσθη την 20η Νοεμβρίου 1994 υπό του Μητροπολίτου Νέας Ιωνίας και Φιλαδέλφειας Κωνσταντίνου.",
    "p04": "Εθεμελιώθη το 1929 και ενεκαινιάσθη την 10η Ιουλίου 1938 υπό του Επισκόπου Πατάρων Μελετίου.",
    "p05": "Eθεμελιώθη την Ι0ην Ιουνίου 1928 υπό του Αρχιεπισκόπου Αθηνών Χρυσοστόμου (Παπαδοπούλου) και του Επισκόπου Πατάρων Μελετίου. Ενεκαινιάσθη την 25ην Νοεμβρίου 1945 υπό του Επισκόπου Πατάρων Μελετίου.",
    "p06": "Ο πρώτος πλίνθινος Ναός ανηγέρθη το 1925 και ενεκαινιάσθη τον Νοέμβριο του 1938 υπό του Τοποτηρητή του Αρχιεπ. θρόνου Μητροπολίτου Φθιώτιδος Αμβροσίου. Ο νυν Ιερός Ναός εθεμελιώθη την 30η Μαΐου 1974 και ενεκαινιάσθη την 22αν Νοεμβρίου 1981 υπό του Μητροπολίτου Νέας Ιωνίας και Φιλαδέλφειας Τιμοθέου.",
    "p07": "Ο Ιερός Ναός ανηγέρθη κατά τα έτη 1924 έως 1931 και ενεκαινιάσθη υπό του Αρχιεπισκόπου Αθηνών Χρυσοστόμου (Παπαδοπούλου) την 18ην Μαΐου 1938.",
    "p08": "Εθεμελιώθη το 1969 και ενεκαινιάσθη την 28ην Μαΐου 1978 υπό του Μητροπολίτου Νέας Ιωνίας και Φιλαδέλφειας Τιμοθέου.",
    "p09": "Ο πρώτος ξύλινος Ναός εθεμελιώθη την 2α Μαΐου 1934. Ο νυν Ιερός Ναός ανηγέρθη κατά τα έτη 1941 έως 1956. Ενεκαινιάσθη την 8ην Ιουλίου 1956 υπό του Επισκόπου Πατάρων Μελετίου.",
    "p10": "Ο πρώτος Ιερός Ναός ανεγέρθη κατά τα έτη 1930-1935, ενεκαινιάσθη δε το 1937 υπό του Επισκόπου Ταλαντίου Παντελεήμονος. Ο νυν Ιερός Ναός εθεμελιώθη το 1954, ενεκαινιάσθη την 13ην Οκτωβρίου 1974 υπό του Μητροπολίτου Νέας Ιωνίας και Φιλαδέλφειας Τιμοθέου.",
    "p11": "Ο αρχικός Ναός ανεγέρθη κατά τα έτη 1928 έως 1936 και επεξετάθη προς ανατολάς το 1955. Ενεκαινιάσθη την 12η Νοεμβρίου 1978 υπό του Μητροπολίτου Νέας Ιωνίας και Φιλαδελφείας Τιμοθέου.",
    "p12": "Ο νυν Ναός εθεμελιώθη την 21η Οκτωβρίου 2008 και ενεκαινιάσθη την 20η Μαρτίου 2011 υπό του Μητροπολίτου Νέας Ιωνίας και Φιλαδέλφειας Κωνσταντίνου.",
    "p13": "Ο Ιερός Ναός εθεμελιώθη το 1977 καί ενεκαινιάσθη την 2α Οκτωβρίου 1988 υπό του Μητροπολίτου Νέας Ιωνίας και Φιλαδελφείας Τιμοθέου.",
    "p14": "Ο Ναός εθεμελιώθη το 1972 και ενεκαινιάσθη την 18ην Μαΐου 1980 υπό του Μητροπολίτου Νέας Ιωνίας και Φιλαδελφείας Τιμοθέου.",
    "p15": "Ο Ιερός Ναός εθεμελιώθη το 1937 υπό του εκ Μαδύτου Αρχιεπισκόπου Αθηνών Χρυσοστόμου Παπαδοπούλου, όστις ευεργέτησε τον Ναό κατά την ανέγερση του. Ενεκαινιάσθη την 18ην Νοεμβρίου 1979 υπό του Μητροπολίτου Νέας Ιωνίας και Φιλαδελφείας Τιμοθέου.",
    "p16": "Ο Ιερός Ναός Αγίας Τριάδος Νέας Φιλαδελφείας θεμελιώθηκε από τον Ελευθέριο Βενιζέλο το 1931 σε έκταση που παραχώρησε η Κεντρική Επιτροπή Στεγάσεως Προσφύγων.",
    "p17": "Ο πρώτος ξύλινος Ναός ανεγέρθη το 1926 και χρησιμοποιήθηκε έως το 1933. Το 1933 θεμελιώθη ο νυν Ιερός Ναός και ενεκαινιάσθη το 1937 υπό του Αρχιεπισκόπου Αθηνών Χρυσοστόμου (Παπαδοπούλου), τα δε παρεκκλήσια ενεκαινιάσθησαν το 2008 υπό του Μητροπολίτου Νέας Ιωνίας και Φιλαδέλφειας Κωνσταντίνου.",
    "p18": "Ο νυν θεμελιώθη το 1978 και ενεκαινιάσθη την 18ην Οκτωβρίου 1987 υπό του Μητροπολίτου Νέας Ιωνίας και Φιλαδέλφειας Τιμοθέου.",
    "p19": "Ο Ναός εθεμελιώθη και ανηγέρθη το Ι856. Επεξετάθη κατά τα έτη 1934 και 1961, αγιογραφήθη δε υπό του Φωτίου Κόντογλου.",
    "p20": "Ο Ναός ενεκαινιάσθη την 6η Οκτωβρίου 1974 υπό του Μητροπολίτου Νέας Ιωνίας και Φιλαδέλφειας Τιμοθέου. Επεκταθείς προς ανατολάς, τελέσθηκαν εκ νέου τα εγκαίνια αυτοί την 15ην Ιουνίου 1997 υπό του Μητροπολίτου Νέας Ιωνίας και Φιλαδέλφειας Κωνσταντίνου.",
    "p21": "Ο Ιερός Ναός Κοιμήσεως Θεοτόκου Πρασίνου Λόφου Ηρακλείου Αττικής θεμελιώθηκε αρχικά ως ένας μικρός ναός (Ιερόν Παρεκκλήσιον) το έτος 1955. Έγινε ενοριακός με το υπ΄ αριθμόν 655 Β. Διάταγμα της 17ης Οκτωβρίου 1964.",
    "p22": "O Ναός ανηγέρθη κατά τα έτη 1932 έως 1936 και ενεκαινιάσθη τον Μάιο του 1936 υπό του Επισκόπου Ταλαντίου Παντελεήμονος.",
    "mon01": "Επί των ημερών του, με έγκριση της Ιεράς Συνόδου και με υπουργική απόφαση ΦΕΚ 822Β/5-8-1978 ιδρύθηκε η ανδρώα Ιερά Μονή Παναχράντου στο Νέο Ηράκλειο, κατόπιν δωρεάς του ακινήτου για να εγγραφούν σε αυτήν όλοι οι άγαμοι ιερείς που υπηρετούσαν σε ναούς της μητροπόλεως.",
}
for _row in ROWS:
    _key = _row["id"].removeprefix(PARENT + "-")
    if _key in FOUNDING:
        _row["founded"] = FOUNDING[_key]

ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS if row.get("seat")}

def build():
    rows = copy.deepcopy(ROWS)
    ids = set()
    signatures = set()
    for row in rows:
        row["cite"] = list(row["sources"])
        assert row["id"] not in ids and row["parent"] == PARENT
        ids.add(row["id"])
        assert row["local"] and row["name"] and row["seat"] and row["sources"]
        assert row["country"] == "GR" and len(row["sources"]) <= 3
        signature = (row["rank"], row["local"], row["seat"], row["sources"][0])
        assert signature not in signatures, row["id"]
        signatures.add(signature)
        assert all(url.startswith("https://") for url in row["sources"])
        assert all(re.fullmatch(r"[0-9]{10}", p) for p in row.get("phones", []))
        assert not any(c in json.dumps(row, ensure_ascii=False) for c in "\u2013\u2014")
        if row.get("phones") or row.get("emails"):
            assert row.get("contact_sources") and row.get("contact_checked")
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    assert len(rows) == 76 and ledger["published_summary"]["total"] == len(rows)
    assert len([r for r in rows if re.fullmatch(r"gr-nea-ionia-p[0-9]{2}", r["id"])]) == 22
    assert sum(r["rank"] == "Monastery" for r in rows) == 2
    assert Counter(row["rank"] for row in rows) == {
        "Parish Chapel": 44, "Parish Church": 18, "Private Chapel": 4,
        "Cathedral Church": 3, "Monastery": 2, "Metropolitan Church": 1,
        "Monastery Chapel": 1, "Institutional Church": 1,
        "Metropolitan Chapel": 1, "Monastery Metochion": 1,
    }
    assert sum(bool(row.get("phones")) for row in rows) == 24
    assert sum(bool(row.get("site")) for row in rows) == 3
    assert sum(bool(row.get("founded")) for row in rows) == 24
    assert len(ledger["candidates"]) == 6
    assert not any(c in json.dumps(ledger, ensure_ascii=False) for c in "\u2013\u2014")
    return {PARENT: {"v": 1, "parent": PARENT, "country": "GR", "rows": rows}}

def fetch(url):
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 Plithos directory audit"})
    with urlopen(req, timeout=30) as response:
        assert "html" in response.headers.get("Content-Type", "").lower()
        return html.unescape(response.read().decode("utf-8", "replace"))

def check_live():
    pages = {}
    for row in ROWS:
        url = row["sources"][0]
        if url not in pages: pages[url] = fetch(url)
        marker = row["local"].replace(" - ", " ")
        text = " ".join(re.sub(r"<[^>]+>", " ", pages[url]).split())
        if row["id"].endswith("mon02"):
            assert "Οσίου Ιερωνύμου" in text and "Σκούρτα" in text
        else:
            assert marker in text, row["id"]
        if row.get("phones"):
            for contact in row["contact_sources"]:
                if contact not in pages: pages[contact] = fetch(contact)
            contact_text = " ".join(re.sub(r"<[^>]+>", " ", pages[u])
                                    for u in row["contact_sources"])
            digits = re.sub(r"\D", "", html.unescape(contact_text))
            assert all(phone in digits for phone in row["phones"]), row["id"]
        for email in row.get("emails", []):
            assert any(email.lower() in pages[u].lower()
                       for u in row["contact_sources"]), row["id"]
        if row.get("site") and row["site"] not in pages:
            pages[row["site"]] = fetch(row["site"])
    roster = fetch(ROSTER)
    assert len(re.findall(r"post-entry-type-standard post-entry-", roster)) == 22
    for row in ROWS:
        if re.fullmatch(r"gr-nea-ionia-p[0-9]{2}", row["id"]):
            assert row["sources"][0] in roster, row["id"]
    monasteries = fetch("https://www.nif.gr/ieres-mones/")
    for row in ROWS:
        if row["rank"] == "Monastery":
            assert row["sources"][0] in monasteries, row["id"]
    print("Live profiles and 22 roster entries checked:", len(pages) + 1, "URLs")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    parser.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    data = build()
    if args.check_live: check_live()
    if args.dump: print(json.dumps(data, ensure_ascii=False, indent=2))
    else: print("Nea Ionia:", len(ROWS), "bodies validated")

if __name__ == "__main__":
    main()
