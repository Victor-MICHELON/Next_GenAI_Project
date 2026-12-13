"""TD 3 - Build the configuration table from the stored traces (no network call).

Run from the root of the repository:

    python td3/build_table.py
        -> td3/configuration-table.csv  (data of the day, prices of 02/12/2026)

    python td3/build_table.py --withdrawn openai/gpt-oss-120b
        -> td3/modified-case-table.csv  (modified case of the day: the model is withdrawn)

Inputs, all in the repository:
  td1/traces-td1.csv         real TD 1 traces, one line per call (5 models x 20 questions)
  td3/traces-day-model.csv   the 20 replayed trace lines of the day model (as received at 13:30)
  td3/day-prices.csv         the dated prices of the day (as received at 13:30)
  td1/reference-td1.csv      our 20 reference values (SQL + independent check)

The quorum lines use our own TD 2 vote, Orchestrateur.vote_k_sur_n in
td1/skeleton-multi-llm-en.py (strict majority, a failed member stays in n).

Rules applied (Lecture 3, slides 23 to 29, and the TD 3 assignment):
  - one call = (input tokens x input price + output tokens x output price) / 1,000,000;
    output tokens = tokens_completion (reasoning tokens are already inside);
  - every call counts in attempts; a call refused before any answer costs 0 and goes
    into access_failures; it has no token counter;
  - a model with no dated price of the exact same model: its calls cannot be costed,
    the total is N/A, with the coverage and the known subtotal; N/A is never 0;
  - the cost per question is divided by the 20 questions asked;
  - real spend is a separate column, never added to the API equivalent.

AI-assisted code (Claude): the prompt used is kept in reports/td3.md.
"""
import argparse
import csv
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
TD1_TRACES = ROOT / "td1" / "traces-td1.csv"
DAY_TRACES = ROOT / "td3" / "traces-day-model.csv"
DAY_PRICES = ROOT / "td3" / "day-prices.csv"
REFERENCES = ROOT / "td1" / "reference-td1.csv"
CASES = [f"C{i:02d}" for i in range(1, 21)]

M120 = "openai/gpt-oss-120b"
M20 = "openai/gpt-oss-20b"
QWEN = "qwen/qwen3.8-27b"
COHERE = "cohere/north-mini-code:free"
DAY = "inclusionai/ling-3.0-flash-sante:free"

# Our TD 2 routing rule (td2/C-routing/regle-routage.md): first model per family,
# and what to do when the first model is unavailable.
AGE_AT_DATE = {"C02", "C08", "C09", "C11"}

# Real spend on Groq: cost_native is empty, so 0 is written only with a dated proof
# of the Free plan of the account that made the calls. Add one line per proof.
GROQ_FREE_PLAN_PROOF = {
    QWEN: "td3/evidence/groq-free-plan-oscar-2026-12-11.png (account of member D, Oscar, read on 2026-12-11)",
    # M120: "td3/evidence/groq-free-plan-<member A>-<date>.png",
    # M20:  "td3/evidence/groq-free-plan-<member B>-<date>.png",
}


def routing_first_model(case_id):
    return M120 if case_id in AGE_AT_DATE else M20


def routing_if_unavailable(case_id):
    """Our rule: age at a date -> wait for the refill, then abstain (no other model
    at 4/4); the other families -> gpt-oss-120b, then wait, then abstain."""
    return "defer" if case_id in AGE_AT_DATE else M120


CONFIGURATIONS = [
    {"name": "1. gpt-oss-20b alone", "kind": "single", "panel": [M20]},
    {"name": "2. gpt-oss-120b alone", "kind": "single", "panel": [M120]},
    {"name": "3. day model alone (ling-3.0-flash-sante)", "kind": "single", "panel": [DAY]},
    {"name": "4. 2-of-3 quorum of TD 2", "kind": "quorum", "panel": [M120, COHERE, QWEN], "k": 2},
    {"name": "5. 2-of-3 quorum of the day", "kind": "quorum", "panel": [M120, M20, DAY], "k": 2},
    {"name": "6. our TD 2 routing rule", "kind": "routing", "panel": [M20, M120]},
]

COLUMNS = [
    "configuration", "panel", "threshold", "case_ids", "nature", "questions_submitted",
    "attempts", "access_failures", "known_usage_attempts", "costed_attempts", "coverage",
    "input_tokens", "output_tokens",
    "api_equivalent_usd_ex_tax", "known_subtotal_usd_ex_tax", "api_equivalent_per_question_usd_ex_tax",
    "actual_spend_usd_ex_tax", "actual_spend_evidence",
    "correct", "incorrect", "abstentions", "elapsed_seconds",
    "price_date", "price_source", "trace_file", "limitations",
]


