"""Independent check of analysis.R, in Python with numpy only.

1. Recomputes every device value from data.csv and compares with results/devices.csv.
2. Fits the same pooling model another way: the likelihood is integrated on a fine
   even grid instead of lme4's Laplace approximation, and maximised with a plain
   coordinate search. The two must agree within 0.2 points. (A first version used
   40 Gauss-Hermite points. That is too coarse when one study is extreme.)
3. Prints three pooled values that need no model at all.
"""
import csv
import math
import sys

import numpy as np

rows = list(csv.DictReader(open("data.csv", encoding="utf-8")))
done = {(r["study"], r["device"]): r for r in csv.DictReader(open("results/devices.csv"))}
KEYS = ["af_pos", "af_neg", "af_none", "non_pos", "non_neg", "non_none"]


def parts(r):
    a, b, c, d, e, f = (int(r[k]) for k in KEYS)
    return {"sens_answered": (a, a + b), "af_caught": (a, a + b + c),
            "spec_answered": (e, d + e), "non_cleared": (e, d + e + f),
            "answered_af": (a + b, a + b + c), "answered_non": (d + e, d + e + f),
            "answered_all": (a + b + d + e, a + b + c + d + e + f)}


worst = 0
for r in rows:
    for m, (k, n) in parts(r).items():
        got = done[r["study"], r["device"]][m]
        if n == 0:
            assert got == "NA", (r["study"], m)
        else:
            worst = max(worst, abs(float(got) - k / n))
assert worst < 1e-12
print(f"device values: {len(rows)} rows agree")

U, Z = np.linspace(-14, 14, 701), np.linspace(-6, 6, 121)
LZ = -Z * Z / 2 - math.log(math.sqrt(2 * math.pi)) + math.log(Z[1] - Z[0])


def loglik(p, groups):
    mu, study_sd, device_sd = p[0], max(p[1], 0.03), p[2]
    prior = (-(U / study_sd) ** 2 / 2 - math.log(study_sd * math.sqrt(2 * math.pi))
             + math.log(U[1] - U[0]))
    total = 0.0
    for g in groups:
        line = prior.copy()
        for k, n in g:
            eta = mu + U[:, None] + device_sd * Z[None, :]
            a = k * eta - n * np.logaddexp(0, eta) + LZ
            top = a.max(1, keepdims=True)
            line += (top + np.log(np.exp(a - top).sum(1, keepdims=True)))[:, 0]
        top = line.max()
        total += top + math.log(np.exp(line - top).sum())
    return total


def fit(groups):
    p, step = [1.7, 0.7, 0.3], [0.4, 0.3, 0.2]
    best = loglik(p, groups)
    while max(step) > 1e-3:
        moved = False
        for i in range(3):
            for s in (step[i], -step[i]):
                q = p.copy()
                q[i] += s
                if i and q[i] < 0:
                    continue
                v = loglik(q, groups)
                if v > best + 1e-10:
                    p, best, moved = q, v, True
                    break
        if not moved:
            step = [s / 2 for s in step]
    return 1 / (1 + math.exp(-p[0]))


main = [r for r in rows if r["use"] == "main"]
r_side = {r["measure"]: float(r["estimate"]) for r in csv.DictReader(
    open(sys.argv[1] if len(sys.argv) > 1 else "results/pooled_main.csv")) if r["set"] == "main"}
for m in parts(main[0]):
    groups = {}
    for r in main:
        k, n = parts(r)[m]
        if n:
            groups.setdefault(r["study"], []).append((k, n))
    v = fit(list(groups.values()))
    print(f"{m:14s} lme4 {100 * r_side[m]:5.1f}   grid {100 * v:5.1f}   "
          f"difference {100 * (v - r_side[m]):+.2f} points")
    assert abs(v - r_side[m]) < 0.002, m

for m in ("sens_answered", "af_caught"):
    v = [parts(r)[m] for r in main]
    s = sorted(k / n for k, n in v)
    print(f"{m:14s} no model: all readings added {100 * sum(k for k, _ in v) / sum(n for _, n in v):.1f}, "
          f"mean of devices {100 * sum(s) / len(s):.1f}, middle device {100 * s[len(s) // 2]:.1f}")
