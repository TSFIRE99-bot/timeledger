# timeledger

Auditable time accounting for evaluating detectors of events in long,
continuous recordings.

Two monitors read the same 24-hour ECG. One skips four hard hours.
Judged only on the hours it answered, it can beat the other monitor and
still miss more atrial fibrillation (AF) over the day. It can even
report the right number of AF minutes while flagging the wrong ones.
timeledger keeps the reference, the input status and each detector’s
answers in one table of non-overlapping time intervals, and every number
it reports is computed from that table.

``` r

library(timeledger)
fx <- tl_fixture("acceptance")              # the 100-minute example
led <- tl_ledger(fx$records, fx$reference, fx$predictions, time_unit = "min")
m <- tl_match(led, policy = "one_to_one")
tl_get(tl_metrics(led, m), c("answer_coverage", "answered_sensitivity",
                             "full_capture", "episode_sensitivity"))
tl_explain(led, m, episode = "rec1:e002")   # the seconds behind a missed episode
```

What it keeps apart:

| Situation | Ledger state |
|----|----|
| Reference rhythm unknown | `reference = "unknown"`, left out of truth-based denominators |
| Monitor had no input | `response = "no_input"`, from an explicit observation table |
| Input available, detector declined | `response = "abstain"`, with its reason |
| Detector answered “no event” | `response = "negative"` |
| No prediction row and no declared meaning | `response = "unknown"` (never silently negative) |

Main functions:
[`tl_ledger()`](https://tsfire99-bot.github.io/timeledger/reference/tl_ledger.md),
[`tl_check()`](https://tsfire99-bot.github.io/timeledger/reference/tl_check.md),
[`tl_metrics()`](https://tsfire99-bot.github.io/timeledger/reference/tl_metrics.md),
[`tl_match()`](https://tsfire99-bot.github.io/timeledger/reference/tl_match.md)
(one-to-one with exact dynamic programming, or any-overlap),
[`tl_compare()`](https://tsfire99-bot.github.io/timeledger/reference/tl_compare.md)
(own, shared and full time),
[`tl_bootstrap()`](https://tsfire99-bot.github.io/timeledger/reference/tl_bootstrap.md)
(subject-level, paired),
[`tl_trace()`](https://tsfire99-bot.github.io/timeledger/reference/tl_trace.md)
/
[`tl_explain()`](https://tsfire99-bot.github.io/timeledger/reference/tl_trace.md),
[`plot()`](https://rdrr.io/r/graphics/plot.default.html); WFDB adapters
[`read_wfdb_ann()`](https://tsfire99-bot.github.io/timeledger/reference/read_wfdb_ann.md),
[`write_wfdb_ann()`](https://tsfire99-bot.github.io/timeledger/reference/read_wfdb_ann.md),
[`wfdb_rhythm_intervals()`](https://tsfire99-bot.github.io/timeledger/reference/wfdb_rhythm_intervals.md),
and
[`wfdb_epicmp_af()`](https://tsfire99-bot.github.io/timeledger/reference/wfdb_epicmp_af.md),
which reproduces the AF statistics of WFDB `epicmp` 10.7.0 (verified
against the executable on 109 records under two detector policies; this
is a compatibility mode, not a claim of standards compliance).

The package depends only on base R (`graphics`, `stats`, `utils`).

## Citation

Menneni T (2026). timeledger: Auditable Time Accounting for Evaluating
Continuous Event Detectors. R package version 0.1.1.
<https://doi.org/10.32614/CRAN.package.timeledger>. Archived at
<https://doi.org/10.5281/zenodo.24489065>.

## Installation

From [CRAN](https://cran.r-project.org/package=timeledger):

``` r

install.packages("timeledger")
```

From GitHub, which has version 0.1.1 before CRAN does:

``` r

# install.packages("remotes")
remotes::install_github("TSFIRE99-bot/timeledger", subdir = "timeledger")
```

## Status

Version 0.1.1 fixes defects in 0.1.0 that could change results without a
warning. If `packageVersion("timeledger")` says 0.1.0, please update.
CRAN takes no new versions between 22 December 2026 and 7 January 2027,
so until 0.1.1 is there, install it from GitHub as shown above. For the
full list, see
[NEWS](https://github.com/TSFIRE99-bot/timeledger/blob/master/timeledger/NEWS.md).
The author knows of no outside users yet. If you try the package, please
[say how it
went](https://github.com/TSFIRE99-bot/timeledger/issues/new/choose). A
45-minute [exercise on one real
recording](https://github.com/TSFIRE99-bot/timeledger/tree/master/exercise)
is a good place to start.

## Data

`inst/extdata` contains the annotation files of record 04015 of the
MIT-BIH Atrial Fibrillation Database (Moody and Mark 1983), distributed
by PhysioNet under the Open Data Commons Attribution License v1.0. See
`data-raw/README.md`.
