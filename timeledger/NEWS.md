# timeledger (development version)

These defects were found by the author while testing 0.1.0 after its release.
The first four could change a result without any warning.

* Keeping only some detectors of a ledger, as in
  `led[led$detector == "B", ]`, no longer makes `tl_match()` and
  `tl_metrics()` report that there are no eligible episodes. The record and
  detector information of a ledger now follows the rows that are kept.
* Record and episode identifiers that contain `+` are matched correctly. Their
  episodes were previously treated as ineligible. `tl_match()` results have a
  new element, `member_map`, that links merged episodes to the original ones.
* `wfdb_rhythm_intervals()` with a `start_sample` after the first rhythm
  annotation uses the rhythm in force at that sample. It was previously
  labelled `"(unlabelled)"` until the next annotation.
* A missing `subject` in `tl_records()` is an error. `tl_bootstrap()` used to
  leave such records out.
* `summary()` of a ledger keeps groups whose `by` value is missing, for example
  answered time when `by = "response_reason"`, so shares add up to 1.
* Scoring row-bound ledgers is an error that explains what to do, because the
  episodes of the second ledger were lost.
* `tl_ledger()` records a note listing the labels present when no reference
  label matches `event`.
* `write_wfdb_ann()` refuses unknown symbols and `aux` strings longer than 255
  bytes.

# timeledger 0.1.0

* First release: time ledger, metrics with denominators, one-to-one and
  any-overlap matching, paired comparisons, subject bootstrap, WFDB adapter and
  epicmp-compatible AF statistics.
