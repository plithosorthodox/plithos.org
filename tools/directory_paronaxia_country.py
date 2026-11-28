#!/usr/bin/env python3
"""Current named bodies of the Metropolis of Paronaxia."""

import argparse
from collections import Counter
import html
import json
from pathlib import Path
import re
import sys
from urllib.request import Request, urlopen


PARENT = "gr-paronaxia"
CHECKED = "2026-11-28"
YEARBOOK = (
    "https://www.i-m-paronaxias.gr/paronaxia/images/stories/pdf/"
    "HMEROLOGIA/Hmerologio_2025.pdf"
)
NAXOS = (
    "https://i-m-paronaxias.gr/paronaxia/index.php/el/"
    "iera-mitropolis/dioikisi-nisou-naksou"
)
PAROS = (
    "https://i-m-paronaxias.gr/paronaxia/index.php/el/"
    "iera-mitropolis/dioikisi-nisou-parou"
)
ANTIPAROS = (
    "https://i-m-paronaxias.gr/paronaxia/index.php/el/"
    "iera-mitropolis/dioikisi-nisou-antiparou"
)
NAXOS_TEMPLES = (
    "https://i-m-paronaxias.gr/paronaxia/index.php/el/"
    "ieroi-naoi-kai-mones-nisou-naksou"
)
PAROS_TEMPLES = (
    "https://i-m-paronaxias.gr/paronaxia/index.php/el/"
    "ieroi-naoi-kai-mones-nisou-parou"
)
EKATONTAPYLIANI = (
    "https://i-m-paronaxias.gr/paronaxia/index.php/el/"
    "panagia-ekatontapyliani"
)
EKATONTAPYLIANI_SITE = "https://www.ekatontapyliani.gr/"
ARGOKOILIOTISSA = (
    "https://i-m-paronaxias.gr/paronaxia/index.php/el/"
    "panagia-argokoiliotissa"
)
LEDGER = (
    Path(__file__).resolve().parent /
    "directory_candidates" / "paronaxia_country.json"
)
FORBIDDEN = "\u2013\u2014\u2018\u2019\u201c\u201d"


PARISH_SOURCE = {
    "naxos": NAXOS,
    "paros": PAROS,
    "antiparos": ANTIPAROS,
}


