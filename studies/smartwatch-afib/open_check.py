"""The author's open check: compare printed numbers with each paper.

    python3 open_check.py page OUT.html      make the page to check with
    python3 open_check.py score RESULTS.txt  score the text copied from that page

DO NOT READ open-check-key.json OR THIS FILE BEFORE THE CHECK IS DONE. A few numbers
on the page are wrong on purpose. The key says which. Finding them shows that the
numbers were really compared.
"""
import json
import re
import sys

PMC = "https://pmc.ncbi.nlm.nih.gov/articles/"
# id, study, link, where to look, phrase to search for, items as the paper prints them
PAPERS = [
    ("1", "Abu-Alrub 2022", PMC + "PMC8854369/", "Results, one section per watch: 'Automated Diagnosis Using the ...'",
     "Of the 100 patients in SR", [
         "Apple, patients in SR: 86 diagnosed as SR, 1 as AF, 13 not classified",
         "Apple, patients in AF: 87 diagnosed as AF, 7 as SR, 6 not classified",
         "Samsung, patients in SR: 81 diagnosed as SR, 6 as AF, 13 not classified",
         "Samsung, patients in AF: 88 diagnosed as AF, 5 as SR, 7 not classified",
         "Withings, patients in SR: 80 diagnosed as SR, 3 as AF, 17 not classified",
         "Withings, patients in AF: 78 diagnosed as AF, 2 as SR, 20 not classified"]),
    ("2", "Badertscher 2022", PMC + "PMC9043399/", "Results text", "deemed inconclusive", [
        "Recordings were made in 319 patients",
        "The watch result was inconclusive in 44 patients",
        "AF was present in 34 patients",
        "When the watch gave an answer: sensitivity 76%, specificity 99%",
        "3 patients in sinus rhythm were labeled as AF"]),
    ("3", "Briosa e Gala 2025", PMC + "PMC12287963/", "Table 1 for the number with AF, then Table 2, the two Apple Watch 'Algorithm' rows",
     "unclassified excluded", [
         "Table 1: 194 people were in AF",
         "All ECGs: 483 ECGs, sensitivity 69.1, specificity 72.6",
         "All ECGs: PPV 62.9, NPV 77.7",
         "Unclassified excluded: 386 ECGs, sensitivity 84.8, specificity 91.7",
         "Unclassified excluded: PPV 87.6, NPV 89.7"]),
    ("4", "Campo 2022", PMC + "PMC9675016/", "Table 2. Rows are what the watch said, columns are the doctor's diagnosis",
     "versus cardiologist diagnosis", [
         "Watch said normal: 109 normal, 3 AF, 9 other",
         "Watch said AF: 0 normal, 77 AF, 11 other",
         "Watch said other: 3 normal, 7 AF, 23 other",
         "Watch said noise: 1 normal, 13 AF, 2 other"]),
    ("5", "Doggart 2026", "https://pure.ulster.ac.uk/ws/files/235918254/JHRM-D-25-02450.pdf",
     "Abstract, Table 4 and Table 6. Apple Watch only, not the AI network", "17.6%", [
         "296 participants, and 21.6% had AF",
         "'Naive' (no answer left out): sensitivity 96.1%, specificity 97.9%",
         "'Pragmatic' (no answer counted as wrong): sensitivity 78.1%, specificity 81.0%",
         "No answer on the first try: 17.6%"]),
    ("6", "Fiorina 2024", PMC + "PMC11417483/", "Results text and Figure 2. Use 'ECG App v1' and 'v2', not 'DNN'",
     "intend-to-diagnose population", [
         "Inconclusive ECGs included, App v1: sensitivity 37%, specificity 78%",
         "Inconclusive ECGs included, App v2: sensitivity 62%, specificity 79%",
         "Inconclusive ECGs left out, App v1: sensitivity 61%, specificity 97%",
         "Inconclusive ECGs left out, App v2: sensitivity 81%, specificity 96%",
         "Figure 2, under the bars: v1 n=198 in A and 149 in B; v2 n=195 in A and 157 in B"]),
    ("7", "HUAMI 2021", PMC + "PMC8606080/", "Table 2, lying down ('supine')", "supine position", [
        "Watch said AF: 47 with AF, 0 with sinus rhythm",
        "Watch said non-AF: 4 with AF, 61 with sinus rhythm",
        "Watch said unclassified: 2 with AF, 0 with sinus rhythm"]),
    ("8", "Kader 2025", PMC + "PMC11760325/", "Table 2 and the text just before it", "Pulse and rhythm analysis", [
        "ECG: 86 patients with AF, 14 with SVT",
        "Watch: 65 AF, 1 sinus rhythm, 20 inconclusive",
        "Watch: 14 'high heart rate', which are the same 14 patients with SVT"]),
    ("9", "Mannhart 2023", "https://doi.org/10.1016/j.jacep.2022.09.011",
     "Table 2, even if the text differs. The first number in each pair counts every reading, the second leaves out inconclusive ones",
     "Table 2", [
         "165 people were tested with all five devices",
         "Apple Watch 6: sensitivity 85% and 93%, specificity 75% and 96%",
         "Galaxy Watch 3: sensitivity 85% and 95%, specificity 75% and 93%",
         "ScanWatch: sensitivity 58% and 87%, specificity 75% and 94%",
         "Fitbit Sense: sensitivity 66% and 89%, specificity 79% and 98%"]),
    ("10", "Masimo W1 2026", PMC + "PMC13107062/", "Results text and Table 2A", "The remaining 22 participants", [
        "Reference normal rhythm: watch said normal 168, AF 0, unclassified 1",
        "Reference AF: watch said normal 1, AF 148, unclassified 16",
        "Left out: 14 for heart rate, 6 for noise, 2 for another rhythm",
        "178 people were in AF at the time of the study"]),
    ("11", "Pengel 2023", "https://doi.org/10.1017/S1047951122002244", "Table 2, part A, Withings, 'Device algorithm interpretation'",
     "Device heart rhythm classification", [
         "AF on the 12-lead ECG: 5 AF, 0 normal, 1 inconclusive",
         "Not AF on the 12-lead ECG: 0 AF, 162 normal, 8 inconclusive"]),
    ("12", "Pepplinkhuizen 2022", PMC + "PMC9795256/", "Table 2", "notifications compared to physician", [
        "AF on the 12-lead ECG: 43 AF, 3 sinus rhythm, 19 unclassifiable",
        "Sinus rhythm on the 12-lead ECG: 0 AF, 47 sinus rhythm, 17 unclassifiable"]),
    ("13", "Wouters 2025", PMC + "PMC11737281/", "The participant table, the accuracy table and the text on insufficient quality",
     "after three attempts", [
         "122 people: 92 in sinus rhythm, 30 in AF",
         "Apple Watch: 89 of 91 with sinus rhythm correct, 27 of 27 with AF correct",
         "4 people got no good Apple Watch reading after three attempts"]),
    ("14", "Bumgarner 2018", "https://www.sciencedirect.com/science/article/pii/S0735109718334867/pdf",
     "Table 2. The row totals 42 and 70 are swapped in the paper, so ignore them", "KB Algorithm Reading Compared", [
         "AF or flutter on the 12-lead ECG: 63 AF, 5 SR, 23 unclassified",
         "SR on the 12-lead ECG: 7 AF, 37 SR, 34 unclassified"]),
    ("15", "Chen 2020", "https://www.heartrhythmjournal.com/article/S1547527120300898/pdf",
     "Table 1, the lower half ('Wristband ECG'), not PPG", "Unable to judge", [
         "AF on the 12-lead ECG: 6 not AF, 131 AF, 13 unable to judge",
         "Not AF on the 12-lead ECG: 249 not AF, 0 AF, 2 unable to judge"]),
    ("16", "Racine 2022", "https://onlinecjc.ca/article/S0828282X22007565/pdf",
     "Second page, 'Automatic diagnosis by the smartwatch'", "Of the 539 patients", [
         "539 patients in SR: 437 correct, 7 called AF, 95 not classified",
         "187 patients in AF: 129 correct, 17 called SR, 41 not classified",
         "Unclassified left out: sensitivity 88%, specificity 98%",
         "Unclassified counted as wrong: sensitivity 69%, specificity 81%"]),
    ("17", "Rajakariar 2020", "https://heart.bmj.com/content/heartjnl/106/9/665.full.pdf",
     "Table 1 for the group sizes, the first two rows of Table 2, and the text above Figure 2", "Consecutive unclassified", [
         "162 people in sinus rhythm, 38 in AF",
         "Unclassified excluded: sensitivity 94.4, specificity 90.7, PPV 72.3, NPV 98.4",
         "Unclassified marked as incorrect: sensitivity 94.4, specificity 81.9, PPV 54.8, NPV 98.4",
         "After a second try, 4.5% still had no analysis"]),
    ("18", "Scholten 2022", "https://pure.amsterdamumc.nl/en/publications/73787bbd-5417-4f19-bb84-dd9e4b59137c",
     "Table I (row 'Withings lead I', columns 'Device algorithms') and Table II, part A", "Number of ECGs", [
         "Table I, Withings: sensitivity 97.5%, specificity 94.9%",
         "Under Table I: 316 ECGs for Withings",
         "Table II, part A (Withings): 374 SR, 367 AF, 82 AFL"]),
]


