"""TD 3, step 3 (pair C): tipping points, 95 % Wilson intervals, decision re-run at the upper bound.

Reads the counts of td3/decision-table.csv (pair B, lines 1 to 6b) and prints every figure of
td3/analysis.md and of the pair C box of slide 3. Run from the root of the repository:

    python3 td3/analysis.py                                    # use case of pair B: 50 USD / 5 USD
    python3 td3/analysis.py --error-cost 50 --abstention-cost 5

Standard library only. N/A costs stay N/A: where a configuration has unpriced calls, the known
subtotal is used and the result is marked as a bound, never as the cost.
"""
import argparse
import csv
import math
from pathlib import Path

TABLE = Path(__file__).resolve().parent / "decision-table.csv"
N = 20
Z = 1.96


def wilson(k, n=N, z=Z):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def calls(row):
    """(cost of the calls per question, True if fully costed). Unpriced -> known subtotal, False."""
    if not row["calls_api_equivalent_per_question_usd"].startswith("N/A"):
        return float(row["calls_api_equivalent_per_question_usd"]), True
    known = row["known_subtotal_per_question_usd"]
    return (float(known) if known else None), False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--error-cost", type=float, default=50.0, help="USD per wrong answer (pair B: 50)")
    ap.add_argument("--abstention-cost", type=float, default=5.0,
                    help="USD per question with no answer or sent to the reference (pair B: 5)")
    a = ap.parse_args()
    E, A = a.error_cost, a.abstention_cost

    with open(TABLE, encoding="utf-8", newline="") as f:
        L = {row["configuration"].split(".")[0]: row for row in csv.DictReader(f)}

    print(f"Use case: error = {E} USD, abstention / reference = {A} USD\n")
    print("line | wrong | no answer + ref | calls/q            | total/q                  | 95 % interval of wrong")
    for key, row in L.items():
        w, na = int(row["wrong"]), int(row["no_answer"]) + int(row["sent_to_reference"])
        c, full = calls(row)
        human = w / N * E + na / N * A
        if c is None:
            total = f"{human:.8f} + calls N/A"
        elif full:
            total = f"{c + human:.8f}"
        else:
            total = f">= {c + human:.8f} (+ unpriced calls)"
        lo, hi = wilson(w)
        cs = "N/A" if c is None else f"{c:.8f}{'' if full else ' known'}"
        print(f"{key:>4} | {w:>2} of 20 | {na:>2} of 20       | {cs:<18} | {total:<24} | {lo:.1%} to {hi:.1%}")

    c6, _ = calls(L["6"]); c6b, _ = calls(L["6b"]); c4, _ = calls(L["4"])
    w4, na4 = int(L["4"]["wrong"]), int(L["4"]["no_answer"])
    ref6b = int(L["6b"]["sent_to_reference"])

    # TP1: line 6 (no check) vs 6b (check). Both 0 of 20 wrong: E cannot decide.
    # Moving number: true error rate r of line 6 (6b catches those errors with its check).
    r_star = (c6b + ref6b / N * A - c6) / E
    print(f"\nTP1 (6 vs 6b, moving number r): {c6:.8f} + r x {E} = {c6b:.8f} + {ref6b}/20 x {A}")
    print(f"     r* = ({c6b:.8f} + {ref6b / N * A:.2f} - {c6:.8f}) / {E} = {r_star:.4%}  (6b known subtotal: r* is a lower bound)")
    lo, hi = wilson(int(L["6"]["wrong"]))
    print(f"     line 6 observed 0 of 20, 95 % interval {lo:.1%} to {hi:.1%}")
    print(f"     upper bound: line 6 = {c6:.8f} + {hi:.4f} x {E} = {c6 + hi * E:.2f} USD/q  vs 6b >= {c6b + ref6b / N * A:.2f} USD/q")
    print(f"     6b stays cheaper at the upper bound while the reference costs < {hi * E / (ref6b / N):.2f} USD per question")

    # TP2: line 4 (TD 2 quorum) vs 6b, moving number = cost of an error E (known subtotals only).
    e_star = (c6b + ref6b / N * A - c4 - na4 / N * A) / (w4 / N)
    print(f"\nTP2 (4 vs 6b, moving number E): {c4:.8f} + {w4}/20 x E + {na4}/20 x {A} = {c6b:.8f} + {ref6b}/20 x {A}")
    print(f"     E* = {e_star:.2f} USD (known subtotals; Cohere in both, Dots in 6b unpriced)")
    lo4, hi4 = wilson(w4)
    print(f"     line 4 observed {w4} of 20, interval {lo4:.1%} to {hi4:.1%}; "
          f"at the lower bound, error part = {lo4 * E:.2f} USD/q")

    # TP3: line 1 vs line 2 (both fully costed), moving number E.
    c1, _ = calls(L["1"]); c2, _ = calls(L["2"])
    w1 = int(L["1"]["wrong"])
    print(f"\nTP3 (1 vs 2, moving number E): {w1}/20 x E = {c2:.8f} - {c1:.8f}  ->  E* = {(c2 - c1) / (w1 / N):.7f} USD")


if __name__ == "__main__":
    main()
