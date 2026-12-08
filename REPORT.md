# Report: public contracting in Bolívar, SECOP II (2022–2025)

Generated 2026-12-08 by `python run.py` from datos.gov.co. Numbers change as entities keep registering contracts and amendments. Values are in COP *miles de millones* (10^9 pesos), column `_cop_mm`.

- Contracts signed 2022–2025 by **127** public bodies in Bolívar: **102,146**.
- Contratación directa: **82.9%** of contracts, **33.9%** of contract value.
- Contracts with at least one registered value addition: **13.7%** (up to 20.0% counting additions whose text does not say money or time).

Interpretation and recommendation: [FINDINGS.md](FINDINGS.md). Cleaning rules and counts: [CLEANING-LOG.md](CLEANING-LOG.md).

## Q1a. Which public bodies award the most direct contracts (contratación directa)?

Top 15 by number of direct contracts, with their share of all their contracts.

Query: [`sql/01_directa_top_entidades.sql`](sql/01_directa_top_entidades.sql)

| entidad | contratos | directa | pct_directa | directa_cop_mm |
|---|---:|---:|---:|---:|
| ALCALDÍA DEL DISTRITO TURÍSTICO Y CULTURAL DE CARTAGENA DE INDIAS | 29,151 | 28,128 | 96.5 | 1,708.1 |
| GOBERNACIÓN DE BOLÍVAR | 15,724 | 15,098 | 96 | 1,421.7 |
| SENA REGIONAL BOLIVAR GRUPO DE APOYO ADMINISTRATIVO MIXTO | 5,993 | 5,371 | 89.6 | 204.5 |
| INSTITUTO DISTRITAL DE DEPORTE Y RECREACION DE CARTAGENA - IDER | 3,481 | 3,279 | 94.2 | 93.6 |
| ALCALDIA MUNICIPAL DE TURBACO BOLIVAR | 3,037 | 2,820 | 92.9 | 225.3 |
| ARMADA NACIONAL HOSPITAL NAVAL DE CARTAGENA | 2,497 | 2,184 | 87.5 | 71.9 |
| ALCALDÍA MUNICIPAL DE MAGANGUE | 2,121 | 2,023 | 95.4 | 60.7 |
| FONDO DE VIVIENDA DE INTERES SOCIAL Y REFORMA URBANA DISTRITAL DE CARTAGENA DE INDIAS | 2,045 | 1,954 | 95.6 | 42.2 |
| CONCEJO DISTRITAL DE CARTAGENA DE INDIAS | 1,849 | 1,818 | 98.3 | 18.4 |
| ESTABLECIMIENTO PUBLICO AMBIENTAL DE CARTAGENA | 1,843 | 1,764 | 95.7 | 57.2 |
| INSTITUTO COLOMBIANO DE BIENESTAR FAMILIAR REGIONAL BOLIVAR | 3,166 | 1,631 | 51.5 | 84.8 |
| PERSONERIA DISTRITAL DE CARTAGENA | 1,335 | 1,307 | 97.9 | 17.1 |
| PARQUES NACIONALES NATURALES DE COLOMBIA - DIRECCION TERRITORIAL CARIBE | 1,561 | 1,289 | 82.6 | 35.6 |
| DISTRISEGURIDAD | 1,126 | 1,094 | 97.2 | 128.6 |
| INSTITUTO DE PATRIMONIO Y CULTURAL DE CARTAGENA DE INDIAS - IPCC | 1,156 | 1,079 | 93.3 | 67.5 |

## Q1b. Share of contract VALUE awarded directly, for bodies with at least 300 contracts.

Count share and value share differ: many direct contracts are small service contracts.

Query: [`sql/02_directa_participacion_valor.sql`](sql/02_directa_participacion_valor.sql)

| entidad | contratos | pct_directa_conteo | valor_cop_mm | pct_directa_valor |
|---|---:|---:|---:|---:|
| ASAMBLEA DEPARTAMENTAL DE BOLIVAR | 305 | 96.7 | 5.1 | 98.6 |
| PERSONERIA DISTRITAL DE CARTAGENA | 1,335 | 97.9 | 17.7 | 96.6 |
| ESAP TERRITORIAL BOLIVAR | 601 | 95.8 | 13.4 | 95.7 |
| CONCEJO DISTRITAL DE CARTAGENA DE INDIAS | 1,849 | 98.3 | 20.7 | 88.9 |
| DISTRISEGURIDAD | 1,126 | 97.2 | 146.6 | 87.7 |
| ESTABLECIMIENTO PUBLICO AMBIENTAL DE CARTAGENA | 1,843 | 95.7 | 68.1 | 83.9 |
| INSTITUTO DE PATRIMONIO Y CULTURAL DE CARTAGENA DE INDIAS - IPCC | 1,156 | 93.3 | 82.5 | 81.8 |
| ALCALDIA MUNICIPAL DE TURBACO BOLIVAR | 3,037 | 92.9 | 296.6 | 76 |
| MUNICIPIO DE SANTA ROSA-BOLIVAR | 818 | 84.5 | 65.5 | 66 |
| PARQUES NACIONALES NATURALES DE COLOMBIA - DIRECCION TERRITORIAL CARIBE | 1,561 | 82.6 | 55.5 | 64.2 |
| ALCMARIA LA BAJA | 496 | 91.5 | 29.7 | 61.6 |
| SENA REGIONAL BOLIVAR GRUPO DE APOYO ADMINISTRATIVO MIXTO | 5,993 | 89.6 | 337 | 60.7 |
| ALCALDIA MUNICIPAL DE CLEMENCIA BOLIVAR | 923 | 89.5 | 48.5 | 58.4 |
| ALCALDIA MUNICIPAL DE SAN JACINTO | 546 | 91.4 | 26.8 | 57.5 |
| ALCALDIA DE EL CARMEN DE BOLIVAR | 686 | 84.4 | 109.5 | 56.7 |

