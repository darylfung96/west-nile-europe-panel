# 20 — West Nile virus in Europe

## The pathogen and its cycle

West Nile virus is a flavivirus maintained in an enzootic cycle between
**birds** (reservoirs) and **mosquitoes** (vectors, chiefly *Culex* species —
*Cx. pipiens* in Europe). Humans and horses are **dead-end hosts**: they can
become ill but do not sustain transmission. Roughly 20 % of human infections
cause symptoms; a small fraction develop neuroinvasive disease, which is the
public-health concern.

*Culex pipiens* breeds in standing water — wetlands, irrigation, rice fields and
ditches, but also, in cities, in catch basins, drains, sewers and containers.
The last group matters for modelling: it is invisible to satellites (see
[22-environment-sources](22-environment-sources.md)).

## The European setting

- Reported human cases have moved northward over the last decade into Germany,
  the Netherlands and Austria; 2018 and 2022–2024 were large seasons.
- Surveillance is national, aggregated at European level by ECDC (see
  [21-ecdc-access](21-ecdc-access.md)). Case numbers are **revised upward after
  the fact**, because confirmation and notification take weeks.
- The programme's measured evidence of that revision: between the ECDC weekly
  reports of **7 August 2025** and **27 September 2025**, Napoli rose from 4 to
  72 confirmed cases; 23 of the 26 regions already reporting in August were
  revised upward; the number of affected areas grew from 26 to 128. Reproduced
  by [`../tests/test_vintages.py`](../tests/test_vintages.py) from the archived
  captures.

## Why this matters for the programme

Two problems follow from the above, and they define the three papers:

1. **The numbers used for decisions are wrong while the season unfolds** —
   addressed by [40-methods-nowcasting](40-methods-nowcasting.md) (Paper 3).
2. **No risk model is known to work outside the country that built it** —
   addressed by [41-methods-transfer](41-methods-transfer.md) (Paper 2).

Both need one harmonised dataset, which is Paper 1
([30-papers](30-papers.md)).

Programme context and rationale: [`../MASTER-PLAN.md`](../MASTER-PLAN.md) §1–2.
Clinical framing: [`../papers/paper-3-nowcasting/SCIENTIFIC-CASE.md`](../papers/paper-3-nowcasting/SCIENTIFIC-CASE.md).
