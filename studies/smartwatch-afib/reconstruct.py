#!/usr/bin/env python3
"""Work out counts that a paper does not print, by trying every whole number.

For each study: AF readings split into (positive, negative, inconclusive) and
non-AF readings split the same way. A candidate is kept only if it reproduces
the printed percentages after rounding. Results go to reconstructed.json.

"strict"  every printed percentage is reproduced (an exact tie such as 62.5 may
          have been rounded either way)
"relaxed" no candidate reproduces them all; these miss the fewest, and each
          miss is at most one unit in the last printed digit
Printed confidence limits are not required. They only separate candidates that
fit the percentages equally well ("needed_limits" is then true).

Only the Python standard library is used:  python3 reconstruct.py
"""
import json
import math
import sys
from functools import lru_cache


def shown(x, digits):
    """x as a percentage, rounded half up to the printed number of digits."""
    f = 10 ** digits
    return math.floor(100 * x * f + 0.5 + 1e-9) / f


@lru_cache(None)
def tail(k, n, p):                      # P(X >= k), X ~ Bin(n, p)
    if k <= 0:
        return 1.0
    q, s = 0.0, 0.0
    for i in range(k, n + 1):
        q = math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                     + i * math.log(p) + (n - i) * math.log1p(-p))
        s += q
    return min(s, 1.0)


@lru_cache(None)
def exact_ci(k, n):                     # Clopper-Pearson, 95%
    def solve(f):
        lo, hi = 1e-9, 1 - 1e-9
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return (lo + hi) / 2
    low = 0.0 if k == 0 else solve(lambda p: tail(k, n, p) < 0.025)
    high = 1.0 if k == n else solve(lambda p: 1 - tail(k + 1, n, p) > 0.025)
    return low, high


@lru_cache(None)
def score_ci(k, n):                     # Wilson, 95%
    z = 1.959964
    p, d = k / n, 1 + z * z / n
    c, h = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d


def simple_ci(k, n, digits=None):       # p +/- 1.96 standard errors, cut off at 0 and 1
    p = k / n
    h = 1.959964 * math.sqrt(p * (1 - p) / n)
    if digits is not None:              # some papers add it to the rounded percentage
        p = shown(p, digits) / 100
    return max(p - h, 0.0), min(p + h, 1.0)


def ratio(a, b):
    return a / b if b else float("nan")


# name -> value from the six counts; "all" counts inconclusive readings as wrong
FIGURES = {
    "sens_all": lambda t, f, i, p, n, j: (t, t + f + i),
    "sens_ans": lambda t, f, i, p, n, j: (t, t + f),
    "spec_all": lambda t, f, i, p, n, j: (n, n + p + j),
    "spec_ans": lambda t, f, i, p, n, j: (n, n + p),
    "ppv_all": lambda t, f, i, p, n, j: (t, t + p + j),
    "ppv_ans": lambda t, f, i, p, n, j: (t, t + p),
    "npv_all": lambda t, f, i, p, n, j: (n, n + f + i),
    "npv_ans": lambda t, f, i, p, n, j: (n, n + f),
    "acc_all": lambda t, f, i, p, n, j: (t + n, t + f + i + p + n + j),
    "acc_ans": lambda t, f, i, p, n, j: (t + n, t + f + p + n),
    "inconclusive": lambda t, f, i, p, n, j: (i + j, t + f + i + p + n + j),
}
AF_SIDE = {"sens_all", "sens_ans"}
OTHER_SIDE = {"spec_all", "spec_ans"}


def check(name, printed, digits, counts):
    """0 = reproduced, 1 = off by one unit in the last digit, 9 = wrong."""
    a, b = FIGURES[name](*counts)
    if not b:
        return 9
    gap = abs(shown(a / b, digits) - printed) * 10 ** digits
    if gap >= 0.01 and 2 * 100 * a * 10 ** digits % b == 0:    # an exact tie, such as 62.5:
        gap = min(gap, abs(shown(a / b - 1e-6, digits) - printed) * 10 ** digits)
    return 0 if gap < 0.01 else 1 if gap < 1.01 else 9


def ci_misses(ci, counts):
    """Units of the last digit by which the limits differ (best of three usual methods)."""
    total = 0
    for name, (lo, hi, digits) in ci.items():
        a, b = FIGURES[name](*counts)
        total += min(round((abs(shown(l, digits) - lo) + abs(shown(h, digits) - hi))
                           * 10 ** digits) for l, h in (exact_ci(a, b), score_ci(a, b), simple_ci(a, b),
                                         simple_ci(a, b, digits)))
    return total


