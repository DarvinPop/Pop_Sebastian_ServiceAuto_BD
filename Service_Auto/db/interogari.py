from contextlib import closing

from db.creeaza_baza import BAZA_DEMO, FOLDER, conecteaza


def incarca_interogari():
    fisier = FOLDER / 'queries/01_interogari.sql'
    continut = fisier.read_text(encoding='utf-8')
    interogari = []
    for instructiune in continut.split(';'):
        if instructiune.strip():
            titlu, sql = instructiune.strip().split('\n', 1)
            interogari.append((titlu.removeprefix('-- '), sql))
    return interogari


if __name__ == '__main__':
    if not BAZA_DEMO.exists():
        raise SystemExit('Creează mai întâi datele demo cu python -m db.populeaza_demo.')
    with closing(conecteaza(BAZA_DEMO)) as db:
        for titlu, sql in incarca_interogari():
            randuri = db.execute(sql).fetchall()
            print(f'{titlu} ({len(randuri)} rânduri)')
            for rand in randuri[:3]:
                print('  ', dict(rand))
