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
| 4. 2-of-3 quorum of TD 2 | 60 | 20 | 10 / 1 / 9 | N/A (known subtotal 0.00105592 per question; 0.02111840 USD for the 20 questions) | 20/40 |
| 5. 2-of-3 quorum of the day | 60 | 20 | 16 / 0 / 4 | N/A (known subtotal 0.00019753 per question; 0.00395066 USD for the 20 questions) | 20/40 |
| 6. our TD 2 routing rule | 20 | 4 | 16 / 0 / 4 | 0.00014831 | 16/16 |

## 2. The new decision

Decision of pair B (Jean-Baptiste Pasteau, Bertrand Maigre), recomputed from a first draft of pair A. Same use case as [decision.md](decision.md): a revenue figure
displayed to the customer, cost of an error E = 50 USD, cost of an abstention or of a question sent to the
reference A = 5 USD.

Total cost per question = cost of the calls per question + (wrong / 20) × E + ((no answer + sent to reference) / 20) × A.

| Configuration | Calls per question (USD) | Wrong | No answer / to reference | Total cost per question (USD) |
|---|---|---|---|---|
| 1. gpt-oss-20b alone | 0.00019753 | 2 of 20 | 0 of 20 | **5.00019753** |
| 2. gpt-oss-120b alone | 0 (20 refused calls) | 0 of 20 | 20 of 20 | **5.00** |
| 6. our routing rule, no check | 0.00014831 | 0 of 20 | 4 of 20 | **1.00014831** |
| 4. 2-of-3 quorum of TD 2 | N/A (known subtotal 0.00105592, 20 refused calls) | 1 of 20 (C09: the wrong consensus 0 of Cohere and Qwen is still there) | 9 of 20 | **N/A** (2.50 + 2.25 = 4.75 + calls N/A) |
| 5. 2-of-3 quorum of the day | N/A (known subtotal 0.00019753) | 0 of 20 | 4 of 20 | **N/A** (1.00 + calls N/A) |
| 6b. routing rule + customer check | N/A (known subtotal 0.00041355, 4 refused calls) | 0 of 20 | 10 of 20 to the reference | **N/A** (2.50 + calls N/A) |

**Recommended configuration: still line 6b**, with the same check: a 2-of-3 quorum of three distinct families on
period and products, the deterministic reference recalculation on the age and combined families. When
gpt-oss-120b is withdrawn, the age-at-a-date questions go to the reference after the refused call, as our
rule says (wait for the refill, then abstain, then reference).

## 3. The difference, line by line

| Line | What changes | Why |
|---|---|---|
| 1. gpt-oss-20b alone | Nothing | This line never calls gpt-oss-120b. |
| 2. gpt-oss-120b alone | 20 attempts become 20 access failures (HTTP 404); no tokens; cost 0; coverage N/A; 20/0/0 becomes 0/0/20 | Every call is refused before any answer: no question gets a value. |
| 3. day model alone | Nothing | This line never calls gpt-oss-120b. |
| 4. 2-of-3 quorum of TD 2 | 20 of the 60 calls become access failures; known usage 40, costed 20 (Qwen only, Cohere has no price); 15/1/4 becomes 10/1/9 | gpt-oss-120b stays in n = 3 without voting (k = 2): a question has an answer only when Cohere and Qwen agree. They agree right on 10 questions, agree on the same wrong value 0 on C09 (the wrong consensus of TD 2 is still there), and disagree on 9 questions (C02, C08, C10, C11, C13, C15, C16, C17, C19). |
| 5. 2-of-3 quorum of the day | 20 of the 60 calls become access failures; known usage 40, costed 20 (gpt-oss-20b only, the day model has no price); 20/0/0 becomes 16/0/4 | gpt-oss-20b and the day model must now agree. They disagree on C02 and C11 (gpt-oss-20b wrong, day model right) and on C18 and C19 (day model wrong, gpt-oss-20b right): 4 abstentions. No wrong answer is accepted. |
| 6. our TD 2 routing rule | 4 of the 20 calls become access failures (C02, C08, C09, C11); cost per question 0.00025083 becomes 0.00014831 USD; 20/0/0 becomes 16/0/4 | Our rule ([regle-routage.md](../td2/C-routing/regle-routage.md)) sends the age-at-a-date questions to gpt-oss-120b, and when it is unavailable says: wait for the refill, then abstain (no other model at 4/4 on this family). A deferral gives no answer today. The other 16 questions still go to gpt-oss-20b. |

**Does the recommendation change?** No. Line 6b already sent the 4 age-at-a-date questions (C02, C08, C09, C11)
to the reference: the withdrawal replaces 4 costed gpt-oss-120b calls by 4 refused calls (cost 0). The errors
and reference part stays 2.50 USD per question; the known subtotal of the calls goes from 0.00051607 to
0.00041355 USD per question. The total stays N/A (Dots and Cohere have no price).

**What the withdrawal costs per question for our use case**: on the parts we can measure, about **0 USD**
(2.50 − 2.50 for errors and references; −0.00010 USD on the known calls). Without the check of line 6b, the cost
would be visible: line 6 goes from 0.00025083 to 1.00014831 USD per question, **+1.00 USD**, because the 4 age
questions would need a person.

**Limit of our rule.** Our rule says "wait for the refill, then abstain" when gpt-oss-120b is unavailable. A withdrawal with HTTP 404 is not a quota limit, so waiting brings nothing: on a 404, the question should go straight to the reference.
