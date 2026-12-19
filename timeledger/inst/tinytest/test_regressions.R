# Defects found in 0.1.0 and fixed in 0.1.1. Each block fails on 0.1.0.
fx <- tl_fixture("two_detectors")
led <- tl_ledger(fx$records, fx$reference, fx$predictions, time_unit = "min")
eps_of <- function(l, d) {
  x <- tl_metrics(l, tl_match(l), level = "pooled")
  x <- x[x$metric == "episode_sensitivity" & x$detector == d, ]
  c(x$numerator, x$denominator)
}

# Keeping one detector's rows keeps that detector's episode results.
for (d in c("A", "B")) {
  expect_equal(eps_of(led[led$detector == d, ], d), eps_of(led, d))
}
expect_equal(attr(led[led$detector == "B", ], "detectors"), "B")
expect_equal(nrow(tl_match(led[0, ])$episodes), 0L)

# Keeping one record drops the other records' episodes.
two <- function(ids) {
  list(records = tl_records(ids, 0, 10),
       reference = data.frame(record = rep(ids, each = 2), start = c(0, 5),
                              end = c(5, 10), label = c("AF", "N")),
       predictions = data.frame(record = ids, detector = "D", start = 0,
                                end = 10, response = "positive"))
}
w <- two(c("x", "y"))
lw <- tl_ledger(w$records, w$reference, w$predictions)
expect_equal(unique(tl_match(lw[lw$record == "x", ])$episodes$record), "x")

# Identifiers may contain "+", with and without merged episodes.
plus <- function(id, gap = 0) {
  rec <- tl_records(id, 0, 100)
  ref <- data.frame(record = id, start = c(0, 10, 20, 22, 30),
                    end = c(10, 20, 22, 30, 100),
                    label = c("N", "AF", "N", "AF", "N"))
  prd <- data.frame(record = id, detector = "D", start = c(0, 12, 28),
                    end = c(12, 28, 100), issued_at = c(0, 12, 28),
                    response = c("negative", "positive", "negative"))
  l <- tl_ledger(rec, ref, prd)
  m <- tl_match(l, episode_merge_gap = gap)
  list(l = l, m = m)
}
for (gap in c(0, 5)) {
  a <- plus("rec1", gap)
  b <- plus("rec+1", gap)
  cols <- c("eligible", "detected", "overlap", "latency", "latency_status")
  expect_equal(b$m$episodes[, cols], a$m$episodes[, cols])
  expect_true(all(b$m$episodes$eligible))
  expect_equal(nrow(tl_explain(b$l, b$m, episode = b$m$episodes$episode_id[1])),
               nrow(tl_explain(a$l, a$m, episode = a$m$episodes$episode_id[1])))
}

# A match saved by 0.1.0 has no member map and can still be explained.
old <- plus("rec1", 5)
old$m$member_map <- NULL
expect_equal(nrow(tl_explain(old$l, old$m, episode = "rec1:e001")),
             nrow(tl_explain(old$l, plus("rec1", 5)$m, episode = "rec1:e001")))

# The rhythm in force when the reference period starts is kept.
ann <- data.frame(sample = c(0, 1000, 90000), symbol = "+",
                  aux = c("(N", "(AFIB", "(N"))
r <- wfdb_rhythm_intervals(ann, "r", 250, 200000, start_sample = 75000)
expect_equal(r$label, c("(AFIB", "(N"))
expect_equal(r$start_sample, c(75000, 90000))
r <- wfdb_rhythm_intervals(ann, "r", 250, 200000, start_sample = 90000)
expect_equal(r$label, "(N")
r <- wfdb_rhythm_intervals(ann[-1, ], "r", 250, 200000, start_sample = 500)
expect_equal(r$label, c("(unlabelled)", "(AFIB", "(N"))

# Totals by a column with missing values still cover the target period.
s <- summary(led, by = "response_reason")
expect_equal(as.numeric(tapply(s$share, s$detector, sum)), c(1, 1))
expect_true(anyNA(s$response_reason))

# A record without a subject would vanish from the bootstrap.
expect_error(tl_ledger(tl_records(c("x", "y"), 0, 10, subject = c("s1", NA)),
                       w$reference, w$predictions), "subject")
cb <- tl_contributions(lw)
cb$subject[1] <- NA
expect_error(tl_bootstrap(cb, "full_capture", B = 5), "subject")

# An event label that occurs nowhere in the reference is reported.
lt <- tl_ledger(w$records, w$reference, w$predictions, event = "(AFIB")
iss <- attr(lt, "issues")
expect_equal(iss$severity, "note")
expect_true(grepl("AF, N", iss$detail, fixed = TRUE))
expect_true(any(grepl("note=1", capture.output(print(lt)))))
expect_equal(nrow(attr(lw, "issues")), 0L)

# Row-binding ledgers loses the second one's records: refuse to score it.
one <- function(id) {
  z <- two(id)
  tl_ledger(z$records, z$reference, z$predictions)
}
both <- rbind(one("x"), one("y"))
expect_error(tl_match(both), "one call to tl_ledger")
expect_error(tl_metrics(both), "one call to tl_ledger")
expect_error(tl_check(both), "one call to tl_ledger")

# Annotations that the format cannot hold are refused, not written as junk.
tf <- tempfile()
expect_error(write_wfdb_ann(tf, data.frame(sample = c(1, 5), symbol = c("N", "zz"))),
             "zz")
expect_error(write_wfdb_ann(tf, data.frame(sample = 1, symbol = "+",
                                           aux = strrep("x", 300))), "255")
expect_false(file.exists(tf))
