"""Erzeugt aus einer Teileliste BESTELLLISTE.md und bestellliste/index.html.

Aufruf im Hauptordner des Repos: python3 bestellliste/bestellliste.py
"""
import html
from pathlib import Path
from urllib.parse import quote_plus

STAND = '26.12.2026'
RD = 'https://www.reichelt.de/de/de/shop/produkt/'
RE = 'https://www.reichelt.com/de/en/'
RB = 'https://www.roboter-bausatz.de/p/'
CO = 'https://www.conrad.de/de/p/'

# Kennung, Menge, Teil, Artikel, Link, Packungen, Preis je Packung in Cent (None = nicht lesbar), Hinweis
# Die Kennung nicht ändern: Unter ihr sind die Häkchen gespeichert.
SHOPS = [
    ('Reichelt', 'Zuzüglich Versand.', [
        ('netzteil', '1', 'Steckernetzteil 12 V, 2 A, Hohlstecker 5,5 × 2,1 mm', 'YS18V-1202000',
         RD + 'steckernetzteil_24_w_12_v_2_a-370234', 1, 775, ''),
        ('kamerakabel', '1', 'Klinkenkabel 2,5 auf 3,5 mm, stereo, 2 m', 'AVK 313-0200',
         RD + 'audio_kabel_2_5_mm_stereo_klinkenstecker_auf_3_5_mm_2_m-134158', 1, 130, ''),
        ('klinkenbuchse', '1', 'Klinkenbuchse 3,5 mm, stereo, Gewinde M8', 'CLIFF FC681374V',
         RE + 'built-in-stereo-jack-socket-3-pin-3-5-mm-cliff-fc681374v-p228160.html?r=1', 1, 140,
         'Prüfen: Das Gewinde muss durch 3 mm Wand reichen und noch die Mutter fassen. Die Länge ist nicht angegeben.'),
        ('sicherungshalter', '1', 'Sicherungshalter 5 × 20 mm mit Litze', 'SCH 8601.2001.08',
         RD + 'sicherungshalter_fuer_5_x_20_mm_32_v_6_3_a_schwarz-243302', 1, 265,
         'Ein anderer darf höchstens 48 × 16 mm groß sein.'),
        ('sicherung', '3', 'Feinsicherung 5 × 20 mm, 2 A flink', 'SCH 0001.1007',
         RD + 'sicherung_5x20_flink_2a-446630', 3, 29, 'Eine zum Einbauen, zwei als Ersatz.'),
        ('diode', '1', 'Schottky-Diode SB540', 'SB 540', RD + 'schottkydiode_40_v_5_a_do-201ad-16066', 1, 16, ''),
        ('optokoppler', '2', 'Optokoppler, entspricht PC817', 'LTV 817B',
         RD + '1-fach_optokoppler_5kv_35v_50ma_130-260_dip-4-269963', 2, 15, ''),
        ('widerstand', '2', 'Widerstand 220 Ω', 'VIS C2200FC100',
         RD + 'widerstand_metallschicht_220_ohm_axial_0_4_w_1_-237120', 2, 39, ''),
        ('elko', '1', 'Kondensator 100 µF, 35 V', 'RAD FC 100/35',
         RD + 'elko_radial_100_uf_35_v_105_c_low_esr_aec-q200-84619', 1, 30, ''),
        ('platine', '1', 'Lochrasterplatine 70 × 50 mm', 'LR-DS-57',
         RD + 'lochrasterplatine_doppelseitig_70_x_50_mm-319111', 1, 170, ''),
        ('steckkabel', '5 Kabel', 'Steckkabel 20 cm, Set mit 3 × 40', 'DEBO KABELSET8',
         RD + 'entwicklerboards_-_steckbrueckenkabel_20cm_3x_40_kabel-280591', 1, 445, 'Für den Drehgeber.'),
        ('kabelbinder', '3', 'Kabelbinder 205 × 2,5 mm, 100 Stück', 'DELOCK 19471',
         RD + 'kabelbinder_mit_flachem_kopf_l_205_x_b_2_5_mm_100_stueck-316447', 1, 225,
         'Vorhandene gehen auch, wenn sie etwa 200 mm lang sind. 100 mm sind zu kurz.'),
        ('litze-duenn', '2 m', 'Litze 0,14 mm², 10 m, rot', 'LITZE RT',
         RE + 'shop/product/insulated_braided_copper_wire_10_m_1_x_0_14_mm_red-10297', 1, 199, 'Für Signale.'),
        ('litze-dick', '2 m', 'Zwillingslitze 2 × 0,5 mm², 10 m', '9813',
         RE + 'shop/product/twin-stranded_wire_flexible_2x0_5_mm_10-m_ring-9813', 1, None,
         'Für 12 V. Der Preis war nicht lesbar und fehlt in der Summe.'),
        ('usb-kabel', '1', 'USB-Datenkabel, Micro-USB, 1 m', 'GOOBAY 43837',
         RD + 'sync-_ladekabel_usb-a_-_micro_usb_1_m-268006', 1, 135,
         'Prüfen: Hat dein ESP32-Board USB-C, brauchst du ein anderes Kabel.'),
    ]),
    ('Roboter-Bausatz', 'Zuzüglich Versand, frei ab 99 €. Die Preise sind dort „ab“-Preise, einzeln kann es mehr kosten.', [
        ('esp32', '1', 'ESP32 NodeMCU, 30-polig', 'RBS12259',
         RB + 'esp32-nodemcu-entwicklungsboard-esp-wroom-32', 1, 765,
         'Ein anderes Board darf höchstens 28 × 51 mm groß sein und braucht 2 × 15 Pins.'),
        ('treiber', '1', 'Motortreiber TMC2209, BigTreeTech V1.3', 'RBS18266',
         RB + 'bigtreetech-tmc2209-v1.3-schrittmotortreiber-uart', 1, 654, 'Prüfen: Ein Kühlkörper muss dabei sein.'),
        ('wandler', '1', 'Spannungswandler, 22 × 17 × 4 mm', 'RBS11139',
         RB + 'mini-spannungswandler-step-down-modul-3a', 1, 99, 'Ein anderer muss dieselben Maße haben.'),
        ('drehgeber', '1', 'Drehgeber KY-040, 3 Stück', 'RBS10069',
         RB + 'drehencoder-drehgeber-modul-ky-040-3-stueck', 1, 275,
         'Prüfen: Er braucht ein Gewinde M7 mit Mutter. Manche Ausführungen haben keins.'),
        ('strombuchse', '1', 'Strombuchse 5,5 × 2,1 mm mit Gewinde, 5 Stück', 'RBS17382',
         RB + '5x-dc-buchse-mit-gewinde-5-5x2-1mm-30v-10a', 1, 279,
         'Prüfen: Das Loch im Gehäuse hat 11,3 mm und passt zu Gewinde M11. Der Shop nennt das Gewinde nicht.'),
        ('buchsenleiste', '2 × 15 und 2 × 8 Pole', 'Buchsenleiste 40-polig, 2,54 mm', 'RBS10213',
         RB + '40-pin-2.54-mm-buchsenleiste-einreihig', 2, 35, 'Zuschneiden. Je Schnitt geht ein Kontakt verloren.'),
        ('schrumpfschlauch', 'etwas', 'Schrumpfschlauch-Sortiment', 'RBS12223',
         RB + '8x-1m-schrumpfschlauch-sortiment-2mm-12mm', 1, 263, ''),
        ('loetzinn', 'etwas', 'Lötzinn 1 mm, 100 g', 'RBS11019', RB + 'loetzinn-1mm-100g-bleifrei', 1, 1295, ''),
        ('petg', 'rund 440 g', 'PETG-Filament 1,75 mm, 1 kg, schwarz', 'RBS13444',
         RB + 'yourdroid-petg-filament-schwarz-1.75mm-1kg', 1, 1095, 'Kein PLA, es wird am warmen Motor weich.'),
    ]),
    ('Conrad', 'Zuzüglich 4,95 € Versand unter 100 €. Unter 15 € kommen 2,95 € Mindermengenzuschlag dazu.', [
        ('kugeln', '30', 'Stahlkugeln 6 mm', '220407', CO + 'modelcraft-stahlkugel-o-6-mm-220407.html', 4, 179,
         'Prüfen: Gerechnet mit 10 Kugeln je Packung. Der Shop nennt die Stückzahl nicht.'),
        ('m3x8', '4', 'Zylinderschraube M3 × 8, DIN 912', '888736',
         CO + 'toolcraft-888736-zylinderschrauben-m3-8-mm-innensechskant-din-912-edelstahl-a2-1-st-888736.html',
         10, 6, 'Mindestmenge 10.'),
        ('m3x10', '4', 'Zylinderschraube M3 × 10, DIN 912', '888738',
         CO + 'toolcraft-888738-zylinderschrauben-m3-10-mm-innensechskant-din-912-edelstahl-a2-1-st-888738.html',
         10, 9, 'Mindestmenge 10.'),
        ('m3x10-senk', '4', 'Senkschraube M3 × 10, Innensechskant, 100 Stück', '401630',
         CO + 'toolcraft-401630-senkschrauben-m3-10-mm-innensechskant-din-7991-edelstahl-100-st-401630.html',
         1, 549, 'Günstiger mit Torx: Nr. 889786, 10 Stück für 0,50 €.'),
        ('fuesse', '12', 'Klebefüße 12,1 × 3,1 mm, 24 Stück', '485965',
         CO + 'hammond-electronics-1421t8bk-geraetefuss-selbstklebend-rund-schwarz-o-x-h-12-1-mm-x-3-1-mm-24-st-485965.html',
         1, 606, ''),
        ('klebeband', 'kleines Stück', 'Schaumklebeband, 19 mm × 1,5 m', '2481305',
         CO + 'tesa-mounting-pro-spiegel-66952-00000-00-montageband-weiss-l-x-b-1-5-m-x-19-mm-1-st-2481305.html',
         1, 379, 'Soll etwa 1 mm dick sein. Der Shop nennt die Dicke nicht.'),
    ]),
]
# Suchwörter für Amazon, falls alles aus einem Shop kommen soll. Die Treffer sind nicht geprüft.
AMAZON = {
    'netzteil': 'Netzteil 12V 2A 5,5x2,1mm Plus innen',
    'kamerakabel': 'Klinkenkabel 2,5mm auf 3,5mm Stecker Stecker stereo 3-polig',
    'klinkenbuchse': 'Klinkenbuchse 3,5mm stereo Einbau Gewinde M8 Mutter löten',
    'sicherungshalter': 'Sicherungshalter 5x20mm Kabel inline',
    'sicherung': 'Feinsicherung 5x20mm 2A flink',
    'diode': 'Schottky Diode SB540 1N5822',
    'optokoppler': 'PC817 Optokoppler DIP-4',
    'widerstand': 'Widerstand 220 Ohm Metallschicht',
    'elko': 'Elko 100uF 35V radial',
    'platine': 'Lochrasterplatine 5x7cm doppelseitig',
    'steckkabel': 'Jumper Kabel 20cm Buchse Buchse',
    'kabelbinder': 'Kabelbinder 200mm x 2,5mm',
    'litze-duenn': 'Litze 0,14mm² Set',
    'litze-dick': 'Zwillingslitze 2x0,5mm² rot schwarz',
    'usb-kabel': 'Micro USB Datenkabel 1m',
    'esp32': 'ESP32 DevKit WROOM-32 30 Pin',
    'treiber': 'TMC2209 V1.3 Schrittmotortreiber Kühlkörper',
    'wandler': 'MP1584 Step Down Modul 22x17mm',
    'drehgeber': 'KY-040 Drehgeber Gewinde Mutter',
    'strombuchse': 'DC Buchse 5,5x2,1mm Einbau Gewinde M11 Mutter',
    'buchsenleiste': 'Buchsenleiste 2,54mm 40 polig einreihig',
    'schrumpfschlauch': 'Schrumpfschlauch Sortiment',
    'loetzinn': 'Lötzinn 1mm 100g',
    'petg': 'PETG Filament 1,75mm 1kg schwarz',
    'kugeln': 'Stahlkugeln 6mm 50 Stück',
    'm3x8': 'Zylinderschraube M3x8 DIN 912',
    'm3x10': 'Zylinderschraube M3x10 DIN 912',
    'm3x10-senk': 'Senkschraube M3x10 DIN 7991',
    'fuesse': 'Gummifüße selbstklebend rund 12mm x 3mm schwarz',
    'klebeband': 'Schaumklebeband doppelseitig 1mm',
}
INTRO = 'Hak ab, was du schon hast oder bestellt hast. Der Rest ist noch zu kaufen. Den NEMA-17-Motor hast du schon, er fehlt hier.'
FUSS = f'Preise mit Mehrwertsteuer, Stand 24. bis {STAND}. Preis und Bestand können sich ändern. Bestellt ist nichts. Die Amazon-Links öffnen nur eine Suche, Treffer und Preise dort sind nicht geprüft.'


