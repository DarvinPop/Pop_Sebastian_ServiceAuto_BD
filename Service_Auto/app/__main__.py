import argparse
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import creeaza_app
from db.creeaza_baza import BAZA, BAZA_DEMO
from db.populeaza_demo import pregateste_demo


def main():
    parser = argparse.ArgumentParser(description='Aplicația locală Service Auto')
    parser.add_argument('--demo', action='store_true', help='Deschide baza cu date fictive')
    parser.add_argument('--port', type=int, default=5000)
    argumente = parser.parse_args()

    cale = BAZA
    if argumente.demo:
        pregateste_demo()
        cale = BAZA_DEMO

    app = creeaza_app(cale)
    app.run(host='127.0.0.1', port=argumente.port)


if __name__ == '__main__':
    main()
