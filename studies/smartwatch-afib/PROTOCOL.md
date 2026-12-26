# Protocol: smartwatch AFib accuracy with inconclusive readings counted

Status: written on 2026-12-26, before the search was screened and before any
data were collected. The git commit that adds this file is the time stamp. Every
later change is logged at the end with its date and reason. The review is not
registered in PROSPERO.

## Already known when this was written

* The main results of Mannhart et al. (2023, BASEL Wearable Study), with
  inconclusive readings both left out and counted. That study prompted the
  question, so a result is also given without it.
* From abstracts or search summaries only: pooled figures of several earlier
  meta-analyses, and reports that many studies left inconclusive readings out.
* A 2026 letter in JACC: Advances (10.1016/j.jacadv.2026.102709) had already
  pointed out that studies count these readings differently. The problem is not
  a discovery of this review.

## Question

When a smartwatch records an ECG and its own algorithm classifies it, how much
of the atrial fibrillation (AF) is caught if every reading counts, compared with
counting only the readings for which the watch gave an answer?

## Which studies count

Included, if all of these hold:

1. People wore or used a wrist-worn consumer device that records a single-lead
   ECG on demand.
2. The result is that of the device's own automatic algorithm.
3. The reference is a 12-lead ECG, or another ECG read by clinicians, recorded
   at the same time or directly before or after.
4. The paper is a full report in English of original data.
5. The number of AF and non-AF readings that were positive, negative and
   inconclusive is given or can be worked out exactly (see below).

Left out: pulse-wave (PPG) detection without ECG, algorithms not supplied by the
maker, readings interpreted only by people, simulated signals, case reports,
reviews, abstracts without a full paper, and studies with only AF or only
non-AF. Studies that meet 1 to 4 but not 5 are listed by name with the reason,
because not reporting these numbers is itself a result.

A handheld device tested in an included study is recorded but not pooled.

## Search

Europe PMC, which includes PubMed, on the date recorded in `search.json`, with
the query stored there. The included studies of earlier meta-analyses are used
to check for missed studies. Titles and abstracts are screened first, then full
texts. Every record gets a decision, and every full text a reason.

## What is collected

For each device in each study: device, algorithm version, setting, country,
number of people, readings per person, and a table of reference rhythm (AF, not
AF) by device result (AF, not AF, inconclusive). "Inconclusive" means every
result other than AF or sinus rhythm: inconclusive, unclassified, heart rate too
high or low, poor recording. The reasons are kept apart when the paper does so.
Attempts that produced no reading are recorded separately.

Also: whether the paper left these readings out, counted them as wrong, gave
both, or did not say.

Every number has the sentence or table it came from. A number that the paper
does not print is worked out only if whole numbers exist that reproduce all the
printed percentages after rounding, and only if they are unique. It is marked
as reconstructed.

Atrial flutter follows the paper's own definition, which is recorded.

## Measures

With positive, negative and inconclusive readings among AF readings and among
non-AF readings:

* answer rate: readings with an answer / all readings, overall and by rhythm;
* sensitivity on answered readings: AF positive / (AF positive + AF negative);
* **AF caught out of all AF readings**: AF positive / all AF readings;
* specificity on answered readings: non-AF negative / (non-AF negative + non-AF
  positive);
* non-AF cleared out of all non-AF readings: non-AF negative / all non-AF
  readings.

They are computed with timeledger (`answered_sensitivity`, `full_capture`,
`answer_coverage`, `answered_specificity`), with each reading as one unit of
time, and checked against plain arithmetic.

## Analysis

Main result: the drop from sensitivity on answered readings to AF caught out of
all AF readings, for each study and pooled.

Pooling: a binomial model with a logit link and random intercepts for study and
for device within study, fitted separately for each measure. The pooled drop is
the difference of the two pooled values. Its 95% interval comes from resampling
whole studies 2,000 times. If fewer than five studies qualify, nothing is
pooled.

Also reported:

* results by device, if at least three studies used it;
* whether the order of devices changes in studies that tested several;
* how many papers left inconclusive readings out;
* repeats of the main result without reconstructed numbers, without studies with
  several readings per person, and without the BASEL study.

Risk of bias is judged with QUADAS-2.

## Limits known in advance

* An inconclusive reading is not a wrong answer. The watch declined to answer
  and a person can try again. Counting it as "not caught" describes one reading,
  not repeated use over weeks.
* Most studies test patients in hospital, who differ from people at home.
* Algorithms change. Old results may not describe current watches.

## Who does what

The search, first screening and first data collection are done with an AI
assistant (Claude, Anthropic). The author then checks every included study
against its paper without looking at the first set of numbers, and
disagreements are resolved and logged. Until that check is done, all results are
labelled preliminary.

## Changes after this date

None.
