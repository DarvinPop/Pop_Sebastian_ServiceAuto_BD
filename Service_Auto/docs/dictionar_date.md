# Dicționar de date

PK înseamnă cheie primară, FK înseamnă cheie externă. TEXT păstrează text, INTEGER numere întregi, iar REAL valori numerice cu zecimale. Datele se introduc în format ISO 8601.

Regulile de mai jos sunt completate de scriptul 03_validari.sql din săptămâna 6. Unicitatea este definită în 02_constrangeri_indexuri.sql.

## Client

| Coloană | Tip | Obligatoriu | Cheie sau valoare implicită |
| --- | --- | --- | --- |
| id_client | INTEGER | Da | PK |
| nume | TEXT | Da | — |
| prenume | TEXT | Da | — |
| telefon | TEXT | Nu | — |
| email | TEXT | Nu | — |

## Autovehicul

| Coloană | Tip | Obligatoriu | Cheie sau valoare implicită |
| --- | --- | --- | --- |
| id_autovehicul | INTEGER | Da | PK |
| id_client | INTEGER | Da | FK → Client.id_client |
| marca | TEXT | Da | — |
| model | TEXT | Da | — |
| an_fabricatie | INTEGER | Nu | — |
| numar_inmatriculare | TEXT | Da | — |
| serie_sasiu | TEXT | Nu | — |

## Programare

| Coloană | Tip | Obligatoriu | Cheie sau valoare implicită |
| --- | --- | --- | --- |
| id_programare | INTEGER | Da | PK |
| id_autovehicul | INTEGER | Da | FK → Autovehicul.id_autovehicul |
| data_programare | TEXT | Da | — |
| motiv | TEXT | Da | — |
| status | TEXT | Da | implicit 'programata' |

## Mecanic

| Coloană | Tip | Obligatoriu | Cheie sau valoare implicită |
| --- | --- | --- | --- |
| id_mecanic | INTEGER | Da | PK |
| nume | TEXT | Da | — |
| prenume | TEXT | Da | — |
| specializare | TEXT | Nu | — |

## Lucrare

| Coloană | Tip | Obligatoriu | Cheie sau valoare implicită |
| --- | --- | --- | --- |
| id_lucrare | INTEGER | Da | PK |
| id_programare | INTEGER | Da | FK → Programare.id_programare |
| id_mecanic | INTEGER | Da | FK → Mecanic.id_mecanic |
| descriere | TEXT | Da | — |
| cost_manopera | REAL | Da | implicit 0 |
| status | TEXT | Da | implicit 'in_asteptare' |

## Piesa

| Coloană | Tip | Obligatoriu | Cheie sau valoare implicită |
| --- | --- | --- | --- |
| id_piesa | INTEGER | Da | PK |
| denumire | TEXT | Da | — |
| cod_piesa | TEXT | Da | — |
| pret_unitar | REAL | Da | — |
| stoc | INTEGER | Da | implicit 0 |

## PiesaLucrare

| Coloană | Tip | Obligatoriu | Cheie sau valoare implicită |
| --- | --- | --- | --- |
| id_lucrare | INTEGER | Da | PK; FK → Lucrare.id_lucrare |
| id_piesa | INTEGER | Da | PK; FK → Piesa.id_piesa |
| cantitate | INTEGER | Da | — |
| pret_la_utilizare | REAL | Da | — |

## Factura

| Coloană | Tip | Obligatoriu | Cheie sau valoare implicită |
| --- | --- | --- | --- |
| id_factura | INTEGER | Da | PK |
| id_programare | INTEGER | Da | FK → Programare.id_programare |
| data_emitere | TEXT | Da | — |
| total | REAL | Da | — |
| status_plata | TEXT | Da | implicit 'neplatita' |

## Reguli suplimentare

Numărul de înmatriculare, seria de șasiu și codul piesei sunt unice. Seria de șasiu poate lipsi și se introduce ca NULL. Costurile, prețurile, stocul și totalul facturii nu pot fi negative. Cantitatea utilizată este un întreg strict pozitiv. Anul, când este completat, este un întreg între 1886 și 2100.

Status Programare: programata, confirmata, in_desfasurare, finalizata, anulata. Status Lucrare: in_asteptare, in_lucru, finalizata, anulata. Status Factura: neplatita, partiala, platita. Statusul partiala este doar o etichetă; plățile parțiale nu sunt gestionate printr-un tabel separat în această etapă.

SQLite nu are un tip monetar exact. REAL este suficient pentru demonstrația de laborator; o aplicație financiară ar putea păstra sumele în bani întregi.

## ProfilVehicul

Tabelul păstrează ultimul rezultat al grupării K-means. Se regenerează la cerere
și conține câte un rând pentru fiecare autovehicul inclus în calcul.

| Coloană | Tip | Rol |
| --- | --- | --- |
| id_autovehicul | INTEGER | Cheie primară și cheie externă către Autovehicul |
| profil | TEXT | Eticheta grupului, după costul mediu |
| numar_programari | INTEGER | Numărul vizitelor cu statusul finalizata |
| cost_mediu | REAL | Media devizelor vizitelor finalizate |
