# TD 3 - Step 2: outcomes and decision (pair B)

Rebuild from the root of the repository (no network call, standard library only):

```bash
python td3/decision.py                                   # error 50 USD, abstention 5 USD
python td3/decision.py --error-cost 50 --abstention-cost 5
```

Outputs: [outcomes-per-question.csv](outcomes-per-question.csv) (value delivered and outcome of each configuration on C01 to C20) and [decision-table.csv](decision-table.csv) (counts and total cost per question).

## 1. Right, wrong, no answer for each configuration

The counts are recomputed question by question in `decision.py`, independently of `build_table.py` (pair A). A single model is right if its value equals the reference, wrong if it differs, and gives no answer if it returned no value. A quorum goes through our TD 2 vote, `Orchestrateur.vote_k_sur_n` in [skeleton-multi-llm-en.py](../td1/skeleton-multi-llm-en.py). The vote sees the proposals only, and the reference is read after the vote. A member with no value stays in n and does not vote. The script stops if a count differs from [configuration-table.csv](configuration-table.csv). The six lines match.

| Configuration | Calls | Right | Wrong | No answer | Where the errors and abstentions are |
|---|---:|---:|---:|---:|---|
| 1. gpt-oss-20b alone | 20 | 18 | 2 | 0 | wrong on C02 (0) and C11 (322160): age convention |
| 2. gpt-oss-120b alone | 20 | 20 | 0 | 0 | - |
| 3. day model alone (replay) | 20 | 18 | 2 | 0 | wrong on C18 (25290) and C19 (0) |
| 4. 2-of-3 quorum of TD 2 {120b, cohere, qwen} | 60 | 15 | 1 | 4 | **C09: wrong consensus 0** (cohere and qwen); abstentions C10, C15, C17, C19 |
| 5. 2-of-3 quorum of the day {120b, 20b, day model} | 60 | 20 | 0 | 0 | - (the day model votes on replayed lines) |
| 6. our TD 2 routing rule, first model only | 20 | 20 | 0 | 0 | - (C02 and C11 go to 120b, not 20b) |
| 6b. routing rule + its customer check (added by pair B) | 40 | 20 | 0 | 0 | 10 questions go to the reference (see 3) |

Each frequency is an observation on these 20 questions, for example "2 of 20" for line 1. It is not an error rate.

## 2. Named use case: a revenue figure displayed to the customer

The assistant answers revenue questions about the shop (`boutique.sqlite`), and the answer is **shown as is to partner brands in their monthly portal**. It is a figure displayed to the customer. Nobody is paid on it (that would be the partner-payment case), but nobody re-reads it before the customer sees it.

**Cost of an error: 50 USD excl. tax.** A wrong figure is seen by the customer, who opens a complaint. That is 30 minutes of support at 40 USD per hour (20 USD), plus a commercial gesture of 30 USD to keep their trust. These are the sub-group's assumptions for this use case. They are not measured, and they come neither from the model nor from the traces.

**Cost of an abstention: 5 USD excl. tax.** When the configuration gives no answer, the figure is not shown on time. An analyst recalculates it with the reference method of [compute_references.py](../td1/compute_references.py): validated SQL, then an independent Python recalculation on the CSVs. That is 7.5 minutes at 40 USD per hour. We use the same 5 USD for each question that the rule sends to the reference on purpose, because it is the same human work.

## 3. Total cost per question

Total = calls per question (API equivalent, [configuration-table.csv](configuration-table.csv)) + (wrong / 20) × 50 + ((no answer + sent to reference) / 20) × 5.

| Configuration | Calls per question, API equivalent (USD) | Real spend | Errors part | Abstentions / reference part | **Total per question (USD)** |
|---|---:|---|---:|---:|---:|
| 1. 20b alone | 0.00019753 | N/A | 2/20 × 50 = 5.00 | 0.00 | **5.00019753** |
| 2. 120b alone | 0.00039450 | N/A | 0.00 | 0.00 | **0.00039450** |
| 3. day model alone | N/A (0/20 costed) | 0 (`:free`, replay) | 2/20 × 50 = 5.00 | 0.00 | **N/A** (5.00 + calls N/A) |
| 4. quorum TD 2 | N/A (40/60; known subtotal 0.00145042) | N/A | 1/20 × 50 = 2.50 | 4/20 × 5 = 1.00 | **N/A** (3.50 + calls N/A) |
| 5. quorum of the day | N/A (40/60; known subtotal 0.00059204) | N/A | 0.00 | 0.00 | **N/A** (0.00 + calls N/A) |
| 6. routing rule, no check | 0.00025083 | N/A | 0.00 | 0.00 | **0.00025083** |
| 6b. routing rule + customer check | N/A (26/40; known subtotal 0.00051607) | N/A | 0.00 | 10/20 × 5 = 2.50 | **N/A** (2.50 + calls N/A) |

