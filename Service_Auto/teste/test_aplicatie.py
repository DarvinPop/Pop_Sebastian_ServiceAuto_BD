import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from app import creeaza_app
from db.creeaza_baza import conecteaza
from db.interogari import incarca_interogari
from db.populeaza_demo import populeaza_demo


class TestAplicatie(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.cale = Path(folder.name) / 'test.db'
        self.client = creeaza_app(self.cale).test_client()
        self.db = self.enterContext(closing(conecteaza(self.cale)))

    def trimite(self, cale, **date):
        if 'token' not in date:
            self.client.get('/')
            with self.client.session_transaction() as sesiune:
                date['token'] = sesiune['token']
        return self.client.post(cale, data=date, follow_redirects=True)

    def adauga(self, sectiune, **date):
        raspuns = self.trimite(f'/gestiune/{sectiune}/nou', **date)
        self.assertIn('Înregistrarea a fost salvată.', raspuns.get_data(as_text=True))

    def test_flux_client_masina_factura(self):
        self.adauga('clienti', nume='Test', prenume='Ana')
        self.adauga('masini', id_client=1, marca='Dacia', model='Logan', numar_inmatriculare='test01')
        self.adauga('programari', id_autovehicul=1, data_programare='2026-10-22T10:30',
                    motiv='Revizie', status='finalizata')
        self.adauga('mecanici', nume='Demo', prenume='Radu')
        for _ in range(2):
            self.adauga('lucrari', id_programare=1, id_mecanic=1, descriere='Revizie',
                        cost_manopera=100, status='finalizata')
        self.adauga('piese', denumire='Filtru', cod_piesa='T01', pret_unitar=50, stoc=3)
        self.adauga('piese', denumire='Ulei', cod_piesa='T02', pret_unitar=45, stoc=2)
        self.adauga('consum', id_lucrare=1, id_piesa=1, cantitate=2)
        self.adauga('consum', id_lucrare=1, id_piesa=2, cantitate=1)

        blocat = self.trimite('/gestiune/consum/nou', id_lucrare=2, id_piesa=1, cantitate=2)
        self.assertIn('Stoc disponibil insuficient', blocat.get_data(as_text=True))
        self.assertEqual(self.db.execute('SELECT disponibile FROM V_StocDisponibil WHERE id_piesa=1')
                         .fetchone()[0], 1)

        self.adauga('facturi', id_programare=1, data_emitere='2026-10-22', status_plata='neplatita')
        self.assertEqual(self.db.execute('SELECT total FROM Factura').fetchone()[0], 345)
        raport = '/rapoarte/verificare-facturi'
        self.assertIn(raport, self.client.get('/rapoarte').get_data(as_text=True))
        self.assertNotIn('TEST01', self.client.get(raport).get_data(as_text=True))
        self.assertIn('TEST01', self.client.get(raport + '?toate=1').get_data(as_text=True))
        self.trimite('/gestiune/lucrari/1/editare', id_programare=1, id_mecanic=1,
                     descriere='Revizie', cost_manopera=125, status='finalizata')
        self.assertEqual(self.db.execute('SELECT diferenta FROM V_VerificareFacturi').fetchone()[0], 25)
        self.trimite('/gestiune/lucrari/1/editare', id_programare=1, id_mecanic=1,
                     descriere='Revizie', cost_manopera=100, status='finalizata')
        self.trimite('/gestiune/consum/1-1/editare', cantitate=1)
        self.trimite('/gestiune/consum/1-2/stergere')
        self.trimite('/gestiune/facturi/1/editare', data_emitere='2026-10-22', status_plata='platita')
        self.assertEqual(tuple(self.db.execute('SELECT total, status_plata FROM Factura').fetchone()),
                         (345, 'platita'))
        self.assertEqual(self.db.execute('SELECT total FROM V_DevizProgramare').fetchone()[0], 250)

        self.assertIn('<td>-95.0</td>', self.client.get(raport).get_data(as_text=True))
        self.assertIn('Revizie', self.client.get('/istoric?numar=test01').get_data(as_text=True))
        protejat = self.trimite('/gestiune/clienti/1/stergere')
        self.assertIn('Ștergerea a fost blocată', protejat.get_data(as_text=True))

    def test_demo_interogari_si_profiluri(self):
        self.assertTrue(populeaza_demo(self.db))
        self.assertFalse(populeaza_demo(self.db))
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM Client').fetchone()[0], 30)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM Autovehicul').fetchone()[0], 40)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM Programare').fetchone()[0], 80)
        self.assertEqual(self.db.execute('PRAGMA foreign_key_check').fetchall(), [])
        self.assertEqual(len(incarca_interogari()), 24)
        for index in range(1, 25):
            with self.subTest(raport=index):
                raspuns = self.client.get(f'/rapoarte/{index}')
                self.assertEqual(raspuns.status_code, 200)
                self.assertIn('<tbody>', raspuns.get_data(as_text=True))
        self.assertEqual(self.client.post('/profiluri').status_code, 400)
        rezultat = self.trimite('/profiluri')
        self.assertIn('30 mașini', rezultat.get_data(as_text=True))
        self.assertEqual(self.db.execute('SELECT COUNT(DISTINCT profil) FROM ProfilVehicul')
                         .fetchone()[0], 3)

    def test_pastreaza_datele_unei_baze_existente(self):
        self.adauga('clienti', nume='Test', prenume='Existent')
        with self.assertRaises(ValueError):
            populeaza_demo(self.db)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM Client').fetchone()[0], 1)
        creeaza_app(self.cale)
        self.assertEqual(self.db.execute('SELECT nume FROM Client').fetchone()[0], 'Test')
