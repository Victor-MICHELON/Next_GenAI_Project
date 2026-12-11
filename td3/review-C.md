# TD 3, step 4: review of pair A by pair C

**Reviewed by:** pair C, `<first name 1>` and `<first name 2>` (to complete). Assisted by Claude Code, on 2026-12-11.
**What we reviewed:** pair A's [configuration-table.csv](configuration-table.csv), built by [build_table.py](build_table.py) (commit `cfc1c72`).
**Commit before the review:** `9b035e5` (pair C analysis, first version). **Commit after the review:** the commit that adds this file.

## What we recomputed

**Line 6, "our TD 2 routing rule".** We recomputed it from the raw traces, without running `build_table.py`.

Method: for each of the 20 cases, we took the first model of our TD 2 rule ([regle-routage.md](../td2/C-routing/regle-routage.md)). That is gpt-oss-120b on the family "age at a date" (C02, C08, C09, C11) and gpt-oss-20b everywhere else. We then read the line `groq:<model>:<case>` in `td1/traces-td1.csv` and compared `value` with `td1/reference-td1.csv`.

| | gpt-oss-20b (16 cases) | gpt-oss-120b (C02 C08 C09 C11) | Total |
|---|---|---|---|
| `tokens_prompt` | 10,286 | 2,528 | **12,814** |
| `tokens_completion` (reasoning included, counted once) | 3,382 | 1,713 | **5,095** |
| Price of the day, in / out (USD per million, 2026-12-02, Groq Developer) | 0.17 / 0.36 | 0.33 / 0.71 | |
| Cost (USD) | (10,286 x 0.17 + 3,382 x 0.36) / 10⁶ = 0.00296614 | (2,528 x 0.33 + 1,713 x 0.71) / 10⁶ = 0.00205047 | **0.00501661** |

- Cost per question: 0.00501661 / 20 = **0.00025083 USD**. This matches pair A's table.
- Right, wrong, no answer: **20 / 0 / 0**, which adds up to 20. Every value equals the reference. This matches the table.
- Attempts: 20, all HTTP 200, `attempts` = 1 on every trace line, coverage 20/20. This matches the table.
- Real spend: N/A, because `cost_native` is empty on Groq. This matches the table.

Cross-check: on the modified-case line 6 (gpt-oss-120b withdrawn), the 16 gpt-oss-20b cases above give 10,286 / 3,382 tokens and 0.00296614 USD. This matches `modified-case-table.csv`, which also shows 4 abstentions, on C02, C08, C09 and C11.

We also recomputed the totals of lines 1 and 2 from the traces: 12,814 / 4,923 tokens give 0.00395066 USD, and 12,814 / 5,157 tokens give 0.00789009 USD. Both match the table.

## What we found

1. **The figures are right.** We found no calculation error on lines 1, 2 and 6.
2. **Line 6 does not cost the configuration that the rule applies to a customer figure.** It costs only one call to the first model. For a figure shown to a customer, our TD 2 rule calls for a 2-of-3 quorum on period and products, and for the reference on the other families. The table notes this in `limitations` ("the checks of the rule are not costed here"). The column `api_equivalent_per_question_usd_ex_tax` still shows 0.00025083 with no "≥", and that is the cheapest line in the table. A reader who compares line 6 with lines 2 and 5 on this column would wrongly conclude that the rule is the cheapest configuration for the customer use case.
3. Minor: line 3 writes the known subtotal as "N/A (no call can be costed)". That is correct, because N/A is not 0. A script that reads the column as a number has to handle this case; our `analysis.py` does.

## What we fixed

- Pair B made the same point independently. [decision-table.csv](decision-table.csv) adds a line **6b, "routing rule + customer check"**, which counts the quorum members and the 10 questions sent to the reference. Its total is ≥ 2.50051607 USD per question instead of 0.00025083.
- In [analysis.md](analysis.md), we now compare line 6, the routing rule without a check, with 6b in tipping point 1. Line 6 is the cheapest line only when it has no check, and the analysis says so explicitly.
- We did not change pair A's CSV or script: that is pair A's work. **Proposal for pair A:** add "lower bound: first model only" to the `limitations` field of line 6, or add a line 6b, "routing rule, customer column", that costs the quorum members of the period and products families.
