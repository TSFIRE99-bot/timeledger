"""Data collected from the included papers. Writes data.csv, studies.csv and
quality.csv.

Counts are readings: [AF, watch said AF; AF, watch said not AF; AF, no answer;
not AF, watch said AF; not AF, watch said not AF; not AF, no answer].
"No answer" is every result other than AF or sinus rhythm (see PROTOCOL.md).
Counts marked "worked out" are not printed as such. Where reconstruct.py can
check them, this script compares the two and stops if they differ.
AI collected these numbers. The author checks them against the papers.
"""
import csv
import json
import sys

# study: (id, doi, free link, setting, country, people, enrolment, inconclusive handling,
#         funding or author ties, flutter)
STUDIES = {
    "Abu-Alrub 2022": ("PMC8854369", "10.3389/fcvm.2022.836375", "hospital, ablation patients",
        "France", 200, "separate AF and sinus groups", "both", "public grant", "left out"),
    "Badertscher 2022": ("PMC9043399", "10.1016/j.hroo.2022.02.004", "hospital cardiology",
        "Switzerland", 319, "consecutive", "left out", "no grant for the study", "not stated"),
    "Briosa e Gala 2025": ("PMC12287963", "10.1016/j.hroo.2025.03.019", "3 hospitals, heart disease",
        "United Kingdom", 483, "prospective", "both", "research charity; ring maker lent rings",
        "separate from AF"),
    "Campo 2022": ("PMC9675016", "10.2196/37280", "4 hospital sites", "France", 262,
        "consecutive", "both", "maker (Withings) paid and employs authors",
        "other arrhythmia, so not AF"),
    "Doggart 2026": ("", "10.1016/j.hrthm.2025.11.003", "one hospital", "Ireland", 296,
        "admitted for heart rhythm procedures", "both", "authors own or work for a rival ECG company (PulseAI)",
        "variable-block flutter counted as AF"),
    "Fiorina 2024": ("PMC11417483", "10.1093/ehjdh/ztae047", "hospital cardiology", "France", 393,
        "screened at one hospital", "both",
        "a rival ECG company (Cardiologs) paid and employs authors",
        "flutter and atrial tachycardia counted as AF"),
    "HUAMI 2021": ("PMC8606080", "10.1186/s12872-021-02363-1", "hospital", "China", 114,
        "outpatients, method not stated", "both", "none declared", "not stated"),
    "Kader 2025": ("PMC11760325", "10.1016/j.heliyon.2025.e41682", "emergency department",
        "Turkey", 100, "AF or SVT only", "counted", "none declared", "not stated"),
    "Mannhart 2023": ("", "10.1016/j.jacep.2022.09.011", "hospital, before heart procedures",
        "Switzerland", 201, "consecutive", "both", "authors list several device-maker grants",
        "not stated"),
    "Masimo W1 2026": ("PMC13107062", "10.1016/j.hroo.2026.01.006", "clinics", "United States",
        356, "separate AF and sinus groups", "left out", "maker (Masimo) employs authors",
        "neither AF nor sinus; left out"),
    "Pengel 2023": ("", "10.1017/S1047951122002244", "clinic, adults born with heart defects",
        "Netherlands", 176, "consecutive", "left out", "research grant",
        "atrial tachycardia/flutter, so not AF"),
    "Pepplinkhuizen 2022": ("PMC9795256", "10.1016/j.cvdhj.2022.10.004",
        "hospital, before and after cardioversion", "Netherlands", 74, "AF patients only",
        "both", "none declared", "excluded before cardioversion"),
    "Wouters 2025": ("PMC11737281", "10.2196/65139", "cardiology outpatients", "Belgium", 122,
        "two ways of enrolling", "left out", "none declared", "only AF or sinus enrolled"),
    "Bumgarner 2018": ("", "10.1016/j.jacc.2018.03.003", "hospital, before and after cardioversion",
        "United States", 100, "AF patients only", "left out",
        "maker (AliveCor) lent bands; one author advises it", "counted as AF"),
    "Chen 2020": ("", "10.1016/j.hrthm.2020.01.034", "hospital wards and clinics", "China", 401,
        "separate AF and other groups", "both", "maker (Huami) paid and employs an author",
        "not stated"),
    "Racine 2022": ("", "10.1016/j.cjca.2022.08.222", "hospital cardiology", "France", 734,
        "consecutive", "both", "public grant", "flutter and atrial tachycardia counted as AF"),
    "Rajakariar 2020": ("", "10.1136/heartjnl-2019-316004", "3 hospitals", "Australia", 200,
        "consecutive", "both", "none declared", "not stated"),
    "Scholten 2022": ("", "10.1016/j.ahj.2022.06.010", "hospital, before and after cardioversion",
        "Netherlands", 220, "AF or flutter patients only", "left out", "none declared", "left out"),
    "Apple 2020": ("", "Apple company report, December 2020", "maker's own trial",
        "United States", 588, "separate AF and sinus groups", "both", "maker (Apple)", "not read"),
}

