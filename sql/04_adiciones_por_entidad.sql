-- Q2b. Bodies (300+ contracts) where contracts most often get value additions.
WITH n_adic AS (
  SELECT id_contrato, COUNT(*) AS n FROM adiciones WHERE clase = 'adicion_valor' GROUP BY id_contrato
)
SELECT
  c.nombre_entidad                                          AS entidad,
  COUNT(*)                                                  AS contratos,
  ROUND(100.0 * SUM(c.modalidad_familia = 'Directa') / COUNT(*), 1) AS pct_directa,
  SUM(a.n IS NOT NULL)                                      AS con_adicion,
  ROUND(100.0 * SUM(a.n IS NOT NULL) / COUNT(*), 1)         AS pct_con_adicion
FROM contratos c
LEFT JOIN n_adic a ON a.id_contrato = c.id_contrato
GROUP BY c.nit_entidad
HAVING COUNT(*) >= 300
ORDER BY pct_con_adicion DESC
LIMIT 15;
