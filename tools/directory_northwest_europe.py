#!/usr/bin/env python3
"""Publish country contributions to shared north-west European branches.

Country modules keep the official-source audit and exact local counts. This
owner combines their rows under the regional parent IDs that also span Great
Britain, Ireland, Iceland, Norway, Sweden, and continental Europe. Bodies which answer
directly to a patriarchate remain in directory_direct instead.
"""

import argparse
import json
import sys
from pathlib import Path

import directory_albania
import directory_aitolia_country
import directory_alexandroupolis_country
import directory_argolis_country
import directory_arta_country
import directory_argentina
import directory_arabian_peninsula
import directory_antarctica
import directory_australia
import directory_austria
import directory_armenia
import directory_azerbaijan
import directory_belarus
import directory_belgium
import directory_benin
import directory_beroia_country
import directory_bolivia
import directory_bosnia_montenegro
import directory_brazil
import directory_burundi
import directory_bulgaria
import directory_canada
import directory_cambodia
import directory_cameroon
import directory_caribbean
import directory_central_america_north
import directory_central_america_south
import directory_chalkis_country
import directory_chile
import directory_colombia
import directory_chios_country
import directory_congo_brazzaville
import directory_congo_dr
import directory_croatia
import directory_crown_dependencies
import directory_crete_country
import directory_cyprus
import directory_czechia
import directory_denmark
import directory_demetrias_country
import directory_didymoteichon_country
import directory_dodecanese_country
import directory_drama_country
import directory_dryinoupolis_country
import directory_east_asia_remaining
import directory_ecuador
import directory_edessa_country
import directory_elassona_country
import directory_egypt
import directory_eleftheroupolis_country
import directory_ethiopia
import directory_fthiotis_country
import directory_france
import directory_germany
import directory_georgia_country
import directory_great_britain
import directory_russia_parishes
import directory_goumenissa_country
import directory_greece_country
import directory_glyfada_country
import directory_gortys_country
import directory_grevena_country
import directory_ghana
import directory_hungary
import directory_hong_kong
import directory_hierissos_country
import directory_iceland
import directory_iberia
import directory_ilia_country
import directory_ilion_country
import directory_india
import directory_indonesia
import directory_iran
import directory_ireland
import directory_iraq
import directory_israel
import directory_ioannina_country
import directory_kaisariani_country
import directory_kalavryta_country
import directory_karystia_country
import directory_kefallinia_country
import directory_kerkyra_country
import directory_kifisia_country
import directory_megara_country
import directory_korinthos_country
import directory_syros_country
import directory_ydra_country
import directory_lefkas_country
import directory_jordan
import directory_italy
from directory_rows.macedonia import EUROPE_DEANERIES, EUROPE_DEANERY_PARENTS
from directory_rows.rocor_pacific import PACIFIC_HAWAII_MEMBERS, PACIFIC_ROCOR_ROWS
import directory_kazakhstan
import directory_kenya
import directory_karpenision_country
import directory_kassandreia_country
import directory_kastoria_country
import directory_kitros_country
import directory_kythira_country
import directory_kyrgyzstan
import directory_lagadas_country
import directory_laos
import directory_lebanon
import directory_larisa_country
import directory_lemnos_country
import directory_liechtenstein
import directory_libya
import directory_luxembourg
import directory_madagascar
import directory_malawi
import directory_mani_country
import directory_mantineia_country
import directory_mesogaia_country
import directory_messinia_country
import directory_monemvasia_country
import directory_malta_gibraltar
import directory_maroneia_country
import directory_mexico
import directory_microstates
import directory_mithymna_country
import directory_mytilene_country
import directory_nafpaktos_country
import directory_nea_krini_country
import directory_nea_ionia_country
import directory_nea_smyrni_country
import directory_neapolis_stavroupolis_country
import directory_netherlands
import directory_nikaia_country
import directory_nikopolis_country
import directory_nigeria
import directory_north_atlantic
import directory_north_macedonia
import directory_norway
import directory_pacific_islands_remaining
import directory_palestine
import directory_paronaxia_country
import directory_paramythia_country
import directory_paraguay
import directory_patrai_country
import directory_peristerion_country
import directory_peiraeus_country
import directory_peru
import directory_philippines
import directory_philippoi_country
import directory_phlorina_country
import directory_phokis_country
import directory_poland
import directory_polyane_country
import directory_qatar
import directory_remote_territories_remaining
import directory_romania
import directory_rwanda
import directory_samos_country
import directory_serres_country
import directory_serbia
import directory_servia_kozani_country
import directory_siderokastron_country
import directory_sisanion_country
import directory_singapore
import directory_southeast_asia_remaining
import directory_southern_africa_remaining
import directory_southern_indian_ocean
import directory_central_africa_remaining
import directory_horn_africa_remaining
import directory_northwest_africa_remaining
import directory_niger_remaining
import directory_guinea_archdiocese_territory
import directory_west_africa_accra_benin
import directory_slovenia
import directory_slovakia
import directory_stagoi_country
import directory_sweden
import directory_switzerland
import directory_tajikistan
import directory_thailand
import directory_thera_country
import directory_thebes_country
import directory_thessaliotis_country
import directory_thessaloniki_country
import directory_triphylia_country
import directory_trikki_country
import directory_tunisia
import directory_turkmenistan
import directory_uganda
import directory_uruguay
import directory_uzbekistan
import directory_venezuela
import directory_vietnam
import directory_zambia
import directory_zakynthos_country
import directory_zimbabwe
import directory_zihna_country
import directory_sudan
import directory_south_sudan
import directory_south_africa
import directory_south_asia_neighbors
import directory_south_asia_remaining
import directory_tanzania
import directory_syria
import directory_turkey
import directory_ukraine_country
import directory_united_states
import directory_united_states_alabama
import directory_united_states_alaska
import directory_united_states_arizona
import directory_united_states_arkansas
import directory_united_states_dakotas
import directory_united_states_delaware
import directory_united_states_district_of_columbia
import directory_united_states_florida
import directory_united_states_georgia
import directory_united_states_hawaii
import directory_united_states_idaho_montana_nevada
import directory_united_states_iowa_nebraska
import directory_united_states_kansas
import directory_united_states_california
import directory_united_states_kentucky
import directory_united_states_illinois
import directory_united_states_indiana_michigan
import directory_united_states_louisiana
import directory_united_states_maryland
import directory_united_states_mississippi
import directory_united_states_minnesota_wisconsin
import directory_united_states_missouri
import directory_united_states_mountain_west
import directory_united_states_new_england
import directory_united_states_new_mexico
import directory_united_states_nj_goarch
import directory_united_states_ny_nj_antiochian
import directory_united_states_ny_nj_oca
import directory_united_states_ny_nj
import directory_united_states_oklahoma
import directory_united_states_north_carolina
import directory_united_states_ohio
import directory_united_states_oregon
import directory_united_states_pennsylvania
import directory_united_states_south_carolina
import directory_united_states_tennessee
import directory_united_states_texas
import directory_united_states_virginia
import directory_united_states_washington
import directory_xanthi_country


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "directory"
SOURCE_MODULES = (
    directory_albania,
    directory_aitolia_country,
    directory_alexandroupolis_country,
    directory_argolis_country,
    directory_arta_country,
    directory_argentina,
    directory_arabian_peninsula,
    directory_antarctica,
    directory_austria,
    directory_armenia,
    directory_azerbaijan,
    directory_belarus,
    directory_belgium,
    directory_benin,
    directory_beroia_country,
    directory_bolivia,
    directory_bosnia_montenegro,
    directory_brazil,
    directory_burundi,
    directory_bulgaria,
    directory_canada,
    directory_cambodia,
    directory_cameroon,
    directory_caribbean,
    directory_central_america_north,
    directory_central_america_south,
    directory_chalkis_country,
    directory_chile,
    directory_colombia,
    directory_chios_country,
    directory_congo_brazzaville,
    directory_congo_dr,
    directory_croatia,
    directory_crown_dependencies,
    directory_crete_country,
    directory_cyprus,
    directory_czechia,
    directory_denmark,
    directory_demetrias_country,
    directory_didymoteichon_country,
    directory_dodecanese_country,
    directory_drama_country,
    directory_dryinoupolis_country,
    directory_east_asia_remaining,
    directory_ecuador,
    directory_edessa_country,
    directory_elassona_country,
    directory_egypt,
    directory_eleftheroupolis_country,
    directory_ethiopia,
    directory_fthiotis_country,
    directory_france,
    directory_germany,
    directory_georgia_country,
    directory_great_britain,
    directory_russia_parishes,
    directory_goumenissa_country,
    directory_greece_country,
    directory_glyfada_country,
    directory_gortys_country,
    directory_grevena_country,
    directory_ghana,
    directory_hungary,
    directory_hong_kong,
    directory_hierissos_country,
    directory_iceland,
    directory_iberia,
    directory_ilia_country,
    directory_ilion_country,
    directory_india,
    directory_iran,
    directory_ireland,
    directory_iraq,
    directory_israel,
    directory_ioannina_country,
    directory_kaisariani_country,
    directory_kalavryta_country,
    directory_karystia_country,
    directory_kefallinia_country,
    directory_kerkyra_country,
    directory_kifisia_country,
    directory_megara_country,
    directory_korinthos_country,
    directory_syros_country,
    directory_ydra_country,
    directory_lefkas_country,
    directory_jordan,
    directory_italy,
    directory_kazakhstan,
    directory_kenya,
    directory_karpenision_country,
    directory_kassandreia_country,
    directory_kastoria_country,
    directory_kitros_country,
    directory_kythira_country,
    directory_kyrgyzstan,
    directory_lagadas_country,
    directory_laos,
    directory_lebanon,
    directory_larisa_country,
    directory_lemnos_country,
    directory_liechtenstein,
    directory_libya,
    directory_luxembourg,
    directory_madagascar,
    directory_malawi,
    directory_mani_country,
    directory_mantineia_country,
    directory_mesogaia_country,
    directory_messinia_country,
    directory_monemvasia_country,
    directory_malta_gibraltar,
    directory_maroneia_country,
    directory_mexico,
    directory_microstates,
    directory_mithymna_country,
    directory_mytilene_country,
    directory_nafpaktos_country,
    directory_nea_krini_country,
    directory_nea_ionia_country,
    directory_nea_smyrni_country,
    directory_neapolis_stavroupolis_country,
    directory_netherlands,
    directory_nikaia_country,
    directory_nikopolis_country,
    directory_nigeria,
    directory_north_atlantic,
    directory_north_macedonia,
    directory_norway,
    directory_pacific_islands_remaining,
    directory_palestine,
    directory_paronaxia_country,
    directory_paramythia_country,
    directory_paraguay,
    directory_patrai_country,
    directory_peristerion_country,
    directory_peiraeus_country,
    directory_peru,
    directory_philippoi_country,
    directory_phlorina_country,
    directory_phokis_country,
    directory_poland,
    directory_polyane_country,
    directory_qatar,
    directory_remote_territories_remaining,
    directory_romania,
    directory_rwanda,
    directory_samos_country,
    directory_serres_country,
    directory_serbia,
    directory_servia_kozani_country,
    directory_siderokastron_country,
    directory_sisanion_country,
    directory_singapore,
    directory_southeast_asia_remaining,
    directory_syria,
    directory_southern_africa_remaining,
    directory_southern_indian_ocean,
    directory_central_africa_remaining,
    directory_horn_africa_remaining,
    directory_northwest_africa_remaining,
    directory_niger_remaining,
    directory_guinea_archdiocese_territory,
    directory_west_africa_accra_benin,
    directory_slovenia,
    directory_slovakia,
    directory_stagoi_country,
    directory_sweden,
    directory_switzerland,
    directory_tajikistan,
    directory_thailand,
    directory_thera_country,
    directory_thebes_country,
    directory_thessaliotis_country,
    directory_thessaloniki_country,
    directory_triphylia_country,
    directory_trikki_country,
    directory_tunisia,
    directory_turkmenistan,
    directory_uganda,
    directory_uruguay,
    directory_uzbekistan,
    directory_venezuela,
    directory_vietnam,
    directory_zambia,
    directory_zakynthos_country,
    directory_zimbabwe,
    directory_zihna_country,
    directory_sudan,
    directory_south_sudan,
    directory_south_africa,
    directory_south_asia_neighbors,
    directory_south_asia_remaining,
    directory_tanzania,
    directory_turkey,
    directory_ukraine_country,
    directory_united_states,
    directory_united_states_alabama,
    directory_united_states_alaska,
    directory_united_states_arizona,
    directory_united_states_arkansas,
    directory_united_states_dakotas,
    directory_united_states_delaware,
    directory_united_states_district_of_columbia,
    directory_united_states_florida,
    directory_united_states_georgia,
    directory_united_states_hawaii,
    directory_united_states_idaho_montana_nevada,
    directory_united_states_iowa_nebraska,
    directory_united_states_kansas,
    directory_united_states_california,
    directory_united_states_kentucky,
    directory_united_states_illinois,
    directory_united_states_indiana_michigan,
    directory_united_states_louisiana,
    directory_united_states_maryland,
    directory_united_states_mississippi,
    directory_united_states_minnesota_wisconsin,
    directory_united_states_missouri,
    directory_united_states_mountain_west,
    directory_united_states_new_england,
    directory_united_states_new_mexico,
    directory_united_states_nj_goarch,
    directory_united_states_ny_nj_antiochian,
    directory_united_states_ny_nj_oca,
    directory_united_states_ny_nj,
    directory_united_states_oklahoma,
    directory_united_states_north_carolina,
    directory_united_states_ohio,
    directory_united_states_oregon,
    directory_united_states_pennsylvania,
    directory_united_states_south_carolina,
    directory_united_states_tennessee,
    directory_united_states_texas,
    directory_united_states_virginia,
    directory_united_states_washington,
    directory_xanthi_country,
)
DIRECT_PARENTS = {"romania", "russia", "serbia"}


