import sqlite3
from pathlib import Path

folder = Path(__file__).resolve().parent
baza = folder / 'service_auto.db'

with sqlite3.connect(baza) as conexiune:
    conexiune.execute('PRAGMA foreign_keys = ON')
    for nume in ['01_tabele.sql', '02_constrangeri_indexuri.sql', '03_validari.sql']:
        sql = (folder / 'schema' / nume).read_text(encoding='utf-8')
        conexiune.executescript(sql)

print('Baza de date a fost creata:', baza)
