# Try timeledger on one 24-hour recording

This takes about 45 minutes. You need R and an internet connection. You do not
need to know anything about heart rhythms: atrial fibrillation (AF) is an event
that comes and goes, and two detectors, A and B, tried to find it in the same
recording.

The package is being tested here, so anything that confuses you is useful. Use
only the help pages and the two vignettes (`browseVignettes("timeledger")`).

## Set up

Paste this into R. It downloads about 600 kB into a temporary folder.

```r
install.packages("timeledger")
library(timeledger)

setwd(tempdir())
physionet <- "https://physionet.org/files/ltafdb/1.0.0/"
download.file(paste0(physionet, "122.hea"), "122.hea", mode = "wb")
download.file(paste0(physionet, "122.atr"), "122.atr", mode = "wb")
download.file(paste0("https://raw.githubusercontent.com/TSFIRE99-bot/",
                     "timeledger/master/exercise/predictions_122.csv"),
              "predictions_122.csv")

hea <- read_wfdb_header("122.hea")
reference <- wfdb_rhythm_intervals(read_wfdb_ann("122.atr"), "122",
                                   fs = hea$fs, end_sample = hea$n_samples)
predictions <- read.csv("predictions_122.csv", na.strings = "")
records <- tl_records("122", start = 0, end = hea$n_samples / hea$fs)
```

Times are in seconds. In `reference`, AF has the label `"(AFIB"`, and
`"(unlabelled)"` marks time for which the true rhythm is not known.

## Tasks

1. Build a ledger with both detectors and check that its time adds up.
2. Compare the two detectors. Which is better, and by what measure?
3. Explain in one or two sentences why they differ so much in the share of all
   AF time they captured when their sensitivities on answered time are close.
4. Pick any false alarm of detector B and show the time intervals behind it.
5. Find out how much AF time is left out when the detectors are compared only
   on time they both answered.

## Tell the author

Open a
[feedback issue](https://github.com/TSFIRE99-bot/timeledger/issues/new?template=feedback.yml),
or reply to whoever sent you this page. Say how long each task took, where you
got stuck, and what you would change. Unfinished tasks count too.

## Data

Record 122 of the Long Term AF Database (Petrutiu, Sahakian and Swiryn 2007),
distributed by PhysioNet under the Open Data Commons Attribution License v1.0.
`predictions_122.csv` is made by `make_predictions.R`.
