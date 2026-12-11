# TD 3, step 4: review of pair C's tipping point by pair B

- **Reviewers:** Jean-Baptiste Pasteau, Bertrand Maigre (pair B).
- **What we reviewed:** [analysis.md](analysis.md) (pair C), and the tipping-point part of slide 3 in [slides.html](slides.html), at commit `d5ee5fe` (main, "Td3 pair c (#16)").
- **Date:** 2026-12-11.

## 1. What we recomputed

We redid pair C's numbers ourselves and did not run or import their `analysis.py`. Our script [review-B-recheck.py](review-B-recheck.py) uses only the standard library and makes no network call. Run it from the root of the repository:

```bash
python td3/review-B-recheck.py
```

Method:

1. Read every input from [decision-table.csv](decision-table.csv): wrong, no answer and sent to reference out of 20, call cost per question, error cost E = 50 USD, abstention/reference cost A = 5 USD. Cross-check the counts and call costs against [configuration-table.csv](configuration-table.csv) (pair A). Lines 1, 2, 4 and 6 are the same in both tables. Line 6b is only in pair B's table. When a call cost is N/A, the script uses the known subtotal and labels it that way. It never replaces N/A with 0.
2. Check that each value of pair C we compare against is quoted word for word from `analysis.md`.
3. Set the two total costs per question equal, solve for the number that moves, and compare.
4. Recompute the Wilson 95 % intervals (n = 20, z = 1.96), then redo the decision at the upper bound.
5. Check which configuration applies on each side of each tipping point, and where our use case sits.

Main equation, by hand (line 6 against line 6b, the number that moves is r, the true wrong-answer rate of line 6):

```
calls(6) + r x E                 = calls(6b, known subtotal) + (sent to reference / 20) x A
0.00025083 + r x 50              = 0.00051607 + 10/20 x 5
r x 50                           = 2.50051607 - 0.00025083 = 2.50026524
r*                               = 2.50026524 / 50 = 0.050005  ->  5.0005 %, i.e. 1.0001 wrong answers out of 20
```

Second tipping point (line 4 against line 6b, the number that moves is E):

```
0.00145042 + 1/20 x E + 4/20 x 5 = 0.00051607 + 10/20 x 5
0.05 x E                         = 2.50051607 - 1.00145042 = 1.49906565
E*                               = 29.98 USD
```

Wilson for 0 out of 20: centre = (0 + 1.96²/40) / (1 + 1.96²/20) = 0.09604 / 1.19208 = 0.0806, and the half-width is also 0.0806, so the interval is **0 % to 16.1 %** (16.113 %), the same as the reference value.

## 2. What we found

| Item | Pair C | Our recomputation | Same? |
|---|---|---|---|
| Tipping point 1, r\* (line 6 vs 6b) | 5.0 % (5.0005 %), 1 in 20 | 5.0005 %, 1.0001 in 20 | yes |
| Tipping point 2, E\* (line 4 vs 6b) | 29.98 USD | 29.9813 USD | yes |
| Tipping point 3, E\* (line 1 vs 2) | 0.0019697 USD | 0.0019697 USD | yes |
| Wilson 95 %, 0 of 20 | 0 % to 16.1 % | 0 % to 16.113 % | yes |
| Wilson 95 %, 1 of 20 (line 4) | 0.9 % to 23.6 % | 0.888 % to 23.614 % | yes |
| Wilson 95 %, 2 of 20 (line 1) | 2.8 % to 30.1 % | 2.787 % to 30.104 % | yes |
| Line 6 at the upper bound | 8.06 USD/q | 8.0568 USD/q (8.0503 with the written 0.161) | yes, but see problem 1 |
| Line 6b | ≥ 2.50 USD/q | ≥ 2.50051607 USD/q | yes |
| Highest reference cost that keeps 6b cheaper | 16.1 USD | 16.112 USD | yes |
| Line 4 at its upper bound | 12.8 USD/q | 12.808 USD/q | yes |
| Line 4 at its lower bound | 1.44 USD/q | 1.4455 USD/q | no, rounding (problem 2) |
| Error rate at which line 4 and 6b break even | 3.0 % | 2.998 % | yes |