def payload_countries(payload):
    if isinstance(payload.get("countries"), list):
        return payload["countries"]
    return [payload["country"]]


JAPAN_OCU_ROW = {'id': 'jp-ocu-tokyo-st-jude',
 'parent': 'ukraine-ocu',
 'kind': 'parish',
 'rank': 'Mission',
 'country': 'JP',
 'name': 'St. Jude Ukrainian Orthodox Mission in Tokyo',
 'local': 'Українська Православна Місійна Церква св. Юда',
 'dedication': 'Saint Jude',
 'address': ["St. Alban's Anglican-Episcopal Church",
             '3-6-25 Shiba-Koen, Minato-ku, Tokyo 105-0011'],
 'site': 'https://www.stjude.jp/',
 'services': ['First and third Sundays at 1:00 p.m.'],
 'languages': ['Japanese', 'Ukrainian', 'English'],
 'sources': ['https://www.ocuusa.com/parishes',
             'https://www.stjude.jp/contact.html',
             'https://www.saintalbans.jp/StJude-OCU'],
 'cite': ['https://www.ocuusa.com/parishes', 'https://www.stjude.jp/contact.html'],
 'contact_sources': ['https://www.stjude.jp/contact.html'],
 'contact_checked': '2026-12-16',
 'emails': ['mission@stjude.jp'],
 'checked': '2026-12-16'}

