-- 01. Lista clienților
SELECT id_client, nume, prenume, email
FROM Client ORDER BY nume, prenume;

-- 02. Autovehiculele și proprietarii
SELECT a.numar_inmatriculare, a.marca, a.model, c.nume, c.prenume
FROM Autovehicul a JOIN Client c ON c.id_client = a.id_client
ORDER BY a.numar_inmatriculare;

-- 03. Clienți fără mașini
SELECT c.id_client, c.nume, c.prenume
FROM Client c WHERE NOT EXISTS (
    SELECT 1 FROM Autovehicul a WHERE a.id_client = c.id_client
);

-- 04. Clienți cu minimum două autovehicule
SELECT c.id_client, c.nume, COUNT(*) AS autovehicule
FROM Client c JOIN Autovehicul a ON a.id_client = c.id_client
GROUP BY c.id_client HAVING COUNT(*) >= 2;

-- 05. Programări care așteaptă preluarea
SELECT id_programare, data_programare, numar_inmatriculare, motiv, status
FROM V_IstoricAuto WHERE status IN ('programata', 'confirmata')
ORDER BY data_programare;

-- 06. Programări în septembrie 2026
SELECT data_programare, numar_inmatriculare, motiv
FROM V_IstoricAuto
WHERE data_programare >= '2026-09-01' AND data_programare < '2026-10-01'
ORDER BY data_programare;

-- 07. Numărul programărilor pe status
SELECT status, COUNT(*) AS programari
FROM Programare GROUP BY status ORDER BY programari DESC, status;

-- 08. Istoricul autovehiculelor
SELECT numar_inmatriculare, data_programare, motiv, status, deviz
FROM V_IstoricAuto ORDER BY numar_inmatriculare, data_programare DESC;

-- 09. Autovehicule fără programări
SELECT a.numar_inmatriculare, a.marca, a.model
FROM Autovehicul a LEFT JOIN Programare p ON p.id_autovehicul = a.id_autovehicul
WHERE p.id_programare IS NULL ORDER BY a.numar_inmatriculare;

-- 10. Lucrări cu mecanicul responsabil
SELECT l.id_lucrare, l.descriere, m.nume, m.prenume, l.status
FROM Lucrare l JOIN Mecanic m ON m.id_mecanic = l.id_mecanic
ORDER BY l.id_lucrare;

-- 11. Lucrări finalizate per mecanic
SELECT m.id_mecanic, m.nume, m.prenume, COUNT(l.id_lucrare) AS lucrari
FROM Mecanic m LEFT JOIN Lucrare l
    ON l.id_mecanic = m.id_mecanic AND l.status = 'finalizata'
GROUP BY m.id_mecanic ORDER BY lucrari DESC, m.id_mecanic;

-- 12. Manoperă peste media lucrărilor finalizate
SELECT id_lucrare, descriere, cost_manopera
FROM Lucrare WHERE status = 'finalizata'
AND cost_manopera > (SELECT AVG(cost_manopera) FROM Lucrare WHERE status = 'finalizata')
ORDER BY cost_manopera DESC, id_lucrare;

-- 13. Piese și cantități pe lucrări
SELECT l.id_lucrare, l.descriere, p.cod_piesa, p.denumire, pl.cantitate,
       ROUND(pl.cantitate * pl.pret_la_utilizare, 2) AS valoare
FROM PiesaLucrare pl JOIN Piesa p ON p.id_piesa = pl.id_piesa
JOIN Lucrare l ON l.id_lucrare = pl.id_lucrare ORDER BY l.id_lucrare, p.cod_piesa;

-- 14. Piese cu cel mult cinci bucăți disponibile
SELECT cod_piesa, denumire, stoc_inregistrat, utilizate, disponibile
FROM V_StocDisponibil WHERE disponibile <= 5 ORDER BY disponibile, cod_piesa;

-- 15. Piese nefolosite
SELECT cod_piesa, denumire, disponibile
FROM V_StocDisponibil WHERE utilizate = 0 ORDER BY cod_piesa;

-- 16. Top cinci piese după cantitatea folosită
SELECT cod_piesa, denumire, utilizate
FROM V_StocDisponibil WHERE utilizate > 0 ORDER BY utilizate DESC, cod_piesa LIMIT 5;

-- 17. Devizele programărilor
SELECT id_programare, manopera, piese, total
FROM V_DevizProgramare ORDER BY total DESC, id_programare;

-- 18. Programări finalizate fără factură
SELECT h.id_programare, h.numar_inmatriculare, h.data_programare, h.deviz
FROM V_IstoricAuto h WHERE h.status = 'finalizata'
AND NOT EXISTS (SELECT 1 FROM Factura f WHERE f.id_programare = h.id_programare)
ORDER BY h.data_programare;

-- 19. Facturi plătite integral pe lună
SELECT strftime('%Y-%m', data_emitere) AS luna, COUNT(*) AS facturi,
       ROUND(SUM(total), 2) AS total_platit_integral
FROM Factura WHERE status_plata = 'platita' GROUP BY luna ORDER BY luna;

-- 20. Facturi cu plata incompletă
SELECT f.id_factura, h.client, f.data_emitere, f.total, f.status_plata
FROM Factura f JOIN V_IstoricAuto h ON h.id_programare = f.id_programare
WHERE f.status_plata IN ('neplatita', 'partiala') ORDER BY f.data_emitere;

-- 21. Total facturat pe client
SELECT h.client, a.id_client, COUNT(*) AS facturi, ROUND(SUM(f.total), 2) AS total_facturat
FROM Factura f JOIN V_IstoricAuto h ON h.id_programare = f.id_programare
JOIN Autovehicul a ON a.id_autovehicul = h.id_autovehicul
GROUP BY a.id_client ORDER BY total_facturat DESC, a.id_client;

-- 22. Medie factură pe status de plată
SELECT status_plata, COUNT(*) AS facturi, ROUND(AVG(total), 2) AS medie
FROM Factura GROUP BY status_plata ORDER BY medie DESC;

-- 23. Ultima vizită finalizată pe vehicul
SELECT a.numar_inmatriculare,
       (SELECT MAX(p.data_programare) FROM Programare p
        WHERE p.id_autovehicul = a.id_autovehicul AND p.status = 'finalizata') AS ultima_vizita
FROM Autovehicul a ORDER BY ultima_vizita DESC, a.numar_inmatriculare;

-- 24. Încasări și valoare emisă din facturi pe lună
WITH luni AS (
    SELECT strftime('%Y-%m', data_emitere) AS luna, total, status_plata FROM Factura
)
SELECT luna, ROUND(SUM(total), 2) AS total_emis,
       ROUND(SUM(CASE WHEN status_plata = 'platita' THEN total ELSE 0 END), 2) AS platit_integral
FROM luni GROUP BY luna ORDER BY luna;
