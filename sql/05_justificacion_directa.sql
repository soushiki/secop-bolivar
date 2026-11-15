-- Context for Q1: the legal ground given for direct contracts.
SELECT
  justificacion_modalidad_de                                 AS justificacion,
  COUNT(*)                                                   AS contratos,
  ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM contratos WHERE modalidad_familia = 'Directa'), 1) AS pct
FROM contratos
WHERE modalidad_familia = 'Directa'
GROUP BY justificacion_modalidad_de
ORDER BY contratos DESC
LIMIT 8;
