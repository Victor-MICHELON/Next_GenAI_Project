"""Check td3/slide3-sources.md: every cited text is really at the cited line of the cited file.

Run from the root of the repository:  python td3/check_slide3_sources.py
Standard library only, no network. Exit code 1 if one check fails.

Checks:
1. each "`file:line` has `text`" of slide3-sources.md: the text is on that line of that file;
2. each figure line cites slide 3 first (td3/slides.html, lines 131 to 187), then at least one source;
3. the 20 cells of line 6: tokens equal to td1/traces-td1.csv, cost recomputed with td3/day-prices.csv
   equal to the 0.00025083 USD per question of td3/configuration-table.csv line 7;
4. the files of the link check exist.
"""
import csv
import os
import re
import sys

SOURCES = os.path.join("td3", "slide3-sources.md")
SLIDE3 = range(131, 188)
EVIDENCE = re.compile(r"`([\w./-]+):(\d+)` has `((?:[^`\\]|\\.)+?)`")

failures = 0


def report(ok, message):
    global failures
    print(("OK    " if ok else "FAIL  ") + message)
    if not ok:
        failures += 1


cache = {}


def line_of(path, number):
    if path not in cache:
        with open(path, encoding="utf-8") as f:
            cache[path] = f.read().splitlines()
    lines = cache[path]
    return lines[number - 1] if 1 <= number <= len(lines) else None


with open(SOURCES, encoding="utf-8") as f:
    md = f.read().splitlines()

# 1 and 2: the evidence of each figure line
figures = 0
for row in md:
    if not row.startswith("| ") or "` has `" not in row:
        continue
    figures += 1
    cells = [c.strip() for c in re.split(r"(?<!\\)\|", row)[1:-1]]
    name, evidence = cells[0], cells[2]
    found = EVIDENCE.findall(evidence)
    first = found[0] if found else None
    report(first is not None and first[0] == "td3/slides.html" and int(first[1]) in SLIDE3 and len(found) >= 2,
           f"{name}: cites slide 3 first, then {len(found) - 1} source(s)")
    for path, number, text in found:
        text = text.replace("\\|", "|")  # a | is escaped inside a markdown table
        if not os.path.exists(path):
            report(False, f"{name}: {path} does not exist")
            continue
        line = line_of(path, int(number))
        report(line is not None and text in line, f"{name}: {path}:{number} has '{text}'")

report(figures >= 40, f"{figures} figure lines in slide3-sources.md")

# 3: the full calculation of line 6
cells = re.findall(r"^\| `(groq:[^`]+)` \| (\d+) \| (\d+) \|$", "\n".join(md), re.M)
report(len(cells) == 20, f"{len(cells)} cells listed for line 6")
with open(os.path.join("td1", "traces-td1.csv"), newline="", encoding="utf-8") as f:
    traces = {r["cell_id"]: r for r in csv.DictReader(f)}
with open(os.path.join("td3", "day-prices.csv"), newline="", encoding="utf-8") as f:
    prices = {r["model_id"]: r for r in csv.DictReader(f)}
total = 0.0
cases = set()
for cell_id, tin, tout in cells:
    t = traces.get(cell_id)
    same = t is not None and (t["tokens_prompt"], t["tokens_completion"]) == (tin, tout)
    report(same, f"{cell_id}: {tin} in / {tout} out, as in td1/traces-td1.csv")
    if t is None:
        continue
    p = prices[t["model_requested"]]
    report(p["price_date"] == "2026-12-02", f"{cell_id}: price of {p['model_id']} dated {p['price_date']}")
    total += (int(tin) * float(p["input_usd_per_million"]) + int(tout) * float(p["output_usd_per_million"])) / 1e6
    cases.add(t["case_id"])
report(len(cases) == 20, f"the 20 cells cover {len(cases)} different questions")
with open(os.path.join("td3", "configuration-table.csv"), newline="", encoding="utf-8") as f:
    line6 = [r for r in csv.DictReader(f) if r["configuration"].startswith("6.")][0]
per_q = total / 20
report(f"{total:.8f}" == line6["api_equivalent_usd_ex_tax"],
       f"line 6 total {total:.8f} USD = configuration-table.csv {line6['api_equivalent_usd_ex_tax']}")
report(f"{per_q:.8f}" == line6["api_equivalent_per_question_usd_ex_tax"] and f"{per_q:.8f}" in line_of("td3/slides.html", 143),
       f"line 6 per question {per_q:.8f} USD = table and slide 3 line 143")

# 4: the links of the link check
links = re.findall(r"^\| \[[^\]]+\]\(([^)]+)\) \|", "\n".join(md), re.M)
report(len(links) == 3, f"{len(links)} links in the link check")
for link in links:
    report(os.path.exists(os.path.normpath(os.path.join("td3", link))), f"link {link} exists")

print(f"\n{'ALL OK' if failures == 0 else str(failures) + ' FAILED'}")
sys.exit(1 if failures else 0)
