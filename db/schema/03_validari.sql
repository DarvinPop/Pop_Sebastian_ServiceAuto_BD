PRAGMA foreign_keys = ON;

BEGIN TRANSACTION;

CREATE TRIGGER IF NOT EXISTS validare_autovehicul_insert
BEFORE INSERT ON Autovehicul
WHEN NEW.an_fabricatie IS NOT NULL AND (typeof(NEW.an_fabricatie) <> 'integer' OR NEW.an_fabricatie NOT BETWEEN 1886 AND 2100)
BEGIN
    SELECT RAISE(ABORT, 'An de fabricatie invalid');
END;

CREATE TRIGGER IF NOT EXISTS validare_autovehicul_update
BEFORE UPDATE ON Autovehicul
WHEN NEW.an_fabricatie IS NOT NULL AND (typeof(NEW.an_fabricatie) <> 'integer' OR NEW.an_fabricatie NOT BETWEEN 1886 AND 2100)
BEGIN
    SELECT RAISE(ABORT, 'An de fabricatie invalid');
END;

CREATE TRIGGER IF NOT EXISTS validare_programare_insert
BEFORE INSERT ON Programare
WHEN NEW.status NOT IN ('programata', 'confirmata', 'in_desfasurare', 'finalizata', 'anulata')
BEGIN
    SELECT RAISE(ABORT, 'Status programare invalid');
END;

CREATE TRIGGER IF NOT EXISTS validare_programare_update
BEFORE UPDATE ON Programare
WHEN NEW.status NOT IN ('programata', 'confirmata', 'in_desfasurare', 'finalizata', 'anulata')
BEGIN
    SELECT RAISE(ABORT, 'Status programare invalid');
END;

CREATE TRIGGER IF NOT EXISTS validare_lucrare_insert
BEFORE INSERT ON Lucrare
WHEN typeof(NEW.cost_manopera) NOT IN ('integer', 'real') OR NEW.cost_manopera < 0 OR NEW.status NOT IN ('in_asteptare', 'in_lucru', 'finalizata', 'anulata')
BEGIN
    SELECT RAISE(ABORT, 'Date lucrare invalide');
END;

CREATE TRIGGER IF NOT EXISTS validare_lucrare_update
BEFORE UPDATE ON Lucrare
WHEN typeof(NEW.cost_manopera) NOT IN ('integer', 'real') OR NEW.cost_manopera < 0 OR NEW.status NOT IN ('in_asteptare', 'in_lucru', 'finalizata', 'anulata')
BEGIN
    SELECT RAISE(ABORT, 'Date lucrare invalide');
END;

CREATE TRIGGER IF NOT EXISTS validare_piesa_insert
BEFORE INSERT ON Piesa
WHEN typeof(NEW.pret_unitar) NOT IN ('integer', 'real') OR NEW.pret_unitar < 0 OR typeof(NEW.stoc) <> 'integer' OR NEW.stoc < 0
BEGIN
    SELECT RAISE(ABORT, 'Pret sau stoc invalid');
END;

CREATE TRIGGER IF NOT EXISTS validare_piesa_update
BEFORE UPDATE ON Piesa
WHEN typeof(NEW.pret_unitar) NOT IN ('integer', 'real') OR NEW.pret_unitar < 0 OR typeof(NEW.stoc) <> 'integer' OR NEW.stoc < 0
BEGIN
    SELECT RAISE(ABORT, 'Pret sau stoc invalid');
END;

CREATE TRIGGER IF NOT EXISTS validare_piesalucrare_insert
BEFORE INSERT ON PiesaLucrare
WHEN typeof(NEW.cantitate) <> 'integer' OR NEW.cantitate <= 0 OR typeof(NEW.pret_la_utilizare) NOT IN ('integer', 'real') OR NEW.pret_la_utilizare < 0
BEGIN
    SELECT RAISE(ABORT, 'Cantitate sau pret invalid');
END;

CREATE TRIGGER IF NOT EXISTS validare_piesalucrare_update
BEFORE UPDATE ON PiesaLucrare
WHEN typeof(NEW.cantitate) <> 'integer' OR NEW.cantitate <= 0 OR typeof(NEW.pret_la_utilizare) NOT IN ('integer', 'real') OR NEW.pret_la_utilizare < 0
BEGIN
    SELECT RAISE(ABORT, 'Cantitate sau pret invalid');
END;

CREATE TRIGGER IF NOT EXISTS validare_factura_insert
BEFORE INSERT ON Factura
WHEN typeof(NEW.total) NOT IN ('integer', 'real') OR NEW.total < 0 OR NEW.status_plata NOT IN ('neplatita', 'partiala', 'platita')
BEGIN
    SELECT RAISE(ABORT, 'Date factura invalide');
END;

CREATE TRIGGER IF NOT EXISTS validare_factura_update
BEFORE UPDATE ON Factura
WHEN typeof(NEW.total) NOT IN ('integer', 'real') OR NEW.total < 0 OR NEW.status_plata NOT IN ('neplatita', 'partiala', 'platita')
BEGIN
    SELECT RAISE(ABORT, 'Date factura invalide');
END;

COMMIT;
