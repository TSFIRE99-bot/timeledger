# Analysis for PROTOCOL.md.  Rscript analysis.R [part] [resamples]
#   part: "tables" (default), "main", or "repeats"
# Needs timeledger, lme4 and jsonlite. Reads data.csv, writes results/.

suppressMessages({library(timeledger); library(lme4); library(parallel)})
args <- commandArgs(TRUE)
part <- if (length(args) >= 1) args[1] else "tables"
B <- if (length(args) >= 2) as.integer(args[2]) else 2000L
dir.create("results", showWarnings = FALSE)

all_rows <- read.csv("data.csv", encoding = "UTF-8")
all_rows$af <- with(all_rows, af_pos + af_neg + af_none)
all_rows$non <- with(all_rows, non_pos + non_neg + non_none)

# successes and total for each measure
MEASURES <- list(
  sens_answered = function(d) cbind(d$af_pos, d$af_pos + d$af_neg),
  af_caught     = function(d) cbind(d$af_pos, d$af),
  spec_answered = function(d) cbind(d$non_neg, d$non_neg + d$non_pos),
  non_cleared   = function(d) cbind(d$non_neg, d$non),
  answered_af   = function(d) cbind(d$af_pos + d$af_neg, d$af),
  answered_non  = function(d) cbind(d$non_pos + d$non_neg, d$non),
  answered_all  = function(d) cbind(d$af_pos + d$af_neg + d$non_pos + d$non_neg, d$af + d$non))

# ---- each device: timeledger against plain arithmetic -----------------------
# One reading is one unit of time, so each device becomes a record of N seconds.
by_timeledger <- function(d) {
  id <- paste(d$study, d$device, sep = " | ")
  seg <- do.call(rbind, lapply(seq_len(nrow(d)), function(i) {
    n <- unlist(d[i, c("af_pos", "af_neg", "af_none", "non_pos", "non_neg", "non_none")])
    end <- cumsum(n)
    data.frame(record = id[i], start = end - n, end = end,
               label = rep(c("AF", "N"), each = 3),
               response = rep(c("positive", "negative", "abstain"), 2))[n > 0, ]
  }))
  m <- tl_metrics(tl_ledger(
    tl_records(id, end = d$af + d$non, subject = d$study),
    seg[, c("record", "start", "end", "label")],
    cbind(detector = "watch", seg[, c("record", "start", "end", "response")])), level = "record")
  pick <- function(x) { k <- m[m$metric == x, ]; k$estimate[match(id, k$record)] }
  data.frame(sens_answered = pick("answered_sensitivity"), af_caught = pick("full_capture"),
             spec_answered = pick("answered_specificity"), answered_all = pick("answer_coverage"))
}
value <- function(d, m) { x <- MEASURES[[m]](d); ifelse(x[, 2] > 0, x[, 1] / x[, 2], NA) }
tl <- by_timeledger(all_rows)
for (m in names(tl)) stopifnot(isTRUE(all.equal(tl[[m]], value(all_rows, m), tolerance = 1e-12)))

rows <- data.frame(all_rows[, c("study", "device", "brand", "use", "counts", "af", "non")],
                   sapply(names(MEASURES), function(m) value(all_rows, m)))
rows$drop <- rows$sens_answered - rows$af_caught
if (part == "tables") {
  write.csv(rows, "results/devices.csv", row.names = FALSE)
  cat("timeledger and plain arithmetic agree on", nrow(rows), "rows\n")
  # order of watches tested on the same people (not Fiorina 2024: different people)
  m <- rows[rows$use == "main" & rows$study %in% c("Abu-Alrub 2022", "Mannhart 2023"), ]
  rank_in <- function(x) ave(-x, m$study, FUN = function(v) rank(v, ties.method = "min"))
  m$place_answered <- rank_in(m$sens_answered); m$place_all <- rank_in(m$af_caught)
  write.csv(m[, c("study", "device", "sens_answered", "af_caught", "place_answered", "place_all")],
            "results/order.csv", row.names = FALSE)
}

