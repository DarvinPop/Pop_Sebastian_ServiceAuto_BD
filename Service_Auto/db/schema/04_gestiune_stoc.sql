BEGIN;

CREATE TRIGGER IF NOT EXISTS verifica_stoc_la_alocare
BEFORE INSERT ON PiesaLucrare
WHEN NEW.cantitate + COALESCE((
    SELECT SUM(cantitate) FROM PiesaLucrare WHERE id_piesa = NEW.id_piesa
), 0) > (SELECT stoc FROM Piesa WHERE id_piesa = NEW.id_piesa)
BEGIN
    SELECT RAISE(ABORT, 'Stoc disponibil insuficient');
END;

CREATE TRIGGER IF NOT EXISTS verifica_stoc_la_modificare_alocare
BEFORE UPDATE OF id_piesa, cantitate ON PiesaLucrare
WHEN (NEW.id_piesa <> OLD.id_piesa OR NEW.cantitate > OLD.cantitate)
AND NEW.cantitate + COALESCE((
    SELECT SUM(cantitate) FROM PiesaLucrare
    WHERE id_piesa = NEW.id_piesa
      AND (id_lucrare <> OLD.id_lucrare OR id_piesa <> OLD.id_piesa)
), 0) > (SELECT stoc FROM Piesa WHERE id_piesa = NEW.id_piesa)
BEGIN
    SELECT RAISE(ABORT, 'Stoc disponibil insuficient');
END;

CREATE TRIGGER IF NOT EXISTS verifica_stoc_la_modificare_piesa
BEFORE UPDATE OF stoc ON Piesa
WHEN NEW.stoc < OLD.stoc AND NEW.stoc < COALESCE((
    SELECT SUM(cantitate) FROM PiesaLucrare WHERE id_piesa = NEW.id_piesa
), 0)
BEGIN
    SELECT RAISE(ABORT, 'Stocul nu poate fi mai mic decat cantitatea alocata');
END;

COMMIT;
