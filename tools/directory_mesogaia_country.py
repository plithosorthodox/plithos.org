#!/usr/bin/env python3
"""Current named churches and monastic bodies of Mesogaia and Lavreotiki.

The explicit category lists control over the older overview totals. Source
snapshots also record contacts withheld as copied, malformed, or belonging to
another body. The live check compares the complete cards and contact sections.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import copy
import html
import json
from pathlib import Path
import re
import sys
import time
from urllib.request import Request, urlopen

PARENT = "gr-mesogaia"
CHECKED = "2026-11-28"
OVERVIEW = "https://imml.gr/ieroi-naoi-ieres-mones-kliros/"
CANDIDATE_LEDGER = Path(__file__).resolve().parent / "directory_candidates" / "mesogaia_country.json"
CLERGY_CHAPELS = "https://imml.gr/iera-mitropolis/kliros/mitropolitika-parekklisia/"
CLERGY_SIX = "https://imml.gr/iera-mitropolis/kliros/st-lauriou-anavisou/"

ROWS = json.loads(r'''
[
  {
    "id": "gr-mesogaia-ieros-naos-koimiseos-tis-theotokou-spata",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Dormition of the Theotokos, Spata",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 - \u03a3\u03c0\u03ac\u03c4\u03b1",
    "seat": "Spata",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
      "https://imml.gr/proskinimata/a-spaton-rafinas/ieros-naos-koimiseos-tis-theotokou-spata/"
    ],
    "address": [
      "B\u03b1\u03c3\u03b9\u03bb\u03ad\u03c9\u03c2 \u03a0\u03b1\u03cd\u03bb\u03bf\u03c5 \u03ba\u03b1\u03b9 \u039a\u03c9\u03c3\u03c4\u03ae \u03a0\u03b1\u03bb\u03b1\u03bc\u03ac, \u03a3\u03c0\u03ac\u03c4\u03b1, T.K.: 190 04",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6632539"
    ],
    "emails": [
      "koim.theotokouspata@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/a-spaton-rafinas/ieros-naos-koimiseos-tis-theotokou-spata/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-koimiseos-tis-theotokou-pantovasilissa-rafina",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Dormition of the Theotokos, Queen of All, Rafina",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 (\u03a0\u03b1\u03bd\u03c4\u03bf\u03b2\u03b1\u03c3\u03af\u03bb\u03b9\u03c3\u03c3\u03b1) - \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1",
    "seat": "Rafina",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-pantovasilissa-rafina/"
    ],
    "address": [
      "\u0392\u03b1\u03c3. \u0393\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 23, \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1, T.K.: 19009",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22940-23688"
    ],
    "emails": [
      "pantovasilisarafina@imml.gr"
    ],
    "site": "https://pantovasilissa.gr/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-pantovasilissa-rafina/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-analipsis-diastaurosis-rafina",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Ascension of the Lord, Rafina Crossroads",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03bd\u03ac\u03bb\u03b7\u03c8\u03b5\u03c9\u03c2 \u03c4\u03bf\u03c5 \u039a\u03c5\u03c1\u03af\u03bf\u03c5 - \u0394\u03b9\u03b1\u03c3\u03c4\u03b1\u03cd\u03c1\u03c9\u03c3\u03b7 \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1\u03c2",
    "seat": "Rafina",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
      "https://imml.gr/proskinimata/ieros-naos-analipsis-diastaurosis-rafina/"
    ],
    "address": [
      "\u039b\u03b5\u03c9\u03c6\u03cc\u03c1\u03bf\u03c2 \u039c\u03b1\u03c1\u03b1\u03b8\u03ce\u03bd\u03bf\u03c2, \u0394\u03b9\u03b1\u03c3\u03c4\u03b1\u03cd\u03c1\u03c9\u03c3\u03b7 \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1\u03c2, T.K.: 19 009, \u03a4.\u0398. 230",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22940-76833"
    ],
    "emails": [
      "analipsirafinas@yahoo.com"
    ],
    "site": "https://analipsirafinas.gr/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-analipsis-diastaurosis-rafina/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-koimiseos-tis-theotokou-perivolakion-rafina",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Dormition of the Theotokos, Perivolakia, Rafina",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u03a0\u03b5\u03c1\u03b9\u03b2\u03bf\u03bb\u03b1\u03ba\u03af\u03c9\u03bd - \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1",
    "seat": "Rafina",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-perivolakion-rafina/"
    ],
    "address": [
      "\u039f\u03b9\u03ba\u03bf\u03bd\u03cc\u03bc\u03bf\u03c5 23, \u03a0\u03b5\u03c1\u03b9\u03b2\u03bf\u03bb\u03ac\u03ba\u03b9\u03b1 \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1\u03c2, T.K.: 19009",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22940-76182"
    ],
    "emails": [
      "koim.theotokourafina@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-perivolakion-rafina/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agias-triados-perivolakia",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Holy Trinity, Perivolakia, Rafina",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u03a4\u03c1\u03b9\u03ac\u03b4\u03bf\u03c2 \u03a0\u03b5\u03c1\u03b9\u03b2\u03bf\u03bb\u03b1\u03ba\u03af\u03c9\u03bd - \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1",
    "seat": "Rafina",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
      "https://imml.gr/proskinimata/ieros-naos-agias-triados-perivolakia/"
    ],
    "address": [
      "\u0391\u03b3\u03af\u03b1\u03c2 \u03a4\u03c1\u03b9\u03ac\u03b4\u03bf\u03c2 26-28, \u03a0\u03b5\u03c1\u03b9\u03b2\u03bf\u03bb\u03ac\u03ba\u03b9\u03b1 \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1\u03c2, T.K.: 19 009",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22940-79997"
    ],
    "emails": [
      "koim.theotokourafina@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agias-triados-perivolakia/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agias-sofias-ntrafiou-pikermi",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Sophia, Drafi, Pikermi",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u03a3\u03bf\u03c6\u03af\u03b1\u03c2 \u039d\u03c4\u03c1\u03b1\u03c6\u03af\u03bf\u03c5 - \u03a0\u03b9\u03ba\u03ad\u03c1\u03bc\u03b9",
    "seat": "Pikermi",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
      "https://imml.gr/proskinimata/ieros-naos-agias-sofias-ntrafiou-pikermi/"
    ],
    "address": [
      "\u0391\u03bd\u03b1\u03bb\u03ae\u03c8\u03b5\u03c9\u03c2, \u039d\u03c4\u03c1\u03ac\u03c6\u03b9 \u03a0\u03b9\u03ba\u03b5\u03c1\u03bc\u03af\u03bf\u03c5 T.K.: 19 009, \u03a4.\u0398. 230",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6044126"
    ],
    "emails": [
      "ag.sofiadrafi@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agias-sofias-ntrafiou-pikermi/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-christoforou-pikermi",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Christopher, Pikermi",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u03a7\u03c1\u03b9\u03c3\u03c4\u03bf\u03c6\u03cc\u03c1\u03bf\u03c5 - \u03a0\u03b9\u03ba\u03ad\u03c1\u03bc\u03b9",
    "seat": "Pikermi",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-christoforou-pikermi/"
    ],
    "address": [
      "\u039b\u03b5\u03c9\u03c6\u03cc\u03c1\u03bf\u03c2 \u039c\u03b1\u03c1\u03b1\u03b8\u03ce\u03bd\u03bf\u03c2 36, \u03a0\u03b9\u03ba\u03ad\u03c1\u03bc\u03b9, T.K.: 19 009",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210-6039219"
    ],
    "emails": [
      "ag.xristoforospikermi@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-christoforou-pikermi/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-nikolaou-spata",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Nicholas, Spata",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u039d\u03b9\u03ba\u03bf\u03bb\u03ac\u03bf\u03c5 - \u03a3\u03c0\u03ac\u03c4\u03b1",
    "seat": "Spata",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-nikolaou-spata/"
    ],
    "address": [
      "B\u03c5\u03b6\u03b1\u03bd\u03c4\u03af\u03bf\u03c5 6, \u03a3\u03c0\u03ac\u03c4\u03b1 T.K.: 19004",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6632702",
      "+30 210 6025874"
    ],
    "emails": [
      "ag.nikolaosspata@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-nikolaou-spata/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agias-kyriakis-spata",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Kyriaki, Spata",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u039a\u03c5\u03c1\u03b9\u03b1\u03ba\u03ae\u03c2 - \u03a3\u03c0\u03ac\u03c4\u03b1",
    "seat": "Spata",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
      "https://imml.gr/proskinimata/ieros-naos-agias-kyriakis-spata/"
    ],
    "address": [
      "\u03a0\u03bb\u03b1\u03c4\u03b5\u03af\u03b1 \u0391\u03b3\u03af\u03b1\u03c2 \u039a\u03c5\u03c1\u03b9\u03b1\u03ba\u03ae\u03c2, \u0391\u03b3\u03af\u03b1 \u039a\u03c5\u03c1\u03b9\u03b1\u03ba\u03ae \u03a3\u03c0\u03ac\u03c4\u03c9\u03bd, T.K.: 190 04",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22940 89689"
    ],
    "emails": [
      "ag.kiriakispata@imml.gr"
    ],
    "site": "https://www.agia-kyriaki.gr/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agias-kyriakis-spata/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agion-anargyron-spata",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Holy Unmercenaries, Spata",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u0391\u03bd\u03b1\u03c1\u03b3\u03cd\u03c1\u03c9\u03bd - \u03a3\u03c0\u03ac\u03c4\u03b1",
    "seat": "Spata",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
      "https://imml.gr/proskinimata/ieros-naos-agion-anargyron-spata/"
    ],
    "address": [
      "T.K.: 19 004 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6632425"
    ],
    "emails": [
      "koim.theotokouspata@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agion-anargyron-spata/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-ypapantis-tou-kyriou-artemis",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Meeting of the Lord, Artemida",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u03a5\u03c0\u03b1\u03c0\u03b1\u03bd\u03c4\u03ae\u03c2 \u03c4\u03bf\u03c5 \u039a\u03c5\u03c1\u03af\u03bf\u03c5 - \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "seat": "Artemida",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/b-artemidos/",
      "https://imml.gr/proskinimata/ieros-naos-ypapantis-tou-kyriou-artemis/"
    ],
    "address": [
      "\u0386\u03c1\u03c4\u03b7\u03c2 6 \u03ba\u03b1\u03b9 \u039f\u03b4\u03b7\u03b3\u03b7\u03c4\u03c1\u03af\u03b1\u03c2 \u03a4.\u039a. 19016, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22940 85000"
    ],
    "emails": [
      "ipapantitoukiriouartemida@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-ypapantis-tou-kyriou-artemis/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agios-serafeim-artemis",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Seraphim, Artemida",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0386\u03b3\u03b9\u03bf\u03c2 \u03a3\u03b5\u03c1\u03b1\u03c6\u03b5\u03af\u03bc - \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "seat": "Artemida",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/b-artemidos/",
      "https://imml.gr/proskinimata/ieros-naos-agios-serafeim-artemis/"
    ],
    "address": [
      "\u0394\u03c1\u03cc\u03bc\u03bf\u03c2 19, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 T.K.: 19 016, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22940 84869"
    ],
    "emails": [
      "ag.serafimartemida@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agios-serafeim-artemis/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agias-paraskevis-artemis",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Paraskevi, Artemida",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03c1\u03b1\u03c3\u03ba\u03b5\u03c5\u03ae\u03c2 - \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "seat": "Artemida",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/b-artemidos/",
      "https://imml.gr/proskinimata/ieros-naos-agias-paraskevis-artemis/"
    ],
    "address": [
      "\u03a7\u03b1\u03c4\u03b6\u03b7\u03b3\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 4, \u03a4.\u039a. 19016 \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22940 84692"
    ],
    "emails": [
      "ag.paraskevisartemida@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agias-paraskevis-artemis/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-panagias-giatrissas-artemis",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Theotokos the Healer, Artemida",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u03a0\u03b1\u03bd\u03b1\u03b3\u03b9\u03ac\u03c2 \u0393\u03b9\u03ac\u03c4\u03c1\u03b9\u03c3\u03c3\u03b1\u03c2 - \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "seat": "Artemida",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/b-artemidos/",
      "https://imml.gr/proskinimata/ieros-naos-panagias-giatrissas-artemis/"
    ],
    "address": [
      "\u03a0\u03b1\u03bd\u03b1\u03b3\u03af\u03b1\u03c2 \u0393\u03b9\u03ac\u03c4\u03c1\u03b9\u03c3\u03c3\u03b1\u03c2 2, \u03a4.\u039a. 19 016 \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22940 49254"
    ],
    "emails": [
      "panagiagiatrissaartemida@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-panagias-giatrissas-artemis/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-nikolaou-o-en-vounenois-artemis",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Nicholas of Vounena, Artemida",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u039d\u03b9\u03ba\u03bf\u03bb\u03ac\u03bf\u03c5 (\u03bf \u03b5\u03bd \u0392\u03bf\u03c5\u03bd\u03ad\u03bd\u03bf\u03b9\u03c2) - \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "seat": "Artemida",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/b-artemidos/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-nikolaou-o-en-vounenois-artemis/"
    ],
    "address": [
      "25\u03b7\u03c2 \u039c\u03b1\u03c1\u03c4\u03af\u03bf\u03c5 45, \u03a4.\u039a. 19016 \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22940 25171"
    ],
    "emails": [
      "ag.nikolaouneouartemida@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-nikolaou-o-en-vounenois-artemis/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-konstantinou-kai-elenis-artemis",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saints Constantine and Helen, Artemida",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u039a\u03c9\u03bd\u03c3\u03c4\u03b1\u03bd\u03c4\u03af\u03bd\u03bf\u03c5 \u03ba\u03b1\u03b9 \u0395\u03bb\u03ad\u03bd\u03b7\u03c2 - \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "seat": "Artemida",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/b-artemidos/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-konstantinou-kai-elenis-artemis/"
    ],
    "address": [
      "\u03a4\u03ad\u03c1\u03bc\u03b1 A\u03b3. \u039a\u03c9\u03bd\u03c3\u03c4\u03b1\u03bd\u03c4\u03af\u03bd\u03bf\u03c5 \u03a4.\u039a. 19016, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22940 48971"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-konstantinou-kai-elenis-artemis/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-kosma-artemis",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Kosmas of Aetolia, Artemida",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u039a\u03bf\u03c3\u03bc\u03ac - \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "seat": "Artemida",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/b-artemidos/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-kosma-artemis/"
    ],
    "address": [
      "A\u03b3. \u039a\u03bf\u03c3\u03bc\u03ac \u0391\u03b9\u03c4\u03c9\u03bb\u03bf\u03cd 1 \u03a4.\u039a. 19016, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22940 86085"
    ],
    "emails": [
      "ag.kosmasartemida@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-kosma-artemis/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-koimiseos-tis-theotokou-artemis",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Dormition of the Theotokos, Artemida",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 - \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "seat": "Artemida",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/b-artemidos/",
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-artemis/"
    ],
    "address": [
      "\u039b\u03b5\u03c9\u03c6. \u0392\u03c1\u03b1\u03c5\u03c1\u03ce\u03bd\u03bf\u03c2 - 10\u03b7 \u03c3\u03c4\u03ac\u03c3\u03b7 \u03a4.\u039a. 19016, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22940 48322"
    ],
    "emails": [
      "koim.theotokouartemida@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-artemis/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-agia-marina-artemis",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Marina, Artemida",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u039c\u03b1\u03c1\u03af\u03bd\u03b1\u03c2 - \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "seat": "Artemida",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/b-artemidos/",
      "https://imml.gr/proskinimata/agia-marina-artemis/"
    ],
    "address": [
      "\u0398\u03b5\u03bc\u03b9\u03c3\u03c4\u03bf\u03ba\u03bb\u03ad\u03bf\u03c5\u03c2 \u03ba\u03b1\u03b9 \u038e\u03b4\u03c1\u03b1\u03c2, \u03a4.\u039a. 19016 \u03a4.\u0398. 53, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22940 83050",
      "+30 22940 83193"
    ],
    "emails": [
      "ag.marinisartemida@imml.gr"
    ],
    "site": "https://inamaartemidos.wordpress.com/",
    "contact_sources": [
      "https://imml.gr/proskinimata/agia-marina-artemis/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-koimiseos-tis-theotokou-panagitsa-gerakas",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Dormition of the Theotokos, Gerakas",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 (\u03a0\u03b1\u03bd\u03b1\u03b3\u03af\u03c4\u03c3\u03b1) - \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2",
    "seat": "Gerakas",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-panagitsa-gerakas/"
    ],
    "address": [
      "\u039b\u03b5\u03c9\u03c6\u03cc\u03c1\u03bf\u03c2 \u03a3\u03c0\u03ac\u03c4\u03c9\u03bd 2, \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2 T.K.: 153 44 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6610910"
    ],
    "emails": [
      "koim.theotokougeraka@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-panagitsa-gerakas/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-ioanni-theologou-stavrou-gerakas",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint John the Theologian, Stavros, Gerakas",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 \u0398\u03b5\u03bf\u03bb\u03cc\u03b3\u03bf\u03c5 \u03a3\u03c4\u03b1\u03c5\u03c1\u03bf\u03cd - \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2",
    "seat": "Gerakas",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-ioanni-theologou-stavrou-gerakas/"
    ],
    "address": [
      "\u0391\u03b3.\u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 \u0398\u03b5\u03bf\u03bb\u03cc\u03b3\u03bf\u03c5 & \u039c\u03b9\u03b1\u03bf\u03cd\u03bb\u03b7, \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2 T.K.: 15344",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6610759"
    ],
    "emails": [
      "ag.ioannisgeraka@imml.gr"
    ],
    "site": "https://ioannistheologosgerakas.wordpress.com/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-ioanni-theologou-stavrou-gerakas/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agion-theodoron-gargittou-gerakas",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Holy Theodores, Gargittos, Gerakas",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u0398\u03b5\u03bf\u03b4\u03ce\u03c1\u03c9\u03bd \u0393\u03b1\u03c1\u03b3\u03b7\u03c4\u03c4\u03bf\u03cd - \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2",
    "seat": "Gerakas",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
      "https://imml.gr/proskinimata/ieros-naos-agion-theodoron-gargittou-gerakas/"
    ],
    "address": [
      "\u0391\u03b3\u03af\u03c9\u03bd \u0398\u03b5\u03bf\u03b4\u03ce\u03c1\u03c9\u03bd 1, \u03a4.\u039a. 153 44 \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6611596"
    ],
    "emails": [
      "ag.theodoroigeraka@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agion-theodoron-gargittou-gerakas/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-ioanni-prodromou-gerakas",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint John the Forerunner, Gerakas",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 \u03a0\u03c1\u03bf\u03b4\u03c1\u03cc\u03bc\u03bf\u03c5 - \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2",
    "seat": "Gerakas",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-ioanni-prodromou-gerakas/"
    ],
    "address": [
      "I\u03c9\u03b1\u03bd\u03bd\u03af\u03bd\u03c9\u03bd 16, \u03a4.\u039a. 153 44 \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6611671"
    ],
    "emails": [
      "ag.ioannisprodromosgeraka@imml.gr"
    ],
    "site": "https://www.aioannis.gr/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-ioanni-prodromou-gerakas/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-koimiseos-tis-theotokou-anthousa",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Dormition of the Theotokos, Anthousa",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 - \u0391\u03bd\u03b8\u03bf\u03cd\u03c3\u03b1",
    "seat": "Anthousa",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-anthousa/"
    ],
    "address": [
      "\u03a0\u03bb\u03b1\u03c4\u03b5\u03af\u03b1 \u0397\u03c1\u03ce\u03c9\u03bd, \u03a4.\u039a. 153 49 \u0391\u03bd\u03b8\u03bf\u03cd\u03c3\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6667351"
    ],
    "emails": [
      "koim.theotokouanthousa@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-anthousa/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-spyridon-ergatikon-katoikion-pallini",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Spyridon, Workers' Housing, Pallini",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u03a3\u03c0\u03c5\u03c1\u03af\u03b4\u03c9\u03bd\u03bf\u03c2 \u0395\u03c1\u03b3\u03b1\u03c4\u03b9\u03ba\u03ce\u03bd \u03ba\u03b1\u03c4\u03bf\u03b9\u03ba\u03b9\u03ce\u03bd - \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7",
    "seat": "Pallini",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-spyridon-ergatikon-katoikion-pallini/"
    ],
    "address": [
      "\u03a4.\u039a. 153 51, \u0395\u03c1\u03b3\u03b1\u03c4\u03b9\u03ba\u03ad\u03c2 \u03ba\u03b1\u03c4\u03bf\u03b9\u03ba\u03af\u03b5\u03c2 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6033199"
    ],
    "emails": [
      "ag.spiridonpallini@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-spyridon-ergatikon-katoikion-pallini/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-panagias-vlachernon-pallini",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Theotokos of Blachernae, Pallini",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u03a0\u03b1\u03bd\u03b1\u03b3\u03af\u03b1\u03c2 \u0392\u03bb\u03b1\u03c7\u03b5\u03c1\u03bd\u03ce\u03bd - \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7",
    "seat": "Pallini",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
      "https://imml.gr/proskinimata/ieros-naos-panagias-vlachernon-pallini/"
    ],
    "address": [
      "\u039a\u03b1\u03c1\u03b1\u03ca\u03c3\u03ba\u03ac\u03ba\u03b7 35, \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7 T.K.: 153 51",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6032401"
    ],
    "emails": [
      "vlacherna.pallinis@gmail.com"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-panagias-vlachernon-pallini/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-koimiseos-tis-theotokou-kantzas-pallini",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Dormition of the Theotokos, Kantza, Pallini",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u039a\u03ac\u03bd\u03c4\u03b6\u03b1\u03c2 - \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7",
    "seat": "Pallini",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-kantzas-pallini/"
    ],
    "address": [
      "\u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 21, \u039a\u03ac\u03bd\u03c4\u03b6\u03b1 \u03a4.\u039a. 153 51, \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6659057",
      "+30 210 6042644"
    ],
    "emails": [
      "koim.theotokoukantza@imml.gr"
    ],
    "site": "https://www.kthk.org/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-kantzas-pallini/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-georgiou-pallini",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint George, Nea Pallini",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0393\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 - N\u03ad\u03b1 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7",
    "seat": "Nea Pallini",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-georgiou-pallini/"
    ],
    "address": [
      "\u03a4.\u039a. 153 51 N\u03ad\u03b1 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210-6032196"
    ],
    "emails": [
      "ag.georgiosneapallini@imml.gr"
    ],
    "site": "https://www.stgeorgepa.gr/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-georgiou-pallini/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-koimiseos-tis-theotokou-pallini",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Dormition of the Theotokos and Saint Tryphon, Pallini",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5/\u0386\u03b3\u03b9\u03bf\u03c2 \u03a4\u03c1\u03cd\u03c6\u03c9\u03bd - \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7",
    "seat": "Pallini",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-pallini/"
    ],
    "address": [
      "\u03a0\u03b1\u03c4\u03c1\u03b9\u03ac\u03c1\u03c7\u03bf\u03c5 \u0393\u03c1\u03b7\u03b3\u03bf\u03c1\u03af\u03bf\u03c5 \u0395\u1ffd 10 \u03a4.\u039a. 153 51, \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6665493"
    ],
    "emails": [
      "koim.theotokoupallini@imml.gr"
    ],
    "site": "https://www.agtrifonaspallinis.gr/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-pallini/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-koimiseos-tis-theotokou-palaiopanagia-paiania",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Dormition of the Theotokos, Paiania",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 (\u03a0\u03b1\u03bb\u03b1\u03b9\u03bf\u03c0\u03b1\u03bd\u03b1\u03b3\u03b9\u03ac) - \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1",
    "seat": "Paiania",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-palaiopanagia-paiania/"
    ],
    "address": [
      "\u03a0\u03b1\u03bb\u03b1\u03b9\u03bf\u03c0\u03b1\u03bd\u03b1\u03b3\u03b9\u03ac\u03c2 1 \u03a4.\u039a. 190 02 \u03a4.\u0398. 4576, \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6041277"
    ],
    "emails": [
      "koim.theotokoupaiania@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-palaiopanagia-paiania/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-gennisis-tou-christou-paiania",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Nativity of Christ, Paiania",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0393\u03b5\u03bd\u03bd\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03bf\u03c5 \u03a7\u03c1\u03b9\u03c3\u03c4\u03bf\u03cd - \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1",
    "seat": "Paiania",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
      "https://imml.gr/proskinimata/ieros-naos-gennisis-tou-christou-paiania/"
    ],
    "address": [
      "\u03a0\u03b1\u03bb\u03b1\u03b9\u03cc \u03a7\u03c9\u03c1\u03b9\u03cc, \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1, T.K.: 190 02",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6643021"
    ],
    "emails": [
      "gennisichristoupainia@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-gennisis-tou-christou-paiania/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-andrea-paiania",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Andrew, Paiania",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0391\u03bd\u03b4\u03c1\u03ad\u03b1 - \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1",
    "seat": "Paiania",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-andrea-paiania/"
    ],
    "address": [
      "A\u03b3. A\u03bd\u03b4\u03c1\u03ad\u03b1, \u03a4.\u039a. 190 02 \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6646906"
    ],
    "emails": [
      "ag.andreaspiania@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-andrea-paiania/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agion-anargyron-paiania",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Holy Unmercenaries, Paiania",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u0391\u03bd\u03b1\u03c1\u03b3\u03cd\u03c1\u03c9\u03bd - \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1",
    "seat": "Paiania",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
      "https://imml.gr/proskinimata/ieros-naos-agion-anargyron-paiania/"
    ],
    "address": [
      "\u03a4.\u039a. 190 02 \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6643398"
    ],
    "emails": [
      "ag.anargiroipaiania@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agion-anargyron-paiania/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-zoodochou-pigis-paiania",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Life-Giving Spring, Paiania",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0396\u03c9\u03bf\u03b4\u03cc\u03c7\u03bf\u03c5 \u03a0\u03b7\u03b3\u03ae\u03c2 - \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1",
    "seat": "Paiania",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
      "https://imml.gr/proskinimata/ieros-naos-zoodochou-pigis-paiania/"
    ],
    "address": [
      "\u03a0\u03bb. \u0396\u03c9\u03bf\u03b4\u03cc\u03c7\u03bf\u03c5 \u03a0\u03b7\u03b3\u03ae\u03c2, \u03a4.\u039a. 190 02 \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6642640"
    ],
    "emails": [
      "zwodohoupigipaiania@imml.gr"
    ],
    "site": "http://inzp.gr/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-zoodochou-pigis-paiania/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-ypsosis-tou-timiou-stavrou-glyka-nera",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Exaltation of the Holy Cross, Stavros Mesogeion",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u038e\u03c8\u03c9\u03c3\u03b9\u03c2 \u03c4\u03bf\u03c5 \u03a4\u03b9\u03bc\u03af\u03bf\u03c5 \u03a3\u03c4\u03b1\u03c5\u03c1\u03bf\u03cd - \u03a3\u03c4\u03b1\u03c5\u03c1\u03cc\u03c2 \u039c\u03b5\u03c3\u03bf\u03b3\u03b5\u03af\u03c9\u03bd",
    "seat": "Stavros Mesogeion",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
      "https://imml.gr/proskinimata/ieros-naos-ypsosis-tou-timiou-stavrou-glyka-nera/"
    ],
    "address": [
      "\u039b\u03b5\u03c9\u03c6\u03cc\u03c1\u03bf\u03c2 \u039b\u03b1\u03c5\u03c1\u03af\u03bf\u03c5 \u03a4.\u039a. 153 44, \u03a3\u03c4\u03b1\u03c5\u03c1\u03cc\u03c2 \u039c\u03b5\u03c3\u03bf\u03b3\u03b5\u03af\u03c9\u03bd, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6613800"
    ],
    "emails": [
      "timiosstaurosmesogeion@imml.gr"
    ],
    "site": "https://www.timiosstavros.gr/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-ypsosis-tou-timiou-stavrou-glyka-nera/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-savva-glyka-nera",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Savvas, Glyka Nera",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u03a3\u03ac\u03b2\u03b2\u03b1 - \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac",
    "seat": "Glyka Nera",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-savva-glyka-nera/"
    ],
    "address": [
      "A\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 8, \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac, \u03a4.\u039a. 153 44, \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6048700"
    ],
    "emails": [
      "ag.savvasglikanera@imml.gr",
      "agios.savvas.glyka.nera@gmail.com"
    ],
    "site": "http://www.agiossavvas.gr/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-savva-glyka-nera/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-metamorfoseos-tou-sotiros-glyka-nera",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Transfiguration of the Saviour, Glyka Nera",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039c\u03b5\u03c4\u03b1\u03bc\u03bf\u03c1\u03c6\u03ce\u03c3\u03b5\u03c9\u03c2 \u03c4\u03bf\u03c5 \u03a3\u03c9\u03c4\u03ae\u03c1\u03bf\u03c2 - \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac",
    "seat": "Glyka Nera",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
      "https://imml.gr/proskinimata/ieros-naos-metamorfoseos-tou-sotiros-glyka-nera/"
    ],
    "address": [
      "\u039c\u03b5\u03c4\u03b1\u03bc\u03bf\u03c1\u03c6\u03ce\u03c3\u03b5\u03c9\u03c2 40 \u03a4.\u039a. 153 54, \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6659368"
    ],
    "emails": [
      "metamorfosiglikanera@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-metamorfoseos-tou-sotiros-glyka-nera/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agios-fanourios-karella-koropiou",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Phanourios, Karellas, Koropi",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0386\u03b3\u03b9\u03bf\u03c2 \u03a6\u03b1\u03bd\u03bf\u03cd\u03c1\u03b9\u03bf\u03c2 \u039a\u03b1\u03c1\u03b5\u03bb\u03bb\u03ac - \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "seat": "Koropi",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
      "https://imml.gr/proskinimata/ieros-naos-agios-fanourios-karella-koropiou/"
    ],
    "address": [
      "\u039a\u03b1\u03c1\u03b5\u03bb\u03bb\u03ac\u03c2 \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5 \u03a4.\u039a. 194 00, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "emails": [
      "ag.fanourioskarellas@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agios-fanourios-karella-koropiou/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agias-paraskevis-koropiou",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Paraskevi, Koropi",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03c1\u03b1\u03c3\u03ba\u03b5\u03c5\u03ae\u03c2 - \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "seat": "Koropi",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
      "https://imml.gr/proskinimata/ieros-naos-agias-paraskevis-koropiou/"
    ],
    "address": [
      "\u0391\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03c1\u03b1\u03c3\u03ba\u03b5\u03c5\u03ae\u03c2 & \u039a\u03b1\u03c1\u03b1\u03ca\u03c3\u03ba\u03ac\u03ba\u03b7 18, \u039a\u03bf\u03c1\u03c9\u03c0\u03af, T.K.: 194 00",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210-6622057"
    ],
    "emails": [
      "inapk.info@gmail.com"
    ],
    "site": "https://inapk-info.blogspot.com/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agias-paraskevis-koropiou/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agion-panton-koropiou",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of All Saints, Koropi",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u03a0\u03ac\u03bd\u03c4\u03c9\u03bd - \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "seat": "Koropi",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
      "https://imml.gr/proskinimata/ieros-naos-agion-panton-koropiou/"
    ],
    "address": [
      "\u039a\u03bf\u03bb\u03bf\u03ba\u03bf\u03c4\u03c1\u03ce\u03bd\u03b7 (\u03c4\u03ad\u03c1\u03bc\u03b1), \u03a4.\u039a. 194 00 \u03a4.\u0398. 8024, \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6020793",
      "+30 210 6626923"
    ],
    "emails": [
      "ag.panteskoropi@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agion-panton-koropiou/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-koimiseos-tis-theotokou-koropiou",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Dormition of the Theotokos, Koropi",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 - \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "seat": "Koropi",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-koropiou/"
    ],
    "address": [
      "\u03a7\u03c1\u03ae\u03c3\u03c4\u03bf\u03c5 \u0394\u03b7\u03bc\u03b7\u03c4\u03c1\u03af\u03bf\u03c5 24 \u03a4.\u039a. 194 00, \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6622561"
    ],
    "emails": [
      "koim.theotokoukoropi@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-koropiou/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-koimiseos-tis-theotokou-kitsiou",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Dormition of the Theotokos, Kitsi",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 - \u039a\u03b9\u03c4\u03c3\u03af\u03bf\u03c5",
    "seat": "Kitsi",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-kitsiou/"
    ],
    "address": [
      "E\u03bb\u03c0\u03af\u03b4\u03bf\u03c2 10 \u03a4.\u039a. 194 00 \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 9653766",
      "+30 210 9654172"
    ],
    "emails": [
      "koim.theotokoukitsi@imml.gr"
    ],
    "site": "https://panagiaskitsikoropi.blogspot.com/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-kitsiou/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-analipseos-tou-kyriou-koropiou",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Ascension of the Lord, Koropi",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03bd\u03b1\u03bb\u03ae\u03c8\u03b5\u03c9\u03c2 \u03c4\u03bf\u03c5 \u039a\u03c5\u03c1\u03af\u03bf\u03c5 - \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "seat": "Koropi",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
      "https://imml.gr/proskinimata/ieros-naos-analipseos-tou-kyriou-koropiou/"
    ],
    "address": [
      "\u0392\u03b1\u03c3. \u039a\u03c9\u03bd/\u03bd\u03bf\u03c5 298 \u03a4.\u039a. 194 00 \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6622220",
      "+30 210 6628028"
    ],
    "emails": [
      "analipsikoropi@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-analipseos-tou-kyriou-koropiou/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-profitou-iliou-porto-rafti-bathista-markopoulon-mesogaias",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Prophet Elijah, Bathista, Porto Rafti",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u03a0\u03c1\u03bf\u03c6\u03ae\u03c4\u03bf\u03c5 \u0397\u03bb\u03b9\u03bf\u03cd \u03a0\u03cc\u03c1\u03c4\u03bf \u03a1\u03ac\u03c6\u03c4\u03b7 (\u039c\u03c0\u03b1\u03b8\u03af\u03c3\u03c4\u03b1) - \u039c\u03b1\u03c1\u03ba\u03cc\u03c0\u03bf\u03c5\u03bb\u03bf \u039c\u03b5\u03c3\u03bf\u03b3\u03b1\u03af\u03b1\u03c2",
    "seat": "Porto Rafti",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
      "https://imml.gr/proskinimata/ieros-naos-profitou-iliou-porto-rafti-bathista-markopoulon-mesogaias/"
    ],
    "address": [
      "\u03a4\u039a:19003, \u03a4.\u0398. 548 \u03a0\u03cc\u03c1\u03c4\u03bf \u03a1\u03ac\u03c6\u03c4\u03b7 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22990 75072"
    ],
    "emails": [
      "prof.iliasportorafti@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-profitou-iliou-porto-rafti-bathista-markopoulon-mesogaias/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-nikolaou-markopoulon-mesogaias",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Nicholas, Markopoulo Mesogaias",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u039d\u03b9\u03ba\u03bf\u03bb\u03ac\u03bf\u03c5 - \u039c\u03b1\u03c1\u03ba\u03cc\u03c0\u03bf\u03c5\u03bb\u03bf \u039c\u03b5\u03c3\u03bf\u03b3\u03b1\u03af\u03b1\u03c2",
    "seat": "Markopoulo Mesogaias",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-nikolaou-markopoulon-mesogaias/"
    ],
    "address": [
      "\u03a7\u03b1\u03c1. \u039d\u03b9\u03ba\u03bf\u03bb\u03ac\u03bf\u03c5 \u03ba\u03b1\u03b9 \u039a\u03bf\u03c5\u03bc\u03c0\u03ae, \u03a4\u039a:19003 \u039c\u03b1\u03c1\u03ba\u03cc\u03c0\u03bf\u03c5\u03bb\u03bf \u039c\u03b5\u03c3\u03bf\u03b3\u03b1\u03af\u03b1\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22990 40040"
    ],
    "emails": [
      "ag.nikolaosmark@yahoo.gr"
    ],
    "site": "http://agnikolaosmark.gr/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-nikolaou-markopoulon-mesogaias/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-ioanni-markopoulon-mesogaias",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint John, Markopoulo Mesogaias",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03b7 - \u039c\u03b1\u03c1\u03ba\u03cc\u03c0\u03bf\u03c5\u03bb\u03bf \u039c\u03b5\u03c3\u03bf\u03b3\u03b1\u03af\u03b1\u03c2",
    "seat": "Markopoulo Mesogaias",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-ioanni-markopoulon-mesogaias/"
    ],
    "address": [
      "\u03a0\u03bb\u03b1\u03c4\u03b5\u03af\u03b1 \u0394\u03b7\u03bc\u03bf\u03c3\u03b8\u03ad\u03bd\u03bf\u03c5\u03c2 \u03a3\u03c9\u03c4\u03b7\u03c1\u03af\u03bf\u03c5 \u03a4.\u039a. 19003 \u039c\u03b1\u03c1\u03ba\u03cc\u03c0\u03bf\u03c5\u03bb\u03bf \u039c\u03b5\u03c3\u03bf\u03b3\u03b1\u03af\u03b1\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22990 25381"
    ],
    "emails": [
      "info@agioanmark.gr"
    ],
    "site": "http://www.agioanmark.gr/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-ioanni-markopoulon-mesogaias/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-koimhsews-theotokou-petas-kouvaras",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Dormition of the Theotokos, Peta, Kouvaras",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u03a0\u03ad\u03c4\u03b1\u03c2 - \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac\u03c2",
    "seat": "Kouvaras",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
      "https://imml.gr/proskinimata/ieros-naos-koimhsews-theotokou-petas-kouvaras/"
    ],
    "address": [
      "\u039b\u03b5\u03c9\u03c6. \u03a3\u03bf\u03c5\u03bd\u03af\u03bf\u03c5 \u03ba\u03b1 \u0393. \u03a0\u03b1\u03c0\u03b1\u03bd\u03b4\u03c1\u03ad\u03bf\u03c5 \u03a4.\u039a. 19003 \u03a0\u03ad\u03c4\u03b1 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22990 68407"
    ],
    "emails": [
      "ag.theodoroipeta@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-koimhsews-theotokou-petas-kouvaras/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-dimitriou-kouvaras",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Demetrios, Kouvaras",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0394\u03b7\u03bc\u03b7\u03c4\u03c1\u03af\u03bf\u03c5 - \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac\u03c2",
    "seat": "Kouvaras",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-dimitriou-kouvaras/"
    ],
    "address": [
      "\u0391\u03b3. \u0394\u03b7\u03bc\u03b7\u03c4\u03c1\u03af\u03bf\u03c5 58 \u03a4.\u039a. 19003 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22990 69070"
    ],
    "emails": [
      "ag.dimitrioskouvara@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-dimitriou-kouvaras/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agion-apostolon-kalyvia-thorikou",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Holy Apostles, Paralia Kalyvion Thorikou",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u0391\u03c0\u03bf\u03c3\u03c4\u03cc\u03bb\u03c9\u03bd - \u03a0\u03b1\u03c1\u03b1\u03bb\u03af\u03b1 \u039a\u03b1\u03bb\u03c5\u03b2\u03af\u03c9\u03bd \u0398\u03bf\u03c1\u03b9\u03ba\u03bf\u03cd",
    "seat": "Kalyvia Thorikou",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
      "https://imml.gr/proskinimata/ieros-naos-agion-apostolon-kalyvia-thorikou/"
    ],
    "address": [
      "\u039a\u03cd\u03c0\u03c1\u03bf\u03c5 16, \u03a4.\u039a. 190 10 \u03a0\u03b1\u03c1\u03b1\u03bb\u03af\u03b1 \u039a\u03b1\u03bb\u03c5\u03b2\u03af\u03c9\u03bd \u0398\u03bf\u03c1\u03b9\u03ba\u03bf\u03cd, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22910 27014"
    ],
    "emails": [
      "ag.apostoloikalivia@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agion-apostolon-kalyvia-thorikou/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-evangelismou-tis-theotokou-kalyvia-thorikou",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Annunciation of the Theotokos, Kalyvia Thorikou",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0395\u03c5\u03b1\u03b3\u03b3\u03b5\u03bb\u03b9\u03c3\u03bc\u03bf\u03cd \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 - \u039a\u03b1\u03bb\u03cd\u03b2\u03b9\u03b1 \u0398\u03bf\u03c1\u03b9\u03ba\u03bf\u03cd",
    "seat": "Kalyvia Thorikou",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
      "https://imml.gr/proskinimata/ieros-naos-evangelismou-tis-theotokou-kalyvia-thorikou/"
    ],
    "address": [
      "\u03a0\u03bb\u03b1\u03c4\u03b5\u03af\u03b1 \u039a\u03b1\u03bb\u03c5\u03b2\u03af\u03c9\u03bd \u03a4.\u039a. 190 10, \u039a\u03b1\u03bb\u03cd\u03b2\u03b9\u03b1 \u0398\u03bf\u03c1\u03b9\u03ba\u03bf\u03cd, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22990 48485"
    ],
    "emails": [
      "euaggelismoskalivia@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-evangelismou-tis-theotokou-kalyvia-thorikou/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-profitou-iliou-thorikou-keratea",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Prophet Elijah, Thoriko, Keratea",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u03a0\u03c1\u03bf\u03c6\u03ae\u03c4\u03bf\u03c5 \u0397\u03bb\u03b9\u03bf\u03cd \u0398\u03bf\u03c1\u03b9\u03ba\u03bf\u03cd - \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1",
    "seat": "Keratea",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
      "https://imml.gr/proskinimata/ieros-naos-profitou-iliou-thorikou-keratea/"
    ],
    "address": [
      "T\u03bf\u03c5\u03c1\u03ba\u03bf\u03bb\u03af\u03bc\u03b1\u03bd\u03bf \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2 \u03a4.\u039a. 190 10, \u03a4.\u0398. 9106, \u0398\u03bf\u03c1\u03b9\u03ba\u03cc, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22920 40481"
    ],
    "emails": [
      "prof.iliasthorikou@imml.gr"
    ],
    "site": "https://ieros-naos-profitou-ilia.blogspot.com/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-profitou-iliou-thorikou-keratea/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-georgiou-keratea",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint George, Keratea",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0393\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 - \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1",
    "seat": "Keratea",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-georgiou-keratea/"
    ],
    "address": [
      "\u0392\u03b1\u03c3. \u03a3\u03bf\u03c6\u03af\u03b1\u03c2 \u03c4\u03ad\u03c1\u03bc\u03b1 \u03a4.\u039a. 190 01, \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22990 66440"
    ],
    "emails": [
      "ag.georgioskeratea@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-georgiou-keratea/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agion-anargyron-plakas-keratea",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Holy Unmercenaries, Plaka, Keratea",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u0391\u03bd\u03b1\u03c1\u03b3\u03cd\u03c1\u03c9\u03bd \u03a0\u03bb\u03ac\u03ba\u03b1\u03c2 - \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1",
    "seat": "Keratea",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
      "https://imml.gr/proskinimata/ieros-naos-agion-anargyron-plakas-keratea/"
    ],
    "address": [
      "\u03a4.\u039a. 19001 \u03a0\u03bb\u03ac\u03ba\u03b1 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22920 23204"
    ],
    "emails": [
      "ag.anargiroiplaka@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agion-anargyron-plakas-keratea/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-dimitriou-keratea",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Demetrios, Keratea",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0394\u03b7\u03bc\u03b7\u03c4\u03c1\u03af\u03bf\u03c5 - \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1",
    "seat": "Keratea",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-dimitriou-keratea/"
    ],
    "address": [
      "\u03a0\u03bb\u03b1\u03c4\u03b5\u03af\u03b1 \u0392\u03b1\u03c3. \u0393\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 \u03a4.\u039a. 19001, \u03a0\u03bb\u03ac\u03ba\u03b1 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22990 69205"
    ],
    "emails": [
      "ag.dimitrioskeratea@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-dimitriou-keratea/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-konstantinou-kai-elenis-kamarizis-agios-konstantinos",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saints Constantine and Helen, Kamariza",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u039a\u03c9\u03bd\u03c3\u03c4\u03b1\u03bd\u03c4\u03af\u03bd\u03bf\u03c5 \u03ba\u03b1\u03b9 \u0395\u03bb\u03ad\u03bd\u03b7\u03c2 \u039a\u03b1\u03bc\u03b1\u03c1\u03af\u03b6\u03b7\u03c2 - \u0386\u03b3\u03b9\u03bf\u03c2 \u039a\u03c9\u03bd\u03c3\u03c4\u03b1\u03bd\u03c4\u03af\u03bd\u03bf\u03c2",
    "seat": "Agios Konstantinos",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-konstantinou-kai-elenis-kamarizis-agios-konstantinos/"
    ],
    "address": [
      "\u03a4.\u039a.:19500 \u03a4.\u0398.:7844, \u039a\u03b1\u03bc\u03ac\u03c1\u03b9\u03b6\u03b1 \u039b\u03b1\u03c5\u03c1\u03af\u03bf\u03c5, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "emails": [
      "ag.kostantinoueleniskamariza@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-konstantinou-kai-elenis-kamarizis-agios-konstantinos/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agion-theodoron-anavyssos",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Holy Theodores, Anavyssos",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u0398\u03b5\u03bf\u03b4\u03ce\u03c1\u03c9\u03bd - \u0391\u03bd\u03ac\u03b2\u03c5\u03c3\u03c3\u03bf\u03c2",
    "seat": "Anavyssos",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
      "https://imml.gr/proskinimata/ieros-naos-agion-theodoron-anavyssos/"
    ],
    "address": [
      "\u039b\u03b5\u03c9\u03c6. \u039a\u03b1\u03c1\u03b1\u03bc\u03b1\u03bd\u03bb\u03ae \u03a4.\u039a. 19013, \u0391\u03bd\u03ac\u03b2\u03c5\u03c3\u03c3\u03bf\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22910 41464"
    ],
    "emails": [
      "ag.theodoroianavissos@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agion-theodoron-anavyssos/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agias-paraskevis-mavrou-lithariou-anavyssos",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Paraskevi, Mavro Lithari, Anavyssos",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03c1\u03b1\u03c3\u03ba\u03b5\u03c5\u03ae\u03c2 \u039c\u03b1\u03cd\u03c1\u03bf \u039b\u03b9\u03b8\u03ac\u03c1\u03b9 - \u0391\u03bd\u03ac\u03b2\u03c5\u03c3\u03c3\u03bf\u03c2",
    "seat": "Anavyssos",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
      "https://imml.gr/proskinimata/ieros-naos-agias-paraskevis-mavrou-lithariou-anavyssos/"
    ],
    "address": [
      "\u03a0\u03b1\u03bb\u03b1\u03bc\u03ac 41, \u03a4.\u039a. 19013 \u039c\u03b1\u03cd\u03c1\u03bf \u039b\u03b9\u03b8\u03b1\u03c1\u03b9, \u0391\u03bd\u03ac\u03b2\u03c5\u03c3\u03c3\u03bf\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22910 61172"
    ],
    "emails": [
      "ag.paraskevianavissos@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agias-paraskevis-mavrou-lithariou-anavyssos/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agias-eirinis-palaia-fokaia",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Irene, Palaia Fokaia",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u0395\u03b9\u03c1\u03ae\u03bd\u03b7\u03c2 - \u03a0\u03b1\u03bb\u03b1\u03b9\u03ac \u03a6\u03ce\u03ba\u03b1\u03b9\u03b1",
    "seat": "Palaia Fokaia",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
      "https://imml.gr/proskinimata/ieros-naos-agias-eirinis-palaia-fokaia/"
    ],
    "address": [
      "\u03a4 \u039a. 190 13 \u03a0\u03b1\u03bb\u03b1\u03b9\u03ac \u03a6\u03ce\u03ba\u03b1\u03b9\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22910 36238"
    ],
    "emails": [
      "ag.eirinipalaiafokea@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agias-eirinis-palaia-fokaia/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-koimiseos-tis-theotokou-saronis",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Dormition of the Theotokos, Saronida",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 - \u03a3\u03b1\u03c1\u03c9\u03bd\u03af\u03c2",
    "seat": "Saronida",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-saronis/"
    ],
    "address": [
      "\u03a0. \u03a7\u03cc\u03c1\u03c4\u03b7 \u03a4.\u039a. 19013, \u03a3\u03b1\u03c1\u03c9\u03bd\u03af\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22910 53634"
    ],
    "emails": [
      "koim.theotokousaronida@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-saronis/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agias-paraskevis-lavreotiki",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Paraskevi, Lavrio",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03c1\u03b1\u03c3\u03ba\u03b5\u03c5\u03ae\u03c2 - \u039b\u03b1\u03c5\u03c1\u03b5\u03c9\u03c4\u03b9\u03ba\u03ae",
    "seat": "Lavrio",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
      "https://imml.gr/proskinimata/ieros-naos-agias-paraskevis-lavreotiki/"
    ],
    "address": [
      "\u0391\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03c1\u03b1\u03c3\u03ba\u03b5\u03c5\u03ae\u03c2 \u03ba\u03b1\u03b9 \u039b\u03b1\u03b6\u03b1\u03c1\u03af\u03b4\u03bf\u03c5 \u03a4.\u039a. 19500, \u039b\u03b1\u03cd\u03c1\u03b9\u03bf \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22920 25336"
    ],
    "emails": [
      "enoriaapl@gmail.com",
      "ag.paraskevilavrio@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agias-paraskevis-lavreotiki/",
      "https://imml.gr/iera-mitropolis/kliros/st-lauriou-anavisou/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-andrea-lavreotiki",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint Andrew, Lavrio",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0391\u03bd\u03b4\u03c1\u03ad\u03b1 - \u039b\u03b1\u03c5\u03c1\u03b5\u03c9\u03c4\u03b9\u03ba\u03ae",
    "seat": "Lavrio",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-andrea-lavreotiki/"
    ],
    "address": [
      "\u0391\u03b3. \u0391\u03bd\u03b4\u03c1\u03ad\u03bf\u03c5 18 \u03a4.\u039a. 195 00, \u039b\u03b1\u03cd\u03c1\u03b9\u03bf \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22920 22411"
    ],
    "emails": [
      "ag.andreaslavrio@imml.gr"
    ],
    "site": "http://www.agiosandreaslavriou.com/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-andrea-lavreotiki/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-evangelismou-tis-theotokou-lavreotiki",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Annunciation of the Theotokos, Lavrio",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0395\u03c5\u03b1\u03b3\u03b3\u03b5\u03bb\u03b9\u03c3\u03bc\u03bf\u03cd \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 - \u039b\u03b1\u03c5\u03c1\u03b5\u03c9\u03c4\u03b9\u03ba\u03ae",
    "seat": "Lavrio",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
      "https://imml.gr/proskinimata/ieros-naos-evangelismou-tis-theotokou-lavreotiki/"
    ],
    "address": [
      "\u0395\u03c5\u03b1\u03b3\u03b3\u03b5\u03bb\u03b9\u03c3\u03c4\u03c1\u03af\u03b1\u03c2 \u03a4.\u039a. 195 00, \u039b\u03b1\u03cd\u03c1\u03b9\u03bf \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22920 25110"
    ],
    "emails": [
      "euaggelismoslavrio@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-evangelismou-tis-theotokou-lavreotiki/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-ioanni-rosou-lavreotiki",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of Saint John the Russian, Lavrio",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 \u03a1\u03ce\u03c3\u03bf\u03c5 - \u039b\u03b1\u03c5\u03c1\u03b5\u03c9\u03c4\u03b9\u03ba\u03ae",
    "seat": "Lavrio",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-ioanni-rosou-lavreotiki/"
    ],
    "address": [
      "\u03a4.\u039a.: 19500 \u039b\u03b1\u03cd\u03c1\u03b9\u03bf \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22920 26848"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-ioanni-rosou-lavreotiki/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-panagias-eleousas-legrainon-lavreotiki",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Parish Church",
    "name": "Church of the Merciful Theotokos, Legraina",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u03a0\u03b1\u03bd\u03b1\u03b3\u03af\u03b1\u03c2 \u0395\u03bb\u03b5\u03bf\u03cd\u03c3\u03b1\u03c2 \u039b\u03b5\u03b3\u03c1\u03b1\u03b9\u03bd\u03ce\u03bd - \u039b\u03b1\u03c5\u03c1\u03b5\u03c9\u03c4\u03b9\u03ba\u03ae",
    "seat": "Legraina",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
      "https://imml.gr/proskinimata/ieros-naos-panagias-eleousas-legrainon-lavreotiki/"
    ],
    "address": [
      "\u03a4.\u039a.: 19500 \u039b\u03b5\u03b3\u03c1\u03b1\u03b9\u03bd\u03ac \u03a3\u03bf\u03c5\u03bd\u03af\u03bf\u03c5, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22920 51913"
    ],
    "emails": [
      "panagiaeleousalegrena@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-panagias-eleousas-legrainon-lavreotiki/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-anastaseos-tou-christou-iera-proskynimata",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Pilgrimage Church",
    "name": "Shrine of the Resurrection of Christ, Spata",
    "local": "\u0399\u03b5\u03c1\u03cc \u03a0\u03c1\u03bf\u03c3\u03ba\u03cd\u03bd\u03b7\u03bc\u03b1 \u0391\u03bd\u03b1\u03c3\u03c4\u03ac\u03c3\u03b5\u03c9\u03c2 \u03c4\u03bf\u03c5 \u03a7\u03c1\u03b9\u03c3\u03c4\u03bf\u03cd \u03a3\u03c0\u03ac\u03c4\u03c9\u03bd",
    "seat": "Spata",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/iera-proskynimata/",
      "https://imml.gr/proskinimata/ieros-naos-anastaseos-tou-christou-iera-proskynimata/"
    ],
    "address": [
      "\u0391\u03b3\u03af\u03bf\u03c5 \u0394\u03b7\u03bc\u03b7\u03c4\u03c1\u03af\u03bf\u03c5 23, T.K.: 190 04, \u03a3\u03c0\u03ac\u03c4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6632312"
    ],
    "emails": [
      "anastasixristosspata@imml.gr"
    ],
    "site": "https://oxristosstaspata.weebly.com/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-anastaseos-tou-christou-iera-proskynimata/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agias-marinas-alykou-iera-proskynimata",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Pilgrimage Church",
    "name": "Shrine of Saint Marina, Alyko",
    "local": "\u0399\u03b5\u03c1\u03cc \u03a0\u03c1\u03bf\u03c3\u03ba\u03cd\u03bd\u03b7\u03bc\u03b1 \u0391\u03b3\u03af\u03b1\u03c2 \u039c\u03b1\u03c1\u03af\u03bd\u03b1\u03c2 \u0391\u03bb\u03c5\u03ba\u03bf\u03cd",
    "seat": "Alyko",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/iera-proskynimata/",
      "https://imml.gr/proskinimata/ieros-naos-agias-marinas-alykou-iera-proskynimata/"
    ],
    "address": [
      "34\u03bf \u03c7\u03bb\u03bc. \u039b\u03b5\u03c9\u03c6\u03cc\u03c1\u03bf\u03c5 \u0391\u03b8\u03b7\u03bd\u03ce\u03bd \u03a3\u03bf\u03c5\u03bd\u03af\u03bf\u03c5 \u03a4\u039a: 194 00, \u0391\u03bb\u03c5\u03ba\u03cc\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22910 90182"
    ],
    "emails": [
      "ag.marinaalikos@imml.gr"
    ],
    "site": "https://www.agiamarinaalykou.gr/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agias-marinas-alykou-iera-proskynimata/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-nektariou-kamarizis-iera-proskynimata",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Pilgrimage Church",
    "name": "Shrine of Saint Nektarios, Kamariza",
    "local": "\u0399\u03b5\u03c1\u03cc \u03a0\u03c1\u03bf\u03c3\u03ba\u03cd\u03bd\u03b7\u03bc\u03b1 \u0391\u03b3\u03af\u03bf\u03c5 \u039d\u03b5\u03ba\u03c4\u03b1\u03c1\u03af\u03bf\u03c5 \u039a\u03b1\u03bc\u03b1\u03c1\u03af\u03b6\u03b7\u03c2",
    "seat": "Kamariza",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/iera-proskynimata/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-nektariou-kamarizis-iera-proskynimata/"
    ],
    "address": [
      "\u03a4\u039a: 195 00 \u039a\u03b1\u03bc\u03ac\u03c1\u03b9\u03b6\u03b1 - \u039b\u03b1\u03cd\u03c1\u03b9\u03bf, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22920 24312"
    ],
    "emails": [
      "ag.nektarioskamariza@imml.gr"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-nektariou-kamarizis-iera-proskynimata/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agies-myrofores-panoramatos-pallinis-mitropolotika-parekklisia",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Metropolitan Chapel",
    "name": "Chapel of the Holy Myrrhbearers, Panorama Pallinis",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u039c\u03c5\u03c1\u03bf\u03c6\u03cc\u03c1\u03c9\u03bd \u03a0\u03b1\u03bd\u03bf\u03c1\u03ac\u03bc\u03b1\u03c4\u03bf\u03c2 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7\u03c2",
    "seat": "Pallini",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/mitropolitika-parekklisia/",
      "https://imml.gr/proskinimata/ieros-naos-agies-myrofores-panoramatos-pallinis-mitropolotika-parekklisia/"
    ],
    "address": [
      "\u039a\u03c9\u03c3\u03c4\u03ae \u03a0\u03b1\u03bb\u03b1\u03bc\u03ac 18 & \u0395\u03c0\u03c4\u03ac \u0391\u03c3\u03c4\u03ad\u03c1\u03c9\u03bd \u03a4.\u039a. 153 51, \u03a0\u03b1\u03bd\u03cc\u03c1\u03b1\u03bc\u03b1 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6039851"
    ],
    "emails": [
      "info@myrofores.gr",
      "ag.myroforespallini@imml.gr"
    ],
    "site": "https://www.myrofores.gr/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agies-myrofores-panoramatos-pallinis-mitropolotika-parekklisia/",
      "https://imml.gr/iera-mitropolis/kliros/mitropolitika-parekklisia/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agion-anargyron-palaias-fokaias-mitropolotika-parekklisia",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Metropolitan Chapel",
    "name": "Chapel of the Holy Unmercenaries, Palaia Fokaia",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u0391\u03bd\u03b1\u03c1\u03b3\u03cd\u03c1\u03c9\u03bd \u03a0\u03b1\u03bb\u03b1\u03b9\u03ac\u03c2 \u03a6\u03c9\u03ba\u03b1\u03af\u03b1\u03c2",
    "seat": "Palaia Fokaia",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/mitropolitika-parekklisia/",
      "https://imml.gr/proskinimata/ieros-naos-agion-anargyron-palaias-fokaias-mitropolotika-parekklisia/"
    ],
    "address": [
      "\u03a0\u03b1\u03bb\u03b1\u03b9\u03ac \u03a6\u03ce\u03ba\u03b1\u03b9\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agion-rafail-nikolaou-kai-eirinis-mitropolotika-parekklisia",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Metropolitan Chapel",
    "name": "Chapel of Saints Raphael, Nicholas and Irene, Koropi",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u03a1\u03b1\u03c6\u03b1\u03ae\u03bb, \u039d\u03b9\u03ba\u03bf\u03bb\u03ac\u03bf\u03c5 \u03ba\u03b1\u03b9 \u0395\u03b9\u03c1\u03ae\u03bd\u03b7\u03c2",
    "seat": "Koropi",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/mitropolitika-parekklisia/",
      "https://imml.gr/proskinimata/ieros-naos-agion-rafail-nikolaou-kai-eirinis-mitropolotika-parekklisia/"
    ],
    "address": [
      "A\u03b3\u03af\u03bf\u03c5 \u03a1\u03b1\u03c6\u03b1\u03ae\u03bb, \u039a\u03bf\u03cd\u00ad\u03c0\u03b9 \u039a\u03bf\u00ad\u03c1\u03c9\u00ad\u03c0\u03af\u00ad\u03bf\u03c5 \u03a4.\u039a. 194 00 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210-6622220",
      "+30 210-6628028"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agion-rafail-nikolaou-kai-eirinis-mitropolotika-parekklisia/",
      "https://imml.gr/iera-mitropolis/kliros/mitropolitika-parekklisia/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28",
    "emails": [
      "analipsikoropi@imml.gr"
    ]
  },
  {
    "id": "gr-mesogaia-ieros-naos-agiou-georgiou-glykon-neron-mitropolotika-parekklisia",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Metropolitan Chapel",
    "name": "Chapel of Saint George, Glyka Nera",
    "local": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0393\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 \u0393\u03bb\u03c5\u03ba\u03ce\u03bd \u039d\u03b5\u03c1\u03ce\u03bd",
    "seat": "Glyka Nera",
    "country": "GR",
    "sources": [
      "https://imml.gr/category/proskinimata/mitropolitika-parekklisia/",
      "https://imml.gr/proskinimata/ieros-naos-agiou-georgiou-glykon-neron-mitropolotika-parekklisia/"
    ],
    "address": [
      "\u038c\u03b8\u03c9\u03bd\u03bf\u03c2 28 \u03a4.\u039a.: 153 54, \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 3511538"
    ],
    "site": "https://agiosgeorgios-glykonneron.gr/",
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agiou-georgiou-glykon-neron-mitropolotika-parekklisia/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-im-ag-athanasiou-kouvara",
    "parent": "gr-mesogaia",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Monastery of Saint Athanasios, Kouvaras",
    "local": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0391\u03b3\u03af\u03bf\u03c5 \u0391\u03b8\u03b1\u03bd\u03b1\u03c3\u03af\u03bf\u03c5 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac",
    "seat": "Kouvaras",
    "country": "GR",
    "sources": [
      "https://imml.gr/iera-mitropolis/ieres-mones/",
      "https://imml.gr/proskinimata/im-ag-athanasiou-kouvara/"
    ],
    "address": [
      "\u0395\u03c0\u03b1\u03c1\u03c7\u03b9\u03b1\u03ba\u03ae \u03bf\u03b4\u03cc\u03c2 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac - \u03a0\u03cc\u03c1\u03c4\u03bf \u03a1\u03ac\u03c6\u03c4\u03b7 T.K. 190 01 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22990 42775"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/im-ag-athanasiou-kouvara/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-iera-moni-agias-aikaterinis-pallinis-ieres-mones",
    "parent": "gr-mesogaia",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Monastery of Saint Catherine, Pallini",
    "local": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0391\u03b3\u03af\u03b1\u03c2 \u0391\u03b9\u03ba\u03b1\u03c4\u03b5\u03c1\u03af\u03bd\u03b7\u03c2 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7\u03c2  (\u03ad\u03bd\u03b8\u03b1 \u03bf \u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u03a0\u03b1\u03ca\u03c3\u03af\u03bf\u03c5 \u03c4\u03bf\u03c5 \u0391\u03b3\u03b9\u03bf\u03c1\u03b5\u03af\u03c4\u03bf\u03c5)",
    "seat": "Pallini",
    "country": "GR",
    "sources": [
      "https://imml.gr/iera-mitropolis/ieres-mones/",
      "https://imml.gr/proskinimata/iera-moni-agias-aikaterinis-pallinis-ieres-mones/"
    ],
    "address": [
      "\u039f\u03b4\u03cc\u03c2 \u0395\u03b8\u03bd. \u0391\u03bd\u03c4\u03b9\u03c3\u03c4\u03ac\u03c3\u03b5\u03c9\u03c2 33 T.K. 153 51 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "site": "https://www.imagaikaterinispallinis.gr/",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-im-analipsews-kerateas",
    "parent": "gr-mesogaia",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Monastery of the Good Thief and the Ascension of the Lord, Keratea",
    "local": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0395\u03c5\u03b3\u03bd\u03ce\u03bc\u03bf\u03bd\u03bf\u03c2 \u039b\u03b7\u03c3\u03c4\u03bf\u03cd (\u0391\u03bd\u03b1\u03bb\u03ae\u03c8\u03b5\u03c9\u03c2 \u039a\u03c5\u03c1\u03af\u03bf\u03c5) \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2",
    "seat": "Keratea",
    "country": "GR",
    "sources": [
      "https://imml.gr/iera-mitropolis/ieres-mones/",
      "https://imml.gr/proskinimata/im-analipsews-kerateas/"
    ],
    "address": [
      "\u038c\u03c1\u03bf\u03c2 \u03a0\u03ac\u03bd\u03b5\u03b9\u03bf\u03bd T.K. 190 01 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-im-ag-triados-korwpiou",
    "parent": "gr-mesogaia",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Monastery of the Holy Trinity, Koropi",
    "local": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0391\u03b3\u03af\u03b1\u03c2 \u03a4\u03c1\u03b9\u03ac\u03b4\u03bf\u03c2 \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "seat": "Koropi",
    "country": "GR",
    "sources": [
      "https://imml.gr/iera-mitropolis/ieres-mones/",
      "https://imml.gr/proskinimata/im-ag-triados-korwpiou/"
    ],
    "address": [
      "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u039b\u03b1\u03bc\u03c0\u03c1\u03b9\u03ba\u03ac T.K.: 194 00 \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-im-vhthleem-korwpiou",
    "parent": "gr-mesogaia",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Monastery of Bethlehem, Koropi",
    "local": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0392\u03b7\u03b8\u03bb\u03b5\u03ad\u03bc \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "seat": "Koropi",
    "country": "GR",
    "sources": [
      "https://imml.gr/iera-mitropolis/ieres-mones/",
      "https://imml.gr/proskinimata/im-vhthleem-korwpiou/"
    ],
    "address": [
      "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u03a7\u03c1\u03b9\u03c3\u03c4\u03cc\u03c2 T.K.: 194 00 \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6623560"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/im-vhthleem-korwpiou/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-iera-moni-agiou-ioannou-tou-kynigou-glykon-neron",
    "parent": "gr-mesogaia",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Monastery of Saint John the Hunter, Glyka Nera",
    "local": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0391\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 \u03c4\u03bf\u03c5 \u039a\u03c5\u03bd\u03b7\u03b3\u03bf\u03cd \u0393\u03bb\u03c5\u03ba\u03ce\u03bd \u039d\u03b5\u03c1\u03ce\u03bd",
    "seat": "Glyka Nera",
    "country": "GR",
    "sources": [
      "https://imml.gr/iera-mitropolis/ieres-mones/",
      "https://imml.gr/proskinimata/iera-moni-agiou-ioannou-tou-kynigou-glykon-neron/"
    ],
    "address": [
      "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u038c\u03c1\u03bf\u03c2 \u03a5\u03bc\u03b7\u03c4\u03c4\u03cc\u03c2 T.K.: 153 54 \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6017125"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/iera-moni-agiou-ioannou-tou-kynigou-glykon-neron/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-iera-moni-panagias-pantanassis-kerateas",
    "parent": "gr-mesogaia",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Monastery of the Theotokos, Queen of All, Keratea",
    "local": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u03a0\u03b1\u03bd\u03b1\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03bd\u03c4\u03b1\u03bd\u03ac\u03c3\u03c3\u03b7\u03c2 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2",
    "seat": "Keratea",
    "country": "GR",
    "sources": [
      "https://imml.gr/iera-mitropolis/ieres-mones/",
      "https://imml.gr/proskinimata/iera-moni-panagias-pantanassis-kerateas/"
    ],
    "address": [
      "T.K.: 190 01 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22990 67869"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/iera-moni-panagias-pantanassis-kerateas/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-iera-moni-agias-eirinis-chrysovalantou-karella",
    "parent": "gr-mesogaia",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Monastery of Saint Irene Chrysovalantou, Karellas",
    "local": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0391\u03b3\u03af\u03b1\u03c2 \u0395\u03b9\u03c1\u03ae\u03bd\u03b7\u03c2 \u03a7\u03c1\u03c5\u03c3\u03bf\u03b2\u03b1\u03bb\u03ac\u03bd\u03c4\u03bf\u03c5 \u039a\u03b1\u03c1\u03b5\u03bb\u03bb\u03ac",
    "seat": "Koropi",
    "country": "GR",
    "sources": [
      "https://imml.gr/iera-mitropolis/ieres-mones/",
      "https://imml.gr/proskinimata/iera-moni-agias-eirinis-chrysovalantou-karella/"
    ],
    "address": [
      "T.K. 194 00 \u039a\u03b1\u03c1\u03b5\u03bb\u03bb\u03ac\u03c2 \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6642130"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/iera-moni-agias-eirinis-chrysovalantou-karella/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-iera-moni-panagias-theoskepastou-kerateas",
    "parent": "gr-mesogaia",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Monastery of the God-Protected Theotokos, Keratea",
    "local": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u03a0\u03b1\u03bd\u03b1\u03b3\u03af\u03b1\u03c2 \u0398\u03b5\u03bf\u03c3\u03ba\u03b5\u03c0\u03ac\u03c3\u03c4\u03bf\u03c5 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2",
    "seat": "Keratea",
    "country": "GR",
    "sources": [
      "https://imml.gr/iera-mitropolis/ieres-mones/",
      "https://imml.gr/proskinimata/iera-moni-panagias-theoskepastou-kerateas/"
    ],
    "address": [
      "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u03a3\u03ba\u03ac\u03bb\u03b5\u03b6\u03b1, \u0395\u03c0\u03b1\u03c1\u03c7\u03b9\u03b1\u03ba\u03ae \u03bf\u03b4\u03cc\u03c2 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2 - \u0391\u03bd\u03b1\u03b2\u03cd\u03c3\u03c3\u03bf\u03c5 \u03a4.\u0398. 24, \u03a4.\u039a. 190 01 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22990 68291"
    ],
    "site": "https://www.imptheoskepastikeratea.gr/",
    "contact_sources": [
      "https://imml.gr/proskinimata/iera-moni-panagias-theoskepastou-kerateas/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-iera-moni-ypapantis-tou-kyriou-spaton",
    "parent": "gr-mesogaia",
    "kind": "monastery",
    "rank": "Monastery",
    "name": "Monastery of the Meeting of the Lord, Spata",
    "local": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u03a5\u03c0\u03b1\u03c0\u03b1\u03bd\u03c4\u03ae\u03c2 \u03c4\u03bf\u03c5 \u039a\u03c5\u03c1\u03af\u03bf\u03c5 \u03a3\u03c0\u03ac\u03c4\u03c9\u03bd",
    "seat": "Spata",
    "country": "GR",
    "sources": [
      "https://imml.gr/iera-mitropolis/ieres-mones/",
      "https://imml.gr/proskinimata/iera-moni-ypapantis-tou-kyriou-spaton/"
    ],
    "address": [
      "\u039f\u03b4\u03cc\u03c2 \u03a3\u03c0\u03c5\u03c1. \u039c\u03ac\u03c1\u03ba\u03bf\u03c5 5 T.K. 190 04 \u03a3\u03c0\u03ac\u03c4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 210 6633027"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/iera-moni-ypapantis-tou-kyriou-spaton/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-iero-isychastirio-apostolou-pavlou-palaiokamarizis",
    "parent": "gr-mesogaia",
    "kind": "monastery",
    "rank": "Hesychasterion",
    "name": "Hesychasterion of the Apostle Paul, Palaia Kamariza",
    "local": "\u0399\u03b5\u03c1\u03cc \u0397\u03c3\u03c5\u03c7\u03b1\u03c3\u03c4\u03ae\u03c1\u03b9\u03bf \u0391\u03c0\u03bf\u03c3\u03c4\u03cc\u03bb\u03bf\u03c5 \u03a0\u03b1\u03cd\u03bb\u03bf\u03c5 \u03a0\u03b1\u03bb\u03b1\u03b9\u03bf\u03ba\u03b1\u03bc\u03b1\u03c1\u03af\u03b6\u03b7\u03c2",
    "seat": "Palaia Kamariza",
    "country": "GR",
    "sources": [
      "https://imml.gr/iera-mitropolis/ieres-mones/",
      "https://imml.gr/proskinimata/iero-isychastirio-apostolou-pavlou-palaiokamarizis/"
    ],
    "address": [
      "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u03a0\u03b1\u03bb\u03b1\u03b9\u03bf\u03ba\u03b1\u03bc\u03ac\u03c1\u03b9\u03b6\u03b1 \u03a0\u03bb\u03ac\u03ba\u03b1\u03c2 \u03a4.\u0398. 17, T.K.: 195 00 \u039b\u03b1\u03cd\u03c1\u03b9\u03bf \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22920 60389"
    ],
    "emails": [
      "iKappavlos@gmail.com"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/iero-isychastirio-apostolou-pavlou-palaiokamarizis/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28",
    "site": "https://www.saintpauls-monastery.gr"
  },
  {
    "id": "gr-mesogaia-iero-isychastirio-koimiseos-theotokou-koropiou",
    "parent": "gr-mesogaia",
    "kind": "monastery",
    "rank": "Hesychasterion",
    "name": "Hesychasterion of the Dormition of the Theotokos, Koropi",
    "local": "\u0399\u03b5\u03c1\u03cc \u0397\u03c3\u03c5\u03c7\u03b1\u03c3\u03c4\u03ae\u03c1\u03b9\u03bf \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "seat": "Koropi",
    "country": "GR",
    "sources": [
      "https://imml.gr/iera-mitropolis/ieres-mones/",
      "https://imml.gr/proskinimata/iero-isychastirio-koimiseos-theotokou-koropiou/"
    ],
    "address": [
      "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u039b\u03b1\u03bc\u03c0\u03c1\u03b9\u03ba\u03ac T.K. 194 00 \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 211 0156414"
    ],
    "emails": [
      "imktheotokoukoropi@gmail.com"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/iero-isychastirio-koimiseos-theotokou-koropiou/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-ieros-naos-agias-skepis-kouvara-metochio-ieras-monis-osiou-grigoriou-agiou-orous",
    "parent": "gr-mesogaia",
    "kind": "parish",
    "rank": "Monastic Dependency",
    "name": "Church of the Holy Protection, Dependency of the Monastery of Saint Gregory of Mount Athos, Kouvaras",
    "local": "I\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u03a3\u03ba\u03ad\u03c0\u03b7\u03c2 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac  \u039c\u03b5\u03c4\u03cc\u03c7\u03b9\u03bf \u0399\u03b5\u03c1\u03ac\u03c2 \u039c\u03bf\u03bd\u03ae\u03c2 \u039f\u03c3\u03af\u03bf\u03c5 \u0393\u03c1\u03b7\u03b3\u03bf\u03c1\u03af\u03bf\u03c5 \u0391\u03b3\u03af\u03bf\u03c5 \u038c\u03c1\u03bf\u03c5\u03c2",
    "seat": "Kouvaras",
    "country": "GR",
    "sources": [
      "https://imml.gr/iera-mitropolis/ieres-mones/",
      "https://imml.gr/proskinimata/ieros-naos-agias-skepis-kouvara-metochio-ieras-monis-osiou-grigoriou-agiou-orous/"
    ],
    "address": [
      "\u039f\u03b4\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0393\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 T.K. 190 01 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "phones": [
      "+30 22990 48718"
    ],
    "contact_sources": [
      "https://imml.gr/proskinimata/ieros-naos-agias-skepis-kouvara-metochio-ieras-monis-osiou-grigoriou-agiou-orous/"
    ],
    "contact_checked": "2026-11-28",
    "checked": "2026-11-28"
  },
  {
    "id": "gr-mesogaia-iera-moni-ierousalim-kouvara",
    "parent": "gr-mesogaia",
    "kind": "monastery",
    "rank": "Monastic Dependency",
    "name": "Hesychasterion of the Entry of the Theotokos, New Jerusalem, Dependency of the Monastery of Saint John the Hunter, Kouvaras",
    "local": "\u0399\u03b5\u03c1\u03cc \u0397\u03c3\u03c5\u03c7\u03b1\u03c3\u03c4\u03ae\u03c1\u03b9\u03bf \u0395\u03b9\u03c3\u03bf\u03b4\u03af\u03c9\u03bd \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 - \u039d\u03ad\u03b1 \u0399\u03b5\u03c1\u03bf\u03c5\u03c3\u03b1\u03bb\u03ae\u03bc \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac  \u039c\u03b5\u03c4\u03cc\u03c7\u03b9\u03bf \u0399\u03b5\u03c1\u03ac\u03c2 \u039c\u03bf\u03bd\u03ae\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 \u03c4\u03bf\u03c5 \u039a\u03c5\u03bd\u03b7\u03b3\u03bf\u03cd",
    "seat": "Kouvaras",
    "country": "GR",
    "sources": [
      "https://imml.gr/iera-mitropolis/ieres-mones/",
      "https://imml.gr/proskinimata/iera-moni-ierousalim-kouvara/"
    ],
    "address": [
      "\u0395\u03c5\u03b1\u03b3\u03b3\u03b5\u03bb\u03af\u03c3\u03c4\u03c1\u03b9\u03b1 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
      "\u0395\u03bb\u03bb\u03ac\u03b4\u03b1"
    ],
    "checked": "2026-11-28"
  }
]
''')

SOURCE_RECORDS = json.loads(r'''
[
  {
    "category": "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u2013 \u03a3\u03c0\u03ac\u03c4\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: B\u03b1\u03c3\u03b9\u03bb\u03ad\u03c9\u03c2 \u03a0\u03b1\u03cd\u03bb\u03bf\u03c5 \u03ba\u03b1\u03b9 \u039a\u03c9\u03c3\u03c4\u03ae \u03a0\u03b1\u03bb\u03b1\u03bc\u03ac, \u03a3\u03c0\u03ac\u03c4\u03b1, T.K.: 190 04. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6632539 (& fax)",
    "url": "https://imml.gr/proskinimata/a-spaton-rafinas/ieros-naos-koimiseos-tis-theotokou-spata/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "B\u03b1\u03c3\u03b9\u03bb\u03ad\u03c9\u03c2 \u03a0\u03b1\u03cd\u03bb\u03bf\u03c5 \u03ba\u03b1\u03b9 \u039a\u03c9\u03c3\u03c4\u03ae \u03a0\u03b1\u03bb\u03b1\u03bc\u03ac, \u03a3\u03c0\u03ac\u03c4\u03b1, T.K.: 190 04"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6632539 (& fax)"
      ],
      [
        "\u0395-mail",
        "koim.theotokouspata@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 (\u03a0\u03b1\u03bd\u03c4\u03bf\u03b2\u03b1\u03c3\u03af\u03bb\u03b9\u03c3\u03c3\u03b1) \u2013 \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0392\u03b1\u03c3. \u0393\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 23, \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1 T.K.: 19009. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22940-23688",
    "url": "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-pantovasilissa-rafina/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0392\u03b1\u03c3. \u0393\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 23, \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1, T.K.: 19009"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22940-23688"
      ],
      [
        "\u0395-mail",
        "pantovasilisarafina@imml.gr"
      ],
      [
        "Website",
        "https://pantovasilissa.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03bd\u03ac\u03bb\u03b7\u03c8\u03b5\u03c9\u03c2 \u03c4\u03bf\u03c5 \u039a\u03c5\u03c1\u03af\u03bf\u03c5 \u2013 \u0394\u03b9\u03b1\u03c3\u03c4\u03b1\u03cd\u03c1\u03c9\u03c3\u03b7 \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039b\u03b5\u03c9\u03c6\u03cc\u03c1\u03bf\u03c2 \u039c\u03b1\u03c1\u03b1\u03b8\u03ce\u03bd\u03bf\u03c2, \u0394\u03b9\u03b1\u03c3\u03c4\u03b1\u03cd\u03c1\u03c9\u03c3\u03b7 \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1\u03c2 T.K.: 19 009 \u03a4.\u0398. 230. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22940-76833",
    "url": "https://imml.gr/proskinimata/ieros-naos-analipsis-diastaurosis-rafina/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039b\u03b5\u03c9\u03c6\u03cc\u03c1\u03bf\u03c2 \u039c\u03b1\u03c1\u03b1\u03b8\u03ce\u03bd\u03bf\u03c2, \u0394\u03b9\u03b1\u03c3\u03c4\u03b1\u03cd\u03c1\u03c9\u03c3\u03b7 \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1\u03c2, T.K.: 19 009, \u03a4.\u0398. 230"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22940-76833"
      ],
      [
        "\u0395-mail",
        "analipsirafinas@yahoo.com"
      ],
      [
        "Website",
        "https://analipsirafinas.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u03a0\u03b5\u03c1\u03b9\u03b2\u03bf\u03bb\u03b1\u03ba\u03af\u03c9\u03bd \u2013 \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039f\u03b9\u03ba\u03bf\u03bd\u03cc\u03bc\u03bf\u03c5 23, \u03a0\u03b5\u03c1\u03b9\u03b2\u03bf\u03bb\u03ac\u03ba\u03b9\u03b1 \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1\u03c2, T.K.: 19009. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22940-76182",
    "url": "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-perivolakion-rafina/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039f\u03b9\u03ba\u03bf\u03bd\u03cc\u03bc\u03bf\u03c5 23, \u03a0\u03b5\u03c1\u03b9\u03b2\u03bf\u03bb\u03ac\u03ba\u03b9\u03b1 \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1\u03c2, T.K.: 19009"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22940-76182"
      ],
      [
        "\u0395-mail",
        "koim.theotokourafina@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u03a4\u03c1\u03b9\u03ac\u03b4\u03bf\u03c2 \u03a0\u03b5\u03c1\u03b9\u03b2\u03bf\u03bb\u03b1\u03ba\u03af\u03c9\u03bd \u2013 \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0391\u03b3\u03af\u03b1\u03c2 \u03a4\u03c1\u03b9\u03ac\u03b4\u03bf\u03c2 26-28, \u03a0\u03b5\u03c1\u03b9\u03b2\u03bf\u03bb\u03ac\u03ba\u03b9\u03b1 \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1\u03c2, T.K.: 19 009. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22940-79997",
    "url": "https://imml.gr/proskinimata/ieros-naos-agias-triados-perivolakia/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0391\u03b3\u03af\u03b1\u03c2 \u03a4\u03c1\u03b9\u03ac\u03b4\u03bf\u03c2 26-28, \u03a0\u03b5\u03c1\u03b9\u03b2\u03bf\u03bb\u03ac\u03ba\u03b9\u03b1 \u03a1\u03b1\u03c6\u03ae\u03bd\u03b1\u03c2, T.K.: 19 009"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22940-79997"
      ],
      [
        "\u0395-mail",
        "koim.theotokourafina@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u03a3\u03bf\u03c6\u03af\u03b1\u03c2 \u039d\u03c4\u03c1\u03b1\u03c6\u03af\u03bf\u03c5 \u2013 \u03a0\u03b9\u03ba\u03ad\u03c1\u03bc\u03b9",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0391\u03bd\u03b1\u03bb\u03ae\u03c8\u03b5\u03c9\u03c2, \u039d\u03c4\u03c1\u03ac\u03c6\u03b9 \u03a0\u03b9\u03ba\u03b5\u03c1\u03bc\u03af\u03bf\u03c5 T.K.: 19 009, \u03a4.\u0398. 230. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6044126 (& fax)",
    "url": "https://imml.gr/proskinimata/ieros-naos-agias-sofias-ntrafiou-pikermi/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0391\u03bd\u03b1\u03bb\u03ae\u03c8\u03b5\u03c9\u03c2, \u039d\u03c4\u03c1\u03ac\u03c6\u03b9 \u03a0\u03b9\u03ba\u03b5\u03c1\u03bc\u03af\u03bf\u03c5 T.K.: 19 009, \u03a4.\u0398. 230"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6044126 (& fax)"
      ],
      [
        "\u0395-mail",
        "ag.sofiadrafi@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u03a7\u03c1\u03b9\u03c3\u03c4\u03bf\u03c6\u03cc\u03c1\u03bf\u03c5 \u2013 \u03a0\u03b9\u03ba\u03ad\u03c1\u03bc\u03b9",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039b\u03b5\u03c9\u03c6\u03cc\u03c1\u03bf\u03c2 \u039c\u03b1\u03c1\u03b1\u03b8\u03ce\u03bd\u03bf\u03c2 36, \u03a0\u03b9\u03ba\u03ad\u03c1\u03bc\u03b9 T.K.: 19 009. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210-6039219 (& fax)",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-christoforou-pikermi/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039b\u03b5\u03c9\u03c6\u03cc\u03c1\u03bf\u03c2 \u039c\u03b1\u03c1\u03b1\u03b8\u03ce\u03bd\u03bf\u03c2 36, \u03a0\u03b9\u03ba\u03ad\u03c1\u03bc\u03b9, T.K.: 19 009"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210-6039219 (& fax)"
      ],
      [
        "\u0395-mail",
        "ag.xristoforospikermi@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u039d\u03b9\u03ba\u03bf\u03bb\u03ac\u03bf\u03c5 \u2013 \u03a3\u03c0\u03ac\u03c4\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0392\u03c5\u03b6\u03b1\u03bd\u03c4\u03af\u03bf\u03c5 6, \u03a3\u03c0\u03ac\u03c4\u03b1 T.K.: 19004. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210-6632702, 210-6025874 (& fax)",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-nikolaou-spata/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "B\u03c5\u03b6\u03b1\u03bd\u03c4\u03af\u03bf\u03c5 6, \u03a3\u03c0\u03ac\u03c4\u03b1 T.K.: 19004"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6632702 210 6025874 (& fax)"
      ],
      [
        "\u0395-mail",
        "ag.nikolaosspata@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u039a\u03c5\u03c1\u03b9\u03b1\u03ba\u03ae\u03c2 \u2013 \u03a3\u03c0\u03ac\u03c4\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a0\u03bb\u03b1\u03c4\u03b5\u03af\u03b1 \u0391\u03b3\u03af\u03b1\u03c2 \u039a\u03c5\u03c1\u03b9\u03b1\u03ba\u03ae\u03c2, \u0391\u03b3\u03af\u03b1 \u039a\u03c5\u03c1\u03b9\u03b1\u03ba\u03ae \u03a3\u03c0\u03ac\u03c4\u03c9\u03bd T.K.: 190 04. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22940-89689",
    "url": "https://imml.gr/proskinimata/ieros-naos-agias-kyriakis-spata/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03bb\u03b1\u03c4\u03b5\u03af\u03b1 \u0391\u03b3\u03af\u03b1\u03c2 \u039a\u03c5\u03c1\u03b9\u03b1\u03ba\u03ae\u03c2, \u0391\u03b3\u03af\u03b1 \u039a\u03c5\u03c1\u03b9\u03b1\u03ba\u03ae \u03a3\u03c0\u03ac\u03c4\u03c9\u03bd, T.K.: 190 04"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22940 89689"
      ],
      [
        "\u0395-mail",
        "ag.kiriakispata@imml.gr"
      ],
      [
        "Website",
        "https://www.agia-kyriaki.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u0391\u03bd\u03b1\u03c1\u03b3\u03cd\u03c1\u03c9\u03bd \u2013 \u03a3\u03c0\u03ac\u03c4\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: T.K.: 19 004 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6632425",
    "url": "https://imml.gr/proskinimata/ieros-naos-agion-anargyron-spata/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "T.K.: 19 004 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6632425"
      ],
      [
        "\u0395-mail",
        "koim.theotokouspata@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/b-artemidos/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u03a5\u03c0\u03b1\u03c0\u03b1\u03bd\u03c4\u03ae\u03c2 \u03c4\u03bf\u03c5 \u039a\u03c5\u03c1\u03af\u03bf\u03c5 \u2013 \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0386\u03c1\u03c4\u03b7\u03c2 6 \u03ba\u03b1\u03b9 \u039f\u03b4\u03b7\u03b3\u03b7\u03c4\u03c1\u03af\u03b1\u03c2 \u03a4.\u039a. 19016, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22940 85000",
    "url": "https://imml.gr/proskinimata/ieros-naos-ypapantis-tou-kyriou-artemis/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0386\u03c1\u03c4\u03b7\u03c2 6 \u03ba\u03b1\u03b9 \u039f\u03b4\u03b7\u03b3\u03b7\u03c4\u03c1\u03af\u03b1\u03c2 \u03a4.\u039a. 19016, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22940 85000"
      ],
      [
        "\u0395-mail",
        "ipapantitoukiriouartemida@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/b-artemidos/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0386\u03b3\u03b9\u03bf\u03c2 \u03a3\u03b5\u03c1\u03b1\u03c6\u03b5\u03af\u03bc \u2013 \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0394\u03c1\u03cc\u03bc\u03bf\u03c2 19, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 T.K.: 19 016, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22940 84869 (& fax)",
    "url": "https://imml.gr/proskinimata/ieros-naos-agios-serafeim-artemis/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0394\u03c1\u03cc\u03bc\u03bf\u03c2 19, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 T.K.: 19 016, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22940 84869 (& fax)"
      ],
      [
        "\u0395-mail",
        "ag.serafimartemida@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/b-artemidos/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03c1\u03b1\u03c3\u03ba\u03b5\u03c5\u03ae\u03c2 \u2013 \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a7\u03b1\u03c4\u03b6\u03b7\u03b3\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 4, \u03a4.\u039a. 19016 \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22940 84692",
    "url": "https://imml.gr/proskinimata/ieros-naos-agias-paraskevis-artemis/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a7\u03b1\u03c4\u03b6\u03b7\u03b3\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 4, \u03a4.\u039a. 19016 \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22940 84692"
      ],
      [
        "\u0395-mail",
        "ag.paraskevisartemida@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/b-artemidos/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u03a0\u03b1\u03bd\u03b1\u03b3\u03b9\u03ac\u03c2 \u0393\u03b9\u03ac\u03c4\u03c1\u03b9\u03c3\u03c3\u03b1\u03c2 \u2013 \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a0\u03b1\u03bd\u03b1\u03b3\u03af\u03b1\u03c2 \u0393\u03b9\u03ac\u03c4\u03c1\u03b9\u03c3\u03c3\u03b1\u03c2 2, \u03a4.\u039a. 19 016 \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22940 49254",
    "url": "https://imml.gr/proskinimata/ieros-naos-panagias-giatrissas-artemis/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03b1\u03bd\u03b1\u03b3\u03af\u03b1\u03c2 \u0393\u03b9\u03ac\u03c4\u03c1\u03b9\u03c3\u03c3\u03b1\u03c2 2, \u03a4.\u039a. 19 016 \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22940 49254"
      ],
      [
        "\u0395-mail",
        "panagiagiatrissaartemida@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/b-artemidos/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u039d\u03b9\u03ba\u03bf\u03bb\u03ac\u03bf\u03c5 (\u03bf \u03b5\u03bd \u0392\u03bf\u03c5\u03bd\u03ad\u03bd\u03bf\u03b9\u03c2) \u2013 \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: 25\u03b7\u03c2 \u039c\u03b1\u03c1\u03c4\u03af\u03bf\u03c5 45, \u03a4.\u039a. 19016 \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22940 25171",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-nikolaou-o-en-vounenois-artemis/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "25\u03b7\u03c2 \u039c\u03b1\u03c1\u03c4\u03af\u03bf\u03c5 45, \u03a4.\u039a. 19016 \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22940 25171"
      ],
      [
        "\u0395-mail",
        "ag.nikolaouneouartemida@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/b-artemidos/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u039a\u03c9\u03bd\u03c3\u03c4\u03b1\u03bd\u03c4\u03af\u03bd\u03bf\u03c5 \u03ba\u03b1\u03b9 \u0395\u03bb\u03ad\u03bd\u03b7\u03c2 \u2013 \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a4\u03ad\u03c1\u03bc\u03b1 A\u03b3. \u039a\u03c9\u03bd\u03c3\u03c4\u03b1\u03bd\u03c4\u03af\u03bd\u03bf\u03c5 \u03a4.\u039a. 19016, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22940 48971",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-konstantinou-kai-elenis-artemis/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a4\u03ad\u03c1\u03bc\u03b1 A\u03b3. \u039a\u03c9\u03bd\u03c3\u03c4\u03b1\u03bd\u03c4\u03af\u03bd\u03bf\u03c5 \u03a4.\u039a. 19016, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22940 48971"
      ],
      [
        "\u0395-mail",
        "ag.kostantinoueleniskamariza@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/b-artemidos/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u039a\u03bf\u03c3\u03bc\u03ac \u2013 \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: A\u03b3. \u039a\u03bf\u03c3\u03bc\u03ac \u0391\u03b9\u03c4\u03c9\u03bb\u03bf\u03cd 1 \u03a4.\u039a. 19016, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22940 86085",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-kosma-artemis/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "A\u03b3. \u039a\u03bf\u03c3\u03bc\u03ac \u0391\u03b9\u03c4\u03c9\u03bb\u03bf\u03cd 1 \u03a4.\u039a. 19016, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22940 86085"
      ],
      [
        "\u0395-mail",
        "ag.kosmasartemida@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/b-artemidos/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u2013 \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039b\u03b5\u03c9\u03c6. \u0392\u03c1\u03b1\u03c5\u03c1\u03ce\u03bd\u03bf\u03c2 \u2013 10\u03b7 \u03c3\u03c4\u03ac\u03c3\u03b7 \u03a4.\u039a. 19016, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22940 48322",
    "url": "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-artemis/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039b\u03b5\u03c9\u03c6. \u0392\u03c1\u03b1\u03c5\u03c1\u03ce\u03bd\u03bf\u03c2 \u2013 10\u03b7 \u03c3\u03c4\u03ac\u03c3\u03b7 \u03a4.\u039a. 19016, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22940 48322"
      ],
      [
        "\u0395-mail",
        "koim.theotokouartemida@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/b-artemidos/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u039c\u03b1\u03c1\u03af\u03bd\u03b1\u03c2 \u2013 \u0386\u03c1\u03c4\u03b5\u03bc\u03b9\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0398\u03b5\u03bc\u03b9\u03c3\u03c4\u03bf\u03ba\u03bb\u03ad\u03bf\u03c5\u03c2 \u03ba\u03b1\u03b9 \u038e\u03b4\u03c1\u03b1\u03c2, \u03a4.\u039a. 19016 \u03a4.\u0398. 53, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22940 83050, 22940 83193",
    "url": "https://imml.gr/proskinimata/agia-marina-artemis/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0398\u03b5\u03bc\u03b9\u03c3\u03c4\u03bf\u03ba\u03bb\u03ad\u03bf\u03c5\u03c2 \u03ba\u03b1\u03b9 \u038e\u03b4\u03c1\u03b1\u03c2, \u03a4.\u039a. 19016 \u03a4.\u0398. 53, \u0391\u03c1\u03c4\u03ad\u03bc\u03b9\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22940 83050, 22940 83193"
      ],
      [
        "\u0395-mail",
        "ag.marinisartemida@imml.gr"
      ],
      [
        "Website",
        "https://inamaartemidos.wordpress.com/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 (\u03a0\u03b1\u03bd\u03b1\u03b3\u03af\u03c4\u03c3\u03b1) \u2013 \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039b\u03b5\u03c9\u03c6\u03cc\u03c1\u03bf\u03c2 \u03a3\u03c0\u03ac\u03c4\u03c9\u03bd 2, \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2 T.K.: 153 44 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6610910",
    "url": "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-panagitsa-gerakas/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039b\u03b5\u03c9\u03c6\u03cc\u03c1\u03bf\u03c2 \u03a3\u03c0\u03ac\u03c4\u03c9\u03bd 2, \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2 T.K.: 153 44 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6610910"
      ],
      [
        "\u0395-mail",
        "koim.theotokougeraka@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 \u0398\u03b5\u03bf\u03bb\u03cc\u03b3\u03bf\u03c5 \u03a3\u03c4\u03b1\u03c5\u03c1\u03bf\u03cd \u2013 \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0391\u03b3.\u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 \u0398\u03b5\u03bf\u03bb\u03cc\u03b3\u03bf\u03c5 & \u039c\u03b9\u03b1\u03bf\u03cd\u03bb\u03b7, \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2 T.K.: 15344. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6610759",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-ioanni-theologou-stavrou-gerakas/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0391\u03b3.\u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 \u0398\u03b5\u03bf\u03bb\u03cc\u03b3\u03bf\u03c5 & \u039c\u03b9\u03b1\u03bf\u03cd\u03bb\u03b7, \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2 T.K.: 15344"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6610759"
      ],
      [
        "\u0395-mail",
        "ag.ioannisgeraka@imml.gr"
      ],
      [
        "Website",
        "https://ioannistheologosgerakas.wordpress.com/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u0398\u03b5\u03bf\u03b4\u03ce\u03c1\u03c9\u03bd \u0393\u03b1\u03c1\u03b3\u03b7\u03c4\u03c4\u03bf\u03cd \u2013 \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0391\u03b3\u03af\u03c9\u03bd \u0398\u03b5\u03bf\u03b4\u03ce\u03c1\u03c9\u03bd 1, \u03a4.\u039a. 153 44 \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6611596",
    "url": "https://imml.gr/proskinimata/ieros-naos-agion-theodoron-gargittou-gerakas/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0391\u03b3\u03af\u03c9\u03bd \u0398\u03b5\u03bf\u03b4\u03ce\u03c1\u03c9\u03bd 1, \u03a4.\u039a. 153 44 \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6611596"
      ],
      [
        "\u0395-mail",
        "ag.theodoroigeraka@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 \u03a0\u03c1\u03bf\u03b4\u03c1\u03cc\u03bc\u03bf\u03c5 \u2013 \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: I\u03c9\u03b1\u03bd\u03bd\u03af\u03bd\u03c9\u03bd 16, \u03a4.\u039a. 153 44 \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6611671",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-ioanni-prodromou-gerakas/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "I\u03c9\u03b1\u03bd\u03bd\u03af\u03bd\u03c9\u03bd 16, \u03a4.\u039a. 153 44 \u0393\u03ad\u03c1\u03b1\u03ba\u03b1\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6611671"
      ],
      [
        "\u0395-mail",
        "ag.ioannisprodromosgeraka@imml.gr"
      ],
      [
        "Website",
        "https://www.aioannis.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u2013 \u0391\u03bd\u03b8\u03bf\u03cd\u03c3\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a0\u03bb\u03b1\u03c4\u03b5\u03af\u03b1 \u0397\u03c1\u03ce\u03c9\u03bd, \u03a4.\u039a. 153 49 \u0391\u03bd\u03b8\u03bf\u03cd\u03c3\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6667351",
    "url": "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-anthousa/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03bb\u03b1\u03c4\u03b5\u03af\u03b1 \u0397\u03c1\u03ce\u03c9\u03bd, \u03a4.\u039a. 153 49 \u0391\u03bd\u03b8\u03bf\u03cd\u03c3\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6667351"
      ],
      [
        "\u0395-mail",
        "koim.theotokouanthousa@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u03a3\u03c0\u03c5\u03c1\u03af\u03b4\u03c9\u03bd\u03bf\u03c2 \u0395\u03c1\u03b3\u03b1\u03c4\u03b9\u03ba\u03ce\u03bd \u03ba\u03b1\u03c4\u03bf\u03b9\u03ba\u03b9\u03ce\u03bd \u2013 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a4.\u039a. 153 51, \u0395\u03c1\u03b3\u03b1\u03c4\u03b9\u03ba\u03ad\u03c2 \u03ba\u03b1\u03c4\u03bf\u03b9\u03ba\u03af\u03b5\u03c2 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6033199",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-spyridon-ergatikon-katoikion-pallini/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a4.\u039a. 153 51, \u0395\u03c1\u03b3\u03b1\u03c4\u03b9\u03ba\u03ad\u03c2 \u03ba\u03b1\u03c4\u03bf\u03b9\u03ba\u03af\u03b5\u03c2 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6033199"
      ],
      [
        "\u0395-mail",
        "ag.spiridonpallini@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u03a0\u03b1\u03bd\u03b1\u03b3\u03af\u03b1\u03c2 \u0392\u03bb\u03b1\u03c7\u03b5\u03c1\u03bd\u03ce\u03bd \u2013 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039a\u03b1\u03c1\u03b1\u03ca\u03c3\u03ba\u03ac\u03ba\u03b7 35, \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7 T.K.: 153 51. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6032401",
    "url": "https://imml.gr/proskinimata/ieros-naos-panagias-vlachernon-pallini/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039a\u03b1\u03c1\u03b1\u03ca\u03c3\u03ba\u03ac\u03ba\u03b7 35, \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7 T.K.: 153 51"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6032401"
      ],
      [
        "\u0395-mail",
        "vlacherna.pallinis@gmail.com"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u039a\u03ac\u03bd\u03c4\u03b6\u03b1\u03c2 \u2013 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 21, \u039a\u03ac\u03bd\u03c4\u03b6\u03b1 \u03a4.\u039a. 153 51, \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6659057, 210 6042644",
    "url": "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-kantzas-pallini/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 21, \u039a\u03ac\u03bd\u03c4\u03b6\u03b1 \u03a4.\u039a. 153 51, \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6659057, 210 6042644"
      ],
      [
        "\u0395-mail",
        "koim.theotokoukantza@imml.gr"
      ],
      [
        "Website",
        "https://www.kthk.org/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0393\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 \u2013 N\u03ad\u03b1 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a4.\u039a. 153 51 N\u03ad\u03b1 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210-6032196",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-georgiou-pallini/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a4.\u039a. 153 51 N\u03ad\u03b1 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210-6032196"
      ],
      [
        "\u0395-mail",
        "ag.georgiosneapallini@imml.gr"
      ],
      [
        "Website",
        "https://www.stgeorgepa.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5/\u0386\u03b3\u03b9\u03bf\u03c2 \u03a4\u03c1\u03cd\u03c6\u03c9\u03bd \u2013 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a0\u03b1\u03c4\u03c1\u03b9\u03ac\u03c1\u03c7\u03bf\u03c5 \u0393\u03c1\u03b7\u03b3\u03bf\u03c1\u03af\u03bf\u03c5 \u0395\u1ffd 10 \u03a4.\u039a. 153 51, \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6665493",
    "url": "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-pallini/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03b1\u03c4\u03c1\u03b9\u03ac\u03c1\u03c7\u03bf\u03c5 \u0393\u03c1\u03b7\u03b3\u03bf\u03c1\u03af\u03bf\u03c5 \u0395\u1ffd 10 \u03a4.\u039a. 153 51, \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6665493"
      ],
      [
        "\u0395-mail",
        "koim.theotokoupallini@imml.gr"
      ],
      [
        "Website",
        "https://www.agtrifonaspallinis.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 (\u03a0\u03b1\u03bb\u03b1\u03b9\u03bf\u03c0\u03b1\u03bd\u03b1\u03b3\u03b9\u03ac) \u2013 \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a0\u03b1\u03bb\u03b1\u03b9\u03bf\u03c0\u03b1\u03bd\u03b1\u03b3\u03b9\u03ac\u03c2 1 \u03a4.\u039a. 190 02 \u03a4.\u0398. 4576, \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6041277",
    "url": "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-palaiopanagia-paiania/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03b1\u03bb\u03b1\u03b9\u03bf\u03c0\u03b1\u03bd\u03b1\u03b3\u03b9\u03ac\u03c2 1 \u03a4.\u039a. 190 02 \u03a4.\u0398. 4576, \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6041277"
      ],
      [
        "\u0395-mail",
        "koim.theotokoupaiania@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0393\u03b5\u03bd\u03bd\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03bf\u03c5 \u03a7\u03c1\u03b9\u03c3\u03c4\u03bf\u03cd \u2013 \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a0\u03b1\u03bb\u03b1\u03b9\u03cc \u03a7\u03c9\u03c1\u03b9\u03cc, \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1, T.K.: 190 02. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6643021",
    "url": "https://imml.gr/proskinimata/ieros-naos-gennisis-tou-christou-paiania/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03b1\u03bb\u03b1\u03b9\u03cc \u03a7\u03c9\u03c1\u03b9\u03cc, \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1, T.K.: 190 02"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6643021"
      ],
      [
        "\u0395-mail",
        "gennisichristoupainia@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0391\u03bd\u03b4\u03c1\u03ad\u03b1 \u2013 \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: A\u03b3. A\u03bd\u03b4\u03c1\u03ad\u03b1, \u03a4.\u039a. 190 02 \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6646906",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-andrea-paiania/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "A\u03b3. A\u03bd\u03b4\u03c1\u03ad\u03b1, \u03a4.\u039a. 190 02 \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6646906"
      ],
      [
        "\u0395-mail",
        "ag.andreaspiania@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u0391\u03bd\u03b1\u03c1\u03b3\u03cd\u03c1\u03c9\u03bd \u2013 \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a4.\u039a. 190 02 \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6643398",
    "url": "https://imml.gr/proskinimata/ieros-naos-agion-anargyron-paiania/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a4.\u039a. 190 02 \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6643398"
      ],
      [
        "\u0395-mail",
        "ag.anargiroipaiania@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0396\u03c9\u03bf\u03b4\u03cc\u03c7\u03bf\u03c5 \u03a0\u03b7\u03b3\u03ae\u03c2 \u2013 \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a0\u03bb. \u0396\u03c9\u03bf\u03b4\u03cc\u03c7\u03bf\u03c5 \u03a0\u03b7\u03b3\u03ae\u03c2, \u03a4.\u039a. 190 02, \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6642640",
    "url": "https://imml.gr/proskinimata/ieros-naos-zoodochou-pigis-paiania/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03bb. \u0396\u03c9\u03bf\u03b4\u03cc\u03c7\u03bf\u03c5 \u03a0\u03b7\u03b3\u03ae\u03c2, \u03a4.\u039a. 190 02 \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6642640"
      ],
      [
        "\u0395-mail",
        "zwodohoupigipaiania@imml.gr"
      ],
      [
        "Website",
        "http://inzp.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u038e\u03c8\u03c9\u03c3\u03b9\u03c2 \u03c4\u03bf\u03c5 \u03a4\u03b9\u03bc\u03af\u03bf\u03c5 \u03a3\u03c4\u03b1\u03c5\u03c1\u03bf\u03cd \u2013 \u03a3\u03c4\u03b1\u03c5\u03c1\u03cc\u03c2 \u039c\u03b5\u03c3\u03bf\u03b3\u03b5\u03af\u03c9\u03bd",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039b\u03b5\u03c9\u03c6\u03cc\u03c1\u03bf\u03c2 \u039b\u03b1\u03c5\u03c1\u03af\u03bf\u03c5 \u03a4.\u039a. 153 44, \u03a3\u03c4\u03b1\u03c5\u03c1\u03cc\u03c2 \u039c\u03b5\u03c3\u03bf\u03b3\u03b5\u03af\u03c9\u03bd, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6613800",
    "url": "https://imml.gr/proskinimata/ieros-naos-ypsosis-tou-timiou-stavrou-glyka-nera/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039b\u03b5\u03c9\u03c6\u03cc\u03c1\u03bf\u03c2 \u039b\u03b1\u03c5\u03c1\u03af\u03bf\u03c5 \u03a4.\u039a. 153 44, \u03a3\u03c4\u03b1\u03c5\u03c1\u03cc\u03c2 \u039c\u03b5\u03c3\u03bf\u03b3\u03b5\u03af\u03c9\u03bd, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6613800"
      ],
      [
        "\u0395-mail",
        "timiosstaurosmesogeion@imml.gr"
      ],
      [
        "Website",
        "https://www.timiosstavros.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u03a3\u03ac\u03b2\u03b2\u03b1 \u2013 \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: A\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 8, \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac, \u03a4.\u039a. 153 44, \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6048700",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-savva-glyka-nera/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "A\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 8, \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac, \u03a4.\u039a. 153 44, \u03a0\u03b1\u03b9\u03b1\u03bd\u03af\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6048700"
      ],
      [
        "\u0395-mail",
        "ag.savvasglikanera@imml.gr \u03ba\u03b1\u03b9 agios.savvas.glyka.nera@gmail.com"
      ],
      [
        "Website",
        "http://www.agiossavvas.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039c\u03b5\u03c4\u03b1\u03bc\u03bf\u03c1\u03c6\u03ce\u03c3\u03b5\u03c9\u03c2 \u03c4\u03bf\u03c5 \u03a3\u03c9\u03c4\u03ae\u03c1\u03bf\u03c2 \u2013 \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039c\u03b5\u03c4\u03b1\u03bc\u03bf\u03c1\u03c6\u03ce\u03c3\u03b5\u03c9\u03c2 40 \u03a4.\u039a. 153 54, \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6659368",
    "url": "https://imml.gr/proskinimata/ieros-naos-metamorfoseos-tou-sotiros-glyka-nera/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039c\u03b5\u03c4\u03b1\u03bc\u03bf\u03c1\u03c6\u03ce\u03c3\u03b5\u03c9\u03c2 40 \u03a4.\u039a. 153 54, \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6659368"
      ],
      [
        "\u0395-mail",
        "metamorfosiglikanera@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0386\u03b3\u03b9\u03bf\u03c2 \u03a6\u03b1\u03bd\u03bf\u03cd\u03c1\u03b9\u03bf\u03c2 \u039a\u03b1\u03c1\u03b5\u03bb\u03bb\u03ac \u2013 \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039a\u03b1\u03c1\u03b5\u03bb\u03bb\u03ac\u03c2 \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5 \u03a4.\u039a. 194 00, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 66439929",
    "url": "https://imml.gr/proskinimata/ieros-naos-agios-fanourios-karella-koropiou/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039a\u03b1\u03c1\u03b5\u03bb\u03bb\u03ac\u03c2 \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5 \u03a4.\u039a. 194 00, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 66439929"
      ],
      [
        "\u0395-mail",
        "ag.fanourioskarellas@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03c1\u03b1\u03c3\u03ba\u03b5\u03c5\u03ae\u03c2 \u2013 \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0391\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03c1\u03b1\u03c3\u03ba\u03b5\u03c5\u03ae\u03c2 & \u039a\u03b1\u03c1\u03b1\u03ca\u03c3\u03ba\u03ac\u03ba\u03b7 18, \u039a\u03bf\u03c1\u03c9\u03c0\u03af, T.K.: 194 00. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210-6622057",
    "url": "https://imml.gr/proskinimata/ieros-naos-agias-paraskevis-koropiou/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0391\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03c1\u03b1\u03c3\u03ba\u03b5\u03c5\u03ae\u03c2 & \u039a\u03b1\u03c1\u03b1\u03ca\u03c3\u03ba\u03ac\u03ba\u03b7 18, \u039a\u03bf\u03c1\u03c9\u03c0\u03af, T.K.: 194 00"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210-6622057"
      ],
      [
        "\u0395-mail",
        "inapk.info@gmail.com"
      ],
      [
        "Website",
        "https://inapk-info.blogspot.com/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u03a0\u03ac\u03bd\u03c4\u03c9\u03bd \u2013 \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039a\u03bf\u03bb\u03bf\u03ba\u03bf\u03c4\u03c1\u03ce\u03bd\u03b7 (\u03c4\u03ad\u03c1\u03bc\u03b1), \u03a4.\u039a. 194 00, \u03a4.\u0398. 8024, \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6020793, 210 6626923",
    "url": "https://imml.gr/proskinimata/ieros-naos-agion-panton-koropiou/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039a\u03bf\u03bb\u03bf\u03ba\u03bf\u03c4\u03c1\u03ce\u03bd\u03b7 (\u03c4\u03ad\u03c1\u03bc\u03b1), \u03a4.\u039a. 194 00 \u03a4.\u0398. 8024, \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6020793, 210 6626923"
      ],
      [
        "\u0395-mail",
        "ag.panteskoropi@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u2013 \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a7\u03c1\u03ae\u03c3\u03c4\u03bf\u03c5 \u0394\u03b7\u03bc\u03b7\u03c4\u03c1\u03af\u03bf\u03c5 24 \u03a4.\u039a. 194 00, \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6622561",
    "url": "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-koropiou/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a7\u03c1\u03ae\u03c3\u03c4\u03bf\u03c5 \u0394\u03b7\u03bc\u03b7\u03c4\u03c1\u03af\u03bf\u03c5 24 \u03a4.\u039a. 194 00, \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6622561"
      ],
      [
        "\u0395-mail",
        "koim.theotokoukoropi@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u2013 \u039a\u03b9\u03c4\u03c3\u03af\u03bf\u03c5",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: E\u03bb\u03c0\u03af\u03b4\u03bf\u03c2 10 \u03a4.\u039a. 194 00 \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 9653766 (& fax), 210 9654172",
    "url": "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-kitsiou/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "E\u03bb\u03c0\u03af\u03b4\u03bf\u03c2 10 \u03a4.\u039a. 194 00 \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 9653766 (& fax), 210 9654172"
      ],
      [
        "\u0395-mail",
        "koim.theotokoukitsi@imml.gr"
      ],
      [
        "Website",
        "https://panagiaskitsikoropi.blogspot.com/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03bd\u03b1\u03bb\u03ae\u03c8\u03b5\u03c9\u03c2 \u03c4\u03bf\u03c5 \u039a\u03c5\u03c1\u03af\u03bf\u03c5 \u2013 \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0392\u03b1\u03c3. \u039a\u03c9\u03bd/\u03bd\u03bf\u03c5 298 \u03a4.\u039a. 194 00 \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6622220 (& fax), 210",
    "url": "https://imml.gr/proskinimata/ieros-naos-analipseos-tou-kyriou-koropiou/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0392\u03b1\u03c3. \u039a\u03c9\u03bd/\u03bd\u03bf\u03c5 298 \u03a4.\u039a. 194 00 \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6622220 (& fax), 210 6628028"
      ],
      [
        "\u0395-mail",
        "analipsikoropi@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u03a0\u03c1\u03bf\u03c6\u03ae\u03c4\u03bf\u03c5 \u0397\u03bb\u03b9\u03bf\u03cd \u03a0\u03cc\u03c1\u03c4\u03bf \u03a1\u03ac\u03c6\u03c4\u03b7 (\u039c\u03c0\u03b1\u03b8\u03af\u03c3\u03c4\u03b1) \u2013 \u039c\u03b1\u03c1\u03ba\u03cc\u03c0\u03bf\u03c5\u03bb\u03bf \u039c\u03b5\u03c3\u03bf\u03b3\u03b1\u03af\u03b1\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a4\u039a:19003, \u03a4.\u0398. 548 \u03a0\u03cc\u03c1\u03c4\u03bf \u03a1\u03ac\u03c6\u03c4\u03b7 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22990 75072",
    "url": "https://imml.gr/proskinimata/ieros-naos-profitou-iliou-porto-rafti-bathista-markopoulon-mesogaias/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a4\u039a:19003, \u03a4.\u0398. 548 \u03a0\u03cc\u03c1\u03c4\u03bf \u03a1\u03ac\u03c6\u03c4\u03b7 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22990 75072"
      ],
      [
        "\u0395-mail",
        "prof.iliasportorafti@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u039d\u03b9\u03ba\u03bf\u03bb\u03ac\u03bf\u03c5 \u2013 \u039c\u03b1\u03c1\u03ba\u03cc\u03c0\u03bf\u03c5\u03bb\u03bf \u039c\u03b5\u03c3\u03bf\u03b3\u03b1\u03af\u03b1\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a7\u03b1\u03c1. \u039d\u03b9\u03ba\u03bf\u03bb\u03ac\u03bf\u03c5 \u03ba\u03b1\u03b9 \u039a\u03bf\u03c5\u03bc\u03c0\u03ae, \u03a4\u039a:19003 \u039c\u03b1\u03c1\u03ba\u03cc\u03c0\u03bf\u03c5\u03bb\u03bf \u039c\u03b5\u03c3\u03bf\u03b3\u03b1\u03af\u03b1\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22990 40040",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-nikolaou-markopoulon-mesogaias/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a7\u03b1\u03c1. \u039d\u03b9\u03ba\u03bf\u03bb\u03ac\u03bf\u03c5 \u03ba\u03b1\u03b9 \u039a\u03bf\u03c5\u03bc\u03c0\u03ae, \u03a4\u039a:19003 \u039c\u03b1\u03c1\u03ba\u03cc\u03c0\u03bf\u03c5\u03bb\u03bf \u039c\u03b5\u03c3\u03bf\u03b3\u03b1\u03af\u03b1\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22990 40040"
      ],
      [
        "\u0395-mail",
        "ag.nikolaosmark@yahoo.gr"
      ],
      [
        "Website",
        "http://agnikolaosmark.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03b7 \u2013 \u039c\u03b1\u03c1\u03ba\u03cc\u03c0\u03bf\u03c5\u03bb\u03bf \u039c\u03b5\u03c3\u03bf\u03b3\u03b1\u03af\u03b1\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a0\u03bb\u03b1\u03c4\u03b5\u03af\u03b1 \u0394\u03b7\u03bc\u03bf\u03c3\u03b8\u03ad\u03bd\u03bf\u03c5\u03c2 \u03a3\u03c9\u03c4\u03b7\u03c1\u03af\u03bf\u03c5 \u03a4.\u039a. 19003 \u039c\u03b1\u03c1\u03ba\u03cc\u03c0\u03bf\u03c5\u03bb\u03bf \u039c\u03b5\u03c3\u03bf\u03b3\u03b1\u03af\u03b1\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22990 25381",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-ioanni-markopoulon-mesogaias/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03bb\u03b1\u03c4\u03b5\u03af\u03b1 \u0394\u03b7\u03bc\u03bf\u03c3\u03b8\u03ad\u03bd\u03bf\u03c5\u03c2 \u03a3\u03c9\u03c4\u03b7\u03c1\u03af\u03bf\u03c5 \u03a4.\u039a. 19003 \u039c\u03b1\u03c1\u03ba\u03cc\u03c0\u03bf\u03c5\u03bb\u03bf \u039c\u03b5\u03c3\u03bf\u03b3\u03b1\u03af\u03b1\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22990 25381"
      ],
      [
        "\u0395-mail",
        "info@agioanmark.gr"
      ],
      [
        "Website",
        "http://www.agioanmark.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u03a0\u03ad\u03c4\u03b1\u03c2 \u2013 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039b\u03b5\u03c9\u03c6. \u03a3\u03bf\u03c5\u03bd\u03af\u03bf\u03c5 \u03ba\u03b1 \u0393. \u03a0\u03b1\u03c0\u03b1\u03bd\u03b4\u03c1\u03ad\u03bf\u03c5 \u03a4.\u039a. 19003 \u03a0\u03ad\u03c4\u03b1 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22990 68407",
    "url": "https://imml.gr/proskinimata/ieros-naos-koimhsews-theotokou-petas-kouvaras/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039b\u03b5\u03c9\u03c6. \u03a3\u03bf\u03c5\u03bd\u03af\u03bf\u03c5 \u03ba\u03b1 \u0393. \u03a0\u03b1\u03c0\u03b1\u03bd\u03b4\u03c1\u03ad\u03bf\u03c5 \u03a4.\u039a. 19003 \u03a0\u03ad\u03c4\u03b1 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22990 68407"
      ],
      [
        "\u0395-mail",
        "ag.theodoroipeta@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0394\u03b7\u03bc\u03b7\u03c4\u03c1\u03af\u03bf\u03c5 \u2013 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0391\u03b3. \u0394\u03b7\u03bc\u03b7\u03c4\u03c1\u03af\u03bf\u03c5 58 \u03a4.\u039a. 19003 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22990 69070",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-dimitriou-kouvaras/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0391\u03b3. \u0394\u03b7\u03bc\u03b7\u03c4\u03c1\u03af\u03bf\u03c5 58 \u03a4.\u039a. 19003 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22990 69070"
      ],
      [
        "\u0395-mail",
        "ag.dimitrioskouvara@imml.gr"
      ],
      [
        "Website",
        "http://www.agiosdimitrioskouvaras.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u0391\u03c0\u03bf\u03c3\u03c4\u03cc\u03bb\u03c9\u03bd \u2013 \u03a0\u03b1\u03c1\u03b1\u03bb\u03af\u03b1 \u039a\u03b1\u03bb\u03c5\u03b2\u03af\u03c9\u03bd \u0398\u03bf\u03c1\u03b9\u03ba\u03bf\u03cd",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039a\u03cd\u03c0\u03c1\u03bf\u03c5 16, \u03a4.\u039a. 190 10 \u03a0\u03b1\u03c1\u03b1\u03bb\u03af\u03b1 \u039a\u03b1\u03bb\u03c5\u03b2\u03af\u03c9\u03bd \u0398\u03bf\u03c1\u03b9\u03ba\u03bf\u03cd, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22910 27014",
    "url": "https://imml.gr/proskinimata/ieros-naos-agion-apostolon-kalyvia-thorikou/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039a\u03cd\u03c0\u03c1\u03bf\u03c5 16, \u03a4.\u039a. 190 10 \u03a0\u03b1\u03c1\u03b1\u03bb\u03af\u03b1 \u039a\u03b1\u03bb\u03c5\u03b2\u03af\u03c9\u03bd \u0398\u03bf\u03c1\u03b9\u03ba\u03bf\u03cd, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22910 27014"
      ],
      [
        "\u0395-mail",
        "ag.apostoloikalivia@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0395\u03c5\u03b1\u03b3\u03b3\u03b5\u03bb\u03b9\u03c3\u03bc\u03bf\u03cd \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u2013 \u039a\u03b1\u03bb\u03cd\u03b2\u03b9\u03b1 \u0398\u03bf\u03c1\u03b9\u03ba\u03bf\u03cd",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a0\u03bb\u03b1\u03c4\u03b5\u03af\u03b1 \u039a\u03b1\u03bb\u03c5\u03b2\u03af\u03c9\u03bd \u03a4.\u039a. 190 10, \u039a\u03b1\u03bb\u03cd\u03b2\u03b9\u03b1 \u0398\u03bf\u03c1\u03b9\u03ba\u03bf\u03cd, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22990 48485",
    "url": "https://imml.gr/proskinimata/ieros-naos-evangelismou-tis-theotokou-kalyvia-thorikou/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03bb\u03b1\u03c4\u03b5\u03af\u03b1 \u039a\u03b1\u03bb\u03c5\u03b2\u03af\u03c9\u03bd \u03a4.\u039a. 190 10, \u039a\u03b1\u03bb\u03cd\u03b2\u03b9\u03b1 \u0398\u03bf\u03c1\u03b9\u03ba\u03bf\u03cd, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22990 48485"
      ],
      [
        "\u0395-mail",
        "euaggelismoskalivia@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u03a0\u03c1\u03bf\u03c6\u03ae\u03c4\u03bf\u03c5 \u0397\u03bb\u03b9\u03bf\u03cd \u0398\u03bf\u03c1\u03b9\u03ba\u03bf\u03cd \u2013 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: T\u03bf\u03c5\u03c1\u03ba\u03bf\u03bb\u03af\u03bc\u03b1\u03bd\u03bf \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2 \u03a4.\u039a. 190 10, \u03a4.\u0398. 9106, \u0398\u03bf\u03c1\u03b9\u03ba\u03cc, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22920 40481",
    "url": "https://imml.gr/proskinimata/ieros-naos-profitou-iliou-thorikou-keratea/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "T\u03bf\u03c5\u03c1\u03ba\u03bf\u03bb\u03af\u03bc\u03b1\u03bd\u03bf \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2 \u03a4.\u039a. 190 10, \u03a4.\u0398. 9106, \u0398\u03bf\u03c1\u03b9\u03ba\u03cc, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22920 40481"
      ],
      [
        "\u0395-mail",
        "prof.iliasthorikou@imml.gr"
      ],
      [
        "Website",
        "https://ieros-naos-profitou-ilia.blogspot.com/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0393\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 \u2013 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0392\u03b1\u03c3. \u03a3\u03bf\u03c6\u03af\u03b1\u03c2 \u03c4\u03ad\u03c1\u03bc\u03b1 \u03a4.\u039a. 190 01, \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22990 66440",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-georgiou-keratea/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0392\u03b1\u03c3. \u03a3\u03bf\u03c6\u03af\u03b1\u03c2 \u03c4\u03ad\u03c1\u03bc\u03b1 \u03a4.\u039a. 190 01, \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22990 66440"
      ],
      [
        "\u0395-mail",
        "ag.georgioskeratea@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u0391\u03bd\u03b1\u03c1\u03b3\u03cd\u03c1\u03c9\u03bd \u03a0\u03bb\u03ac\u03ba\u03b1\u03c2 \u2013 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a4.\u039a. 19001 \u03a0\u03bb\u03ac\u03ba\u03b1 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22920 23204",
    "url": "https://imml.gr/proskinimata/ieros-naos-agion-anargyron-plakas-keratea/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a4.\u039a. 19001 \u03a0\u03bb\u03ac\u03ba\u03b1 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22920 23204"
      ],
      [
        "\u0395-mail",
        "ag.anargiroiplaka@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0394\u03b7\u03bc\u03b7\u03c4\u03c1\u03af\u03bf\u03c5 \u2013 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a0\u03bb\u03b1\u03c4\u03b5\u03af\u03b1 \u0392\u03b1\u03c3. \u0393\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 \u03a4.\u039a. 19001 \u03a0\u03bb\u03ac\u03ba\u03b1 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22990 69205",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-dimitriou-keratea/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03bb\u03b1\u03c4\u03b5\u03af\u03b1 \u0392\u03b1\u03c3. \u0393\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 \u03a4.\u039a. 19001, \u03a0\u03bb\u03ac\u03ba\u03b1 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22990 69205"
      ],
      [
        "\u0395-mail",
        "ag.dimitrioskeratea@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u039a\u03c9\u03bd\u03c3\u03c4\u03b1\u03bd\u03c4\u03af\u03bd\u03bf\u03c5 \u03ba\u03b1\u03b9 \u0395\u03bb\u03ad\u03bd\u03b7\u03c2 \u039a\u03b1\u03bc\u03b1\u03c1\u03af\u03b6\u03b7\u03c2 \u2013 \u0386\u03b3\u03b9\u03bf\u03c2 \u039a\u03c9\u03bd\u03c3\u03c4\u03b1\u03bd\u03c4\u03af\u03bd\u03bf\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a4.\u039a.:19500 \u03a4.\u0398.: 7844, \u039a\u03b1\u03bc\u03ac\u03c1\u03b9\u03b6\u03b1 \u039b\u03b1\u03c5\u03c1\u03af\u03bf\u03c5, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22910-41464",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-konstantinou-kai-elenis-kamarizis-agios-konstantinos/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a4.\u039a.:19500 \u03a4.\u0398.:7844, \u039a\u03b1\u03bc\u03ac\u03c1\u03b9\u03b6\u03b1 \u039b\u03b1\u03c5\u03c1\u03af\u03bf\u03c5, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22910-41464"
      ],
      [
        "\u0395-mail",
        "ag.kostantinoueleniskamariza@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u0398\u03b5\u03bf\u03b4\u03ce\u03c1\u03c9\u03bd \u2013 \u0391\u03bd\u03ac\u03b2\u03c5\u03c3\u03c3\u03bf\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039b\u03b5\u03c9\u03c6. \u039a\u03b1\u03c1\u03b1\u03bc\u03b1\u03bd\u03bb\u03ae \u03a4.\u039a. 19013, \u0391\u03bd\u03ac\u03b2\u03c5\u03c3\u03c3\u03bf\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22910 41464",
    "url": "https://imml.gr/proskinimata/ieros-naos-agion-theodoron-anavyssos/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039b\u03b5\u03c9\u03c6. \u039a\u03b1\u03c1\u03b1\u03bc\u03b1\u03bd\u03bb\u03ae \u03a4.\u039a. 19013, \u0391\u03bd\u03ac\u03b2\u03c5\u03c3\u03c3\u03bf\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22910 41464"
      ],
      [
        "\u0395-mail",
        "ag.theodoroianavissos@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03c1\u03b1\u03c3\u03ba\u03b5\u03c5\u03ae\u03c2 \u039c\u03b1\u03cd\u03c1\u03bf \u039b\u03b9\u03b8\u03ac\u03c1\u03b9 \u2013 \u0391\u03bd\u03ac\u03b2\u03c5\u03c3\u03c3\u03bf\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a0\u03b1\u03bb\u03b1\u03bc\u03ac 41, \u03a4.\u039a. 19013 \u039c\u03b1\u03cd\u03c1\u03bf \u039b\u03b9\u03b8\u03b1\u03c1\u03b9, \u0391\u03bd\u03ac\u03b2\u03c5\u03c3\u03c3\u03bf\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22910 61172",
    "url": "https://imml.gr/proskinimata/ieros-naos-agias-paraskevis-mavrou-lithariou-anavyssos/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03b1\u03bb\u03b1\u03bc\u03ac 41, \u03a4.\u039a. 19013 \u039c\u03b1\u03cd\u03c1\u03bf \u039b\u03b9\u03b8\u03b1\u03c1\u03b9, \u0391\u03bd\u03ac\u03b2\u03c5\u03c3\u03c3\u03bf\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22910 61172"
      ],
      [
        "\u0395-mail",
        "ag.paraskevianavissos@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u0395\u03b9\u03c1\u03ae\u03bd\u03b7\u03c2 \u2013 \u03a0\u03b1\u03bb\u03b1\u03b9\u03ac \u03a6\u03ce\u03ba\u03b1\u03b9\u03b1",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a4 \u039a. 190 13 \u03a0\u03b1\u03bb\u03b1\u03b9\u03ac \u03a6\u03ce\u03ba\u03b1\u03b9\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22910 36238",
    "url": "https://imml.gr/proskinimata/ieros-naos-agias-eirinis-palaia-fokaia/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a4 \u039a. 190 13 \u03a0\u03b1\u03bb\u03b1\u03b9\u03ac \u03a6\u03ce\u03ba\u03b1\u03b9\u03b1, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22910 36238"
      ],
      [
        "\u0395-mail",
        "ag.eirinipalaiafokea@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u2013 \u03a3\u03b1\u03c1\u03c9\u03bd\u03af\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a0. \u03a7\u03cc\u03c1\u03c4\u03b7 \u03a4.\u039a. 19013, \u03a3\u03b1\u03c1\u03c9\u03bd\u03af\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22910 53634",
    "url": "https://imml.gr/proskinimata/ieros-naos-koimiseos-tis-theotokou-saronis/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0. \u03a7\u03cc\u03c1\u03c4\u03b7 \u03a4.\u039a. 19013, \u03a3\u03b1\u03c1\u03c9\u03bd\u03af\u03b4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22910 53634"
      ],
      [
        "\u0395-mail",
        "koim.theotokousaronida@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03c1\u03b1\u03c3\u03ba\u03b5\u03c5\u03ae\u03c2 \u2013 \u039b\u03b1\u03c5\u03c1\u03b5\u03c9\u03c4\u03b9\u03ba\u03ae",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0391\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03c1\u03b1\u03c3\u03ba\u03b5\u03c5\u03ae\u03c2 \u03ba\u03b1\u03b9 \u039b\u03b1\u03b6\u03b1\u03c1\u03af\u03b4\u03bf\u03c5 \u03a4.\u039a. 19500, \u039b\u03b1\u03cd\u03c1\u03b9\u03bf \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22920 25336",
    "url": "https://imml.gr/proskinimata/ieros-naos-agias-paraskevis-lavreotiki/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0391\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03c1\u03b1\u03c3\u03ba\u03b5\u03c5\u03ae\u03c2 \u03ba\u03b1\u03b9 \u039b\u03b1\u03b6\u03b1\u03c1\u03af\u03b4\u03bf\u03c5 \u03a4.\u039a. 19500, \u039b\u03b1\u03cd\u03c1\u03b9\u03bf \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22920 25336"
      ],
      [
        "\u0395-mail",
        "enoriaapl@gmail.com"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0391\u03bd\u03b4\u03c1\u03ad\u03b1 \u2013 \u039b\u03b1\u03c5\u03c1\u03b5\u03c9\u03c4\u03b9\u03ba\u03ae",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0391\u03b3. \u0391\u03bd\u03b4\u03c1\u03ad\u03bf\u03c5 18 \u03a4.\u039a. 195 00, \u039b\u03b1\u03cd\u03c1\u03b9\u03bf \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22920 22411",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-andrea-lavreotiki/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0391\u03b3. \u0391\u03bd\u03b4\u03c1\u03ad\u03bf\u03c5 18 \u03a4.\u039a. 195 00, \u039b\u03b1\u03cd\u03c1\u03b9\u03bf \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22920 22411"
      ],
      [
        "\u0395-mail",
        "ag.andreaslavrio@imml.gr"
      ],
      [
        "Website",
        "http://www.agiosandreaslavriou.com/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0395\u03c5\u03b1\u03b3\u03b3\u03b5\u03bb\u03b9\u03c3\u03bc\u03bf\u03cd \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u2013 \u039b\u03b1\u03c5\u03c1\u03b5\u03c9\u03c4\u03b9\u03ba\u03ae",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0395\u03c5\u03b1\u03b3\u03b3\u03b5\u03bb\u03b9\u03c3\u03c4\u03c1\u03af\u03b1\u03c2 \u03a4.\u039a. 195 00, \u039b\u03b1\u03cd\u03c1\u03b9\u03bf \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22920 25110",
    "url": "https://imml.gr/proskinimata/ieros-naos-evangelismou-tis-theotokou-lavreotiki/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0395\u03c5\u03b1\u03b3\u03b3\u03b5\u03bb\u03b9\u03c3\u03c4\u03c1\u03af\u03b1\u03c2 \u03a4.\u039a. 195 00, \u039b\u03b1\u03cd\u03c1\u03b9\u03bf \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22920 25110"
      ],
      [
        "\u0395-mail",
        "euaggelismoslavrio@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 \u03a1\u03ce\u03c3\u03bf\u03c5 \u2013 \u039b\u03b1\u03c5\u03c1\u03b5\u03c9\u03c4\u03b9\u03ba\u03ae",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a4.\u039a.: 19500 \u039b\u03b1\u03cd\u03c1\u03b9\u03bf \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22920 26848 (& fax)",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-ioanni-rosou-lavreotiki/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a4.\u039a.: 19500 \u039b\u03b1\u03cd\u03c1\u03b9\u03bf \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22920 26848 (& fax)"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u03a0\u03b1\u03bd\u03b1\u03b3\u03af\u03b1\u03c2 \u0395\u03bb\u03b5\u03bf\u03cd\u03c3\u03b1\u03c2 \u039b\u03b5\u03b3\u03c1\u03b1\u03b9\u03bd\u03ce\u03bd \u2013 \u039b\u03b1\u03c5\u03c1\u03b5\u03c9\u03c4\u03b9\u03ba\u03ae",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a4.\u039a.: 19500 \u039b\u03b5\u03b3\u03c1\u03b1\u03b9\u03bd\u03ac \u03a3\u03bf\u03c5\u03bd\u03af\u03bf\u03c5, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22920 51913",
    "url": "https://imml.gr/proskinimata/ieros-naos-panagias-eleousas-legrainon-lavreotiki/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a4.\u039a.: 19500 \u039b\u03b5\u03b3\u03c1\u03b1\u03b9\u03bd\u03ac \u03a3\u03bf\u03c5\u03bd\u03af\u03bf\u03c5, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22920 51913"
      ],
      [
        "\u0395-mail",
        "panagiaeleousalegrena@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/iera-proskynimata/",
    "title": "\u0399\u03b5\u03c1\u03cc \u03a0\u03c1\u03bf\u03c3\u03ba\u03cd\u03bd\u03b7\u03bc\u03b1 \u0391\u03bd\u03b1\u03c3\u03c4\u03ac\u03c3\u03b5\u03c9\u03c2 \u03c4\u03bf\u03c5 \u03a7\u03c1\u03b9\u03c3\u03c4\u03bf\u03cd \u03a3\u03c0\u03ac\u03c4\u03c9\u03bd",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0391\u03b3\u03af\u03bf\u03c5 \u0394\u03b7\u03bc\u03b7\u03c4\u03c1\u03af\u03bf\u03c5 23, T.K.: 190 04, \u03a3\u03c0\u03ac\u03c4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 6632312",
    "url": "https://imml.gr/proskinimata/ieros-naos-anastaseos-tou-christou-iera-proskynimata/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0391\u03b3\u03af\u03bf\u03c5 \u0394\u03b7\u03bc\u03b7\u03c4\u03c1\u03af\u03bf\u03c5 23, T.K.: 190 04, \u03a3\u03c0\u03ac\u03c4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6632312"
      ],
      [
        "\u0395-mail",
        "anastasixristosspata@imml.gr"
      ],
      [
        "Website",
        "https://oxristosstaspata.weebly.com/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/iera-proskynimata/",
    "title": "\u0399\u03b5\u03c1\u03cc \u03a0\u03c1\u03bf\u03c3\u03ba\u03cd\u03bd\u03b7\u03bc\u03b1 \u0391\u03b3\u03af\u03b1\u03c2 \u039c\u03b1\u03c1\u03af\u03bd\u03b1\u03c2 \u0391\u03bb\u03c5\u03ba\u03bf\u03cd",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: 34\u03bf \u03c7\u03bb\u03bc. \u039b\u03b5\u03c9\u03c6\u03cc\u03c1\u03bf\u03c5 \u0391\u03b8\u03b7\u03bd\u03ce\u03bd \u03a3\u03bf\u03c5\u03bd\u03af\u03bf\u03c5 \u03a4\u039a: 194 00, \u0391\u03bb\u03c5\u03ba\u03cc\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22910 90182",
    "url": "https://imml.gr/proskinimata/ieros-naos-agias-marinas-alykou-iera-proskynimata/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "34\u03bf \u03c7\u03bb\u03bc. \u039b\u03b5\u03c9\u03c6\u03cc\u03c1\u03bf\u03c5 \u0391\u03b8\u03b7\u03bd\u03ce\u03bd \u03a3\u03bf\u03c5\u03bd\u03af\u03bf\u03c5 \u03a4\u039a: 194 00, \u0391\u03bb\u03c5\u03ba\u03cc\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22910 90182"
      ],
      [
        "\u0395-mail",
        "ag.marinaalikos@imml.gr"
      ],
      [
        "Website",
        "https://www.agiamarinaalykou.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/iera-proskynimata/",
    "title": "\u0399\u03b5\u03c1\u03cc \u03a0\u03c1\u03bf\u03c3\u03ba\u03cd\u03bd\u03b7\u03bc\u03b1 \u0391\u03b3\u03af\u03bf\u03c5 \u039d\u03b5\u03ba\u03c4\u03b1\u03c1\u03af\u03bf\u03c5 \u039a\u03b1\u03bc\u03b1\u03c1\u03af\u03b6\u03b7\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a4\u039a: 195 00 \u039a\u03b1\u03bc\u03ac\u03c1\u03b9\u03b6\u03b1 \u2013 \u039b\u03b1\u03cd\u03c1\u03b9\u03bf, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 22920 24312",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-nektariou-kamarizis-iera-proskynimata/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a4\u039a: 195 00 \u039a\u03b1\u03bc\u03ac\u03c1\u03b9\u03b6\u03b1 \u2013 \u039b\u03b1\u03cd\u03c1\u03b9\u03bf, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22920 24312"
      ],
      [
        "\u0395-mail",
        "ag.nektarioskamariza@imml.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/mitropolitika-parekklisia/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u039c\u03c5\u03c1\u03bf\u03c6\u03cc\u03c1\u03c9\u03bd \u03a0\u03b1\u03bd\u03bf\u03c1\u03ac\u03bc\u03b1\u03c4\u03bf\u03c2 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039a\u03c9\u03c3\u03c4\u03ae \u03a0\u03b1\u03bb\u03b1\u03bc\u03ac 18 & \u0395\u03c0\u03c4\u03ac \u0391\u03c3\u03c4\u03ad\u03c1\u03c9\u03bd \u03a4.\u039a. 153 51, \u03a0\u03b1\u03bd\u03cc\u03c1\u03b1\u03bc\u03b1 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210",
    "url": "https://imml.gr/proskinimata/ieros-naos-agies-myrofores-panoramatos-pallinis-mitropolotika-parekklisia/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039a\u03c9\u03c3\u03c4\u03ae \u03a0\u03b1\u03bb\u03b1\u03bc\u03ac 18 & \u0395\u03c0\u03c4\u03ac \u0391\u03c3\u03c4\u03ad\u03c1\u03c9\u03bd \u03a4.\u039a. 153 51, \u03a0\u03b1\u03bd\u03cc\u03c1\u03b1\u03bc\u03b1 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7\u03c2, \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6039851"
      ],
      [
        "\u0395-mail",
        "info@myrofores.gr"
      ],
      [
        "Website",
        "https://www.myrofores.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/mitropolitika-parekklisia/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u0391\u03bd\u03b1\u03c1\u03b3\u03cd\u03c1\u03c9\u03bd \u03a0\u03b1\u03bb\u03b1\u03b9\u03ac\u03c2 \u03a6\u03c9\u03ba\u03b1\u03af\u03b1\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a0\u03b1\u03bb\u03b1\u03b9\u03ac \u03a6\u03ce\u03ba\u03b1\u03b9\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae",
    "url": "https://imml.gr/proskinimata/ieros-naos-agion-anargyron-palaias-fokaias-mitropolotika-parekklisia/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03b1\u03bb\u03b1\u03b9\u03ac \u03a6\u03ce\u03ba\u03b1\u03b9\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/mitropolitika-parekklisia/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03c9\u03bd \u03a1\u03b1\u03c6\u03b1\u03ae\u03bb, \u039d\u03b9\u03ba\u03bf\u03bb\u03ac\u03bf\u03c5 \u03ba\u03b1\u03b9 \u0395\u03b9\u03c1\u03ae\u03bd\u03b7\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: A\u03b3\u03af\u03bf\u03c5 \u03a1\u03b1\u03c6\u03b1\u03ae\u03bb, \u039a\u03bf\u03cd\u00ad\u03c0\u03b9 \u039a\u03bf\u00ad\u03c1\u03c9\u00ad\u03c0\u03af\u00ad\u03bf\u03c5 \u03a4.\u039a. 194 00 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210-6622220, 210-6628028",
    "url": "https://imml.gr/proskinimata/ieros-naos-agion-rafail-nikolaou-kai-eirinis-mitropolotika-parekklisia/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "A\u03b3\u03af\u03bf\u03c5 \u03a1\u03b1\u03c6\u03b1\u03ae\u03bb, \u039a\u03bf\u03cd\u00ad\u03c0\u03b9 \u039a\u03bf\u00ad\u03c1\u03c9\u00ad\u03c0\u03af\u00ad\u03bf\u03c5 \u03a4.\u039a. 194 00 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210-6622220, 210-6628028"
      ]
    ]
  },
  {
    "category": "https://imml.gr/category/proskinimata/mitropolitika-parekklisia/",
    "title": "\u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0393\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 \u0393\u03bb\u03c5\u03ba\u03ce\u03bd \u039d\u03b5\u03c1\u03ce\u03bd",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u038c\u03b8\u03c9\u03bd\u03bf\u03c2 28 \u03a4.\u039a.: 153 54, \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac \u0391\u03c4\u03c4\u03b9\u03ba\u03ae. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf 210 3511538",
    "url": "https://imml.gr/proskinimata/ieros-naos-agiou-georgiou-glykon-neron-mitropolotika-parekklisia/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u038c\u03b8\u03c9\u03bd\u03bf\u03c2 28 \u03a4.\u039a.: 153 54, \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac \u0391\u03c4\u03c4\u03b9\u03ba\u03ae"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 3511538"
      ],
      [
        "Website",
        "https://agiosgeorgios-glykonneron.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/iera-mitropolis/ieres-mones/",
    "title": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0391\u03b3\u03af\u03bf\u03c5 \u0391\u03b8\u03b1\u03bd\u03b1\u03c3\u03af\u03bf\u03c5 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u0395\u03c0\u03b1\u03c1\u03c7\u03b9\u03b1\u03ba\u03cc\u03c2 \u03b4\u03c1\u03cc\u03bc\u03bf\u03c2 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac \u2013 \u03a0\u03cc\u03c1\u03c4\u03bf \u03a1\u03ac\u03c6\u03c4\u03b7 T.K. 190 01 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2. T\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf: 22990 42775",
    "url": "https://imml.gr/proskinimata/im-ag-athanasiou-kouvara/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0395\u03c0\u03b1\u03c1\u03c7\u03b9\u03b1\u03ba\u03ae \u03bf\u03b4\u03cc\u03c2 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac \u2013 \u03a0\u03cc\u03c1\u03c4\u03bf \u03a1\u03ac\u03c6\u03c4\u03b7 T.K. 190 01 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2"
      ],
      [
        "T\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22990 42775"
      ]
    ]
  },
  {
    "category": "https://imml.gr/iera-mitropolis/ieres-mones/",
    "title": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0391\u03b3\u03af\u03b1\u03c2 \u0391\u03b9\u03ba\u03b1\u03c4\u03b5\u03c1\u03af\u03bd\u03b7\u03c2 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7\u03c2  (\u03ad\u03bd\u03b8\u03b1 \u03bf \u0399\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u03a0\u03b1\u03ca\u03c3\u03af\u03bf\u03c5 \u03c4\u03bf\u03c5 \u0391\u03b3\u03b9\u03bf\u03c1\u03b5\u03af\u03c4\u03bf\u03c5)",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039f\u03b4\u03cc\u03c2 \u0395\u03b8\u03bd. \u0391\u03bd\u03c4\u03b9\u03c3\u03c4\u03ac\u03c3\u03b5\u03c9\u03c2 33 T.K. 153 51 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
    "url": "https://imml.gr/proskinimata/iera-moni-agias-aikaterinis-pallinis-ieres-mones/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039f\u03b4\u03cc\u03c2 \u0395\u03b8\u03bd. \u0391\u03bd\u03c4\u03b9\u03c3\u03c4\u03ac\u03c3\u03b5\u03c9\u03c2 33 T.K. 153 51 \u03a0\u03b1\u03bb\u03bb\u03ae\u03bd\u03b7 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2"
      ],
      [
        "\u0399\u03c3\u03c4\u03bf\u03c3\u03b5\u03bb\u03af\u03b4\u03b1",
        "https://www.imagaikaterinispallinis.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/iera-mitropolis/ieres-mones/",
    "title": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0395\u03c5\u03b3\u03bd\u03ce\u03bc\u03bf\u03bd\u03bf\u03c2 \u039b\u03b7\u03c3\u03c4\u03bf\u03cd (\u0391\u03bd\u03b1\u03bb\u03ae\u03c8\u03b5\u03c9\u03c2 \u039a\u03c5\u03c1\u03af\u03bf\u03c5) \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2",
    "excerpt": "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u038c\u03c1\u03bf\u03c2 \u03a0\u03ac\u03bd\u03b5\u03b9\u03bf\u03bd T.K. 190 01 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
    "url": "https://imml.gr/proskinimata/im-analipsews-kerateas/",
    "sections": [
      [
        "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae",
        "\u038c\u03c1\u03bf\u03c2 \u03a0\u03ac\u03bd\u03b5\u03b9\u03bf\u03bd T.K. 190 01 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2"
      ]
    ]
  },
  {
    "category": "https://imml.gr/iera-mitropolis/ieres-mones/",
    "title": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0391\u03b3\u03af\u03b1\u03c2 \u03a4\u03c1\u03b9\u03ac\u03b4\u03bf\u03c2 \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "excerpt": "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u039b\u03b1\u03bc\u03c0\u03c1\u03b9\u03ba\u03ac. \u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: T.K.: 194 00 \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2",
    "url": "https://imml.gr/proskinimata/im-ag-triados-korwpiou/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u039b\u03b1\u03bc\u03c0\u03c1\u03b9\u03ba\u03ac T.K.: 194 00 \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2"
      ]
    ]
  },
  {
    "category": "https://imml.gr/iera-mitropolis/ieres-mones/",
    "title": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0392\u03b7\u03b8\u03bb\u03b5\u03ad\u03bc \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "excerpt": "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u03a7\u03c1\u03b9\u03c3\u03c4\u03cc\u03c2. \u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: T.K.: 194 00 \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2. T\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf: 210 6623560",
    "url": "https://imml.gr/proskinimata/im-vhthleem-korwpiou/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u03a7\u03c1\u03b9\u03c3\u03c4\u03cc\u03c2 T.K.: 194 00 \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2"
      ],
      [
        "T\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6623560"
      ]
    ]
  },
  {
    "category": "https://imml.gr/iera-mitropolis/ieres-mones/",
    "title": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0391\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 \u03c4\u03bf\u03c5 \u039a\u03c5\u03bd\u03b7\u03b3\u03bf\u03cd \u0393\u03bb\u03c5\u03ba\u03ce\u03bd \u039d\u03b5\u03c1\u03ce\u03bd",
    "excerpt": "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u038c\u03c1\u03bf\u03c2 \u03a5\u03bc\u03b7\u03c4\u03c4\u03cc\u03c2. \u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: T.K.: 153 54 \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2. T\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf: 210 6017125",
    "url": "https://imml.gr/proskinimata/iera-moni-agiou-ioannou-tou-kynigou-glykon-neron/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u038c\u03c1\u03bf\u03c2 \u03a5\u03bc\u03b7\u03c4\u03c4\u03cc\u03c2 T.K.: 153 54 \u0393\u03bb\u03c5\u03ba\u03ac \u039d\u03b5\u03c1\u03ac \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2"
      ],
      [
        "T\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6017125"
      ]
    ]
  },
  {
    "category": "https://imml.gr/iera-mitropolis/ieres-mones/",
    "title": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u03a0\u03b1\u03bd\u03b1\u03b3\u03af\u03b1\u03c2 \u03a0\u03b1\u03bd\u03c4\u03b1\u03bd\u03ac\u03c3\u03c3\u03b7\u03c2 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: T.K.: 190 01 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf: 22990 67869",
    "url": "https://imml.gr/proskinimata/iera-moni-panagias-pantanassis-kerateas/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "T.K.: 190 01 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22990 67869"
      ]
    ]
  },
  {
    "category": "https://imml.gr/iera-mitropolis/ieres-mones/",
    "title": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0391\u03b3\u03af\u03b1\u03c2 \u0395\u03b9\u03c1\u03ae\u03bd\u03b7\u03c2 \u03a7\u03c1\u03c5\u03c3\u03bf\u03b2\u03b1\u03bb\u03ac\u03bd\u03c4\u03bf\u03c5 \u039a\u03b1\u03c1\u03b5\u03bb\u03bb\u03ac",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: T.K. 194 00 \u039a\u03b1\u03c1\u03b5\u03bb\u03bb\u03ac\u03c2 \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf: 210 6642130",
    "url": "https://imml.gr/proskinimata/iera-moni-agias-eirinis-chrysovalantou-karella/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "T.K. 194 00 \u039a\u03b1\u03c1\u03b5\u03bb\u03bb\u03ac\u03c2 \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6642130"
      ]
    ]
  },
  {
    "category": "https://imml.gr/iera-mitropolis/ieres-mones/",
    "title": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u03a0\u03b1\u03bd\u03b1\u03b3\u03af\u03b1\u03c2 \u0398\u03b5\u03bf\u03c3\u03ba\u03b5\u03c0\u03ac\u03c3\u03c4\u03bf\u03c5 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2",
    "excerpt": "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u03a3\u03ba\u03ac\u03bb\u03b5\u03b6\u03b1, \u03b5\u03c0\u03b1\u03c1\u03c7\u03b9\u03b1\u03ba\u03cc\u03c2 \u03b4\u03c1\u03cc\u03bc\u03bf\u03c2 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2 \u2013 \u0391\u03bd\u03b1\u03b2\u03cd\u03c3\u03c3\u03bf\u03c5. \u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a4.\u0398. 24 \u03a4.\u039a. 190 01 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2.",
    "url": "https://imml.gr/proskinimata/iera-moni-panagias-theoskepastou-kerateas/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u03a3\u03ba\u03ac\u03bb\u03b5\u03b6\u03b1, \u0395\u03c0\u03b1\u03c1\u03c7\u03b9\u03b1\u03ba\u03ae \u03bf\u03b4\u03cc\u03c2 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1\u03c2 \u2013 \u0391\u03bd\u03b1\u03b2\u03cd\u03c3\u03c3\u03bf\u03c5 \u03a4.\u0398. 24, \u03a4.\u039a. 190 01 \u039a\u03b5\u03c1\u03b1\u03c4\u03ad\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22990 68291"
      ],
      [
        "Website",
        "https://www.imptheoskepastikeratea.gr/"
      ]
    ]
  },
  {
    "category": "https://imml.gr/iera-mitropolis/ieres-mones/",
    "title": "\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u03a5\u03c0\u03b1\u03c0\u03b1\u03bd\u03c4\u03ae\u03c2 \u03c4\u03bf\u03c5 \u039a\u03c5\u03c1\u03af\u03bf\u03c5 \u03a3\u03c0\u03ac\u03c4\u03c9\u03bd",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039f\u03b4\u03cc\u03c2 \u03a3\u03c0\u03c5\u03c1. \u039c\u03ac\u03c1\u03ba\u03bf\u03c5 5, T.K. 190 04 \u03a3\u03c0\u03ac\u03c4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf: 210 6633027",
    "url": "https://imml.gr/proskinimata/iera-moni-ypapantis-tou-kyriou-spaton/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039f\u03b4\u03cc\u03c2 \u03a3\u03c0\u03c5\u03c1. \u039c\u03ac\u03c1\u03ba\u03bf\u03c5 5 T.K. 190 04 \u03a3\u03c0\u03ac\u03c4\u03b1 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6633027"
      ]
    ]
  },
  {
    "category": "https://imml.gr/iera-mitropolis/ieres-mones/",
    "title": "\u0399\u03b5\u03c1\u03cc \u0397\u03c3\u03c5\u03c7\u03b1\u03c3\u03c4\u03ae\u03c1\u03b9\u03bf \u0391\u03c0\u03bf\u03c3\u03c4\u03cc\u03bb\u03bf\u03c5 \u03a0\u03b1\u03cd\u03bb\u03bf\u03c5 \u03a0\u03b1\u03bb\u03b1\u03b9\u03bf\u03ba\u03b1\u03bc\u03b1\u03c1\u03af\u03b6\u03b7\u03c2",
    "excerpt": "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u03a0\u03b1\u03bb\u03b1\u03b9\u03bf\u03ba\u03b1\u03bc\u03ac\u03c1\u03b9\u03b6\u03b1 \u03a0\u03bb\u03ac\u03ba\u03b1\u03c2. \u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u03a4.\u0398. 17, T.K.: 195 00 \u039b\u03b1\u03cd\u03c1\u03b9\u03bf \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf: 22920 60389",
    "url": "https://imml.gr/proskinimata/iero-isychastirio-apostolou-pavlou-palaiokamarizis/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u03a0\u03b1\u03bb\u03b1\u03b9\u03bf\u03ba\u03b1\u03bc\u03ac\u03c1\u03b9\u03b6\u03b1 \u03a0\u03bb\u03ac\u03ba\u03b1\u03c2 \u03a4.\u0398. 17, T.K.: 195 00 \u039b\u03b1\u03cd\u03c1\u03b9\u03bf \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22920 60389"
      ],
      [
        "E-mail",
        "iKappavlos@gmail.com"
      ],
      [
        "Website",
        "www.saintpauls-monastery.gr"
      ]
    ]
  },
  {
    "category": "https://imml.gr/iera-mitropolis/ieres-mones/",
    "title": "\u0399\u03b5\u03c1\u03cc \u0397\u03c3\u03c5\u03c7\u03b1\u03c3\u03c4\u03ae\u03c1\u03b9\u03bf \u039a\u03bf\u03b9\u03bc\u03ae\u03c3\u03b5\u03c9\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u039a\u03bf\u03c1\u03c9\u03c0\u03af\u03bf\u03c5",
    "excerpt": "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u039b\u03b1\u03bc\u03c0\u03c1\u03b9\u03ba\u03ac. \u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: T.K. 194 00 \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf: 211 0156414",
    "url": "https://imml.gr/proskinimata/iero-isychastirio-koimiseos-theotokou-koropiou/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u039b\u03b1\u03bc\u03c0\u03c1\u03b9\u03ba\u03ac T.K. 194 00 \u039a\u03bf\u03c1\u03c9\u03c0\u03af \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "211 0156414"
      ],
      [
        "E-mail",
        "imktheotokoukoropi@gmail.com"
      ]
    ]
  },
  {
    "category": "https://imml.gr/iera-mitropolis/ieres-mones/",
    "title": "I\u03b5\u03c1\u03cc\u03c2 \u039d\u03b1\u03cc\u03c2 \u0391\u03b3\u03af\u03b1\u03c2 \u03a3\u03ba\u03ad\u03c0\u03b7\u03c2 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac  \u039c\u03b5\u03c4\u03cc\u03c7\u03b9\u03bf \u0399\u03b5\u03c1\u03ac\u03c2 \u039c\u03bf\u03bd\u03ae\u03c2 \u039f\u03c3\u03af\u03bf\u03c5 \u0393\u03c1\u03b7\u03b3\u03bf\u03c1\u03af\u03bf\u03c5 \u0391\u03b3\u03af\u03bf\u03c5 \u038c\u03c1\u03bf\u03c5\u03c2",
    "excerpt": "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7: \u039f\u03b4\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0393\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 T.K. 190 01 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf: 22990 48718",
    "url": "https://imml.gr/proskinimata/ieros-naos-agias-skepis-kouvara-metochio-ieras-monis-osiou-grigoriou-agiou-orous/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u039f\u03b4\u03cc\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0393\u03b5\u03c9\u03c1\u03b3\u03af\u03bf\u03c5 T.K. 190 01 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac\u03c2 \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2"
      ],
      [
        "T\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "22990 48718"
      ]
    ]
  },
  {
    "category": "https://imml.gr/iera-mitropolis/ieres-mones/",
    "title": "\u0399\u03b5\u03c1\u03cc \u0397\u03c3\u03c5\u03c7\u03b1\u03c3\u03c4\u03ae\u03c1\u03b9\u03bf \u0395\u03b9\u03c3\u03bf\u03b4\u03af\u03c9\u03bd \u03c4\u03b7\u03c2 \u0398\u03b5\u03bf\u03c4\u03cc\u03ba\u03bf\u03c5 \u2013 \u039d\u03ad\u03b1 \u0399\u03b5\u03c1\u03bf\u03c5\u03c3\u03b1\u03bb\u03ae\u03bc \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac  \u039c\u03b5\u03c4\u03cc\u03c7\u03b9\u03bf \u0399\u03b5\u03c1\u03ac\u03c2 \u039c\u03bf\u03bd\u03ae\u03c2 \u0391\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 \u03c4\u03bf\u03c5 \u039a\u03c5\u03bd\u03b7\u03b3\u03bf\u03cd",
    "excerpt": "\u03a0\u03b5\u03c1\u03b9\u03bf\u03c7\u03ae: \u0395\u03c5\u03b1\u03b3\u03b3\u03b5\u03bb\u03af\u03c3\u03c4\u03c1\u03b9\u03b1 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2. \u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf: 210 6017125 (\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0391\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 \u03c4\u03bf\u03c5 \u039a\u03c5\u03bd\u03b7\u03b3\u03bf\u03cd)",
    "url": "https://imml.gr/proskinimata/iera-moni-ierousalim-kouvara/",
    "sections": [
      [
        "\u0394\u03b9\u03b5\u03cd\u03b8\u03c5\u03bd\u03c3\u03b7",
        "\u0395\u03c5\u03b1\u03b3\u03b3\u03b5\u03bb\u03af\u03c3\u03c4\u03c1\u03b9\u03b1 \u039a\u03bf\u03c5\u03b2\u03b1\u03c1\u03ac \u0391\u03c4\u03c4\u03b9\u03ba\u03ae\u03c2"
      ],
      [
        "\u03a4\u03b7\u03bb\u03ad\u03c6\u03c9\u03bd\u03bf",
        "210 6017125 (\u0399\u03b5\u03c1\u03ac \u039c\u03bf\u03bd\u03ae \u0391\u03b3\u03af\u03bf\u03c5 \u0399\u03c9\u03ac\u03bd\u03bd\u03bf\u03c5 \u03c4\u03bf\u03c5 \u039a\u03c5\u03bd\u03b7\u03b3\u03bf\u03cd)"
      ]
    ]
  }
]
''')

CATEGORIES = json.loads(r'''
[
  "https://imml.gr/category/proskinimata/a-spaton-rafinas/",
  "https://imml.gr/category/proskinimata/b-artemidos/",
  "https://imml.gr/category/proskinimata/g-pallinis-geraka/",
  "https://imml.gr/category/proskinimata/d-kropias-paianias-glykon-neron/",
  "https://imml.gr/category/proskinimata/enories-e-kerateas-markopoulo/",
  "https://imml.gr/category/proskinimata/enories-st-lavriou-anavissou/",
  "https://imml.gr/category/proskinimata/iera-proskynimata/",
  "https://imml.gr/category/proskinimata/mitropolitika-parekklisia/",
  "https://imml.gr/iera-mitropolis/ieres-mones/"
]
''')

EXPECTED_COVERAGE = json.loads(r'''
{
  "contact_bodies": 81,
  "phone_bodies": 78,
  "phone_values": 85,
  "email_bodies": 69,
  "email_values": 72,
  "site_bodies": 25,
  "address_bodies": 85
}
''')

ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}
EXPECTED_RANKS = {"Parish Church": 64, "Pilgrimage Church": 3,
                  "Metropolitan Chapel": 4, "Monastery": 10,
                  "Hesychasterion": 2, "Monastic Dependency": 2}
EXPECTED_CATEGORY_COUNTS = [10, 9, 10, 14, 11, 10, 3, 4, 14]
CLERGY_EXTRA = {
    (SOURCE_RECORDS[59]["url"], "ag.paraskevilavrio@imml.gr"): (CLERGY_SIX, "Ι.Ν. Αγίας Παρασκευής Λαυρίου"),
    (SOURCE_RECORDS[67]["url"], "ag.myroforespallini@imml.gr"): (CLERGY_CHAPELS, "Ι.Ν. Αγίων Μυροφόρων Παλλήνης"),
    (SOURCE_RECORDS[69]["url"], "analipsikoropi@imml.gr"): (CLERGY_CHAPELS, "Ι.Ν. Αγίων Ραφαήλ, Νικολάου και Ειρήνης"),
}


def norm(value):
    value = html.unescape(re.sub(r"<[^>]+>", " ", value))
    return " ".join(value.replace("\u2013", "-").replace("\u2014", "-").split())


def coverage(rows):
    return {
        "contact_bodies": sum(any(k in r for k in ("phones", "emails", "site")) for r in rows),
        "phone_bodies": sum("phones" in r for r in rows),
        "phone_values": sum(len(r.get("phones", [])) for r in rows),
        "email_bodies": sum("emails" in r for r in rows),
        "email_values": sum(len(r.get("emails", [])) for r in rows),
        "site_bodies": sum("site" in r for r in rows),
        "address_bodies": sum("address" in r for r in rows),
    }


def build():
    rows = copy.deepcopy(ROWS)
    if len(rows) != 85 or len(SOURCE_RECORDS) != 85:
        raise ValueError("named source or row count drifted")
    if dict(Counter(r["rank"] for r in rows)) != EXPECTED_RANKS:
        raise ValueError("category totals drifted")
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("duplicate ID")
    if coverage(rows) != EXPECTED_COVERAGE:
        raise ValueError("contact coverage drifted")
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    for key, value in EXPECTED_COVERAGE.items():
        if ledger["published_summary"].get(key) != value:
            raise ValueError("ledger coverage differs: " + key)
    if ledger["published_summary"]["total"] != len(rows):
        raise ValueError("ledger total differs")
    for row, source in zip(rows, SOURCE_RECORDS):
        row["cite"] = list(row["sources"])
        if row["parent"] != PARENT or row["country"] != "GR":
            raise ValueError("wrong parent or country: " + row["id"])
        if norm(row["local"]) != norm(source["title"]) or row["sources"][:2] != [source["category"], source["url"]]:
            raise ValueError("source identity differs: " + row["id"])
        if not all(row.get(k) for k in ("name", "local", "seat", "rank")):
            raise ValueError("missing name: " + row["id"])
        if any(c in json.dumps(row, ensure_ascii=False) for c in "\u2013\u2014"):
            raise ValueError("forbidden dash: " + row["id"])
        if row.get("kind") not in ("parish", "monastery"):
            raise ValueError("invalid kind: " + row["id"])
        if any(k in row for k in ("phones", "emails")):
            if not row.get("contact_sources") or row.get("contact_checked") != CHECKED:
                raise ValueError("missing contact provenance: " + row["id"])
        source_text = " ".join(v for _, v in source["sections"])
        for phone in row.get("phones", []):
            digits = re.sub(r"\D", "", phone)[2:]
            if len(digits) != 10 or digits not in re.sub(r"\D", "", source_text):
                raise ValueError("unbacked phone: " + row["id"])
        for email in row.get("emails", []):
            if email.lower() not in source_text.lower():
                extra = CLERGY_EXTRA.get((source["url"], email))
                if not extra or extra[0] not in row.get("contact_sources", []):
                    raise ValueError("unbacked email: " + row["id"])
        if row.get("site") and row["site"].removeprefix("https://").removeprefix("http://").rstrip("/").lower() not in source_text.lower():
            raise ValueError("unbacked website: " + row["id"])
    return {PARENT: {"v": 1, "parent": PARENT, "country": "GR", "rows": rows}}


def fetch(url):
    last = None
    for delay in (0, 1, 3):
        if delay:
            time.sleep(delay)
        try:
            req = Request(url, headers={"User-Agent": "Mozilla/5.0 PlithosDirectoryCheck/1.0"})
            with urlopen(req, timeout=35) as response:
                if "html" not in response.headers.get("Content-Type", "").lower():
                    raise ValueError("not HTML: " + url)
                return response.read().decode("utf-8", "replace")
        except Exception as exc:
            last = exc
    raise RuntimeError("could not fetch %s: %s" % (url, last))


def cards(page):
    result = []
    for article in re.findall(r"<article\b.*?</article>", page, re.S):
        title = re.search(r'<h4[^>]*>\s*<a href="([^"]+)"[^>]*>(.*?)</a>', article, re.S)
        excerpt = re.search(r'<div class="elementor-post__excerpt">(.*?)</div>', article, re.S)
        if title:
            result.append((norm(title.group(2)), norm(excerpt.group(1)) if excerpt else "", html.unescape(title.group(1))))
    return result


def contact_sections(page):
    start = page.find("Επικοινωνία</h2>")
    if start < 0:
        raise ValueError("missing contact section")
    part = page[start:]
    end = part.find("Ιερά Μητρόπολις</h")
    part = part[:end if end >= 0 else 30000]
    found = []
    for section in re.split(r"<h[23]\b[^>]*>", part)[1:]:
        if "</h" not in section:
            continue
        name, rest = section.split("</h", 1)
        name = norm(name)
        if name in ("Διεύθυνση", "Περιοχή", "Τηλέφωνο", "Tηλέφωνο", "Ε-mail", "E-mail", "Website", "Ιστοσελίδα"):
            # Match the original extraction, which included the closing h3 tag's 3>.
            text = norm(rest)[:500]
            if text.startswith("3>") or text.startswith("2>"):
                text = text[2:].strip()
            found.append([name, text])
    return found


def check_live():
    build()
    urls = list(dict.fromkeys([OVERVIEW] + CATEGORIES + [s["url"] for s in SOURCE_RECORDS] + [CLERGY_CHAPELS, CLERGY_SIX]))
    pages = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(fetch, u): u for u in urls}
        for future in as_completed(futures):
            pages[futures[future]] = future.result()
    overview = norm(pages[OVERVIEW])
    for marker in ("εννέα (9) ενοριακούς ναούς", "δέκα (10) ενοριακούς ναούς", "δεκατέσσερις (14) ενοριακούς ναούς", "έντεκα (11) ενοριακούς ναούς", "Τρία (3) Ι. Προσκυνήματα", "Τέσσερα (4) Μητροπολιτικά Παρεκκλήσια", "Δώδεκα (12) Ιερές Μονές"):
        if marker not in overview:
            raise ValueError("overview aggregate changed: " + marker)
    if overview.count("εννέα (9) ενοριακούς ναούς") != 2 or overview.count("δέκα (10) ενοριακούς ναούς") != 2:
        raise ValueError("overview regional counts changed")
    for url, expected_count in zip(CATEGORIES, EXPECTED_CATEGORY_COUNTS):
        expected = [(norm(s["title"]), norm(s["excerpt"]), s["url"]) for s in SOURCE_RECORDS if s["category"] == url]
        actual = cards(pages[url])
        if len(actual) != expected_count or Counter(actual) != Counter(expected):
            raise ValueError("category rows, excerpts or count changed: " + url)
    for source in SOURCE_RECORDS:
        page = pages[source["url"]]
        title = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S | re.I)
        if not title or norm(title.group(1)) != norm(source["title"]):
            raise ValueError("detail identity changed: " + source["url"])
        actual = contact_sections(page)
        expected = [[norm(k), norm(v)] for k, v in source["sections"]]
        if actual != expected:
            raise ValueError("contact sections changed: " + source["url"] + "\nexpected " + repr(expected) + "\nactual " + repr(actual))
    for (_, email), (url, body) in CLERGY_EXTRA.items():
        page = re.sub(r'<a[^>]*href="mailto:([^" ]+)[^"]*"[^>]*>', r' \1 ', pages[url])
        text = norm(page)
        if norm(body + " Επικοινωνία " + email) not in text:
            raise ValueError("clergy body or contact changed: " + email)
    print("Live source checks passed: %d categories, %d body pages, overview and 2 clergy pages" % (len(CATEGORIES), len(SOURCE_RECORDS)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--check-live", action="store_true")
    args = parser.parse_args()
    rows = build()[PARENT]["rows"]
    if args.check_live:
        check_live()
    print("Mesogaia: %d bodies; %s" % (len(rows), json.dumps(coverage(rows), sort_keys=True)))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("ERROR:", exc, file=sys.stderr)
        sys.exit(1)
