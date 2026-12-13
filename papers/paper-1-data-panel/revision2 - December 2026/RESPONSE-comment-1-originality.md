# Response to comment 1: originality and contribution

Manuscript: `Manuscript - Scientific Reports.docx`, revised 12 December 2026.

Comment: the referee's statement on originality, which asked for one correction to the pan-European count-modelling claim.

## Status

**Changed, and the referee is right.** The claim was wrong as written and is deleted.

## What the paper said

The fourth paragraph of the Introduction closed with:

> Most forecasting studies fit one country at a time [62], and the pan-European models
> that cross borders predict suitability or relative risk rather than a count.

The paragraph after it then reasoned from that sentence:

> Because the pan-European models above report risk rather than counts, they answer the
> first question in a currency an agency cannot budget against, and this paper reports
> cases instead.

Marini et al. (2021), reference 25, is a European count model: it fitted a zero-inflated
negative binomial to human case counts for 2011–2019. "Rather than a count" was therefore false, and the sentence after it rested on the
same false premise. Both sentences are now deleted, since the premise they carried was
false.

## What replaced them

The Introduction now credits the earlier model and states the increment on the three axes
the referee named. Paragraph 4 ends with:

> Most forecasting studies fit one country at a time [62], and most pan-European models
> report suitability or relative risk, which an agency cannot budget against. The nearest
> antecedent is Marini et al., who fitted a zero-inflated negative binomial to European
> human case counts for 2011–2019 [25]. Their main fit introduces zeros for region-seasons
> in the reporting record, which their sensitivity analysis removes. This paper records
> that boundary as a status in Table 1, where 8,667 region-seasons are not covered, and
> the Results re-read those rows as zeros.

Paragraph 5 now reads:

> A reader with a regional decision still lacks a head-to-head comparison of European
> count models, and a measure of how much of one would survive a country left out of
> training. That count model reports how counts relate to spring temperature over
> 2011–2019, and this paper keeps that count target. It scores its own fit on 1,413
> held-out rows, with region ranking, absolute error, calibration and transfer read side
> by side. The four are reported together because a count model can rank well and still
> miss the level, as the Results below show. The fit here is a hurdle rather than a
> mixture, and the panel runs to 2026.

The three additions are the extended panel (2016–2026), the reporting status recorded as
data with the not-covered rows retained and re-read in the Results, and the comparative
evaluation on four families of measure. The model family is stated as a difference,
hurdle against mixture, and the Results settle whether either predicts better.

## Verification of the earlier model

The model family in the new sentence was checked against the earlier article's public
supplementary appendix, which is downloadable without a subscription. It says: "We
decided to implement Zero Inflated Negative Binomial models and not NB ones after
comparing the ZINB and the NB full models." The comparison table gives AIC 3671.5 for
the ZINB full model and 3765.5 for the negative binomial, with a likelihood-ratio test
at p < 0.001. The same appendix reports a binomial part beside a count part, which is
the zero-inflated structure our text describes.

Two clauses in the first draft of this correction did not survive that check. A claim
that the earlier study released the case data was dropped: the public supplement holds a
spreadsheet of 65 model formulas with their AIC values, and no dataset DOI exists for
the counts. The rule for when a region's zeros begin was also replaced with what the
appendix shows, that the main fit introduces zeros and a sensitivity analysis removes
them.

## Knock-on change

Paragraph 7 opened "Those two gaps set the design", pointing at the two gaps in the
sentence just deleted. The opener is now "Two choices set the design", and the two choices
are named in the sentences that follow it. The rest of the paragraph is unchanged, so the
two choices it names are the ones that sentence used to introduce.

## What did not change

- **The contributions paragraph.** It already presents the two-part model as "an
  explicitly decoded likelihood, so that a reader can reproduce the fit from the equations
  rather than from the code". That is a transparency claim, and the paragraph makes no
  statistical-novelty claim to withdraw.
- **The reference list.** Reference 25 was already Marini et al. (2021) with the correct
  journal details, so no entry was added and no number moved.
- **The cover letter.** It describes the panel, the evaluation and the reported losses, and
  makes no priority claim over earlier European count models.

## Checks

- Word file: the fourth, fifth and seventh paragraphs of the Introduction are the only
  ones whose text differs from the 8 December build, verified by a paragraph-by-paragraph
  diff. Tables (3), figures (6) and paragraph styles are unchanged.
- The Introduction grows by 98 words.
- The numbers quoted in the new text are the ones already in the paper: 8,667 not-covered
  region-seasons in Table 1, 1,413 held-out rows in the headline evaluation, and the
  2011–2019 window reported in the cited abstract.
- `MANUSCRIPT-FULL.md` carries the same three changes, so a rebuild reproduces them.
  `MANUSCRIPT.docx` was not rebuilt in this pass.
- A 12 December backup of the submitted file is kept as
  `Manuscript - Scientific Reports.BEFORE-literature-fix.docx`.