**Which side applies, and where our use case is.** The script agrees with pair C:
- **Tipping point 1:** below r\* = 5.0 % line 6 (no check) is cheaper, above it line 6b is cheaper. The observed 0 of 20 puts us on the line 6 side. The upper bound of 16.1 % puts us on the line 6b side (8.06 against ≥ 2.50 USD/q, about 3.2 times). r\* is inside the interval, so 20 questions cannot settle it. Pair C says exactly that.
- **Tipping point 2:** below about 30 USD per error line 4 is cheaper, above it 6b is cheaper (the script checks this at 28.98 and 30.98 USD). Our use case, at 50 USD, is on the 6b side.

Pair C's sentence is consistent with the calculation.

**Inputs.** Every number comes from the tables. N/A is never turned into 0: lines 4, 5 and 6b are marked "≥" or "known", and r\* is called a lower bound for the right reason (Cohere and Dots in 6b are unpriced, and they could only push r\* up). The 0.00051607 for 6b is not in pair A's table. It comes from pair B's `decision-table.csv`, and `analysis.md` names that file as its input.

Problems, with exact quotes:

1. **The written formula does not give the result shown (small).** `analysis.md`, section 2: "- Line 6: 0.00025083 + 0.161 x 50 = **8.06 USD per question.**" With the 0.161 written there, the result is 8.05 (8.0503). The 8.06 comes from the unrounded bound 0.16113. Slide 3 has the same line: "line 6 = 0.00025 + 0.161 × 50 = 8.06 USD/q". The decision does not change.
2. **Rounding at line 4's lower bound (small).** "line 4 costs 0.0089 x 50 + 1.00 = **1.44 USD per question**". 0.0089 x 50 + 1.00 = 1.445, and with line 4's known calls (0.00145 USD) it is 1.4455, which rounds to 1.45. The conclusion stays the same (still below 6b's 2.50).
3. **"x of 20" worded close to a general rate (wording).** Limit 4: "Observing 0 of 20 wrong means \"at most about 16 % at 95 %\", not \"0 %\"." Read alone, this sounds like a general bound on the error rate. The statement says a frequency over 20 questions establishes no general error rate, and pair C's own limit 1 says the Wilson interval is too narrow here because the questions are not independent.
4. **The shortcut formula in limit 5 drops the calls (very small).** "r\* = (10/20 x A) / E" gives 5.0000 %, not the 5.0005 % of section 1, because it leaves out the call costs. It is fine as an approximation, but it should say so.
5. **Slide 3: the lower bound is not marked (wording), and a cited source file is missing.** The slide says "r* = 5.0 %" without saying it is a lower bound, as `analysis.md` does. The slide footer cites `td3/slide3-sources.md`, which does not exist at `d5ee5fe`. This second point is about the slides as a whole, not only pair C's part.

We found no wrong tipping point or interval, no number that does not come from the tables, no known subtotal shown as a total, and no N/A replaced by 0.

## 3. What was fixed / proposed fix

We changed nothing in `analysis.md` or `slides.html`. Pair C applies these changes:

1. Section 2 and slide 3: write `0.00025083 + 0.16113 x 50 = 8.06`, or keep 0.161 and write `= 8.05`.
2. Section 2: write `0.0089 x 50 + 1.00 + 0.00145 = 1.45 USD per question`.
3. Limit 4: replace it with "Observing 0 of 20 wrong on this bench is compatible, at 95 % and assuming independent questions, with a true rate of up to about 16 %; it is not 0 % and not a general error rate."
4. Limit 5: write `r* ≈ (10/20 x A) / E (the call costs, a few ten-thousandths of a USD, are left out)`.
5. Slide 3: write `r* ≥ 5.0 % (lower bound: Cohere and Dots unpriced)`. Whoever owns slide 3 should add `td3/slide3-sources.md` or remove the reference.

## 4. Note on tools

We wrote the script `review-B-recheck.py` with help from Claude. We read it, ran it and checked its output ourselves.
