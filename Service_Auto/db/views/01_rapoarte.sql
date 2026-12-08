CREATE VIEW IF NOT EXISTS V_DevizLucrare AS
SELECT l.id_lucrare, l.id_programare, l.status, l.cost_manopera,
       ROUND(COALESCE(SUM(pl.cantitate * pl.pret_la_utilizare), 0), 2) AS cost_piese
FROM Lucrare l
LEFT JOIN PiesaLucrare pl ON pl.id_lucrare = l.id_lucrare
GROUP BY l.id_lucrare;

CREATE VIEW IF NOT EXISTS V_DevizProgramare AS
SELECT p.id_programare, ROUND(COALESCE(SUM(d.cost_manopera), 0), 2) AS manopera,
       ROUND(COALESCE(SUM(d.cost_piese), 0), 2) AS piese,
       ROUND(COALESCE(SUM(d.cost_manopera + d.cost_piese), 0), 2) AS total
FROM Programare p
LEFT JOIN V_DevizLucrare d
    ON d.id_programare = p.id_programare AND d.status <> 'anulata'
GROUP BY p.id_programare;

CREATE VIEW IF NOT EXISTS V_StocDisponibil AS
SELECT p.id_piesa, p.cod_piesa, p.denumire, p.stoc AS stoc_inregistrat,
       COALESCE(SUM(pl.cantitate), 0) AS utilizate,
       p.stoc - COALESCE(SUM(pl.cantitate), 0) AS disponibile
FROM Piesa p
LEFT JOIN PiesaLucrare pl ON pl.id_piesa = p.id_piesa
GROUP BY p.id_piesa;

CREATE VIEW IF NOT EXISTS V_IstoricAuto AS
SELECT p.id_programare, a.id_autovehicul, a.numar_inmatriculare,
       a.marca || ' ' || a.model AS autovehicul, c.nume || ' ' || c.prenume AS client,
       p.data_programare, p.motiv, p.status, d.total AS deviz
FROM Programare p
JOIN Autovehicul a ON a.id_autovehicul = p.id_autovehicul
JOIN Client c ON c.id_client = a.id_client
JOIN V_DevizProgramare d ON d.id_programare = p.id_programare;

CREATE VIEW IF NOT EXISTS V_VerificareFacturi AS
SELECT f.id_factura, f.id_programare, f.data_emitere, h.numar_inmatriculare,
       f.total AS suma_facturata, h.deviz AS deviz_curent,
       ROUND(h.deviz - f.total, 2) AS diferenta
FROM Factura f
JOIN V_IstoricAuto h ON h.id_programare = f.id_programare;
