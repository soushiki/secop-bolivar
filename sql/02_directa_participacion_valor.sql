-- Q1b. Share of contract VALUE awarded directly, for bodies with at least 300 contracts.
-- Count share and value share differ: many direct contracts are small service contracts.
WITH e AS (
  SELECT
    nombre_entidad,
    COUNT(*) AS contratos,
    SUM(CASE WHEN NOT flag_valor_no_positivo THEN valor_del_contrato END) AS valor,
    SUM(CASE WHEN modalidad_familia = 'Directa' AND NOT flag_valor_no_positivo
             THEN valor_del_contrato END) AS valor_directa,
    SUM(modalidad_familia = 'Directa') AS directa
  FROM contratos
  GROUP BY nit_entidad
  HAVING COUNT(*) >= 300
)
SELECT
  nombre_entidad AS entidad,
  contratos,
  ROUND(100.0 * directa / contratos, 1)       AS pct_directa_conteo,
  ROUND(valor / 1e9, 1)                       AS valor_cop_mm,
  ROUND(100.0 * valor_directa / valor, 1)     AS pct_directa_valor
FROM e
ORDER BY pct_directa_valor DESC
LIMIT 15;
