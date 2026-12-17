from __future__ import annotations

import json
from pathlib import Path
from typing import Any
import yaml

EDITION_DIR = Path(r"C:\Users\totom\Projects\reuss-edition")
PAGES_DIR = EDITION_DIR / "data" / "pages"
GAZETTEER_DIR = EDITION_DIR / "data" / "gazetteer"
STRUCTURE_PATH = EDITION_DIR / "data" / "structure" / "structure.json"
EDITION_BASE_URL = "https://maelkolb.github.io/Thuringia-digital-edition"

FONS_PROJECT = Path(r"C:\Users\totom\Projects\reuss-gis-atlas\fons_project")
UNITS_DIR = FONS_PROJECT / "units"
RUN_TEXT_DIR = FONS_PROJECT / "runs" / "main" / "text"

# Complete partition of all 856 scans (seq 1..856) into 47 thematic / topographic units.
# Arabic printed page N corresponds to seq = N + 12 (for N = 1..840).
UNIT_DEFS: list[dict[str, Any]] = [
    # Front matter (seq 1..14 = scan-1..VIII, pp. 1-2)
    {
        "id": "front_vorwort",
        "part": "front",
        "landestheil": "Fürstenthum",
        "title": "Titelei und Vorwort (S. I–VIII)",
        "seq_start": 1,
        "seq_end": 14,
        "skip_seqs": [1, 2, 3, 4, 5, 6, 11, 12, 13, 14],
        "summary": (
            "Vorwort Georg Brückners vom 2. Februar 1870 zur Landes- und Volkskunde des Fürstenthums Reuß j. L., "
            "einschließlich Entstehungsgeschichte, Quellenlage und Danksagungen."
        ),
    },
    # Part I.1: Die Natur des Landes (seq 15..102 = pp. 3..90)
    {
        "id": "t1-1-1_ueberblick_plastik",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.1.1–4 Ueberblick, Lage, Größe und Plastik (S. 3–23)",
        "seq_start": 15,
        "seq_end": 35,
        "summary": (
            "Allgemeiner Ueberblick über das Fürstenthum Reuß j. L., mathematische Lage, Bodenfläche "
            "und Plastik (Relief, Höhenmessungen in preuß. Decimalfuß, Thäler, Plateaus, Gebirgszüge)."
        ),
    },
    {
        "id": "t1-1-5_geognosie",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.1.5 Geognostische Uebersicht (S. 24–40)",
        "seq_start": 36,
        "seq_end": 52,
        "summary": (
            "Geognostische und geologische Uebersicht der Formationen, Gesteine (Grauwacke, Thonschiefer, "
            "Zechstein, Buntsandstein, Diabas, Granit), Erzgänge und Bodenarten des Unter- und Oberlandes."
        ),
    },
    {
        "id": "t1-1-6_bewaesserung",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.1.6 Bewässerung und Gewässer (S. 41–52)",
        "seq_start": 53,
        "seq_end": 64,
        "summary": (
            "Hydrographie des Landes: Stromgebiete der Saale und Weißen Elster, Nebenflüsse (Wisenta, Wetterau, "
            "Sormitz, Loquitz, Triebes, Weida), Quellen, Heilquellen, Teiche und Hochwasser."
        ),
    },
    {
        "id": "t1-1-7_klima",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.1.7 Klima und Witterung (S. 53–69)",
        "seq_start": 65,
        "seq_end": 81,
        "summary": (
            "Klimatische Verhältnisse im Unter- und Oberland: Temperaturreihen in Grad Réaumur, Niederschläge, "
            "Winde, Frost- und Schneeperioden, Gewitter, Hagelschläge und phänologische Beobachtungen."
        ),
    },
    {
        "id": "t1-1-8_vegetation",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.1.8 Vegetationsverhältnisse und Flora (S. 70–80)",
        "seq_start": 82,
        "seq_end": 92,
        "summary": (
            "Pflanzengeographie und Flora von Reuß j. L.: Höhenstufen der Vegetation, Wald-, Wiesen-, Moor- und "
            "Felsflora, charakteristische und seltene Wildpflanzen im Vergleich von Unter- und Oberland."
        ),
    },
    {
        "id": "t1-1-9_fauna",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.1.9 Fauna und Tierwelt (S. 81–90)",
        "seq_start": 93,
        "seq_end": 102,
        "summary": (
            "Fauna des Fürstenthums: Säugethiere (einschließlich ausgestorbener Arten wie Wolf, Bär, Luchs, Biber), "
            "Vögel, Reptilien, Amphibien, Fische (Lachs, Forelle), Flußperlmuschel und Insekten."
        ),
    },
    # Part I.2: Das Volk (seq 103..219 = pp. 91..207)
    {
        "id": "t1-2-1_statistik_a",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.2.1 Statistik Teil 1 (S. 91–104)",
        "seq_start": 103,
        "seq_end": 116,
        "summary": (
            "Bevölkerungsstatistik des Fürstenthums Reuß j. L. bis zur Zählung 1867: Volkszahl, Bevölkerungsdichte, "
            "Stadt-Land-Verhältniß, Häuser, Familien, Alters- und Geschlechtsgliederung."
        ),
    },
    {
        "id": "t1-2-1_statistik_b",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.2.1 Statistik Teil 2 (S. 105–118)",
        "seq_start": 117,
        "seq_end": 130,
        "summary": (
            "Fortsetzung der Bevölkerungsstatistik: Geburten, Trauungen, Sterblichkeit, konfessionelle Gliederung, "
            "Auswanderung und historisches Bevölkerungswachstum in den drei Landestheilen."
        ),
    },
    {
        "id": "t1-2-2_wohnung",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.2.2 Wohnliche Einrichtung (S. 119–137)",
        "seq_start": 131,
        "seq_end": 149,
        "summary": (
            "Siedlungsformen, Ortsanlagen, fränkischer und thüringischer Hausbau, Bauweisen (Fachwerk, Schieferdach), "
            "Gehöftformen, Innenausstattung und Entwicklung der Dörfer und Städte."
        ),
    },
    {
        "id": "t1-2-3_mundart",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.2.3 Mundart (S. 138–153)",
        "seq_start": 150,
        "seq_end": 165,
        "summary": (
            "Mundarten und Sprachgrenzen in Reuß j. L.: fränkisch-oberländische, vogtländische und "
            "thüringisch-osterländische Dialektgebiete, Lautlehre, Wortschatz und Sprachproben."
        ),
    },
    {
        "id": "t1-2-4_kleid_kost_gestalt",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.2.4–5 Kleid, Kost, Gestalt und Character (S. 154–167)",
        "seq_start": 166,
        "seq_end": 179,
        "summary": (
            "Volkstracht und deren Wandel, alltägliche und festtägliche Kost und Getränke sowie physische Gestalt "
            "und Charakteristik der Bevölkerung in Unterland und Oberland."
        ),
    },
    {
        "id": "t1-2-6_krankheit_medicin",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.2.6 Volkskrankheit und Volksmedicin (S. 168–176)",
        "seq_start": 180,
        "seq_end": 188,
        "summary": (
            "Endemische und epidemische Volkskrankheiten, Gesundheitsverhältnisse, Sterblichkeitsursachen, "
            "Heilkräuter, Hausmittel und Volksmedicin."
        ),
    },
    {
        "id": "t1-2-7_sitte_brauch",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.2.7 Sitte und Brauch (S. 177–195)",
        "seq_start": 189,
        "seq_end": 207,
        "summary": (
            "Jahres- und Lebenslaufbräuche, Kirmes, Feste, Hochzeits-, Tauf- und Begräbnißsitten, "
            "Volkslieder und gesellschaftliche Bräuche im Fürstenthum."
        ),
    },
    {
        "id": "t1-2-8_sage_glaube",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.2.8 Sage und Glaube (S. 196–207)",
        "seq_start": 208,
        "seq_end": 219,
        "summary": (
            "Volkssagen, Mythen, Aberglaube, Hexen- und Geistervorstellungen sowie lokalisierte "
            "Sagenüberlieferungen in Reuß j. L."
        ),
    },
    # Part I.3: Die Volksbetriebsamkeit (seq 220..274 = pp. 208..262)
    {
        "id": "t1-3-2_landwirthschaft",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.3.1–2 Berufsklassen und Landwirthschaft (S. 208–230)",
        "seq_start": 220,
        "seq_end": 242,
        "summary": (
            "Berufsklassen im Allgemeinen sowie Landwirthschaft im Unter- und Oberland: Bodenvertheilung, "
            "Flurverfassung, Separation, Dreifelder- und Fruchtwechselwirthschaft, Getreide-, Kartoffel-, "
            "Flachs-, Obst- und ehemaliger Weinbau sowie Erträge."
        ),
    },
    {
        "id": "t1-3-3_viehzucht_forst",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.3.3–4 Viehzucht und Forstwirthschaft (S. 231–241)",
        "seq_start": 243,
        "seq_end": 253,
        "summary": (
            "Viehzucht (Rindvieh, Schafe, Pferde, Schweine, Bienenzucht, Teichwirthschaft) sowie "
            "Forstwirthschaft (Waldflächen, Holzarten wie Fichte, Tanne, Kiefer, Buche, Holzertrag, Flößerei)."
        ),
    },
    {
        "id": "t1-3-5_bergbau_industrie_handel",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.3.5–7 Bergbau, Industrie, Handel und Verkehr (S. 242–262)",
        "seq_start": 254,
        "seq_end": 274,
        "summary": (
            "Bergbau (Eisen, Kupfer, Silber, Schieferbrüche, Saline Heinrichshall, Hammerwerke), "
            "Industrie (Woll- und Kammgarnweberei, Mühlen, Gewerbe) sowie Handel, Märkte, Chausseen und Eisenbahnen."
        ),
    },
    # Part I.4: Der Staat (seq 275..322 = pp. 263..310)
    {
        "id": "t1-4-1_verfassung_verwaltung",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.4.1–3 Verfassung, Militair und Staatsverwaltung (S. 263–279)",
        "seq_start": 275,
        "seq_end": 291,
        "summary": (
            "Frühere Hauptverträge und Hausgesetze, Staats- und Gemeindeverfassung, Militairwesen, "
            "Staatsverwaltung, Behörden, Landrathsämter und Finanzen."
        ),
    },
    {
        "id": "t1-4-4_recht_kirche",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.4.4–5 Rechtspflege und Kirche (S. 280–295)",
        "seq_start": 292,
        "seq_end": 307,
        "summary": (
            "Gerichtswesen, Justizämter, Rechtsgeschichte sowie Kirchenverfassung, Reformation, "
            "Ephorien, Parochien und kirchliche Statistik."
        ),
    },
    {
        "id": "t1-4-6_schule_armenwesen",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.4.6–8 Schule, Sammlungen und Armenwesen (S. 296–310)",
        "seq_start": 308,
        "seq_end": 322,
        "summary": (
            "Schulwesen (Volksschulen, Gymnasien in Gera und Schleiz, Seminare), Kunst- und wissenschaftliche "
            "Sammlungen sowie Armenwesen, Stiftungen und Wohlthätigkeitsanstalten."
        ),
    },
    # Part I.5: Geschichte des Landes und seines Fürstenhauses (seq 323..416 = pp. 311..404)
    {
        "id": "t1-5-1_geschichte_aelteste",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.5.1 Aelteste Zeit und frühes Voigtland (S. 311–329)",
        "seq_start": 323,
        "seq_end": 341,
        "summary": (
            "Aelteste Geschichte von den Germanen und Sorben über die deutsche Eroberung bis zu den frühen "
            "Reichsvoigten und der Herausbildung der Herrschaften Weida, Gera und Plauen."
        ),
    },
    {
        "id": "t1-5-2_geschichte_voigte_a",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.5.2 Voigte von Weida, Gera und Plauen Teil 1 (S. 330–351)",
        "seq_start": 342,
        "seq_end": 363,
        "summary": (
            "Geschichte der drei Linien der Voigte von Weida, Gera und Plauen im Hoch- und Spätmittelalter: "
            "Landerwerb, Burgen, Klöster, Fehden, Vogtländischer Krieg und Hussitenkriege."
        ),
    },
    {
        "id": "t1-5-2_geschichte_voigte_b",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.5.2 Voigte von Weida, Gera und Plauen Teil 2 (S. 352–372)",
        "seq_start": 364,
        "seq_end": 384,
        "summary": (
            "Spätmittelalterliche und frühneuzeitliche Territorialentwicklung, Aussterben der Linien Weida und Gera, "
            "Burggrafen von Meißen, Reformation und Schmalkaldischer Krieg."
        ),
    },
    {
        "id": "t1-5-3_geschichte_reussen_a",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.5.3 Reußenland unter drei und zwei Linien Teil 1 (S. 373–388)",
        "seq_start": 385,
        "seq_end": 400,
        "summary": (
            "Geschichte des Reußenlandes im 16. bis 18. Jahrhundert: Heinrich Posthumus, Dreißigjähriger Krieg, "
            "Landestheilungen 1647, Siebenjähriger Krieg und innere Landesentwicklung."
        ),
    },
    {
        "id": "t1-5-3_geschichte_reussen_b",
        "part": "t1",
        "landestheil": "Fürstenthum",
        "title": "I.5.3 Reußenland bis 1870 Teil 2 (S. 389–404)",
        "seq_start": 401,
        "seq_end": 416,
        "summary": (
            "Geschichte vom späten 18. Jahrhundert bis 1870: Napoleonische Kriege (Gefecht bei Schleiz 1806), "
            "Rheinbund, Deutscher Bund, Vereinigung der jüngeren Linie 1848 und Norddeutscher Bund."
        ),
    },
    # Part II.1: Ortskunde Landestheil Gera (seq 417..581 = pp. 405..569, 9 units)
    {
        "id": "t2-1-01_gera_uebersicht",
        "part": "t2",
        "landestheil": "Gera",
        "title": "II.1 Gera 01: Landestheil Gera, Osterstein bis Roschitz (S. 405–424)",
        "seq_start": 417,
        "seq_end": 436,
        "skip_seqs": [417, 418],
        "summary": (
            "Ortskunde Landestheil Gera (Unterland): Gebietsübersicht mit Bevölkerungstabellen 1647–1867, "
            "Residenzschloß Osterstein, Untermhaus, Cuba, Milbitz, Thieschitz, Rubitz, Langenberg, Stublach und Roschitz."
        ),
    },
    {
        "id": "t2-1-02_gera_stadt",
        "part": "t2",
        "landestheil": "Gera",
        "title": "II.1 Gera 02: Tinz, Debschwitz, Zwötzen und Stadt Gera (S. 425–447)",
        "seq_start": 437,
        "seq_end": 459,
        "summary": (
            "Ortskunde Landestheil Gera: Tinz, Bieblach, Debschwitz, Lusan, Zwötzen, Kaimberg, Pforten "
            "und ausführliche Monographie der Haupt- und Industriestadt Gera."
        ),
    },
    {
        "id": "t2-1-03_gera_west_a",
        "part": "t2",
        "landestheil": "Gera",
        "title": "II.1 Gera 03: Pöppeln bis Waltersdorf (S. 448–465)",
        "seq_start": 460,
        "seq_end": 477,
        "summary": (
            "Ortskunde Landestheil Gera (westliche und südwestliche Dörfer): Pöppeln, Scheubengrobsdorf, "
            "Windischenbernsdorf, Frankenthal, Dürrenebersdorf, Zeulsdorf, Großsaara bis Waltersdorf."
        ),
    },
    {
        "id": "t2-1-04_gera_west_b",
        "part": "t2",
        "landestheil": "Gera",
        "title": "II.1 Gera 04: Kleinsaara bis Niederndorf (S. 466–483)",
        "seq_start": 478,
        "seq_end": 495,
        "summary": (
            "Ortskunde Landestheil Gera: Kleinsaara, Geißen, Hundhaupten, Markersdorf, Reichardtsdorf, "
            "Rüdersdorf, Kraftsdorfer und Erlbachthaler Dörfer bis Niederndorf."
        ),
    },
    {
        "id": "t2-1-05_gera_nordwest",
        "part": "t2",
        "landestheil": "Gera",
        "title": "II.1 Gera 05: Kaltenborn bis Seifartsdorf (S. 484–502)",
        "seq_start": 496,
        "seq_end": 514,
        "summary": (
            "Ortskunde Landestheil Gera: Kaltenborn, Harpersdorf, Kraftsdorf, Oberndorf, Köstritz (Bad, Schloß, "
            "Gärtnerei, Brauerei), Pohlitz, Gleina, Hartmannsdorf bis Seifartsdorf."
        ),
    },
    {
        "id": "t2-1-06_gera_nord",
        "part": "t2",
        "landestheil": "Gera",
        "title": "II.1 Gera 06: Caaschwitz bis Lessen (S. 503–520)",
        "seq_start": 515,
        "seq_end": 532,
        "summary": (
            "Ortskunde Landestheil Gera: Caaschwitz, Kleinaga, Reichenbach, Seligenstädt, Klein- und Großfalka, "
            "Dorstewitz, Wernsdorf, Langengrobsdorf, Söllmnitz bis Lessen."
        ),
    },
    {
        "id": "t2-1-07_gera_ost_a",
        "part": "t2",
        "landestheil": "Gera",
        "title": "II.1 Gera 07: Großaga bis Hirschfeld (S. 521–538)",
        "seq_start": 533,
        "seq_end": 550,
        "summary": (
            "Ortskunde Landestheil Gera (Ostseite der Elster): Großaga, Hain, Wachholderbaum, Hermsdorf, "
            "Cretzschwitz, Dorna, Röpsen, Roschütz, Brahmenau bis Hirschfeld."
        ),
    },
    {
        "id": "t2-1-08_gera_ost_b",
        "part": "t2",
        "landestheil": "Gera",
        "title": "II.1 Gera 08: Bethenhausen bis Trebnitz (S. 539–556)",
        "seq_start": 551,
        "seq_end": 568,
        "summary": (
            "Ortskunde Landestheil Gera: Bethenhausen, Negis, Schwaara, Thränitz, Collis, Zschippern, "
            "Naulitz, Kaimberg-Umgebung, Leumnitz bis Trebnitz."
        ),
    },
    {
        "id": "t2-1-09_gera_exclave",
        "part": "t2",
        "landestheil": "Gera",
        "title": "II.1 Gera 09: Zoche bis Exclave Otticha (S. 557–569)",
        "seq_start": 569,
        "seq_end": 581,
        "summary": (
            "Ortskunde Landestheil Gera (südöstliche Orte und Exclave): Zoche, Laasen, Lichtenberg, "
            "Wüst- und Kleinfalke, Pohlen und Otticha."
        ),
    },
    # Part II.2: Ortskunde Landestheil Schleiz (seq 582..717 = pp. 570..705, 7 units)
    {
        "id": "t2-2-01_schleiz_uebersicht",
        "part": "t2",
        "landestheil": "Schleiz",
        "title": "II.2 Schleiz 01: Landestheil Schleiz und Stadt Schleiz (S. 570–592)",
        "seq_start": 582,
        "seq_end": 604,
        "summary": (
            "Ortskunde Landestheil Schleiz (Wisentaland): Gebietsübersicht mit Bevölkerungstabellen sowie "
            "ausführliche Beschreibung von Stadt und Schloß Schleiz, Heinrichsruh und Bergkirche."
        ),
    },
    {
        "id": "t2-2-02_schleiz_ost",
        "part": "t2",
        "landestheil": "Schleiz",
        "title": "II.2 Schleiz 02: Wüstendittersdorf bis Göschitz (S. 593–610)",
        "seq_start": 605,
        "seq_end": 622,
        "summary": (
            "Ortskunde Landestheil Schleiz: Wüstendittersdorf, Oettersdorf, Löhma, Kirschkau, "
            "Lössau, Langenbuch, Oberböhmsdorf bis Göschitz."
        ),
    },
    {
        "id": "t2-2-03_schleiz_teichgebiet",
        "part": "t2",
        "landestheil": "Schleiz",
        "title": "II.2 Schleiz 03: Rödersdorf bis Weckersdorf (S. 611–629)",
        "seq_start": 623,
        "seq_end": 641,
        "summary": (
            "Ortskunde Landestheil Schleiz: Rödersdorf, Tegau, Pahren, Kleinwolschendorf, "
            "Plothener Teichlandschaft und Dörfer bis Weckersdorf."
        ),
    },
    {
        "id": "t2-2-04_schleiz_reichenfels",
        "part": "t2",
        "landestheil": "Schleiz",
        "title": "II.2 Schleiz 04: Pflege Reichenfels, Hohenleuben bis Neuärgerniß (S. 630–647)",
        "seq_start": 642,
        "seq_end": 659,
        "summary": (
            "Ortskunde Pflege Reichenfels (Landestheil Schleiz): Schloßruine Reichenfels, Marktflecken Hohenleuben "
            "(Alterthumsforschender Verein), Brückla, Mehla, Triebes bis Neuärgerniß."
        ),
    },
    {
        "id": "t2-2-05_schleiz_saalburg",
        "part": "t2",
        "landestheil": "Schleiz",
        "title": "II.2 Schleiz 05: Pöllwitz bis Stadt Saalburg (S. 648–671)",
        "seq_start": 660,
        "seq_end": 683,
        "summary": (
            "Ortskunde Landestheil Schleiz: Pöllwitz, Langenwetzendorf, Göttendorf, Zeulenroda-Umgebung, "
            "Tanna und Stadt Saalburg an der Saale."
        ),
    },
    {
        "id": "t2-2-06_schleiz_west",
        "part": "t2",
        "landestheil": "Schleiz",
        "title": "II.2 Schleiz 06: Rumalt bis Dittersdorf (S. 672–689)",
        "seq_start": 684,
        "seq_end": 701,
        "summary": (
            "Ortskunde Landestheil Schleiz: Rumalt, Pörmitz, Plothen (Teiche und Jagdschloß), "
            "Dragensdorf, Görkwitz, Möschlitz, Grochwitz bis Dittersdorf."
        ),
    },
    {
        "id": "t2-2-07_schleiz_sued",
        "part": "t2",
        "landestheil": "Schleiz",
        "title": "II.2 Schleiz 07: Frankendorf bis Spielmes (S. 690–705)",
        "seq_start": 702,
        "seq_end": 717,
        "summary": (
            "Ortskunde Landestheil Schleiz (südliche Orte und Exclaven): Frankendorf, Zollgrün, "
            "Unterkoskau, Stelzen, Willersdorf, Gefell-Umgebung bis Spielmes."
        ),
    },
    # Part II.3: Ortskunde Landestheil Lobenstein-Ebersdorf (seq 718..837 = pp. 706..825, 6 units)
    {
        "id": "t2-3-01_lobenstein_uebersicht",
        "part": "t2",
        "landestheil": "Lobenstein-Ebersdorf",
        "title": "II.3 Lobenstein 01: Landestheil, Lobenstein, Ebersdorf bis Saaldorf (S. 706–729)",
        "seq_start": 718,
        "seq_end": 741,
        "summary": (
            "Ortskunde Landestheil Lobenstein-Ebersdorf (Oberland): Gebietsübersicht mit Bevölkerungstabellen, "
            "Stadt und Schloß Lobenstein, Schloß und Herrnhuter Brüdergemeine Ebersdorf, Friesau, Schönbrunn bis Saaldorf."
        ),
    },
    {
        "id": "t2-3-02_lobenstein_mitte",
        "part": "t2",
        "landestheil": "Lobenstein-Ebersdorf",
        "title": "II.3 Lobenstein 02: Pöritzsch bis Oberlemnitz (S. 730–748)",
        "seq_start": 742,
        "seq_end": 760,
        "summary": (
            "Ortskunde Landestheil Lobenstein-Ebersdorf: Pöritzsch, Röppisch, Zoppoten, Heinersdorf, "
            "Unterlemnitz, Helmsgrün, Lichtenbrunn bis Oberlemnitz."
        ),
    },
    {
        "id": "t2-3-03_lobenstein_wurzbach",
        "part": "t2",
        "landestheil": "Lobenstein-Ebersdorf",
        "title": "II.3 Lobenstein 03: Eliasbrunn bis Wurzbach (S. 749–769)",
        "seq_start": 761,
        "seq_end": 781,
        "summary": (
            "Ortskunde Landestheil Lobenstein-Ebersdorf (Sormitz- und Schiefergebiet): Eliasbrunn, Ruppersdorf, "
            "Thimmendorf, Gahma, Weitisberga, Heberndorf und Wurzbach (Schieferbrüche, Hammerwerke)."
        ),
    },
    {
        "id": "t2-3-04_lobenstein_saale_harra",
        "part": "t2",
        "landestheil": "Lobenstein-Ebersdorf",
        "title": "II.3 Lobenstein 04: Oßla bis Harra (S. 770–789)",
        "seq_start": 782,
        "seq_end": 801,
        "summary": (
            "Ortskunde Landestheil Lobenstein-Ebersdorf: Oßla, Titschendorf, Rodacherbrunn, Neundorf, "
            "Schlegel, Blankenstein (Papierfabrik, Saaleflößerei), Kießling bis Harra."
        ),
    },
    {
        "id": "t2-3-05_lobenstein_frankenwald",
        "part": "t2",
        "landestheil": "Lobenstein-Ebersdorf",
        "title": "II.3 Lobenstein 05: Langgrün bis Ullersreuth (S. 790–808)",
        "seq_start": 802,
        "seq_end": 820,
        "summary": (
            "Ortskunde Landestheil Lobenstein-Ebersdorf: Langgrün, Pottiga, Birkenhügel, Frössen, "
            "Seubtendorf, Künsdorf, Göritz bis Ullersreuth."
        ),
    },
    {
        "id": "t2-3-06_lobenstein_hirschberg",
        "part": "t2",
        "landestheil": "Lobenstein-Ebersdorf",
        "title": "II.3 Lobenstein 06: Hirschberg bis Rothenacker (S. 809–825)",
        "seq_start": 821,
        "seq_end": 837,
        "summary": (
            "Ortskunde Landestheil Lobenstein-Ebersdorf (oberes Saalegebiet): Stadt und Schloß Hirschberg "
            "(Lederfabriken, Gerberei), Sparnberg, Blintendorf, Dobareuth, Gebersreuth bis Rothenacker."
        ),
    },
    # Back matter (seq 838..856 = pp. 826..840, scans 853..856)
    {
        "id": "back_berichtigungen",
        "part": "back",
        "landestheil": "Fürstenthum",
        "title": "Anhang: Ortsregister, Zusätze und Berichtigungen (S. 826–840)",
        "seq_start": 838,
        "seq_end": 856,
        "skip_seqs": [838, 839, 840, 841, 847, 848, 849, 850, 851, 852, 853, 854, 855, 856],
        "summary": (
            "Zusätze und Berichtigungen (S. 830–834) mit sachlichen Nachträgen zu Klima, Statistik, "
            "Geschichte und einzelnen Orten des Fürstenthums Reuß j. L."
        ),
    },
]


