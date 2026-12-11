# TD 3, step 3: tipping point, uncertainty, limits (pair C)

Inputs: [configuration-table.csv](configuration-table.csv) from pair A (day prices of 2026-12-02, [day-prices.csv](day-prices.csv)).
To recompute every figure below, run `python3 td3/analysis.py` from the root of the repository. It uses the standard library only.

**Use case used here:** a revenue figure shown to a customer. One wrong answer costs **200 USD**: the customer loses trust and may open a dispute. These are the Lecture 3 values for this use case. When a question gets no answer, we fall back to the reference: a validated SQL query and a Python recomputation on the CSVs, the method of `td1/compute_references.py`. We count this fallback at **2 USD** per question.
> If pair B's `decision.md` uses other values, rerun `python3 td3/analysis.py --error-cost <E> --abstention-cost <A>` and update the figures below.

Formula (statement, step 2):
`total cost per question = cost of the calls per question + (wrong / 20) x cost of an error + (no answer / 20) x cost of an abstention`

| Line | Calls per question (USD, API equivalent) | Wrong | No answer | Total cost per question (USD) | 95 % interval of the wrong-answer rate |
|---|---|---|---|---|---|
| 1. gpt-oss-20b alone | 0.00019753 | 2 of 20 | 0 of 20 | 20.00019753 | 2.8 % to 30.1 % |
| 2. gpt-oss-120b alone | 0.00039450 | 0 of 20 | 0 of 20 | 0.00039450 | 0 % to 16.1 % |
| 3. day model alone | N/A (no paid route) | 2 of 20 | 0 of 20 | ≥ 20 + calls N/A | 2.8 % to 30.1 % |
| 4. 2-of-3 quorum TD 2 | N/A (Cohere not priced, coverage 40/60) | 1 of 20 | 4 of 20 | ≥ 10.40145042 | 0.9 % to 23.6 % |
| 5. 2-of-3 quorum of the day | N/A (day model not priced, coverage 40/60) | 0 of 20 | 0 of 20 | ≥ 0.00059204 | 0 % to 16.1 % |
| 6. TD 2 routing rule | 0.00025083 (first model only) | 0 of 20 | 0 of 20 | ≥ 0.00025083 | 0 % to 16.1 % |

"≥" marks a lower bound. On lines 4 and 5, only the known subtotal is counted (0.02900849 / 20 and 0.01184075 / 20). The other members cost N/A, which is not 0. On line 6, the table costs only the first model; the checks of the rule are not costed (see [review-C.md](review-C.md)).

## 1. Tipping point

### Tipping point 1: gpt-oss-20b alone (line 1) against gpt-oss-120b alone (line 2), on the cost of an error E

Both lines are fully costed (coverage 20/20) and neither has an abstention. They differ only in their call cost and their number of wrong answers. We set the two total costs equal:

`0.00019753 + 2/20 x E = 0.00039450 + 0/20 x E`
`2/20 x E = 0.00039450 - 0.00019753 = 0.00019697`
**E\* = 0.00019697 x 10 = 0.0019697 USD, about 0.002 USD per error.**

- If an error costs **less than 0.002 USD**, gpt-oss-20b alone is cheaper.
- If an error costs **more than 0.002 USD**, gpt-oss-120b alone is cheaper.
- Our use case costs **200 USD** per error, about 100,000 times the tipping point, so it sits far on the gpt-oss-120b side. No realistic use case falls below 0.002 USD per error: even an internal dashboard costs more than that, because someone has to correct the wrong figure.

### Why the cost of an error cannot separate 120b alone (line 2), the day quorum (line 5) and the routing rule (line 6)

All three lines have 0 of 20 wrong and 0 of 20 with no answer. The cost of an error is multiplied by 0 on each side, so it cannot change the decision. On the table, the cheapest line wins. That is line 6 (0.00025083), but it costs the first model only. Line 2 (0.00039450) comes next. Line 5 costs at least 0.00059204.

So we change the moving number. The question that matters for a customer figure is not 20b against 120b. It is whether to send the answer of one model, or to check every answer against the reference first.

### Tipping point 2: gpt-oss-120b alone against gpt-oss-120b + a reference check on every answer, on the true error rate r

The check costs the same as an abstention, 2 USD per question. It catches the error, so a checked answer has no error cost.

