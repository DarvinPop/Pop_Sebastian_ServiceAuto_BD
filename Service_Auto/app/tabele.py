from dataclasses import dataclass


@dataclass(frozen=True)
class Camp:
    nume: str
    eticheta: str
    tip: str = 'text'
    obligatoriu: bool = True
    referinta: str = ''
    optiuni: tuple = ()
    minim: int = 0


@dataclass(frozen=True)
class Tabel:
    nume: str
    titlu: str
    chei: tuple
    campuri: tuple
    extra: tuple = ()


STATUSURI = {
    'programata': 'Programată', 'confirmata': 'Confirmată', 'in_desfasurare': 'În desfășurare',
    'finalizata': 'Finalizată', 'anulata': 'Anulată', 'in_asteptare': 'În așteptare',
    'in_lucru': 'În lucru', 'neplatita': 'Neplătită', 'partiala': 'Parțială', 'platita': 'Plătită',
}

TABELE = {
    'clienti': Tabel('Client', 'Clienți', ('id_client',), (
        Camp('nume', 'Nume'), Camp('prenume', 'Prenume'),
        Camp('telefon', 'Telefon', 'tel', False), Camp('email', 'E-mail', 'email', False),
    )),
    'masini': Tabel('Autovehicul', 'Mașini', ('id_autovehicul',), (
        Camp('id_client', 'Proprietar', referinta='Client'), Camp('marca', 'Marcă'),
        Camp('model', 'Model'), Camp('an_fabricatie', 'An de fabricație', 'integer', False, minim=1886),
        Camp('numar_inmatriculare', 'Număr de înmatriculare'),
        Camp('serie_sasiu', 'Serie de șasiu', obligatoriu=False),
    )),
    'programari': Tabel('Programare', 'Programări', ('id_programare',), (
        Camp('id_autovehicul', 'Mașină', referinta='Autovehicul'),
        Camp('data_programare', 'Dată și oră', 'datetime-local'), Camp('motiv', 'Motiv'),
        Camp('status', 'Stare', optiuni=('programata', 'confirmata', 'in_desfasurare', 'finalizata', 'anulata')),
    ), (('deviz', 'Deviz (lei)'),)),
    'mecanici': Tabel('Mecanic', 'Mecanici', ('id_mecanic',), (
        Camp('nume', 'Nume'), Camp('prenume', 'Prenume'),
        Camp('specializare', 'Specializare', obligatoriu=False),
    )),
    'lucrari': Tabel('Lucrare', 'Lucrări', ('id_lucrare',), (
        Camp('id_programare', 'Programare', referinta='Programare'),
        Camp('id_mecanic', 'Mecanic', referinta='Mecanic'), Camp('descriere', 'Descriere'),
        Camp('cost_manopera', 'Manoperă (lei)', 'decimal'),
        Camp('status', 'Stare', optiuni=('in_asteptare', 'in_lucru', 'finalizata', 'anulata')),
    )),
    'piese': Tabel('Piesa', 'Piese', ('id_piesa',), (
        Camp('denumire', 'Denumire'), Camp('cod_piesa', 'Cod piesă'),
        Camp('pret_unitar', 'Preț (lei)', 'decimal'), Camp('stoc', 'Stoc înregistrat', 'integer'),
    ), (('disponibile', 'Disponibile'),)),
    'consum': Tabel('PiesaLucrare', 'Piese pe lucrări', ('id_lucrare', 'id_piesa'), (
        Camp('id_lucrare', 'Lucrare', referinta='Lucrare'),
        Camp('id_piesa', 'Piesă', referinta='Piesa'), Camp('cantitate', 'Cantitate', 'integer', minim=1),
    ), (('pret_la_utilizare', 'Preț la utilizare (lei)'),)),
    'facturi': Tabel('Factura', 'Facturi', ('id_factura',), (
        Camp('id_programare', 'Programare', referinta='Programare'),
        Camp('data_emitere', 'Data emiterii', 'date'),
        Camp('status_plata', 'Starea plății', optiuni=('neplatita', 'partiala', 'platita')),
    ), (('total', 'Total emis (lei)'),)),
}

REFERINTE = {
    'Client': "SELECT id_client, nume || ' ' || prenume FROM Client ORDER BY nume, prenume",
    'Autovehicul': "SELECT id_autovehicul, numar_inmatriculare || ' · ' || marca || ' ' || model "
                   "FROM Autovehicul ORDER BY numar_inmatriculare",
    'Mecanic': "SELECT id_mecanic, nume || ' ' || prenume FROM Mecanic ORDER BY nume, prenume",
    'Programare': "SELECT id_programare, '#' || id_programare || ' · ' || numar_inmatriculare "
                  "|| ' · ' || data_programare FROM V_IstoricAuto ORDER BY data_programare DESC",
    'Lucrare': "SELECT id_lucrare, '#' || id_lucrare || ' · ' || descriere FROM Lucrare ORDER BY id_lucrare DESC",
    'Piesa': "SELECT id_piesa, cod_piesa || ' · ' || denumire FROM Piesa ORDER BY cod_piesa",
}
