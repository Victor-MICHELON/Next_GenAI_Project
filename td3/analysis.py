"""TD 3, step 3 (pair C): tipping points and 95 % Wilson intervals.

Reads td3/configuration-table.csv (pair A) and prints every figure used in td3/analysis.md.
Run from the root of the repository, standard library only:

    python3 td3/analysis.py                                   # customer figure: 200 USD / 2 USD
    python3 td3/analysis.py --error-cost 200 --abstention-cost 2
"""
import argparse
import csv
import math
from pathlib import Path

TABLE = Path(__file__).resolve().parent / "configuration-table.csv"
N = 20
Z = 1.96


def wilson(wrong, n=N, z=Z):
    p = wrong / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def per_question(row):
    """API equivalent per question; N/A stays None (never 0)."""
    value = row["api_equivalent_per_question_usd_ex_tax"]
    return None if value.startswith("N/A") else float(value)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--error-cost", type=float, default=200.0, help="USD per wrong answer")
    ap.add_argument("--abstention-cost", type=float, default=2.0, help="USD per question with no answer")
    args = ap.parse_args()
    E, A = args.error_cost, args.abstention_cost

    with open(TABLE, encoding="utf-8", newline="") as f:
        lines = {row["configuration"].split(".")[0]: row for row in csv.DictReader(f)}

    print(f"Use case: error = {E} USD, abstention = {A} USD\n")
    print("line | calls/question | wrong | no answer | total cost/question | 95 % interval of wrong")
    for key, row in lines.items():
        calls = per_question(row)
        wrong, abst = int(row["incorrect"]), int(row["abstentions"])
        lo, hi = wilson(wrong)
        if calls is None:
            known = row["known_subtotal_usd_ex_tax"]
            if known.startswith("N/A"):
                total = f">= {wrong / N * E + abst / N * A:.8f} + calls (calls N/A, no known subtotal)"
            else:
                lower = float(known) / N
                total = f">= {lower + wrong / N * E + abst / N * A:.8f} (calls N/A, known subtotal {lower:.8f}/question)"
        else:
            total = f"{calls + wrong / N * E + abst / N * A:.8f}"
        print(f"{key:>4} | {row['api_equivalent_per_question_usd_ex_tax']:>14} | {wrong:>2} of 20 | {abst:>2} of 20 | {total} | {lo:.1%} to {hi:.1%}")

    # Tipping point 1: line 1 (20b alone) vs line 2 (120b alone), moving number = cost of an error.
    c1, c2 = per_question(lines["1"]), per_question(lines["2"])
    w1, w2 = int(lines["1"]["incorrect"]), int(lines["2"]["incorrect"])
    e_star = (c2 - c1) / ((w1 - w2) / N)
    print(f"\nTP1: ({w1} - {w2}) / 20 x E = {c2:.8f} - {c1:.8f} = {c2 - c1:.8f}  ->  E* = {e_star:.7f} USD")

    # Tipping point 2: line 2 alone vs line 2 + independent reference check on every answer
    # (check cost = cost of an abstention, the reference recomputation). Moving number = true error rate r.
    r_star = A / E
    print(f"TP2: r x {E} + {c2:.8f} = {c2:.8f} + {A}  ->  r* = {r_star:.2%}")

    lo, hi = wilson(w2)
    print(f"Upper bound for line 2 ({w2} of 20 wrong): {hi:.1%} -> error cost per question {hi * E:.2f} USD "
          f"vs check {A:.2f} USD")


if __name__ == "__main__":
    main()
