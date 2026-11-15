-- Q2a. How often do contracts grow through value additions, by modality family?
-- pct_con_adicion counts additions that clearly add money; pct_max also counts
-- additions whose text does not say whether they add money or time (upper bound).
WITH m AS (
  SELECT id_contrato,
         SUM(clase = 'adicion_valor') AS n_valor,
         SUM(clase IN ('adicion_valor', 'adicion_sin_detalle')) AS n_max
  FROM adiciones GROUP BY id_contrato
)
SELECT
  c.modalidad_familia                                        AS modalidad,
  COUNT(*)                                                   AS contratos,
  SUM(COALESCE(m.n_valor, 0) > 0)                            AS con_adicion,
  ROUND(100.0 * SUM(COALESCE(m.n_valor, 0) > 0) / COUNT(*), 1) AS pct_con_adicion,
  ROUND(100.0 * SUM(COALESCE(m.n_max, 0) > 0) / COUNT(*), 1)   AS pct_max,
  ROUND(AVG(NULLIF(m.n_valor, 0)), 2)                        AS adiciones_por_contrato_adicionado,
  ROUND(100.0 * SUM(c.dias_adicionados > 0) / COUNT(*), 1)   AS pct_con_prorroga
FROM contratos c
LEFT JOIN m ON m.id_contrato = c.id_contrato
GROUP BY c.modalidad_familia
ORDER BY contratos DESC;
