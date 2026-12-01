from contextlib import closing
from datetime import datetime, timedelta
from random import Random

from db.creeaza_baza import BAZA_DEMO, FOLDER, conecteaza, initializeaza


def populeaza_demo(conexiune):
    aleator = Random(42)
    with conexiune:
        conexiune.execute('BEGIN IMMEDIATE')
        conexiune.execute('CREATE TABLE IF NOT EXISTS ImportDemo (id INTEGER PRIMARY KEY)')
        if conexiune.execute('SELECT 1 FROM ImportDemo WHERE id = 1').fetchone():
            return False
        if conexiune.execute('SELECT 1 FROM Client UNION ALL SELECT 1 FROM Mecanic '
                            'UNION ALL SELECT 1 FROM Piesa LIMIT 1').fetchone():
            raise ValueError('Importul demonstrativ necesită o bază goală.')
        catalog = (FOLDER / 'seed/01_catalog.sql').read_text(encoding='utf-8')
        for instructiune in catalog.split(';'):
            if instructiune.strip():
                conexiune.execute(instructiune)
        conexiune.executemany(
            'INSERT INTO Client VALUES (?, ?, ?, ?, ?)',
            [(i, f'Demo {i:02}', ['Ana', 'Mihai', 'Ioana', 'Vlad'][i % 4], None,
              f'client{i}@example.invalid') for i in range(1, 31)]
        )
        modele = [('Dacia', 'Logan'), ('Ford', 'Focus'), ('Renault', 'Clio'),
                  ('Toyota', 'Corolla'), ('Skoda', 'Octavia'), ('Alfa Romeo', 'Stelvio')]
        conexiune.executemany(
            'INSERT INTO Autovehicul VALUES (?, ?, ?, ?, ?, ?, ?)',
            [(i, (i - 1) % 28 + 1, *modele[i % len(modele)], 2010 + i % 16,
              f'DEMO{i:03}', f'DEMO{i:013}') for i in range(1, 41)]
        )
        motive = ['Revizie periodică', 'Verificare frâne', 'Verificare electrică',
                  'Înlocuire filtru', 'Verificare suspensie']
        stare = ['finalizata'] * 5 + ['confirmata', 'programata', 'anulata', 'in_desfasurare']
        for i in range(1, 81):
            vehicul = i if i <= 36 else aleator.randint(1, 36)
            data = datetime(2026, 8, 3, 9) + timedelta(days=i, hours=i % 6)
            motiv = motive[i % len(motive)]
            status = stare[i % len(stare)]
            conexiune.execute(
                'INSERT INTO Programare VALUES (?, ?, ?, ?, ?)',
                (i, vehicul, data.strftime('%Y-%m-%d %H:%M'), motiv, status)
            )
            if status not in ('finalizata', 'in_desfasurare'):
                continue
            for j in range(1 + (i % 4 == 0)):
                cost = aleator.choice([70, 125, 190, 340, 580]) + 35 * j
                lucrare = conexiune.execute(
                    'INSERT INTO Lucrare (id_programare, id_mecanic, descriere, cost_manopera, status) '
                    'VALUES (?, ?, ?, ?, ?)',
                    (i, (i + j) % 5 + 1, motiv, cost,
                     'finalizata' if status == 'finalizata' else 'in_lucru')
                ).lastrowid
                piesa = (i + j) % 10 + 1
                conexiune.execute(
                    'INSERT INTO PiesaLucrare SELECT ?, id_piesa, ?, pret_unitar '
                    'FROM Piesa WHERE id_piesa = ?', (lucrare, 1 + i % 2, piesa)
                )
            if status == 'finalizata' and i % 10:
                conexiune.execute(
                    'INSERT INTO Factura (id_programare, data_emitere, total, status_plata) '
                    'SELECT id_programare, ?, total, ? FROM V_DevizProgramare WHERE id_programare = ?',
                    (data.date().isoformat(), ['platita', 'neplatita', 'partiala', 'platita'][i % 4], i)
                )
        conexiune.execute('INSERT INTO ImportDemo VALUES (1)')
    return True


def pregateste_demo():
    with closing(conecteaza(BAZA_DEMO)) as db:
        initializeaza(db)
        return populeaza_demo(db)


if __name__ == '__main__':
    rezultat = pregateste_demo()
    print('Date demonstrative adăugate.' if rezultat else 'Datele demonstrative există deja.')
    print(BAZA_DEMO)