def items(key):
    """(id, true text, shown text) for every item."""
    for no, *_, lines in PAPERS:
        for i, t in enumerate(lines):
            code = no + "abcdef"[i]
            yield code, t, key.get(code, t)


def page(out):
    key = json.load(open("open-check-key.json", encoding="utf-8"))
    shown = {c: s for c, _, s in items(key)}
    data = [{"no": no, "study": s, "link": u, "where": w, "find": f,
             "items": [[no + "abcdef"[i], shown[no + "abcdef"[i]]] for i in range(len(x))]}
            for no, s, u, w, f, x in PAPERS]
    t = open("open-check-template.html", encoding="utf-8").read()
    done = t.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    done = done.replace("PLANTED", {3: "Three", 4: "Four"}[len(key)])
    assert done != t
    open(out, "w", encoding="utf-8").write(done)
    print(len(data), "papers,", len(shown), "items")


def score(path):
    key = json.load(open("open-check-key.json", encoding="utf-8"))
    text = open(path, encoding="utf-8").read()
    got = dict(re.findall(r"^(\d+[a-f]) (matches|different|not found)$", text, re.M))
    planted = [c for c in key if got.get(c) == "different"]
    print(f"wrong on purpose: {len(planted)} of {len(key)} caught")
    real = 0
    for c, true, _ in items(key):
        if c in key:
            continue
        real += got.get(c) == "matches"
        if got.get(c) != "matches":
            print(f"  look again: {c} {got.get(c, 'not answered')}: {true}")
    print(f"real numbers: {real} of {sum(1 for _ in items(key)) - len(key)} confirmed")
    print("notes:", re.findall(r"^note (.+)$", text, re.M))
    return len(planted), real


if __name__ == "__main__":
    {"page": page, "score": score}[sys.argv[1]](sys.argv[2])
