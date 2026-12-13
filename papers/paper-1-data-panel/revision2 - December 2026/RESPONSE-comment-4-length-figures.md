# Response to reviewer comment 4: length, abstract and figures

## The comment

> Shorten and sharpen the narrative. The Introduction, Results and Discussion together
> contain approximately 6,576 words, compared with the journal's recommended 4,500. The
> current 19-word title and 199-word Abstract already meet their respective length
> guidance. We can shorten the paper substantially by removing repeated explanations of
> its wins, losses and split verdict, while preserving the evidence and limitations.
> Simplify the Abstract: the detailed inventory of reporting-status categories can
> remain in Table 1, and the closing phrase 'while running 32% low' should be replaced
> with a precise statement about aggregate underprediction. Correct the figures and
> their captions: in Figure 4 positive differences favour the reported model for
> capture, but the colours and blanket 'left of zero' explanation imply the opposite; in
> Figure 3 underprediction lies above the identity line, but the caption says below; in
> Figure 6 the image refers to Table 7 rather than Supplementary Table S5; and in
> Supplementary Figure S3 the plotted correlations do not support the statement that
> pooled and training-only screening differ only in the third decimal, with the summer-
> water association slightly negative in the plot but +0.210 in the Methods. The figure,
> dataset definition and text need reconciliation.

## Length

The three sections now run to 4,629 words, against 6,482 in the reviewed version. The cut removed the
passages that restated the win-loss ledger rather than the evidence behind it.

- The paragraph that walked through accuracy and F1 as competing summaries now states the floor and the
  cut-off rule in four sentences.
- The per-country capture extremes and the per-country AUC detail are left to Supplementary Table S2 and
  Figure 4, which report them.
- The two paragraphs that re-explained the German reversal in percentile terms, and the paragraph that
  re-ran the argument for a random-intercept fit, are gone; the numbers they carried survive in Table 2 and
  the fixed-budget paragraph.
- The closing paragraph of the limitations, which restated the three earlier caveats as findings, is gone.
- The matched environmental comparison, the calibration reconciliation, the transfer test and every
  limitation remain.

Methods and the Abstract are outside that count, as the reviewer's total is. The manuscript total is
14,601 words.

## The Abstract

The inventory of status categories is now only in Table 1. The Abstract opens on the problem, names the
panel and the aim, says that the design is retrospective, gives the principal comparison and closes on the
practical reading:

> West Nile virus cases are reported by European region, but an open panel that
> separates a season with no record from a season with no case has been missing.

The closing claim is now the aggregate rather than a percentage:

> It predicts 1,187 cases against 1,750 observed, 32% low.

That is 1,187 predicted against 1,750 observed on the headline set, the same 32.1% the Results report. The
Abstract is 182 words, and the title is unchanged at 19.

## Figure 3

The caption had the direction of the bias reversed. With predicted counts on the horizontal axis and
observed on the vertical, a point above the line means the model predicted less than was observed. The
caption now reads:

> the line is perfect agreement, and the hurdle sits above it where observed counts are
> large, which is the under-prediction the paper reports.

The figure itself was already drawn correctly; only the caption changed.

## Figure 4

The reviewer is right that the colours encoded the sign of the difference rather than its meaning. The
difference is the reported model minus the comparator, so a negative value favours the model on the three
error rules and a positive value favours it on capture. The panel was redrawn so that blue marks the model
better and orange the comparator better, whichever side of zero that puts the point. The caption now states
the direction rule:

> For deviance and the two error rules a negative difference favours the reported model;
> for capture a positive difference does.

In the capture panel the three positive contrasts are now blue and the XGBoost contrast, whose interval
contains zero, is grey.

## Figure 6

The footer inside the image said Table 7. It now says Supplementary Table S5, which is where the Wald
intervals are printed, and the image was regenerated at the same resolution.

## Supplementary Figure S2

The reviewed file numbered the screen S3, because a PIT panel then sat at S2. That panel went with the
distributional analysis in comment 3A, and the screen is now S2, matching the file set.

The screen ranks features on the binary any-case outcome, not on the case count, and the caption now says
so. The count bars are plotted for reference, from the 801 rows with a published count, which is why the
summer-water count bar is slightly negative while the binary association is positive. The Methods sentence
that called the ranked quantity a case-count correlation, and the claim that the pooled and training
windows differ only in the third decimal, were both wrong:

> The pooled screen keeps the same five features at the top, with no difference larger
> than 0.07, though the order among them is not identical.

The pooled binary screen puts summer temperature at 0.318 and the training window at 0.257, so the order
among the top five changes even though the membership does not.

## Effect

- 1,853 words removed from the three sections, which now sit at 4,629.
- Abstract rewritten to 182 words with the aggregate shortfall stated exactly.
- Three captions corrected, two images regenerated, and the screening definition reconciled with its
  figure.
