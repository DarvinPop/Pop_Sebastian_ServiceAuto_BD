import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestBazaDate(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        for name in ['01_tabele.sql', '02_constrangeri_indexuri.sql', '03_validari.sql']:
            self.db.executescript((ROOT / 'db/schema' / name).read_text(encoding='utf-8'))
        self.db.executescript("""
            INSERT INTO Client VALUES (1, 'Pop', 'Ion', NULL, NULL);
            INSERT INTO Autovehicul VALUES (1, 1, 'Dacia', 'Logan', 2020, 'MM01TST', NULL);
            INSERT INTO Programare VALUES (1, 1, '2026-11-20 09:00', 'Revizie', 'programata');
            INSERT INTO Mecanic VALUES (1, 'Marin', 'Dan', 'Mecanica');
            INSERT INTO Lucrare VALUES (1, 1, 1, 'Schimb filtru', 100, 'in_asteptare');
            INSERT INTO Piesa VALUES (1, 'Filtru', 'F001', 50, 10);
            INSERT INTO PiesaLucrare VALUES (1, 1, 1, 50);
            INSERT INTO Factura VALUES (1, 1, '2026-11-20', 150, 'neplatita');
        """)

    def tearDown(self):
        self.db.close()

    def test_integritate(self):
        self.assertEqual(self.db.execute('PRAGMA integrity_check').fetchone()[0], 'ok')
        self.assertEqual(self.db.execute('PRAGMA foreign_key_check').fetchall(), [])

    def test_client_cu_doua_masini(self):
        self.db.execute("INSERT INTO Autovehicul VALUES (2, 1, 'Ford', 'Focus', 2018, 'MM02TST', NULL)")
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM Client').fetchone()[0], 1)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM Autovehicul WHERE id_client=1').fetchone()[0], 2)

    def test_chei_externe(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO Autovehicul VALUES (2, 99, 'Ford', 'Focus', 2018, 'MM02TST', NULL)")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute('DELETE FROM Client WHERE id_client=1')

    def test_unicitate(self):
        commands = [
            "INSERT INTO Autovehicul VALUES (2, 1, 'Ford', 'Focus', 2018, 'MM01TST', NULL)",
            "INSERT INTO Piesa VALUES (2, 'Alt filtru', 'F001', 60, 5)",
            "INSERT INTO Factura VALUES (2, 1, '2026-11-20', 150, 'neplatita')",
            "INSERT INTO PiesaLucrare VALUES (1, 1, 2, 50)"
        ]
        for sql in commands:
            with self.subTest(sql=sql):
                with self.assertRaises(sqlite3.IntegrityError):
                    self.db.execute(sql)

    def test_validare_insert(self):
        commands = [
            "INSERT INTO Autovehicul VALUES (2, 1, 'Ford', 'Focus', 1800, 'MM02TST', NULL)",
            "INSERT INTO Programare VALUES (2, 1, '2026-11-21 09:00', 'Revizie', 'gresit')",
            "INSERT INTO Lucrare VALUES (2, 1, 1, 'Test', -10, 'in_lucru')",
            "INSERT INTO Piesa VALUES (2, 'Test', 'F002', 20, -1)",
            "INSERT INTO Piesa VALUES (2, 'Test', 'F002', 'abc', 1)",
            "INSERT INTO PiesaLucrare VALUES (1, 1, 0, 20)",
            "INSERT INTO Factura VALUES (2, 1, '2026-11-20', -5, 'neplatita')"
        ]
        for sql in commands:
            with self.subTest(sql=sql):
                with self.assertRaises(sqlite3.IntegrityError):
                    self.db.execute(sql)

    def test_validare_update(self):
        commands = [
            "UPDATE Autovehicul SET an_fabricatie=2020.5 WHERE id_autovehicul=1",
            "UPDATE Programare SET status='gresit' WHERE id_programare=1",
            "UPDATE Lucrare SET cost_manopera=-1 WHERE id_lucrare=1",
            "UPDATE Lucrare SET status='gresit' WHERE id_lucrare=1",
            "UPDATE Piesa SET pret_unitar=-1 WHERE id_piesa=1",
            "UPDATE Piesa SET stoc=1.5 WHERE id_piesa=1",
            "UPDATE PiesaLucrare SET cantitate=1.5 WHERE id_lucrare=1",
            "UPDATE PiesaLucrare SET pret_la_utilizare=-1 WHERE id_lucrare=1",
            "UPDATE Factura SET total=-1 WHERE id_factura=1",
            "UPDATE Factura SET status_plata='gresit' WHERE id_factura=1"
        ]
        for sql in commands:
            with self.subTest(sql=sql):
                with self.assertRaises(sqlite3.IntegrityError):
                    self.db.execute(sql)
        self.assertEqual(self.db.execute('SELECT total FROM Factura').fetchone()[0], 150)

    def test_modificari_valide(self):
        self.db.execute("UPDATE Programare SET status='finalizata' WHERE id_programare=1")
        self.db.execute("UPDATE Lucrare SET status='finalizata', cost_manopera=0 WHERE id_lucrare=1")
        self.db.execute("UPDATE Piesa SET stoc=0, pret_unitar=0 WHERE id_piesa=1")
        self.db.execute("UPDATE Factura SET status_plata='platita' WHERE id_factura=1")
        self.assertEqual(self.db.execute('SELECT status_plata FROM Factura').fetchone()[0], 'platita')

    def test_scripturi_repetabile(self):
        for name in ['01_tabele.sql', '02_constrangeri_indexuri.sql', '03_validari.sql']:
            self.db.executescript((ROOT / 'db/schema' / name).read_text(encoding='utf-8'))
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM Client').fetchone()[0], 1)


if __name__ == '__main__':
    unittest.main()
