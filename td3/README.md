# TD 3 — Cost, choice of configuration, presentation (11 December 2026)

Statement: [enonce-td3-en](enonce-td3-en.html) ([md](enonce-td3-en.md), [pdf](enonce-td3-en.pdf)).
Report: [../reports/td3.md](../reports/td3.md).

## Rebuild the tables (from the root of the repository, fresh clone, no network)

```bash
python td3/build_table.py                                   # -> td3/configuration-table.csv
python td3/build_table.py --withdrawn openai/gpt-oss-120b   # -> td3/modified-case-table.csv (modified case)
python td3/check_slide3_sources.py                          # checks each figure of slide 3 against td3/slide3-sources.md
python td3/demo_chain.py --pause 2                          # demonstration (replay): one call, SQL, sandbox, verdict, vote
```

Python 3.10 or later, standard library only. On Linux and macOS, use `python3`.
The quorum lines reuse our TD 2 vote, `Orchestrateur.vote_k_sur_n` in `td1/skeleton-multi-llm-en.py`.

## Where each file is

| File | Content |
|---|---|
| `day-prices.csv`, `traces-day-model.csv`, `traces-day-model.jsonl`, `modified-case-en.md` | Data of the day, **as received at 13:30**, not modified |
| `build_table.py` | Computes both tables from `td1/traces-td1.csv`, `td3/traces-day-model.csv`, `td3/day-prices.csv` and `td1/reference-td1.csv` |
| `configuration-table.csv` | Step 1: six configurations on the data of the day |
| `modified-case-table.csv` | Step 5: the same six lines with gpt-oss-120b withdrawn |
| `evidence/groq-free-plan-oscar-2026-12-11.png` | Groq Free plan of member D (Qwen calls): real spend 0 on those calls; the 120b and 20b lines stay N/A (no proof of the plan of those accounts) |
| `decision.py`, `outcomes-per-question.csv`, `decision-table.csv` | Step 2 (pair B): right / wrong / no answer recounted per question and checked against the table of pair A, total cost per question (`python td3/decision.py`) |
| `decision.md` | Step 2: use case, cost of an error and of an abstention, recommended configuration and its check |
| `analysis.md` | Step 3: tipping point, 95 % interval, limits |
| `slides.html` | Step 2: the three slides (open in a browser, print to PDF) |
| `review-A.md`, `review-B.md`, `review-C.md` | Step 4: cross-review of each pair |
| `modified-case.md` | Step 5: new table, new decision, difference explained |
| `slide3-sources.md`, `check_slide3_sources.py` | Step 6: each figure of the third slide and its evidence, and the script that checks it |
| `demo_chain.py`, `demo-video.mp4` | Demonstration of the chain on C09 for the video: replay of the stored real calls, returned SQL, sandbox result, verdict, then the 2-of-3 vote (wrong consensus) |
| `methode-cout-en`, `portefeuille-modeles-en` | Kit documents (cost method, portfolio) |

## One call computed by hand

Trace line `groq:openai/gpt-oss-120b:C01` of `td1/traces-td1.csv` (real call of 2026-10-21):
`tokens_prompt` = 638, `tokens_completion` = 102 (its 20 `tokens_reasoning` are already inside, counted once).

Price of the day for gpt-oss-120b on its paid route (Groq Developer), `td3/day-prices.csv`:
0.33 USD per million input tokens, 0.71 USD per million output tokens, read on 2026-12-02,
source https://console.groq.com/docs/models.

(638 × 0.33 + 102 × 0.71) / 1,000,000 = (210.54 + 72.42) / 1,000,000 = **0.00028296 USD** excluding tax (API equivalent).
Real spend of this call: N/A (`cost_native` is empty on Groq, and no dated proof of the Free plan is in the repository).

## Rules applied in the tables

- Every call counts in `attempts`, every member of a quorum included.
- A call refused before any answer (modified case: HTTP 404) stays in `attempts`, goes into `access_failures`, has no tokens and costs 0.
- A model with no dated price of the exact same model (Cohere, Dots, the day model): API equivalent **N/A**, never 0; coverage = costed calls / calls with an answer; the known subtotal is not the cost of the configuration.
- Cost per question = total / 20 questions asked.
- Real spend and API equivalent are two separate columns, never added.
- right + wrong + no answer = 20 on every line (checked by the script).