`0.00039450 + r x 200 = 0.00039450 + 2`
**r\* = 2 / 200 = 1 %.**

- If the true error rate of gpt-oss-120b on this kind of question is **below 1 %**, sending the answer unchecked is cheaper.
- If it is **above 1 %**, checking every answer against the reference is cheaper.

On our bench we observed 0 of 20. The next section shows that 20 questions cannot tell whether the true rate is above or below 1 %.

## 2. Uncertainty: 95 % interval of the frequency the decision uses

The decision uses the wrong-answer rate of the recommended configuration. That configuration is gpt-oss-120b, alone or as the first model of the rule: **0 of 20 wrong**.
Wilson interval, with p = 0 / 20, n = 20 and z = 1.96:
`centre = (0 + 1.96² / 40) / (1 + 1.96² / 20) = 0.09604 / 1.19208 = 0.0806`
`half-width = 1.96 x sqrt(0 + 1.96² / 1600) / 1.19208 = 1.96 x 0.049 / 1.19208 = 0.0806`
**Interval: 0 % to 16.1 %.** The quick rule gives about 3 / 20 = 15 %, which agrees.

For gpt-oss-20b, with **2 of 20** wrong, the interval is **2.8 % to 30.1 %**. It overlaps the interval of gpt-oss-120b. So 20 questions do not establish that 120b is the more accurate model. Tipping point 1 holds on this bench only.

**Reading the decision again at the upper bound.**
- Tipping point 1: at 16.1 %, gpt-oss-120b alone costs 0.00039450 + 0.161 x 200 = **32.2 USD per question**. In the worst case for 20b, its rate stays at 2.8 %, which gives 0.00019753 + 0.028 x 200 = 5.6 USD. Between the two bounds the order can reverse, so "120b rather than 20b" holds on the observed frequencies, not on the intervals.
- Tipping point 2: the upper bound, 16.1 %, is 16 times the tipping rate of 1 %. At that rate, sending the answer unchecked costs **32.2 USD** in expected errors per question, against **2 USD** for the check. The tipping rate of 1 % lies inside the interval [0 %, 16.1 %]. **So the recommendation "gpt-oss-120b alone, unchecked" does not hold for a figure shown to a customer.** The data are compatible with a true rate above 1 %, and above 1 % the check is cheaper.
- **Conclusion:** for this use case, keep gpt-oss-120b as the first model (or the routing rule) and add a check before the figure is sent: the reference, or a quorum whose abstention falls back to the reference. That is the control our TD 2 rule sets for the "Customer" column. The calls are not what decides: 0.0004 USD per question against 2 to 32 USD in expected error costs.

## 3. Limits

1. **The 20 questions are neither independent nor drawn from real traffic.** They were written for one exercise on one database (`td1/`). They come in families (period, age at a date, products, combined), and several questions share the same SQL pattern. A failure on one pattern repeats. The real n is therefore smaller than 20, and the Wilson interval, which assumes independent questions, is too narrow.
2. **Reference values exist only on this test bench.** `td1/reference-td1.csv` covers C01 to C20 only. For a new customer question, nobody has written or validated the reference query. The check that tipping point 2 costs at 2 USD also needs human work, and that price is an assumption, not a measurement.
3. **The day-model lines are replayed** (`nature = replay`, [traces-day-model.csv](traces-day-model.csv)). They are not calls made today. The day model has no paid route for the exact same model, so the cost of lines 3 and 5 is N/A and the "≥" totals are lower bounds.
4. **20 questions give no general error rate, no lasting ranking of the models, and no error bound guaranteed by a quorum.** A 0 of 20 means "at most about 16 % at 95 %", not "0 %". In the modified case (see [modified-case-table.csv](modified-case-table.csv)), the day quorum drops to 16 right and 4 abstentions once gpt-oss-120b is withdrawn. That shows how fragile it is.
5. **Each call was run once** (`attempts` = 1, TD 1 run of 2026-10-21); the model versions served by the providers are not under our control, and another run may give other answers.
6. **The costs of the use case (200 USD per error and 2 USD per abstention) come from the lecture example**, not from a measurement of our own case. Every conclusion in sections 1 and 2 depends on them. That is why the script takes them as parameters.
7. **The routing line (6) costs the first model only.** The quorum or reference checks of the rule are not included, so its total is a lower bound (see [review-C.md](review-C.md)).
