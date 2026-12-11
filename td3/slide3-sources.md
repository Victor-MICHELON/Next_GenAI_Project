# TD 3, step 6: where each figure of slide 3 comes from

Slide 3 of [slides.html](slides.html), "Recommended configuration: a figure displayed to the customer".
Every figure of the slide has one line below. Run the commands from the root of the repository.

The Evidence column always gives `file:line` has `text`. The first one is the slide itself and the others are the source.
[check_slide3_sources.py](check_slide3_sources.py) opens each file, goes to that line and checks that the text is there:

```bash
python td3/check_slide3_sources.py
```

Line numbers in the CSV files count the header as line 1. In `td1/traces-td1.csv` one record spans several lines (the SQL has line breaks), so we cite its `cell_id` instead of a line number.

## Use case and costs (slide line 133)

| Figure | Value + unit | Evidence | Command that prints it | Inputs |
|---|---|---|---|---|
| Cost of an error | 50 USD per error | `td3/slides.html:133` has `Error = 50 USD`; `td3/decision.md:32` has `Cost of an error: 50 USD excl. tax`; `td3/decision-table.csv:2` has `,50.0,5.0` | `python td3/decision.py` (first line) | assumption of the use case (pair B) |
| Support time and rate | 30 min at 40 USD/h = 20 USD | `td3/slides.html:133` has `30 min support at 40 USD/h`; `td3/decision.md:32` has `30 minutes of support at 40 USD per hour (20 USD)` | none: assumption written in decision.md | assumption |
| Commercial gesture | 30 USD | `td3/slides.html:133` has `+ 30 USD gesture`; `td3/decision.md:32` has `commercial gesture of 30 USD` | none: assumption written in decision.md | assumption |
| Cost of an abstention or a reference | 5 USD per question | `td3/slides.html:133` has `Abstention or reference = 5 USD`; `td3/decision.md:34` has `Cost of an abstention: 5 USD excl. tax`; `td3/decision-table.csv:2` has `,50.0,5.0` | `python td3/decision.py` (first line) | assumption |
| Analyst time | 7.5 min at 40 USD/h | `td3/slides.html:133` has `7.5 min of analyst recalculation`; `td3/decision.md:34` has `7.5 minutes at 40 USD per hour` | none: assumption written in decision.md | assumption |
| Formula | calls + W/20 × 50 + (NA + ref)/20 × 5 | `td3/slides.html:136` has `calls + W/20 × 50 + (NA + ref)/20 × 5`; `td3/decision.md:38` has `(wrong / 20) × 50 + ((no answer + sent to reference) / 20) × 5` | none | statement, step 2 |

## Table of configurations (slide lines 139 to 146)

