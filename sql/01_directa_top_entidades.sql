-- Q1a. Which public bodies award the most direct contracts (contratación directa)?
-- Top 15 by number of direct contracts, with their share of all their contracts.
SELECT
  nombre_entidad                                              AS entidad,
  COUNT(*)                                                    AS contratos,
  SUM(modalidad_familia = 'Directa')                          AS directa,
  ROUND(100.0 * SUM(modalidad_familia = 'Directa') / COUNT(*), 1) AS pct_directa,
  ROUND(SUM(CASE WHEN modalidad_familia = 'Directa' AND NOT flag_valor_no_positivo
                 THEN valor_del_contrato END) / 1e9, 1)        AS directa_cop_mm
FROM contratos
GROUP BY nit_entidad
ORDER BY directa DESC
LIMIT 15;
