-- Trend by signing year (recent years have had less time to be amended).
-- Their addition rate is a floor, not a final figure.
WITH n_adic AS (
  SELECT id_contrato, COUNT(*) AS n FROM adiciones WHERE clase = 'adicion_valor' GROUP BY id_contrato
)
SELECT
  c.anio_firma                                              AS anio,
  COUNT(*)                                                  AS contratos,
  ROUND(100.0 * SUM(c.modalidad_familia = 'Directa') / COUNT(*), 1) AS pct_directa,
  ROUND(100.0 * SUM(a.n IS NOT NULL) / COUNT(*), 1)         AS pct_con_adicion
FROM contratos c
LEFT JOIN n_adic a ON a.id_contrato = c.id_contrato
GROUP BY c.anio_firma
ORDER BY c.anio_firma;