| Figure | Value + unit | Evidence | Command that prints it | Inputs |
|---|---|---|---|---|
| Line 1, right / wrong / no answer | 18 / 2 / 0 of 20 | `td3/slides.html:139` has `18 / 2 / 0`; `td3/decision-table.csv:2` has `alone,20,18,2,0,0,` | `python td3/decision.py` | `td1/traces-td1.csv`, `td1/reference-td1.csv` |
| Line 1, calls per question | 0.00019753 USD | `td3/slides.html:139` has `0.00019753`; `td3/configuration-table.csv:2` has `,0.00019753,` | `python td3/build_table.py` | 20b tokens of `td1/traces-td1.csv`, `td3/day-prices.csv:3` |
| Line 1, real spend | N/A | `td3/slides.html:139` has `<td class="num">N/A</td>`; `td3/configuration-table.csv:2` has `,N/A,N/A: cost_native is empty` | none (`git grep -n "cost_native is empty" td3/configuration-table.csv`) | empty `cost_native` on Groq |
| Line 1, total per question | 5.00019753 USD | `td3/slides.html:139` has `5.00019753`; `td3/decision-table.csv:2` has `,5.00019753,` | `python td3/decision.py` | 0.00019753 + 2/20 × 50 |
| Line 2, right / wrong / no answer | 20 / 0 / 0 | `td3/slides.html:140` has `20 / 0 / 0`; `td3/decision-table.csv:3` has `alone,20,20,0,0,0,` | `python td3/decision.py` | traces, reference |
| Line 2, calls and total per question | 0.00039450 USD | `td3/slides.html:140` has `0.00039450`; `td3/decision-table.csv:3` has `,0.00039450,,0.00,0.00,0.00039450,` | `python td3/decision.py` | 120b tokens, `td3/day-prices.csv:2` |
| Line 2, real spend | N/A | `td3/slides.html:140` has `<td class="num">N/A</td>`; `td3/configuration-table.csv:3` has `N/A: cost_native is empty` | none (`git grep -n "cost_native is empty" td3/configuration-table.csv`) | empty `cost_native` |
| Line 4, right / wrong / no answer | 15 / 1 / 4 | `td3/slides.html:141` has `15 / 1 / 4`; `td3/decision-table.csv:5` has `TD 2,60,15,1,4,0,` | `python td3/decision.py` | vote of `td1/skeleton-multi-llm-en.py` |
| Line 4, calls (coverage) | N/A, 40 of 60 calls costed | `td3/slides.html:141` has `N/A (40/60)`; `td3/configuration-table.csv:5` has `,40/60,` | `python td3/build_table.py` | Cohere has no price (`td3/day-prices.csv:5`) |
| Line 4, real spend | N/A | `td3/slides.html:141` has `<td class="num">N/A</td>`; `td3/configuration-table.csv:5` has `N/A: cost_native is empty` | none | empty `cost_native` on the 120b lines |
| Line 4, total | N/A = 3.50 USD + calls | `td3/slides.html:141` has `N/A = 3.50 + calls`; `td3/decision-table.csv:5` has `errors 2.50 + abstentions/references 1.00 + calls N/A` | `python td3/decision.py` | 1/20 × 50 + 4/20 × 5 |
| Line 5, right / wrong / no answer | 20 / 0 / 0 | `td3/slides.html:142` has `20 / 0 / 0`; `td3/decision-table.csv:6` has `day,60,20,0,0,0,` | `python td3/decision.py` | traces, `td3/traces-day-model.csv` (replay) |
| Line 5, calls (coverage) | N/A, 40 of 60 calls costed | `td3/slides.html:142` has `N/A (40/60)`; `td3/configuration-table.csv:6` has `,40/60,` | `python td3/build_table.py` | day model has no price (`td3/day-prices.csv:7`) |
| Line 5, real spend | N/A | `td3/slides.html:142` has `<td class="num">N/A</td>`; `td3/configuration-table.csv:6` has `N/A: cost_native is empty` | none | empty `cost_native` |
| Line 5, total | N/A = 0.00 USD + calls | `td3/slides.html:142` has `N/A = 0.00 + calls`; `td3/decision-table.csv:6` has `errors 0.00 + abstentions/references 0.00 + calls N/A` | `python td3/decision.py` | 0/20 × 50 + 0/20 × 5 |
| Line 6, right / wrong / no answer | 20 / 0 / 0 | `td3/slides.html:143` has `20 / 0 / 0`; `td3/decision-table.csv:7` has `rule,20,20,0,0,0,` | `python td3/decision.py` | traces, reference |
| Line 6, calls and total per question | 0.00025083 USD | `td3/slides.html:143` has `0.00025083`; `td3/configuration-table.csv:7` has `,0.00501661,,0.00025083,`; `td3/decision-table.csv:7` has `,0.00025083,,0.00,0.00,0.00025083,` | `python td3/decision.py` | full calculation below |
| Line 6, real spend | N/A | `td3/slides.html:143` has `<td class="num">N/A</td>`; `td3/configuration-table.csv:7` has `N/A: cost_native is empty` | none | empty `cost_native` |
| Line 6b, right / wrong / no answer | 20 / 0 / 0 (10 to the reference) | `td3/slides.html:144` has `20 / 0 / 0`; `td3/decision-table.csv:8` has `rule,40,20,0,0,10,` | `python td3/decision.py` | rule of `td2/C-routing/regle-routage.md` |
| Line 6b, calls (coverage) | N/A, 26 of 40 calls costed | `td3/slides.html:144` has `N/A (26/40)`; `td3/decision-table.csv:8` has `,26/40,` | `python td3/decision.py` | Cohere and Dots have no price (`td3/day-prices.csv:5`, `td3/day-prices.csv:6`) |
| Line 6b, real spend | N/A | `td3/slides.html:144` has `<td class="num">N/A</td>`; `td3/decision.md:48` has `known subtotal 0.00051607) \| N/A \|` | none | empty `cost_native` |
| Line 6b, total | N/A = 2.50 USD + calls | `td3/slides.html:144` has `N/A = 2.50 + calls`; `td3/decision-table.csv:8` has `errors 0.00 + abstentions/references 2.50 + calls N/A` | `python td3/decision.py` | 10/20 × 5 |
| Known call subtotal of 6b | 0.00051607 USD per question | `td3/slides.html:146` has `0.00051607 USD/q`; `td3/decision-table.csv:8` has `,0.00051607,` | `python td3/analysis.py` (line 6b) | 20b, 120b and Qwen tokens, `td3/day-prices.csv:2` to `:4` |
| Price date | 2026-12-02, Groq Developer | `td3/slides.html:146` has `Prices from Groq Developer, 2026-12-02`; `td3/day-prices.csv:2` has `Groq Developer,0.33,0.71,2026-12-02,https://console.groq.com/docs/models` | none (`git grep -n 2026-12-02 td3/day-prices.csv`) | data of the day |