GOARCH_INSTITUTION_ROWS = [{'id': 'goarch-direct-archdiocesan-district',
  'parent': 'goarch',
  'kind': 'diocese',
  'rank': 'Archdiocesan District',
  'name': 'Direct Archdiocesan District of the Greek Orthodox Archdiocese of America',
  'seat': 'New York',
  'country': 'US',
  'address': ['8 East 79th Street, New York, NY 10075'],
  'site': 'https://www.ny.goarch.org/',
  'sources': ['https://www.ny.goarch.org/parish/parishes',
              'https://www.ny.goarch.org/about/contact',
              'https://www.goarch.org/administration/chancellor'],
  'checked': '2026-12-16',
  'phones': ['212-570-3583'],
  'emails': ['chancellor@goarch.org'],
  'contact_sources': ['https://www.ny.goarch.org/about/contact',
                      'https://www.goarch.org/administration/chancellor',
                      'https://www.ny.goarch.org/about/chancellor/chancellor-office'],
  'contact_checked': '2026-12-16',
  'local': 'Direct Archdiocesan District of the Greek Orthodox Archdiocese of America'},
 {'id': 'us-ma-goarch-brookline-holy-cross-chapel',
  'parent': 'goarch',
  'kind': 'parish',
  'rank': 'Chapel',
  'name': 'Holy Cross Chapel',
  'local': 'Holy Cross Chapel',
  'dedication': 'Holy Cross',
  'seat': 'Brookline',
  'country': 'US',
  'address': ['50 Goddard Avenue', 'Brookline, MA 02445'],
  'site': 'https://www.hchc.edu/chapel/',
  'emails': ['chaplain@hchc.edu'],
  'contact_sources': ['https://www.hchc.edu/commencement/'],
  'contact_checked': '2026-12-16',
  'sources': ['https://www.hchc.edu/chapel/',
              'https://www.hchc.edu/wp-content/uploads/2024/08/Part-1-The-Academic-Guide-2024-2025.pdf#page=15',
              'https://charter.goarch.org/current'],
  'checked': '2026-12-16'},
 {'id': 'us-ny-goarch-garrison-saint-basil-chapel',
  'parent': 'goarch',
  'kind': 'parish',
  'rank': 'Chapel',
  'name': 'Saint Basil Chapel',
  'local': 'Saint Basil Chapel',
  'dedication': 'Saint Basil',
  'seat': 'Garrison',
  'country': 'US',
  'address': ['79 Saint Basil Road', 'Garrison, NY 10524'],
  'site': 'https://sbagoa.org/chapel-schedule/',
  'emails': ['ekklesia@sbagoa.org'],
  'contact_sources': ['https://sbagoa.org/chapel-schedule/'],
  'contact_checked': '2026-12-16',
  'sources': ['https://sbagoa.org/chapel-schedule/',
              'https://sbagoa.org/?page_id=25%2F',
              'https://www.goarch.org/-/saint-basil-academy-board-of-trustees-installed'],
  'checked': '2026-12-16'}]

