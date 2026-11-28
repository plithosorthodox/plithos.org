"""Official current parish and monastic entries for the Metropolis of Mani.

The regional tables distinguish church and locality and publish clergy-linked
telephone numbers in that institutional context. The 2019 Church of Greece
regulation records 114 parishes, matching the six current tables in total.
"""
import argparse
from html.parser import HTMLParser
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

PARENT = "gr-mani"
CHECKED = "2026-11-27"
CANDIDATE_LEDGER = Path(__file__).resolve().parent / "directory_candidates" / "mani_country.json"
REGIONAL_ROWS = json.loads(r'''[
  {
    "place": "Δημαρίστικα",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-anatolikis-manis",
    "id": "gr-mani-001",
    "seat": "Dimaristika",
    "name": "Church of Dormition of the Theotokos at Dimaristika"
  },
  {
    "place": "Δρυμός",
    "church": "Μεταμόρφωση Σωτήρος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-anatolikis-manis",
    "id": "gr-mani-002",
    "seat": "Drymos",
    "name": "Church of Transfiguration of the Saviour at Drymos"
  },
  {
    "place": "Κοκκάλας",
    "church": "Άγιος Γεώργιος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-anatolikis-manis",
    "id": "gr-mani-003",
    "seat": "Kokkalas",
    "name": "Church of Saint George at Kokkalas"
  },
  {
    "place": "Κότρωνας",
    "church": "Άγιος Χαράλαμπος",
    "phones": [
      "6971728878"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-anatolikis-manis",
    "id": "gr-mani-004",
    "seat": "Kotronas",
    "name": "Church of Saint Charalambos at Kotronas"
  },
  {
    "place": "Λάγεια",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [
      "2733052101"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-anatolikis-manis",
    "id": "gr-mani-005",
    "seat": "Lageia",
    "name": "Church of Dormition of the Theotokos at Lageia"
  },
  {
    "place": "Νύφι",
    "church": "Άγιος Δημήτριος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-anatolikis-manis",
    "id": "gr-mani-006",
    "seat": "Nyfi",
    "name": "Church of Saint Demetrius at Nyfi"
  },
  {
    "place": "Φλωμοχώρι",
    "church": "Αγία Τριάδα",
    "phones": [
      "6948360874"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-anatolikis-manis",
    "id": "gr-mani-007",
    "seat": "Flomochori",
    "name": "Church of Holy Trinity at Flomochori"
  },
  {
    "place": "Χειμάρας",
    "church": "Άγιος Νικόλαος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-anatolikis-manis",
    "id": "gr-mani-008",
    "seat": "Cheimaras",
    "name": "Church of Saint Nicholas at Cheimaras"
  },
  {
    "place": "Αβία",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [
      "2721058684",
      "6946077712"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-avias",
    "id": "gr-mani-009",
    "seat": "Avia",
    "name": "Church of Dormition of the Theotokos at Avia"
  },
  {
    "place": "Αλτομυρά",
    "church": "Άγιος Αθανάσιος",
    "phones": [
      "6976886529"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-avias",
    "id": "gr-mani-010",
    "seat": "Altomyra",
    "name": "Church of Saint Athanasius at Altomyra"
  },
  {
    "place": "Βέργα",
    "church": "Ευαγγελισμός Θεοτόκου",
    "phones": [
      "6947020240"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-avias",
    "id": "gr-mani-011",
    "seat": "Verga",
    "name": "Church of Annunciation of the Theotokos at Verga"
  },
  {
    "place": "Βόρειο κέντρο",
    "church": "Άγιος Νικόλαος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-avias",
    "id": "gr-mani-012",
    "seat": "Voreio kentro",
    "name": "Church of Saint Nicholas at Voreio kentro"
  },
  {
    "place": "Άνω Δολοί",
    "church": "Προφήτης Ηλίας",
    "phones": [
      "6972795100"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-avias",
    "id": "gr-mani-013",
    "seat": "Ano Doloi",
    "name": "Church of Prophet Elijah at Ano Doloi"
  },
  {
    "place": "Κάτω Δολοί",
    "church": "Άγιος Βασίλειος",
    "phones": [
      "6973375778"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-avias",
    "id": "gr-mani-014",
    "seat": "Kato Doloi",
    "name": "Church of Saint Basil at Kato Doloi"
  },
  {
    "place": "Καλιανέϊκα",
    "church": "Ζωοδόχος Πηγή",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-avias",
    "id": "gr-mani-015",
    "seat": "Kalianeika",
    "name": "Church of Life-Giving Spring at Kalianeika"
  },
  {
    "place": "Κάμπος",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [
      "6978828008"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-avias",
    "id": "gr-mani-016",
    "seat": "Kampos",
    "name": "Church of Dormition of the Theotokos at Kampos"
  },
  {
    "place": "Μάλτας",
    "church": "Υπαπαντή Σωτήρος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-avias",
    "id": "gr-mani-017",
    "seat": "Maltas",
    "name": "Church of Meeting of the Saviour at Maltas"
  },
  {
    "place": "Μ. Μαντίνεια",
    "church": "Προφήτης Ηλίας",
    "phones": [
      "6983866110"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-avias",
    "id": "gr-mani-018",
    "seat": "M. Mantineia",
    "name": "Church of Prophet Elijah at M. Mantineia"
  },
  {
    "place": "Οροβά",
    "church": "Άγιος Βασίλειος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-avias",
    "id": "gr-mani-019",
    "seat": "Orova",
    "name": "Church of Saint Basil at Orova"
  },
  {
    "place": "Πηγάδια",
    "church": "Ταξιάρχες",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-avias",
    "id": "gr-mani-020",
    "seat": "Pigadia",
    "name": "Church of Holy Archangels at Pigadia"
  },
  {
    "place": "Σταυροπηγίο",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [
      "2721098343"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-avias",
    "id": "gr-mani-021",
    "seat": "Stayropigio",
    "name": "Church of Dormition of the Theotokos at Stayropigio"
  },
  {
    "place": "Σωτηριάνικα",
    "church": "Ζωοδόχος Πηγή",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-avias",
    "id": "gr-mani-022",
    "seat": "Sotirianika",
    "name": "Church of Life-Giving Spring at Sotirianika"
  },
  {
    "place": "Χώρας Κέντρου",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [
      "6970771218"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-avias",
    "id": "gr-mani-023",
    "seat": "Choras Kentroy",
    "name": "Church of Dormition of the Theotokos at Choras Kentroy"
  },
  {
    "place": "Γύθειο",
    "church": "Άγιος Γεώργιος (Μητροπολιτικός)",
    "phones": [
      "6908682602"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-024",
    "seat": "Gytheio",
    "name": "Metropolitan Church of Saint George at Gytheio"
  },
  {
    "place": "Γύθειο",
    "church": "Άγιος Νικόλαος",
    "phones": [
      "6978043842"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-025",
    "seat": "Gytheio",
    "name": "Church of Saint Nicholas at Gytheio"
  },
  {
    "place": "Γύθειο",
    "church": "Αγία Τριάδα",
    "phones": [
      "6944299876"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-026",
    "seat": "Gytheio",
    "name": "Church of Holy Trinity at Gytheio"
  },
  {
    "place": "Άγιος Βασίλειος",
    "church": "Άγιος Βασίλειος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-027",
    "seat": "Agios Vasileios",
    "name": "Church of Saint Basil at Agios Vasileios"
  },
  {
    "place": "Αιγιές",
    "church": "Μεταμόρφωση του Σωτήρος",
    "phones": [
      "2733091412"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-028",
    "seat": "Aigies",
    "name": "Church of Transfiguration of the Saviour at Aigies"
  },
  {
    "place": "Άρνα",
    "church": "Άγιος Αθανάσιος",
    "phones": [
      "2731076308"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-029",
    "seat": "Arna",
    "name": "Church of Saint Athanasius at Arna"
  },
  {
    "place": "Δροσοπηγή",
    "church": "Άγιος Νικόλαος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-030",
    "seat": "Drosopigi",
    "name": "Church of Saint Nicholas at Drosopigi"
  },
  {
    "place": "Καλύβια",
    "church": "Άγιος Στυλιανός",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-031",
    "seat": "Kalyvia",
    "name": "Church of Saint Stylianos at Kalyvia"
  },
  {
    "place": "Καρβελάς",
    "church": "Κοίμηση της Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-032",
    "seat": "Karvelas",
    "name": "Church of Dormition of the Theotokos at Karvelas"
  },
  {
    "place": "Κονάκια",
    "church": "Κοίμηση της Θεοτόκου",
    "phones": [
      "6974132035"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-033",
    "seat": "Konakia",
    "name": "Church of Dormition of the Theotokos at Konakia"
  },
  {
    "place": "Κρήνη",
    "church": "Αγία Τριάδα",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-034",
    "seat": "Krini",
    "name": "Church of Holy Trinity at Krini"
  },
  {
    "place": "Καρυούπολη",
    "church": "Εισόδια της Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-035",
    "seat": "Karyoypoli",
    "name": "Church of Entrance of the Theotokos at Karyoypoli"
  },
  {
    "place": "Λυγερέας",
    "church": "Ζωοδόχος Πηγή",
    "phones": [
      "6978145676"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-036",
    "seat": "Lygereas",
    "name": "Church of Life-Giving Spring at Lygereas"
  },
  {
    "place": "Μαραθέα",
    "church": "Γενέσιο της Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-037",
    "seat": "Marathea",
    "name": "Church of Nativity of the Theotokos at Marathea"
  },
  {
    "place": "Μαυροβούνι",
    "church": "Τρείς Ιεράρχαι",
    "phones": [
      "6974580080"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-038",
    "seat": "Mayrovoyni",
    "name": "Church of Three Hierarchs at Mayrovoyni"
  },
  {
    "place": "Μυρσίνη",
    "church": "Ζωοδόχος Πηγή",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-039",
    "seat": "Myrsini",
    "name": "Church of Life-Giving Spring at Myrsini"
  },
  {
    "place": "Νεοχώρι",
    "church": "Άγιος Νικόλαος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-040",
    "seat": "Neochori",
    "name": "Church of Saint Nicholas at Neochori"
  },
  {
    "place": "Παρασυρός",
    "church": "Κοίμηση της Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-041",
    "seat": "Parasyros",
    "name": "Church of Dormition of the Theotokos at Parasyros"
  },
  {
    "place": "Πλάτανος",
    "church": "Άγιος Γεώργιος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-042",
    "seat": "Platanos",
    "name": "Church of Saint George at Platanos"
  },
  {
    "place": "Σιδηρόκαστρο",
    "church": "Αγία Κυριακή",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-043",
    "seat": "Sidirokastro",
    "name": "Church of Saint Kyriaki at Sidirokastro"
  },
  {
    "place": "Σκαμνάκι",
    "church": "Κοίμηση της Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-044",
    "seat": "Skamnaki",
    "name": "Church of Dormition of the Theotokos at Skamnaki"
  },
  {
    "place": "Σκουτάρι",
    "church": "Κοίμηση της Θεοτόκου",
    "phones": [
      "6977084170",
      "6977084221"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-045",
    "seat": "Skoytari",
    "name": "Church of Dormition of the Theotokos at Skoytari"
  },
  {
    "place": "Σκυφιάνικα",
    "church": "Γενέσιο της Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-gytheiou",
    "id": "gr-mani-046",
    "seat": "Skyfianika",
    "name": "Church of Nativity of the Theotokos at Skyfianika"
  },
  {
    "place": "Άγιος Νικόλαος",
    "church": "Ανάληψη του Σωτήρος",
    "phones": [
      "6973524053"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-047",
    "seat": "Agios Nikolaos",
    "name": "Church of Ascension of the Saviour at Agios Nikolaos"
  },
  {
    "place": "Άγιος Νίκων",
    "church": "Μεταμόρφωση Σωτήρος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-048",
    "seat": "Agios Nikon",
    "name": "Church of Transfiguration of the Saviour at Agios Nikon"
  },
  {
    "place": "Αγία Σοφία",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-049",
    "seat": "Agia Sofia",
    "name": "Church of Dormition of the Theotokos at Agia Sofia"
  },
  {
    "place": "Ελαιοχώρι",
    "church": "Ζωοδόχο Πηγή",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-050",
    "seat": "Elaiochori",
    "name": "Church of Life-Giving Spring at Elaiochori"
  },
  {
    "place": "Εξωχώρι",
    "church": "Υπαπαντή Σωτήρος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-051",
    "seat": "Exochori",
    "name": "Church of Meeting of the Saviour at Exochori"
  },
  {
    "place": "Καλύβες",
    "church": "Ζωοδόχο Πηγή",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-052",
    "seat": "Kalyves",
    "name": "Church of Life-Giving Spring at Kalyves"
  },
  {
    "place": "Καρδαμύλη",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [
      "2721073836"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-053",
    "seat": "Kardamyli",
    "name": "Church of Dormition of the Theotokos at Kardamyli"
  },
  {
    "place": "Καρυοβούνι",
    "church": "Προφήτης Ηλίας",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-054",
    "seat": "Karyovoyni",
    "name": "Church of Prophet Elijah at Karyovoyni"
  },
  {
    "place": "Καστανέα",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-055",
    "seat": "Kastanea",
    "name": "Church of Dormition of the Theotokos at Kastanea"
  },
  {
    "place": "Κάτω Χώρα",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-056",
    "seat": "Kato Chora",
    "name": "Church of Dormition of the Theotokos at Kato Chora"
  },
  {
    "place": "Κοτρώνι",
    "church": "Ζωοδόχο Πηγή",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-057",
    "seat": "Kotroni",
    "name": "Church of Life-Giving Spring at Kotroni"
  },
  {
    "place": "Κουτηφάρι",
    "church": "Άγιος Γεώργιος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-058",
    "seat": "Koytifari",
    "name": "Church of Saint George at Koytifari"
  },
  {
    "place": "Λαγκάδα",
    "church": "Εισόδια Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-059",
    "seat": "Lagkada",
    "name": "Church of Entrance of the Theotokos at Lagkada"
  },
  {
    "place": "Λοσνά",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-060",
    "seat": "Losna",
    "name": "Church of Dormition of the Theotokos at Losna"
  },
  {
    "place": "Νομιτσί",
    "church": "Άγιος Γεώργιος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-061",
    "seat": "Nomitsi",
    "name": "Church of Saint George at Nomitsi"
  },
  {
    "place": "Νεοχώρι",
    "church": "Ευαγγελισμός Θεοτόκου",
    "phones": [
      "2721095376"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-062",
    "seat": "Neochori",
    "name": "Church of Annunciation of the Theotokos at Neochori"
  },
  {
    "place": "Νίκοβο",
    "church": "Ταξιάρχαι",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-063",
    "seat": "Nikovo",
    "name": "Church of Holy Archangels at Nikovo"
  },
  {
    "place": "Ξανθιάνικα",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [
      "2721098490",
      "6972955773"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-064",
    "seat": "Xanthianika",
    "name": "Church of Dormition of the Theotokos at Xanthianika"
  },
  {
    "place": "Πλάτσα",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-065",
    "seat": "Platsa",
    "name": "Church of Dormition of the Theotokos at Platsa"
  },
  {
    "place": "Προάστειο",
    "church": "Εισόδια Θεοτόκου",
    "phones": [
      "2721073646"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-066",
    "seat": "Proasteio",
    "name": "Church of Entrance of the Theotokos at Proasteio"
  },
  {
    "place": "Προσήλιο",
    "church": "Άγιος Γεώργιος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-067",
    "seat": "Prosilio",
    "name": "Church of Saint George at Prosilio"
  },
  {
    "place": "Πύργος",
    "church": "Άγιος Γεώργιος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-068",
    "seat": "Pyrgos",
    "name": "Church of Saint George at Pyrgos"
  },
  {
    "place": "Άνω Ρίγκλια",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-069",
    "seat": "Ano Rigklia",
    "name": "Church of Dormition of the Theotokos at Ano Rigklia"
  },
  {
    "place": "Κάτω Ρίγκλια",
    "church": "Μεταμόρφωση Σωτήρος",
    "phones": [
      "6984387105"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-070",
    "seat": "Kato Rigklia",
    "name": "Church of Transfiguration of the Saviour at Kato Rigklia"
  },
  {
    "place": "Σαϊδώνα",
    "church": "Γεν. Χριστού",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-071",
    "seat": "Saidona",
    "name": "Church of Nativity of Christ at Saidona"
  },
  {
    "place": "Σβίνα",
    "church": "Αγία Αναστασία",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-072",
    "seat": "Svina",
    "name": "Church of Saint Anastasia at Svina"
  },
  {
    "place": "Στούπα",
    "church": "Αγία Τριάδα",
    "phones": [
      "6985076307"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-073",
    "seat": "Stoypa",
    "name": "Church of Holy Trinity at Stoypa"
  },
  {
    "place": "Τραχήλα",
    "church": "Αγία Τριάδα",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-074",
    "seat": "Trachila",
    "name": "Church of Holy Trinity at Trachila"
  },
  {
    "place": "Άνω Τσέρια",
    "church": "Ευαγγελισμός Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-075",
    "seat": "Ano Tseria",
    "name": "Church of Annunciation of the Theotokos at Ano Tseria"
  },
  {
    "place": "Κάτω Τσέρια",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-076",
    "seat": "Kato Tseria",
    "name": "Church of Dormition of the Theotokos at Kato Tseria"
  },
  {
    "place": "Φαγκριάνικα",
    "church": "Μεταμόρφωση Σωτήρος",
    "phones": [
      "2721074658",
      "6974318913"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-077",
    "seat": "Fagkrianika",
    "name": "Church of Transfiguration of the Saviour at Fagkrianika"
  },
  {
    "place": "Χώρα Εξωχώριου",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-lefktrou",
    "id": "gr-mani-078",
    "seat": "Chora Exochorioy",
    "name": "Church of Dormition of the Theotokos at Chora Exochorioy"
  },
  {
    "place": "Άλικα",
    "church": "Γενέσιο της Θεοτόκου",
    "phones": [
      "2733059471"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-079",
    "seat": "Alika",
    "name": "Church of Nativity of the Theotokos at Alika"
  },
  {
    "place": "Αρεόπολη",
    "church": "Ταξιάρχαι",
    "phones": [
      "6932296683"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-080",
    "seat": "Areopoli",
    "name": "Church of Holy Archangels at Areopoli"
  },
  {
    "place": "Βάθεια",
    "church": "Άγιος Σπυρίδων",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-081",
    "seat": "Vatheia",
    "name": "Church of Saint Spyridon at Vatheia"
  },
  {
    "place": "Βαχός",
    "church": "Γενέσιο Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-082",
    "seat": "Vachos",
    "name": "Church of Nativity of the Theotokos at Vachos"
  },
  {
    "place": "Βρύκι",
    "church": "Αγία Τριάδα",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-083",
    "seat": "Vryki",
    "name": "Church of Holy Trinity at Vryki"
  },
  {
    "place": "Γέρμας",
    "church": "Άγιος Νικόλαος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-084",
    "seat": "Germas",
    "name": "Church of Saint Nicholas at Germas"
  },
  {
    "place": "Γερολιμένας",
    "church": "Άγιος Νικόλαος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-085",
    "seat": "Gerolimenas",
    "name": "Church of Saint Nicholas at Gerolimenas"
  },
  {
    "place": "Δρύαλος",
    "church": "Ταξιάρχαι",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-086",
    "seat": "Dryalos",
    "name": "Church of Holy Archangels at Dryalos"
  },
  {
    "place": "Καρέας",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-087",
    "seat": "Kareas",
    "name": "Church of Dormition of the Theotokos at Kareas"
  },
  {
    "place": "Κελεφάς",
    "church": "Άγιος Βασίλειος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-088",
    "seat": "Kelefas",
    "name": "Church of Saint Basil at Kelefas"
  },
  {
    "place": "Κοίτα",
    "church": "Άγιοι Απόστολοι",
    "phones": [
      "2733052014"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-089",
    "seat": "Koita",
    "name": "Church of Holy Apostles at Koita"
  },
  {
    "place": "Κούνος",
    "church": "Άγιος Νικόλαος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-090",
    "seat": "Koynos",
    "name": "Church of Saint Nicholas at Koynos"
  },
  {
    "place": "Κουσκούνι",
    "church": "Μεταμόρφωση Σωτήρος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-091",
    "seat": "Koyskoyni",
    "name": "Church of Transfiguration of the Saviour at Koyskoyni"
  },
  {
    "place": "Κρυονέρι",
    "church": "Προφήτης Ηλίας",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-092",
    "seat": "Kryoneri",
    "name": "Church of Prophet Elijah at Kryoneri"
  },
  {
    "place": "Μέζαπος",
    "church": "Ανάληψη",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-093",
    "seat": "Mezapos",
    "name": "Church of Ascension at Mezapos"
  },
  {
    "place": "Μίνα",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [
      "2733052490"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-094",
    "seat": "Mina",
    "name": "Church of Dormition of the Theotokos at Mina"
  },
  {
    "place": "Μπουλαριοί",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-095",
    "seat": "Mpoylarioi",
    "name": "Church of Dormition of the Theotokos at Mpoylarioi"
  },
  {
    "place": "Ν. Οίτυλο",
    "church": "Άγιος Ιωάννης",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-096",
    "seat": "N. Oitylo",
    "name": "Church of Saint John at N. Oitylo"
  },
  {
    "place": "Νικάνδρι",
    "church": "Άγιος Γεώργιος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-097",
    "seat": "Nikandri",
    "name": "Church of Saint George at Nikandri"
  },
  {
    "place": "Οίτυλο",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [
      "6938101500"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-098",
    "seat": "Oitylo",
    "name": "Church of Dormition of the Theotokos at Oitylo"
  },
  {
    "place": "Πύργος",
    "church": "Άγιος Δημήτριος",
    "phones": [
      "2733052355"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-099",
    "seat": "Pyrgos",
    "name": "Church of Saint Demetrius at Pyrgos"
  },
  {
    "place": "Σταυρί",
    "church": "Άγιος Νικόλαος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-100",
    "seat": "Stayri",
    "name": "Church of Saint Nicholas at Stayri"
  },
  {
    "place": "Τσικαλιά",
    "church": "Αγία Κυριακή",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-101",
    "seat": "Tsikalia",
    "name": "Church of Saint Kyriaki at Tsikalia"
  },
  {
    "place": "Χαριά",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-102",
    "seat": "Charia",
    "name": "Church of Dormition of the Theotokos at Charia"
  },
  {
    "place": "Χαρούδα",
    "church": "Ταξιάρχαι",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-103",
    "seat": "Charoyda",
    "name": "Church of Holy Archangels at Charoyda"
  },
  {
    "place": "Χοτάσια",
    "church": "Προφήτης Ηλίας",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-oitylou",
    "id": "gr-mani-104",
    "seat": "Chotasia",
    "name": "Church of Prophet Elijah at Chotasia"
  },
  {
    "place": "Άγιος Νικόλαος",
    "church": "Άγιος Νικόλαος",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-smynous",
    "id": "gr-mani-105",
    "seat": "Agios Nikolaos",
    "name": "Church of Saint Nicholas at Agios Nikolaos"
  },
  {
    "place": "Αρχοντικό",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-smynous",
    "id": "gr-mani-106",
    "seat": "Archontiko",
    "name": "Church of Dormition of the Theotokos at Archontiko"
  },
  {
    "place": "Καστάνια",
    "church": "Μεταμόρφωση Σωτήρος",
    "phones": [
      "6976812128"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-smynous",
    "id": "gr-mani-107",
    "seat": "Kastania",
    "name": "Church of Transfiguration of the Saviour at Kastania"
  },
  {
    "place": "Κόκκινα Λουριά",
    "church": "Ευαγγελισμός Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-smynous",
    "id": "gr-mani-108",
    "seat": "Kokkina Loyria",
    "name": "Church of Annunciation of the Theotokos at Kokkina Loyria"
  },
  {
    "place": "Μέλισσα",
    "church": "Εισόδια Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-smynous",
    "id": "gr-mani-109",
    "seat": "Melissa",
    "name": "Church of Entrance of the Theotokos at Melissa"
  },
  {
    "place": "Μελιτίνη",
    "church": "Άγια Βαρβάρα",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-smynous",
    "id": "gr-mani-110",
    "seat": "Melitini",
    "name": "Church of Saint Barbara at Melitini"
  },
  {
    "place": "Παλαιόβρυση",
    "church": "Άγιος Νικόλαος",
    "phones": [
      "2733092012"
    ],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-smynous",
    "id": "gr-mani-111",
    "seat": "Palaiovrysi",
    "name": "Church of Saint Nicholas at Palaiovrysi"
  },
  {
    "place": "Πετρίνα",
    "church": "Άγιοι Απόστολοι",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-smynous",
    "id": "gr-mani-112",
    "seat": "Petrina",
    "name": "Church of Holy Apostles at Petrina"
  },
  {
    "place": "Προσήλιο",
    "church": "Κοίμηση Θεοτόκου",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-smynous",
    "id": "gr-mani-113",
    "seat": "Prosilio",
    "name": "Church of Dormition of the Theotokos at Prosilio"
  },
  {
    "place": "Σελεγούδι",
    "church": "Άγιοι Θεόδωροι",
    "phones": [],
    "source": "https://www.im-manis.gr/index.php/el/iera-mitropoli/ieroi-naoi/perifereia-smynous",
    "id": "gr-mani-114",
    "seat": "Selegoydi",
    "name": "Church of Saints Theodore at Selegoydi"
  }
]
''')
BASE = "https://www.im-manis.gr/index.php/el/iera-mitropoli/"
GIATRISSA = BASE + "androai-ierai-monai/iera-moni-panagias-giatrissas-manis"
INFO = GIATRISSA + "?catid=514:iera-moni-panagias-tis-giatrissas&id=14701:plirofories-ieras-monis&view=article"
METOCHION = BASE + "androai-ierai-monai/iera-moni-panagias-platyteras-kai-ag-dimosthenous-metoxion"
GEORGE = BASE + "androai-ierai-monai/imag"
ALL_SAINTS = BASE + "gynaikeiai-ierai-monai/iera-moni-agion-panton-gytheiou"
ANDROUMPEVITSA = BASE + "gynaikeiai-ierai-monai/iera-moni-panagia-androumpevitsis"
FANEROMENI = "https://www.im-manis.gr/index.php/el/o-mitropolitis/arthra/i-iera-moni-faneromenis-dryalou-manis-tou-sev-mitropolitou-manis-k-xrysostomou-g"
FANEROMENI_INFO = METOCHION + "?catid=498&id=14116:iera-moni-panagia-faneromeni-dryalou&view=article"

