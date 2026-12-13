# Verification of the 72 review items

`docs/revision/VERIFICATION-CHECKLIST.md` is the machine-checked version of this page:
`make verify-review` re-tests all 72 items against the tree and rewrites it, so a later
edit that breaks a claim fails there rather than here. The per-item record is the table
in that file; this page records what each sweep found.

Each row was checked against the artefact it claims to have changed: the manuscript
text, a stored table, a script or the Word file.

## First pass

A coefficient interval in section 5.7 disagreed with the bootstrap file in its last
digit, a variance inflation factor in Table 2 came from the feature set in use before
the screen, and `hurdle_spatial.json` had no boosted-model block because it was written
before one was added. Section 5.7 now prints the bootstrap bound, Table 2 prints the
screened factor, and `tests/test_numbers.py` pins all three.

## Second pass

The same 72 rows were re-checked against the working tree rather than against the first
pass's notes. No number moved. The wording of two refusals was tightened, because they
described what the analysis would have shown rather than what the stored output shows.

## Third pass

The grid paragraph in section 5.8 had been typed by hand and disagreed with the panel:
1,694 rows where the recomputation gives 1,448, and a capture of 0.9297 where it is
0.9436. The paragraph now reads from `hurdle_grid_scenario.csv`, which
`scripts/run_grid_scenario.py` writes. The spatial JSON was regenerated for the four-
and eight-neighbour values, which replaced the stale boosted-model row.

## Fourth pass

Appendix C1 lumped the 195 incomplete-season rows into `Counted`, so its 990 disagreed
with the 801 the paper quotes and with `zero_basis`. The table now has a `Partial`
column: 801 counted, 189 partial, 6,769 zero, 184 unknown, 3,794 absent, which sums to
the 11,737 region-seasons, and all nineteen country rows were re-derived from the panel.

`zero_basis` marked the 24 `total_only` rows as inferred, although their totals are
published. The mapping now reads published for those rows, so the column carries 801
published, 6,807 inferred and 9,046 none, the same three numbers section 3.1 prints.
Rebuilding labels and panel changed those 24 cells and nothing else, and `data_hash`
stayed at 389d1eee90dbeaa4.

The codebook said the panel had 49 columns. It has 50, because `zero_basis` was never
given a schema entry, so it appeared in the panel and in no codebook row. The schema now
carries it, the header counts 50, and `data/release/` was refreshed from the current
files with a new manifest. `make panel`, one of the three reproduction commands the
paper names, did not exist; the target now runs the label and panel builders. The
response letter still said 178 tests and now says 182.

## Fifth pass

Six references named the wrong figure, because figures are numbered by the order they
are printed. Section 4.4 sent the reader to figure 3 for the screen, which is figure 2.
The calibration sentence said 5 and the figure is 6, the paired-interval sentence said 6
and the figure is 7, the per-country sentence said 7 and the figure is 8, and the
coefficient sentence said 8 and the figure is 9. The PIT sentence said 9 where the PIT
is figure 5. `tests/test_cross_references.py` now reads each number from the assembled
caption and fails when the two disagree.

Three smaller repairs: the collinearity screen is section 4.4 and the text said 4.3; the
unscored rows are 252 of 1,665 test rows and 64 of 1,814 test cases, so the case share
is 3.5% and not 3.7%; and the PIT acronym was used before it was expanded.

The map caption was built twice, once as a static string that no longer reached the
reader and once from the panel, so the published sentence called 331 regions with any
published number 'a published count' while the strict count is 290. The caption now
comes from `_caption_one()`, which reads the panel and prints both numbers. The
completeness caption said Germany supplies most of the covered region-seasons; it
supplies 41.9% of them and 0.7% of the cases, which is the largest share and not a
majority.

The response letter carried the same old numbering, so its figure references were re-
aimed at the printed figures, and the checklist line for the PIT now names figure five.

## Sixth pass

The comparison caption put five of the eight metrics in the lower-is-better group.

<!--prose-ok: reports a caption correction, not a general rule -->

The appendix metric table stopped at the calibration slope and never listed F1, although
the body and the abstract report it. It now carries F1 with equation 12.

The provenance table said the metrics fixture held 235 rows and it holds 284, so the row
is now counted at build time rather than typed.

Section 5.2 promised one panel per rule in a figure that draws four rules, so the
sentence now names the four count-facing rules.

The figure 9 caption said Part B carried no interval and that a wild bootstrap would
supply one, while Table 7 prints Wald intervals for the same coefficients. The caption
now says which interval the table prints and why the figure does not draw it, and the
footnote inside the figure matches.

Table 7 listed 22 feature rows, one of them a candidate that enters neither part, so a
reader counting rows found one more feature than the model has. The table now carries
the 21 fitted features.

The abstract called 3.5785 a match for 3.2616. The hurdle is 10% behind on that rule, so
the sentence now reads that it trails the boosted model on deviance by 10%.

