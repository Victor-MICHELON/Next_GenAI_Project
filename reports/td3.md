# TD 3 - Cost, choice of configuration, presentation

Report of the sub-group, session of 11 December 2026.

Everything in this TD is computed from stored traces: [traces-td1.csv](../td1/traces-td1.csv) (100 `real` lines, one call per cell, run of 2026-10-21), [reference-td1.csv](../td1/reference-td1.csv) and the data of the day. We made no new model call. Every script uses the standard library only and runs from the root of the repository (commands in [td3/README.md](../td3/README.md)).

## 1. What we did

At 13:30 we received the data of the day, uploaded unchanged in commit `87a6663`:

- [day-prices.csv](../td3/day-prices.csv): the paid-route prices read on **2026-12-02** (Groq Developer, https://console.groq.com/docs/models). gpt-oss-120b costs 0.33 / 0.71 USD per million input / output tokens, gpt-oss-20b 0.17 / 0.36, qwen3.8-27b 0.80 / 4.00. Cohere, Dots and the day model have no paid route for the exact same model, so their cost is N/A, never 0.
- [traces-day-model.csv](../td3/traces-day-model.csv): 20 lines of the day model `inclusionai/ling-3.0-flash-sante:free`. They are **replays** (`nature = replay`), not calls of the day.
- [modified-case-en.md](../td3/modified-case-en.md): the modified case, gpt-oss-120b withdrawn.

Then, step by step:

1. **Configuration table** (pair A): six configurations with tokens, API-equivalent cost and real spend in two separate columns.
2. **Decision** (pair B): a named use case, the cost of an error and of an abstention, and the recommended configuration with its check. Then the three slides.
3. **Tipping point and uncertainty** (pair C).
4. **Cross-review**: each pair checked another pair's work.
5. **Modified case and slide 3 sources** (pair B).

## 2. Results

**Configuration table**, [configuration-table.csv](../td3/configuration-table.csv) (`python td3/build_table.py`). Cost of the calls per question, API equivalent:

- gpt-oss-20b alone: 0.00019753 USD;
- gpt-oss-120b alone: 0.00039450 USD;
- our TD 2 routing rule (first model only): 0.00025083 USD.

The two quorums are N/A (40 of 60 calls costed), and so is the day model alone (0 of 20). Real spend is N/A on every line that calls gpt-oss-120b or gpt-oss-20b (lines 1, 2, 4, 5 and 6): `cost_native` is empty and there is no dated proof of the Free plan of those accounts. It is 0 for the day model (OpenRouter `:free` routes, line 3) and for the Qwen calls (Free plan, [dated proof](../td3/evidence/groq-free-plan-oscar-2026-12-11.png)). The full calculation of one cost (line 6, 20 trace cells) is in [slide3-sources.md](../td3/slide3-sources.md).

**Decision**, [decision.md](../td3/decision.md) and [decision-table.csv](../td3/decision-table.csv) (`python td3/decision.py`):

- **Use case:** a revenue figure shown as is to partner brands in their portal.
- **Costs:** an error costs **E = 50 USD**, an abstention or a question sent to the reference **A = 5 USD**. Both are assumptions of the use case, not measurements.
- **Recommendation: line 6b**, our routing rule with the "Client" check of its TD 2 table. That is a 2-of-3 quorum of three distinct families on period and products, and the deterministic reference recalculation on the age and combined families.
- **Its cost:** on the 20 questions it gives 20 right, 0 wrong, with 10 questions sent to the reference. Its total is N/A = 2.50 USD + calls (known subtotal 0.00051607 USD per question, 26 of 40 calls costed).

**Tipping point and uncertainty**, [analysis.md](../td3/analysis.md) (`python td3/analysis.py`):

- Lines 6 and 6b both have 0 of 20 wrong, so the error cost cannot separate them. The number that moves is the true wrong-answer rate r of line 6: r\* = 5.0 %, which is 1 wrong answer in 20. It is a lower bound, because Cohere and Dots are unpriced.
- The 95 % Wilson interval of "0 of 20" runs from **0 % to 16.1 %**. It contains r\*, so 20 questions cannot settle the choice.
- At the upper bound, line 6 costs 8.06 USD per question against at least 2.50 for 6b, so 6b holds. It still holds while one reference costs less than 16.1 USD.
- Line 4 against 6b: E\* = 29.98 USD. Our 50 USD sits on the 6b side.

**Modified case**, [modified-case.md](../td3/modified-case.md) and [modified-case-table.csv](../td3/modified-case-table.csv) (`python td3/build_table.py --withdrawn openai/gpt-oss-120b`). We also recomputed the seven lines (1 to 6 and 6b) with a separate script, without `build_table.py` or `decision.py`, and got the same counts and costs.

- Line 2 becomes 0 / 0 / 20: 20 refused calls, cost 0.
- Line 4 becomes 10 / 1 / 9.
- Line 5 becomes 16 / 0 / 4.
- Line 6 becomes 16 / 0 / 4 and costs 1.00014831 USD per question.
- **The recommendation stays 6b.** It already sent the 4 age-at-a-date questions to the reference, so its total stays N/A = 2.50 USD + calls (known subtotal 0.00041355 USD per question).
- The withdrawal costs about 0 USD per question on the parts we can measure (-0.00010 USD on the known calls).

**Demonstration of the chain**, [demo_chain.py](../td3/demo_chain.py) (`python td3/demo_chain.py`) and the video [demo-video.mp4](../td3/demo-video.mp4). It is a **replay** of stored real calls (run of 2026-10-21, [traces-td1.csv](../td1/traces-td1.csv)), not a call of the day. On question C09, for each member of the TD 2 panel, it shows the call (HTTP status, tokens, prompt fingerprint), the returned SQL, the sandbox result and the verdict. Then it runs our 2-of-3 vote without the reference:

- gpt-oss-120b returns 487980 (right), Cohere and Qwen both return 0.
- The vote keeps 0 with 2 votes, against a reference of 487980: the wrong consensus of TD 2.
- Line 6b sends this age family to the reference recalculation.

## 3. Cross-review

| Reviewer | Reviewed | File | Commit reviewed | What was found and done |
|---|---|---|---|---|
| Pair A | Pair B's decision | [review-A.md](../td3/review-A.md) | `06a2593` | Same figures on lines 1, 2 and 6b. Nothing to fix. Real spend of the Qwen calls is now 0, with the proof [groq-free-plan-oscar-2026-12-11.png](../td3/evidence/groq-free-plan-oscar-2026-12-11.png). |
| Pair B | Pair C's tipping point | [review-B.md](../td3/review-B.md), [review-B-recheck.py](../td3/review-B-recheck.py) | `d5ee5fe` | Every tipping point and interval matches. There are two rounding slips (the written "0.161 x 50" gives 8.05, not 8.06; the lower bound of line 4 is 1.45, not 1.44) and two wording points (one "x of 20" read as a general rate, and r\* not marked as a lower bound). On this branch we fixed the two slide items: the formula now reads 0.1611 × 50, and r\* is written ≥ 5.0 %. The `analysis.md` fixes (the wording of limit 4, the two roundings, r\* written as an approximation) were applied in commit `7f180e0`, merged into `main` at 16:37 (PR #21). |
| Pair C | Pair A's configuration table | [review-C.md](../td3/review-C.md) | `cfc1c72` | Lines 1, 2 and 6 are right. But line 6 costs only the first model, not the check the rule applies to a customer figure. Pair B had already added line 6b, which costs that check. |

Fresh-clone check (Cyprien Avenel, 11/12): build_table.py, decision.py, analysis.py and check_slide3_sources.py run from a fresh clone; check_slide3_sources prints ALL OK.

Hashes on `main`:

- `6a09b19` (14:43): last commit before the first review file.
- `d13ff61` (14:46): review-A.
- `d5ee5fe` (14:53): review-C.
- `2395dd7` (15:06): review-B.
- `e28dea9` (15:16): last update of review-C, and the last commit on `main` before 15:30.
- `b9201b9` (15:31): Cyprien Avenel adds his name to review-A.

## 4. Successes, failures, observed causes

- **Successes:**
  - Each table is rebuilt by a script, and a second, independent script recounts it: `decision.py` stops if its counts differ from pair A's table.
  - The two cost columns never mix. N/A stays N/A, with its coverage and known subtotal.
  - Every figure of slide 3 is linked to a file and a line, and checked by `python td3/check_slide3_sources.py`.
- **Failures:**
  - We could not cost Cohere, Dots or the day model, so every quorum and line 6b has a total of N/A.
  - We have no dated proof of the Free plan for the 120b and 20b accounts, so their real spend stays N/A.
- **Observed causes:**
  - The errors are concentrated on the age families, where several models went wrong together (C09, C10).
  - The wrong consensus of TD 2 on C09 (Cohere and Qwen both return 0, reference 487980) is **still there in line 4 of the modified case**. Removing gpt-oss-120b leaves the two models that agree on the wrong value.
  - In the modified case, our rule says "wait for the refill, then abstain". A 404 withdrawal is not a quota limit, so waiting brings nothing: the question should go straight to the reference.

## 5. Limits

- The 20 questions are not independent (families share the same SQL pattern) and not drawn from real traffic. The Wilson interval assumes independence, so it is too narrow here.
- The reference exists only on this test bench (C01 to C20). For a new question, someone must write and validate a query, and 5 USD may be too low.
- The day-model lines are replays, not calls of the day.
- "x of 20" is an observation on this bench. It gives no general error rate, no lasting ranking of the models and no error bound guaranteed by the quorum.
- The error cost (50 USD) and the abstention cost (5 USD) are assumed, not measured. The tipping points move with them.
- Each call was run once (`attempts` = 1). A second run may give other answers.

## 6. Contributions

Files taken from `git log --format='%an' -- <file>`.

| Pair | Member | Files |
|---|---|---|
| A (costs) | Oscar Dujardin | [build_table.py](../td3/build_table.py), [configuration-table.csv](../td3/configuration-table.csv), [modified-case-table.csv](../td3/modified-case-table.csv), first draft of [modified-case.md](../td3/modified-case.md), upload of the data of the day, Groq Free plan evidence, [review-A.md](../td3/review-A.md), [td3/README.md](../td3/README.md), day model on slide 1 and the `analysis.md` fixes of review-B (commit `7f180e0`), [demo_chain.py](../td3/demo_chain.py) |
| A (costs) | Cyprien Avenel | reviewers line of [review-A.md](../td3/review-A.md) (commit `b9201b9`), fresh-clone check of the four TD 3 scripts (commit `62e5e97`) |
| B (decision) | Bertrand Maigre | [decision.py](../td3/decision.py), [decision.md](../td3/decision.md), [decision-table.csv](../td3/decision-table.csv), [outcomes-per-question.csv](../td3/outcomes-per-question.csv), first version of [slides.html](../td3/slides.html) |
| B (decision) | Jean-Baptiste Pasteau | [review-B.md](../td3/review-B.md), [review-B-recheck.py](../td3/review-B-recheck.py), modified-case decision (parts 1 to 3 of [modified-case.md](../td3/modified-case.md)), slide 3 fixes, [slide3-sources.md](../td3/slide3-sources.md), [check_slide3_sources.py](../td3/check_slide3_sources.py), this report |
| C (analysis) | Victor Michelon | [analysis.py](../td3/analysis.py), [analysis.md](../td3/analysis.md), pair C part of [slides.html](../td3/slides.html), [review-C.md](../td3/review-C.md) |
| C (analysis) | Héloïse Moynot | [review-C.md](../td3/review-C.md) (update) |

## 7. Use of AI tools

The scripts and texts were written with help from Claude / Claude Code. We read them, ran them and checked their outputs ourselves. No reference value comes from a model: the references are those of [reference-td1.csv](../td1/reference-td1.csv), computed with validated SQL and an independent Python recalculation ([compute_references.py](../td1/compute_references.py)).

## 8. Next steps

- Change the rule: on an HTTP 404, send the question straight to the reference instead of waiting.
- Find a paid route or a measured price for Cohere and Dots, so that the totals of the quorums and of 6b stop being N/A, before any annual projection.
- Hand in on Moodle with the repository URL, the full commit hash of the session and the link to this report.

## 9. Corrections after the session (13/12, before the hand-in)

After a last proofreading, one commit fixed the following. No figure of the tables, slides or analysis changed.

- Slide 1: the reading said that every model was right on period and products. Qwen has no value on C13 (SQL rejected by the sandbox), so it now says "right on period; on products the only miss is qwen C13".
- `actual_spend_evidence` in [configuration-table.csv](../td3/configuration-table.csv) and [modified-case-table.csv](../td3/modified-case-table.csv): the text named every possible reason for a zero spend, including OpenRouter on lines with no OpenRouter route. [build_table.py](../td3/build_table.py) now names only the reasons that apply to each line (OpenRouter `:free` routes, Groq Free plan proof, calls refused with HTTP 404).
- [td1/traces-td1.jsonl](../td1/traces-td1.jsonl), the file name asked for by the hand-in instructions: the exact concatenation of `state-A.jsonl` to `state-E.jsonl`, unchanged (the same 100 rows as `traces-td1.csv`).
- README: the path of the database (`td1/data/boutique.sqlite`) and the pack version.
