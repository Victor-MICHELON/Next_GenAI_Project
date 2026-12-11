# TD 3, step 3: tipping point, uncertainty, limits (pair C)

**Inputs:**
- the counts and costs of [decision-table.csv](decision-table.csv) (pair B);
- the call costs of [configuration-table.csv](configuration-table.csv) (pair A), at the day prices of 2026-12-02 ([day-prices.csv](day-prices.csv));
- the use case of [decision.md](decision.md) (pair B): a revenue figure shown as is to the customer. **One error costs 50 USD. One abstention, or one question sent to the reference, costs 5 USD.**

**Recompute:** from the root of the repository, run `python3 td3/analysis.py`. It uses the standard library only. To try other costs, run `python3 td3/analysis.py --error-cost E --abstention-cost A`.

**Formula (statement, step 2):**
`total per question = calls per question + (wrong / 20) x 50 + ((no answer + sent to reference) / 20) x 5`

| Line | Wrong | No answer + sent to reference | Calls per question (USD) | Total per question (USD) | 95 % interval of the wrong-answer rate |
|---|---|---|---|---|---|
| 1. gpt-oss-20b alone | 2 of 20 | 0 of 20 | 0.00019753 | 5.00019753 | 2.8 % to 30.1 % |
| 2. gpt-oss-120b alone | 0 of 20 | 0 of 20 | 0.00039450 | 0.00039450 | 0 % to 16.1 % |
| 3. day model alone (replay) | 2 of 20 | 0 of 20 | N/A | 5.00 + calls N/A | 2.8 % to 30.1 % |
| 4. 2-of-3 quorum of TD 2 | 1 of 20 | 4 of 20 | N/A (known 0.00145042) | ≥ 3.50145042 | 0.9 % to 23.6 % |
| 5. 2-of-3 quorum of the day | 0 of 20 | 0 of 20 | N/A (known 0.00059204) | ≥ 0.00059204 | 0 % to 16.1 % |
| 6. routing rule, no check | 0 of 20 | 0 of 20 | 0.00025083 | 0.00025083 | 0 % to 16.1 % |
| **6b. routing rule + customer check (recommended by B)** | 0 of 20 | 10 of 20 | N/A (known 0.00051607) | **≥ 2.50051607** | 0 % to 16.1 % |

"≥" marks a lower bound. Only the known subtotal is counted. Cohere, Dots and the day model have no price for the same model, so their calls cost N/A, which is not 0.

## 1. Tipping points

### Why the cost of an error cannot separate line 6 from line 6b

The question here is whether the check of 6b is worth its price.

- **Line 6** sends the first model's answer with no check.
- **Line 6b** checks it first: a quorum on period and products, the reference on the other families.

Both lines have **0 of 20 wrong**. In both total costs the 50 USD per error is multiplied by 0, so changing it cannot change which line is cheaper. We therefore move another number: **r, the true wrong-answer rate of line 6.** We assume that the check of 6b catches these errors:
- on the 10 questions sent to the reference, the figure shown is the deterministic recomputation;
- on the 10 questions under a quorum, a disagreement goes to the reference.

### Tipping point 1, the main one: line 6 against line 6b, moving number r

`0.00025083 + r x 50 = 0.00051607 + 10/20 x 5`
`r x 50 = 2.50051607 - 0.00025083 = 2.50026524`
**r\* = 2.50026524 / 50 = 5.0 % (5.0005 %), which is 1 wrong answer out of 20.**

- If line 6 gets **fewer than 1 answer in 20 wrong** (r < 5.0 %), line 6 with no check is cheaper.
- If line 6 gets **more than 1 in 20 wrong** (r > 5.0 %), line 6b with its check is cheaper.
- On the bench we observed 0 of 20 wrong, which puts line 6 on the "no check" side. Section 2 shows that this observation is too weak to settle the matter.
- This value is a lower bound: the calls of Cohere and Dots in 6b are N/A and not counted. With them, 6b costs a little more, so r\* is a little higher. In practice they count for nothing next to 2.50 USD.

### Tipping point 2: line 4, the TD 2 quorum, against line 6b, moving number E, the cost of an error

`0.00145042 + 1/20 x E + 4/20 x 5 = 0.00051607 + 10/20 x 5`
`0.05 x E = 2.50051607 - 1.00145042 = 1.49906565`
**E\* = 29.98 USD, about 30 USD per error.**

- If an error costs **less than about 30 USD**, the quorum of TD 2 is cheaper.
- If an error costs **more than about 30 USD**, line 6b is cheaper.
- Our use case puts it at **50 USD**, so it sits on the **6b side**.
- This is computed on known subtotals. Cohere is unpriced on both sides and Dots on the 6b side.

### Tipping point 3, for reference: line 1 (20b alone) against line 2 (120b alone), moving number E