DIRECT_ARCHDIOCESAN_CATHEDRALS = ['us-dc-goa-saint-sophia-cathedral', 'us-ny-goarch-new-york-holy-trinity-cathedral']


def build():
    payloads = {}
    countries = {}
    row_ids = set()
    for module in SOURCE_MODULES:
        for parent, contribution in module.build().items():
            if parent in DIRECT_PARENTS or (
                    module is directory_syria and parent == "antioch") or (
                    module is directory_east_asia_remaining and
                    parent == "ru-korea") or (
                    module is directory_united_states_georgia and
                    parent == "bulgarian-usa") or (
                    module is directory_united_states_florida and
                    parent == "bulgarian-usa") or (
                    module is directory_united_states_arizona and
                    parent == "bulgarian-usa") or (
                    module is directory_united_states_illinois and
                    parent == "bulgarian-usa") or (
                    module is directory_united_states_california and
                    parent == "bulgarian-usa") or (
                    module is directory_united_states_new_england and
                    parent == "bulgarian-usa") or (
                    module is directory_united_states_ny_nj and
                    parent == "bulgarian-usa") or (
                    module is directory_colombia and
                    parent == "ru-australia-and-new-zealand-rocor") or (
                    module is directory_central_america_south and
                    parent == "ru-australia-and-new-zealand-rocor") or (
                    module is directory_south_asia_neighbors and
                    parent == "ru-australia-and-new-zealand-rocor"):
                continue
            if contribution.get("v") != 1 or contribution.get("parent") != parent:
                raise ValueError("invalid contribution for %s" % parent)
            payload = payloads.setdefault(
                parent, {"v": 1, "parent": parent, "rows": []})
            countries.setdefault(parent, set()).update(
                payload_countries(contribution))
            for row in contribution.get("rows") or []:
                row_id = row.get("id")
                if not row_id or row_id in row_ids:
                    raise ValueError("duplicate or missing row id: %s" % row_id)
                row_ids.add(row_id)
                payload["rows"].append(row)
    # The Philippines module contributes to several regional branches. This
    # owner publishes the new Moscow diocesan branch and appends the
    # Ecumenical Patriarchate rows to the existing Hong Kong payload. The
    # Antiochian and ROCOR rows remain with their established branch owners.
    philippines = directory_philippines.build()
    for parent in (
            directory_philippines.PARENT,
            directory_philippines.EP_PARENT):
        contribution = philippines[parent]
        payload = payloads.setdefault(
            parent, {"v": 1, "parent": parent, "rows": []})
        countries.setdefault(parent, set()).update(
            payload_countries(contribution))
        for row in contribution["rows"]:
            row_id = row.get("id")
            if not row_id or row_id in row_ids:
                raise ValueError("duplicate or missing row id: %s" % row_id)
            row_ids.add(row_id)
            payload["rows"].append(row)
    # Indonesia contributes to the existing Singapore branches of both the
    # Ecumenical and Moscow Patriarchates. Its ROCOR bodies remain with the
    # established Australia and New Zealand branch owner in directory_korea.
    indonesia = directory_indonesia.build()
    for parent in (
            directory_indonesia.EP_PARENT,
            directory_indonesia.MP_PARENT):
        contribution = indonesia[parent]
        payload = payloads.setdefault(
            parent, {"v": 1, "parent": parent, "rows": []})
        countries.setdefault(parent, set()).update(
            payload_countries(contribution))
        for row in contribution["rows"]:
            row_id = row.get("id")
            if not row_id or row_id in row_ids:
                raise ValueError("duplicate or missing row id: %s" % row_id)
            row_ids.add(row_id)
            payload["rows"].append(row)
    # Azerbaijan's Georgian churches belong to the existing Georgian branch.
    # The country module keeps them separate from the local Baku Diocese so
    # this shared branch remains the one owner of the Georgian payload.
    parent = "georgia"
    payload = payloads[parent]
    countries[parent].update(("AZ", "GE"))
    for row in directory_azerbaijan.DIRECT_GEORGIA_ROWS:
        row_id = row.get("id")
        if not row_id or row_id in row_ids:
            raise ValueError("duplicate or missing row id: %s" % row_id)
        if row.get("parent") != parent or row.get("country") != "AZ":
            raise ValueError("%s is not an Azerbaijani Georgian row" % row_id)
        row_ids.add(row_id)
        payload["rows"].append(directory_azerbaijan.clean(row))
    for source in directory_georgia_country.DIRECT_GEORGIA_ROWS:
        row = directory_georgia_country.clean(source)
        if row["id"] in row_ids or row["parent"] != parent or row["country"] != "GE":
            raise ValueError("%s is not a Georgian patriarchal row" % row["id"])
        row_ids.add(row["id"])
        payload["rows"].append(row)
    # Lebanon's two patriarchal monasteries answer directly to Antioch, and
    # the Younes shrine hangs beneath Balamand. Sweden already owns the shared
    # Antioch branch, so append these exact direct bodies to that one payload.
    parent = "antioch"
    payload = payloads[parent]
    countries[parent].add("LB")
    for source in directory_lebanon.DIRECT_ANTIOCH_ROWS:
        row = directory_lebanon.clean(source)
        row_id = row.get("id")
        if not row_id or row_id in row_ids:
            raise ValueError("duplicate or missing row id: %s" % row_id)
        if row.get("country") != "LB":
            raise ValueError("%s is not a Lebanese Antioch row" % row_id)
        row_ids.add(row_id)
        payload["rows"].append(row)
    # Syria's exact patriarchal churches and monasteries also answer directly
    # to Antioch. Keep them in the established shared Antioch payload while
    # preserving the country module as their source of truth.
    countries[parent].add("SY")
    for source in directory_syria.DIRECT_ANTIOCH_ROWS:
        row = directory_syria.clean(source)
        row_id = row.get("id")
        if not row_id or row_id in row_ids:
            raise ValueError("duplicate or missing row id: %s" % row_id)
        if row.get("country") != "SY":
            raise ValueError("%s is not a Syrian Antioch row" % row_id)
        row_ids.add(row_id)
        payload["rows"].append(row)
    # Antioch's own current directory identifies the Limassol metochion as a
    # direct Antiochian body. Cyprus keeps the same stable body key but removes
    # it from the local Limassol branch, so append it once to the shared branch.
    countries[parent].add("CY")
    for source in directory_cyprus.DIRECT_ANTIOCH_ROWS:
        row = directory_cyprus.clean(source)
        row_id = row.get("id")
        if not row_id or row_id in row_ids:
            raise ValueError("duplicate or missing row id: %s" % row_id)
        if row.get("parent") != parent or row.get("country") != "CY":
            raise ValueError("%s is not a Cypriot Antiochian row" % row_id)
        row_ids.add(row_id)
        payload["rows"].append(row)
    # The OCU vicariate includes Australia and Japan. This module already owns
    # its shared payload, so append the Australian official-directory rows
    # here rather than creating a second branch owner in Oceania.
    parent = "ukraine-ocu"
    payload = payloads[parent]
    for country, rows in (
        ("AU", directory_australia.build()[parent]),
        ("JP", [JAPAN_OCU_ROW]),
    ):
        countries[parent].add(country)
        for row in rows:
            row_id = row.get("id")
            if not row_id or row_id in row_ids:
                raise ValueError("duplicate or missing row id: %s" % row_id)
            if row.get("parent") != parent or row.get("country") != country:
                raise ValueError("%s does not match its OCU branch" % row_id)
            row_ids.add(row_id)
            payload["rows"].append(row)
    # Keep the national institution chapels with the Archdiocese and
    # attach the two audited cathedrals to their current direct district.
    goarch_rows = payloads["goarch"]["rows"]
    goarch_by_id = {row["id"]: row for row in goarch_rows}
    for row_id in DIRECT_ARCHDIOCESAN_CATHEDRALS:
        goarch_by_id[row_id]["parent"] = GOARCH_INSTITUTION_ROWS[0]["id"]
    for source in GOARCH_INSTITUTION_ROWS:
        row_id = source["id"]
        if row_id in row_ids or source["parent"] != "goarch" or source["country"] != "US":
            raise ValueError("invalid GOARCH institution: %s" % row_id)
        row_ids.add(row_id)
    goarch_rows[:0] = [dict(row, cite=list(row["sources"])) for row in GOARCH_INSTITUTION_ROWS]

    # Apply the European eparchy's cross-border deanery assignments after
    # assembling the national parish lists.
    europe = payloads["mk-europe"]["rows"]
    indexed = {row["id"]: row for row in europe}
    missing = EUROPE_DEANERY_PARENTS.keys() - indexed.keys()
    if missing:
        raise ValueError("unknown Macedonian deanery members: %s" % sorted(missing))
    for row_id, deanery in EUROPE_DEANERY_PARENTS.items():
        indexed[row_id]["parent"] = deanery
    europe[:0] = [dict(row) for row in EUROPE_DEANERIES]

    # The Pacific Islands deanery crosses national boundaries. Its Hawaii
    # parishes are maintained in the state roster.
    parent = "ru-western-america-rocor"
    pacific_branch = payloads[parent]["rows"]
    indexed = {row["id"]: row for row in pacific_branch}
    deanery = PACIFIC_ROCOR_ROWS[0]["id"]
    for member in PACIFIC_HAWAII_MEMBERS:
        indexed[member]["parent"] = deanery
    for row in PACIFIC_ROCOR_ROWS:
        row_id = row["id"]
        if row_id in row_ids or row["parent"] not in {parent, deanery}:
            raise ValueError("invalid Pacific contribution: %s" % row_id)
        row_ids.add(row_id)
        countries[parent].add(row["country"])
    pacific_branch[:0] = [dict(row) for row in PACIFIC_ROCOR_ROWS]
    # Bučje belongs to a Pljevlja parish, although the village is in Serbia.
    milesevo = payloads["sr-milesevo"]["rows"]
    indexed_milesevo = {row["id"]: row for row in milesevo}
    bucje = indexed_milesevo["rs-sr-mil-church-hram-vaznesenja-gospodnjeg-bucje"]
    bucje["parent"] = indexed_milesevo[
        "me-sr-mil-parish-prva-parohija-pri-hramu-sv-velikomucenika-georgija"
    ]["id"]
    milesevo.remove(bucje)
    milesevo.append(bucje)
    for parent, payload in payloads.items():
        scope = sorted(countries[parent])
        if len(scope) == 1:
            payload["country"] = scope[0]
        else:
            payload["countries"] = scope
    row_count = sum(len(p["rows"]) for p in payloads.values())
    if len(payloads) != 536 or row_count != 42331:
        raise ValueError(
            "combined country branches must publish 536 parents and 42331 "
            "rows, got %d parents and %d rows" %
            (len(payloads), row_count))
    return dict(sorted(payloads.items()))


