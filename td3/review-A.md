# TD 3 — Cross-review by pair A of the decision of pair B

- **Reviewers**: pair A, Oscar Dujardin <!-- + the other member of pair A -->.
- **Reviewed**: [decision.md](decision.md), [decision-table.csv](decision-table.csv), at commit 06a2593 (pair B, 14:42).
- **Method**: recomputed by hand and with an independent script, from `td1/traces-td1.csv` and the prices of
  [day-prices.csv](day-prices.csv), without using `decision.py`.

## What we recomputed

| Line | Pair B | Our recomputation | Check |
|---|---|---|---|
| 1. 20b alone, total per question | 5.00019753 | 0.00019753 + 2/20 × 50 = 5.00019753 | equal |
| 2. 120b alone, total per question | 0.00039450 | 0.00039450 + 0 + 0 = 0.00039450 | equal |
| 6b, calls | 40 | period 6 × 3 + products 4 × 3 + 10 single calls = 40 | equal |
| 6b, questions sent to the reference | 10 | age at a date 4 + age at the order 1 + combined 5 = 10 | equal |
| 6b, known subtotal per question | 0.00051607 | 20b and Qwen on period, 20b on products, 120b on C02 C08 C09 C11, 20b on C10 and C15 to C19: 0.00051607 | equal |
| 6b, total | N/A (2.50 + calls N/A) | 10/20 × 5 = 2.50, calls N/A (Dots and Cohere have no price) | equal |

## What we found

- No difference on the recomputed figures. The counts right / wrong / no answer of the six lines are the same as in
  [configuration-table.csv](configuration-table.csv), as `decision.py` already checks.
- The recommended configuration (6b) is not the cheapest line: decision.md argues it with figures (line 4 showed the
  wrong 0 on C09 to the customer; models went wrong together on C09 and C10). This follows check (c) of C1.2.
- Remark: the real spend of the Qwen calls is now 0, with the proof `td3/evidence/groq-free-plan-oscar-2026-12-11.png`.
  The lines that contain gpt-oss-120b or gpt-oss-20b stay N/A.

## What was fixed

Nothing to fix in decision.md. The modified case ([modified-case.md](modified-case.md)) uses the same use case and
the same costs (E = 50 USD, A = 5 USD).
