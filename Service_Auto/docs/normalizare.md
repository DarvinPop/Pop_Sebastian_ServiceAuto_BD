# Normalizarea bazei de date

## Prima formă normală
Fiecare coloană conține o singură valoare. Clienții, autovehiculele, programările, mecanicii, lucrările, piesele și facturile sunt păstrate în tabele separate. Lista pieselor unei lucrări este reprezentată prin rânduri în PiesaLucrare.

## A doua formă normală
În tabelele cu identificator simplu, atributele depind de identificator. În PiesaLucrare, cheia este formată din id_lucrare și id_piesa. Cantitatea și prețul la utilizare descriu piesa folosită la acea lucrare și depind de întreaga cheie.

## A treia formă normală
Datele clientului nu sunt repetate în Autovehicul. Autovehicul păstrează numai id_client pentru legătura cu proprietarul. Numele mecanicului nu se copiază în Lucrare, iar denumirea piesei nu se copiază în PiesaLucrare.

| Tabel | Dependența principală |
| --- | --- |
| Client | id_client determină nume, prenume, telefon, email |
| Autovehicul | id_autovehicul determină proprietarul și datele mașinii |
| Programare | id_programare determină mașina, data, motivul și statusul |
| Mecanic | id_mecanic determină numele și specializarea |
| Lucrare | id_lucrare determină programarea, mecanicul, descrierea, costul și statusul |
| Piesa | id_piesa determină denumirea, codul, prețul și stocul |
| PiesaLucrare | perechea id_lucrare și id_piesa determină cantitatea și prețul la utilizare |
| Factura | id_factura determină programarea, data, totalul și statusul plății |

Prețul la utilizare este păstrat pentru istoricul lucrării, chiar dacă prețul curent al piesei se schimbă. Totalul facturii reprezintă suma emisă la facturare. Modelul actual nu recalculează automat totalul când se modifică o lucrare. Unicitatea programării în Factura limitează relația la cel mult o factură pe programare.

## Date calculate

Devizele și stocul disponibil se consultă prin vizualizări SQL. Factura păstrează
totalul de la emitere. ProfilVehicul stochează un rezultat de analiză care se
poate recalcula din Programare și din devize.
