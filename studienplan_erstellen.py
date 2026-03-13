"""
Studienplan-Generator – DIN A4, druckbereit

Dieses Skript erstellt eine übersichtliche PDF-Ansicht deines Studienplans.
Du kannst deine Module, ECTS-Punkte und Voraussetzungen eintragen, und
das Programm zeichnet daraus automatisch einen Plan mit Kästchen zum Abhaken.
"""
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
import math
import os

def lade_cjk_font():
    """
    Sucht auf dem Betriebssystem (Linux/macOS/Windows) nach einer Schriftart,
    die asiatische (CJK) Zeichen unterstützt. Das ist wichtig, da das Skript
    chinesische Schriftzeichen als Verbindungs-Symbole für Voraussetzungen benutzt.
    Gibt den Namen der gefundenen Schriftart zurück.
    """
    kandidaten_pfade = [
        # Debian/Ubuntu (Standard Linux)
        "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf",
        "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf",
        # Arch/Manjaro
        "/usr/share/fonts/noto/NotoSansCJK-Regular.ttc",
        # Fedora/RHEL
        "/usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Regular.otf",
        # Wubi / generisch
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/truetype/arphic/uming.ttc",
        # macOS
        "/System/Library/Fonts/PingFang.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
        # Windows (falls über WSL oder Wine ausgeführt)
        "/mnt/c/Windows/Fonts/msyh.ttc",
        "/mnt/c/Windows/Fonts/simhei.ttf",
    ]
    
    # 1. Wir prüfen bekannte Standard-Pfade
    for pfad in kandidaten_pfade:
        if os.path.exists(pfad):
            try:
                pdfmetrics.registerFont(TTFont("CJKFont", pfad))
                print(f"Schriftart für asiatische Zeichen gefunden: {pfad}")
                return "CJKFont"
            except Exception:
                continue

    # 2. Falls nichts gefunden wurde, fragen wir das System über 'fc-list'
    try:
        import subprocess
        ergebnis = subprocess.run(
            ["fc-list", ":lang=zh", "--format=%{file}\n"],
            capture_output=True, text=True, timeout=5
        )
        for zeile in ergebnis.stdout.splitlines():
            pfad = zeile.strip()
            if pfad.lower().endswith((".ttf", ".otf")):
                try:
                    pdfmetrics.registerFont(TTFont("CJKFont", pfad))
                    print(f"Schriftart über Systemsuche geladen: {pfad}")
                    return "CJKFont"
                except Exception:
                    continue
    except Exception:
        pass

    # Warnung als letzter Ausweg ausgeben
    print("⚠️  Es konnte keine asiatische Schriftart gefunden werden. Installiere z.B.: sudo apt install fonts-ipafont")
    return "Helvetica-Bold"  # Notfall-Fallback, falls gar nichts funktioniert

# --------------------------------------------------------------------------
# KONFIGURations-DATEN: Hier trägst du deine Module ein
# --------------------------------------------------------------------------

CJK_FONT = lade_cjk_font()

TITEL = "Pflicht-Studienplan Informatik B.Sc. – LUH"
# Das sind die Semester-Nummern, die als Ankreuz-Kästchen in den Modulen erscheinen sollen
SEMESTER = [1, 2, 3, 4, 5, 6]

# Liste aller Module im Wintersemester
WISE = [
    # (Interne_ID, Name des Moduls, ECTS-Punkte, [Voraussetzung_IDs], "b"=benotet / "u"=unbenotet)
    ("prog1",  "Programmieren I",                   5,  [],               "u"),
    ("gds",    "Grundlagen digitaler Systeme",       5,  [],               "b"),
    ("math1",  "Mathematik 1: Lineare Algebra",     10,  [],               "b"),
    ("einf",   "Einführung in die Informatik",        5,  [],               "u"),
    ("gits",   "Grundlagen der IT-Sicherheit",        5,  [],               "b"),
    ("gmci",   "Grundl. Mensch-Computer-Interakt.",   5,  [],               "b"),
    ("gst",    "Grundlagen der Software-Technik",     5,  ["prog2"],        "b"),
    ("gti",    "Grundlagen der Theoretischen Inf.",   5,  [],               "u"),
    ("gbs",    "Grundlagen der Betriebssysteme",      5,  ["gra", "prog2"], "b"),
    ("gds2",   "Grundlagen der Data Science",         5,  [],               "b"),
    ("smds",   "Statistische Methoden der DataSci.",  5,  [],               "b"),
    ("swpro",  "Software-Projekt",                   10,  ["gst", "prog2"], "u"),
    ("foir",   "Foundations of Information Retrieval", 5, [],              "b"),
    ("eda",    "Electronic Design Automation",        5,  [],               "b"),
    ("wp3",    "Wahlpflicht / Vertiefung 3",          5,  [],               "b"),
    ("wp4",    "Wahlpflicht / Vertiefung 4",          5,  [],               "b"),
    ("wp5",    "Wahlpflicht / Vertiefung 5",          5,  [],               "b"),
]