## "Why 6b" box (slide lines 160 to 163)

| Figure | Value + unit | Evidence | Command that prints it | Inputs |
|---|---|---|---|---|
| Lines 2 and 6 | 0 of 20 wrong | `td3/slides.html:160` has `their 0 of 20 is not a guarantee`; `td3/decision.md:67` has `0 of 20 wrong` | `python td3/decision.py` | traces, reference |
| Models wrong together | C09 and C10 | `td3/slides.html:161` has `(C09, C10)`; `td3/decision.md:75` has `C09 (0, two models) and C10 (119410, two models)` | none (`git grep -n -e C09 -e C10 td2/A-quorum/comparaison-2sur3-3sur5.csv`) | TD 1 traces |
| Wrong value shown by line 4 | 0 instead of 487980 cents (C09) | `td3/slides.html:162` has `0 instead of 487980`; `td3/outcomes-per-question.csv:10` has `,0,wrong,`; `td1/reference-td1.csv:10` has `,487980` | `python td3/decision.py` (writes the CSV) | vote on cohere = 0 and qwen = 0 |
| Line 4, errors and abstentions part | 3.50 USD per question | `td3/slides.html:162` has `3.50 USD, more than the 2.50 USD of 6b`; `td3/decision.md:69` has `Its errors and abstentions part alone is 3.50 USD` | `python td3/decision.py` | 1/20 × 50 + 4/20 × 5 |
| Reference work of 6b | 2.50 USD per question | `td3/slides.html:163` has `2.50 USD of reference work per question`; `td3/decision-table.csv:8` has `,0.00,2.50,N/A` | `python td3/decision.py` | 10/20 × 5 |
| Known call subtotal of 6b, rounded | 0.00052 USD per question, 26 of 40 calls costed | `td3/slides.html:163` has `0.00052 USD of calls (26 of 40 calls costed`; `td3/decision-table.csv:8` has `,26/40,N/A,0.00051607,` | `python td3/analysis.py` | as above |

## "Tipping point, uncertainty" box (slide lines 169 to 172)

