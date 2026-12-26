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

All of these were made on 2026-12-26, after the full texts were read and before
any pooled result was calculated. The commit that adds them comes before the
analysis.

1. **One report per group of patients.** Where several reports cover the same
   people, one is used (listed in `screening.csv`). Not foreseen.
2. **First reading only.** If a paper tests a person several times in the same
   way, the first test is used: lying down in HUAMI 2021, the first recording in
   Pepplinkhuizen 2022, the first attempt in Doggart 2026.
3. **Wouters 2025 stays in** although it reports only the result after up to
   three tries, and files "low or high heart rate" under sinus rhythm. It meets
   the written criteria. Keeping it makes the drop look smaller. A repeat leaves
   it out.
4. **People the paper removed are put back.** Masimo W1 2026 removed 20 people
   because the heart rate was out of range or the watch reported noise. Under
   this protocol those are inconclusive readings. A repeat uses the table as
   printed.
5. **Rounding.** In three rows (ScanWatch and KardiaMobile in Mannhart 2023,
   Doggart 2026) no whole numbers reproduce every printed percentage, but one set
   misses a single figure by one unit in its last digit. That set is used and
   marked. An exact tie such as 62.5% may have been rounded either way.
   Confidence limits are used only to choose between sets that fit the
   percentages equally well. Reconstructed rows are left out in the repeat that
   was already planned.
6. **Badertscher 2022 is kept**, although it comes from the same hospital as
   Mannhart 2023. Its dates are not given, so some people could be in both. A
   repeat leaves it out.
7. **Two studies were added from reviews:** Kader 2025 and Fiorina 2024. In Kader
   2025 the watch said "high heart rate" for all 14 people without AF. The paper
   counted that as correct. Here it is inconclusive, as defined above.
8. **Flutter.** Two papers count some atrial flutter as AF (Doggart 2026, Fiorina
   2024). A repeat leaves them out.
9. **A wider repeat** adds two sources that do not meet the criteria but give
   counts: Bumgarner 2018 (full text not reached, counts from another paper and
   the abstract) and Apple's own report of December 2020.
10. **One question added:** which version of a study's result earlier reviews
    used. It came up while reading them, so it is exploratory.

What this review can add is smaller than planned. Doggart et al. (Heart Rhythm
2026, 10.1016/j.hrthm.2025.11.003) had already set out how to report inconclusive
readings, tested it at one hospital, and recalculated Apple's own data. Apple's
report of 2020 printed both numbers. What is left is the same recalculation for
many studies and brands, and the comparison in point 10.

Changes after the main result was known (2026-12-26):

11. **Abu-Alrub 2022 read a second time** by the AI assistant, from the
    publisher's PDF. All 18 counts were the same. This is not the author's check,
    so `checked_by_author` stays "no". Two things were corrected:
    * The Samsung watch is now named "Galaxy Watch Active 3", as the paper prints
      it. The number had been left off. No count or result changes.
    * The summary page now says that the paper's printed percentages for answered
      readings do not fit its own counts. For all three watches, the printed
      sensitivity equals the positive predictive value worked out from the counts,
      and the printed specificity equals the negative one, and the other way
      round. The counts are used. With the printed percentages the order for
      answered readings would be Apple, Withings, Samsung. With the counts it is
      Withings, Samsung, Apple, and the gaps are within chance (Fisher's exact
      test, p = 0.18 and 0.45). Withings is last when all readings count.
12. **The author's check is no longer blind.** The plan was for the author to find
    the numbers without seeing the first set. The author chose a quicker check:
    comparing 51 lines of printed numbers with the 13 papers. This is weaker,
    because a shown number is easy to accept. To test for that, three lines are
    wrong on purpose. The author knows there are three but not which. The number
    caught will be reported. The author had also been sent the results before the
    check. Whole-number counts worked out from percentages are checked by code
    (`reconstruct.py`), not by hand.

13. **Five studies added.** The author opened seven papers that the AI assistant
    could not open and shared them. All seven were read under the rules above. The
    decisions below were committed before the new pooled result was calculated, but
    the result for the first 13 studies was already known. The first result stays
    in the repeats ("only the first 13 studies").
    * **Racine 2022, Chen 2020, Bumgarner 2018:** included. The papers print every
      count. Bumgarner's counts are the same as those used before in the wider
      repeat. Two of its row totals (42 and 70) are printed the wrong way round.
    * **Racine 2022** comes from the same hospital and team as Abu-Alrub 2022, and
      the papers do not say whether some people are in both. A repeat leaves it out.
    * **Rajakariar 2020:** included. Only one set of counts fits all ten
      percentages in its Table 2. Its Figure 2 gives other totals (50 AF, 125 sinus
      rhythm, 16 unclassified, against 47, 129 and 15). Table 2 is used because the
      paper's results come from it. The 9 people whose tracing could not be analysed
      are counted as no answer. The result is after up to two tries.
    * **Scholten 2022:** the Withings watch is included. Its totals follow from
      Tables I and II, and three sets of counts fit the percentages. The printed
      limits choose one of them. The totals for the Apple Watch are known only to
      within one person, so it does not meet the criteria. It is in the wider repeat
      with middle values. Between 72% and 73% of its AF readings were caught.
    * **Mueller 2024:** not included. It left inconclusive results out and does not
      say how many there were.
    * **Mannhart 2023:** read again from the publisher's PDF. Every value used is
      the same as in Table 2.
    * `reconstruct.py` can now also compare simple limits (estimate plus or minus
      1.96 standard errors), which Scholten 2022 used. No earlier count changed.
    * The repeats for several readings per person, more tries and flutter now leave
      out the new studies that they concern.
    * The author's check covers 18 papers. One more number that is wrong on purpose
      was added, so there are four.
    * Still not opened: Ford 2022, Seshadri 2020, Caillol 2021, Withings ECG
      software 2 (abstract only) and the ChatGPT study.
