# Response to reviewer comment 3C: reporting status and inferred coverage

## The comment

> The reporting-status categories should not imply verified disease absence or verified
> surveillance coverage. The manuscript correctly acknowledges that many zeros are
> inferred from absence in a reporting table. They are not verified biological zeros.
> Likewise, a country's absence from the source does not necessarily establish that it
> was outside the surveillance system. "True zero" should therefore be replaced with
> wording such as "inferred zero reported cases," and the rules used to infer coverage
> should be stated consistently. Because inclusion in the evaluation partly depends on
> countries appearing in case tables, selection remains related to the outcome. The
> existing scenarios that treat absent records as zeros are useful sensitivity checks,
> but they do not independently establish the true reporting status. This limits
> generalisation and should qualify the dataset's contribution.

## The wording

"True zero" appeared once, in the aim, and it is gone. The aim now asks whether a zero is an
inferred zero of reported cases. The rest of the manuscript already said a reporting status
and not a measured absence, so no other sentence called a zero verified.

We did not rename the status code itself. `observed_zero` is written into the panel, the
codebook and the analysis code, and renaming it would break the audit trail from a row to its
source. The meaning is stated in Table 1 and in the Methods instead.

## The coverage rule, in one place

The Methods now carry a paragraph that applies the rule the same way in every season:

> The coverage rule is applied in the same way in every season. A country enters the
> frame when its national table lists at least one human case at any resolution. A
> region inside that country-season with no row is recorded as an inferred zero of
> reported cases. A region in a country absent from the table is recorded as not
> covered. Coverage therefore records that a national system reported at least once in
> that season, and not that every region was under surveillance; a not-covered cell can
> hide a system that operated without publishing. The evaluation inherits that limit,
> because a country enters the headline set partly by appearing in the source.

The point of that paragraph is that coverage is evidence a system reported, not proof that it
was watching every region. The panel never converts an absent country into a zero, which is
what keeps the two apart.

## The two status labels

Table 1 said "Outside the reporting system for this season" and "Covered, and the region was
not flagged affected". Both implied a verified status. They now read:

- `not covered` now means "No record for the region-season in the source".
- `observed zero` now means "Listed in the reporting frame, with no case reported".

The table note changes with them: a region-season with no record is not a zero. A sentence in
the panel audit claimed that Germany's zeros were years in which it "reported and found
nothing". That asserted a verified absence, and it now says its table listed the region
without a case, which is what the source supports.

## The qualification in the Limitations

The zero-status bullet now ends with the selection point and its consequence:

> Coverage is inferred in the same way, so the headline set is related to the outcome by
> construction, and the roster scenarios in the Results bound that relation rather than
> removing it. That limits generalisation beyond the eight evaluated countries.

This states the limit the reviewer identifies: the roster scenarios bound the dependence of
eligibility on the outcome, they do not remove it, and generalisation beyond the eight
evaluated countries carries that dependence.

## What is still true

The scenarios that recode absent records as zeros remain in the paper, and they remain
labelled as scenarios. The Results report the roster frame as a bound, not as a corrected
panel. Nothing in the manuscript now claims that the panel certifies surveillance coverage.

## Effect on length

- The aim gains two words.
- The Methods gain one paragraph of about 110 words.
- The Limitations gain two sentences.
- The changes add about 160 words, and the running count is reported in the response to comment 3D.