| Figure | Value + unit | Evidence | Command that prints it | Inputs |
|---|---|---|---|---|
| Error cost cannot decide 6 vs 6b | 0 of 20 wrong on both, 50 USD | `td3/slides.html:169` has `50 USD per error cannot decide`; `td3/analysis.md:40` has `0.00025083 + r x 50 = 0.00051607 + 10/20 x 5` | `python td3/analysis.py` (TP1) | decision-table lines 7 and 8 |
| Tipping point 1 equation | 0.00025083 + r × 50 = 0.00051607 + 10/20 × 5 | `td3/slides.html:169` has `0.00025083 + r × 50 = 0.00051607 + 10/20 × 5`; `td3/analysis.md:40` has `0.00025083 + r x 50 = 0.00051607 + 10/20 x 5` | `python td3/analysis.py` | as above |
| r\* | ≥ 5.0 %, 1 wrong answer in 20 | `td3/slides.html:169` has `r* ≥ 5.0 %, i.e. 1 wrong answer in 20`; `td3/analysis.md:42` has `5.0 % (5.0005 %), which is 1 wrong answer out of 20`; `td3/analysis.md:47` has `This value is a lower bound` | `python td3/analysis.py`; `python td3/review-B-recheck.py` | as above |
| 95 % Wilson interval of 0 of 20 | 0 % to 16.1 % | `td3/slides.html:170` has `0 % to 16.1 %`; `td3/analysis.md:73` has `The interval runs from 0 % to 16.1 %` | `python td3/analysis.py`; `python td3/review-B-recheck.py` | n = 20, z = 1.96 |
| Line 6 at the upper bound | 8.06 USD per question | `td3/slides.html:171` has `0.00025 + 0.1611 × 50 = <b>8.06 USD/q</b>`; `td3/analysis.md:78` has `**8.06 USD per question.**` | `python td3/analysis.py` (prints `0.1611 x 50.0 = 8.06`) | 0.00025083 + 0.16113 × 50 |
| Line 6b at the upper bound | ≥ 2.50 USD per question | `td3/slides.html:171` has `6b ≥ <b>2.50 USD/q</b>`; `td3/analysis.md:79` has `Line 6b: ≥ **2.50 USD per question.**` | `python td3/analysis.py` | known subtotal |
| Highest reference cost that keeps 6b | 16.1 USD | `td3/slides.html:171` has `a reference costs &lt; 16.1 USD`; `td3/analysis.md:81` has `costs less than **16.1 USD**` | `python td3/analysis.py` (prints 16.11) | 0.1611 × 50 / (10/20) |
| Tipping point 2 equation | 0.00145 + E/20 + 1.00 = 0.00052 + 2.50 | `td3/slides.html:172` has `0.00145 + E/20 + 1.00 = 0.00052 + 2.50`; `td3/analysis.md:51` has `0.00145042 + 1/20 x E + 4/20 x 5 = 0.00051607 + 10/20 x 5` | `python td3/analysis.py` (TP2) | decision-table lines 5 and 8 |
| E\* | about 30 USD per error | `td3/slides.html:172` has `E* ≈ 30 USD`; `td3/analysis.md:53` has `E\* = 29.98 USD, about 30 USD per error` | `python td3/analysis.py` | as above |
| Our use case | 50 USD, on the 6b side | `td3/slides.html:172` has `Our 50 USD sits on the 6b side`; `td3/analysis.md:57` has `Our use case puts it at **50 USD**, so it sits on the **6b side**` | `python td3/analysis.py` | E = 50 |

## "What our work does not cover" box (slide line 178)

| Figure | Value + unit | Evidence | Command that prints it | Inputs |
|---|---|---|---|---|
| Size of the bench | 20 questions, one test bench | `td3/slides.html:178` has `20 questions from one test bench`; `td3/decision.md:84` has `20 questions from one test bench`; `td1/reference-td1.csv:21` has `C20,` | none | `td1/reference-td1.csv` (C01 to C20) |

## Full calculation of one cost: calls per question of line 6

Line 6 calls the first model of our TD 2 rule once per question: gpt-oss-120b on age at a date (C02, C08, C09, C11), gpt-oss-20b on the 16 other questions. Tokens come from these 20 cells of `td1/traces-td1.csv` (`tokens_completion` already includes `tokens_reasoning`, so it is counted once):

