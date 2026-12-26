"""Make checking-sheet.xlsx: a blank sheet for checking every included study by hand.

It says where to look but shows none of the numbers already collected.
compare_sheet.py reads it back.
"""
import csv

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as col
from openpyxl.worksheet.datavalidation import DataValidation

WHERE = {
    "Abu-Alrub 2022": "Results text, automatic diagnosis, for this watch",
    "Badertscher 2022": "Results text: people, AF cases, readings without an answer, percentages",
    "Briosa e Gala 2025": "Tables 2 and 3 (one counts every reading, one does not)",
    "Campo 2022": "Table 2. Add sinus rhythm and other rhythms together for 'not AFib'",
    "Doggart 2026": "Table 4, Apple Watch, first try only",
    "Fiorina 2024": "Results text and figure 2, for this software version",
    "HUAMI 2021": "Results table, lying down only",
    "Kader 2025": "Results text. 'High heart rate' is no answer",
    "Mannhart 2023": "Table 2, people with all five devices",
    "Masimo W1 2026": "Table 2 and the people removed after testing. They count as no answer",
    "Pengel 2023": "Table 2, ScanWatch only",
    "Pepplinkhuizen 2022": "Table 2, first recording only",
    "Wouters 2025": "Table 2 and the text about people without an answer",
}
HEAD = ["Study", "Watch", "Paper", "Where to look",
        "AFib: caught", "AFib: called not AFib", "AFib: no answer",
        "Not AFib: called AFib", "Not AFib: cleared", "Not AFib: no answer",
        "AFib readings (sum)", "Not-AFib readings (sum)",
        "% AFib caught, answered only", "% AFib caught, all readings",
        "% not AFib cleared, answered only", "% not AFib cleared, all readings",
        "Readings with no answer were", "Notes"]
WIDE = [20, 24, 16, 44] + [11] * 6 + [12] * 2 + [14] * 4 + [16, 40]
A = "Arial"
thin = Border(bottom=Side(style="thin", color="D9C4C2"))
fill = PatternFill("solid", fgColor="FFF2CC")


def main():
    studies = {r["study"]: r for r in csv.DictReader(open("studies.csv", encoding="utf-8"))}
    rows = [r for r in csv.DictReader(open("data.csv", encoding="utf-8")) if r["use"] == "main"]
    wb = Workbook()
    how = wb.active
    how.title = "How to check"
    lines = [
        ("Checking sheet: smartwatch AFib study", True),
        ("Do this before you look at data.csv, studies.csv or the results. The check only counts "
         "if you find the numbers yourself.", False),
        ("1. Open the paper from the link on the Check tab.", False),
        ("2. Fill in the yellow cells. The six counts come first. One reading goes in one cell only.", False),
        ("3. If the paper does not print a count, leave that cell empty and type the percentages it "
         "does print, as 93.2 and not 93.2%.", False),
        ("4. 'No answer' means inconclusive, unclassified, poor recording, or a heart rate the watch "
         "could not judge.", False),
        ("5. In the last two columns, say how the paper handled those readings, and anything odd.", False),
        ("6. When you finish, run: python3 compare_sheet.py", False),
        ("The sums in grey are worked out for you. Check them against the number of people in the paper.", False),
        ("", False), ("Example of a filled row (made-up paper):", True)]
    for i, (t, bold) in enumerate(lines, 1):
        c = how.cell(i, 1, t)
        c.font = Font(name=A, size=14 if i == 1 else 11, bold=bold)
        c.alignment = Alignment(wrap_text=False)
    ex = ["Example 2020", "Example watch", "link", "Table 1", 40, 5, 5, 2, 90, 8, None, None,
          88.9, 80, 97.8, 90, "both", "Counts printed in table 1"]
    for j, (h, v) in enumerate(zip(HEAD, ex), 1):
        a, b = how.cell(12, j, h), how.cell(13, j, v)
        a.font, b.font = Font(name=A, size=10, bold=True), Font(name=A, size=10, italic=True)
        a.alignment = Alignment(wrap_text=True, vertical="top")
    how["K13"], how["L13"] = "=SUM(E13:G13)", "=SUM(H13:J13)"
    for j, w in enumerate(WIDE, 1):
        how.column_dimensions[col(j)].width = w

    ws = wb.create_sheet("Check")
    for j, (h, w) in enumerate(zip(HEAD, WIDE), 1):
        c = ws.cell(1, j, h)
        c.font = Font(name=A, size=10, bold=True)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        c.fill = PatternFill("solid", fgColor="F6D5D2")
        ws.column_dimensions[col(j)].width = w
    for i, r in enumerate(rows, 2):
        s = studies[r["study"]]
        link = (f"https://pmc.ncbi.nlm.nih.gov/articles/{s['pmcid']}/" if s["pmcid"]
                else f"https://doi.org/{s['doi']}")
        for j, v in enumerate([r["study"], r["device"], "Open paper", WHERE[r["study"]]], 1):
            ws.cell(i, j, v)
        ws.cell(i, 3).hyperlink = link
        ws.cell(i, 11, f'=IF(COUNT(E{i}:G{i})=3,SUM(E{i}:G{i}),"")')
        ws.cell(i, 12, f'=IF(COUNT(H{i}:J{i})=3,SUM(H{i}:J{i}),"")')
        for j in range(1, len(HEAD) + 1):
            c = ws.cell(i, j)
            c.font = Font(name=A, size=10, color="1C5FC2" if j == 3 else "666666" if j in (11, 12) else "000000",
                          underline="single" if j == 3 else None)
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = thin
            if j > 4 and j not in (11, 12):
                c.fill = fill
        ws.row_dimensions[i].height = 40
    n = len(rows) + 1
    whole = DataValidation(type="whole", operator="between", formula1="0", formula2="2000", allow_blank=True)
    pct = DataValidation(type="decimal", operator="between", formula1="0", formula2="100", allow_blank=True)
    kind = DataValidation(type="list", formula1='"left out,counted,both"', allow_blank=True)
    whole.error, pct.error = "Type a whole number.", "Type a number from 0 to 100, such as 93.2."
    for v, area in ((whole, f"E2:J{n}"), (pct, f"M2:P{n}"), (kind, f"Q2:Q{n}")):
        v.showErrorMessage = True
        ws.add_data_validation(v)
        v.add(area)
    ws.freeze_panes = "C2"
    wb.save("checking-sheet.xlsx")
    print("checking-sheet.xlsx written,", len(rows), "watches to check")


if __name__ == "__main__":
    main()
