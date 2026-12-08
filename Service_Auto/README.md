# Sistem de gestiune a unui service auto

Proiect pentru disciplina Proiectarea bazelor de date. Aplicația gestionează clienții, mașinile, programările, mecanicii, lucrările, piesele și facturile. Un client poate avea mai multe autovehicule, înregistrate separat.

## Pornire în VS Code

Deschide folderul `Service_Auto` sau folderul care îl conține. După ce ai pregătit mediul `.venv` și ai instalat dependențele, alege **Run and Debug → Service Auto (demo)** și apasă **F5**.

## Pornire din terminal

Pentru pregătire și pornire manuală, folosește Python 3.12 și rulează comenzile din folderul `Service_Auto`. Dacă mediul `.venv` există deja, sari peste prima comandă.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe .\app\__main__.py --demo
```

Deschide [http://127.0.0.1:5000](http://127.0.0.1:5000) și lasă terminalul pornit. Dacă ai instalat Python fără comanda `py`, folosește `python -m venv .venv` la primul pas. Pe Linux și macOS folosește `python3` la primul pas și `.venv/bin/python` pentru celelalte comenzi.

Pornirea acceptă și `python -m app --demo` din rădăcina proiectului. Pentru o bază goală, pornește fără `--demo`, folosind Python din mediul virtual. Aplicația creează automat `db/service_auto.db` dacă lipsește și păstrează datele existente. Modul `--demo` folosește `db/service_auto_demo.db`, cu 30 de clienți, 40 de mașini și 80 de programări fictive. Pornirea pregătește automat datele demo și păstrează înregistrările la rulările ulterioare. Opțiunea `--port 5001` schimbă portul local dacă 5000 este ocupat.

## Demonstrație

1. Adaugă un client și apoi o mașină pe numele lui din secțiunea **Mașini**.
2. Creează o programare. Adaugă o lucrare, un mecanic și piesele folosite. Verifică devizul din **Programări** și cantitatea disponibilă din **Piese**.
3. Emite factura din **Facturi**. Totalul se preia din deviz și rămâne suma de la emitere. În **Rapoarte → Verifică diferențele dintre facturi și devize**, compară factura cu devizul curent. De exemplu, o factură emisă la 345 lei și un deviz redus ulterior la 250 lei apar cu diferența de −95 lei. Opțiunea **Arată toate facturile** include și diferențele zero.
4. Deschide istoricul unei mașini din lista **Mașini** sau consultă cele 24 de rapoarte din **Rapoarte**.
5. În baza demo, deschide **Profiluri AI** și apasă **Calculează profilurile**. K-means grupează mașinile după numărul vizitelor finalizate și costul mediu al devizului. Rezultatele sunt salvate în SQLite la fiecare calcul.

Pentru lucrul cu baza direct, folosește `python db/creeaza_baza.py`. Comanda `python -m db.interogari` rulează toate cele 24 de interogări pe baza demo. Pentru teste, rulează `.venv\Scripts\python.exe -m unittest discover -s teste -v` din folderul proiectului.

## Reguli de gestiune

- Cheile externe protejează legăturile dintre tabele. Ștergerea unei înregistrări cu date dependente este blocată.
- Prețul unei piese este preluat din catalog la alocare și păstrat în lucrare. Devizul adună manopera și prețurile pieselor pentru lucrările active sau finalizate.
- Stocul disponibil este stocul înregistrat minus cantitatea alocată pe lucrări. Eliminarea unei alocări eliberează cantitatea. Pentru o bază veche în care piesele consumate au fost deja scăzute manual din `Piesa.stoc`, adaugă acele cantități la stocul înregistrat înainte de a folosi raportul de disponibilitate.
- Starea „Parțială” marchează o factură achitată parțial. Rapoartele de încasări includ facturile plătite integral, deoarece modelul nu stochează tranșele.
- Aplicația și baza de date rulează local. Site-ul se deschide la adresa de mai sus cât timp rulează Flask.

## Predare

- [Documentația Word](docs/Documentatie_Service_Auto.docx)
- [Prezentarea PowerPoint](docs/Prezentare_Service_Auto.pptx)
- [Diagrama relațiilor](docs/diagrams/model_er.md)
- [Schema SQLite](db/schema) · [Vizualizările](db/views) · [Interogările SQL](db/queries/01_interogari.sql)
- [Etapele proiectului](CHANGELOG.md)
