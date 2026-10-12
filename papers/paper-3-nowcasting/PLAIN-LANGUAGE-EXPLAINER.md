# Plain-Language Explainer: What This Project Does, Why It Is Science, and What We Can Already Show

This document explains, in ordinary language, what the West Nile virus nowcasting project is, what we have already found, how we would prove the system works, and why a medical audience should consider it a scientific contribution rather than a technical exercise.

---

## 1. The problem, told as a hospital story

Imagine you are a doctor on a ward, and on Monday morning you order twenty blood tests on twenty different patients. Laboratory results do not come back instantly. On Wednesday, only four results have arrived. On Friday, eleven. By the following Wednesday, all twenty.

Now ask a simple question: **how many of your twenty patients actually had the condition you were testing for?** If you looked at your screen on Wednesday, you would see the number "4". But that number does not mean four patients are affected. It means four results have come back, and every doctor knows the rest are somewhere in the pipeline. Nobody would conclude that the ward is healthy because the screen says four. You would mentally correct for the backlog: "given how fast this laboratory usually works, the true number is probably around nine."

West Nile virus surveillance in Europe suffers from exactly this problem, at the scale of an entire continent. When a person becomes infected, their case does not appear in the European database on the day they fall ill. It travels a long path: the patient sees a doctor, a sample is taken, a laboratory confirms it, the result is reported to the regional health authority, then to the national authority, and only then to the European Centre for Disease Prevention and Control in Stockholm. That journey routinely takes three to five weeks. Consequently, on any given Friday, the most recent weeks in the official database look artificially quiet, and the totals for the whole season are still climbing.

The difference from the ward example is that in the hospital, the doctor knows the backlog exists and compensates for it by experience. In European West Nile virus surveillance, nobody measures the backlog, so nobody compensates for it, and decisions are taken on numbers that everyone reads at face value.

---

## 2. What we actually did, and what the two reports showed

To measure the backlog directly, we used the fact that the official weekly report is published every week and the older versions remain archived. Each weekly report lists, for every affected small region (a province-sized unit, called a "NUTS 3 region"), how many human cases have been reported so far in that season.

We downloaded two archived versions of that report: the one published on **7 August 2025**, and the one published on **27 September 2025**, seven weeks later. Then we looked up the same region in both.

Here is the catch that makes this a measurement rather than a guess: **the past cannot change.** The people who fell ill in July and August of 2025 did so once. The region of Napoli did not have four cases in August and then acquire sixty-eight extra historical cases by September. What changed was not the epidemic. What changed was how much of that epidemic had finished its journey through the reporting system.

| Region | Cases shown on 7 August 2025 | Cases shown on 27 September 2025 |
|---|---|---|
| Latina (Italy) | 43 | 207 |
| Napoli (Italy) | 4 | 72 |
| Larisa (Greece) | 5 | 42 |
| Oristano (Italy) | 1 | 29 |
| Milano (Italy) | 1 | 23 |

Across the twenty-six regions that were already reporting cases on 7 August, the total rose from 99 to 599 cases, a 6.1-fold increase, and the median region grew 6.8-fold. In addition, the number of affected areas listed in the report rose from 26 to 128 over those seven weeks, meaning the geographic map that a decision-maker saw in August was missing roughly four fifths of the areas that would matter by late September.

One limitation must be stated clearly and honestly: 27 September is not the end of the season, so these figures are a **lower bound**. The eventual revisions are larger. We will repeat this analysis properly across every archived weekly report from multiple seasons, with formal uncertainty, as part of the project.

---

## 3. The most important finding: you cannot guess the hidden number from the visible one

One might reasonably ask: if reports are always late, why not simply multiply? If regions typically end up with six times more cases than they show in August, why not just multiply every August number by six?

That approach fails, and we can show that it fails with data. We checked whether the size of the eventual revision could be predicted from the number of cases already visible in August. In other words: do regions showing more cases get revised upward more, in some consistent proportion? The answer is no. The rank correlation between the two quantities was **0.07**, which in plain language means essentially no relationship at all.

Concretely, the growth factors ranged from 1.0 (no revision at all) to 29-fold, and the starting numbers did not predict which was which. Oristano showed one case in August and ended with twenty-nine; Caserta showed twelve and ended with thirty-nine. A region showing two cases was just as likely to be revised eighteen-fold as a region showing forty.

The consequences of this finding are the reason the project exists. It means that:

1. Nobody can mentally adjust the numbers, because the adjustment differs wildly from place to place.
2. No single correction factor works across Europe.
3. The missing burden is not a function of the visible burden. It is a function of the **behaviour of the reporting system**, and therefore it can only be recovered by modelling that system directly.

We also found that the behaviour of the reporting system differs between countries. Over the same seven weeks, the total grew 6.7-fold in Italy and 3.8-fold in Greece, while Romania and Bulgaria showed no upward revision at all. Whether that reflects genuinely rapid reporting there or simply the absence of late cases is precisely the kind of question the project is designed to answer formally.

---

## 4. What the model actually does, in plain words

The system we will build produces, every week and for every region, an estimate of how many cases have truly occurred, together with an honest range of uncertainty. It does this in three levels of increasing sophistication, and we will compare all three so that the paper can show exactly what each level buys.

**Level one: the simple correction.** From historical data we measure how reports normally arrive over time. For example: by one week after the illness, twenty percent of cases have been reported; by four weeks, ninety-five percent. Then we take this week's incomplete number and divide by the fraction that we expect to have arrived by now. This Level One is a respectable, well-established statistical technique used in other diseases. We include it so the paper can demonstrate how far simple methods get us.

**Level two: the country-aware correction.** The flaw in Level One is that it assumes one global reporting speed. But Italy reports at a different speed than Romania, and both differ from Greece. Level Two gives each country its own reporting profile. The difficulty is that small countries report few cases, so a profile estimated only from their own data would be noisy and unreliable. The solution is a standard statistical technique called partial pooling, which can be explained with a grading analogy: a teacher estimating each student's ability does not trust a single quiz score completely; a student with one quiz gets an estimate shaded toward the class average, while a student with twenty quizzes is trusted more on their own record. Applied here, every country gets its own profile, but each borrows strength from the European pattern in proportion to how much data it has. This is what makes it possible to produce a trustworthy estimate for a country before it has much data of its own, which is exactly the situation during the arrival of West Nile virus in a new country.

**Level three: the model that adapts when reporting behaviour changes.** Reporting speed is not constant. Laboratories are overwhelmed during the peak of an outbreak. Case definitions are revised. Testing policies and public health priorities shift, as they did dramatically during the COVID-19 pandemic. Level Three therefore treats reporting speed as something that changes over time, and uses a machine learning method called gradient-boosted trees, a well-established technique for tabular data, to predict from observable features, such as the week of the season, the country, and how quickly reports have been arriving in recent weeks, what fraction of this week's cases has probably arrived already. That predicted fraction drives the correction.

We will also test a specific scientific hypothesis, which we consider the most interesting intellectual contribution of the project. The hypothesis is that **reporting slows down precisely when an outbreak is largest** — that surveillance systems suffer congestion exactly when they are needed most, just as an emergency department slows down when it is busiest. If that hypothesis holds, the practical consequence is serious and worth publishing in its own right: the official epidemic curve will appear to peak later and lower than the true one, so the timing of the peak that decision-makers react to is systematically wrong.

---

## 5. How we will prove the system works

Claiming that a model works is easy. Demonstrating it is the actual scientific work, and we will do it in three ways.

**The replay test (rolling-origin backtesting).** Imagine watching a recording of a football match, pausing the video every ten minutes, and predicting the final score using only the part you have watched so far. Then you let the video continue and check how good each prediction was. We do exactly this with history: we place the model in August 2019, give it only the information that existed in August 2019, record its estimates, and then reveal what those numbers eventually became. We repeat this for every week of every season we have data for. The model is never allowed to see the future.

**The honesty test (calibration).** A model that says "the answer is 60" is less useful to a public health authority than one that says "the answer is 60, and I am 95 percent confident it lies between 45 and 80". We test whether those ranges are honest. If we make 100 such statements over time, the truth must fall inside our 95 percent range about 95 times. This is the same logic as a weather presenter who says there is a 70 percent chance of rain: over many such days, it should rain on seven of every ten. Doctors care about this property because a number without a trustworthy range cannot be used to justify an action.

**The pre-registered season (prospective validation).** Before the next transmission season begins, we will write down publicly and in advance: the exact metrics we will use, the exact success criteria, and the exact analysis plan. During the season, the system will publish weekly estimates. At the end, we score the published estimates against what the final data turned out to be. This is precisely the logic of registering a clinical trial protocol before the trial begins: it prevents the analyst from quietly changing the rules after seeing the results. For a medical audience, this is the single strongest guarantee we can offer that the numbers are not cherry-picked.

---

## 6. The defined public-health decision, and how value is measured

