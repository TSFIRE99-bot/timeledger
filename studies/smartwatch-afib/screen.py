"""Screening decisions: one decision and one reason for every record found.

Reads records.csv (written by search.py) and writes screening.csv. The script
stops if a record has no decision, or more than one. AI made these decisions
from titles, abstracts and, where noted, full texts. The author checks them.
Records are named by PubMed / Europe PMC id.
"""
import csv
import sys

REASONS = {
    "review": "Review, letter, guideline, survey or opinion; no new paired readings",
    "case": "Case report or a handful of cases",
    "pulse": "Pulse (light sensor) or heart rate only; no on-demand ECG result to compare",
    "algorithm": "Algorithm built or tested on recorded signals; no consumer watch result compared",
    "not_wrist": "Device is not worn on the wrist (patch, strap, textile, ring, handheld, phone)",
    "professional": "Wrist device sold for professional monitoring, not to consumers",
    "human": "Tracings were read by people; the maker's automatic result was not the test",
    "reference": "No separate clinician-read ECG at the same time as the watch reading",
    "yield": "Yield, use or alerts only; no paired accuracy",
    "plan": "Study plan or design; no results",
    "model": "Simulation or cost model",
    "topic": "Another topic",
}

EXCLUDED = {}
for reason, ids in {
    "review": """42551497 39363440 41464162 41182224 42985460 42399898 41517262 42332956
        39213525 41454822 43174413 40406413 42012427 41513748 42012428 39886315 43087916
        42793433 40212135 42082350 41848249 40000931 41775909 35036196 42554567 42012429
        42197844 42553162 42258488 PPR1168213 42784270 38167395 42871152 40722756 43032721
        39025363 40699382 PMC10207136 42539938 40630362 41657709 41155101 40669283 42528366
        37222916 40431777 38983747 PMC10207499 PPR1066012 39863724 36603673 37689377 41401107
        42465118 37562224 41047280 31660316 39925585 43150812 41117093 PPR1261242 36069848
        42425720 43043855 42440488 32921618 35960358 34855603 42739759 42796389 42170196
        PPR638746 40630898 41810749 41611206 41153234 35624593 42643135 PPR1254289 39675149
        38400474 PPR1177597 40741014 42506093 40283456 36912974 41838991 39077651 40725616
        40252248 41663082 41478163 40527826 38712484 33916371 34448706 41301204 35265873
        35212504 40804934 34950348 31725508 35244021 36433186 35147711 38249280 40864481
        33043358 34549333 36712155 33074935 35078798 PMC9383998 39679002 35040610 36288566
        38202037 36109292 30049358 36343103 30910279 35721662 34282532""",
    "case": """41607371 IND608907235 39654722 37797416 PMC9619524 35016137 32477751 26847074""",
    "pulse": """41623890 42350250 PPR947361 42283663 42446176 42865579 41732393 41209862
        40986597 40428111 37750558 42143257 41213119 41335994 37234033 42139271 PPR954526
        PPR950489 40547435 41542233 41336913 38774381 37430546 38340117 32012044 38407298
        38015598 31787389 35916709 41908207 39944860 PMC10207049 35354873 38508851 PPR657381
        39937744 42076425 36942773 31793887 35131229 32128290 36712156 34113853 36804723
        35720675 33838317 30784691 PMC10206711 33018893 37794868 31758787 30695758 PMC10206725
        36341222 34025448 33028000 38374904 35275809 37682653 32993132 32348254 29562087
        36748247 32746035 28269032 29856730 30835243 34336960 33868451 31689222 30476634
        30951482 32964139 33019109 35058796 32998102 31636284 35853440 31946820 31766037
        30371247 27371660 31946821 31199302 28863247 28836507 32361522""",
    "algorithm": """42218208 41336720 PPR1401468 42410026 PPR1298249 PPR1266782 43102988
        42272708 42292530 41374619 40512642 40378565 39033295 41126917 34770543 39123835
        40159980 PPR1379209 40007640 38909067 41748772 41267849 42356824 38829846 41337105
        39005489 PPR777733 38388761 38486759 35533458 42034794 37687975 PPR728465 38931572
        41600309 PPR931286 PPR394950 PPR989332 PPR730688 PPR398963 PPR541921 35849950 40039094
        36675616 35431981 36866172 38079535 34892668 37210927 31751811 PPR894385 32840086
        30440450 33387183 35506573 36085814 31778896 36718172 34478912 PPR627529 38466973
        35784895 34891392 35231835 35270923 33266628 PPR388412 32464608 34700255 31946958
        29995641 33286505 28269045 30106699 28569241 30104037 29068369 23366426 30102239
        29994661""",
    "not_wrist": """42497361 42024548 PPR1259471 39065829 41970944 40173233 PPR1179630 41301769
        32423358 39049220 PPR1097536 35998199 35727618 38420510 28391210 35265907 38419583
        33629410 35882656 34677135 31978173 32662101 33961097 31355264 34849174 38032699
        30131106 34854951 33495426 33625468 28087552 25991447 25201418 20371411""",
    "professional": "40133622 PPR857382 36844740 35463751",
    "human": """37769610 PMC10207389 41001270 42516924 37985539 37363094 34953753 38330880
        PMC10207286 34249976 38425473 39076857 35265871""",
    "reference": "39275619 39866888 31113234",
    "yield": "41457846 40440816 38188255 37476150 38125757 PPR589957 38596848",
    "plan": "41281557 41603826 38830741 35265913 36493841",
    "model": "41208416 41385454 34476979 33021489",
    "topic": """PMC13301901 42434147 40938219 42913971 PPR946617 PMC12100268 41548032 40496758
        41727311 42510118 42161540 PPR1074112 32451109 PPR759584 34436071 36974269 31304385
        33184686 31849809 34689053 30222594 PPR138049""",
}.items():
    for i in ids.split():
        assert i not in EXCLUDED, i
        EXCLUDED[i] = reason