PARISH_DATA = r"""
naxos-life-giving-spring|Ιερός Μητροπολιτικός Ναός Ζωοδόχου Πηγής Νάξου|Life-Giving Spring Metropolitan Cathedral, Naxos|Naxos|Life-Giving Spring|2285023074,2285022895,2285027557,2285042227|naxos|Metropolitan Cathedral
naxos-pantanassa|Ιερός Ενοριακός Ναός Παντάνασσας Νάξου|Pantanassa Parish Church, Naxos|Naxos|Pantanassa|2285025181,2285022851,2285024070,6981653941|naxos|Parish Church
naxos-nikodimos-nicholas-planas|Ιερός Ενοριακός Ναός Αγίων Νικοδήμου Αγιορείτου και Νικολάου Πλανά Νάξου|Venerable Nikodimos the Hagiorite and Saint Nicholas Planas Parish Church, Naxos|Naxos|Venerable Nikodimos the Hagiorite and Saint Nicholas Planas|2285026686,2285024793,2285027133,6985070042|naxos|Parish Church
angidia-saint-charalambos|Ιερός Ενοριακός Ναός Αγίου Χαραλάμπους Αγγιδίων|Saint Charalambos Parish Church, Angidia|Angidia|Saint Charalambos|2285051266|naxos|Parish Church
agios-thalleleos-saint-thalleleos|Ιερός Ενοριακός Ναός Αγίου Θαλλελαίου|Saint Thalleleos Parish Church, Agios Thalleleos|Agios Thalleleos|Saint Thalleleos|2285062325|naxos|Parish Church
galini-dormition|Ιερός Ενοριακός Ναός Κοιμήσεως Θεοτόκου Γαλήνης|Dormition of the Theotokos Parish Church, Galini|Galini|Dormition of the Theotokos|2285024373|naxos|Parish Church
eggares-dormition|Ιερός Ενοριακός Ναός Κοιμήσεως Θεοτόκου Εγγαρών|Dormition of the Theotokos Parish Church, Eggares|Eggares|Dormition of the Theotokos|2285062252|naxos|Parish Church
koronochori-transfiguration|Ιερός Ενοριακός Ναός Μεταμορφώσεως Σωτήρος Κορωνοχωρίου|Transfiguration of the Savior Parish Church, Koronochori|Koronochori|Transfiguration of the Savior|2285062325|naxos|Parish Church
melanes-holy-apostles|Ιερός Ενοριακός Ναός Αγίων Αποστόλων Μελάνων|Holy Apostles Parish Church, Melanes|Melanes|Holy Apostles|2285027516|naxos|Parish Church
potamia-saint-george|Ιερός Ενοριακός Ναός Αγίου Γεωργίου Ποταμιάς|Saint George Parish Church, Potamia|Potamia|Saint George|2285031344|naxos|Parish Church
agios-arsenios-saint-spyridon|Ιερός Ενοριακός Ναός Αγίου Σπυρίδωνος Αγίου Αρσενίου|Saint Spyridon Parish Church, Agios Arsenios|Agios Arsenios|Saint Spyridon|2285026375,6937948550|naxos|Parish Church
vivlos-dormition|Ιερός Ενοριακός Ναός Κοιμήσεως Θεοτόκου Βίβλου|Dormition of the Theotokos Parish Church, Vivlos|Vivlos|Dormition of the Theotokos|2285041441|naxos|Parish Church
galanado-holy-spirit|Ιερός Ενοριακός Ναός Αγίου Πνεύματος Γαλανάδου|Holy Spirit Parish Church, Galanado|Galanado|Holy Spirit|2285042892|naxos|Parish Church
glinado-transfiguration|Ιερός Ενοριακός Ναός Μεταμορφώσεως Σωτήρος Γλυνάδου|Transfiguration of the Savior Parish Church, Glinado|Glinado|Transfiguration of the Savior|2285031730|naxos|Parish Church
sangri-holy-archangels|Ιερός Ενοριακός Ναός Παμμεγίστων Ταξιαρχών Σαγκρίου|Holy Archangels Parish Church, Sangri|Sangri|Holy Archangels|6973695803|naxos|Parish Church
damarionas-transfiguration|Ιερός Ενοριακός Ναός Μεταμορφώσεως Σωτήρος Δαμαριώνα|Transfiguration of the Savior Parish Church, Damarionas|Damarionas|Transfiguration of the Savior|2285031820|naxos|Parish Church
kaloxylos-holy-trinity|Ιερός Ενοριακός Ναός Αγίας Τριάδος Καλοξύλου|Holy Trinity Parish Church, Kaloxylos|Kaloxylos|Holy Trinity|2285032170|naxos|Parish Church
kerameio-archangel-michael|Ιερός Ενοριακός Ναός Ταξιάρχου Μιχαήλ Κεραμείου|Archangel Michael Parish Church, Kerameio|Kerameio|Archangel Michael|2285032966|naxos|Parish Church
kynidaros-saint-george|Ιερός Ενοριακός Ναός Αγίου Γεωργίου Κυνιδάρου|Saint George Parish Church, Kynidaros|Kynidaros|Saint George|2285026061|naxos|Parish Church
moni-saint-photini|Ιερός Ενοριακός Ναός Αγίας Φωτεινής Μονής|Saint Photini Parish Church, Moni|Moni|Saint Photini|2285031929,2285031346|naxos|Parish Church
filoti-dormition|Ιερός Ενοριακός Ναός Κοιμήσεως Θεοτόκου Φιλοτίου|Dormition of the Theotokos Parish Church, Filoti|Filoti|Dormition of the Theotokos|2285031200,2285032170,2285031173|naxos|Parish Church
chalki-annunciation|Ιερός Ενοριακός Ναός Ευαγγελισμού Θεοτόκου Χαλκείου|Annunciation of the Theotokos Parish Church, Chalki|Chalki|Annunciation of the Theotokos|2285041691,2285025503|naxos|Parish Church
cheimarros-life-giving-spring|Ιερός Ενοριακός Ναός Ζωοδόχου Πηγής Χειμάρρου|Life-Giving Spring Parish Church, Cheimarros|Cheimarros|Life-Giving Spring|2285032966|naxos|Parish Church
apeiranthos-dormition|Ιερός Ενοριακός Ναός Κοιμήσεως Θεοτόκου Απειράνθου|Dormition of the Theotokos Parish Church, Apeiranthos|Apeiranthos|Dormition of the Theotokos|2285061336,2285068244|naxos|Parish Church
apollonas-forerunner|Ιερός Ενοριακός Ναός Τιμίου Προδρόμου Απόλλωνα|Holy Forerunner Parish Church, Apollonas|Apollonas|Holy Forerunner|2285067224|naxos|Parish Church
danakos-life-giving-spring|Ιερός Ενοριακός Ναός Ζωοδόχου Πηγής Δανακού|Life-Giving Spring Parish Church, Danakos|Danakos|Life-Giving Spring|2285061797|naxos|Parish Church
keramoti-saint-john-theologian|Ιερός Ενοριακός Ναός Αγίου Ιωάννου Θεολόγου Κεραμωτής|Saint John the Theologian Parish Church, Keramoti|Keramoti|Saint John the Theologian|2285061797|naxos|Parish Church
koronos-saint-marina|Ιερός Ενοριακός Ναός Αγίας Μαρίνης Κορώνου|Saint Marina Parish Church, Koronos|Koronos|Saint Marina|2285051886|naxos|Parish Church
komiaki-nativity-theotokos|Ιερός Ενοριακός Ναός Γενεσίου Θεοτόκου Κωμιακής|Nativity of the Theotokos Parish Church, Komiaki|Komiaki|Nativity of the Theotokos|2285051616,6906223638|naxos|Parish Church
mesi-saint-paraskevi|Ιερός Ενοριακός Ναός Αγίας Παρασκευής Μέσης|Saint Paraskevi Parish Church, Mesi|Mesi|Saint Paraskevi||naxos|Parish Church
skado-dormition|Ιερός Ενοριακός Ναός Κοιμήσεως Θεοτόκου Σκαδού|Dormition of the Theotokos Parish Church, Skado|Skado|Dormition of the Theotokos|2285026061,2285024674|naxos|Parish Church
paroikia-holy-archangels|Ιερός Ενοριακός Ναός Παμμεγίστων Ταξιαρχών Παροικίας|Holy Archangels Parish Church, Paroikia|Paroikia|Holy Archangels|2284024890,2284024282,2284092003|paros|Parish Church
paroikia-life-giving-spring|Ιερός Ενοριακός Ναός Ζωοδόχου Πηγής Παροικίας|Life-Giving Spring Parish Church, Paroikia|Paroikia|Life-Giving Spring|2284021203,2284024854,2284024521,2284042157,6977771474|paros|Parish Church
angeria-saint-george|Ιερός Ενοριακός Ναός Αγίου Γεωργίου Αγγεριάς|Saint George Parish Church, Angeria|Angeria|Saint George|2284091591|paros|Parish Church
kamares-holy-apostles|Ιερός Ενοριακός Ναός Αγίων Αποστόλων Καμαρών|Holy Apostles Parish Church, Kamares|Kamares|Holy Apostles|2284024754,6949730822,2284021202|paros|Parish Church
naousa-dormition|Ιερός Ενοριακός Ναός Κοιμήσεως Θεοτόκου Ναούσης|Dormition of the Theotokos Parish Church, Naousa|Naousa, Paros|Dormition of the Theotokos|2284053231,2284051503,6936565823|paros|Parish Church
naousa-pantanassa|Ιερός Ενοριακός Ναός Παντάνασσας Ναούσης|Pantanassa Parish Church, Naousa|Naousa, Paros|Pantanassa|2284053166,2284091027|paros|Parish Church
aspro-chorio-life-giving-spring|Ιερός Ενοριακός Ναός Ζωοδόχου Πηγής Άσπρου Χωριού|Life-Giving Spring Parish Church, Aspro Chorio|Aspro Chorio|Life-Giving Spring|2284091167|paros|Parish Church
dryos-saint-john-theologian|Ιερός Ενοριακός Ναός Αγίου Ιωάννου Θεολόγου Δρυού|Saint John the Theologian Parish Church, Dryos|Dryos|Saint John the Theologian|2284091757,6944828523|paros|Parish Church
kostos-saint-panteleimon|Ιερός Ενοριακός Ναός Αγίου Παντελεήμονος Κώστου|Saint Panteleimon Parish Church, Kostos|Kostos|Saint Panteleimon|2284029019,2284053163|paros|Parish Church
lefkes-holy-trinity|Ιερός Ενοριακός Ναός Αγίας Τριάδος Λευκών|Holy Trinity Parish Church, Lefkes|Lefkes|Holy Trinity|2284041045|paros|Parish Church
marmara-dormition|Ιερός Ενοριακός Ναός Κοιμήσεως Θεοτόκου Μαρμάρων|Dormition of the Theotokos Parish Church, Marmara|Marmara, Paros|Dormition of the Theotokos|2284041062|paros|Parish Church
marpissa-transfiguration|Ιερός Ενοριακός Ναός Μεταμορφώσεως Σωτήρος Μαρπήσσης|Transfiguration of the Savior Parish Church, Marpissa|Marpissa|Transfiguration of the Savior|2284042180|paros|Parish Church
prodromos-forerunner|Ιερός Ενοριακός Ναός Τιμίου Προδρόμου Προδρόμου|Holy Forerunner Parish Church, Prodromos|Prodromos, Paros|Holy Forerunner|2284042463|paros|Parish Church
antiparos-saint-nicholas|Ιερός Ενοριακός Ναός Αγίου Νικολάου Αντιπάρου|Saint Nicholas Parish Church, Antiparos|Antiparos|Saint Nicholas|2284061688,6981524356|antiparos|Parish Church
"""