# The metropolis's 2019 programme and the Church of Greece's 2016 regulation
# identify Neo Oitylo and Mikri Mantineia, respectively.
SEAT_NAMES = {
    "Charoyda": "Charouda", "Chora Exochorioy": "Chora Exochoriou",
    "Choras Kentroy": "Choras Kentrou", "Fagkrianika": "Fagkrianika",
    "Karyovoyni": "Karyovouni", "Karyoypoli": "Karyoupoli",
    "Kokkina Loyria": "Kokkina Louria", "Koynos": "Kounos",
    "Koyskoyni": "Kouskouni", "Koytifari": "Koutifari",
    "Mayrovoyni": "Mavrovouni", "Mpoylarioi": "Boularii",
    "N. Oitylo": "Neo Oitylo", "M. Mantineia": "Mikri Mantineia",
    "Selegoydi": "Selegoudi",
    "Skoytari": "Skoutari", "Stayri": "Stavri",
    "Stayropigio": "Stavropigio", "Stoypa": "Stoupa",
    "Voreio kentro": "Voreio Kentro",
}

def build_rows():
    rows = []
    for data in REGIONAL_ROWS:
        url = data["source"]
        seat = SEAT_NAMES.get(data["seat"], data["seat"])
        name = data["name"]
        if seat != data["seat"]:
            name = name[:-len(data["seat"])] + seat
        name = name.replace("Saints Theodore", "Holy Theodores")
        row = {
            "id": data["id"], "parent": PARENT, "kind": "parish",
            "rank": "Metropolitan Church" if "Μητροπολιτικός" in data["church"] else "Parish Church",
            "name": name, "local": data["church"] + " - " + data["place"],
            "seat": seat, "country": "GR",
            "sources": [url], "cite": [url], "checked": CHECKED,
        }
        if data["seat"] == "M. Mantineia":
            url2 = "https://ecclesiagreece.gr/greek/press/ekklisia/2016_november.pdf"
            row["sources"].append(url2)
            row["cite"].append(url2)
        if data["seat"] == "N. Oitylo":
            url2 = "https://im-manis.gr/index.php/el/o-mitropolitis/programma-mitropolitou/programma-sev-mitropolitou-manis-k-xrysostomou-g-2019/programma-sev-mitropolitou-manis-k-xrysostomou-g-gia-ton-mina-aygousto-2019"
            row["sources"].append(url2)
            row["cite"].append(url2)
        if data["phones"]:
            row["phones"] = data["phones"]
            row["contact_sources"] = [url]
            row["contact_checked"] = CHECKED
        rows.append(row)
    extras = [
        ("gr-mani-115", PARENT, "monastery", "Monastery", "Monastery of Panagia Giatrissa", "Ιερά Μονή Παναγίας «Γιάτρισσας» Μάνης", "Kastania", GIATRISSA),
        ("gr-mani-116", "gr-mani-115", "parish", "Monastic Metochion", "Metochion of Panagia Platytera and Saint Demosthenes", "Ιερά Μονή Παναγίας Πλατυτέρας και Αγ. Δημοσθένους (Μετόχιον)", "Kalyvia", METOCHION),
        ("gr-mani-117", PARENT, "monastery", "Monastery", "Monastery of Saint George at Altomyra", "Ιερά Μονή Αγίου Γεωργίου Αλτομυρών", "Altomyra", GEORGE),
        ("gr-mani-118", "gr-mani-115", "parish", "Monastic Metochion", "All Saints Metochion at Gythio", "Ιερά Μονή Αγίων Πάντων Γυθείου", "Gythio", ALL_SAINTS),
        ("gr-mani-119", PARENT, "monastery", "Monastery", "Monastery of Panagia Androumpevitsa at Stavropigio", "Ιερά Μονή Παναγίας «Ανδρουμπεβίτσης» Σταυροπηγίου", "Stavropigio", ANDROUMPEVITSA),
        ("gr-mani-120", PARENT, "monastery", "Monastery", "Monastery of Panagia Faneromeni at Dryalos", "Ιερά Μονή Φανερωμένης Δρυάλου Μάνης", "Dryalos", FANEROMENI),
    ]
    for ident, parent, kind, rank, name, local, seat, url in extras:
        row = {"id": ident, "parent": parent, "kind": kind, "rank": rank,
               "name": name, "local": local, "seat": seat, "country": "GR",
               "sources": [url], "cite": [url], "checked": CHECKED}
        if ident == "gr-mani-115":
            row["sources"].append(INFO)
            row["cite"].append(INFO)
            row["address"] = ["23200 Καστάνια Λακωνίας"]
            row["phones"] = ["27330 94286", "27330 94086", "6976812128"]
            row["contact_sources"] = [INFO]
            row["contact_checked"] = CHECKED
        if ident in ("gr-mani-118", "gr-mani-119", "gr-mani-120"):
            if ident == "gr-mani-118":
                row["address"] = ["Ακούμαρος Γυθείου, Τ.Κ.: 23200"]
                row["phones"] = ["27330 22881"]
            elif ident == "gr-mani-119":
                row["address"] = ["Σταυροπήγιο Μεσσηνίας, Τ.Κ.: 24016"]
                row["phones"] = ["27210 71388"]
            else:
                row["address"] = ["Ε.Ο. Αρεόπολης - Γερολιμένα"]
                row["phones"] = ["27330 52062"]
                row["sources"].append(FANEROMENI_INFO)
                row["cite"].append(FANEROMENI_INFO)
                url = FANEROMENI_INFO
            row["contact_sources"] = [url]
            row["contact_checked"] = CHECKED
        rows.append(row)
    return rows

