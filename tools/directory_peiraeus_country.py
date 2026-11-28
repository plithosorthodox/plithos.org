#!/usr/bin/env python3
"""Current named subordinate bodies of the Metropolis of Peiraeus."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import html
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote
from urllib.request import Request, urlopen

PARENT = "gr-peiraeus"
CHECKED = "2026-11-28"
MAIN_SOURCE = "https://imp.gr/ιεροί-ναοί/"
INSTITUTIONAL_SOURCE = "https://imp.gr/ιδρυματικοί-ιεροί-ναοί-παρεκκλήσια/"
MONASTERY_SOURCE = "https://imp.gr/ιερές-μονές/"
CEMETERY_SOURCE = "https://imp.gr/κοιμητηριακοί-ιεροί-ναοί-2/"
LEDGER = Path(__file__).resolve().parent / "directory_candidates" / "peiraeus_country.json"

RAW = r"""Αγία Τριάδα|Holy Trinity Cathedral, Peiraeus|Piraeus|Cathedral|https://imp.gr/ieros-naos-agias-triados/|Εθνικής Αντιστάσεως 2, 185 32, Πειραιάς|+30 2104177271||
Άγιος Σπυρίδων|Saint Spyridon Parish Church, Peiraeus|Piraeus|Parish Church|https://imp.gr/ieros-naos-agioy-spyridwna/|Ακτή Μιαούλη 1, 185 31, Πειραιάς|+30 2104173529|agspyridonpeiraios@gmail.com|https://agspyridonpeiraios.blogspot.com/
Άγιος Δημήτριος Νέου Φαλήρου|Saint Demetrius Metropolitan Church, Neo Faliro|Neo Faliro|Metropolitan Church|https://imp.gr/ieros-naos-agiou-dimitriou-neoy-faliroy/|Καραϊσκάκη 1, 185 47, Νέο Φάληρο|+30 2104816636||http://www.myronzwhs.gr
Ευαγγελίστρια|Annunciation of the Theotokos Parish Church, Peiraeus|Peiraeus|Parish Church|https://imp.gr/ευαγγελίστρια/|Γρηγορίου Λαμπράκη 41, 185 34, Πειραιάς|+30 2104177159|evaggelistriapirea@gmail.com|
Προφήτης Ηλίας Καστέλλας|Prophet Elijah Parish Church, Kastella|Kastella|Parish Church|https://imp.gr/προφήτης-ηλίας-καστέλλας/|Λόφος Καστέλλας, 185 34, Πειραιάς|+30 2104174361|naosprofiti_hliakastellas@yahoo.com|
Άγιοι Κωνσταντίνος και Ελένη|Saints Constantine and Helen Metropolitan Church, Peiraeus|Peiraeus|Metropolitan Church|https://imp.gr/ieros-naos-agiwn-kwnstantinou-elenhs/|Καραΐσκου 109, 185 32, Πειραιάς|+30 2104178178|isapostoloi@gmail.com|http://www.isapostoloi.gr
Άγιος Νικόλαος|Saint Nicholas Parish Church, Peiraeus|Peiraeus|Parish Church|https://imp.gr/ieros-naos-agioy-nikolaoy/|Αγίου Νικολάου 2, 185 37, Πειραιάς|+30 2104511247|agnik@otenet.gr|http://agiosnikolaospeiraios.blogspot.gr
Παναγία Μυρτιδιώτισσα|Panagia Myrtidiotissa Parish Church, Peiraeus|Peiraeus|Parish Church|https://imp.gr/ieros-naos-panagias-myrtidiwtissas/|Ακτή Πρωτοψάλτη, 185 33, Πειραιάς|+30 2104173334|p.myrtid@gmail.com|
Τίμιος Σταυρός Καστέλλας|Holy Cross Parish Church, Kastella|Kastella|Parish Church|https://imp.gr/ιερός-ναός-τιμίου-σταυρού-καστέλλας/|Σωτήρος Διός, 185 33, Πειραιάς|+30 2104118043||
Άγιος Χαράλαμπος Καστέλλας|Saint Charalambos Parish Church, Kastella|Kastella|Parish Church|https://imp.gr/ιερός-ναός-αγίου-χαραλάμπους-καστέλλ/|Βασιλέως Παύλου, 185 33, Πειραιάς|+30 2104119949||
Άγιος Βασίλειος|Saint Basil Parish Church, Peiraeus|Peiraeus|Parish Church|https://imp.gr/άγιος-βασίλειος/|Τέρμα Σαχτούρη, 185 37, Πειραιάς|+30 2104512097||
Ζωοδόχος Πηγή Χατζηκυριακείου|Life-Giving Spring Parish Church, Chatzikyriakeio|Chatzikyriakeio|Parish Church|https://imp.gr/zwodoxos-phgh-xatzhkyriakeioy/|Τέρμα Χατζηκυριακού, 185 39, Πειραιάς|+30 2104513860||
Άγιος Νείλος Καλλιπόλεως|Saint Neilos Parish Church, Kallipoli|Kallipoli|Parish Church|https://imp.gr/ieros-naos-agioy-neiloy/|Γ. Θεοτόκη 49, 185 38, Πειραιάς|+30 2104513468|agneiloskallipoleos@hotmail.com|http://agiosneilospeiraios.blogspot.com
Αγία Παρασκευή Καλλιπόλεως|Saint Paraskevi Parish Church, Kallipoli|Kallipoli|Parish Church|https://imp.gr/ieros-naos-agias-paraskeyhs/|Αγίας Παρασκευής, 185 39, Πειραιάς|+30 2104513532||https://agia-paraskevi-kallipoli.blogspot.com/?m=1
Παναγία Ρόδον το Αμάραντον|Panagia Rodon to Amaranton Parish Church, Peiraeus|Peiraeus|Parish Church|https://imp.gr/ieros-naos-panagias-rodon-to-amaranto/|Καζανόβα και Σούτσου 1, 185 39, Πειραιάς|+30 2104512220|rodoamaranto@hotmail.com|
Άγιοι Ανάργυροι Καραβά|Holy Unmercenaries Parish Church, Karavas|Karavas|Parish Church|https://imp.gr/άγιοι-ανάργυροι-καραβά/|25ης Μαρτίου 26, 185 43, Πειραιάς|+30 2104206194||
Άγιος Ελευθέριος Καμινίων|Saint Eleutherios Parish Church, Kaminia|Kaminia|Parish Church|https://imp.gr/άγιος-ελευθέριος-καμινίων/|Αγίου Ελευθερίου 16Α, 185 40, Πειραιάς|+30 2104178778|agioseleutherioskaminiwn@gmail.com|http://agios-eleutherios.blogspot.com
Εισόδια Θεοτόκου Βώκου|Entry of the Theotokos Parish Church, Vokos|Vokos|Parish Church|https://imp.gr/εισόδια-θεοτόκου-βώκου/|Λόφος Βώκου, 185 43, Πειραιάς|+30 2104914034||
Άγιος Ιωάννης Ρέντη|Saint John Parish Church, Renti|Agios Ioannis Renti|Parish Church|https://imp.gr/ieros-naos-agioy-iwannh-renth/|Κεντρική Πλατεία Ρέντη, 182 33, Πειραιάς|+30 2104813644|agiosioannisrenti@gmail.com|
Άγιος Ιωάννης Βαπτιστής Ρέντη|Saint John the Baptist Parish Church, Renti|Agios Ioannis Renti|Parish Church|https://imp.gr/ieros-naos-agioy-iwannhs-baptisth/|Θεσσαλονίκης 65, 182 33, Πειραιάς|+30 2104905125||
Κοίμηση Θεοτόκου Ρέντη|Dormition of the Theotokos and Saint Raphael Parish Church, Renti|Agios Ioannis Renti|Parish Church|https://imp.gr/ιερός-ναός-κοιμήσεως-θεοτόκου-ρέντη/|Μακρυγιάννη και Θεσσαλονίκης, 182 33, Άγιος Ιωάννης Ρέντης|+30 2104920201||
Αγία Μαρίνα Καραβά|Saint Marina Parish Church, Karavas|Karavas|Parish Church|https://imp.gr/ieros-naos-agias-marinhs/|Πλούτωνος και Τριπόλεως, 185 43, Πειραιάς|+30 2104206256||
Μεταμόρφωση Σωτήρος Παλαιάς Κοκκινιάς|Transfiguration of the Saviour Parish Church, Palaia Kokkinia|Palaia Kokkinia|Parish Church|https://imp.gr/ιεροί-ναοί/||||
Αγία Σοφία|Saint Sophia Parish Church, Peiraeus|Peiraeus|Parish Church|https://imp.gr/ieros-naos-agias-sofias/|Ασκληπιού 48, 185 45, Πειραιάς|+30 2104206164|agiasofiapeiraios@yahoo.gr|http://agiasofiapeiraios.blogspot.com/
Ανάληψη Κυρίου Δραπετσώνας|Ascension of the Lord Metropolitan Church, Drapetsona|Drapetsona|Metropolitan Church|https://imp.gr/ierosnaos8eiasanalhpsewstoykyrioy/|Αναλήψεως 80, 186 48, Δραπετσώνα|+30 2104616114|i.n.analipsis@hotmail.com|
Άγιος Δημήτριος Ταμπουριών|Saint Demetrius Parish Church, Tampouria|Tampouria|Parish Church|https://imp.gr/ιερός-ναός-αγίου-δημητρίου-ταμπουρίω/|Αγίου Δημητρίου 166, 185 44, Πειραιάς|+30 2104614658|pkagdimitrios@yahoo.gr|http://agios-dimitrios.blogspot.com/
Άγιος Διονύσιος|Saint Dionysius Parish Church, Peiraeus|Peiraeus|Parish Church|https://imp.gr/αγιος-διονύσιος/|Πλατεία Αγίου Διονυσίου, 185 45, Πειραιάς|+30 2104612754||
Άγιος Παντελεήμων Δραπετσώνας|Saint Panteleimon Parish Church, Drapetsona|Drapetsona|Parish Church|https://imp.gr/ιερός-ναός-αγίου-παντελεήμονος/|Αγίου Παντελεήμονος 12, 186 48, Δραπετσώνα|+30 2104615704|agiospanteleimon1@yahoo.gr|http://agios-panteleimon.blogspot.gr
Υπαπαντή του Κυρίου|Meeting of the Lord Parish Church, Tampouria|Tampouria|Parish Church|https://imp.gr/ιερός-ναός-υπαπαντής-κυρίου/|Υπαπαντής 78, 185 46, Πειραιάς|+30 2104616345||
Άγιος Φανούριος Δραπετσώνας|Saint Phanourios Parish Church, Drapetsona|Drapetsona|Parish Church|https://imp.gr/ιερός-ναός-αγίου-φανουρίου-δραπετσών/|Παπαφλέσσα 94, 186 48, Δραπετσώνα|+30 2104614831|ag.fanourios.drapetswnas@hotmail.com|
Ιερός Ναός Αγίας Αικατερίνης|Saint Catherine Pilgrimage and Institutional Church, Kastella|Kastella|Pilgrimage and Institutional Church|https://imp.gr/αγία-αικατερίνη-καστέλλας/|Πλατεία Αλεξάνδρας 1, 185 34, Πειραιάς|+30 2104136606|ag.aikaterini.kastella@gmail.com|
Ιερός Ναός Αγίων Αναργύρων Καλλιπόλεως|Holy Unmercenaries Institutional Church, Kallipoli|Kallipoli|Institutional Church|https://imp.gr/άγιοι-ανάργυροι-καλλιπόλεως/|Πλαΐτου 14, 185 39, Πειραιάς|+30 2104517096||
Ιερός Ναός Αγίων Αναργύρων Τζανείου Νοσοκομείου|Holy Unmercenaries Hospital Church at Tzaneio|Peiraeus|Hospital Church|https://imp.gr/ιερός-ναός-αγίων-αναργύρων-τζανείου/|Αφεντούλη και Ζαννή, 185 36, Πειραιάς|+30 2104280915||
Ιερός Ναός Αγίας Βαρβάρας Αμφιάλης|Saint Barbara Institutional Church, Amfiali|Amfiali|Institutional Church|https://imp.gr/ιερός-ναός-αγίας-βαρβάρας-αμφιάλης-2/|Αγίας Βαρβάρας 36, 187 57, Κερατσίνι|+30 2104320946||
Ιερός Ναός Αγίας Βαρβάρας Ζανείου|Saint Barbara Institutional Church at Zaneio|Peiraeus|Institutional Church|https://imp.gr/ιερός-ναός-αγίας-βαρβάρας-ζανείου/|Ευαγγελιστρίας 11, 185 31, Πειραιάς|+30 2104179114||
Ιερός Ναός Ζωοδόχου Πηγής Καμινίων|Life-Giving Spring Institutional Church, Kaminia|Kaminia|Institutional Church|https://imp.gr/ιερός-ναός-ζωοδόχου-πηγής-καμινίων-3/|Μυκόνου 54, 185 41, Πειραιάς|+30 2104818750||
Ιερός Ναός Αγίων Αναργύρων Καραβά (Παλαιός Ναός)|Old Holy Unmercenaries Parish Chapel, Karavas|Karavas|Parish Chapel|https://imp.gr/ιερός-ναός-αγίων-αναργύρων-καραβά-παλ/|25ης Μαρτίου 26, 185 43, Πειραιάς|||
Ιερός Ναός Αγίου Ιωάννου Χατζηκυριακείου Ορφανοτροφείου|Saint John Orphanage Chapel at Chatzikyriakeio|Chatzikyriakeio|Orphanage Chapel|https://imp.gr/ιερός-ναός-αγίου-ιωάννου-χατζηκυριακ-2/|Χατζηκυριάκειο Ορφανοτροφείο, 185 39, Πειραιάς|||
Ιερός Ναός Αγίας Όλγας ΝΝΠ|Saint Olga Naval Hospital Chapel|Peiraeus|Hospital Chapel|https://imp.gr/ιερός-ναός-αγίας-όλγας-ννπ/|Ακτή Θεμιστοκλέους, 185 39, Πειραιάς|||
Ιερός Ναός Αγίου Χαραλάμπους Ταμπουρίων|Saint Charalambos Institutional Church, Tampouria|Tampouria|Institutional Church|https://imp.gr/ιερός-ναός-αγίου-χαραλάμπους-ταμπουρ-2/|Καλοκαιρινού 112, 185 46, Πειραιάς|+30 2104633119||
Ιερά Μονή Αναστάντος Χριστού Πειραιώς|Monastery of the Risen Christ, Peiraeus|Peiraeus|Monastery|https://imp.gr/ιερα-μονη-ανασταντοσ-σωτηροσ/|Κωπαΐδος 67, Πειραιάς|+30 2104250175||
Ιερά Μονή Ζωοδόχου Πηγής Παλαιάς Κοκκινιάς|Life-Giving Spring Monastery, Palaia Kokkinia|Palaia Kokkinia|Monastery|https://imp.gr/ιερός-ναός-ζωοδόχου-πηγής-παλαιάς-κοκ/|Νταλιάννη 36, 185 42, Πειραιάς|+30 2104918252||
Ιερά Μονή Κοιμήσεως Θεοτόκου και Ευαγγελισμού|Dormition and Annunciation Metochion of the Life-Giving Spring Monastery|Neo Faliro|Metochion|https://imp.gr/ιερά-μονή-κοιμήσεως-θεοτόκου-και-ευαγ/|Ελευθερίου Βενιζέλου 26Α, 185 47, Νέο Φάληρο|||
Ιερός Ναός Αναστάσεως|Resurrection Cemetery Church|Peiraeus|Cemetery Church|https://imp.gr/κοιμητηριακοί-ιεροί-ναοί-2/||+30 2104610784||
Ιερός Ναός Τιμίου Προδρόμου Σχιστού|Holy Forerunner Cemetery Church, Schisto|Schisto|Cemetery Church|https://imp.gr/κοιμητηριακοί-ιεροί-ναοί-2/||+30 2104009231||"""