## Q2a. How often do contracts grow through value additions, by modality family?

pct_con_adicion counts additions that clearly add money; pct_max also counts additions whose text does not say whether they add money or time (upper bound).

Query: [`sql/03_adiciones_por_modalidad.sql`](sql/03_adiciones_por_modalidad.sql)

| modalidad | contratos | con_adicion | pct_con_adicion | pct_max | adiciones_por_contrato_adicionado | pct_con_prorroga |
|---|---:|---:|---:|---:|---:|---:|
| Directa | 84,690 | 10,610 | 12.5 | 19.8 | 1.24 | 16.5 |
| Régimen especial | 11,333 | 1,938 | 17.1 | 18 | 1.86 | 9.3 |
| Competitiva | 6,116 | 1,425 | 23.3 | 26.6 | 1.34 | 17.3 |
| Otra | 7 | 0 | 0 | 0 |  | 28.6 |

## Q2b. Bodies (300+ contracts) where contracts most often get value additions.

Query: [`sql/04_adiciones_por_entidad.sql`](sql/04_adiciones_por_entidad.sql)

| entidad | contratos | pct_directa | con_adicion | pct_con_adicion |
|---|---:|---:|---:|---:|
| INSTITUTO COLOMBIANO DE BIENESTAR FAMILIAR REGIONAL BOLIVAR | 3,166 | 51.5 | 1,625 | 51.3 |
| DIRECCIÓN DE SANIDAD ARMADA NACIONAL | 311 | 52.4 | 141 | 45.3 |
| ARMADA NACIONAL HOSPITAL NAVAL DE CARTAGENA | 2,497 | 87.5 | 944 | 37.8 |
| CORPORACIÓN AUTÓNOMA REGIONAL DEL CANAL DEL DIQUE | 764 | 67.7 | 286 | 37.4 |
| RAMA JUDICIAL - DIRECCIÓN SECCIONAL DE ADMINISTRACIÓN JUDICIAL DE CARTAGENA | 525 | 63.6 | 189 | 36 |
| ARMADA NACIONAL - BASE NAVAL NO.1 ARC BOLÍVAR | 538 | 27.1 | 164 | 30.5 |
| ARMADA NACIONAL ESCUELA NAVAL DE CADETES ALMIRANTE PADILLA | 318 | 27 | 94 | 29.6 |
| MUNICIPIO DE SANTA ROSA-BOLIVAR | 818 | 84.5 | 230 | 28.1 |
| POLICIA METROPOLITA DE CARTAGENA DE INDIAS -AREA DE SANIDAD BOLIVAR | 707 | 74.3 | 189 | 26.7 |
| GRUPO INTENDENCIA REGIONAL CARIBE | 1,203 | 78.2 | 314 | 26.1 |
| PARQUES NACIONALES NATURALES DE COLOMBIA - DIRECCION TERRITORIAL CARIBE | 1,561 | 82.6 | 355 | 22.7 |
| PERSONERIA DISTRITAL DE CARTAGENA | 1,335 | 97.9 | 296 | 22.2 |
| ALCALDÍA DEL DISTRITO TURÍSTICO Y CULTURAL DE CARTAGENA DE INDIAS | 29,151 | 96.5 | 5,786 | 19.8 |
| INSTITUCION UNIVERSITARIA BELLAS ARTES Y CIENCIAS DE BOLIVAR | 774 | 75.6 | 135 | 17.4 |
| DISTRISEGURIDAD | 1,126 | 97.2 | 195 | 17.3 |

## Context for Q1: the legal ground given for direct contracts.

Query: [`sql/05_justificacion_directa.sql`](sql/05_justificacion_directa.sql)

| justificacion | contratos | pct |
|---|---:|---:|
| Servicios profesionales y apoyo a la gestión | 81,475 | 96.2 |
| Arrendamiento de inmuebles | 1,059 | 1.3 |
| Contratos o convenios Interadministrativos (valor cero) | 594 | 0.7 |
| No existe pluralidad de oferentes en el mercado | 490 | 0.6 |
| Contratos o convenios Interadministrativos (con valor) | 384 | 0.5 |
| Convenios Solidarios Regimen articulo 92 Ley 2166 de 2021 | 172 | 0.2 |
| Contratos para el desarrollo de actividades científicas y tecnológicas | 102 | 0.1 |
| Prestamo de uso | 100 | 0.1 |

## Trend by signing year (recent years have had less time to be amended).

Their addition rate is a floor, not a final figure.

Query: [`sql/06_por_anio.sql`](sql/06_por_anio.sql)

| anio | contratos | pct_directa | pct_con_adicion |
|---:|---:|---:|---:|
| 2022 | 18,729 | 85.8 | 15.6 |
| 2023 | 22,047 | 82.9 | 15.9 |
| 2024 | 29,025 | 81.4 | 11.1 |
| 2025 | 32,345 | 82.6 | 13.4 |
