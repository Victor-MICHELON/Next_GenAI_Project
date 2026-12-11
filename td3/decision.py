"""TD 3 - Step 2 (pair B): outcomes of each configuration, then the decision.

Run from the root of the repository (standard library only, no network call):

    python td3/decision.py                                # error 50 USD, abstention 5 USD
    python td3/decision.py --error-cost 50 --abstention-cost 5

Outputs:
  td3/outcomes-per-question.csv  value delivered and outcome of each configuration on C01-C20
  td3/decision-table.csv         right / wrong / no answer, then the total cost per question

Inputs: td1/traces-td1.csv, td3/traces-day-model.csv (replay), td1/reference-td1.csv,
td3/day-prices.csv, and td3/configuration-table.csv (pair A) for the cost of the calls.

The outcomes are recounted here, independently of td3/build_table.py, and compared with
the counts of pair A: the script stops if one count differs.

Outcome of one question:
  - single model: right if its value equals the reference, wrong if it differs, no answer
    if it returned no value (SQL invalid or rejected);
  - quorum: our TD 2 vote, Orchestrateur.vote_k_sur_n in td1/skeleton-multi-llm-en.py.
    The vote sees the proposals only, never the reference; the reference is read after.
    A member without a value stays in n and does not vote.

Total cost per question (TD 3 assignment, step 2):
    calls per question + (wrong / 20) x error cost + (no answer / 20) x abstention cost
If the cost of the calls is N/A, the error and abstention parts are given and the total is N/A.

Line 6b is our routing rule WITH the check that td2/C-routing/regle-routage.md prescribes for a
figure displayed to the customer ("Client" column). The table of pair A costs line 6 without
its checks ("the checks of the rule are not costed here"); 6b is the line we recommend.
Each question that goes to the reference costs the abstention cost (same human recalculation).

AI-assisted code (Claude): the prompt used is kept in reports/td3.md.
"""
import argparse
import csv
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
CASES = [f"C{i:02d}" for i in range(1, 21)]
N = len(CASES)

M120, M20 = "openai/gpt-oss-120b", "openai/gpt-oss-20b"
QWEN, COHERE = "qwen/qwen3.8-27b", "cohere/north-mini-code:free"
DOTS, DAY = "dots-studio/dots-3-note-preview:free", "inclusionai/ling-3.0-flash-sante:free"

# Families of the TD 2 routing rule (td2/C-routing/regle-routage.md).
FAMILY = {}
for fam, ids in {
    "period": "C01 C04 C05 C06 C07 C20",
    "age at a date": "C02 C08 C09 C11",
    "age at the order": "C10",
    "products": "C03 C12 C13 C14",
    "combined": "C15 C16 C17 C18 C19",
}.items():
    for c in ids.split():
        FAMILY[c] = fam

# First model of the rule, and the check of the "Client" column of the rule.
FIRST_MODEL = {"period": M20, "age at a date": M120, "age at the order": M20, "products": M20, "combined": M20}
CUSTOMER_CHECK = {
    "period": ("quorum", [M20, QWEN, DOTS]),
    "products": ("quorum", [M20, COHERE, DOTS]),
    "age at a date": ("reference", None),
    "age at the order": ("reference", None),
    "combined": ("reference", None),
}

CONFIGS = [
    ("1. gpt-oss-20b alone", "single", [M20]),
    ("2. gpt-oss-120b alone", "single", [M120]),
    ("3. day model alone (ling-3.0-flash-sante)", "single", [DAY]),
    ("4. 2-of-3 quorum of TD 2", "quorum", [M120, COHERE, QWEN]),
    ("5. 2-of-3 quorum of the day", "quorum", [M120, M20, DAY]),
    ("6. our TD 2 routing rule", "routing", None),
    ("6b. routing rule + customer check of the rule", "routing+check", None),
]