ROWS = build_rows()
ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}

def build():
    ids = set()
    for row in ROWS:
        assert row["id"] not in ids
        ids.add(row["id"])
        assert row["parent"] in (PARENT, "gr-mani-115")
        assert row["country"] == "GR" and row["name"] and row["local"]
        assert row["sources"] and len(row["sources"]) <= 3
        assert all(url.startswith("https://") for url in row["sources"])
        assert not re.search("[\\u2013\\u2014]", json.dumps(row, ensure_ascii=False))
        if row.get("phones"):
            assert row["contact_checked"] == CHECKED
            assert row["contact_sources"]
    assert len(ROWS) == 120 and len(REGIONAL_ROWS) == 114
    assert sum(bool(row.get("phones")) for row in ROWS) == 41
    assert sum(len(row.get("phones", [])) for row in ROWS) == 47
    ledger = json.loads(CANDIDATE_LEDGER.read_text(encoding="utf-8"))
    assert ledger["published_summary"]["total"] == len(ROWS)
    return {PARENT: {"v": 1, "parent": PARENT, "country": "GR", "rows": ROWS}}

class RegionalTable(HTMLParser):
    """Extract the three columns from the article's parish table."""
    def __init__(self):
        super().__init__()
        self.body = self.table = self.tr = self.td = False
        self.rows = []
        self.row = []
        self.cell = ""

    def handle_starttag(self, tag, attrs):
        if dict(attrs).get("itemprop") == "articleBody":
            self.body = True
        if self.body and tag == "table":
            self.table = True
        if self.table and tag == "tr":
            self.tr = True
            self.row = []
        if self.tr and tag == "td":
            self.td = True
            self.cell = ""

    def handle_data(self, data):
        if self.td:
            self.cell += data

    def handle_endtag(self, tag):
        if tag == "td" and self.td:
            self.row.append(" ".join(self.cell.split()))
            self.td = False
        if tag == "tr" and self.tr:
            self.rows.append(self.row)
            self.tr = False
        if tag == "table" and self.table:
            self.table = False