def parish_from_line(line):
    (slug, local, name, seat, dedication, phones, source_key,
     rank) = line.split("|", 7)
    sources = [PARISH_SOURCE[source_key], YEARBOOK]
    row = {
        "id": "gr-paronaxia-" + slug,
        "parent": PARENT,
        "kind": "parish",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "GR",
        "dedication": dedication,
        "sources": sources,
        "cite": list(sources),
        "checked": CHECKED,
    }
    if phones:
        row["phones"] = phones.split(",")
        row["contact_sources"] = [YEARBOOK]
        if slug == "galini-dormition":
            row["contact_sources"] = [NAXOS]
        row["contact_checked"] = CHECKED
    return row


ROWS = [
    parish_from_line(line) for line in PARISH_DATA.strip().splitlines()
]


def monastic(row_id, local, name, seat, dedication, rank="Monastery",
             phones=None, founded=None, detail=None):
    sources = [YEARBOOK]
    if detail:
        sources.append(detail)
    row = {
        "id": row_id,
        "parent": PARENT,
        "kind": "monastery",
        "rank": rank,
        "name": name,
        "local": local,
        "seat": seat,
        "country": "GR",
        "dedication": dedication,
        "sources": sources,
        "cite": list(sources),
        "checked": CHECKED,
    }
    if phones:
        row["phones"] = list(phones)
        row["contact_sources"] = [YEARBOOK]
        row["contact_checked"] = CHECKED
    if founded:
        row["founded"] = founded
    return row


