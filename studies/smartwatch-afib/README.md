# Smartwatch AFib accuracy, with every reading counted

**Preliminary.** An AI assistant (Claude, Anthropic) did the search and first
data collection. The author has not yet checked the numbers against the papers.

A smartwatch ECG sometimes gives no answer. Many papers leave those readings out.
This study works out 13 published studies (19 watches) both ways.

| | Estimate | 95% interval |
|---|---|---|
| AFib readings caught, answered readings only | 94.2% | 89.5 to 97.0 |
| AFib readings caught, all readings | 75.8% | 68.8 to 80.9 |
| Drop | 18.4 points | 13.7 to 23.1 |
| Drop, using only counts the papers printed (5 studies) | 13.0 points | 8.5 to 23.6 |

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
| `open_check.py`, `open-check-*` | the check by hand, still to do (change 12 in the plan) |
| `checking-sheet.xlsx`, `compare_sheet.py` | the blind version of that check, not used |
| `page/` | the one-page summary |

## Run it

```bash
python3 screen.py && python3 reconstruct.py && python3 data.py
Rscript analysis.R tables && Rscript analysis.R main && Rscript analysis.R repeats
python3 check.py && python3 reviews.py && (cd page && python3 build.py)
```

The two pooling steps take about 2 and 6 minutes on four cores.
