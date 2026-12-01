# Model conceptual

Fiecare entitate este reprezentată separat. Cheile externe realizează legăturile dintre tabele.

```mermaid
erDiagram
    Client ||--o{ Autovehicul : detine
    Autovehicul ||--o{ Programare : are
    Programare ||--o{ Lucrare : include
    Mecanic ||--o{ Lucrare : executa
    Lucrare ||--o{ PiesaLucrare : foloseste
    Piesa ||--o{ PiesaLucrare : apare
    Programare ||--o| Factura : are
    Autovehicul ||--o| ProfilVehicul : are
```

PiesaLucrare este un tabel asociativ cu cheia primară compusă din id_lucrare și id_piesa. O programare poate avea mai multe lucrări și cel mult o factură.

ProfilVehicul păstrează rezultatul calculat pentru o mașină și este asociat
opțional cu Autovehicul.
