"""Generate made-up work-order charge data (Jan-Dec 2025) with planted errors.
No real County data. Seeded, so every run produces the same files.
Writes data/*.csv and data/answer_key.csv."""
import csv, random, datetime as dt
from pathlib import Path

random.seed(2025)
OUT = Path(__file__).parent / "data"; OUT.mkdir(exist_ok=True)
YEAR = 2025
DEPTS = ["Water & Sewer", "Transit", "Parks", "Police", "Fire Rescue", "Libraries"]
CLASSES = [("CST", "Customer service technician", 38.50), ("TEC", "Technician", 46.75),
           ("PM", "Project manager", 68.20), ("ENG", "Engineer", 82.40)]
RATE = {c: r for c, _, r in CLASSES}
PARTS = [(f"P{n:03d}", d, p) for n, (d, p) in enumerate([
    ("Network switch", 412.30), ("Patch cable", 6.85), ("Radio antenna", 129.90),
    ("Server power supply", 188.40), ("Rack shelf", 54.20), ("Fiber module", 96.75),
    ("Keyboard", 21.40), ("Monitor", 164.10), ("UPS battery", 72.60), ("Laptop dock", 118.95)], 1)]
PRICE = {p: pr for p, _, pr in PARTS}
EMPS = [(f"E{n:03d}", random.choices(list(RATE), weights=[3, 6, 2, 2])[0]) for n in range(1, 41)]
EMP_CLASS = dict(EMPS)
LABOR_EMPS = [e for e, c in EMPS if c != "ENG"]
ENG_EMPS = [e for e, c in EMPS if c == "ENG"]

def r2(x): return round(x + 1e-9, 2)
def month_days(m):
    first = dt.date(YEAR, m, 1)
    nxt = dt.date(YEAR + (m == 12), m % 12 + 1, 1)
    return [first + dt.timedelta(d) for d in range((nxt - first).days)]
def ym(d): return d.strftime("%Y-%m")

wos, tasks, charges, lines, key = [], [], [], [], []
ids = {"wo": 0, "task": 0, "ch": 0, "line": 0}
def nid(k, p):
    ids[k] += 1; return f"{p}{ids[k]:06d}"

def add_charge(task, date, ctype, extract_run, posted_billable=None, **kw):
    """Create a charge with a correct amount; extract_run = 'YYYY-MM' or None."""
    c = dict(charge_id=nid("ch", "C"), task_id=task["task_id"], charge_date=date.isoformat(),
             charge_type=ctype, employee_id="", class_code="", hours="", part_id="", qty="",
             amount=0.0, ot_approved="", reverses_charge_id="")
    if ctype in ("LABOR", "ENG", "OT"):
        emp = kw.get("emp") or random.choice(ENG_EMPS if ctype == "ENG" else LABOR_EMPS)
        hrs = kw.get("hours") or random.choice([0.5, 1, 1.5, 2, 3, 4, 6, 8])
        mult = 1.5 if ctype == "OT" else 1.0
        c.update(employee_id=emp, class_code=EMP_CLASS[emp], hours=hrs,
                 amount=r2(hrs * RATE[EMP_CLASS[emp]] * mult))
        if ctype == "OT": c["ot_approved"] = "Y"
    elif ctype == "PARTS":
        p = random.choice(list(PRICE)); q = random.randint(1, 6)
        c.update(part_id=p, qty=q, amount=r2(q * PRICE[p]))
    else:  # MISC handling cost
        c["amount"] = random.choice([15.00, 25.00, 40.00])
    charges.append(c)
    if extract_run:
        pb = posted_billable if posted_billable is not None else expected_posted(task, ctype)
        add_line(extract_run, c["charge_id"], c["amount"], pb, task["dept"])
    return c

def expected_posted(task, ctype):
    if ctype == "PARTS": return "Y"            # parts are always billable
    return task["billable"]                    # labor, OT, engineering, misc follow the task flag

def add_line(run, charge_id, amount, pb, dept):
    lines.append(dict(line_id=nid("line", "L"), run_month=run, charge_id=charge_id,
                      amount=amount, posted_billable=pb, dept=dept))

def new_wo(m):
    days = month_days(m)
    od = random.choice(days[:20]); cd = od + dt.timedelta(random.randint(1, 25))
    wo = dict(wo_id=nid("wo", "WO"), dept=random.choice(DEPTS), open_date=od.isoformat(),
              close_date=cd.isoformat() if cd.month == m and cd.year == YEAR else "",
              status="CLOSED" if cd.month == m and cd.year == YEAR else "OPEN")
    wos.append(wo); return wo, days

