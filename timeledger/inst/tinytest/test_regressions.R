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

# Other packages (dplyr among them) filter a ledger without calling its `[`
# method, so the attributes still describe the full ledger. Results must follow
# the rows.
stale <- function(l, keep) {
  y <- as.data.frame(l)[keep, ]
  a <- attributes(l)
  a$row.names <- attr(y, "row.names")
  attributes(y) <- a
  y
}
b <- stale(led, led$detector == "B")
expect_equal(eps_of(b, "B"), eps_of(led, "B"))
expect_equal(nrow(tl_episodes(b)), nrow(tl_episodes(led)))
expect_equal(unique(tl_match(stale(lw, lw$record == "y"))$episodes$record), "y")
expect_equal(tl_compare(stale(led, led$detector != "none"))$table,
             tl_compare(led)$table)

mb <- tl_match(led, learning_period = 5)
id <- mb$episodes$episode_id[1]
expect_equal(tl_explain(b, mb, episode = id)$start,
             tl_explain(led[led$detector == "B", ], mb, episode = id)$start)

# One index picks columns, as in any data frame.
expect_equal(led["duration"], as.data.frame(led)["duration"])
expect_equal(led[c("record", "start")], as.data.frame(led)[c("record", "start")])
expect_equal(led[3:4], as.data.frame(led)[3:4])
expect_inherits(led[names(led)], "tl_ledger")
expect_equal(nrow(led[1:3, ]), 3L)

# A match that lacks some of the ledger's detectors or records used to give
# those a false-alarm rate of 0.
expect_error(tl_metrics(led, tl_match(led[led$detector == "A", ])), "match")
expect_error(tl_metrics(lw, tl_match(lw[lw$record == "x", ])), "match")
mA <- tl_match(led)
expect_equal(tl_metrics(led[led$detector == "A", ], mA)$estimate,
             tl_metrics(led[led$detector == "A", ],
                        tl_match(led[led$detector == "A", ]))$estimate)
mA$scored <- NULL                       # saved by 0.1.0
expect_equal(tl_metrics(led, mA)$estimate, tl_metrics(led, tl_match(led))$estimate)

# Times that differ only by floating-point rounding are the same time. Windows
# written as start + width leave gaps and overlaps of about 1e-16.
k <- 0:49
for (origin in c(0, 1e5, 1.7e9)) {
  wn <- data.frame(record = "r", detector = "D", start = origin + k * 0.1,
                   end = origin + k * 0.1 + 0.1, response = "positive")
  rc <- tl_records("r", origin, origin + 5)
  rf <- data.frame(record = "r", start = origin + c(0, 1, 4),
                   end = origin + c(1, 4, 5), label = c("N", "AF", "N"))
  l <- tl_ledger(rc, rf, wn)
  expect_equal(nrow(tl_alarms(l)), 1L)
  expect_equal(nrow(attr(l, "issues")), 0L)
  expect_true(tl_check(l)$ok)
  expect_equal(nrow(tl_validate(rc, rf, wn)), 0L)
  wn$response[k >= 20] <- "negative"
  expect_equal(nrow(tl_alarms(tl_ledger(rc, rf, wn))), 1L)
}
# 0.1 + 0.2 is not 0.3 in floating point: this alarm only touches the episode.
rc <- tl_records("r", 0, 1)
rf <- data.frame(record = "r", start = c(0, 0.3, 0.6), end = c(0.3, 0.6, 1),
                 label = c("N", "AF", "N"))
tch <- data.frame(record = "r", detector = "D", start = 0, end = 0.1 + 0.2,
                  response = "positive")
m <- tl_match(tl_ledger(rc, rf, tch, missing = "negative"))
expect_false(m$episodes$detected)
expect_equal(m$alarms$status, "false")
# An episode whose reference rows meet up to rounding is one episode.
rf2 <- data.frame(record = "r", start = c(0, 0.1, 0.3), label = c("N", "AF", "AF"),
                  end = c(0.1, 0.1 + 0.2, 0.9))