ROWS.extend([
    monastic(
        "gr-paronaxia-faneromeni-monastery",
        "Ιερά Μονή Κοιμήσεως Θεοτόκου Φανερωμένης Νάξου",
        "Dormition of the Theotokos Faneromeni Monastery, Naxos",
        "Faneromeni, Naxos", "Dormition of the Theotokos",
        phones=["2285063266"], founded="1585",
        detail=NAXOS_TEMPLES + "/2011-04-14-08-47-47"),
    monastic(
        "gr-paronaxia-longovarda-monastery",
        "Ιερά Μονή Ζωοδόχου Πηγής Λογγοβάρδας Πάρου",
        "Life-Giving Spring Longovarda Monastery, Paros",
        "Longovarda, Paros", "Life-Giving Spring",
        phones=["2284021202"], founded="17th century",
        detail=PAROS_TEMPLES + "/2011-04-14-11-01-04"),
    monastic(
        "gr-paronaxia-saint-george-lagkada-monastery",
        "Ιερά Μονή Αγίου Γεωργίου Πάρου",
        "Saint George Monastery, Lagkada, Paros", "Lagkada, Paros",
        "Saint George", phones=["6977771474"], founded="1664",
        detail=PAROS_TEMPLES + "/2011-04-14-10-53-52"),
    monastic(
        "gr-paronaxia-holy-cross-sangri-monastery",
        "Ιερά Μονή Τιμίου Σταυρού Σαγκρίου Νάξου",
        "Holy Cross Monastery, Sangri, Naxos", "Sangri",
        "Holy Cross", founded="11th century"),
    monastic(
        "gr-paronaxia-saint-john-chrysostom-monastery",
        "Ιερά Μονή Αγίου Ιωάννου Χρυσοστόμου Νάξου",
        "Saint John Chrysostom Monastery, Naxos", "Naxos",
        "Saint John Chrysostom", phones=["2285022401"], founded="1605"),
    monastic(
        "gr-paronaxia-christ-in-the-forest-monastery",
        "Ιερά Μονή Χριστού Δάσους και Αγίου Αρσενίου Πάρου",
        "Christ in the Forest and Saint Arsenios Monastery, Paros",
        "Christ in the Forest, Paros", "Transfiguration of Christ and Saint Arsenios",
        phones=["2284091300"], founded="17th century"),
    monastic(
        "gr-paronaxia-thapsana-hesychasterion",
        "Ιερό Ησυχαστήριο Παναγίας Μυρτιδιωτίσσης Θαψανών Πάρου",
        "Panagia Myrtidiotissa Thapsana Hesychasterion, Paros",
        "Thapsana, Paros", "Panagia Myrtidiotissa",
        rank="Hesychasterion", phones=["2284023534"], founded="1939",
        detail=PAROS_TEMPLES + "/2011-04-14-11-06-16"),
    monastic(
        "gr-paronaxia-saint-philotheos-metochion",
        "Ιερό Ησυχαστήριο Αγίου Φιλοθέου Πάρου, Μετόχιο Ιεράς Μονής Λογγοβάρδας",
        "Saint Philotheos Hesychasterion, Longovarda Monastery Metochion, Paros",
        "Paros", "Saint Philotheos", rank="Monastery Metochion",
        phones=["2284051800"]),
])