def load_section_titles() -> dict[str, str]:
    st = json.loads(STRUCTURE_PATH.read_text(encoding="utf-8"))
    return {s["id"]: s["title"] for s in st["sections"]}


def load_gazetteer_index() -> tuple[dict[int, list[dict[str, Any]]], dict[tuple[int, str], dict[str, Any]]]:
    """Return (printed_page -> [entries covering page], (printed_page, start_block) -> entry)."""
    by_page: dict[int, list[dict[str, Any]]] = {}
    by_start: dict[tuple[int, str], dict[str, Any]] = {}
    for gf in sorted(GAZETTEER_DIR.glob("G*.json")):
        gd = json.loads(gf.read_text(encoding="utf-8"))
        for entry in gd.get("entries", []):
            sp = int(entry["start"]["page"])
            ep = int(entry["end"]["page"])
            sb = str(entry["start"].get("block") or "")
            info = {
                "id": entry["id"],
                "name": entry["name"],
                "landestheil": entry.get("landestheil", ""),
                "type": entry.get("type", ""),
                "start_page": sp,
                "end_page": ep,
                "start_block": sb,
            }
            by_start[(sp, sb)] = info
            for p in range(sp, ep + 1):
                by_page.setdefault(p, []).append(info)
    return by_page, by_start