def make_rows():
    rows = []
    for number, line in enumerate(RAW.splitlines(), 1):
        local, name, seat, rank, source, address, phone, email, site = line.split("|")
        row = {
            "id": "gr-peiraeus-%03d" % number, "parent": PARENT,
            "kind": "monastery" if rank in ("Monastery", "Metochion") else "parish",
            "rank": rank, "name": name, "local": local, "seat": seat,
            "country": "GR", "sources": [source], "cite": [source], "checked": CHECKED}
        if number == 42:
            row["sources"].append(
                "https://imp.gr/ιερά-μονή-ζωοδόχου-πηγής-παλαιάς-κοκκ/")
            row["cite"] = list(row["sources"])
        if address:
            row["address"] = [address]
        if phone:
            row["phones"] = [phone]
        if email:
            row["emails"] = [email]
        if site:
            row["site"] = site
        if phone or email or site:
            row["contact_sources"] = [source]
            row["contact_checked"] = CHECKED
        rows.append(row)
    return rows

ROWS = make_rows()
ENGLISH_NAMES = {row["id"]: row["name"] for row in ROWS}
ENGLISH_SEATS = {row["seat"]: row["seat"] for row in ROWS if row.get("seat")}

def summary():
    ranks = Counter(row["rank"] for row in ROWS)
    return {
        PARENT: len(ROWS), "total": len(ROWS),
        "parishes": sum(1 for row in ROWS if row["rank"] in (
            "Parish Church", "Cathedral", "Metropolitan Church")),
        "institutional_and_chapel_bodies": sum(
            1 for row in ROWS if row["rank"] in (
                "Pilgrimage and Institutional Church", "Institutional Church",
                "Hospital Church", "Parish Chapel", "Orphanage Chapel",
                "Hospital Chapel")),
        "monasteries": ranks["Monastery"], "metochia": ranks["Metochion"],
        "cemetery_churches": ranks["Cemetery Church"],
        "contact_bodies": sum(bool(
            row.get("phones") or row.get("emails") or row.get("site")) for row in ROWS),
        "phone_bodies": sum(bool(row.get("phones")) for row in ROWS),
        "public_phone_values": sum(len(row.get("phones", [])) for row in ROWS),
        "email_bodies": sum(bool(row.get("emails")) for row in ROWS),
        "public_email_values": sum(len(row.get("emails", [])) for row in ROWS),
        "body_owned_sites": sum(bool(row.get("site")) for row in ROWS),
        "address_bodies": sum(bool(row.get("address")) for row in ROWS)}

