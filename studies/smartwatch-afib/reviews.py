"""Which version of a study's result did earlier reviews use? (Exploratory.)

Two meta-analyses print the sensitivity and specificity they took from each study.
For each study that is also in data.csv, this script checks which of our two
calculations the printed pair fits: answered readings only, or all readings.
A pair fits if both numbers are within 1 point. Writes results/reviews.csv.
"""
import csv

SHAHID = "Shahid 2025, JACC Advances"        # 10.1016/j.jacadv.2024.101538, table 1
LUO = "Luo 2025, Ann Med Surg"               # 10.1097/ms9.0000000000003155, table 3
ENTRIES = [
    (SHAHID, "Mannhart 2023", "Apple Watch 6", 93, 96),
    (SHAHID, "Pepplinkhuizen 2022", "Apple Watch 6", 93.5, 100),
    (SHAHID, "Abu-Alrub 2022", "Apple Watch 5", 90, 95),
    (SHAHID, "Apple 2020", "Apple Watch, ECG 1.0", 98.3, 99),
    (SHAHID, "Racine 2022", "Apple Watch 5", 97, 88),
    (SHAHID, "Scholten 2022", "Apple Watch 5", 93, 96),
    (LUO, "Mannhart 2023", "Apple Watch 6", 85, 75),
    (LUO, "Mannhart 2023", "Galaxy Watch 3", 85, 75),
    (LUO, "Mannhart 2023", "ScanWatch", 58, 75),
    (LUO, "Mannhart 2023", "Fitbit Sense", 66, 79),
    (LUO, "Abu-Alrub 2022", "Apple Watch 5", 87, 86),
    (LUO, "Abu-Alrub 2022", "Galaxy Watch Active 3", 88, 81),
    (LUO, "Abu-Alrub 2022", "Move ECG", 78, 80),
    (LUO, "Briosa e Gala 2025", "Apple Watch 6", 67.4, 74.9),
    (LUO, "Fiorina 2024", "Apple Watch 4, ECG 1.0", 61, 97),
    (LUO, "Campo 2022", "ScanWatch", 96.3, 100),
    (LUO, "Badertscher 2022", "ScanWatch", 76, 99),
    (LUO, "Bumgarner 2018", "KardiaBand", 93, 84),
    (LUO, "Racine 2022", "Apple Watch 5", 69, 81),
    (LUO, "Rajakariar 2020", "KardiaBand", 94.4, 81.9),
]
# Pairs that fit neither calculation within 1 point, looked up in the source.
LOOKED_UP = {
    (SHAHID, "Abu-Alrub 2022"): ("unclear", "the paper gives 95 and 90 for cardiologists reading "
        "the Apple tracings, so these may be those two numbers swapped"),
    (SHAHID, "Racine 2022"): ("unclear", "the paper gives 88 and 98 for the watch, and 97 and 89 for "
        "a doctor reading its tracings"),
    (SHAHID, "Scholten 2022"): ("unclear", "the paper gives 94.4 and 98.2 for the watch. 93.2 and 95.9 "
        "are for cardiologists reading only the tracings the watch could not interpret"),
    (LUO, "Rajakariar 2020"): ("all readings", "the paper's figure with unclassified readings counted "
        "as wrong. It leaves out nine more people whose tracing could not be analysed"),
    (LUO, "Briosa e Gala 2025"): ("all readings", "from an earlier meeting abstract of the same "
        "study, which says 67.4% is 'if all ECGs were included'"),
    (LUO, "Campo 2022"): ("answered only", "the paper's own figure 'excluding Other and Noise', "
        "which also leaves out other arrhythmias"),
}


def main():
    data = {(r["study"], r["device"]): r for r in csv.DictReader(open("results/devices.csv"))}
    out = []
    for review, study, device, sens, spec in ENTRIES:
        r = data[study, device]
        ans = [100 * float(r[k]) for k in ("sens_answered", "spec_answered")]
        every = [100 * float(r[k]) for k in ("af_caught", "non_cleared")]
        near = lambda pair: abs(pair[0] - sens) <= 1 and abs(pair[1] - spec) <= 1
        fits, note = ("answered only" if near(ans) else "all readings" if near(every) else ""), ""
        if not fits:
            fits, note = LOOKED_UP[review, study]
        out.append([review, study, device, sens, spec, *(round(x, 1) for x in ans + every), fits, note])
        print(f"{review[:11]} | {study:20s} {device:23s} {sens:5} {spec:5}  answered "
              f"{ans[0]:.1f}/{ans[1]:.1f}  all {every[0]:.1f}/{every[1]:.1f}  -> {fits}"
              + (" (looked up)" if note else ""))
    with open("results/reviews.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["review", "study", "device", "sens_used", "spec_used", "sens_answered",
                    "spec_answered", "sens_all", "spec_all", "fits", "note"])
        w.writerows(out)


if __name__ == "__main__":
    main()