def load_vote():
    """Import our own vote_k_sur_n from the TD 1/TD 2 skeleton."""
    path = ROOT / "td1" / "skeleton-multi-llm-en.py"
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location("skeleton", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["skeleton"] = module  # needed by the dataclasses of the skeleton
    spec.loader.exec_module(module)
    return lambda proposals, k: module.Orchestrateur.vote_k_sur_n(None, proposals, k)


def load_traces():
    traces = {}
    for path, trace_file in ((TD1_TRACES, "td1/traces-td1.csv"), (DAY_TRACES, "td3/traces-day-model.csv")):
        with open(path, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                row["trace_file"] = trace_file
                traces[(row["model_requested"], row["case_id"])] = row
    return traces


def load_prices():
    prices = {}
    with open(DAY_PRICES, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            try:
                price = (float(row["input_usd_per_million"]), float(row["output_usd_per_million"]))
            except ValueError:
                price = None  # N/A: no paid route of the exact same model
            prices[row["model_id"]] = {"price": price, "date": row["price_date"], "source": row["price_source"]}
    return prices


def load_references():
    with open(REFERENCES, encoding="utf-8", newline="") as f:
        return {row["case_id"]: int(row["revenue_cents"]) for row in csv.DictReader(f)}


def call(model, case_id, traces, prices, withdrawn):
    """One call to one model on one question, read from the traces."""
    if model in withdrawn:
        # Modified case: refused before any answer (HTTP 404), no token, cost 0.
        return {"model": model, "refused": True, "value": None, "tokens_in": 0, "tokens_out": 0,
                "cost": 0.0, "spend": 0.0, "latency": 0.0, "nature": "real", "trace_file": "modified case"}
    row = traces[(model, case_id)]
    answered = row["verdict"] in ("correct", "incorrect") and row["value"] != ""
    tin = int(row["tokens_prompt"] or 0)
    tout = int(row["tokens_completion"] or 0)
    price = prices.get(model, {}).get("price")
    cost = (tin * price[0] + tout * price[1]) / 1_000_000 if price else None
    native = row["cost_native"]
    if native != "":
        spend = float(native)
    elif model in GROQ_FREE_PLAN_PROOF:
        spend = 0.0  # Groq Free plan, dated proof in the repository
    else:
        spend = None  # empty cost_native and no proof of the plan: N/A
    return {"model": model, "refused": row["http_status"] not in ("200", ""), "value": int(float(row["value"])) if answered else None,
            "tokens_in": tin, "tokens_out": tout, "cost": cost, "spend": spend,
            "latency": float(row["latency_ms"] or 0) / 1000, "nature": row["nature"], "trace_file": row["trace_file"],
            "attempts": int(row["attempts"] or 1)}


def build(config, traces, prices, refs, vote, withdrawn):
    calls, outcome = [], {"correct": 0, "incorrect": 0, "abstentions": 0}
    for case_id in CASES:
        if config["kind"] == "single":
            c = call(config["panel"][0], case_id, traces, prices, withdrawn)
            calls.append(c)
            value = c["value"]
        elif config["kind"] == "quorum":
            members = [call(m, case_id, traces, prices, withdrawn) for m in config["panel"]]
            calls.extend(members)
            proposals = [SimpleNamespace(provider=traces[(m["model"], case_id)]["provider"], model_requested=m["model"],
                                         value=m["value"], verdict="executed" if m["value"] is not None else "error")
                         for m in members]
            decision = vote(proposals, config["k"])
            value = decision["value"] if decision["consensus"] else None
        else:  # routing
            first = routing_first_model(case_id)
            c = call(first, case_id, traces, prices, withdrawn)
            calls.append(c)
            value = c["value"]
            if first in withdrawn:
                fallback = routing_if_unavailable(case_id)
                value = None
                if fallback != "defer" and fallback not in withdrawn:
                    c2 = call(fallback, case_id, traces, prices, withdrawn)
                    calls.append(c2)
                    value = c2["value"]
        if value is None:
            outcome["abstentions"] += 1
        elif value == refs[case_id]:
            outcome["correct"] += 1
        else:
            outcome["incorrect"] += 1

    known = [c for c in calls if not c["refused"]]
    costed = [c for c in known if c["cost"] is not None]
    attempts = sum(c.get("attempts", 1) for c in calls)
    failures = sum(1 for c in calls if c["refused"])
    if not known:
        total, subtotal, coverage = 0.0, None, "N/A (no call returned an answer)"
    elif len(costed) == len(known):
        total, subtotal, coverage = sum(c["cost"] for c in costed), None, f"{len(costed)}/{len(known)}"
    else:
        total, coverage = None, f"{len(costed)}/{len(known)}"
        subtotal = sum(c["cost"] for c in costed) if costed else "none"  # no call can be costed
    spend_known = all(c["spend"] is not None for c in calls)
    natures = sorted({c["nature"] for c in calls if not c["refused"]}) or ["real"]
    models = sorted({c["model"] for c in calls})
    priced = [m for m in models if prices.get(m, {}).get("price")]
    fmt = lambda x: "N/A" if x is None else f"{x:.8f}"
    return {
        "configuration": config["name"],
        "panel": " + ".join(config["panel"]),
        "threshold": f"{config['k']} of {len(config['panel'])}" if config["kind"] == "quorum" else "",
        "case_ids": "C01-C20",
        "nature": " + ".join(natures),
        "questions_submitted": len(CASES),
        "attempts": attempts,
        "access_failures": failures,
        "known_usage_attempts": len(known),
        "costed_attempts": len(costed),
        "coverage": coverage,
        "input_tokens": sum(c["tokens_in"] for c in known),
        "output_tokens": sum(c["tokens_out"] for c in known),
        "api_equivalent_usd_ex_tax": fmt(total),
        "known_subtotal_usd_ex_tax": "" if subtotal is None else ("N/A (no call can be costed)" if subtotal == "none" else fmt(subtotal)),
        "api_equivalent_per_question_usd_ex_tax": fmt(None if total is None else total / len(CASES)),
        "actual_spend_usd_ex_tax": fmt(sum(c["spend"] for c in calls)) if spend_known else "N/A",
        "actual_spend_evidence": spend_evidence(calls, spend_known, sorted({c["model"] for c in calls if c["spend"] is None})),
        **outcome,
        "elapsed_seconds": f"{sum(c['latency'] for c in known):.1f}",
        "price_date": "; ".join(f"{m}: {prices[m]['date']}" for m in priced) or "N/A",
        "price_source": "td3/day-prices.csv (" + "; ".join(sorted({prices[m]['source'] for m in priced})) + ")" if priced else "N/A: no paid route of the exact same model",
        "trace_file": "; ".join(sorted({c["trace_file"] for c in calls})),
        "limitations": limitations(config, models, prices, withdrawn),
    }


def spend_evidence(calls, spend_known, missing):
    """Name only the reasons that apply to the calls of this configuration."""
    answered = sorted({c["model"] for c in calls if not c["refused"]})
    refused = sorted({c["model"] for c in calls if c["refused"]})
    parts = []
    free = [m for m in answered if m.endswith(":free")]
    if free:
        parts.append("cost_native of the traces = 0 on the OpenRouter :free routes (" + ", ".join(free) + ")")
    proofs = [GROQ_FREE_PLAN_PROOF[m] for m in answered if m in GROQ_FREE_PLAN_PROOF]
    if proofs:
        parts.append("Groq Free plan: " + "; ".join(proofs))
    if refused:
        parts.append("refused calls (HTTP 404, no tokens) cost 0 (" + ", ".join(refused) + ")")
    text = "; ".join(parts)
    if not spend_known:
        text = ("N/A: cost_native is empty on the Groq lines of " + ", ".join(missing)
                + " and no dated proof of the Free plan of that account is in the repository")
    return text


def limitations(config, models, prices, withdrawn):
    notes = ["20 questions of one test bench: not a general error rate"]
    unpriced = [m for m in models if not prices.get(m, {}).get("price") and m not in withdrawn]
    if unpriced:
        notes.append("no dated price for " + ", ".join(unpriced) + ": API equivalent N/A, known subtotal only")
    if DAY in models:
        notes.append("day model lines are replayed (nature replay), not calls of the day")
    if config["kind"] == "routing":
        notes.append("lower bound: one call per question to the first model of the rule only; the checks of the rule for a customer figure (quorum or reference) are costed by pair B in line 6b of td3/decision-table.csv")
    if withdrawn & set(models):
        notes.append("modified case: " + ", ".join(sorted(withdrawn)) + " withdrawn, every call refused (HTTP 404), cost 0")
    return "; ".join(notes)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--withdrawn", action="append", default=[], help="model withdrawn (modified case)")
    args = parser.parse_args()
    withdrawn = set(args.withdrawn)
    out = ROOT / "td3" / ("modified-case-table.csv" if withdrawn else "configuration-table.csv")

    traces, prices, refs, vote = load_traces(), load_prices(), load_references(), load_vote()
    rows = [build(c, traces, prices, refs, vote, withdrawn) for c in CONFIGURATIONS]
    for r in rows:
        assert r["correct"] + r["incorrect"] + r["abstentions"] == 20, r["configuration"]
    with open(out, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Written: {out.relative_to(ROOT)}")
    print(f"{'configuration':45} {'calls':>5} {'fail':>4} {'right/wrong/none':>16} {'cost per question':>20} coverage")
    for r in rows:
        print(f"{r['configuration']:45} {r['attempts']:>5} {r['access_failures']:>4} "
              f"{r['correct']:>6}/{r['incorrect']}/{r['abstentions']:<6} {r['api_equivalent_per_question_usd_ex_tax']:>20} {r['coverage']}")


if __name__ == "__main__":
    main()