def shrine(row_id, local, name, seat, dedication, phones,
           detail, site=None, emails=None, address=None):
    sources = [YEARBOOK, detail]
    if site:
        sources.append(site)
    row = {
        "id": row_id,
        "parent": PARENT,
        "kind": "parish",
        "rank": "Shrine",
        "name": name,
        "local": local,
        "seat": seat,
        "country": "GR",
        "dedication": dedication,
        "phones": list(phones),
        "sources": sources,
        "cite": list(sources),
        "checked": CHECKED,
        "contact_sources": sources,
        "contact_checked": CHECKED,
    }
    if site:
        row["site"] = site
    if emails:
        row["emails"] = list(emails)
    if address:
        row["address"] = list(address)
    return row


ROWS.extend([
    shrine(
        "gr-paronaxia-ekatontapyliani-shrine",
        "Ιερό Προσκύνημα Παναγίας Εκατονταπυλιανής Πάρου",
        "Panagia Ekatontapyliani Shrine, Paroikia", "Paroikia",
        "Panagia Ekatontapyliani",
        ["2284021243", "2284024807", "2284023289", "2284024521", "2284042157"],
        EKATONTAPYLIANI, site=EKATONTAPYLIANI_SITE,
        emails=["ekatontapyliani@otenet.gr"],
        address=["Paroikia, Paros 84400, Greece"]),
    shrine(
        "gr-paronaxia-argokoiliotissa-shrine",
        "Ιερό Προσκύνημα Παναγίας Αργοκοιλιωτίσσης Νάξου",
        "Panagia Argokoiliotissa Shrine, Naxos", "Argokoili, Naxos",
        "Panagia Argokoiliotissa",
        ["2285025922", "2285022233", "6970995200", "2285051886"],
        ARGOKOILIOTISSA),
])


ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS}