## Seventh pass

Figure 4's caption called the bar intervals a country bootstrap. The bootstrap draws
regions with replacement, and Table 4 says so in its own caption, so the figure caption
now says region.

The sensitivity caption named three variants that change a row count, and five rows
differ from the reported fit: 2,630 and 2,663 training rows when a season goes, 1,397
scored rows under the six-season rule, 1,407 when three cities are dropped, and 1,393
for confirmed cases only. Two of those rows, the cities and the confirmed subset, were
missing from the caption's list of mechanisms, and both now appear.

<!--prose-ok: caption history -->

Section 5.7 said figure 9 puts both parts on a common axis. The figure has two panels
with different scales, so the sentence now says one panel per part.

Highlight four read 'The ranking advantage flips with the capture budget over Germany',
which can be taken as a claim about Germany. It now says the advantage reverses without
Germany unless the budget is fixed.

The response letter named 182 tests. The suite has grown past that on every pass, so the
letter now names the gates without a number.

Four checks found nothing: all 19 appendix C rows against the panel, all 12 equation
tags with the references to them, 17 section references, and the 9 figure and 8 table
citations.

## Eighth pass

Section 3.2 described the 21 features as three groups: eight static, two slow-moving and
eleven within-season. The fit list gives ten static (two water fields, six land-cover
fractions, two elevation), two slow-moving, eight within-season (five closing on 31 May,
three on 30 September) and one lag, and the paragraph now states those four groups.

The same paragraph called the April-May list five and the June-September list six while
naming seven summer fields. Three fields close the summer group: water area, its
standard deviation and the wet fraction. The land-cover fractions number six, not five.

Section 5.3 called the alternatives six when there are five. Section 5.8 sent the reader
to Table 5 for intervals that Table 4 carries. 'Not a estimate' in the same paragraph
became 'not an estimate'.

`scripts/audit_numbers.py` reads every number token in the manuscript and matches it
against the result tables, the appendix and the derived-values file. Thirteen tokens
matched nothing, and each one recomputes from the stored predictions.

The body never pointed at its appendices. Section 3.1 now says Appendix A lists the
panel columns with unit and source, and section 4.2 says Appendix B holds the symbols
and metric definitions. The 50 columns of Appendix A match the parquet order, checked
against `panel_2016_2026.parquet`.

## Ninth pass

The coefficient bootstrap sentence said the presence part converged in 395 of 400 draws.
A rerun with the same seed and resampling gives 400 of 400, and the stored table records
400 draws for all 23 terms, so the sentence now says all 400 and the dropped-draw clause
is gone.

The count part fails in the same resampling: 20 draws raise a singular matrix, 14 return
non-finite parameters and 4 land on a coefficient above 20. The figure 9 caption now
says the count fit went singular or unbounded in 34 of 400 draws, and reads that number
from `hurdle_bootstrap_audit.json`.

The 2024 audit misread its own table. The season holds 806 zeros and 184 no-count rows
in total; per country, zeros run 5 to 382 and no-count rows 1 to 38. The paragraph had
printed the totals as country ranges, and it now prints both.

The December 2024 download was re-fetched and counted: 2,694 rows, 214 places, 19
countries, no count column. The copy is stored with a manifest under
`data/raw/ecdc_weekly/`. The weekly page's 2024 table was described as having no numeric
columns; its 2024 rows have the columns and no values, which the sentence now says.

The abstract had grown back to 266 words. The closing paragraph repeated the opening
claims, so it is now one sentence and the abstract stands at 237 words without the
keywords, with a test that fails above 250.

## Tenth pass

A reviewer-comment audit ran with one subagent per item, read-only, with no session
context. Of 72 rows, 36 came back addressed, 31 partial, 3 refused and 2 not. The
full table is `INDEPENDENT-CHECK.md`.

The audit found thirteen corrections. A duplicate bibliography entry had inflated the
count to 116; the list now holds 115 works. The coverage map was titled by published
counts although it shades reporting status. Appendix B.1 called mu the conditional
mean, which section 4.2 disowns. The Austria and Slovakia sentence still described
both as leaving a set that Slovakia never joined. Section 4.4 still described Figure 2
as the pair screen. Section 5.3 said two of six XGBoost contrasts span zero; Table 4
shows three. The 9,046 rows called no count include 195 open-season rows holding 1,788
cases. The codebook gave CORINE as the elevation source instead of SRTM.

Three checks in the suite asserted the old wording, so they were rewritten to the new
sentences: the Austria phrase in two scripts, the coverage-map title in two tests.

## Totals

`docs/revision/VERIFICATION-CHECKLIST.csv` carries the row-level status: 72 rows, 1 open
by design (funding) and 3 refused with the reason given in the response letter. The
fixes recorded above sit outside that count, because they came from re-reading the
manuscript rather than from a row that failed.