"""TD 3, step 4: pair B recomputes the tipping points of pair C (td3/analysis.md).

Run from the root of the repository:  python td3/review-B-recheck.py
Standard library only, no network, and nothing imported from pair C's analysis.py.

Every input number is read from td3/decision-table.csv (counts, call costs, error and
abstention costs) and cross-checked against td3/configuration-table.csv (pair A).
Pair C's claimed values are quoted from td3/analysis.md; the script first checks that each
quote really is in that file, then compares it with our recomputation.
"""
import csv
import math
import os
import sys

TD3 = "td3"
N = 20
Z = 1.96


def read_csv(name):
    with open(os.path.join(TD3, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def by_line(rows, key):
    """Index rows by their line number ('1', '4', '6b', ...)."""
    return {r[key].split(".")[0].strip(): r for r in rows}


def num(s):
    """Parse a number; return None for N/A or empty, never 0."""
    s = (s or "").strip()
    if s == "" or s.upper().startswith("N/A"):
        return None
    return float(s)


def wilson(k, n, z=Z):
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


problems = []


def compare(label, ours, theirs, tol):
    same = abs(ours - theirs) <= tol
    print(f"  {label:<55} pair C: {theirs:<14g} ours: {ours:<14.8g} {'SAME' if same else 'DIFFERENT'}")
    if not same:
        problems.append(f"{label}: pair C {theirs}, recomputed {ours:.8g}")
    return same


# ---------------------------------------------------------------- 0. pair C quotes
with open(os.path.join(TD3, "analysis.md"), encoding="utf-8") as f:
    analysis = f.read()

QUOTES = [
    "**r\\* = 2.50026524 / 50 = 5.0 % (5.0005 %), which is 1 wrong answer out of 20.**",
    "**E\\* = 29.98 USD, about 30 USD per error.**",
    "so **E\\* = 0.0019697 USD**",
    "**The interval runs from 0 % to 16.1 %.**",
    "- Line 6: 0.00025083 + 0.161 x 50 = **8.06 USD per question.**",
    "as long as one reference recomputation costs less than **16.1 USD** (0.161 x 50 / (10/20))",
    "its interval runs from **0.9 % to 23.6 %**",
    "line 4 costs 0.236 x 50 + 1.00 = **12.8 USD per question**",
    "line 4 costs 0.0089 x 50 + 1.00 = **1.44 USD per question**",
    "(2.50 - 1.00) / 50 = **3.0 %**",
    "| 1. gpt-oss-20b alone | 2 of 20 | 0 of 20 | 0.00019753 | 5.00019753 | 2.8 % to 30.1 % |",
    "| 4. 2-of-3 quorum of TD 2 | 1 of 20 | 4 of 20 | N/A (known 0.00145042) | ≥ 3.50145042 | 0.9 % to 23.6 % |",
    "Observing 0 of 20 wrong means \"at most about 16 % at 95 %\", not \"0 %\".",
    "r\\* = (10/20 x A) / E",
]
print("0. Quotes of pair C found verbatim in td3/analysis.md")
for q in QUOTES:
    ok = q in analysis
    print(f"  [{'ok' if ok else 'MISSING'}] {q[:90]}")
    if not ok:
        sys.exit("A quote of pair C is not in analysis.md: the review must be updated.")

# ---------------------------------------------------------------- 1. inputs from the tables
dec = by_line(read_csv("decision-table.csv"), "configuration")
conf = by_line(read_csv("configuration-table.csv"), "configuration")

E = num(dec["6"]["error_cost_usd"])
A = num(dec["6"]["abstention_cost_usd"])


def calls_per_q(line):
    """Complete call cost per question if known, else the known subtotal (flagged)."""
    full = num(dec[line]["calls_api_equivalent_per_question_usd"])
    if full is not None:
        return full, "complete"
    return num(dec[line]["known_subtotal_per_question_usd"]), "known subtotal only (calls N/A)"


print("\n1. Inputs read from td3/decision-table.csv, cross-checked with td3/configuration-table.csv")
print(f"  error cost E = {E} USD, abstention / reference cost A = {A} USD")
inputs = {}
for line in ["1", "2", "4", "6", "6b"]:
    r = dec[line]
    wrong, na, ref = int(r["wrong"]), int(r["no_answer"]), int(r["sent_to_reference"])
    c, kind = calls_per_q(line)
    inputs[line] = dict(wrong=wrong, na=na, ref=ref, calls=c, kind=kind)
    note = ""
    if line in conf:
        cr = conf[line]
        same_counts = (int(cr["incorrect"]), int(cr["abstentions"])) == (wrong, na)
        ca = num(cr["api_equivalent_per_question_usd_ex_tax"])
        if ca is None:
            ca = num(cr["known_subtotal_usd_ex_tax"]) / N  # pair A stores the subtotal for 20 questions
        same_cost = abs(ca - c) < 5e-9
        note = f"pair A: counts {'same' if same_counts else 'DIFFERENT'}, calls {'same' if same_cost else 'DIFFERENT'}"
        if not (same_counts and same_cost):
            problems.append(f"line {line}: decision-table and configuration-table disagree")
    else:
        note = "not in pair A's table (line added by pair B)"
    print(f"  line {line:<3} wrong {wrong}/20, no answer {na}/20, to reference {ref}/20, "
          f"calls {c:.8f} USD/q ({kind}); {note}")


def total(line, rate=None, e=E, a=A):
    i = inputs[line]
    w = i["wrong"] / N if rate is None else rate
    return i["calls"] + w * e + (i["na"] + i["ref"]) / N * a


# ---------------------------------------------------------------- 2. tipping points
print("\n2. Tipping points (equal total cost per question, solved for the moving number)")
c6, c6b = inputs["6"]["calls"], inputs["6b"]["calls"]
part6b = (inputs["6b"]["na"] + inputs["6b"]["ref"]) / N * A
r_star = (c6b + part6b - c6) / E
print(f"  TP1  {c6:.8f} + r x {E:g} = {c6b:.8f} + {inputs['6b']['na'] + inputs['6b']['ref']}/20 x {A:g}")
compare("TP1 r* (line 6 vs 6b), in %", r_star * 100, 5.0005, 5e-4)
print(f"       r* x 20 = {r_star * N:.4f} wrong answers out of 20")

i4 = inputs["4"]
k4 = i4["calls"] + (i4["na"] + i4["ref"]) / N * A
E_star = (c6b + part6b - k4) / (i4["wrong"] / N)
print(f"  TP2  {i4['calls']:.8f} + {i4['wrong']}/20 x E + {i4['na']}/20 x {A:g} = {c6b:.8f} + {part6b:g}")
compare("TP2 E* (line 4 vs 6b), USD", E_star, 29.98, 0.005)

c1, c2 = inputs["1"]["calls"], inputs["2"]["calls"]
E3 = (c2 - c1) / (inputs["1"]["wrong"] / N)
compare("TP3 E* (line 1 vs line 2), USD", E3, 0.0019697, 5e-8)

# ---------------------------------------------------------------- 3. Wilson intervals
print("\n3. Wilson 95 % intervals (n = 20, z = 1.96)")
lo0, hi0 = wilson(0, N)
compare("0 of 20, lower bound, %", lo0 * 100, 0.0, 0.05)
compare("0 of 20, upper bound, % (reference: 16.1)", hi0 * 100, 16.1, 0.05)
lo1, hi1 = wilson(1, N)
compare("1 of 20 (line 4), lower bound, %", lo1 * 100, 0.9, 0.05)
compare("1 of 20 (line 4), upper bound, %", hi1 * 100, 23.6, 0.05)
lo2, hi2 = wilson(2, N)
compare("2 of 20 (line 1), lower bound, %", lo2 * 100, 2.8, 0.05)
compare("2 of 20 (line 1), upper bound, %", hi2 * 100, 30.1, 0.05)
print(f"  r* = {r_star:.4%} is {'inside' if lo0 <= r_star <= hi0 else 'OUTSIDE'} [{lo0:.1%}, {hi0:.1%}]")

# ---------------------------------------------------------------- 4. decision at the upper bound
print("\n4. Decision re-run at the upper bound")
t6_hi = total("6", rate=hi0)
t6_hi_rounded = c6 + 0.161 * E
t6b = total("6b")
compare("line 6 at upper bound, exact bound, USD/q", t6_hi, 8.06, 0.005)
compare("line 6 with the written 0.161 x 50, USD/q", t6_hi_rounded, 8.06, 0.005)
print(f"  line 6b (lower bound, calls of Cohere/Dots N/A) >= {t6b:.8f} USD/q")
print(f"  ratio line 6 / line 6b = {t6_hi / t6b:.2f}  -> {'6b cheaper' if t6b < t6_hi else '6 cheaper'}")
a_max = (c6 + hi0 * E - c6b) / ((inputs["6b"]["na"] + inputs["6b"]["ref"]) / N)
compare("max reference cost keeping 6b cheaper, USD", a_max, 16.1, 0.05)
t4_hi, t4_lo = total("4", rate=hi1), total("4", rate=lo1)
compare("line 4 at its upper bound, USD/q", t4_hi, 12.8, 0.05)
compare("line 4 at its lower bound, USD/q", t4_lo, 1.44, 0.005)
r4_star = (c6b + part6b - k4) / E
compare("line 4 break-even error rate vs 6b, %", r4_star * 100, 3.0, 0.05)
print(f"  {r4_star:.2%} is {'inside' if lo1 <= r4_star <= hi1 else 'OUTSIDE'} [{lo1:.1%}, {hi1:.1%}]")

# ---------------------------------------------------------------- 5. which side applies
print("\n5. Which configuration applies on each side, and where our use case sits")
obs6 = inputs["6"]["wrong"] / N
print(f"  TP1: r < {r_star:.2%} -> line 6 cheaper; r > {r_star:.2%} -> line 6b cheaper")
print(f"       observed 0/20 = {obs6:.0%} -> line 6 side ({total('6'):.8f} < {t6b:.8f})")
print(f"       upper bound {hi0:.1%} -> line 6b side ({t6b:.2f} < {t6_hi:.2f})")
for e_test in (E_star - 1, E_star + 1):
    cheaper = "line 4" if total("4", e=e_test) < total("6b", e=e_test) else "line 6b"
    print(f"  TP2: at E = {e_test:.2f} USD -> {cheaper} cheaper")
side = "line 6b" if E > E_star else "line 4"
print(f"       use case E = {E:g} USD > E* = {E_star:.2f} -> {side} side")
approx = (inputs["6b"]["ref"] / N * A) / E
print(f"  limit 5 shortcut r* = (10/20 x A) / E = {approx:.4%} (exact {r_star:.4%}; the shortcut drops the call costs)")

print("\nProblems found:", "none on the values" if not problems else "")
for p in problems:
    print("  -", p)
