"""Run the 11 reconciliation rules for every month, check the results against the
answer key, and write the exception lists, a validation report and the December close summary."""
import csv, re, sqlite3
from pathlib import Path
from collections import defaultdict

HERE = Path(__file__).parent; DATA = HERE / "data"; OUT = HERE / "output"; OUT.mkdir(exist_ok=True)
NUM = {"amount": float, "hours": float, "qty": float, "hourly_rate": float, "wavg_marked_up_price": float}
RULES = {"R1": "Unextracted charge", "R2": "Cutoff: late", "R3": "Cutoff: early", "R4": "Labor rate",
         "R5": "Parts price", "R6": "Billable flag", "R7": "Overtime", "R8": "Double extraction",
         "R9": "Reversal mismatch", "R10": "Orphan billing line", "R11": "Control totals"}

db = sqlite3.connect(":memory:")
for f in ["work_orders", "tasks", "charges", "billing_lines", "ledger_postings", "labor_rates", "employees", "parts_prices"]:
    rows = list(csv.DictReader(open(DATA / f"{f}.csv")))
    cols = list(rows[0])
    db.execute(f"CREATE TABLE {f} ({', '.join(c + (' REAL' if c in NUM else ' TEXT') for c in cols)})")
    db.executemany(f"INSERT INTO {f} VALUES ({','.join('?' * len(cols))})",
                   [[(NUM[c](r[c]) if c in NUM and r[c] != '' else r[c]) for c in cols] for r in rows])
db.execute("CREATE INDEX bl_c ON billing_lines(charge_id)"); db.execute("CREATE INDEX ch_t ON charges(task_id)")

sql = (HERE / "rules.sql").read_text()
queries = [(m.group(1), m.group(2).strip()) for m in
           re.finditer(r"-- name: (R\d+)[^\n]*\n(.*?)(?=\n-- name:|\Z)", sql, re.S)]
months = [f"2025-{m:02d}" for m in range(1, 13)]

found = []
for m in months:
    rows = []
    for rule, q in queries:
        for r in db.execute(q, {"m": m}):
            rows.append(dict(close_month=m, rule=r[0], ref_id=r[1], wo_id=r[2], dept=r[3], amount=round(r[4], 2), detail=r[5]))
    found += rows
    with open(OUT / f"exceptions_{m}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["close_month", "rule", "ref_id", "wo_id", "dept", "amount", "detail"])
        w.writeheader(); w.writerows(rows)

# ---- validation against the answer key ----
key = list(csv.DictReader(open(DATA / "answer_key.csv")))
K = {(k["close_month"], k["rule"], k["ref_id"]) for k in key}
F = {(r["close_month"], r["rule"], r["ref_id"]) for r in found}
missed, extra = sorted(K - F), sorted(F - K)
by_rule = defaultdict(lambda: [0, 0])
for k in K: by_rule[k[1]][0] += 1
for f in F & K: by_rule[f[1]][1] += 1
val = ["# Validation against the answer key", "",
       f"Planted errors: **{len(K)}** · Found: **{len(F & K)}** · Missed: **{len(missed)}** · False alarms: **{len(extra)}**", "",
       "| Rule | Check | Planted | Found |", "| --- | --- | ---: | ---: |"]
for r in RULES:
    val.append(f"| {r} | {RULES[r]} | {by_rule[r][0]} | {by_rule[r][1]} |")
if missed: val += ["", "## Missed", *[f"- {m}" for m in missed]]
if extra: val += ["", "## False alarms", *[f"- {e}" for e in extra]]
(OUT / "validation_report.md").write_text("\n".join(val) + "\n")

# ---- December close summary ----
D = "2025-12"; dec = [r for r in found if r["close_month"] == D]
def money(x): return ("-" if x < 0 else "") + f"${abs(x):,.2f}"
tot = {}
for b in ("Y", "N"):
    tot[b] = db.execute("SELECT coalesce(sum(amount),0) FROM billing_lines WHERE run_month=? AND posted_billable=?", (D, b)).fetchone()[0]
unext = sum(r["amount"] for r in dec if r["rule"] == "R1")
s = [f"# Month-end close summary – December 2025", "",
     "_Made-up demonstration data. No County data is used._", "",
     f"- Charges extracted in the December run: billable {money(tot['Y'])}, non-billable {money(tot['N'])}.",
     f"- Control totals (R11): " + ("extracted and posted amounts match for every department." if not any(r['rule']=='R11' for r in dec) else "differences found; see below."),
     f"- Exceptions found: **{len(dec)}** across {len({r['rule'] for r in dec})} rules.",
     f"- Unbilled revenue at risk (R1, never extracted): **{money(unext)}** on {sum(r['rule']=='R1' for r in dec)} charges.", "",
     "| Rule | Check | Exceptions | Amount |", "| --- | --- | ---: | ---: |"]
for r in RULES:
    rs = [x for x in dec if x["rule"] == r]
    if rs: s.append(f"| {r} | {RULES[r]} | {len(rs)} | {money(sum(x['amount'] for x in rs))} |")
eng = [x for x in dec if x["rule"] == "R6" and x["detail"].startswith("engineering")]
s += ["", "## What needs attention",
      f"- **Engineering on non-billable tasks:** {len(eng)} charges ({money(sum(x['amount'] for x in eng))}). "
      "Engineering must be charged to a billable task; move these to billable tasks or confirm they are free.",
      f"- **Unextracted charges:** {sum(r['rule']=='R1' for r in dec)} December charges were never picked up; "
      "they should be extracted before the books close.",
      "- **Cutoff:** charges from November and from January were picked up in the December run; "
      "review whether they belong to this month.", "",
      "## Trend: unextracted charges by month (R1)", "", "| Month | Charges | Amount |", "| --- | ---: | ---: |"]
for m in months:
    rs = [x for x in found if x["close_month"] == m and x["rule"] == "R1"]
    s.append(f"| {m} | {len(rs)} | {money(sum(x['amount'] for x in rs))} |")
avg = sum(sum(x["amount"] for x in found if x["close_month"] == m and x["rule"] == "R1") for m in months[:-1]) / 11
s += ["", f"December's unextracted amount is {unext / avg:.1f} times the January–November average ({money(avg)}).",
      "", "## Other months", ""] + [f"- {x['close_month']} {x['rule']} ({RULES[x['rule']]}): {x['ref_id']}, {x['detail']}."
                                     for x in found if x["close_month"] != D and x["rule"] != "R1"]
(OUT / "close_summary_2025-12.md").write_text("\n".join(s) + "\n")
print((OUT / "validation_report.md").read_text())