def splits(n, names, printed, side):
    """All (first, second, inconclusive) of n readings within one unit."""
    out = []
    for i in range(n):
        for k in range(n - i + 1):
            c = (k, n - i - k, i, 0, 1, 0) if side == "af" else (1, 0, 0, n - i - k, k, i)
            bad = [check(m, *printed[m], c) for m in names]
            if max(bad, default=0) < 9:
                out.append((c[:3] if side == "af" else c[3:], sum(bad)))
    return out


def solve(case):
    printed, ci = case["percent"], case.get("ci", {})
    found = []
    for n_af, n_other in case["sizes"]:
        af = splits(n_af, AF_SIDE & set(printed), printed, "af")
        other = splits(n_other, OTHER_SIDE & set(printed), printed, "other")
        rest = [m for m in printed if m not in AF_SIDE | OTHER_SIDE]
        for a, bad_a in af:
            for o, bad_o in other:
                c = a + o
                if not case.get("also", lambda *x: True)(*c):
                    continue
                bad = [check(m, *printed[m], c) for m in rest]
                if max(bad, default=0) < 9:
                    found.append((bad_a + bad_o + sum(bad), c))
    if not found:
        return {"kind": "none", "fit_percentages": 0, "solutions": []}
    best = min(b for b, _ in found)
    keep = [c for b, c in found if b == best]
    tied = len(keep)
    if tied > 1 and ci:
        fits = [ci_misses(ci, c) for c in keep]
        keep = [c for c, m in zip(keep, fits) if m == min(fits)]
    missed = sorted({m for c in keep for m in printed if check(m, *printed[m], c)})
    return {"kind": "strict" if best == 0 else "relaxed", "misses": best,
            "needed_limits": tied > 1, "fit_percentages": tied,
            "missed_figures": missed, "solutions": [list(c) for c in keep]}


def pct(digits=0, **kw):
    return {k: (v, digits) for k, v in kw.items()}


def lims(digits=0, **kw):
    return {k: (*v, digits) for k, v in kw.items()}


CASES = {}

# Mannhart 2023, Table 2: 165 people, one reading per device.
BASEL = {
    "Apple Watch 6": ((85, 93, 75, 58, 78, 93, 97, 96, 91, 95, 18),
                      ((72, 94), (67, 83), (81, 99), (89, 99))),
    "Galaxy Watch 3": ((85, 93, 75, 57, 78, 95, 98, 93, 85, 93, 17),
                       ((72, 94), (66, 82), (84, 99), (85, 97))),
    "ScanWatch": ((58, 82, 75, 48, 70, 87, 96, 94, 82, 92, 24),
                  ((42, 72), (67, 83), (70, 96), (87, 98))),
    "Fitbit Sense": ((66, 85, 79, 55, 75, 89, 96, 98, 94, 95, 21),
                     ((51, 79), (70, 86), (73, 97), (93, 100))),
    "KardiaMobile": ((79, 89, 69, 50, 72, 95, 98, 96, 93, 96, 26),
                     ((64, 89), (60, 77), (83, 99), (90, 99))),
}
NAMES = ("sens_all", "npv_all", "spec_all", "ppv_all", "acc_all",
         "sens_ans", "npv_ans", "spec_ans", "ppv_ans", "acc_ans", "inconclusive")
for device, (values, limits) in BASEL.items():
    CASES["Mannhart 2023 | " + device] = {
        "sizes": [(n, 165 - n) for n in range(40, 56)],
        "percent": pct(**dict(zip(NAMES, values))),
        "ci": lims(sens_all=limits[0], spec_all=limits[1],
                   sens_ans=limits[2], spec_ans=limits[3])}

# Badertscher 2022, text: 319 people, 34 with AF, 44 inconclusive, 3 false positives.
CASES["Badertscher 2022 | ScanWatch"] = {
    "sizes": [(34, 285)],
    "percent": pct(sens_ans=76, spec_ans=99),
    "ci": lims(sens_ans=(55, 91), spec_ans=(97, 100)),
    "also": lambda t, f, i, p, n, j: i + j == 44 and p == 3}

# Briosa e Gala 2025, Table 2. Accuracy over all 483 is 343/483; one person has
# no rhythm group in Table 1 terms, so 482 are split here and the figure is
# left out of the search and checked below.
CASES["Briosa e Gala 2025 | Apple Watch 6"] = {
    "sizes": [(a, n - a) for n in (482, 483) for a in range(192, 198)],
    "percent": pct(1, sens_all=69.1, spec_all=72.6, ppv_all=62.9, npv_all=77.7,
                   sens_ans=84.8, spec_ans=91.7, ppv_ans=87.6, npv_ans=89.7, acc_ans=88.9),
    "ci": lims(1, sens_all=(62.3, 75.2), spec_all=(67.1, 77.4),
               sens_ans=(78.4, 89.6), spec_ans=(87.4, 94.6)),
    "also": lambda t, f, i, p, n, j: t + f + p + n == 386}