def fetch(url):
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 Plithos directory source audit",
                                "Accept": "text/html", "Accept-Encoding": "identity"})
    with urlopen(req, timeout=45) as response:
        if "html" not in response.headers.get("Content-Type", "").lower():
            raise ValueError("Non-HTML source: " + url)
        return response.read().decode("utf-8", "replace")


def check_live():
    regions = {}
    for row in REGIONAL_ROWS:
        regions.setdefault(row["source"], []).append(row)
    expected_counts = sorted([23, 26, 32, 15, 8, 10])
    if len(regions) != 6 or sorted(map(len, regions.values())) != expected_counts:
        raise ValueError("Mani regional source counts drifted")
    for url, expected in regions.items():
        parser = RegionalTable()
        parser.feed(fetch(url))
        actual = parser.rows
        if not actual or actual[0][:2] != ["ΕΝΟΡΙΑ", "ΙΕΡΟΣ ΝΑΟΣ"]:
            raise ValueError("Missing table heading: " + url)
        actual = actual[1:]
        if len(actual) != len(expected):
            raise ValueError("Parish table count changed: " + url)
        for source, cells in zip(expected, actual):
            if len(cells) < 3 or cells[:2] != [source["place"], source["church"]]:
                raise ValueError("Parish identity changed: " + url)
            if re.findall(r"\b[26]\d{9}\b", cells[2]) != source["phones"]:
                raise ValueError("Parish phone changed: " + url)
    checks = {
        GIATRISSA: ["Ιερά Μονή Παναγίας", "Γιάτρισσας"],
        INFO: ["27330 94286", "27330 94086", "6976812128", "23200 Καστάνια"],
        METOCHION: ["Μετόχιον της Ιεράς Μονής Παναγίας Γιάτρισσας"],
        GEORGE: ["Ιερά Μονή Αγίου Γεωργίου", "2014"],
        ALL_SAINTS: ["παραμένει μετόχιον αυτής", "27330 22881"],
        ANDROUMPEVITSA: ["Ανδρουμπεβίτσης", "27210 71388"],
        FANEROMENI: ["Φανερωμένη", "Δρυάλου", "ἐπιτροπής"],
        FANEROMENI_INFO: ["27330 52062", "Ε.Ο. Αρεόπολης"],
    }
    for url, markers in checks.items():
        page = " ".join(re.sub(r"<[^>]+>", " ", fetch(url)).split())
        for marker in markers:
            if marker not in page:
                raise ValueError("Missing marker %r: %s" % (marker, url))
    return len(regions) + len(checks)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    parser.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    result = build()
    if args.check_live:
        print("Mani live checks passed for %d source pages" % check_live())
    if args.dump:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("Mani checks passed: 120 bodies, 41 phone bodies, 47 phone values, 0 email bodies, 0 body sites")

if __name__ == "__main__":
    main()