# ---- pooling ----------------------------------------------------------------
CTRL <- glmerControl(optimizer = "bobyqa", calc.derivs = FALSE)
pool <- function(d, m) {
  x <- MEASURES[[m]](d)
  d$k <- x[, 1]; d$n <- x[, 2]
  d <- d[d$n > 0, ]
  f <- suppressMessages(suppressWarnings(
    glmer(cbind(k, n - k) ~ 1 + (1 | cluster) + (1 | cluster:device), d, binomial, control = CTRL)))
  unname(plogis(fixef(f)))
}
pooled <- function(name, d, measures) {
  studies <- unique(d$study)
  if (length(studies) < 5) return(NULL)                     # protocol: no pooling below five
  d$cluster <- d$study
  est <- sapply(measures, function(m) pool(d, m))
  set.seed(20261226)
  draws <- replicate(B, sample(studies, replace = TRUE), simplify = FALSE)
  boot <- mclapply(draws, function(s) {
    b <- do.call(rbind, lapply(seq_along(s), function(i) {
      x <- d[d$study == s[i], ]; x$cluster <- i; x
    }))
    sapply(measures, function(m) tryCatch(pool(b, m), error = function(e) NA_real_))
  }, mc.cores = detectCores())
  boot <- do.call(rbind, boot)
  if (all(c("sens_answered", "af_caught") %in% measures)) {
    est["drop"] <- est["sens_answered"] - est["af_caught"]
    boot <- cbind(boot, drop = boot[, "sens_answered"] - boot[, "af_caught"])
  }
  if (all(c("spec_answered", "non_cleared") %in% measures)) {
    est["spec_drop"] <- est["spec_answered"] - est["non_cleared"]
    boot <- cbind(boot, spec_drop = boot[, "spec_answered"] - boot[, "non_cleared"])
  }
  q <- apply(boot, 2, quantile, c(.025, .975), na.rm = TRUE)
  data.frame(set = name, measure = names(est), estimate = unname(est), low = q[1, names(est)],
             high = q[2, names(est)], studies = length(studies), devices = nrow(d),
             af = sum(d$af), non = sum(d$non), failed = unname(colSums(is.na(boot))[names(est)]),
             row.names = NULL)
}

main <- all_rows[all_rows$use == "main", ]
if (part == "main") {
  write.csv(pooled("main", main, names(MEASURES)), "results/pooled_main.csv", row.names = FALSE)
}
if (part == "repeats") {
  two <- c("sens_answered", "af_caught")
  masimo <- all_rows[all_rows$device == "Masimo W1, printed table", ]
  without <- function(...) main[!main$study %in% c(...), ]
  late <- c("Bumgarner 2018", "Chen 2020", "Racine 2022", "Rajakariar 2020", "Scholten 2022")
  sets <- list(
    "only printed counts" = main[main$counts == "printed", ],
    "only the first 13 studies" = without(late),
    "without several readings per person" =
      without("Pepplinkhuizen 2022", "Bumgarner 2018", "Scholten 2022"),
    "without studies that allowed more tries" =
      without("Wouters 2025", "Rajakariar 2020", "Scholten 2022"),
    "without BASEL (Mannhart 2023)" = without("Mannhart 2023"),
    "without Badertscher 2022" = without("Badertscher 2022"),
    "without Racine 2022" = without("Racine 2022"),
    "Masimo W1 as printed" = rbind(without("Masimo W1 2026"), masimo),
    "without studies that count flutter as AF" =
      without("Doggart 2026", "Fiorina 2024", "Racine 2022", "Bumgarner 2018"),
    "with Apple 2020 and Scholten's Apple Watch" = all_rows[all_rows$use %in% c("main", "wider"), ],
    "Apple Watch only" = main[main$brand == "Apple", ],
    "Withings only" = main[main$brand == "Withings", ])
  out <- do.call(rbind, lapply(names(sets), function(s) pooled(s, sets[[s]], two)))
  write.csv(out, "results/pooled_repeats.csv", row.names = FALSE)
}