def summary():
    ranks = Counter(row["rank"] for row in ROWS)
    return {
        PARENT: len(ROWS),
        "total": len(ROWS),
        "parish_churches": sum(
            row["rank"] in ("Metropolitan Cathedral", "Parish Church")
            for row in ROWS),
        "monastic_bodies": sum(row["kind"] == "monastery" for row in ROWS),
        "shrines": ranks["Shrine"],
        "phone_bodies": sum(bool(row.get("phones")) for row in ROWS),
        "phone_values": sum(len(row.get("phones", [])) for row in ROWS),
        "email_bodies": sum(bool(row.get("emails")) for row in ROWS),
        "body_owned_sites": sum(bool(row.get("site")) for row in ROWS),
        "address_bodies": sum(bool(row.get("address")) for row in ROWS),
        "rank_counts": dict(sorted(ranks.items())),
    }


def build():
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if (ledger.get("v") != 1 or ledger.get("parent") != PARENT or
            ledger.get("country") != "GR" or
            ledger.get("checked") != CHECKED or
            ledger.get("published_summary") != summary()):
        raise ValueError("candidate ledger header or summary drifted")
    if len(ROWS) != 55 or len({row["id"] for row in ROWS}) != 55:
        raise ValueError("Paronaxia row total or IDs drifted")
    expected_ranks = {
        "Hesychasterion": 1,
        "Metropolitan Cathedral": 1,
        "Monastery": 6,
        "Monastery Metochion": 1,
        "Parish Church": 44,
        "Shrine": 2,
    }
    if Counter(row["rank"] for row in ROWS) != expected_ranks:
        raise ValueError("Paronaxia rank totals drifted")
    public = json.loads(
        (Path(__file__).resolve().parent.parent / "data" / "directory.v1.json")
        .read_text(encoding="utf-8"))
    public_ids = {row.get("id") for row in public.get("rows", [])}
    if PARENT not in public_ids:
        raise ValueError("Paronaxia parent is absent from the public directory")
    for row in ROWS:
        row_id = row.get("id")
        if not row_id.startswith("gr-paronaxia-") or row_id in public_ids:
            raise ValueError("invalid or colliding row ID: %s" % row_id)
        for field in ("name", "local", "seat", "country", "rank", "kind"):
            if not row.get(field):
                raise ValueError("%s lacks %s" % (row_id, field))
        if row.get("country") != "GR" or row.get("parent") != PARENT:
            raise ValueError("%s is grouped incorrectly" % row_id)
        sources = row.get("sources") or []
        if (row.get("cite") != sources or not sources or len(sources) > 3 or
                not all(url.startswith("https://") for url in sources)):
            raise ValueError("%s has invalid provenance" % row_id)
        if not all(re.fullmatch(r"[0-9]{10}", value)
                   for value in row.get("phones", [])):
            raise ValueError("%s has an invalid telephone" % row_id)
        has_contact = bool(
            row.get("phones") or row.get("emails") or row.get("site"))
        if has_contact:
            if (not row.get("contact_sources") or
                    row.get("contact_checked") != CHECKED):
                raise ValueError("%s has an unbounded contact" % row_id)
        elif row.get("contact_sources") or row.get("contact_checked"):
            raise ValueError("%s has contact metadata without a contact" % row_id)
        if any(character in json.dumps(row, ensure_ascii=False)
               for character in FORBIDDEN):
            raise ValueError("%s carries forbidden punctuation" % row_id)
    candidates = ledger.get("candidates") or []
    candidate_ids = [row.get("candidate_id") for row in candidates]
    if len(candidate_ids) != len(set(candidate_ids)) or len(candidates) < 10:
        raise ValueError("Paronaxia candidate ledger is incomplete")
    return {
        PARENT: {"v": 1, "parent": PARENT, "country": "GR", "rows": ROWS}
    }


