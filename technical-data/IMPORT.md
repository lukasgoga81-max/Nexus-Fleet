# Technický katalóg 2.0

V adresári technical-data spusti s Pythonom 3.12 a nástrojom pdftotext

    python -m unittest discover
    python download.py && python extract.py && python collector.py && python quality.py

## Vlastné meranie

Do lokálneho sources.json pridaj zdroj company://vahy s výrobcom označeným názvom firmy,
stavom permission_status approved a konkrétnym dokladom v permission_evidence.
Skopíruj field-template.csv do incoming/merania.csv. Príklad formátu (fiktívny údaj)

    company://vahy;Test;X;V1;bager;bez lyžice;vážny lístok 001;1;riadok 1;transport_mass;24,5;t;,

Každý údaj má vlastný riadok. Použi názvy z parameters.json. Desatinný oddeľovač je predvolene bodka.
Súkromné merania, doklady, databázu ani dokumenty neodosielaj do repozitára.

## Dokumenty

Do poľa v documents.json pridaj položku až po schválení zdroja v sources.json.
Vzor lokálneho dokumentu v documents/test.html

    {"source_url":"company://vahy","file":"test.html","manufacturer":"Test","model":"X",
     "variant":"V1","category":"bager","configuration":"bez lyžice","revision":"R1","decimal":","}

Pre online dokument doplň document_url na rovnakom HTTPS serveri ako schválený zdroj.
Pri tabuľke HTML s názvom parametra v prvom stĺpci a jednotkou v každej bunke použi
napríklad "columns":[{"configuration":"A"},{"configuration":"B"}] podľa poradia stĺpcov.
PDF vyžaduje textovú vrstvu a jeden údaj s jednotkou na riadok.
Skontroluj označenia v extract.py a význam pojmov v každej revízii.

Merania sú čakajúce na kontrolu. Rozdielne hodnoty zostávajú v reporte ako konflikt.
Nová revízia neruší starú. Pri opakovaní zachovaj catalog.sqlite a adresár documents
pre históriu a podmienené HTTP požiadavky. GitHub Actions zostavuje nový katalóg
z dostupných vstupov pri každom behu. Výstup je v artefakte technical-catalog.

## Referenčné údaje mimo civilného katalógu

tb2023.csv je jednorazový výber číselných údajov z TB 55-46-1, 1. februára 2023,
príloha D, strany D-24, D-66, D-69 a D-106. Zdroj a revíziu ukladá references.py.
Titulná strana uvádza neobmedzenú distribúciu. Ide o vojenské konfigurácie.
Označenie modelu nepreukazuje zhodu so sériovým civilným strojom.
Prepis z textovej vrstvy PDF vyžaduje kontrolu podľa vytlačenej strany a LIN-indexu.
Výber vynecháva opakované kombinácie modelu, rozmerov a hmotnosti.
Nie je úplným zoznamom variantov. Pri prepočte na mm a kg sa zaokrúhľuje na celé čísla.
Pôvodné palce a libry zostávajú v databáze. OPERATIONAL označuje prevádzkový stav.
Záznamy sú len na porovnanie, nepoužívajú sa na plánovanie nakládky.

    SELECT * FROM reference_candidates ORDER BY category,model,lin_index;