# study, device, brand, use, attempts, readings per person, algorithm, counts, how, where
R = "worked out"
KARDIA6 = (157, 1, 19, 12, 127, 41)
P = "printed"
ROWS = [
    ("Abu-Alrub 2022", "Apple Watch 5", "Apple", "main", "first", "1", "not stated",
     (87, 7, 6, 1, 86, 13), P, "Results text: automatic diagnosis, by watch"),
    ("Abu-Alrub 2022", "Galaxy Watch Active 3", "Samsung", "main", "first", "1", "not stated",
     (88, 5, 7, 6, 81, 13), P, "Results text: automatic diagnosis, by watch"),
    ("Abu-Alrub 2022", "Move ECG", "Withings", "main", "first", "1", "not stated",
     (78, 2, 20, 3, 80, 17), P, "Results text: automatic diagnosis, by watch"),
    ("Badertscher 2022", "ScanWatch", "Withings", "main", "first", "1", "not stated",
     (19, 6, 9, 3, 247, 35), R, "319 people, 34 AF, 44 without answer; 76% (55-91), 99% (97-100)"),
    ("Briosa e Gala 2025", "Apple Watch 6", "Apple", "main", "first", "1", "1.0",
     (134, 24, 36, 19, 209, 60), R, "Tables 2 and 3: 69.1/72.6 and 84.8/91.7"),
    ("Campo 2022", "ScanWatch", "Withings", "main", "first", "1", "not stated",
     (77, 3, 20, 11, 118, 29), P, "Table 2: sinus rhythm and other arrhythmia added together"),
    ("Doggart 2026", "Apple Watch, ECG 2.0", "Apple", "main", "first", "1", "2.0",
     (50, 2, 12, 4, 188, 40), R, "Table 4, first attempt: 78.1/81.0 and 96.1/97.9"),
    ("Fiorina 2024", "Apple Watch 4, ECG 1.0", "Apple", "main", "first", "1", "1.0",
     (20, 13, 21, 3, 113, 28), R, "Text (37/78 and 61/97) and figure 2 (198 readings, 149 answered)"),
    ("Fiorina 2024", "Apple Watch 4, ECG 2.0", "Apple", "main", "first", "1", "2.0",
     (50, 12, 18, 4, 91, 20), R, "Text (62/79 and 81/96) and figure 2 (195 readings, 157 answered)"),
    ("HUAMI 2021", "Amazfit band", "Amazfit", "main", "first", "1 (lying down)", "not stated",
     (47, 4, 2, 0, 61, 0), P, "Results table, lying down"),
    ("Kader 2025", "Apple Watch 7", "Apple", "main", "first", "1", "watchOS 8",
     (65, 1, 20, 0, 0, 14), R, "Text: 86 AF, 65 found; all 14 SVT read as high heart rate"),
    ("Mannhart 2023", "Apple Watch 6", "Apple", "main", "first", "1", "not stated",
     (40, 3, 4, 4, 89, 25), R, "Table 2, 165 people with all five devices"),
    ("Mannhart 2023", "Galaxy Watch 3", "Samsung", "main", "first", "1", "not stated",
     (40, 2, 5, 7, 88, 23), R, "Table 2, 165 people with all five devices"),
    ("Mannhart 2023", "ScanWatch", "Withings", "main", "first", "1", "not stated",
     (27, 4, 16, 6, 89, 23), R, "Table 2, 165 people with all five devices"),
    ("Mannhart 2023", "Fitbit Sense", "Fitbit", "main", "first", "1", "not stated",
     (31, 4, 12, 2, 93, 23), R, "Table 2, 165 people with all five devices"),
    ("Masimo W1 2026", "Masimo W1", "Masimo", "main", "first", "1", "not stated",
     (148, 1, 29, 0, 168, 8), R, "Table 2 plus the people the paper removed for heart rate or noise"),
    ("Pengel 2023", "ScanWatch", "Withings", "main", "first", "1", "not stated",
     (5, 0, 1, 0, 162, 8), P, "Table 2"),
    ("Pepplinkhuizen 2022", "Apple Watch 6", "Apple", "main", "first", "up to 2", "2.0",
     (43, 3, 19, 0, 47, 17), P, "Table 2, first recording"),
    ("Wouters 2025", "Apple Watch", "Apple", "main", "best of up to 3", "1", "not stated",
     (27, 0, 3, 2, 89, 1), R, "Table 2 (27 of 27, 89 of 91) taken from 30 AF and 92 sinus; the "
     "text says 4 people got no answer. The paper files low or high heart rate under sinus"),
    ("Bumgarner 2018", "KardiaBand", "AliveCor", "main", "first", "up to 2", "not stated",
     (63, 5, 23, 7, 37, 34), P, "Table 2; its row totals 42 and 70 are printed the wrong way round"),
    ("Chen 2020", "Amazfit Health Band 1S", "Amazfit", "main", "first", "1", "maker's, on a server",
     (131, 6, 13, 0, 249, 2), P, "Table 1, wristband ECG"),
    ("Racine 2022", "Apple Watch 5", "Apple", "main", "first", "1", "not stated",
     (129, 17, 41, 7, 437, 95), P, "Results text; 8 people with other fast rhythms not analysed"),
    ("Rajakariar 2020", "KardiaBand", "AliveCor", "main", "best of up to 2", "1", "app 5.0.2",
     (34, 2, 2, 13, 127, 22), R, "Table 2, plus the 9 people with no analysis (38 AF and 162 "
     "sinus in all). Figure 2 prints other totals: 50 AF, 125 sinus, 16 unclassified"),
    ("Scholten 2022", "Move ECG", "Withings", "main", "best of up to 3", "up to 2", "not stated",
     (156, 4, 24, 8, 148, 31), R, "Tables I and II: 316 answered, 97.5/94.9; 184 AF, 187 sinus"),
    # recorded, not pooled
    ("Mannhart 2023", "KardiaMobile", "AliveCor", "handheld", "first", "1", "not stated",
     (37, 2, 8, 3, 81, 34), R, "Table 2, 165 people with all five devices"),
    ("Pengel 2023", "KardiaMobile 6L", "AliveCor", "handheld", "first", "1", "not stated",
     (6, 0, 0, 4, 111, 54), P, "Table 2"),
    ("Scholten 2022", "KardiaMobile 6L", "AliveCor", "handheld", "best of up to 3", "up to 2",
     "not stated", KARDIA6, R, "Tables I and II: 297 answered, 99.4/91.4; 177 AF, 180 sinus"),
    # other versions of a main row
    ("HUAMI 2021", "Amazfit band, standing", "Amazfit", "other", "first", "1", "not stated",
     (50, 2, 1, 0, 61, 0), P, "Results table, standing"),
    ("HUAMI 2021", "Amazfit band, after stairs", "Amazfit", "other", "first", "1", "not stated",
     (50, 2, 1, 0, 61, 0), P, "Results table, after climbing stairs"),
    ("Masimo W1 2026", "Masimo W1, printed table", "Masimo", "other", "first", "1", "not stated",
     (148, 1, 16, 0, 168, 1), P, "Table 2 as printed"),
    # wider repeat only
    ("Scholten 2022", "Apple Watch 5", "Apple", "wider", "best of up to 3", "up to 2", "not stated",
     (134, 8, 43, 3, 163, 22), "approximate", "Table I: 308 answered, 94.4/98.2; 184 to 186 AF and "
     "187 to 189 sinus, middle values used"),
    ("Apple 2020", "Apple Watch, ECG 1.0", "Apple", "wider", "first", "1", "1.0",
     (236, 4, 37, 1, 238, 24), P, "Company report; 46 more pairs had no recorded watch result"),
]