expect_equal(nrow(tl_episodes(tl_ledger(rc, rf2, tch))), 1L)
# Results do not depend on the unit or the clock origin. The same random
# recording is scored in whole steps and in decimal steps from a later origin.
set.seed(20261225)
for (i in 1:12) {
  n <- 40
  st <- sample(c("N", "AF", "unknown"), n, TRUE, c(0.5, 0.4, 0.1))
  rs <- sample(c("positive", "negative", "abstain"), n, TRUE, c(0.4, 0.45, 0.15))
  u <- c(0.1, 0.7, 1 / 3)[i %% 3 + 1]
  org <- c(0, 1.7e9)[i %% 2 + 1]
  g <- c(1, 2, 2, 2, 3)
  score <- function(from, step) {
    s <- from + (seq_len(n) - 1) * step
    l <- tl_ledger(tl_records("r", from, from + n * step),
                   data.frame(record = "r", start = s, end = s + step, label = st),
                   data.frame(record = "r", detector = "D", start = s,
                              end = s + step, response = rs))
    tl_match(l, episode_merge_gap = g[1] * step, alarm_merge_gap = g[2] * step,
             alarm_min_duration = g[3] * step, min_episode_time = g[4] * step,
             learning_period = g[5] * step)
  }
  a <- score(0, 1)
  b <- score(org, u)
  cols <- c("episode_id", "eligible", "detected", "alarm_id", "n_alarms")
  expect_equal(b$episodes[, cols], a$episodes[, cols])
  expect_equal(b$alarms[, c("alarm_id", "status", "episode_id")],
               a$alarms[, c("alarm_id", "status", "episode_id")])
}
# Real gaps stay, however short they are for the unit.
gp <- data.frame(record = "r", detector = "D", start = c(0, 0.5 + 1e-9),
                 end = c(0.5, 1), response = "positive")
expect_equal(nrow(tl_alarms(tl_ledger(rc, rf, gp))), 2L)

# Alarm rates leave the learning period out of the hours as well.
lp <- tl_ledger(tl_records("r", 0, 2),
                data.frame(record = "r", start = 0, end = 2, label = "N"),
                data.frame(record = "r", detector = "D", start = c(0, 1.5, 1.6),
                           end = c(1.5, 1.6, 2),
                           response = c("negative", "positive", "negative")),
                time_unit = "h")
rate <- function(x) {
  tl_get(x, c("false_alarms_per_answered_hour", "false_alarms_per_known_hour",
              "unmatched_alarms_per_answered_hour"))$estimate
}
expect_equal(rate(tl_metrics(lp, tl_match(lp, learning_period = 1))), c(1, 1, 1))
expect_equal(rate(tl_metrics(lp, tl_match(lp))), c(0.5, 0.5, 0.5))
expect_equal(tl_get(tl_metrics(lp, tl_match(lp, learning_period = 1)),
                    "answer_coverage")$denominator, 2)

# Event time without an episode identifier is not in any episode count.
ep <- data.frame(record = "r", start = c(0, 0.2, 0.4, 0.6, 0.8),
                 end = c(0.2, 0.4, 0.6, 0.8, 1),
                 label = c("N", "AF", "N", "AF", "N"),
                 episode = c(NA, "e1", NA, NA, NA))
iss <- attr(tl_ledger(rc, ep, tch), "issues")
expect_equal(iss$severity, "warning")
expect_equal(iss$row, 4L)
expect_true(grepl("episode", iss$issue))

# Unlabelled time that counts as non-event is pointed out.
un <- data.frame(record = "r", start = c(0, 0.2), end = c(0.2, 1),
                 label = c("(unlabelled)", "AF"))
expect_true(any(grepl("(unlabelled)", attr(tl_ledger(rc, un, tch), "issues")$detail,
                      fixed = TRUE)))
expect_equal(nrow(attr(tl_ledger(rc, un, tch, unknown = "(unlabelled)"),
                       "issues")), 0L)

# `on_warning = "error"` covers answers given without input.
nip <- data.frame(record = "r", start = 0, end = 1, status = "unavailable")
expect_error(tl_ledger(rc, rf, tch, nip, on_warning = "error"),
             "declared unavailable")

# Clear errors instead of failures deep inside.
nd <- rbind(tch, tch)
nd$detector[2] <- NA
expect_error(tl_ledger(rc, rf, nd), "missing or non-finite value")
expect_error(tl_ledger(rc, rf, NULL), "`predictions` must be a data frame")
expect_error(tl_bootstrap(tl_contributions(led), "episode_sensitivity", B = 5),
             "match")