def format_table(block: dict[str, Any]) -> str:
    lines: list[str] = []
    for row in block.get("rows") or []:
        cells = [(c.get("text") or "").replace("\n", " ").strip() for c in row.get("cells") or []]
        while cells and not cells[-1]:
            cells.pop()
        if any(cells):
            lines.append(" | ".join(cells))
    return "\n".join(lines)


def render_page_text(
    page_data: dict[str, Any],
    sec_titles: dict[str, str],
    gaz_by_page: dict[int, list[dict[str, Any]]],
    gaz_by_start: dict[tuple[int, str], dict[str, Any]],
    unit_def: dict[str, Any],
) -> tuple[str, list[str]]:
    """Assemble clean verified edition text with explicit section/place context banner."""
    label = str(page_data.get("label") or page_data.get("slug") or f"scan-{page_data['seq']}")
    sec_path = [sec_titles.get(sid, sid) for sid in (page_data.get("section_path") or [])]
    part = unit_def["part"]
    active_places: list[str] = []

    banner_parts: list[str] = []
    if sec_path:
        banner_parts.append(" > ".join(sec_path))
    else:
        banner_parts.append(unit_def["title"])

    printed_num = int(label) if label.isdigit() else None
    if part == "t2" and printed_num is not None and printed_num in gaz_by_page:
        page_entries = gaz_by_page[printed_num]
        active_places = [e["name"] for e in page_entries]
        first_entry = page_entries[0]
        lt = first_entry["landestheil"] or unit_def["landestheil"]
        if first_entry["start_page"] < printed_num:
            banner_parts.append(
                f"Landestheil: {lt} | Fortsetzung Ortsartikel: {first_entry['name']} "
                f"({first_entry['type']}, S. {first_entry['start_page']}–{first_entry['end_page']})"
            )
        else:
            banner_parts.append(f"Landestheil: {lt}")
        if len(page_entries) > 1 or first_entry["start_page"] == printed_num:
            listed = ", ".join(f"{e['name']} ({e['type']})" for e in page_entries)
            banner_parts.append(f"Ortsartikel auf dieser Seite: {listed}")
    else:
        rh = (page_data.get("running_header") or "").strip()
        if rh:
            banner_parts.append(f"Kolumnentitel: {rh}")

    parts: list[str] = [f"[Kontext: {' | '.join(banner_parts)} | Seite {label}]"]

    for block in page_data.get("blocks") or []:
        btype = block.get("type")
        bid = str(block.get("id") or "")
        if part == "t2" and printed_num is not None and (printed_num, bid) in gaz_by_start:
            ent = gaz_by_start[(printed_num, bid)]
            if btype != "heading":
                parts.append(f"[Ortsartikel: {ent['name']} ({ent['type']}, Landestheil {ent['landestheil']})]")

        if btype in ("heading", "paragraph"):
            txt = (block.get("text") or "").strip()
            if txt:
                parts.append(txt)
        elif btype == "list":
            items = [(it.get("text") or "").strip() for it in block.get("items") or []]
            items = [it for it in items if it]
            if items:
                parts.append("\n".join(items))
        elif btype == "table":
            tbl = format_table(block)
            if tbl:
                parts.append(tbl)

    footnotes = page_data.get("footnotes") or []
    if footnotes:
        fn_lines = []
        for fn in footnotes:
            marker = (fn.get("marker") or "").strip()
            txt = (fn.get("text") or "").strip()
            if txt:
                fn_lines.append(f"Fußnote {marker} {txt}".strip())
        if fn_lines:
            parts.append("\n".join(fn_lines))

    return "\n\n".join(parts).strip(), active_places


