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

## Civilná technika

Vyhľadávanie vo Wikidata sa zameriava na bagre, nakladače a rýpadlo-nakladače.
Prijíma len kandidátov zo zoznamu civilných modelových radov v civil.py.
Nové rady pridávaj spolu s testom. Kandidáti ani celkové rozmery
z Wikidata nie sú potvrdené prepravné údaje.

Vojenský referenčný súbor je mimo zostavenia. Staršie zostavenia zostávajú v histórii.

## Zoznam modelov na kontrolu

civil-models.csv obsahuje iba identifikátory a odkazy na katalógy. Pri zostavení sa spoja
s kandidátmi z discovery.json podľa výrobcu a modelu. Prednosť má odkaz na katalóg.
Odkazy sa automaticky nesťahujú. Stav review_measurements znamená prítomnosť aspoň
jedného prepravného údaja pri modeli. Úplnosť sa kontroluje samostatne pre každú
konfiguráciu v quality-report.json. Celková dĺžka nemusí byť prepravná dĺžka.

    SELECT * FROM civil_review_queue ORDER BY manufacturer, model;
