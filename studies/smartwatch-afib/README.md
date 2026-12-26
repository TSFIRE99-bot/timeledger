# Smartwatch AFib accuracy, with every reading counted

**Preliminary.** An AI assistant (Claude, Anthropic) did the search and first
data collection. The author has not yet checked the numbers against the papers.

A smartwatch ECG sometimes gives no answer. Many papers leave those readings out.
This study works out 18 published studies (24 watches) both ways.

| | Estimate | 95% interval |
|---|---|---|
| AFib readings caught, answered readings only | 94.1% | 90.9 to 96.4 |
| AFib readings caught, all readings | 77.2% | 71.4 to 81.4 |
| Drop | 16.9 points | 13.2 to 21.1 |
| Drop, using only counts the papers printed (8 studies) | 14.8 points | 9.9 to 20.9 |
| Drop, using only the first 13 studies | 18.4 points | 13.7 to 23.1 |

Five studies were added after the result for the first 13 was known (change 13 in
the plan).

An unanswered reading is not a wrong answer, and a person can try again.

The idea is not new. Doggart et al. (10.1016/j.hrthm.2025.11.003) set out how to
report these readings and applied it at one hospital. This adds the same
calculation for many studies, and shows that two earlier reviews used different
versions of the same study's result.

## Files

| File | What it is |
|---|---|
| `PROTOCOL.md` | the plan, and every change to it |
| `screening.csv` | all 425 search results, each with a decision and reason |
| `data.csv`, `studies.csv`, `quality.csv` | the counts, the studies, the bias ratings |
| `reconstruct.py` | works out counts that a paper did not print |
| `analysis.R` | the measures (with timeledger) and the pooling |
| `check.py` | repeats the pooling with separate code |
| `reviews.py` | which version of each result two earlier reviews used |
| `open_check.py`, `open-check-*` | the check by hand, still to do (changes 12 and 13 in the plan) |
| `checking-sheet.xlsx`, `compare_sheet.py` | the blind version of that check, not used |
| `page/` | the one-page summary |

## Run it

```bash
python3 screen.py && python3 reconstruct.py && python3 data.py
Rscript analysis.R tables && Rscript analysis.R main && Rscript analysis.R repeats
python3 check.py && python3 reviews.py && (cd page && python3 build.py)
```

The two pooling steps take several minutes each on four cores.
