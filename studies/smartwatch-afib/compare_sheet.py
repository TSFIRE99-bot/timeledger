"""Compare a filled checking sheet with data.csv.  python3 compare_sheet.py [file.xlsx]

Counts must be equal. Percentages may differ by up to 1 point, because papers round.
"""
import csv
import sys

from openpyxl import load_workbook

# name used in sheets made before 2026-12-26, change 11 in PROTOCOL.md
RENAMED = {"Galaxy Watch Active": "Galaxy Watch Active 3"}
KEYS = ["af_pos", "af_neg", "af_none", "non_pos", "non_neg", "non_none"]


def main(path="checking-sheet.xlsx"):
    data = {(r["study"], r["device"]): r for r in csv.DictReader(open("data.csv", encoding="utf-8"))}
    how = {r["study"]: r["no_answer_handling"]
           for r in csv.DictReader(open("studies.csv", encoding="utf-8"))}
    same = blank = 0
    differ = []
    for row in load_workbook(path)["Check"].iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        key = (row[0], RENAMED.get(row[1], row[1]))
        n = [int(data[key][k]) for k in KEYS]
        div = lambda a, b: 100 * a / b if b else None
        pct = [div(n[0], n[0] + n[1]), div(n[0], sum(n[:3])),
               div(n[4], n[3] + n[4]), div(n[4], sum(n[3:]))]
        typed = [v for v in (*row[4:10], *row[12:16]) if v is not None]
        if not typed:
            blank += 1
            continue
        bad = [f"{k}: you {v}, first count {m}" for k, v, m in zip(KEYS, row[4:10], n)
               if v is not None and v != m]
        bad += [f"percentage {i + 1}: you {v}, first count {'none' if m is None else round(m, 1)}"
                for i, (v, m) in enumerate(zip(row[12:16], pct))
                if v is not None and (m is None or abs(v - m) > 1)]
        if row[16] and row[16] != how[row[0]]:
            bad.append(f"handling: you '{row[16]}', first reading '{how[row[0]]}'")
        if bad:
            differ.append((key, bad))
        else:
            same += 1
    print(f"{same} watches agree, {len(differ)} differ, {blank} not filled in")
    for key, bad in differ:
        print(" -", " | ".join(key), "->", "; ".join(bad))
    return same, len(differ), blank


if __name__ == "__main__":
    main(*sys.argv[1:2])