def new_task(wo, billable, ttype="REGULAR"):
    t = dict(task_id=nid("task", "T"), wo_id=wo["wo_id"], task_type=ttype, billable=billable, dept=wo["dept"])
    tasks.append(t); return t

# ---------- normal data, every month ----------
for m in range(1, 13):
    run = f"{YEAR}-{m:02d}"
    for _ in range(500):
        wo, days = new_wo(m)
        for _ in range(random.randint(1, 4)):
            t = new_task(wo, random.choices(["Y", "N"], weights=[7, 3])[0])
            for _ in range(random.randint(1, 4)):
                ctype = random.choices(["LABOR", "PARTS", "MISC", "ENG", "OT"], weights=[45, 35, 8, 8, 4])[0]
                if ctype in ("ENG", "OT") and t["billable"] == "N": ctype = "LABOR"
                add_charge(t, random.choice(days), ctype, run)
    # correct reversals: a few per month
    for _ in range(4):
        orig = random.choice([c for c in charges if c["charge_date"].startswith(run) and not c["reverses_charge_id"]])
        ot = next(t for t in tasks if t["task_id"] == orig["task_id"])
        wo = next(w for w in wos if w["wo_id"] == ot["wo_id"])
        rt = new_task(wo, ot["billable"], "REVERSAL")
        rc = dict(orig, charge_id=nid("ch", "C"), task_id=rt["task_id"], amount=-orig["amount"],
                  reverses_charge_id=orig["charge_id"], charge_date=month_days(m)[-1].isoformat())
        charges.append(rc); add_line(run, rc["charge_id"], rc["amount"], expected_posted(rt, rc["charge_type"]), rt["dept"])

def plant(rule, month, ref, note):
    key.append(dict(rule=rule, close_month=month, ref_id=ref, note=note))

def fresh_task(m, billable):
    wo, days = new_wo(m); return new_task(wo, billable), days

# ---------- R1 unextracted: background every month, spike in December ----------
for m in range(1, 13):
    n = 15 if m == 12 else random.randint(3, 7)
    for _ in range(n):
        t, days = fresh_task(m, "Y")
        c = add_charge(t, random.choice(days), random.choice(["LABOR", "PARTS"]), None)
        plant("R1", f"{YEAR}-{m:02d}", c["charge_id"], "charge never picked/extracted")

D = f"{YEAR}-12"; dec = month_days(12)
# R2 late: November charges extracted in the December run
for _ in range(8):
    t, nov = fresh_task(11, "Y")
    c = add_charge(t, random.choice(nov[-6:]), "LABOR", D)
    plant("R2", D, c["charge_id"], "November charge extracted in December run")
# R3 early: January 2026 charges extracted in the December run
for _ in range(4):
    t, _ = fresh_task(12, "Y")
    c = add_charge(t, dt.date(2026, 1, random.randint(2, 6)), "PARTS", D)
    plant("R3", D, c["charge_id"], "January 2026 charge extracted in December run")
# R4 labor rate: wrong class rate used
for _ in range(6):
    t, _ = fresh_task(12, "Y")
    c = add_charge(t, random.choice(dec), "LABOR", None)
    wrong = random.choice([r for k, r in RATE.items() if k != c["class_code"]])
    c["amount"] = r2(c["hours"] * wrong)
    add_line(D, c["charge_id"], c["amount"], "Y", t["dept"])
    plant("R4", D, c["charge_id"], "billed at another classification's rate")
# R5 parts price
for _ in range(4):
    t, _ = fresh_task(12, "Y")
    c = add_charge(t, random.choice(dec), "PARTS", None)
    c["amount"] = r2(c["amount"] * random.choice([0.9, 1.15]))
    add_line(D, c["charge_id"], c["amount"], "Y", t["dept"])
    plant("R5", D, c["charge_id"], "parts amount differs from weighted-average price")
# R6 billable flag: 3 labor posted billable on non-billable task, 2 the reverse, 10 engineering on non-billable tasks
for _ in range(3):
    t, _ = fresh_task(12, "N"); c = add_charge(t, random.choice(dec), "LABOR", D, posted_billable="Y")
    plant("R6", D, c["charge_id"], "labor on non-billable task posted as billable")
for _ in range(2):
    t, _ = fresh_task(12, "Y"); c = add_charge(t, random.choice(dec), "LABOR", D, posted_billable="N")
    plant("R6", D, c["charge_id"], "labor on billable task posted as non-billable")
for _ in range(10):
    t, _ = fresh_task(12, "N"); c = add_charge(t, random.choice(dec), "ENG", D)
    plant("R6", D, c["charge_id"], "engineering charge on non-billable task")
