# Validare și testare

Scriptul `03_validari.sql` aplică reguli la inserare și actualizare pentru
statusuri, an de fabricație, prețuri, sume, cantități și stoc. Scriptul
`04_gestiune_stoc.sql` verifică dacă o piesă poate fi alocată. Cheile externe
sunt activate la fiecare conexiune. Formularul verifică și formatul
calendaristic al datelor.

```bash
python -m unittest discover -s teste -v
```

| Teste | Ce verifică |
| --- | --- |
| `test_baza_date.py` | Integritate, mai multe mașini per client, chei externe, unicitate, validări și repetarea scripturilor |
| `test_aplicatie.py` | Fluxul client–mașină–factură, limitarea stocului, devizul după modificarea pieselor, istoricul și ștergerea protejată |
| `test_aplicatie.py` | Importul demo repetat, cele 24 de rapoarte, protecția formularelor și salvarea profilurilor K-means |
| `test_aplicatie.py` | Păstrarea bazei utilizatorului și refuzul populării demo peste date existente |

Testele folosesc date fictive și baze temporare. Comanda trebuie rulată din
rădăcina proiectului după instalarea dependențelor.