A scientific contribution that is merely "more accurate" is easy to dismiss. The requirement is to tie it to one specific decision with a defined trigger.

The decision we have chosen is **blood safety**, and it is defined in European law rather than invented by us. Commission Directive 2014/110/EU, under the Blood Directive 2004/33/EC, requires Member States to defer blood donors or to test donations in areas where West Nile virus transmission is ongoing, and the EU case definition in Commission Implementing Decision 2018/945 specifies which cases count toward that determination. The official ECDC weekly report that we are analysing cites these legal instruments itself, which means the trigger is externally defined, written down in advance, and auditable. The clinical stake is concrete: transfusion-transmitted West Nile virus is uncommon, but it can cause severe neuroinvasive disease in immunocompromised and transplanted patients, which is the reason the legislation exists.

**Illustration (invented numbers, to show the mechanics).** Suppose a country's rule places a region on the deferral or testing list once ten cases are confirmed there in the season. Imagine the region of Napoli. On 7 August, the raw data shows four cases, so the threshold has not been crossed. Our corrected estimate, given the behaviour of the reporting system, might say: "the true number is probably around fifty, with a plausible range from twenty-five to ninety." Every part of that range is above ten, so the corrected estimate would have crossed the threshold. The paper then reports the value in the currency that matters to a decision-maker: **how many days earlier** the measure would have been triggered, and, with clearly stated assumptions and a sensitivity analysis, how many potentially infectious donations would have fallen inside that earlier window.

That translation — from a statistical improvement into days of earlier protection and an estimated number of patients exposed or protected — is what "measurable value for a defined decision" means in practice.

---

## 7. Why this is science rather than engineering

It would be reasonable to object: "you are building a data-correcting tool, and that is engineering, not science." The distinction we are drawing is the following.

Engineering builds a tool that works under today's conditions. Science produces generalizable knowledge about how the system behaves, together with proof that the knowledge holds under conditions where it was not derived. This project produces four things that are knowledge rather than tooling:

1. **A quantified, cross-country description of how European West Nile virus surveillance actually behaves** — how long the delay is, how it differs between countries, and how it changes within and between seasons. This does not currently exist in the literature in quantified form.
2. **A test of the congestion hypothesis** — whether reporting speed deteriorates precisely when incidence peaks, and if so, by how much the official epidemic curve distorts the timing and height of the peak.
3. **A validation methodology that others can reuse** — the replay test, the honesty test, and a pre-registered prospective evaluation, applied to a disease where such discipline has not previously been applied in Europe.
4. **A benchmark dataset and reproducible code** — the archive of successive weekly reports, openly licensed, which allows any other research group to test their own methods against ours and to challenge our conclusions.

Together these turn "we built a system" into "we established, with proof, how a surveillance system misleads us, what can be done about it, and what the correction is worth."

---

## 8. The four requirements, restated in ordinary words

The requirement given to us was: *reliable estimation across countries and changing reporting patterns, supported by rigorous validation and measurable value for a defined public-health decision.* In ordinary language, that means:

- **Reliable estimation across countries** means the method must produce trustworthy estimates for countries that have little data of their own, not only for large well-resourced ones. Our answer is the hierarchical model with partial pooling, tested by hiding an entire country from the model and asking whether it would still have produced a reliable estimate for that country.
- **Changing reporting patterns** means the method must not assume that reporting speed is a fixed constant, because it demonstrably changes during peak season, between seasons, and after system shocks. Our answer is the time-varying model, and the congestion hypothesis as a testable scientific claim.
- **Rigorous validation** means proof on data the model never saw, proof that the stated uncertainty ranges are honest, and a written, public commitment in advance to how the next season will be scored.
- **Measurable value for a defined public-health decision** means identifying exactly one real decision, with a written trigger that already exists, and reporting the improvement in that decision's own units, namely the number of days earlier protective action begins.

---

## 9. What we can already show, and what we will prove later

| Claim | Status today |
|---|---|
| Official European West Nile virus counts understate the eventual burden several-fold at the time decisions are taken | Already demonstrated, using the 2025 season comparison |
| The understatement varies by country and cannot be predicted from the visible count, so no simple multiplier can fix it | Already demonstrated in descriptive form |
| A model can recover the missing burden accurately, with honest uncertainty, and would do so for a hidden country | To be demonstrated by the project |
| The corrected estimates would trigger blood-safety measures earlier, and by how many days | To be measured by the project |
| How many potentially infectious donations would fall inside that earlier window | To be estimated with stated assumptions and sensitivity analysis, described as an estimate rather than as fact |