# Liste aller Module im Sommersemester
SOSE = [
    ("prog2",  "Programmieren II",                   5,  ["prog1"],        "u"),
    ("dsa",    "Datenstrukturen und Algorithmen",     5,  [],               "u"),
    ("gra",    "Grundlagen der Rechnerarchitektur",   5,  ["gds"],          "b"),
    ("gdb",    "Grundlagen der Datenbanksysteme",     5,  ["prog2"],        "b"),
    ("rn",     "Rechnernetze",                        5,  [],               "b"),
    ("pueb",   "Programmiersprachen u. Übersetzer",   5,  ["prog2"],        "b"),
    ("math2",  "Mathematik 2: Analysis",              5,  ["math1"],        "b"),
    ("dstr",   "Diskrete Strukturen f. Informatik",   5,  ["math1"],        "b"),
    ("gvs",    "Grundlagen der Verteilten Systeme",   5,  ["rn"],           "b"),
    ("komp",   "Komplexität von Algorithmen",         5,  ["dsa", "math2"], "b"),
    ("logik",  "Logik und formale Systeme",           5,  ["gti"],          "b"),
    ("ba",     "Bachelorarbeit",                     15,  [],               "b"),
    ("ki1",    "Künstliche Intelligenz I",            5,  [],               "b"),
    ("nlp",    "Intro to Natural Language Processing",5,  [],               "b"),
    ("pueb2",  "Programmiersprachen u. Übersetzer 2", 5,  [],               "b"),
    ("wp9",    "Wahlpflicht / Vertiefung 9",          5,  [],               "b"),
    ("wp10",   "Wahlpflicht / Vertiefung 10",         5,  [],               "b"),
]

# Menge von IDs, die als Wahlpflicht zäheln (werden grau eingefärbt)
WAHLPFLICHT_IDS = {"wp3", "wp4", "wp5", "wp9", "wp10"}

# Thematische Symbole für die Abhängigkeiten der Module untereinander.
# Format: (Basis_ID, Folgemodul_ID): (Zeichen, Name des Zeichens)
PREREQ_SYMBOLE = {
    ("prog1",  "prog2"):  ("程", "Programmieren"),    # 程 = Programm/Prozess (chin.)
    ("prog2",  "gst"):    ("構", "Struktur"),          # 構 = Konstruktion/Struktur (chin.)
    ("prog2",  "gdb"):    ("庫", "Datenbank"),         # 庫 = Lager/Datenbank (chin.)
    ("prog2",  "pueb"):   ("譯", "Übersetzer"),        # 譯 = Übersetzen (chin.)
    ("prog2",  "gbs"):    ("核", "Kernel/OS"),         # 核 = Kern/Nucleus (chin.)
    ("prog2",  "swpro"):  ("業", "Projekt/Werk"),      # 業 = Werk/Aufgabe (chin.)
    ("gds",    "gra"):    ("器", "Hardware"),          # 器 = Gerät/Apparat (chin.)
    ("gra",    "gbs"):    ("機", "Maschine"),          # 機 = Maschine (chin.)
    ("math1",  "math2"):  ("∂",  "Analysis"),          # Partielles Differential
    ("math1",  "dstr"):   ("Δ",  "Diskret"),           # Delta (diskrete Math.)
    ("math2",  "komp"):   ("∑",  "Komplexität"),       # Summenzeichen
    ("dsa",    "komp"):   ("λ",  "Algorithmen"),       # Lambda (Laufzeit)
    ("gti",    "logik"):  ("∀",  "Logik"),             # Allquantor (Für Alle)
    ("rn",     "gvs"):    ("網", "Netzwerk"),          # 網 = Netz (chin.)
    ("gst",    "swpro"):  ("術", "Handwerk/Technik"),  # 術 = Kunst/Methode (chin.)
}