def manifest(payloads=None):
    payloads = payloads or build()
    answer = {}
    for parent, payload in payloads.items():
        entry = {
            "url": "/data/directory/%s.v1.json" % parent,
            "count": len(payload["rows"]),
        }
        if "countries" in payload:
            entry["countries"] = payload["countries"]
        else:
            entry["country"] = payload["country"]
        answer[parent] = entry
    return answer


def encoded(payload):
    return json.dumps(payload, ensure_ascii=False,
                      separators=(",", ":")).encode("utf-8")


def output_path(parent):
    return OUT / ("%s.v1.json" % parent)


def write(payloads):
    OUT.mkdir(parents=True, exist_ok=True)
    for parent, payload in payloads.items():
        path = output_path(parent)
        path.write_bytes(encoded(payload))
        print("wrote %s (%d rows)" %
              (path.relative_to(ROOT), len(payload["rows"])))


def problems(payloads):
    errors = []
    for parent, payload in payloads.items():
        path = output_path(parent)
        if not path.exists():
            errors.append("missing %s" % path.relative_to(ROOT))
        elif path.read_bytes().replace(b"\r\n", b"\n") != encoded(payload):
            errors.append("stale %s" % path.relative_to(ROOT))
    return errors


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        payloads = build()
        if args.write:
            write(payloads)
        errors = problems(payloads)
    except (OSError, ValueError) as exc:
        print("directory north-west Europe: %s" % exc, file=sys.stderr)
        return 1
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print("Combined country branches: %d parents, %d subordinate bodies" %
          (len(payloads), sum(len(payload["rows"]) for payload in payloads.values())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