# R7 overtime: 2 unapproved, 1 on non-billable task, 1 wrong multiplier
for _ in range(2):
    t, _ = fresh_task(12, "Y"); c = add_charge(t, random.choice(dec), "OT", D); c["ot_approved"] = "N"
    plant("R7", D, c["charge_id"], "overtime extracted without supervisor approval")
t, _ = fresh_task(12, "N"); c = add_charge(t, random.choice(dec), "OT", D)
plant("R7", D, c["charge_id"], "overtime on non-billable task")
t, _ = fresh_task(12, "Y"); c = add_charge(t, random.choice(dec), "OT", None)
c["amount"] = r2(c["hours"] * RATE[c["class_code"]]); add_line(D, c["charge_id"], c["amount"], "Y", t["dept"])
plant("R7", D, c["charge_id"], "overtime billed at 1.0x instead of 1.5x")
# R8 double extraction
for c in random.sample([c for c in charges if c["charge_date"].startswith(D) and c["charge_type"] == "PARTS"
                        and not any(k["ref_id"] == c["charge_id"] for k in key)], 3):
    ln = next(l for l in lines if l["charge_id"] == c["charge_id"])
    add_line(D, c["charge_id"], c["amount"], ln["posted_billable"], ln["dept"])
    plant("R8", D, c["charge_id"], "charge extracted twice")
# R9 bad reversals: 2 wrong amount, 1 pointing to a charge that does not exist
for i in range(3):
    orig = random.choice([c for c in charges if c["charge_date"].startswith(D) and c["charge_type"] == "LABOR"
                          and not c["reverses_charge_id"] and not any(k["ref_id"] == c["charge_id"] for k in key)])
    ot = next(t for t in tasks if t["task_id"] == orig["task_id"])
    rt = new_task(next(w for w in wos if w["wo_id"] == ot["wo_id"]), ot["billable"], "REVERSAL")
    amt = -r2(orig["amount"] * 0.5) if i < 2 else -orig["amount"]
    ref = orig["charge_id"] if i < 2 else "C999999"
    rc = dict(orig, charge_id=nid("ch", "C"), task_id=rt["task_id"], amount=amt, reverses_charge_id=ref,
              charge_date=dec[-1].isoformat())
    charges.append(rc); add_line(D, rc["charge_id"], amt, expected_posted(rt, rc["charge_type"]), rt["dept"])
    plant("R9", D, rc["charge_id"], "reversal amount does not match original" if i < 2 else "reversal of a charge that does not exist")
# R10 orphan billing lines
for i in range(2):
    add_line(D, f"C9{i:05d}", 230.00 + i * 75, "Y", random.choice(DEPTS))
    plant("R10", D, f"C9{i:05d}", "extracted line with no matching charge")

# ---------- ledger postings (posted = extracted lines), one planted difference ----------
ledger = {}
for l in lines:
    k = (l["run_month"], l["dept"], l["posted_billable"])
    ledger[k] = ledger.get(k, 0.0) + l["amount"]
led_rows = [dict(post_month=k[0], dept=k[1], billable=k[2], amount=r2(v)) for k, v in sorted(ledger.items())]
bad = next(r for r in led_rows if r["post_month"] == f"{YEAR}-10" and r["dept"] == "Transit" and r["billable"] == "Y")
bad["amount"] = r2(bad["amount"] - 1250.00)
plant("R11", f"{YEAR}-10", "Transit/billable", "posted total $1,250.00 lower than extracted charges")

def write(name, rows, cols):
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)

write("work_orders.csv", wos, ["wo_id", "dept", "open_date", "close_date", "status"])
write("tasks.csv", tasks, ["task_id", "wo_id", "task_type", "billable"])
write("charges.csv", charges, ["charge_id", "task_id", "charge_date", "charge_type", "employee_id", "class_code",
                               "hours", "part_id", "qty", "amount", "ot_approved", "reverses_charge_id"])
write("billing_lines.csv", lines, ["line_id", "run_month", "charge_id", "amount", "posted_billable", "dept"])
write("ledger_postings.csv", led_rows, ["post_month", "dept", "billable", "amount"])
write("labor_rates.csv", [dict(class_code=c, description=d, hourly_rate=r) for c, d, r in CLASSES],
      ["class_code", "description", "hourly_rate"])
write("employees.csv", [dict(employee_id=e, class_code=c) for e, c in EMPS], ["employee_id", "class_code"])
write("parts_prices.csv", [dict(part_id=p, description=d, wavg_marked_up_price=pr) for p, d, pr in PARTS],
      ["part_id", "description", "wavg_marked_up_price"])
write("answer_key.csv", key, ["rule", "close_month", "ref_id", "note"])
print(f"{len(wos)} work orders, {len(tasks)} tasks, {len(charges)} charges, {len(lines)} billing lines, {len(key)} planted errors")
