import hmac
import math
import secrets
import sqlite3
from datetime import date, datetime
from pathlib import Path

from flask import (
    Flask, abort, flash, g, redirect, render_template, request, session, url_for,
)

from app.profiluri import actualizeaza_profiluri
from app.tabele import REFERINTE, STATUSURI, TABELE
from db.creeaza_baza import BAZA, conecteaza, creeaza_baza
from db.interogari import incarca_interogari


def citeste_valoare(camp, valoare):
    if not valoare and not camp.obligatoriu:
        return None
    if not valoare:
        raise ValueError(f'Completează câmpul „{camp.eticheta}”.')
    try:
        if camp.referinta or camp.tip == 'integer':
            numar = int(valoare)
            if not camp.minim <= numar < 2**63:
                raise ValueError
            return numar
        if camp.tip == 'decimal':
            numar = float(valoare)
            if not math.isfinite(numar) or not 0 <= numar <= 1_000_000_000:
                raise ValueError
            return round(numar, 2)
        if camp.tip == 'date':
            return date.fromisoformat(valoare).isoformat()
        if camp.tip == 'datetime-local':
            moment = datetime.fromisoformat(valoare)
            if 'T' not in valoare or moment.tzinfo or moment.microsecond:
                raise ValueError
            return moment.isoformat(sep=' ', timespec='seconds' if moment.second else 'minutes')
        if camp.optiuni and valoare not in camp.optiuni:
            raise ValueError
        if camp.nume in ('numar_inmatriculare', 'serie_sasiu', 'cod_piesa'):
            return valoare.upper()
        return valoare
    except ValueError:
        raise ValueError(f'Verifică valoarea din „{camp.eticheta}”.') from None


