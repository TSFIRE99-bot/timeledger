# Changelog

## timeledger (development version)

These defects were found by the author while testing 0.1.0 after its
release. The first four could change a result without any warning.

- Keeping only some detectors of a ledger, as in
  `led[led$detector == "B", ]`, no longer makes
  [`tl_match()`](https://tsfire99-bot.github.io/timeledger/reference/tl_match.md)
  and
  [`tl_metrics()`](https://tsfire99-bot.github.io/timeledger/reference/tl_metrics.md)
  report that there are no eligible episodes. The record and detector
  information of a ledger now follows the rows that are kept.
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
- Scoring row-bound ledgers is an error that explains what to do,
  because the episodes of the second ledger were lost.
- [`tl_ledger()`](https://tsfire99-bot.github.io/timeledger/reference/tl_ledger.md)
  records a note listing the labels present when no reference label
  matches `event`.
- [`write_wfdb_ann()`](https://tsfire99-bot.github.io/timeledger/reference/read_wfdb_ann.md)
  refuses unknown symbols and `aux` strings longer than 255 bytes.

## timeledger 0.1.0

CRAN release: 2026-12-14

- First release: time ledger, metrics with denominators, one-to-one and
  any-overlap matching, paired comparisons, subject bootstrap, WFDB
  adapter and epicmp-compatible AF statistics.