def euro(cent):
    return f'{cent // 100},{cent % 100:02d} €'


def amazon(key):
    return 'https://www.amazon.de/s?k=' + quote_plus(AMAZON[key])


def summe(teile):
    return sum(t[5] * t[6] for t in teile if t[6] is not None)


def markdown():
    z = ['# Bestellliste', '', INTRO, '',
         'In GitHub lassen sich die Kästchen in dieser Ansicht nicht anklicken. Zum Abhaken: '
         '[`bestellliste/index.html`](bestellliste/index.html) herunterladen und im Browser öffnen.', '', FUSS, '']
    for name, info, teile in SHOPS:
        z += [f'## {name}: {euro(summe(teile))}', '', info, '']
        for key, menge, teil, artikel, url, n, cent, hinweis in teile:
            preis = 'Preis offen' if cent is None else euro(n * cent)
            if cent is not None and n > 1:
                preis += f' ({n} × {euro(cent)})'
            z.append(f'- [ ] **{teil}**, gebraucht: {menge}. [{artikel}]({url}), {preis}, [Amazon-Suche]({amazon(key)})'
                     + (f'<br>{hinweis}' if hinweis else ''))
        z.append('')
    z += [f'**Zusammen: {euro(sum(summe(t) for _, _, t in SHOPS))}** ohne Versand und ohne die dicke Litze.', '',
          'Werkzeug und Aufbau stehen in der [Bauanleitung](https://claude.ai/artifact/J4LPir2EepZyXHv8oRAQ3f).', '',
          '_Erzeugt mit `python3 bestellliste/bestellliste.py`. Änderungen bitte dort eintragen._', '']
    return '\n'.join(z)