`2/20 x E = 0.00039450 - 0.00019753`, so **E\* = 0.0019697 USD**.

Above 0.002 USD per error, 120b alone is cheaper than 20b alone. At 50 USD per error, the cost of the calls never decides the choice of the first model.

## 2. Uncertainty: 95 % interval of the frequency the decision uses

The decision for 6b rests on one frequency: **0 of 20 wrong for line 6**, that is, the first model of the rule with no check.

Wilson interval, with p = 0 / 20, n = 20, z = 1.96:
`centre = (0 + 1.96² / 40) / (1 + 1.96² / 20) = 0.09604 / 1.19208 = 0.0806`
`half-width = 1.96 x sqrt(0 + 1.96² / 1600) / 1.19208 = 0.09604 / 1.19208 = 0.0806`
**The interval runs from 0 % to 16.1 %.** As a check, the quick rule gives about 3 / 20 = 15 %.

**The interval contains the tipping point** r\* = 5.0 %. So 20 questions cannot tell whether line 6 is above or below 1 wrong answer in 20.

**The decision checked again at the upper bound, r = 16.1 %:**
- Line 6: 0.00025083 + 0.16113 x 50 = **8.06 USD per question.**
- Line 6b: ≥ **2.50 USD per question.**
- **The recommendation of 6b holds.** At the upper bound, the check costs about 3 times less than the errors it avoids.
- How robust this is to the reference cost: at the upper bound, 6b stays cheaper as long as one reference recomputation costs less than **16.1 USD** (0.161 x 50 / (10/20)). Pair B estimated 5 USD, so the decision still holds if new questions make the reference about 3 times more expensive.

**At the observed value, r = 0 of 20,** line 6 is the cheaper line: 0.00025 USD against 2.50 USD. The decision for 6b therefore does not come from the observed frequency. It comes from the uncertainty around it, and from the errors the models made together in TD 1 on the families that 6b sends to the reference (C09, C10).

**For tipping point 2, the frequency used is line 4's 1 of 20 wrong:** its interval runs from **0.9 % to 23.6 %**.
- At the upper bound, line 4 costs 0.236 x 50 + 1.00 = **12.8 USD per question**, so 6b wins clearly.
- At the lower bound, line 4 costs 0.0089 x 50 + 1.00 + 0.00145 = **1.45 USD per question**, which is less than 6b's 2.50 USD.
- Line 4 and 6b break even when line 4's error rate reaches (2.50 - 1.00) / 50 = **3.0 %**, which is inside the interval. So 20 questions do not prove that 6b beats line 4.
- What tips the choice is not a rate but a mechanism seen in the traces: a **wrong consensus** (C09, where cohere and qwen agree on 0) goes through the vote. The reference of 6b does not have this failure mode.

## 3. Limits

1. **The 20 questions are neither independent nor drawn from real traffic.** They were written for the exercise, on a single database (`td1/`), and they come in families that share the same SQL pattern (period, age, products, combined). One error on a pattern repeats. The effective sample is therefore smaller than 20, and the Wilson interval, which assumes independent questions, is too narrow.
2. **Reference values exist only on this test bench.** `td1/reference-td1.csv` covers C01 to C20. For a new customer question, nobody has written or validated the query, and 5 USD per reference is an assumption, not a measurement. Section 2 shows that the decision tolerates a cost of up to 16.1 USD per reference.
3. **The day-model lines are replays** (`nature = replay`, [traces-day-model.csv](traces-day-model.csv)), not calls made today. That model has no paid endpoint, so lines 3 and 5 cost N/A.
4. **20 questions give no general error rate, no lasting ranking of the models, and no error bound guaranteed by a quorum.** Observing 0 of 20 wrong on this bench is compatible, at 95 % and assuming independent questions, with a true rate of up to about 16 %; it is not 0 % and not a general error rate (wording proposed by pair B in review-B.md). In the modified case ([modified-case-table.csv](modified-case-table.csv), gpt-oss-120b withdrawn), the quorum of the day drops to 16 right and 4 abstentions.
5. **The error and abstention costs (50 USD and 5 USD) are assumptions of the use case** set by pair B, not measurements. The tipping points move with them: r\* ≈ (10/20 x A) / E (the call costs, a few ten-thousandths of a USD, are left out). To recompute them, use `--error-cost` and `--abstention-cost`.
6. **Tipping point 1 assumes that the check of 6b catches every error of line 6.** On the 10 questions under a quorum, a wrong consensus remains possible: two models agreeing on a wrong value, as on C09 in line 4. 6b is not error-free. It is only error-free on these 20 questions.
7. **The totals of lines 4, 5 and 6b are lower bounds** (Cohere, Dots and the day model are unpriced), and so are the tipping points derived from them.
8. **Each call was run once** (`attempts` = 1, TD 1 run of 2026-10-21). The providers decide which version of each model they serve, and a second run may give other answers.
