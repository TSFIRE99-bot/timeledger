# Writes exercise/predictions_122.csv: the responses of the two detector
# policies of the article on LTAFDB record 122, with neutral names.
# Run from the repository root after data-raw's download script.
source("analysis/common.R")
r <- load_record("rawdata/ltafdb", "122")
p <- record_inputs(r)$predictions
p$detector <- c(A_answer = "A", B_quality = "B")[p$detector]
p[c("start", "end", "issued_at")] <- round(p[c("start", "end", "issued_at")], 3)
write.csv(p[, c("record", "detector", "start", "end", "response", "reason",
                "issued_at")],
          "exercise/predictions_122.csv", row.names = FALSE, na = "")