# --------------------------------------------------------------------------
# DESIGN, FARBEN UND ABMESSUNGEN
# --------------------------------------------------------------------------

# Name der generierten Datei (gewünscht war 'studienplan.pdf')
AUSGABE = "studienplan.pdf"

# Wir definieren hier ein paar schicke Hex-Farben für das PDF
FARBE_WISE   = colors.HexColor("#1A5A9A")   # Blau
FARBE_SOSE   = colors.HexColor("#0E7A55")   # Grün
FARBE_BOX    = colors.HexColor("#F4F4F2")   # Hellen Grau-Ton für Boxen
FARBE_PFEIL  = colors.HexColor("#888880")
FARBE_LINIE  = colors.HexColor("#DDDDDA")
FARBE_TEXT   = colors.HexColor("#1A1A18")
FARBE_MUTED  = colors.HexColor("#888880")
FARBE_SEM_BG = colors.HexColor("#E8E8E5")

# Abstände zum Papierrand (Ränder) in Millimeter
RAND_LINKS = 18 * mm
RAND_RECHTS = 18 * mm
RAND_OBEN = 20 * mm
RAND_UNTEN = 18 * mm

# Die Dimensionen einer einzelnen Modul-Anzeige-Box
BOX_HOEHE_OBEN = 5.8 * mm
BOX_HOEHE_UNTEN = 4.5 * mm
BOX_GESAMT_HOEHE = BOX_HOEHE_OBEN + BOX_HOEHE_UNTEN
ABSTAND_ZWISCHEN_BOXEN = 1.2 * mm
ERLEDIGT_KASTEN_GROESSE = 3.0 * mm
SEMESTER_KASTEN_GROESSE = 2.6 * mm

# Breite und Höhe eines A4 Papiers
PAPIER_BREITE, PAPIER_HOEHE = A4

# Berechnung der Spalten für Winter- und Sommersemester inkl. Korridor in der Mitte
KORRIDOR_BREITE = 14 * mm
SPALTEN_BREITE = (PAPIER_BREITE - RAND_LINKS - RAND_RECHTS - KORRIDOR_BREITE) / 2
SPALTEN_START_X = [RAND_LINKS, RAND_LINKS + SPALTEN_BREITE + KORRIDOR_BREITE]
KORRIDOR_START_LINKS = RAND_LINKS + SPALTEN_BREITE
KORRIDOR_START_RECHTS = KORRIDOR_START_LINKS + KORRIDOR_BREITE


# --------------------------------------------------------------------------
# ZEICHEN-FUNKTIONEN DES PDFs (Der eigentliche Logik-Teil)
# --------------------------------------------------------------------------

