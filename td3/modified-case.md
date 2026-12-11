# TD 3 — Modified case of the day: gpt-oss-120b withdrawn

Fact of the day ([modified-case-en.md](modified-case-en.md), online at 13:30): this morning the provider
withdrew `openai/gpt-oss-120b`. Every call to this model is refused before any answer (HTTP 404, no value,
no token counter) and costs 0. The prices of the day and the other models do not change. No network call:
everything is recomputed from our traces.

## 1. The new table

[modified-case-table.csv](modified-case-table.csv), same columns as [configuration-table.csv](configuration-table.csv)
(kept as it was at the commit of 15:30). Rebuilt from the root of the repository with:

```bash
python td3/build_table.py --withdrawn openai/gpt-oss-120b
```

| Configuration | Attempts | Access failures | Right / wrong / no answer | API equivalent per question (USD) | Coverage |
|---|---:|---:|---|---|---|
| 1. gpt-oss-20b alone | 20 | 0 | 18 / 2 / 0 | 0.00019753 | 20/20 |
| 2. gpt-oss-120b alone | 20 | 20 | 0 / 0 / 20 | 0.00000000 | N/A (no call returned an answer) |
| 3. day model alone | 20 | 0 | 18 / 2 / 0 | N/A | 0/20 |
| 4. 2-of-3 quorum of TD 2 | 60 | 20 | 10 / 1 / 9 | N/A (known subtotal 0.02111840 USD) | 20/40 |
| 5. 2-of-3 quorum of the day | 60 | 20 | 16 / 0 / 4 | N/A (known subtotal 0.00395066 USD) | 20/40 |
| 6. our TD 2 routing rule | 20 | 4 | 16 / 0 / 4 | 0.00014831 | 16/16 |

## 2. The new decision

<!-- Pair B: same use case, same cost of an error and of an abstention as decision.md. -->

Use case, cost of an error E and cost of an abstention A: unchanged, see [decision.md](decision.md).

Total cost per question = cost of the calls per question + (wrong / 20) × E + (no answer / 20) × A.

| Configuration | Calls per question (USD) | Wrong | No answer | Total cost per question |
|---|---|---|---|---|
| 1. gpt-oss-20b alone | 0.00019753 | 2 of 20 | 0 of 20 | TODO pair B |
| 2. gpt-oss-120b alone | 0 | 0 of 20 | 20 of 20 | TODO pair B |
| 6. our TD 2 routing rule | 0.00014831 | 0 of 20 | 4 of 20 | TODO pair B |
| 5. 2-of-3 quorum of the day | N/A | 0 of 20 | 4 of 20 | N/A (errors and abstentions part: TODO) |

Recommended configuration and its check: TODO pair B.

## 3. The difference, line by line

| Line | What changes | Why |
|---|---|---|
| 1. gpt-oss-20b alone | Nothing | This line never calls gpt-oss-120b. |
| 2. gpt-oss-120b alone | 20 attempts become 20 access failures (HTTP 404); no tokens; cost 0; coverage N/A; 20/0/0 becomes 0/0/20 | Every call is refused before any answer: no question gets a value. |
| 3. day model alone | Nothing | This line never calls gpt-oss-120b. |
| 4. 2-of-3 quorum of TD 2 | 20 of the 60 calls become access failures; known usage 40, costed 20 (Qwen only, Cohere has no price); 15/1/4 becomes 10/1/9 | gpt-oss-120b stays in n = 3 without voting (k = 2): a question has an answer only when Cohere and Qwen agree. They agree right on 10 questions, agree on the same wrong value 0 on C09 (the wrong consensus of TD 2 is still there), and disagree on 9 questions (C02, C08, C10, C11, C13, C15, C16, C17, C19). |
| 5. 2-of-3 quorum of the day | 20 of the 60 calls become access failures; known usage 40, costed 20 (gpt-oss-20b only, the day model has no price); 20/0/0 becomes 16/0/4 | gpt-oss-20b and the day model must now agree. They disagree on C02 and C11 (gpt-oss-20b wrong, day model right) and on C18 and C19 (day model wrong, gpt-oss-20b right): 4 abstentions. No wrong answer is accepted. |
| 6. our TD 2 routing rule | 4 of the 20 calls become access failures (C02, C08, C09, C11); cost per question 0.00025083 becomes 0.00014831 USD; 20/0/0 becomes 16/0/4 | Our rule ([regle-routage.md](../td2/C-routing/regle-routage.md)) sends the age-at-a-date questions to gpt-oss-120b, and when it is unavailable says: wait for the refill, then abstain (no other model at 4/4 on this family). A deferral gives no answer today. The other 16 questions still go to gpt-oss-20b. |

**Does the recommendation change?** TODO pair B.

**What the withdrawal costs per question for our use case** = total cost per question of the new
recommendation − total cost per question of the first recommendation = TODO pair B.

Example with the values of Lecture 3 (E = 200 USD, A = 2 USD), if the routing rule stays recommended:
(0.00014831 + 0 × 200 + 4/20 × 2) − (0.00025083 + 0 + 0) = 0.40014831 − 0.00025083 ≈ **0.40 USD per question**:
the 4 age-at-a-date questions now need a person.