def creeaza_app(cale_baza=BAZA):
    cale_baza = Path(cale_baza).resolve()
    creeaza_baza(cale_baza)
    app = Flask(__name__)
    app.secret_key = secrets.token_hex(32)
    app.config['MAX_CONTENT_LENGTH'] = 64 * 1024
    interogari = incarca_interogari()

    def conexiune():
        if 'db' not in g:
            g.db = conecteaza(cale_baza)
        return g.db

    @app.teardown_appcontext
    def inchide_conexiunea(eroare):
        db = g.pop('db', None)
        if db is not None:
            db.close()

    @app.before_request
    def verifica_formularul():
        if request.method == 'POST':
            token = session.get('token', '')
            trimis = request.form.get('token', '')
            if not token or not trimis.isascii() or not hmac.compare_digest(token, trimis):
                abort(400, 'Formularul a expirat. Reîncarcă pagina și încearcă din nou.')

    @app.context_processor
    def date_pagini():
        if 'token' not in session:
            session['token'] = secrets.token_hex(24)
        return {'tabele': TABELE, 'statusuri': STATUSURI, 'token': session['token']}

    def tabel_pentru(sectiune):
        tabel = TABELE.get(sectiune)
        if tabel is None:
            abort(404)
        return tabel

    def filtru_cheie(tabel, identificator):
        valori = identificator.split('-')
        if len(valori) != len(tabel.chei) or any(
            not v.isascii() or not v.isdigit() or len(v) > 19 or int(v) >= 2**63 for v in valori
        ):
            abort(404)
        conditie = ' AND '.join(f'{cheie} = ?' for cheie in tabel.chei)
        return conditie, tuple(int(v) for v in valori)

    def optiuni_referinte(tabel):
        return {camp.nume: dict(conexiune().execute(REFERINTE[camp.referinta]).fetchall())
                for camp in tabel.campuri if camp.referinta}

    @app.get('/')
    def index():
        db = conexiune()
        valori = [
            ('Clienți', 'clienti', db.execute('SELECT COUNT(*) FROM Client').fetchone()[0]),
            ('Mașini', 'masini', db.execute('SELECT COUNT(*) FROM Autovehicul').fetchone()[0]),
            ('Programări active', 'programari', db.execute(
                "SELECT COUNT(*) FROM Programare WHERE status IN ('programata','confirmata','in_desfasurare')"
            ).fetchone()[0]),
            ('Facturi', 'facturi', db.execute('SELECT COUNT(*) FROM Factura').fetchone()[0]),
        ]
        urmatoarele = db.execute("""
            SELECT * FROM V_IstoricAuto WHERE status IN ('programata','confirmata','in_desfasurare')
            ORDER BY data_programare LIMIT 6
        """).fetchall()
        return render_template('index.html', valori=valori, urmatoarele=urmatoarele,
                               baza=cale_baza.name)

    @app.get('/gestiune/<sectiune>')
    def lista(sectiune):
        tabel = tabel_pentru(sectiune)
        surse_speciale = {
            'piese': 'SELECT p.*, s.disponibile FROM Piesa p JOIN V_StocDisponibil s USING(id_piesa)',
            'programari': 'SELECT p.*, d.total AS deviz FROM Programare p '
                          'JOIN V_DevizProgramare d USING(id_programare)',
        }
        sql = surse_speciale.get(sectiune, f'SELECT * FROM {tabel.nume}')
        ordine = ', '.join(tabel.chei)
        randuri = conexiune().execute(f'{sql} ORDER BY {ordine}').fetchall()
        cauta = request.args.get('q', '').strip().casefold()
        referinte = optiuni_referinte(tabel)
        intrari = []
        for rand in randuri:
            celule = []
            for camp in tabel.campuri:
                valoare = rand[camp.nume]
                if camp.referinta:
                    valoare = referinte[camp.nume].get(valoare, valoare)
                elif camp.optiuni:
                    valoare = STATUSURI.get(valoare, valoare)
                celule.append(valoare)
            celule.extend(rand[nume] for nume, _ in tabel.extra)
            if not cauta or any(cauta in str(v).casefold() for v in celule if v is not None):
                intrari.append(('-'.join(str(rand[k]) for k in tabel.chei), celule, rand))
        return render_template('lista.html', tabel=tabel, sectiune=sectiune, intrari=intrari)

    @app.route('/gestiune/<sectiune>/nou', methods=['GET', 'POST'])
    @app.route('/gestiune/<sectiune>/<identificator>/editare', methods=['GET', 'POST'])
    def formular(sectiune, identificator=None):
        tabel = tabel_pentru(sectiune)
        db = conexiune()
        valori = {}
        fixe = set()
        if identificator is not None:
            conditie, cheie = filtru_cheie(tabel, identificator)
            rand = db.execute(f'SELECT * FROM {tabel.nume} WHERE {conditie}', cheie).fetchone()
            if rand is None:
                abort(404)
            valori = dict(rand)
            fixe = set(tabel.chei)
            if sectiune == 'facturi':
                fixe.add('id_programare')
        campuri = [camp for camp in tabel.campuri if camp.nume not in fixe]

        if request.method == 'POST':
            valori.update({camp.nume: request.form.get(camp.nume, '').strip() for camp in campuri})
            try:
                date_formular = {camp.nume: citeste_valoare(camp, valori[camp.nume]) for camp in campuri}
                with db:
                    db.execute('BEGIN IMMEDIATE')
                    if identificator is not None:
                        coloane = ', '.join(f'{nume} = ?' for nume in date_formular)
                        rezultat = db.execute(f'UPDATE {tabel.nume} SET {coloane} WHERE {conditie}',
                                             (*date_formular.values(), *cheie))
                        if rezultat.rowcount == 0:
                            abort(404)
                    else:
                        if sectiune == 'facturi':
                            deviz = db.execute('SELECT total FROM V_DevizProgramare WHERE id_programare = ?',
                                               (date_formular['id_programare'],)).fetchone()
                            if deviz is None:
                                raise ValueError('Alege o programare existentă.')
                            date_formular['total'] = deviz['total']
                        if sectiune == 'consum':
                            piesa = db.execute('SELECT pret_unitar FROM Piesa WHERE id_piesa = ?',
                                               (date_formular['id_piesa'],)).fetchone()
                            if piesa is None:
                                raise ValueError('Alege o piesă existentă.')
                            date_formular['pret_la_utilizare'] = piesa['pret_unitar']
                        coloane = ', '.join(date_formular)
                        parametri = ', '.join('?' for _ in date_formular)
                        db.execute(f'INSERT INTO {tabel.nume} ({coloane}) VALUES ({parametri})',
                                   tuple(date_formular.values()))
                flash('Înregistrarea a fost salvată.', 'succes')
                return redirect(url_for('lista', sectiune=sectiune))
            except (ValueError, sqlite3.IntegrityError) as exc:
                mesaj = str(exc)
                if mesaj.startswith('UNIQUE constraint failed'):
                    mesaj = 'Există deja o înregistrare cu aceleași date unice.'
                elif mesaj.startswith('FOREIGN KEY'):
                    mesaj = 'Înregistrarea asociată nu mai există. Verifică selecția.'
                flash(mesaj, 'eroare')

        referinte = optiuni_referinte(tabel)
        if sectiune == 'facturi' and identificator is None:
            facturate = {r[0] for r in db.execute('SELECT id_programare FROM Factura')}
            referinte['id_programare'] = {i: text for i, text in referinte['id_programare'].items()
                                          if i not in facturate}
        return render_template('formular.html', tabel=tabel, sectiune=sectiune, identificator=identificator,
                               valori=valori, campuri=campuri, referinte=referinte)

    @app.post('/gestiune/<sectiune>/<identificator>/stergere')
    def sterge(sectiune, identificator):
        tabel = tabel_pentru(sectiune)
        conditie, cheie = filtru_cheie(tabel, identificator)
        db = conexiune()
        try:
            with db:
                rezultat = db.execute(f'DELETE FROM {tabel.nume} WHERE {conditie}', cheie)
                if rezultat.rowcount == 0:
                    abort(404)
            flash('Înregistrarea a fost ștearsă.', 'succes')
        except sqlite3.IntegrityError:
            flash('Ștergerea a fost blocată deoarece există înregistrări asociate.', 'eroare')
        return redirect(url_for('lista', sectiune=sectiune))

    def rezultate(titlu, cursor, **atribute):
        coloane = [col[0].replace('_', ' ').capitalize() for col in cursor.description]
        return render_template('rapoarte.html', titlu=titlu, randuri=cursor.fetchall(),
                               coloane=coloane, **atribute)

    @app.get('/rapoarte')
    def rapoarte():
        return render_template('rapoarte.html', titlu='Rapoarte SQL', interogari=interogari)

    @app.get('/rapoarte/<int:index_raport>')
    def raport(index_raport):
        if not 1 <= index_raport <= len(interogari):
            abort(404)
        titlu, sql = interogari[index_raport - 1]
        return rezultate(titlu, conexiune().execute(sql))

    @app.get('/rapoarte/verificare-facturi')
    def verificare_facturi():
        toate = request.args.get('toate') == '1'
        cursor = conexiune().execute("""
            SELECT id_factura AS factura, id_programare AS programare,
                   data_emitere, numar_inmatriculare AS masina,
                   suma_facturata AS facturat_lei, deviz_curent AS deviz_curent_lei,
                   diferenta AS diferenta_lei
            FROM V_VerificareFacturi
            WHERE ? OR diferenta <> 0
            ORDER BY ABS(diferenta) DESC, id_factura DESC
        """, (toate,))
        return rezultate('Verificare facturi și devize', cursor, verificare=True, toate=toate)

    @app.get('/istoric')
    def istoric():
        numar = request.args.get('numar', '').strip()
        cursor = conexiune().execute("""
            SELECT numar_inmatriculare AS masina, data_programare AS data, motiv, status, deviz
            FROM V_IstoricAuto WHERE instr(upper(numar_inmatriculare), upper(?)) > 0
            ORDER BY data_programare DESC
        """, (numar,))
        return rezultate('Istoric auto', cursor, istoric=True, numar=numar)

    @app.route('/profiluri', methods=['GET', 'POST'])
    def profiluri():
        db = conexiune()
        if request.method == 'POST':
            total = actualizeaza_profiluri(db)
            if total:
                flash(f'Au fost actualizate profilurile pentru {total} mașini.', 'succes')
            else:
                flash('Sunt necesare minimum trei combinații diferite de vizite și costuri.', 'eroare')
            return redirect(url_for('profiluri'))
        cursor = db.execute("""
            SELECT a.numar_inmatriculare AS masina, p.profil, p.numar_programari AS vizite,
                   p.cost_mediu AS cost_mediu_lei
            FROM ProfilVehicul p JOIN Autovehicul a USING(id_autovehicul)
            ORDER BY p.cost_mediu, a.numar_inmatriculare
        """)
        return rezultate('Profiluri AI', cursor, ai=True)

    return app