def zeichne_voraussetzungs_symbole(pdf_canvas, modul_positionen, alle_module):
    """
    Diese Funktion liest aus, welche Module andere Module als Voraussetzung haben.
    Sie malt die runden kleinen Icon-Steckerchen direkt an die Modulboxen.
    Volles Kästchen = Ich bin Voraussetzung; Leeres Kästchen = Ich brauche eine Voraussetzung.
    """
    CHIP_BREITE = 4.2 * mm
    CHIP_HOEHE = 3.8 * mm
    CHIP_RUNDUNG = 1.0
    CHIP_ABSTAND = 0.6 * mm

    module_als_voraussetzung_fuer_andere = {}
    module_die_eine_voraussetzung_brauchen = {}

    # Abhängigkeiten ordnen
    for (benoetigtes_modul_id, abhaengiges_modul_id), (symbol, _name) in PREREQ_SYMBOLE.items():
        module_als_voraussetzung_fuer_andere.setdefault(benoetigtes_modul_id, []).append(symbol)
        module_die_eine_voraussetzung_brauchen.setdefault(abhaengiges_modul_id, []).append(symbol)

    for modul_id, pos in modul_positionen.items():
        box_x = pos['col']
        oberkante_y = pos['y_top']
        farbe = FARBE_WISE if box_x < PAPIER_BREITE / 2 else FARBE_SOSE

        # Hole die Symbole für das aktuelle Modul
        ist_voraussetzung_fuer = module_als_voraussetzung_fuer_andere.get(modul_id, [])
        braucht_voraussetzung_von = module_die_eine_voraussetzung_brauchen.get(modul_id, [])
        if not ist_voraussetzung_fuer and not braucht_voraussetzung_von:
            continue

        mitte_oben = oberkante_y - BOX_HOEHE_OBEN / 2
        chip_y = mitte_oben - CHIP_HOEHE / 2

        badge_breite = 12 * mm
        badge_x_start = box_x + SPALTEN_BREITE - badge_breite - 2 * mm
        anzahl_chips = len(ist_voraussetzung_fuer) + len(braucht_voraussetzung_von)
        gesamte_chip_breite = anzahl_chips * CHIP_BREITE + (anzahl_chips - 1) * CHIP_ABSTAND
        start_x = badge_x_start - gesamte_chip_breite - CHIP_ABSTAND

        # Hilfsfunktion, damit unsere Mathe-Symbole intakt bleiben
        def finde_richtige_schriftart(zeichen):
            if zeichen in {"∂", "Δ", "∑", "λ", "∀"}:
                return "Helvetica"  # Mathezeichen werden vom Standard-Font dargestellt
            return CJK_FONT         # Asiatische Zeichen brauchen unseren speziellen Font

        # Symbole zeichnen, die anzeigen, dass dieses Modul wichtig für andere ist (Farbig ausgefüllt)
        for symbol in ist_voraussetzung_fuer:
            pdf_canvas.setFillColor(farbe)
            pdf_canvas.setLineWidth(0)
            pdf_canvas.roundRect(start_x, chip_y, CHIP_BREITE, CHIP_HOEHE, CHIP_RUNDUNG, fill=1, stroke=0)
            pdf_canvas.setFillColor(colors.white)
            pdf_canvas.setFont(finde_richtige_schriftart(symbol), 7.5)
            pdf_canvas.drawCentredString(start_x + CHIP_BREITE / 2, chip_y + 1.0 * mm, symbol)
            start_x += CHIP_BREITE + CHIP_ABSTAND

        # Symbole zeichnen, die anzeigen, dass mein Modul erst freigeschaltet ist, 
        # wenn ein anderes bestanden wurde (Transparente Umrandung)
        for symbol in braucht_voraussetzung_von:
            pdf_canvas.setFillColor(colors.HexColor("#EBEBEA"))
            pdf_canvas.setStrokeColor(farbe)
            pdf_canvas.setLineWidth(0.4)
            pdf_canvas.roundRect(start_x, chip_y, CHIP_BREITE, CHIP_HOEHE, CHIP_RUNDUNG, fill=1, stroke=1)
            pdf_canvas.setFillColor(colors.black)
            pdf_canvas.setFont(finde_richtige_schriftart(symbol), 7.5)
            pdf_canvas.drawCentredString(start_x + CHIP_BREITE / 2, chip_y + 1.0 * mm, symbol)
            start_x += CHIP_BREITE + CHIP_ABSTAND


def zeichne_kopf(pdf_canvas):
    """
    Kopfbereich oben auf der PDF-Datei zeichnen.
    (Überschriften und kleine Erklärungen zeichnen)
    """
    pdf_canvas.setFillColor(FARBE_TEXT)
    pdf_canvas.setFont("Helvetica-Bold", 15)
    pdf_canvas.drawString(RAND_LINKS, PAPIER_HOEHE - RAND_OBEN - 2 * mm, TITEL)

    pdf_canvas.setFont("Helvetica", 8.5)
    pdf_canvas.setFillColor(FARBE_MUTED)
    erklaerungs_text = "Bestanden-Kästchen abhaken  ·  Sem-Nummer = in welchem Semester belegt  ·  Symbole = Voraussetzungen"
    pdf_canvas.drawString(RAND_LINKS, PAPIER_HOEHE - RAND_OBEN - 8 * mm, erklaerungs_text)

    # Dünne Trennline unter dem Menüpunkt
    pdf_canvas.setStrokeColor(FARBE_LINIE)
    pdf_canvas.setLineWidth(0.5)
    pdf_canvas.line(RAND_LINKS, PAPIER_HOEHE - RAND_OBEN - 12 * mm, PAPIER_BREITE - RAND_RECHTS, PAPIER_HOEHE - RAND_OBEN - 12 * mm)

    # Spaltentitel: Wintersemester vs Sommersemester
    y_position = PAPIER_HOEHE - RAND_OBEN - 19 * mm
    spalten = [("Wintersemester (WiSe)", FARBE_WISE), ("Sommersemester (SoSe)", FARBE_SOSE)]
    
    for i, (text, farbe) in enumerate(spalten):
        pdf_canvas.setFillColor(farbe)
        pdf_canvas.setFont("Helvetica-Bold", 10)
        pdf_canvas.drawString(SPALTEN_START_X[i], y_position, text)

    return y_position - 6 * mm

