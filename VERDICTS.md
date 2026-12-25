# Two verdicts (updated 2026-12-19)

## 1. Software complete: yes

Verified, not assumed:

* `R CMD check --as-cran`, including vignettes and the PDF manual, on GitHub
  Actions: Ubuntu (R release and R devel), macOS and Windows (R release). See
  the R-CMD-check workflow of the latest commit.
* 328 test expectations, all passing, covering the mandatory
  100-minute fixture, the zero-overlap burden fixture, every edge case in the
  specification, shift/split/shuffle invariants, input validation, WFDB round
  trips, print/plot methods, and an independent brute-force implementation
  compared on 300 random timelines. Test coverage 92.3% (covr, in the
  pkgdown-coverage workflow). The check ends with Status: 1 NOTE (the HTML
  manual check skips HTML Tidy and math rendering, which the runner lacks).
* The epicmp-compatible mode agrees with the compiled WFDB 10.7.0 `epicmp` in
  218 of 218 record-by-policy comparisons.
* harbinger 2.3.717, yardstick 1.5.0 and ivs 0.2.0 were executed in CI on the
  same inputs (`results/comparators/r_toolkits.csv`).
* The article renders with rjtools to 10 pages and passes every rjtools
  structural check (file names, title case, sentence-case sections, plain-text
  abstract, motivation letter, cited packages available).
* Documentation website built by pkgdown (served once the repository is
  public), CITATION file, NEWS, cran-comments.md, a frozen analysis plan,
  a SHA-256 data manifest and a single reproduction script.

## 2. Ready for The R Journal: not yet

Checked against journal.r-project.org/submissions.html on 2026-12-19.

1. **CRAN availability: done.** Version 0.1.0 was published on 2026-12-14.
2. **Maturity: open.** Short time on CRAN, little release history and no recent
   development are listed as common reasons for desk rejection. Version 0.1.1 is
   prepared and fixes real defects. CRAN asks for updates no more than every one
   to two months, so it can go in from about 2027-01-14.
3. **Use by others: open.** The journal asks for evidence such as citations, use
   in research, or issues and requests from users. None exists yet. The exercise
   (`exercise/`) and messages (`paper/OUTREACH_DRAFTS.md`) are ready.
4. **Scope: a risk.** "A niche application that may be better suited to a
   domain-specific journal" is another listed reason for rejection. An example
   from outside heart monitoring by someone else would be the best answer.

The article renders, passes the rjtools checks and reproduces from saved
results. Submitting before items 2 and 3 are met would probably end in desk
rejection.