def fetch(url, expected_type):
    request = Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 Plithos directory source audit"},
    )
    with urlopen(request, timeout=60) as response:
        content_type = (response.headers.get("Content-Type") or "").lower()
        if expected_type not in content_type:
            raise ValueError("source returned the wrong type: " + url)
        body = response.read()
    if len(body) < 10000:
        raise ValueError("source response is unexpectedly short: " + url)
    return body


def plain(body):
    value = body.decode("utf-8", "replace")
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", value)).split())


def check_live():
    pages = {
        NAXOS: plain(fetch(NAXOS, "html")),
        PAROS: plain(fetch(PAROS, "html")),
        ANTIPAROS: plain(fetch(ANTIPAROS, "html")),
        NAXOS_TEMPLES: plain(fetch(NAXOS_TEMPLES, "html")),
        PAROS_TEMPLES: plain(fetch(PAROS_TEMPLES, "html")),
        EKATONTAPYLIANI: plain(fetch(EKATONTAPYLIANI, "html")),
        ARGOKOILIOTISSA: plain(fetch(ARGOKOILIOTISSA, "html")),
    }
    fetch(YEARBOOK, "pdf")
    markers = {
        NAXOS: ("ΝΗΣΟΣ ΝΑΞΟΣ", "Ζωοδόχος Πηγή", "Αγ. Θαλλέλαιος", "Σκαδό"),
        PAROS: ("ΝΗΣΟΣ ΠΑΡΟΣ", "Ταξιάρχαι", "Ζωοδόχος Πηγή", "Πρόδρομος"),
        ANTIPAROS: ("ΝΗΣΟΣ ΑΝΤΙΠΑΡΟΣ", "Αγ. Νικόλαος", "6981524356"),
        NAXOS_TEMPLES: ("Ιεροί Ναοί", "Μονές"),
        PAROS_TEMPLES: ("Ιεροί Ναοί", "Μονές"),
        EKATONTAPYLIANI: ("Εκατονταπυλιανή",),
        ARGOKOILIOTISSA: ("Αργοκοιλιώτισσα",),
    }
    for url, expected in markers.items():
        if not all(marker in pages[url] for marker in expected):
            raise ValueError("live authority page changed: " + url)
    return 8


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    parser.add_argument("--dump", action="store_true")
    args = parser.parse_args()
    try:
        data = build()
        if args.check_live:
            count = check_live()
            print("Paronaxia live checks passed across %d authority sources" % count)
        print(json.dumps(data if args.dump else summary(),
                         ensure_ascii=False, indent=2))
    except Exception as exc:
        print("Paronaxia check failed: %s" % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