def zeichne_box(pdf_canvas, pos_x, pos_y, modul_id, modul_name, punkte_ects, spalten_farbe, positionen, bewertungstyp):
    """
    Zeichnet exakt ein Modul als Kasten auf das PDF – inklusive Checkboxen, Name, ECTS Schild etc.
    """
    ist_wahlpflicht = modul_id in WAHLPFLICHT_IDS
    
    # Farbanpassungen, falls es ein Wahlpflichtbereich ist
    farbe_box_bg = colors.HexColor("#F0F0EE") if ist_wahlpflicht else FARBE_BOX
    farbe_rahmen = colors.HexColor("#BBBBBB") if ist_wahlpflicht else FARBE_LINIE
    farbe_text   = colors.HexColor("#999999") if ist_wahlpflicht else FARBE_TEXT
    farbe_badge  = colors.HexColor("#BBBBBB") if ist_wahlpflicht else spalten_farbe

    pdf_canvas.setStrokeColor(farbe_rahmen)
    pdf_canvas.setLineWidth(0.5)
    if ist_wahlpflicht:
        pdf_canvas.setDash([2, 2]) # Gestrichelter Rahmen für Wahlpflicht
    
    # Hauptrahmen malen
    pdf_canvas.setFillColor(farbe_box_bg)
    pdf_canvas.roundRect(pos_x, pos_y - BOX_GESAMT_HOEHE, SPALTEN_BREITE, BOX_GESAMT_HOEHE, 3, fill=1, stroke=1)
    pdf_canvas.setDash([]) 

    # Horizontale dünne Linie, die den Modulnamen von den Semester-Kästchen abtrennt
    trennlinie_y = pos_y - BOX_HOEHE_OBEN
    pdf_canvas.setStrokeColor(farbe_rahmen)
    pdf_canvas.setLineWidth(0.4)
    pdf_canvas.line(pos_x + 2, trennlinie_y, pos_x + SPALTEN_BREITE - 2, trennlinie_y)

    mitte_oben = pos_y - BOX_HOEHE_OBEN / 2

    # Das große 'Ist bestanden' Checkbox Kästchen links
    check_box_x = pos_x + 2.5 * mm
    check_box_y = mitte_oben - ERLEDIGT_KASTEN_GROESSE / 2
    pdf_canvas.setStrokeColor(farbe_rahmen)
    pdf_canvas.setLineWidth(0.7)
    pdf_canvas.setFillColor(colors.white)
    pdf_canvas.roundRect(check_box_x, check_box_y, ERLEDIGT_KASTEN_GROESSE, ERLEDIGT_KASTEN_GROESSE, 1.0, fill=1, stroke=1)

    # Der Modulname mit der '(b)' für Benotung Anzeige daneben
    pdf_canvas.setFillColor(farbe_text)
    pdf_canvas.setFont("Helvetica", 6.5)
    modul_kürzel_und_name = f"{modul_name} ({bewertungstyp})"
    text_x = pos_x + 2.5 * mm + ERLEDIGT_KASTEN_GROESSE + 1.8 * mm
    pdf_canvas.drawString(text_x, mitte_oben - 1.2 * mm, modul_kürzel_und_name)

    # Das ECTS-Punkte Schildchen auf der rechten Seite
    badge_breite = 11 * mm
    badge_hoehe = 4 * mm
    badge_x = pos_x + SPALTEN_BREITE - badge_breite - 1.8 * mm
    badge_y = mitte_oben - badge_hoehe / 2
    pdf_canvas.setFillColor(farbe_badge)
    pdf_canvas.roundRect(badge_x, badge_y, badge_breite, badge_hoehe, 1.5, fill=1, stroke=0)
    pdf_canvas.setFillColor(colors.white)
    pdf_canvas.setFont("Helvetica-Bold", 5.5)
    pdf_canvas.drawCentredString(badge_x + badge_breite / 2, badge_y + 1.3 * mm, f"{punkte_ects} ECTS")

    # Der untere Teil des Modulkastens: Hier ordnet man Semester an
    mitte_unten = pos_y - BOX_HOEHE_OBEN - BOX_HOEHE_UNTEN / 2

    farbe_hintergrund_unten = colors.HexColor("#E8E8E6") if ist_wahlpflicht else FARBE_SEM_BG
    pdf_canvas.setFillColor(farbe_hintergrund_unten)
    pdf_canvas.roundRect(pos_x + 1, pos_y - BOX_GESAMT_HOEHE + 1, SPALTEN_BREITE - 2, BOX_HOEHE_UNTEN - 1, 2, fill=1, stroke=0)

    pdf_canvas.setFillColor(FARBE_MUTED)
    pdf_canvas.setFont("Helvetica", 5)
    pdf_canvas.drawString(pos_x + 2.5 * mm, mitte_unten - 1.5 * mm, "Sem:")

    label_breite = 6 * mm
    verfuegbarer_platz = SPALTEN_BREITE - label_breite - 3 * mm
    anzahl_semester = len(SEMESTER)
    dynamischer_abstand = verfuegbarer_platz / anzahl_semester
    semester_start_x = pos_x + label_breite + 1.5 * mm

    # Zeichnet kleine Checkboxen von Sem 1 bis 6
    for i, sem_nr in enumerate(SEMESTER):
        schieb_x = semester_start_x + i * dynamischer_abstand + dynamischer_abstand / 2 - SEMESTER_KASTEN_GROESSE / 2
        schieb_y = mitte_unten - SEMESTER_KASTEN_GROESSE / 2

        pdf_canvas.setStrokeColor(FARBE_MUTED)
        pdf_canvas.setLineWidth(0.4)
        pdf_canvas.setFillColor(colors.white)
        pdf_canvas.roundRect(schieb_x, schieb_y, SEMESTER_KASTEN_GROESSE, SEMESTER_KASTEN_GROESSE, 0.8, fill=1, stroke=1)

        pdf_canvas.setFillColor(FARBE_MUTED)
        pdf_canvas.setFont("Helvetica", 4.5)
        pdf_canvas.drawCentredString(schieb_x + SEMESTER_KASTEN_GROESSE / 2, schieb_y + SEMESTER_KASTEN_GROESSE * 0.18, str(sem_nr))

    # Wir merken uns Position der Rechtecke, um sie später zu verbinden (Kabel/Symbole)
    positionen[modul_id] = {
        'top':    (pos_x + SPALTEN_BREITE / 2, pos_y),
        'bottom': (pos_x + SPALTEN_BREITE / 2, pos_y - BOX_GESAMT_HOEHE),
        'left':   (pos_x, pos_y - BOX_GESAMT_HOEHE / 2),
        'right':  (pos_x + SPALTEN_BREITE, pos_y - BOX_GESAMT_HOEHE / 2),
        'col':    pos_x,
        'y_top':  pos_y,
        'y_bot':  pos_y - BOX_GESAMT_HOEHE,
    }

