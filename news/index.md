# Changelog

## timeledger 0.1.1

This version fixes defects in 0.1.0. The author found them after the
release. If you used 0.1.0, please update and run your analysis again.

### Fixes that can change results

- Times that differ only by floating-point rounding, such as `0.1 + 0.2`
  and `0.3`, are the same time. Before, windows written as start + width
  could be refused as overlapping, one alarm could be counted as
  several, and an alarm that only touched an episode could detect it.
  Limits such as `merge_gap` and `min_episode_time` now also hold for
  gaps and durations equal to the limit.
- Keeping only some detectors or records of a ledger no longer makes
  [`tl_match()`](https://tsfire99-bot.github.io/timeledger/reference/tl_match.md)
  and
  [`tl_metrics()`](https://tsfire99-bot.github.io/timeledger/reference/tl_metrics.md)
  report that there are no eligible episodes. This holds for
  `led[led$detector == "B", ]` and for
  [`dplyr::filter()`](https://dplyr.tidyverse.org/reference/filter.html).
- `led["start"]` and `led[c("record", "start")]` pick columns, as in any
  data frame. They used to return one row of missing values.
- [`tl_metrics()`](https://tsfire99-bot.github.io/timeledger/reference/tl_metrics.md)
  and
  [`tl_contributions()`](https://tsfire99-bot.github.io/timeledger/reference/tl_contributions.md)
  refuse a `match` that lacks some of the ledger’s records or detectors.
  Those used to get a false-alarm rate of 0.
- Alarm rates per hour leave the `learning_period` of the match out of
  the hours, as they already did for the alarms. The rates were too low
  before. Results without a learning period do not change.
- Record and episode identifiers that contain `+` are matched correctly.
  Their episodes were previously treated as ineligible.
  [`tl_match()`](https://tsfire99-bot.github.io/timeledger/reference/tl_match.md)
  results have a new element, `member_map`, that links merged episodes
  to the original ones.
- [`wfdb_rhythm_intervals()`](https://tsfire99-bot.github.io/timeledger/reference/wfdb_rhythm_intervals.md)
  with a `start_sample` after the first rhythm annotation uses the
  rhythm in force at that sample. It was previously labelled
  `"(unlabelled)"` until the next annotation.
- A missing `subject` in
  [`tl_records()`](https://tsfire99-bot.github.io/timeledger/reference/tl_records.md)
  is an error.
  [`tl_bootstrap()`](https://tsfire99-bot.github.io/timeledger/reference/tl_bootstrap.md)
  used to leave such records out.
- [`summary()`](https://rdrr.io/r/base/summary.html) of a ledger keeps
  groups whose `by` value is missing, for example answered time when
  `by = "response_reason"`, so shares add up to 1.

### New checks and messages

- [`tl_ledger()`](https://tsfire99-bot.github.io/timeledger/reference/tl_ledger.md)
  warns about event rows without an identifier when the reference has an
  `episode` column, because they are in no episode count.
- [`tl_ledger()`](https://tsfire99-bot.github.io/timeledger/reference/tl_ledger.md)
  records a note when `"(unlabelled)"` time counts as non-event, and a
  note listing the labels present when no reference label matches
  `event`.
- `on_warning = "error"` also stops for answers given while input was
  declared unavailable.
- Scoring row-bound ledgers is an error that explains what to do,
  because the episodes of the second ledger were lost.
- A missing detector name, and episode metrics in
  [`tl_bootstrap()`](https://tsfire99-bot.github.io/timeledger/reference/tl_bootstrap.md)
  without a match, give a clear error.
- [`write_wfdb_ann()`](https://tsfire99-bot.github.io/timeledger/reference/read_wfdb_ann.md)
  refuses unknown symbols and `aux` strings longer than 255 bytes.
- The help page of
  [`tl_record_mean()`](https://tsfire99-bot.github.io/timeledger/reference/tl_record_mean.md)
  no longer mentions a `by` argument that does not exist.

## timeledger 0.1.0

CRAN release: 2026-12-14

- First release: time ledger, metrics with denominators, one-to-one and
  any-overlap matching, paired comparisons, subject bootstrap, WFDB
  adapter and epicmp-compatible AF statistics.
