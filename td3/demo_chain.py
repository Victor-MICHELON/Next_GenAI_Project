#!/usr/bin/env python3
"""TD 3: demonstration of the chain on one question, for the video.

One call, the returned SQL, the sandbox result, the verdict, then the 2-of-3
vote of TD 2. This is a REPLAY: the calls are the stored real calls of
2026-10-21 (td1/traces-td1.csv, nature = real). No new model call, no key,
no network. The SQL of each call is run again in the read-only sandbox, the
verdict is recomputed against td1/reference-td1.csv, and the vote uses our
TD 2 function Orchestrateur.vote_k_sur_n from td1/skeleton-multi-llm-en.py.

    python td3/demo_chain.py                 # question C09 (wrong consensus of TD 2)
    python td3/demo_chain.py --case C01      # another question
    python td3/demo_chain.py --pause 2       # pause between steps, for recording
"""
import argparse
import csv
import importlib.util
import sys
import time
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
TD1 = ROOT / "td1"
TRACES = TD1 / "traces-td1.csv"
REFERENCES = TD1 / "reference-td1.csv"
DB = TD1 / "data" / "boutique.sqlite"

# Panel of the TD 2 vote (td1/atelier-vote.py): three distinct model families.
PANEL = [
    ("groq", "openai/gpt-oss-120b"),
    ("openrouter", "cohere/north-mini-code:free"),
    ("groq", "qwen/qwen3.8-27b"),
]


def load_skeleton():
    spec = importlib.util.spec_from_file_location("skeleton", TD1 / "skeleton-multi-llm-en.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["skeleton"] = module
    spec.loader.exec_module(module)
    return module


def step(title, pause):
    time.sleep(pause)
    print()
    print("=" * 78)
    print(title)
    print("=" * 78)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--case", default="C09")
    parser.add_argument("--pause", type=float, default=0.0, help="seconds between steps")
    args = parser.parse_args()
    skeleton = load_skeleton()

    with TRACES.open(encoding="utf-8", newline="") as handle:
        rows = [r for r in csv.DictReader(handle) if r["case_id"] == args.case and r["nature"] == "real"]
    with REFERENCES.open(encoding="utf-8", newline="") as handle:
        reference = next((int(r["revenue_cents"]) for r in csv.DictReader(handle)
                          if r["case_id"] == args.case and r["revenue_cents"]), None)
    if not rows:
        raise SystemExit(f"no real trace for {args.case} in {TRACES}")
    # Last attempt of each panel member (one call per cell in our run).
    by_model = {}
    for row in rows:
        by_model[(row["provider"], row["model_requested"])] = row

    print("DEMONSTRATION - REPLAY of stored real calls (td1/traces-td1.csv, run of 2026-10-21)")
    print("No new model call: the SQL returned by each call is run again in the sandbox.")
    print(f"Question {args.case}: {rows[0]['question']}")

    proposals = []
    for number, (provider, model) in enumerate(PANEL, 1):
        row = by_model.get((provider, model))
        step(f"CALL {number}/3 - {provider}:{model}", args.pause)
        if row is None:
            print("no trace for this member: it stays in n and casts no vote")
            proposals.append(SimpleNamespace(provider=provider, model_requested=model, value=None, verdict="error"))
            continue
        print(f"HTTP {row['http_status']} | model returned: {row['model_returned']} | {row['date_utc']} UTC")
        print(f"tokens in/out: {row['tokens_prompt']}/{row['tokens_completion']} | latency: {row['latency_ms']} ms"
              f" | attempts: {row['attempts']} | prompt sha256: {row['prompt_sha256'][:16]}...")
        print("Returned SQL:")
        print("  " + (row["sql"] or "(none)").replace("\n", "\n  "))
        result = skeleton.judge(DB, row["sql"], reference)
        print(f"Sandbox result (read-only SQLite): revenue_cents = {result['value'] or '-'}")
        print(f"Verdict: {result['verdict'].upper()} (reference {reference}) {result['verdict_detail']}".rstrip())
        valid = result["verdict"] in {"correct", "incorrect"} and result["value"] not in {None, ""}
        proposals.append(SimpleNamespace(provider=provider, model_requested=model,
                                         value=int(result["value"]) if valid else None,
                                         verdict="executed" if valid else "error"))

    step("VOTE 2-of-3 (TD 2, Orchestrateur.vote_k_sur_n) - the reference is NOT given to the vote", args.pause)
    for proposal in proposals:
        name = f"{proposal.provider}:{proposal.model_requested}"
        print(f"  {name:40} -> {proposal.value}")
    decision = skeleton.Orchestrateur.vote_k_sur_n(None, proposals, 2)
    if decision["consensus"]:
        print(f"Decision: CONSENSUS on {decision['value']} ({decision['votes']} votes: {', '.join(decision['models'])})")
    else:
        print(f"Decision: ABSTAIN, no value reaches 2 votes (largest count {decision['votes']})")

    step("AFTER the decision: comparison with our reference", args.pause)
    if decision["consensus"]:
        if decision["value"] == reference:
            print(f"The consensus {decision['value']} equals the reference {reference}: right.")
        else:
            print(f"WRONG CONSENSUS: {decision['value']} agreed by {decision['votes']} models, reference {reference}.")
            print("A majority is not a proof of correctness. Our TD 3 recommendation (line 6b)")
            print("sends this family to the deterministic reference recalculation.")
    else:
        print(f"Abstention: the question goes to the reference ({reference}).")


if __name__ == "__main__":
    main()