def zeichne_legende(pdf_canvas):
    """
    Zeichnet unten auf dem Blatt eine Legende, die erklärt wie Semesterkästchen
    abhaken funktioniert und was es mit den bunten/chinesischen Chips auf sich hat.
    """
    schriftart_chips = CJK_FONT

    LEGENDE_HOEHE = 14 * mm
    LEGENDE_START_Y = RAND_UNTEN + LEGENDE_HOEHE
    LEGENDE_START_X = RAND_LINKS
    LEGENDE_BREITE  = PAPIER_BREITE - RAND_LINKS - RAND_RECHTS
    
    CHIP_BREITE = 4.2 * mm
    CHIP_HOEHE = 3.8 * mm
    ZEILE_1 = LEGENDE_START_Y - 4.5 * mm
    ZEILE_2 = LEGENDE_START_Y - 10 * mm
    TEXT_VERZUG = 1.3 * mm

    # Heller Legenden Kasten
    pdf_canvas.setFillColor(colors.HexColor("#F8F8F6"))
    pdf_canvas.setStrokeColor(FARBE_LINIE)
    pdf_canvas.setLineWidth(0.5)
    pdf_canvas.roundRect(LEGENDE_START_X, RAND_UNTEN, LEGENDE_BREITE, LEGENDE_HOEHE, 3, fill=1, stroke=1)

    laufbalken_x = LEGENDE_START_X + 3 * mm

    # Erklärung: Checkbox
    cb = 3.5 * mm
    pdf_canvas.setStrokeColor(FARBE_MUTED)
    pdf_canvas.setLineWidth(0.7)
    pdf_canvas.setFillColor(colors.white)
    pdf_canvas.roundRect(laufbalken_x, ZEILE_1 - cb / 2, cb, cb, 1, fill=1, stroke=1)
    laufbalken_x += cb + 1.5 * mm
    pdf_canvas.setFillColor(FARBE_TEXT)
    pdf_canvas.setFont("Helvetica", 7)
    pdf_canvas.drawString(laufbalken_x, ZEILE_1 - TEXT_VERZUG, "Bestanden abhaken")
    laufbalken_x += 32 * mm

    # Erklärung: Semester Checkbox
    pdf_canvas.setFillColor(FARBE_MUTED)
    pdf_canvas.drawString(laufbalken_x, ZEILE_1 - TEXT_VERZUG, "·")
    laufbalken_x += 4 * mm

    scb = 3.2 * mm
    pdf_canvas.setStrokeColor(FARBE_MUTED)
    pdf_canvas.setLineWidth(0.5)
    pdf_canvas.setFillColor(colors.white)
    pdf_canvas.roundRect(laufbalken_x, ZEILE_1 - scb / 2, scb, scb, 1, fill=1, stroke=1)
    pdf_canvas.setFillColor(FARBE_MUTED)
    pdf_canvas.setFont("Helvetica", 5)
    pdf_canvas.drawCentredString(laufbalken_x + scb / 2, ZEILE_1 - scb / 2 - 2.5 * mm, "3")
    laufbalken_x += scb + 1.5 * mm
    pdf_canvas.setFillColor(FARBE_TEXT)
    pdf_canvas.setFont("Helvetica", 7)
    pdf_canvas.drawString(laufbalken_x, ZEILE_1 - TEXT_VERZUG, "Semester eintragen, in dem du das Modul belegst")

    laufbalken_x = LEGENDE_START_X + 3 * mm

    # Erklärung: Chip Ausgefüllt = ist Voraussetzung
    pdf_canvas.setFillColor(FARBE_WISE)
    pdf_canvas.setLineWidth(0)
    pdf_canvas.roundRect(laufbalken_x, ZEILE_2 - CHIP_HOEHE / 2, CHIP_BREITE, CHIP_HOEHE, 1.0, fill=1, stroke=0)
    pdf_canvas.setFillColor(colors.white)
    pdf_canvas.setFont(schriftart_chips, 7.5)
    pdf_canvas.drawCentredString(laufbalken_x + CHIP_BREITE / 2, ZEILE_2 - 1.2 * mm, "程")
    laufbalken_x += CHIP_BREITE + 1.5 * mm
    pdf_canvas.setFillColor(FARBE_TEXT)
    pdf_canvas.setFont("Helvetica", 7)
    pdf_canvas.drawString(laufbalken_x, ZEILE_2 - TEXT_VERZUG, "dieses Modul ist Voraussetzung für andere")
    laufbalken_x += 54 * mm

    pdf_canvas.setFillColor(FARBE_MUTED)
    pdf_canvas.drawString(laufbalken_x, ZEILE_2 - TEXT_VERZUG, "·")
    laufbalken_x += 4 * mm

    # Erklärung: Chip Transparent = braucht Voraussetzung
    pdf_canvas.setFillColor(colors.HexColor("#EBEBEA"))
    pdf_canvas.setStrokeColor(FARBE_WISE)
    pdf_canvas.setLineWidth(0.4)
    pdf_canvas.roundRect(laufbalken_x, ZEILE_2 - CHIP_HOEHE / 2, CHIP_BREITE, CHIP_HOEHE, 1.0, fill=1, stroke=1)
    pdf_canvas.setFillColor(colors.black)
    pdf_canvas.setFont(schriftart_chips, 7.5)
    pdf_canvas.drawCentredString(laufbalken_x + CHIP_BREITE / 2, ZEILE_2 - 1.2 * mm, "程")
    laufbalken_x += CHIP_BREITE + 1.5 * mm
    pdf_canvas.setFillColor(FARBE_TEXT)
    pdf_canvas.setFont("Helvetica", 7)
    pdf_canvas.drawString(laufbalken_x, ZEILE_2 - TEXT_VERZUG, "dieses Modul braucht diese Voraussetzung")
    laufbalken_x += 53 * mm

    pdf_canvas.setFillColor(FARBE_MUTED)
    pdf_canvas.drawString(laufbalken_x, ZEILE_2 - TEXT_VERZUG, "·")
    laufbalken_x += 4 * mm

    pdf_canvas.setFillColor(FARBE_TEXT)
    pdf_canvas.setFont("Helvetica", 7)
    pdf_canvas.drawString(laufbalken_x, ZEILE_2 - TEXT_VERZUG, "Gleiches Symbol = direkte Abhängigkeit")

    # Name des Spielers flachgedruckt auf der rechten Seite
    pdf_canvas.setFont("Helvetica", 5.5)
    pdf_canvas.setFillColor(colors.HexColor("#CCCCCC"))
    pdf_canvas.drawRightString(LEGENDE_START_X + LEGENDE_BREITE - 2 * mm, ZEILE_1 - TEXT_VERZUG, TITEL)