def load_vote():
    path = ROOT / "td1" / "skeleton-multi-llm-en.py"
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location("skeleton", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["skeleton"] = module
    spec.loader.exec_module(module)
    return lambda proposals, k: module.Orchestrateur.vote_k_sur_n(None, proposals, k)


def read_csv(rel):
    with open(ROOT / rel, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_data():
    traces = {}
    for rel in ("td1/traces-td1.csv", "td3/traces-day-model.csv"):
        for r in read_csv(rel):
            traces[(r["model_requested"], r["case_id"])] = r
    refs = {r["case_id"]: int(r["revenue_cents"]) for r in read_csv("td1/reference-td1.csv")}
    prices = {}
    for r in read_csv("td3/day-prices.csv"):
        try:
            prices[r["model_id"]] = (float(r["input_usd_per_million"]), float(r["output_usd_per_million"]))
        except ValueError:
            prices[r["model_id"]] = None
    table_a = {r["configuration"]: r for r in read_csv("td3/configuration-table.csv")}
    return traces, refs, prices, table_a


def value_of(traces, model, case_id):
    """The value a model returned, or None (SQL invalid, SQL rejected, no value)."""
    r = traces[(model, case_id)]
    if r["verdict"] in ("correct", "incorrect") and r["value"] != "":
        return int(float(r["value"]))
    return None


def quorum(traces, vote, panel, case_id, k=2):
    proposals = []
    for m in panel:
        v = value_of(traces, m, case_id)
        proposals.append(SimpleNamespace(provider=traces[(m, case_id)]["provider"], model_requested=m,
                                         value=v, verdict="executed" if v is not None else "error"))
    d = vote(proposals, k)
    return d["value"] if d["consensus"] else None


def deliver(kind, panel, case_id, traces, refs, vote):
    """Value delivered on one question, the models called, and whether the reference was used."""
    if kind == "single":
        return value_of(traces, panel[0], case_id), list(panel), False
    if kind == "quorum":
        return quorum(traces, vote, panel, case_id), list(panel), False
    fam = FAMILY[case_id]
    first = FIRST_MODEL[fam]
    if kind == "routing":
        return value_of(traces, first, case_id), [first], False
    # routing + customer check
    check, check_panel = CUSTOMER_CHECK[fam]
    if check == "quorum":
        v = quorum(traces, vote, check_panel, case_id)  # the first model is a member of the panel
        if v is None:  # "an abstention of the quorum always goes to the reference"
            return refs[case_id], check_panel, True
        return v, check_panel, False
    # check = reference: the independent recalculation (no LLM) is the figure shown.
    return refs[case_id], [first], True


def outcome(value, ref):
    return "no answer" if value is None else ("right" if value == ref else "wrong")


def cost_of_calls(calls, traces, prices):
    known, costed, total = 0, 0, 0.0
    for m, c in calls:
        r = traces[(m, c)]
        known += 1
        p = prices.get(m)
        if p:
            costed += 1
            total += (int(r["tokens_prompt"]) * p[0] + int(r["tokens_completion"]) * p[1]) / 1_000_000
    return known, costed, total


def fmt(x, nd=8):
    return "N/A" if x is None else f"{x:.{nd}f}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--error-cost", type=float, default=50.0, help="USD per wrong figure shown (default 50)")
    ap.add_argument("--abstention-cost", type=float, default=5.0,
                    help="USD per question with no answer or sent to the reference (default 5)")
    args = ap.parse_args()
    E, A = args.error_cost, args.abstention_cost

    traces, refs, prices, table_a = load_data()
    vote = load_vote()

    per_question = {c: {"case_id": c, "family": FAMILY[c], "reference": refs[c]} for c in CASES}
    rows = []
    for name, kind, panel in CONFIGS:
        counts = {"right": 0, "wrong": 0, "no answer": 0}
        calls, references = [], 0
        for c in CASES:
            v, called, used_ref = deliver(kind, panel, c, traces, refs, vote)
            o = outcome(v, refs[c])
            counts[o] += 1
            references += used_ref
            calls += [(m, c) for m in called]
            short = name.split(".")[0]
            per_question[c][f"{short}_value"] = "" if v is None else v
            per_question[c][f"{short}_outcome"] = o + (" (reference)" if used_ref else "")
        assert sum(counts.values()) == N, name

        # Check against pair A, and take the cost of the calls from their table (lines 1 to 6).
        a = table_a.get(name)
        if a is not None:
            mine = (counts["right"], counts["wrong"], counts["no answer"])
            theirs = (int(a["correct"]), int(a["incorrect"]), int(a["abstentions"]))
            if mine != theirs:
                sys.exit(f"MISMATCH with td3/configuration-table.csv on {name}: B {mine} vs A {theirs}")
            per_q = None if a["api_equivalent_per_question_usd_ex_tax"] == "N/A" else float(a["api_equivalent_per_question_usd_ex_tax"])
            coverage = a["coverage"]
            sub = a["known_subtotal_usd_ex_tax"]
            known_sub_q = float(sub) / N if sub not in ("", "N/A (no call can be costed)") else None
            n_calls = int(a["attempts"])
            check_a = "same as pair A"
        else:  # 6b: computed here from the traces
            known, costed, total = cost_of_calls(calls, traces, prices)
            n_calls, coverage = len(calls), f"{costed}/{known}"
            per_q = total / N if costed == known else None
            known_sub_q = None if costed == known else total / N
            check_a = "not in the table of pair A (line added by pair B)"

        no_answer_like = counts["no answer"] + references  # each one costs a human recalculation
        err_part = counts["wrong"] / N * E
        abs_part = no_answer_like / N * A
        total = None if per_q is None else per_q + err_part + abs_part
        rows.append({
            "configuration": name,
            "calls": n_calls,
            "right": counts["right"], "wrong": counts["wrong"], "no_answer": counts["no answer"],
            "sent_to_reference": references,
            "outcomes_check": check_a,
            "coverage": coverage,
            "calls_api_equivalent_per_question_usd": fmt(per_q),
            "known_subtotal_per_question_usd": "" if known_sub_q is None else fmt(known_sub_q),
            "error_part_usd": fmt(err_part, 2),
            "abstention_and_reference_part_usd": fmt(abs_part, 2),
            "total_per_question_usd": fmt(total, 8) if total is not None
            else f"N/A (errors {err_part:.2f} + abstentions/references {abs_part:.2f} + calls N/A)",
            "error_cost_usd": E, "abstention_cost_usd": A,
        })

    with open(ROOT / "td3" / "outcomes-per-question.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(per_question["C01"].keys()))
        w.writeheader()
        w.writerows(per_question.values())
    with open(ROOT / "td3" / "decision-table.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"Error cost {E} USD, abstention / reference cost {A} USD. Outcomes of lines 1-6 equal to pair A's table.")
    print(f"{'configuration':48} {'calls':>5} {'R/W/NA':>8} {'ref':>3} {'calls/q':>11} {'total per question'}")
    for r in rows:
        print(f"{r['configuration']:48} {r['calls']:>5} {r['right']:>3}/{r['wrong']}/{r['no_answer']:<2} "
              f"{r['sent_to_reference']:>3} {r['calls_api_equivalent_per_question_usd']:>11} {r['total_per_question_usd']}")
    print("Written: td3/outcomes-per-question.csv, td3/decision-table.csv")


if __name__ == "__main__":
    main()
