# Sistem de Gestiune a Activității unui Service Auto

## Domeniu și scop
Baza de date organizează clienții, autovehiculele, programările, mecanicii, lucrările, piesele și facturile unui service auto. Un client poate deține mai multe autovehicule. Client și Autovehicul sunt tabele separate.

## Obiective
- Evidența clienților și a mașinilor acestora.
- Organizarea programărilor și lucrărilor.
- Evidența mecanicilor și a pieselor utilizate.
- Evidența facturilor și pregătirea rapoartelor.

## Stadiul proiectului
Sunt publicate săptămânile 1–6. Schema conține opt tabele, chei externe, indexuri unice și reguli pentru valorile numerice și statusuri. Documentația include modelul relațional, diagrama, normalizarea și dicționarul de date.

| Săptămâna | Conținut |
| --- | --- |
| 1 | Domeniul și scopul proiectului |
| 2 | Analiza cerințelor |
| 3 | Model relațional și tabele |
| 4 | Constrângeri și indexuri |
| 5 | Normalizare, dicționar de date și diagramă |
| 6 | Validări, teste și documentație Word |

## Rulare
Este necesar Python 3. Nu sunt necesare biblioteci suplimentare pentru această etapă.

Din folderul proiectului:

```bash
python db/creeaza_baza.py
python -m unittest discover -s teste -v
```

Prima comandă creează `db/service_auto.db`. Repetarea comenzii păstrează datele existente. Baza creată este goală; datele fictive sunt introduse numai în testele executate în memorie.

Scripturile SQL se execută în ordinea 01, 02, 03. La fiecare conexiune SQLite trebuie activată opțiunea `PRAGMA foreign_keys = ON`.

## Fișiere
- `db/schema/01_tabele.sql` – crearea celor opt tabele.
- `db/schema/02_constrangeri_indexuri.sql` – indexuri și unicitate.
- `db/schema/03_validari.sql` – reguli pentru inserare și actualizare.
- `db/creeaza_baza.py` – crearea bazei locale.
- `docs/` – analiza, modelul, normalizarea și testarea.
- `teste/test_baza_date.py` – verificările automate.
- [Documentația Word](docs/Documentatie_Service_Auto.docx).

## Etapele următoare
Popularea cu date demonstrative, interogările și rapoartele, aplicația CRUD și componenta AI urmează să fie implementate. Pentru aplicație sunt planificate Python, Flask, HTML și CSS. Totalul facturii și stocul nu se actualizează automat în această etapă.
