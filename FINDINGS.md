# Findings

Data as downloaded on 2026-11-15: 102,146 SECOP II contracts signed 2022–2025 by 127 public
bodies in Bolívar, and their 101,570 registered modifications. The weekly
[REPORT.md](REPORT.md) has the current numbers; the figures below are from this date.

## 1. Direct contracting is the norm by count, not by value

- **82.9%** of contracts were awarded directly, but they hold only **33.9%** of the value.
  An average direct contract is about COP 60 million; an average competitive one about
  COP 1,089 million.
- **96.2%** of direct contracts give the same legal ground: *servicios profesionales y apoyo
  a la gestión*. Those are individual service contracts, so a body's direct-contract count
  mostly shows how many people it hires as contractors instead of as staff.
- Two bodies award half of all direct contracts: the Alcaldía de Cartagena (28,128, 96.5% of
  its contracts) and the Gobernación de Bolívar (15,098, 96.0%).
- By **value**, the bodies with 300+ contracts that award the most directly are the Asamblea
  Departamental (98.6%), the Personería Distrital de Cartagena (96.6%), ESAP Territorial
  Bolívar (95.7%), the Concejo Distrital de Cartagena (88.9%) and Distriseguridad (87.7%).

## 2. About one contract in seven grows in value after signing

- **13.7%** of contracts have at least one value addition. It could be up to **20.0%** if the
  additions whose text does not say "money" or "time" are counted too.
- Competitive contracts get additions more often (**23.2%**) than direct ones (**12.5%**).
  Larger, longer contracts have more room to change.
- The highest rates among bodies with 300+ contracts: ICBF Regional Bolívar (51.3%),
  Dirección de Sanidad Armada Nacional (45.3%), Hospital Naval de Cartagena (37.8%),
  Cardique (37.2%) and the Rama Judicial seccional Cartagena (36.0%).

## 3. The official label hides most additions

SECOP II has a modification type for value additions, *Adición en el valor*. The entities
used it for only **2,609** of the **18,670** modifications whose text describes a money
addition (**14%**). The rest were filed as *Modificación General* or *No definido*, with the
addition explained only in free text. Counting the label alone gives **2.1%** of contracts
with additions, about **6.5 times fewer** than the text shows. The modifications dataset has
no amount field either, so the size of each addition cannot be summed.

## Recommendation

**Colombia Compra Eficiente should make the modification type and the added amount
required, structured fields in SECOP II, and reject a value addition filed under
*Modificación General*.**

Anyone who checks contract growth from the open data today, whether a *veeduría*, a
journalist or a control body, gets a figure about six times too low unless they read
tens of thousands of free-text descriptions, as this project does with rules. One required
field would make the right number a single query.

## What this does not show

- Direct contracting and additions are legal tools with legal limits (an addition may not
  exceed 50% of the original value under Ley 80 de 1993, art. 40). High rates are a reason to
  look closer, not evidence of wrongdoing.
- The text classifier is rule-based; its cases are pinned in `tests/test_clean.py`. The gap
  between 13.7% and 20.0% is the share it cannot decide.
- Contracts signed in 2025 have had less time to be amended, so their rate will still rise.