Real spend is N/A on the Groq lines: `cost_native` is empty and there is no dated proof of the Free plan (see [configuration-table.csv](configuration-table.csv), column `actual_spend_evidence`). It is never added to the API equivalent. "Known subtotal" covers only the calls with a dated price (gpt-oss-20b, gpt-oss-120b, qwen3.8-27b, prices of 2026-12-02 in [day-prices.csv](day-prices.csv)). Cohere, Dots and the day model have no paid route of the exact same model, so their calls are not in it.

## 4. Decision: line 6b, our routing rule with its customer check

**Recommended configuration: line 6b.** The first model is the one our TD 2 rule names for each family ([regle-routage.md](../td2/C-routing/regle-routage.md)). For a figure displayed to the customer, the rule then applies the check of its "Client" column:

| Family (questions) | First model | Check before the figure is shown |
|---|---|---|
| Period (C01 C04 C05 C06 C07 C20) | gpt-oss-20b | 2-of-3 quorum {20b, qwen, dots} |
| Products (C03 C12 C13 C14) | gpt-oss-20b | 2-of-3 quorum {20b, cohere, dots} |
| Age at a date (C02 C08 C09 C11) | gpt-oss-120b | reference: the figure shown is the deterministic recalculation |
| Age at the order (C10), combined (C15 to C19) | gpt-oss-20b | reference |

If the quorum abstains, the question goes to the reference. The quorum is never re-run until it agrees. The fallback model is under the same check. If 20b is unavailable, 120b takes its place under the same quorum or reference. If 120b is unavailable on age at a date, the rule waits for the refill, then abstains, and the question goes to the reference.

**Why not the cheaper lines:**

- **Lines 2 and 6** (0.00039450 and 0.00025083 USD, 0 of 20 wrong) are the cheapest. But they have no check, and a figure displayed to the customer must keep a quorum or a deterministic check. Their 0 of 20 is an observation on 20 questions, not a guarantee. On the age families, other models were wrong on the same questions: 20b on C02 and C11, qwen and cohere on C09, qwen and dots on C10. Nothing in the traces says that 120b will be right on the next age question.
- **Line 1**: 2 of 20 wrong cost 5.00 USD per question, about 25,000 times its calls.
- **Line 4**: it is the configuration that **showed the customer the wrong 0 on C09** (cohere and qwen agree on 0, reference 487980). That is our wrong consensus of TD 2. Its errors and abstentions part alone is 3.50 USD, already above the 2.50 USD of line 6b, before the calls (N/A).
- **Line 5**: 20 of 20, but it cannot be deployed. The day model has no endpoint that serves it ([day-prices.csv](day-prices.csv): "none: no endpoint serves this model"), its lines are replays, and its two other members are both openai, two correlated votes. Its known subtotal alone (0.00059204 USD) is already above line 6, without the day model.
- **Line 3**: no route, 2 of 20 wrong, replay.

**Is the check worth its price?** The check costs 2.50 USD per question of reference work, against a few ten-thousandths of a USD for the calls. In the traces of line 6 it avoids 0 of 20 errors, so on the observed frequency alone it is not justified (0 × 50 < 2.50). It is justified by two facts read in the traces:

1. On the families where 6b uses the reference, the TD 1 models went wrong together: C09 (0, two models) and C10 (119410, two models).
2. The vote of TD 2 let one of these wrong values through to the customer (line 4, C09).

The tipping point and the 95 % interval on "0 of 20" are pair C's work ([analysis.md](analysis.md)). With their bound, the decision is re-run at the upper error frequency.

**The check, named:** a 2-of-3 quorum of three distinct model families on period and products, and the deterministic reference recalculation on the age and combined families. In both cases, any disagreement between the LLM and the check is logged as a monitoring signal.

## 5. What this decision does not cover

- 20 questions from one test bench, not drawn from real traffic. "0 of 20" gives no error rate, no permanent ranking and no error bound guaranteed by the quorum.
- The error cost (50 USD) and the abstention cost (5 USD) are assumptions of the use case. They are not measured. Pair C varies them in [analysis.md](analysis.md).
- The reference exists ready-made only for these 20 questions. For a new question, someone must write and validate a query, and 5 USD may be too low. On 10 of 20 questions of line 6b, the value shown is the reference, so the LLM call there is only a monitoring signal. Dropping it would save a few ten-thousandths of a USD per question.
- Line 6b costs the calls of the quorum members from the TD 1 traces. Dots and Cohere have no price, so the total stays N/A and no annual projection is made.
- The day model lines are replays (nature `replay`), not calls of the day.