# Decisions that need more than a standard reason.
SPECIAL = {
    # included
    "35187135": ("included", "Abu-Alrub 2022"),
    "35496455": ("included", "Badertscher 2022"),
    "40717865": ("included", "Briosa e Gala 2025"),
    "35481559": ("included", "Campo 2022"),
    "41207649": ("included", "Doggart 2026"),
    "34800984": ("included", "HUAMI 2021"),
    "36858690": ("included", "Mannhart 2023 (BASEL)"),
    "42038677": ("included", "Masimo W1 2026"),
    "35844104": ("included", "Pengel 2023"),
    "36589758": ("included", "Pepplinkhuizen 2022"),
    "39791483": ("included", "Wouters 2025"),
    # same people as an included study
    "38390580": ("same people", "BASEL patients again (206 people); Mannhart 2023 is used"),
    "37183163": ("same people", "BASEL patients again (117 people); Mannhart 2023 is used"),
    "39545917": ("same people", "BASEL patients again; Mannhart 2023 is used"),
    "PMC9779870": ("same people", "Meeting abstract; BASEL patients; Mannhart 2023 is used"),
    "PMC11120912": ("same people", "Meeting abstract; BASEL patients; Mannhart 2023 is used"),
    "PMC10207675": ("same people", "Meeting abstract of Briosa e Gala 2025"),
    "PMC10207340": ("same people", "Meeting abstract of Briosa e Gala 2025"),
    "PMC9779881": ("same people", "Meeting abstract of Pepplinkhuizen 2022"),
    "PMC9707874": ("same people", "Meeting abstract of Scholten 2022 (full text not reached)"),
    "38005669": ("same people", "Uses the recordings of Racine 2022 (full text not reached)"),
    "PPR361896": ("same people", "Preprint of HUAMI 2021"),
    # fits, but the counts cannot be worked out
    "36444370": ("no counts", "Apple Watch 4, Toronto, 200 people: counts by true rhythm not given"),
    "37667685": ("no counts", "Huawei Watch GT2 Pro, 656 people: unreadable results not reported"),
    "38161560": ("no counts", "Apple Watch 6, Riyadh, 469 people: inconclusive results not reported"),
    # may fit, but the full text could not be opened from here
    "38794854": ("not reached", "Mueller 2024, Apple Watch 5 after valve surgery"),
    "35850242": ("not reached", "Scholten 2022, Apple Watch 5, Withings and KardiaMobile 6L"),
    "35738855": ("not reached", "Ford 2022, two Apple Watch algorithm versions"),
    "39642697": ("not reached", "Withings ECG software 2, 2025"),
    "40345017": ("not reached", "ChatGPT reading watch tracings, 2025; may not test the maker's result"),
    "31911507": ("not reached", "Rajakariar 2020, KardiaBand; abstract fits several sets of counts"),
    "36334937": ("not reached", "Racine 2022, Apple Watch 5; counts quoted elsewhere do not agree"),
    "32091929": ("not reached", "Seshadri 2020, Apple Watch 4"),
    "32354449": ("not reached", "Chen 2020, Amazfit band 1S; abstract leaves the split open"),
    "29535065": ("not reached", "Bumgarner 2018, KardiaBand; counts known only from Campo 2022 "
                                "and the abstract, used in the wider repeat"),
}

# Found in the reference lists or tables of reviews, not by the search.
ADDED = [
    ("39866437", "PMC11760325", "10.1016/j.heliyon.2025.e41682", "2025",
     "Evaluation of the performance and reliability of a smartwatch capable of performing ECGs",
     "included", "Kader 2025"),
    ("39318690", "PMC11417483", "10.1093/ehjdh/ztae047", "2024",
     "Artificial intelligence-based electrocardiogram analysis improves atrial arrhythmia "
     "detection from a smartwatch electrocardiogram",
     "included", "Fiorina 2024"),
    ("", "", "", "2020", "Apple company report: Using Apple Watch for Arrhythmia Detection",
     "not a journal study", "Counts used only in the wider repeat"),
    ("", "", "10.1161/circep.120.009260", "2021", "Caillol 2021, Apple Watch",
     "not reached", "Behind a paywall"),
    ("", "", "", "2022", "Fiorina 2022, Apple Watch and new software (101 people)",
     "same people", "Probably part of Fiorina 2024 (same hospital and team); not confirmed"),
]


def main():
    rows = list(csv.DictReader(open("records.csv", encoding="utf-8")))
    ids = [r["id"] for r in rows]
    both = set(EXCLUDED) & set(SPECIAL)
    missing = [i for i in ids if i not in EXCLUDED and i not in SPECIAL]
    unknown = [i for i in [*EXCLUDED, *SPECIAL] if i not in ids]
    if both or missing or unknown or len(ids) != len(set(ids)):
        sys.exit(f"both: {both}\nno decision: {missing}\nnot in records: {unknown}")
    count = {}
    with open("screening.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "pmcid", "doi", "year", "title", "found_by", "decision", "reason"])
        for r in rows:
            i = r["id"]
            decision, why = SPECIAL.get(i) or ("excluded", REASONS[EXCLUDED[i]])
            count[decision] = count.get(decision, 0) + 1
            w.writerow([i, r["pmcid"], r["doi"], r["year"], r["title"], "search", decision, why])
        for a in ADDED:
            w.writerow([*a[:5], "review", *a[5:]])
    print(len(rows), "records:", count)
    print("excluded:", {k: list(EXCLUDED.values()).count(k) for k in REASONS})


if __name__ == "__main__":
    main()