def compute_segments(text_positions: list[int], target_size: int = 5) -> list[list[int]]:
    """Split text page positions into balanced 4-5 page segments (avoiding 1-2 page tails)."""
    n = len(text_positions)
    if n == 0:
        return []
    if n <= target_size:
        return [[text_positions[0], text_positions[-1]]]
    n_segs = max(1, round(n / target_size))
    # Keep each segment <= 5 pages where possible
    while (n + n_segs - 1) // n_segs > 5:
        n_segs += 1
    base, rem = divmod(n, n_segs)
    segs: list[list[int]] = []
    idx = 0
    for i in range(n_segs):
        size = base + (1 if i < rem else 0)
        chunk = text_positions[idx : idx + size]
        segs.append([chunk[0], chunk[-1]])
        idx += size
    return segs


def main() -> None:
    # Sanity-check exact coverage of seq 1..856 with zero gaps or overlaps
    covered: list[int] = []
    for u in UNIT_DEFS:
        covered.extend(range(u["seq_start"], u["seq_end"] + 1))
    assert len(covered) == 856, f"Expected 856 pages, got {len(covered)}"
    assert sorted(covered) == list(range(1, 857)), "Unit seq ranges do not partition 1..856 cleanly!"

    sec_titles = load_section_titles()
    gaz_by_page, gaz_by_start = load_gazetteer_index()

    UNITS_DIR.mkdir(parents=True, exist_ok=True)
    RUN_TEXT_DIR.mkdir(parents=True, exist_ok=True)
    (FONS_PROJECT / "analysis").mkdir(parents=True, exist_ok=True)
    (FONS_PROJECT / "package").mkdir(parents=True, exist_ok=True)

    manifest_units: list[dict[str, Any]] = []
    total_text_pages = 0
    total_skip_pages = 0
    total_segments = 0

    for u in UNIT_DEFS:
        uid = u["id"]
        udir = UNITS_DIR / uid
        (udir / "pages").mkdir(parents=True, exist_ok=True)
        proof_dir = RUN_TEXT_DIR / uid / "proof"
        proof_dir.mkdir(parents=True, exist_ok=True)

        explicit_skips = set(u.get("skip_seqs") or [])
        pages_meta: list[dict[str, Any]] = []
        spec_page_overrides: dict[int, dict[str, Any]] = {}
        text_positions: list[int] = []
        manifest_pages: list[dict[str, Any]] = []

        for pos, seq in enumerate(range(u["seq_start"], u["seq_end"] + 1), 1):
            pdata = json.loads((PAGES_DIR / f"{seq:04d}.json").read_text(encoding="utf-8"))
            label = str(pdata.get("label") or pdata.get("slug") or f"scan-{seq}")
            slug = str(pdata.get("slug") or label)
            is_blank = pdata.get("kind") == "blank" or not (pdata.get("blocks") or [])
            is_skip = is_blank or (seq in explicit_skips)

            body_text, active_places = render_page_text(pdata, sec_titles, gaz_by_page, gaz_by_start, u)
            if is_blank:
                body_text = ""

            stem = f"p{pos:03d}_reuss_{seq:04d}_Te"
            md_content = (
                f"---\n"
                f'page_id: "{label}"\n'
                f"seq: {seq}\n"
                f'slug: "{slug}"\n'
                f'part: "{u["part"]}"\n'
                f'landestheil: "{u["landestheil"]}"\n'
                f"---\n\n"
                f"{body_text}\n"
            )
            (udir / "pages" / f"{stem}.md").write_text(md_content, encoding="utf-8")

            pages_meta.append(
                {
                    "position": pos,
                    "pid": label,
                    "sig": f"reuss1870_{u['part']}",
                    "num": seq,
                    "kind": "Te",
                    "category": u["part"],
                    "source_type": "text",
                    "transcript": f"pages/{stem}.md",
                    "image": "",
                    "image_source": "none",
                    "image_size": None,
                    "chars": len(body_text),
                    "tables": sum(1 for b in (pdata.get("blocks") or []) if b.get("type") == "table"),
                    "illegible": 0,
                    "uncertain": 0,
                    "marginalia_truncated": False,
                }
            )

            if is_skip:
                total_skip_pages += 1
                spec_page_overrides[pos] = {
                    "profile": "skip",
                    "role": "empty" if is_blank else "other",
                }
            else:
                total_text_pages += 1
                text_positions.append(pos)
                # Pre-seed proof/pNNN.json so fons natively skips image proofreading
                proof_record = {
                    "position": pos,
                    "page_id": label,
                    "usage": {
                        "model": "preseeded_digital_edition",
                        "input_tokens": 0,
                        "output_tokens": 0,
                        "thinking_tokens": 0,
                    },
                    "mode": "preseeded",
                    "elapsed_s": 0.0,
                    "has_image": False,
                    "result": {
                        "corrections": [],
                        "missing_text": [],
                        "page_quality": "good",
                    },
                    "applied": [],
                    "text": body_text,
                    "corrected": body_text,
                }
                (proof_dir / f"p{pos:03d}.json").write_text(
                    json.dumps(proof_record, ensure_ascii=False, indent=1),
                    encoding="utf-8",
                )

            manifest_pages.append(
                {
                    "position": pos,
                    "anchor": f"p{pos:03d}",
                    "seq": seq,
                    "label": label,
                    "slug": slug,
                    "skipped": is_skip,
                    "chars": len(body_text),
                    "landestheil": u["landestheil"],
                    "active_places": active_places,
                    "edition_url": f"{EDITION_BASE_URL}/seite/{slug}.html",
                }
            )

        unit_record = {
            "id": uid,
            "heft": u["part"],
            "nr": u["landestheil"],
            "title": u["title"],
            "folder": uid,
            "pages": pages_meta,
        }
        (udir / "unit.json").write_text(json.dumps(unit_record, ensure_ascii=False, indent=1), encoding="utf-8")

        segments = compute_segments(text_positions, target_size=5)
        total_segments += len(segments)
        spec_dict: dict[str, Any] = {
            "unit": uid,
            "title": u["title"],
            "summary": u["summary"],
            "default_profile": "text",
            "segments": segments,
        }
        if spec_page_overrides:
            spec_dict["pages"] = spec_page_overrides

        (udir / "spec.yaml").write_text(
            yaml.safe_dump(spec_dict, allow_unicode=True, sort_keys=False, width=120),
            encoding="utf-8",
        )

        manifest_units.append(
            {
                "id": uid,
                "part": u["part"],
                "landestheil": u["landestheil"],
                "title": u["title"],
                "seq_start": u["seq_start"],
                "seq_end": u["seq_end"],
                "n_pages": len(pages_meta),
                "n_text_pages": len(text_positions),
                "n_segments": len(segments),
                "segments": segments,
                "pages": manifest_pages,
            }
        )

    manifest = {
        "total_units": len(manifest_units),
        "total_pages": 856,
        "text_pages": total_text_pages,
        "skipped_pages": total_skip_pages,
        "total_segments": total_segments,
        "units": manifest_units,
    }
    (FONS_PROJECT / "units_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        f"Prepared {len(manifest_units)} units covering 856 pages "
        f"({total_text_pages} text pages pre-seeded, {total_skip_pages} skipped, {total_segments} segments)."
    )


if __name__ == "__main__":
    main()