def webseite():
    e = html.escape
    teile_html = ''
    for name, info, teile in SHOPS:
        zeilen = ''
        for key, menge, teil, artikel, url, n, cent, hinweis in teile:
            wert = 0 if cent is None else n * cent
            preis = 'offen' if cent is None else euro(wert)
            packung = f'{n} × {e(artikel)}' if n > 1 else e(artikel)
            zeilen += (f'<li><input type="checkbox" id="{key}" data-cent="{wert}"><label for="{key}"><b>{e(teil)}</b>'
                       f'<span>Gebraucht: {e(menge)}</span>' + (f'<em>{e(hinweis)}</em>' if hinweis else '')
                       + f'</label><p><strong>{preis}</strong><a href="{e(url)}" target="_blank" rel="noopener">{packung}</a>'
                       f'<a href="{e(amazon(key))}" target="_blank" rel="noopener">Amazon-Suche</a></p></li>\n')
        teile_html += (f'<section><header><h2>{e(name)}</h2><output>{euro(summe(teile))}</output></header>'
                       f'<p class="info">{e(info)}</p><ul>\n{zeilen}</ul></section>\n')
    vorlage = Path(__file__).with_name('vorlage.html').read_text(encoding='utf-8')
    return vorlage.replace('{{INTRO}}', e(INTRO)).replace('{{FUSS}}', e(FUSS)).replace('{{TEILE}}', teile_html)


if __name__ == '__main__':
    ordner = Path(__file__).parent
    (ordner.parent / 'BESTELLLISTE.md').write_text(markdown(), encoding='utf-8')
    (ordner / 'index.html').write_text(webseite(), encoding='utf-8')
    for name, _, teile in SHOPS:
        print(name, len(teile), euro(summe(teile)))