# name in reconstruct.py -> (study, device)
CHECK = {
    "Mannhart 2023 | Apple Watch 6": ("Mannhart 2023", "Apple Watch 6"),
    "Mannhart 2023 | Galaxy Watch 3": ("Mannhart 2023", "Galaxy Watch 3"),
    "Mannhart 2023 | ScanWatch": ("Mannhart 2023", "ScanWatch"),
    "Mannhart 2023 | Fitbit Sense": ("Mannhart 2023", "Fitbit Sense"),
    "Mannhart 2023 | KardiaMobile": ("Mannhart 2023", "KardiaMobile"),
    "Badertscher 2022 | ScanWatch": ("Badertscher 2022", "ScanWatch"),
    "Briosa e Gala 2025 | Apple Watch 6": ("Briosa e Gala 2025", "Apple Watch 6"),
    "Doggart 2026 | Apple Watch": ("Doggart 2026", "Apple Watch, ECG 2.0"),
    "Fiorina 2024 | Apple Watch 4, ECG 1.0": ("Fiorina 2024", "Apple Watch 4, ECG 1.0"),
    "Fiorina 2024 | Apple Watch 4, ECG 2.0": ("Fiorina 2024", "Apple Watch 4, ECG 2.0"),
    "Rajakariar 2020 | KardiaBand": ("Rajakariar 2020", "KardiaBand"),
    "Scholten 2022 | Move ECG": ("Scholten 2022", "Move ECG"),
    "Scholten 2022 | KardiaMobile 6L": ("Scholten 2022", "KardiaMobile 6L"),
}
# readings without an answer that the paper keeps out of its table
ADDED = {"Rajakariar 2020 | KardiaBand": (0, 0, 2, 0, 0, 7)}