| cell_id | tokens_prompt | tokens_completion |
|---|---:|---:|
| `groq:openai/gpt-oss-20b:C01` | 638 | 144 |
| `groq:openai/gpt-oss-120b:C02` | 632 | 513 |
| `groq:openai/gpt-oss-20b:C03` | 646 | 125 |
| `groq:openai/gpt-oss-20b:C04` | 639 | 114 |
| `groq:openai/gpt-oss-20b:C05` | 638 | 143 |
| `groq:openai/gpt-oss-20b:C06` | 638 | 143 |
| `groq:openai/gpt-oss-20b:C07` | 638 | 144 |
| `groq:openai/gpt-oss-120b:C08` | 632 | 398 |
| `groq:openai/gpt-oss-120b:C09` | 632 | 492 |
| `groq:openai/gpt-oss-20b:C10` | 626 | 243 |
| `groq:openai/gpt-oss-120b:C11` | 632 | 310 |
| `groq:openai/gpt-oss-20b:C12` | 619 | 92 |
| `groq:openai/gpt-oss-20b:C13` | 644 | 122 |
| `groq:openai/gpt-oss-20b:C14` | 646 | 125 |
| `groq:openai/gpt-oss-20b:C15` | 658 | 305 |
| `groq:openai/gpt-oss-20b:C16` | 637 | 326 |
| `groq:openai/gpt-oss-20b:C17` | 666 | 532 |
| `groq:openai/gpt-oss-20b:C18` | 653 | 307 |
| `groq:openai/gpt-oss-20b:C19` | 662 | 414 |
| `groq:openai/gpt-oss-20b:C20` | 638 | 103 |

Prices of the day, [day-prices.csv](day-prices.csv), read on 2026-12-02, source https://console.groq.com/docs/models (Groq Developer, the paid route of the same model):

- line 2: `openai/gpt-oss-120b`, 0.33 USD per million input tokens, 0.71 USD per million output tokens;
- line 3: `openai/gpt-oss-20b`, 0.17 USD per million input tokens, 0.36 USD per million output tokens.

Calculation:

- gpt-oss-20b, 16 cells: 10,286 input and 3,382 output tokens. (10,286 × 0.17 + 3,382 × 0.36) / 1,000,000 = (1,748.62 + 1,217.52) / 1,000,000 = 0.00296614 USD.
- gpt-oss-120b, 4 cells: 2,528 input and 1,713 output tokens. (2,528 × 0.33 + 1,713 × 0.71) / 1,000,000 = (834.24 + 1,216.23) / 1,000,000 = 0.00205047 USD.
- Total: 0.00296614 + 0.00205047 = **0.00501661 USD** for the 20 questions, which is `td3/configuration-table.csv:7`.
- Per question: 0.00501661 / 20 = **0.00025083 USD**, the figure on slide 3 (line 143).

`check_slide3_sources.py` reads these 20 cells in `td1/traces-td1.csv`, checks the token counts of this table, takes the prices from `td3/day-prices.csv` and recomputes 0.00025083.

## Link check

Three links of this file opened by hand by the members of pairs A and C:

| Link | Points to | Checked by | Result |
|---|---|---|---|
| [slides.html](slides.html) | slide 3, lines 131 to 187 | Victor Michelon, Héloïse Moynot, Oscar Dujardin, Cyprien Avenel | OK |
| [day-prices.csv](day-prices.csv) | prices of 2026-12-02, lines 2 and 3 | Victor Michelon, Héloïse Moynot, Oscar Dujardin, Cyprien Avenel | OK |
| [../td1/traces-td1.csv](../td1/traces-td1.csv) | the 20 cells of line 6 above | Victor Michelon, Héloïse Moynot, Oscar Dujardin, Cyprien Avenel | OK |

`check_slide3_sources.py` already checks that all three files exist.
