import sqlite3
from contextlib import closing
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
BAZA = FOLDER / 'service_auto.db'
BAZA_DEMO = FOLDER / 'service_auto_demo.db'


def conecteaza(cale=BAZA):
    conexiune = sqlite3.connect(cale)
    conexiune.row_factory = sqlite3.Row
    conexiune.execute('PRAGMA foreign_keys = ON')
    return conexiune


def initializeaza(conexiune):
    for folder in ('schema', 'views'):
        for fisier in sorted((FOLDER / folder).glob('*.sql')):
            conexiune.executescript(fisier.read_text(encoding='utf-8'))


def creeaza_baza(cale=BAZA):
    with closing(conecteaza(cale)) as conexiune:
        initializeaza(conexiune)


if __name__ == '__main__':
    creeaza_baza()
    print('Baza de date a fost creata:', BAZA)