# --------------------------------------------------------------------------
# HAUPTPROGRAMM / AUSFÜHRUNGSLOGIK STARTET HIER
# --------------------------------------------------------------------------

# 1. Wir greifen uns ein leeres Canvas (Leinwand / Papierblatt)
unser_pdf_papier = canvas.Canvas(AUSGABE, pagesize=A4)
gemerkte_positionen = {}

# 2. Zeichnet nur den Kopfbereich – Resultat ist die Y-Achse ab wo Module losgehen sollen.
startpunkt_y_achse = zeichne_kopf(unser_pdf_papier)

# 3. Alle Wintersemester-Module nacheinander abarbeiten und linke Spalte füllen.
aktuelle_y_hoehe = startpunkt_y_achse
for mod_id, name, ects, prereqs, grading in WISE:
    zeichne_box(unser_pdf_papier, SPALTEN_START_X[0], aktuelle_y_hoehe, mod_id, name, ects, FARBE_WISE, gemerkte_positionen, grading)
    aktuelle_y_hoehe -= (BOX_GESAMT_HOEHE + ABSTAND_ZWISCHEN_BOXEN)

# 4. Alle Sommersemester-Module nacheinander abarbeiten und rechte Spalte füllen.
aktuelle_y_hoehe = startpunkt_y_achse
for mod_id, name, ects, prereqs, grading in SOSE:
    zeichne_box(unser_pdf_papier, SPALTEN_START_X[1], aktuelle_y_hoehe, mod_id, name, ects, FARBE_SOSE, gemerkte_positionen, grading)
    aktuelle_y_hoehe -= (BOX_GESAMT_HOEHE + ABSTAND_ZWISCHEN_BOXEN)

# 5. Voraussetzungen als kleine Symbole direkt an die Modulboxen heften.
zeichne_voraussetzungs_symbole(unser_pdf_papier, gemerkte_positionen, WISE + SOSE)

# 6. Zum Schluss Legende zeichnen und das PDF abspeichern.
zeichne_legende(unser_pdf_papier)
unser_pdf_papier.save()

print(f"Fertig! → Der bearbeitete Studienplan wurde gespeichert unter: {AUSGABE}")
gesamt_ects = sum(modul[2] for modul in WISE + SOSE)
print(f"[{len(WISE)} WiSe + {len(SOSE)} SoSe] gesamt = {len(WISE)+len(SOSE)} Module, {gesamt_ects} ECTS geparsed")
