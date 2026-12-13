# Verification checklist

Each of the 72 review items was checked against the artefact that answers it. `scripts/verify_review_items.py --write` regenerates this file, so the checklist cannot drift from the tree.

| Done | # | Item | State | What was checked |
|:--:|---:|---|---|---|
| [x] | 1 | M1 count part not truncated | Done | forms ['truncated', 'untruncated']; present: 4.0065, 9.0877, 5.4782, 6.4139 |
| [x] | 2 | M2 zeros depend on the outcome | Done | labels header code,season,country,affected,affected_fi; pinned True |
| [x] | 3 | M3 German zeros | Done | 10 budgets, 2 scopes; present: 0.5388, 0.9421 |
| [x] | 4 | M4 feature selection | Done | present: Variance inflation, 10.1 |
| [x] | 5 | M5 sixteen clusters | Done | intervals True, no p column True |
| [x] | 6 | M6 fixed intercepts | Done | 349 coefficient rows; present: 0.643, 0.948, 0.8847 |
| [x] | 7 | M7 offset | Done | present: 0.357, 0.159 to 0.556, 0.5880, 1.2385 |
| [x] | 8 | M8 scoring rules | Done | prose present: 0.6615, 0.9260, 1.1100, 0.5654, ...; figure True |
| [x] | 9 | M9 temporal design | Done | 4 test seasons; present: 0.9367, 0.9035 |
| [x] | 10 | M10 spatial dependence | Done | json keys present; present: 0.2911, 0.3196, 0.2513, 0.6004 |
| [x] | 11 | M11 comparators | Done | present: count:poisson |
| [x] | 12 | M12 covariate definitions | Done | schema and prose; present: share of months, share of years |
| [x] | 13 | M13 robustness anomalies | Done | present: Bremerhaven, Ceuta, Melilla |
| [ ] | 14 | M14 claims and framing | Done | error: substring not found |
| [x] | 15 | 158 positives in incomplete seasons | Done | present: 158, 2025 |
| [x] | 16 | 801 and 996 in 2026 | Done | present: 996, 801, 777 |
| [x] | 17 | 19 countries against 16 clusters | Done | cluster sentence present |
| [x] | 18 | Austria in the headline set | Done | AT covered 2022=35, 2023=0, prose=True |
| [x] | 19 | 18 French, Croatian and Slovak positives | Done | present: 252, 18 positives, 64 |
| [x] | 20 | Germany zero in every season | Done | no such claim |
| [x] | 21 | Figure 1 colour scale | Done | present: Seasons covered |
| [x] | 22 | Figure 2 caption | Done | caption carries no rejected-pair claim |
| [x] | 23 | Figure 5 calibration direction | Done | highest decile forecast 0.570 against observed 0.697 |
| [x] | 24 | Two of six contrasts | Done | the twenty-contrast passage names the six |
| [x] | 25 | Every interval excludes zero | Done | scoped to the named contrasts |
| [x] | 26 | Bootstrap intervals cross zero | Done | no p-value column |
| [x] | 27 | Offset claim in §5.6 against §6 | Done | section 6 names both reasons |
| [x] | 28 | Table 3 accuracy not reported | Done | present: section 5.5 |
| [x] | 29 | Appendix B.3 calibration slope | Done | present: equation 11 |
| [x] | 30 | Appendix B.1 alpha reversed | Done | present: mathrm{Var} |
| [x] | 31 | Summer temperature in Table 2 | Done | present: not entered |
| [ ] | 32 | Abstract 184 rows | Done | error: substring not found |
| [x] | 33 | Equation 5 typesetting | Done | present: \operatorname{logit}, \frac{P_i}{\bar{P}} |
| [x] | 34 | Equation 7 floor and deviance | Done | present: 4.9684, 3.5785 |
| [x] | 35 | Equation 10 ties | Done | tie rule present |
| [x] | 36 | Duplicated regions in the budget | Done | present: 458, all 400 |
| [x] | 37 | Odds ratio SD in degrees | Done | present: per standard deviation |
| [x] | 38 | Culex restuans and dead birds | Done | absent from the body |
| [x] | 39 | Highlights over 85 characters | Done | lengths [79, 77, 63, 75, 75] |
| [ ] | 40 | Abstract over 250 words | Done | error: substring not found |
| [x] | 41 | Objectives line wraps | Done | 5 lines, no continuations True |
| [x] | 42 | Self-evaluative phrases | Done | absent |
| [x] | 43 | ERA5 April to May window | Done | window True, prose True |
| [x] | 44 | Data availability link | Done | release URL named |
| [x] | 45 | Contributions and funding | Open | status Open, explained in the letter True |
| [x] | 46 | Refs 78 to 82 under-reporting | Done | present: completeness and timeliness |
| [x] | 47 | Refs 99 and 100 transferability | Done | present: other applied fields |
| [x] | 48 | Ref 102 as a generalisation bound | Done | present: correction for the variance |
| [x] | 49 | Refs 89 and 90 variable importance | Done | present: Strobl, Olden |
| [x] | 50 | Ref 70 as a hurdle reference | Done | ledger True, cited True |
| [x] | 51 | Ref 96 cluster bootstrap | Done | present: paired bootstrap |
| [x] | 52 | Replace the padding | Done | present: Field, Cameron |
| [x] | 53 | Check every DOI | Done | 116 references, 116 with a DOI, 0 without |
| [x] | 54 | Ten new references | Done | pekel True, erazo True |
| [x] | 55 | The 2026 Science News entry | Done | record2026 in the ledger |
| [x] | 56 | Figure 1 colour scale | Done | present: Seasons covered |
| [x] | 57 | Figure 2 replace or re-caption | Done | caption carries no rejected-pair claim |
| [x] | 58 | Figure 3 title and legend | Done | present: Spearman |
| [x] | 59 | Figure 4 intervals | Done | present: errorbar |
| [x] | 60 | Figure 5 equal-count bins | Done | present: equal-count tenths |
| [x] | 61 | Figure 7 skill panel | Done | the per-country range is stated in one sentence |
| [x] | 62 | Figure 8 intervals and colour | Done | present: excludes_zero |
| [ ] | 63 | Zero-truncated NB | Done | status Done, attempt reported True, stale copies [] |
| [x] | 64 | Zero-coding audit | Done | present: 801, 6,807, 9,046 |
| [x] | 65 | Within-country capture and curves | Done | present: within country |
| [x] | 66 | Rolling origin to 2024 | Done | script True, 2024 reason True |
| [x] | 67 | Mixed-effects hurdle | Done | stored True, prose True |
| [x] | 68 | Log score, RPS and PIT | Done | present: 0.6615, 0.9260 |
| [x] | 69 | Moran's I and neighbour lag | Done | script True |
| [x] | 70 | ZINB and GAM comparators | Refused | status Refused |
| [x] | 71 | Population elasticity | Done | script True; present: 0.159 to 0.556 |
| [x] | 72 | Population-weighted climate | Refused | status Refused |

## Totals

- Items checked: 72
- Passing: 68
- Failing: 4
- Open by design: 1
- Refused by design: 2