def build():
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    if ledger["checked"] != CHECKED or ledger["published_summary"] != summary():
        raise ValueError("candidate ledger summary or date drifted")
    if len(ROWS) != 45 or len({row["id"] for row in ROWS}) != 45:
        raise ValueError("row total or stable IDs drifted")
    if any(not row.get("name") or not row.get("local") for row in ROWS):
        raise ValueError("identity is incomplete")
    if any(row.get("cite") != row.get("sources") for row in ROWS):
        raise ValueError("citation drifted from sources")
    expected = {
        "Cathedral": 1, "Parish Church": 26, "Metropolitan Church": 3,
        "Pilgrimage and Institutional Church": 1, "Institutional Church": 5,
        "Hospital Church": 1, "Parish Chapel": 1, "Orphanage Chapel": 1,
        "Hospital Chapel": 1, "Monastery": 2, "Metochion": 1,
        "Cemetery Church": 2}
    if Counter(row["rank"] for row in ROWS) != expected:
        raise ValueError("rank totals drifted")
    return {PARENT: {"v": 1, "parent": PARENT, "country": "GR", "rows": ROWS}}

def fetch_text(url):
    encoded = quote(url, safe=":/%?=&")
    request = Request(
        encoded, headers={"User-Agent": "Mozilla/5.0 Plithos directory source audit"})
    with urlopen(request, timeout=60) as response:
        if "html" not in response.headers.get("Content-Type", "").lower():
            raise ValueError("source did not return HTML: " + url)
        return response.read().decode("utf-8", "replace")

