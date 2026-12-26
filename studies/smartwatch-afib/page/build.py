"""Fill template.html with the numbers in results/ and write index.html.

Every number in the charts and tables comes from the result files. Numbers that are
typed into the text of the template are checked here; the build stops if one is out.
"""
import csv
import json
import re
from collections import Counter


def read(p):
    return list(csv.DictReader(open("../" + p, encoding="utf-8")))


data = [r for r in read("data.csv") if r["use"] == "main"]
dev = {(r["study"], r["device"]): r for r in read("results/devices.csv")}
main = {r["measure"]: r for r in read("results/pooled_main.csv")}
rep = [r for r in read("results/pooled_repeats.csv") if r["measure"] == "drop"]
studies = {r["study"]: r for r in read("studies.csv")}
reviews, order = read("results/reviews.csv"), read("results/order.csv")
f = lambda r, k: None if r[k] == "NA" else round(float(r[k]), 5)
ci = lambda r: [f(r, "low"), f(r, "high")]

rows = [{"study": r["study"], "device": r["device"], "brand": r["brand"],
         "af": [int(r[k]) for k in ("af_pos", "af_neg", "af_none")],
         "ans": f(dev[r["study"], r["device"]], "sens_answered"),
         "all": f(dev[r["study"], r["device"]], "af_caught"),
         "clear": f(dev[r["study"], r["device"]], "non_cleared")} for r in data]
caught, ans_af = f(main["af_caught"], "estimate"), f(main["answered_af"], "estimate")
waffle = [round(100 * caught), 0, round(100 * (1 - ans_af))]
waffle[1] = 100 - waffle[0] - waffle[2]
NAMES = {
    "only printed counts": "Only counts the papers printed",
    "only the first 13 studies": "Without the five studies added later",
    "without several readings per person": "Without studies with several readings per person",
    "without studies that allowed more tries": "Without studies that allowed two or three tries",
    "without BASEL (Mannhart 2023)": "Without the Swiss study of four watches",
    "without Badertscher 2022": "Without a study from the same Swiss hospital",
    "without Racine 2022": "Without the largest study",
    "Masimo W1 as printed": "Masimo counts exactly as printed",
    "without studies that count flutter as AF": "Without studies that count flutter as AFib",
    "with Apple 2020 and Scholten's Apple Watch": "With Apple's own report and one inexact result",
    "Apple Watch only": "Apple Watch only",
    "Withings only": "Withings only"}
HOW = {"both": "reported both ways", "left out": "left out", "counted": "counted"}
used = [s for s in studies.values() if s["study"] in {r["study"] for r in rows}]
D = {
    "waffle": waffle, "rows": rows,
    "pooled": {"ans": f(main["sens_answered"], "estimate"), "ansci": ci(main["sens_answered"]),
               "all": caught, "allci": ci(main["af_caught"])},
    "n": len(used), "drop": [f(main["drop"], "estimate"), *ci(main["drop"])],
    "repeats": [{"name": f"Main result ({main['drop']['studies']} studies)", "est": f(main["drop"], "estimate"),
                 "lo": ci(main["drop"])[0], "hi": ci(main["drop"])[1], "main": 1}]
    + [{"name": f"{NAMES[r['set']]} ({r['studies']} studies)", "est": f(r, "estimate"), "lo": f(r, "low"), "hi": f(r, "high")}
       for r in rep],
    "slope": [{"brand": dict(((r["study"], r["device"]), r["brand"]) for r in data)
               [o["study"], o["device"]], "ans": f(o, "sens_answered"), "all": f(o, "af_caught")}
              for o in order if o["study"] == "Abu-Alrub 2022"],
    "reviews": [{"review": r["review"], "study": r["study"], "device": r["device"],
                 "sens": r["sens_used"], "fits": r["fits"], "note": r["note"]} for r in reviews],
    "studies": [{"study": s["study"], "doi": s["doi"], "people": s["people"],
                 "devices": "; ".join(r["device"] for r in rows if r["study"] == s["study"]),
                 "where": f"{s['setting']}, {s['country']}", "handling": HOW[s["no_answer_handling"]],
                 "ties": s["ties"]} for s in used]}

# ---- numbers typed into the text ---------------------------------------------
html = open("template.html", encoding="utf-8").read()
text = re.sub(r"\s+", " ", html)
tot = [sum(r["af"][i] for r in rows) for i in range(3)]
how = Counter(s["no_answer_handling"] for s in used)
luo = Counter(r["fits"] for r in reviews if r["review"].startswith("Luo"))
screened = Counter(r["decision"] for r in read("screening.csv"))
searched = sum(r["found_by"] == "search" for r in read("screening.csv"))
words = {4: "four", 5: "Five", 7: "seven", 11: "Eleven"}
sl = {s["brand"]: s for s in D["slope"]}
printed = next(r for r in D["repeats"] if r["name"].startswith("Only counts"))
FACTS = [
    f"catch {100 * D['pooled']['ans']:.0f}% of AFib readings, or {100 * caught:.0f}% if you count",
    f"{waffle[0]} were caught, {waffle[1]} were called not AFib and {waffle[2]} got no answer",
    f"took {sum(tot):,} readings during AFib and failed to catch it in {tot[1] + tot[2]}",
    f"In {tot[2]} of those", f"In {tot[1]} it said the rhythm was not AFib",
    f"results of {len(used)} published studies", f"across {len(used)} studies and {words[len({r['brand'] for r in rows})]} brands",
    f"{words[how['both']]} of the {len(used)} papers here also printed both",
    f'<span class="big">{luo["all readings"]}</span>', f'<span class="big">{luo["answered only"]}</span>',
    f"For {sum(r['counts'] != 'printed' for r in data)} of the {len(rows)} watches",
    f"{words[screened['not reached']]} papers that might fit could not be opened, and "
    f"{words[screened['no counts']]} more", f"the {searched} search results",
    f"Withings {100 * sl['Withings']['ans']:.1f}%, Samsung {100 * sl['Samsung']['ans']:.1f}%, "
    f"Apple {100 * sl['Apple']['ans']:.1f}%",
    f"Samsung {100 * sl['Samsung']['all']:.0f}%, Apple {100 * sl['Apple']['all']:.0f}%, "
    f"Withings {100 * sl['Withings']['all']:.0f}%",
    f"the drop is {100 * printed['est']:.0f} points instead of {100 * D['drop'][0]:.0f}",
]
assert max(int(s["people"]) for s in used) == int(studies["Racine 2022"]["people"])
assert all(r["af"][2] > 0 for r in rows)
assert 0.70 < tot[2] / (tot[1] + tot[2]) < 0.77                      # "about three in four"
for s in FACTS:
    assert s in text, "not in the text: " + s
swiss = {(r["review"][:3], r["sens_used"]) for r in reviews
         if (r["study"], r["device"]) == ("Mannhart 2023", "Apple Watch 6")}
assert swiss == {("Sha", "93"), ("Luo", "85")}

out = html.replace("/*DATA*/null", json.dumps(D, ensure_ascii=False, separators=(",", ":"))
                   .replace("</", "<\\/"))
assert out != html
open("index.html", "w", encoding="utf-8").write(out)
print("index.html written;", len(FACTS), "numbers in the text agree with the results")
