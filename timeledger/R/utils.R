# Internal constants and helpers ------------------------------------------------

.ref_states  <- c("event", "nonevent", "unknown")
.obs_states  <- c("available", "unavailable", "unknown")
.resp_states <- c("positive", "negative", "abstain", "no_input", "unknown")
.answered    <- c("positive", "negative")
.missing_meanings <- c("unknown", "abstain", "negative", "no_input")

.unit_seconds <- function(unit) {
  switch(unit, ms = 0.001, s = 1, min = 60, h = 3600,
         stop("`time_unit` must be one of \"ms\", \"s\", \"min\" or \"h\".",
              call. = FALSE))
}

# Convert a duration expressed in `time_unit` to hours / minutes.
.to_hours <- function(x, time_unit) x * .unit_seconds(time_unit) / 3600
.to_minutes <- function(x, time_unit) x * .unit_seconds(time_unit) / 60

.require_cols <- function(df, cols, name) {
  if (!is.data.frame(df)) {
    stop(sprintf("`%s` must be a data frame.", name), call. = FALSE)
  }
  miss <- setdiff(cols, names(df))
  if (length(miss)) {
    stop(sprintf("`%s` is missing required column(s): %s.", name,
                 paste(miss, collapse = ", ")), call. = FALSE)
  }
  invisible(TRUE)
}

.issue <- function(severity, table, record, row, issue, detail = "") {
  n <- max(length(record), length(row), length(issue), 1L)
  if (!length(record)) record <- NA_character_
  if (!length(row)) row <- NA_integer_
  data.frame(severity = rep_len(severity, n), table = rep_len(table, n),
             record = rep_len(as.character(record), n),
             row = rep_len(as.integer(row), n),
             issue = rep_len(issue, n), detail = rep_len(as.character(detail), n),
             stringsAsFactors = FALSE)
}

.empty_issues <- function() {
  data.frame(severity = character(), table = character(), record = character(),
             row = integer(), issue = character(), detail = character(),
             stringsAsFactors = FALSE)
}

# A ratio that keeps its numerator, denominator and an explicit reason when it
# cannot be computed.
.ratio <- function(num, den, zero_reason) {
  est <- ifelse(den > 0, num / den, NA_real_)
  why <- ifelse(den > 0, NA_character_, zero_reason)
  list(estimate = est, reason = why)
}

.group_key <- function(...) {
  do.call(paste, c(list(...), sep = "\r"))
}

# Two times that differ by no more than this are the same instant: 0.1 + 0.2
# and 0.3 differ by one rounding error. 64 rounding errors of the largest time
# is 1e-9 s for a day in seconds, far below any sampling interval.
.time_tol <- function(x) {
  x <- x[is.finite(x)]
  if (length(x)) 64 * .Machine$double.eps * max(abs(x)) else 0
}

# Make times of one record that differ only by rounding identical, across the
# record table and all interval tables. Without this, windows written as
# start + width leave gaps and overlaps of about 1e-16, which split alarms and
# make intervals that only touch overlap. Tables without the needed columns are
# passed through; .prepare_stream() reports them.
.snap_times <- function(records, streams) {
  tabs <- c(list(records), streams)
  has <- vapply(tabs, function(d) {
    is.data.frame(d) && all(c("record", "start", "end") %in% names(d))
  }, NA)
  num <- function(v) suppressWarnings(as.numeric(v))
  times <- lapply(tabs[has], function(d) c(num(d$start), num(d$end)))
  id <- unlist(lapply(tabs[has], function(d) rep(as.character(d$record), 2)))
  v <- unlist(times)
  # Numbers, not names, so that sorting does not depend on the locale.
  id <- match(id, unique(id), incomparables = NA)
  use <- which(!is.na(id) & is.finite(v))
  o <- use[order(id[use], v[use])]
  n <- length(o)
  if (n > 1) {
    r <- id[o]
    s <- v[o]
    size <- pmax(abs(s), abs(s[!duplicated(r)])[cumsum(!duplicated(r))],
                 abs(s[!duplicated(r, fromLast = TRUE)])[cumsum(!duplicated(r))])
    near <- c(FALSE, r[-1] == r[-n] &
                diff(s) <= 64 * .Machine$double.eps * size[-1])
    v[o] <- s[!near][cumsum(!near)]
    at <- 0L
    for (k in which(has)) {
      m <- nrow(tabs[[k]])
      a <- v[at + seq_len(m)]
      b <- v[at + m + seq_len(m)]
      if (!identical(c(a, b), times[[match(k, which(has))]])) {
        tabs[[k]]$start <- a
        tabs[[k]]$end <- b
      }
      at <- at + 2L * m
    }
  }
  list(records = tabs[[1]], streams = tabs[-1])
}

# End of the learning period of each record of a ledger, placed on an existing
# interval boundary when it differs from it only by rounding.
.learning_end <- function(ledger, learning_period) {
  rec <- attr(ledger, "records")
  end <- rec$start + learning_period
  if (learning_period <= 0) return(stats::setNames(end, rec$record))
  starts <- split(ledger$start, ledger$record)
  for (i in seq_along(end)) {
    b <- starts[[rec$record[i]]]
    j <- which.min(abs(b - end[i]))
    if (length(j) && abs(b[j] - end[i]) <= .time_tol(c(b, end[i]))) end[i] <- b[j]
  }
  stats::setNames(end, rec$record)
}

.ledger_attrs <- c("records", "reference_rows", "prediction_rows",
                   "observation_rows", "detectors", "settings", "issues",
                   "restrictions")

# Make the record and detector attributes describe the rows a ledger has. Rows
# can be dropped without `[.tl_ledger` being called, for example by dplyr.
.sync_ledger <- function(ledger) {
  if (!nrow(ledger)) return(ledger)
  dets <- attr(ledger, "detectors")
  if (!all(dets %in% ledger$detector)) {
    attr(ledger, "detectors") <- intersect(dets, ledger$detector)
  }
  ids <- unique(ledger$record)
  if (!all(attr(ledger, "records")$record %in% ids)) {
    for (a in c("records", "reference_rows", "prediction_rows",
                "observation_rows")) {
      tab <- attr(ledger, a)
      attr(ledger, a) <- tab[tab$record %in% ids, , drop = FALSE]
    }
  }
  ledger
}

# A ledger is scored together with the record table and detector names stored
# in its attributes. rbind() keeps only the first ledger's attributes, so rows
# from another ledger would be dropped from the episode counts. Returns the
# ledger with attributes that match its rows.
.check_ledger <- function(ledger) {
  stopifnot(inherits(ledger, "tl_ledger"))
  stray <- !all(unique(ledger$record) %in% attr(ledger, "records")$record) ||
    !all(unique(ledger$detector) %in% attr(ledger, "detectors"))
  if (stray) {
    stop("The ledger has rows for records or detectors it was not built with. ",
         "To combine data, bind the input tables and make one call to tl_ledger().",
         call. = FALSE)
  }
  .sync_ledger(ledger)
}

# Run identifiers: a new run starts whenever `new` is TRUE.
.run_id <- function(new) cumsum(new)