# Doggart 2026, Table 4 and text: 296 people, 21.6% AF, first attempt 17.6% inconclusive.
CASES["Doggart 2026 | Apple Watch"] = {
    "sizes": [(a, 296 - a) for a in range(62, 67)],
    "percent": pct(1, sens_all=78.1, spec_all=81.0, sens_ans=96.1, spec_ans=97.9,
                   inconclusive=17.6),
    "ci": lims(1, sens_all=(66.0, 87.5), spec_all=(75.3, 85.9),
               sens_ans=(86.8, 99.5), spec_ans=(94.8, 99.4))}

# Fiorina 2024, text and figure 2: version 1, 198 readings, 149 answered; version 2,
# 195 readings, 157 answered. "AF" here is any atrial arrhythmia (AF, flutter, tachycardia).
# The paper's total of 134 such patients is not used here. main() compares it afterwards.
CASES["Fiorina 2024 | Apple Watch 4, ECG 1.0"] = {
    "sizes": [(a, 198 - a) for a in range(30, 101)],
    "also": lambda t, f, i, p, n, j: i + j == 198 - 149,
    "percent": pct(0, sens_all=37, spec_all=78, sens_ans=61, spec_ans=97),
    "ci": lims(0, sens_all=(25, 50), spec_all=(71, 84), sens_ans=(44, 75), spec_ans=(93, 99))}
CASES["Fiorina 2024 | Apple Watch 4, ECG 2.0"] = {
    "sizes": [(a, 195 - a) for a in range(30, 101)],
    "also": lambda t, f, i, p, n, j: i + j == 195 - 157,
    "percent": pct(0, sens_all=62, spec_all=79, sens_ans=81, spec_ans=96),
    "ci": lims(0, sens_all=(52, 72), spec_all=(71, 86), sens_ans=(69, 89), spec_ans=(90, 98))}


# Rajakariar 2020, Table 2: 191 people. The 9 whose second tracing was "no-analysis"
# are not in the table; data.py adds them. All unclassified readings were sinus rhythm.
CASES["Rajakariar 2020 | KardiaBand"] = {
    "sizes": [(a, 191 - a) for a in range(29, 39)],
    "percent": pct(1, sens_ans=94.4, spec_ans=90.7, ppv_ans=72.3, npv_ans=98.4, acc_ans=91.5,
                   sens_all=94.4, spec_all=81.9, ppv_all=54.8, npv_all=98.4, acc_all=84.3)}

# Scholten 2022. Table II lists what two cardiologists said about each tracing, so its
# column totals are twice the number of tracings: Withings 374 SR and 367 AF (one
# reading missing), Kardia 360 and 354. Table I gives the number with an answer. For the
# Apple Watch 11 readings are missing, so its totals are not known exactly.
for device, (af, sinus, answered, sens, spec, limits) in {
        "Move ECG": (184, 187, 316, 97.5, 94.9, ((95.1, 99.9), (91.4, 98.4))),
        "KardiaMobile 6L": (177, 180, 297, 99.4, 91.4, ((98.2, 100), (86.7, 96.1)))}.items():
    CASES["Scholten 2022 | " + device] = {
        "sizes": [(af, sinus)],
        "also": lambda t, f, i, p, n, j, answered=answered: t + f + p + n == answered,
        "percent": pct(1, sens_ans=sens, spec_ans=spec),
        "ci": lims(1, sens_ans=limits[0], spec_ans=limits[1])}


def main():
    out = {}
    for name, case in CASES.items():
        r = out[name] = solve(case)
        print(f"{name:38s} {r['kind']:8s} {r['fit_percentages']} fit, {len(r['solutions'])} after limits "
              f"{r['solutions'][:4]} missed: {r.get('missed_figures')}")
    same = set.intersection(*(
        {sum(c[:3]) for c in r["solutions"]}
        for name, r in out.items() if name.startswith("Mannhart")))
    print("Mannhart 2023: AF readings that fit all five devices:", sorted(same))
    for name, r in out.items():
        if name.startswith("Mannhart"):
            r["solutions"] = [c for c in r["solutions"] if sum(c[:3]) in same]
    both = [sum(c[:3]) for name, r in out.items() if name.startswith("Fiorina")
            for c in r["solutions"]]
    print("Fiorina 2024: arrhythmia patients in the two groups:", both, "sum", sum(both),
          "(the paper says 134)")
    for name, r in out.items():
        r["unique"] = len(r["solutions"]) == 1
    print("unique:", {k: r["unique"] for k, r in out.items()})
    json.dump(out, open("reconstructed.json", "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