def normalized(page):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", page)).split())

def check_live():
    urls = list(dict.fromkeys(
        [MAIN_SOURCE, INSTITUTIONAL_SOURCE, MONASTERY_SOURCE, CEMETERY_SOURCE] +
        [url for row in ROWS for url in row["sources"]]))
    pages = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(fetch_text, url): url for url in urls}
        for future in as_completed(futures):
            pages[futures[future]] = future.result()
    main = normalized(pages[MAIN_SOURCE]).replace("\u201c", "").replace("\u201d", "")
    institutional = normalized(pages[INSTITUTIONAL_SOURCE])
    monastery = normalized(pages[MONASTERY_SOURCE])
    cemetery = normalized(pages[CEMETERY_SOURCE])
    aliases = {
        "Άγιοι Κωνσταντίνος και Ελένη": "Άγιοι Κωνσταντίνος & Ελένη",
        "Παναγία Ρόδον το Αμάραντον": "Παναγία Ρόδον το Αμάραντον",
        "Μεταμόρφωση Σωτήρος Παλαιάς Κοκκινιάς":
            "Μεταμόρφωση Σωτήρος Π.Κοκκινιάς",
        "Άγιος Δημήτριος Ταμπουριών": "Αγιος Δημήτριος Ταμπουριών",
        "Άγιος Διονύσιος": "Αγιος Διονύσιος",
        "Άγιος Παντελεήμων Δραπετσώνας": "Αγιος Παντελεήμων Δραπετσώνας",
        "Ιερός Ναός Αγίας Βαρβάρας Ζανείου": "Αγίας Βαρβάρας Ζανείου"}
    for row in ROWS[:30]:
        marker = aliases.get(row["local"], row["local"])
        if row["local"] not in main and marker not in main:
            raise ValueError("live parish roster changed: " + row["local"])
    for row in ROWS[30:40]:
        marker = aliases.get(row["local"], row["local"])
        if marker not in main and marker not in institutional:
            raise ValueError("live institutional roster changed: " + row["local"])
    for row in ROWS[40:42]:
        if row["local"] not in monastery:
            raise ValueError("live monastery roster changed: " + row["local"])
    if "Κοιμήσεως Θεοτόκου και Ευαγγελισμού" not in main:
        raise ValueError("live metochion roster changed")
    for row in ROWS[43:]:
        if row["local"] not in cemetery:
            raise ValueError("live cemetery roster changed: " + row["local"])
    for row in ROWS:
        detail = normalized(pages[row["sources"][0]])
        for phone in row.get("phones", []):
            digits = re.sub(r"\D", "", phone)[2:]
            if digits not in re.sub(r"\D", "", detail):
                raise ValueError("live telephone changed: " + row["local"])
    return len(urls)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--dump", action="store_true")
    parser.add_argument("--check-live", action="store_true")
    args = parser.parse_args()
    try:
        data = build()
        if args.check_live:
            checked = check_live()
            print("Peiraeus live checks passed: 45 bodies across %d official pages" % checked)
        print(json.dumps(data if args.dump else summary(), ensure_ascii=False, indent=2))
    except Exception as exc:
        print("Peiraeus check failed: %s" % exc, file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