# QUADAS-2, first pass by AI: risk of bias in who was enrolled, the watch result, the
# reference ECG, and flow and timing; then how far the people differ from watch owners.
QUALITY = {
    "Abu-Alrub 2022": ("high", "low", "low", "low", "high",
        "AF and sinus groups picked separately; flutter and pacemakers excluded"),
    "Badertscher 2022": ("low", "low", "low", "unclear", "some",
        "consecutive, blinded readers; people without an answer known only from totals"),
    "Briosa e Gala 2025": ("unclear", "low", "unclear", "low", "some",
        "how people were picked and whether readers were blinded not clear"),
    "Campo 2022": ("low", "low", "low", "unclear", "some",
        "consecutive, blinded readers; 21 of 283 not analysed; paid for by the maker"),
    "Doggart 2026": ("unclear", "low", "unclear", "low", "some",
        "people admitted for heart rhythm procedures; readers blinded to the new software only"),
    "Fiorina 2024": ("unclear", "low", "low", "low", "some",
        "one hospital; one reader per tracing; paid for by a rival company"),
    "HUAMI 2021": ("unclear", "low", "low", "low", "some",
        "46% had AF, so probably picked for it; how is not stated"),
    "Kader 2025": ("high", "low", "unclear", "low", "high",
        "only people with AF or SVT; blinding not stated"),
    "Mannhart 2023": ("low", "low", "low", "unclear", "some",
        "consecutive, blinded readers; only the 165 of 201 with all five devices"),
    "Masimo W1 2026": ("high", "low", "unclear", "high", "high",
        "AF and other groups picked separately; 22 people removed after testing; maker's study"),
    "Pengel 2023": ("low", "low", "low", "low", "high",
        "consecutive, blinded readers; adults born with heart defects; only 6 with AF"),
    "Pepplinkhuizen 2022": ("high", "low", "low", "low", "high",
        "only people booked for cardioversion; same people before and after"),
    "Wouters 2025": ("unclear", "high", "low", "low", "some",
        "result after up to 3 tries; low or high heart rate filed under sinus rhythm"),
    "Bumgarner 2018": ("high", "low", "low", "low", "high",
        "only people booked for cardioversion; same people before and after"),
    "Chen 2020": ("high", "low", "unclear", "low", "high",
        "AF and other groups picked separately; blinding not stated; paid for by the maker"),
    "Racine 2022": ("low", "low", "unclear", "low", "some",
        "consecutive; a heart ward with many rhythm problems; who read the 12-lead ECG not stated"),
    "Rajakariar 2020": ("low", "high", "unclear", "low", "some",
        "consecutive; result after up to 2 tries; figure 2 and table 2 do not agree"),
    "Scholten 2022": ("high", "high", "unclear", "unclear", "high",
        "only people booked for cardioversion; up to 3 tries; 12-lead reader knew other patient data"),
}


def main():
    found = json.load(open("reconstructed.json"))
    counts = {(r[0], r[1]): list(r[7]) for r in ROWS}
    if set(found) != set(CHECK):
        sys.exit("reconstructed.json and CHECK do not list the same studies")
    for name, key in CHECK.items():
        extra = ADDED.get(name, (0,) * 6)
        solved = [[x + y for x, y in zip(c, extra)] for c in found[name]["solutions"]]
        if not found[name]["unique"] or solved != [counts[key]]:
            sys.exit(f"{name}: {found[name]['solutions']} but data.py has {counts[key]}")
    with open("studies.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["study", "pmcid", "doi", "setting", "country", "people", "enrolment",
                    "no_answer_handling", "ties", "flutter"])
        for k, v in STUDIES.items():
            w.writerow([k, *v])
    mains = {r[0] for r in ROWS if r[3] == "main"}
    if set(QUALITY) != mains:
        sys.exit("QUALITY and the main studies differ")
    with open("quality.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["study", "who_was_enrolled", "watch_result", "reference_ecg",
                    "flow_and_timing", "differs_from_watch_owners", "why"])
        for k, v in QUALITY.items():
            w.writerow([k, *v])
    with open("data.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["study", "device", "brand", "use", "attempts", "readings_per_person",
                    "algorithm", "af_pos", "af_neg", "af_none", "non_pos", "non_neg", "non_none",
                    "counts", "where", "checked_by_author"])
        for r in ROWS:
            assert r[0] in STUDIES, r[0]
            w.writerow([*r[:7], *r[7], r[8], r[9], "no"])
    n = len({r[0] for r in ROWS if r[3] == "main"})
    print(f"{len(ROWS)} rows; {n} studies and {sum(r[3] == 'main' for r in ROWS)} devices in the "
          f"main analysis; {len(CHECK)} reconstructed rows agree with reconstruct.py")


if __name__ == "__main__":
    main()
