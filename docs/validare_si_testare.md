# Validare și testare

Scriptul 03_validari.sql adaugă reguli pentru INSERT și UPDATE prin triggere simple. Astfel pot fi păstrate tabelele existente. Regulile sunt active și când datele sunt modificate direct prin SQL.

Sunt respinse costurile și prețurile negative, valorile text în câmpurile numerice verificate, stocurile negative sau fracționare, cantitățile nule, negative sau fracționare și statusurile necunoscute. Anul fabricării este opțional, dar trebuie să fie un întreg între 1886 și 2100 dacă este completat.

Câmpurile NOT NULL rămân controlate de schema inițială. Cheile externe se activează prin PRAGMA foreign_keys = ON la fiecare conexiune. Indexurile unice verifică numărul de înmatriculare, seria de șasiu, codul piesei și factura unică pe programare.

## Rulare
Din folderul proiectului:

```bash
python -m unittest discover -s teste -v
```

Testele folosesc o bază de date temporară în memorie și date fictive. Nu modifică baza utilizatorului. Sunt verificate opt cazuri: integritatea bazei, un client cu două mașini, cheile externe, unicitatea, validarea la inserare, validarea la actualizare, modificările acceptate și repetarea scripturilor.

## Limitele etapei
Triggerele se aplică operațiilor viitoare. Ele nu repară înregistrări invalide care existau înainte de instalare. Data este păstrată ca TEXT și nu este validată ca dată calendaristică. Stocul nu se scade automat când se utilizează o piesă. Totalul facturii nu se calculează automat. Aceste operații vor fi tratate la dezvoltarea aplicației.
