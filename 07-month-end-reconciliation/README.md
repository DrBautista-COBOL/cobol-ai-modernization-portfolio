# 07 – AI-Assisted Month-End Unbilled Revenue & Cutoff Reconciliation

A proof of concept that finds unbilled, mis-timed and mis-priced work-order charges at month-end,
then uses an AI assistant to explain the results in plain English. Built on **made-up data**; no County
or client data is used.

## The business problem

Work-order systems charge labor, overtime, parts, engineering and handling to tasks. At month-end every
charge must be picked up (extracted) once and posted to the financial system as billable or non-billable.
Charges that are missed, picked up in the wrong month, priced wrongly or flagged wrongly cause unbilled
revenue, wrong department charges, and months that do not balance.

## Business rules modeled

- Billing is **per charge**, at month-end, whether the work order is open or closed.
- The **billable flag is on each task**; one work order can mix billable and non-billable tasks.
- Labor = hours × the rate of the employee's **classification code**; overtime = **1.5 ×**, must be
  **supervisor-approved** and on a **billable** task.
- Parts are always billable at the **marked-up weighted-average price**.
- **Engineering must be on a billable task** (a frequent real-world error).
- Corrections are **reversal tasks** that must net the original charge to zero.

## The 11 checks (`rules.sql`)

| # | Check | Flags |
| --- | --- | --- |
| R1 | Unextracted charge | Charge dated in the month, never extracted |
| R2 | Cutoff: late | Earlier month's charge extracted in this run |
| R3 | Cutoff: early | Next month's charge extracted in this run |
| R4 | Labor rate | Amount ≠ hours × classification rate |
| R5 | Parts price | Amount ≠ qty × weighted-average price |
| R6 | Billable flag | Engineering on non-billable task; labor posted with the wrong flag |
| R7 | Overtime | Unapproved, on non-billable task, or not 1.5× |
| R8 | Double extraction | Same charge extracted twice |
| R9 | Reversal mismatch | Reversal does not net to zero, or reverses a missing charge |
| R10 | Orphan billing line | Extracted line with no matching charge |
| R11 | Control totals | Extracted ≠ posted, by department and billable flag |

## Results

The generator plants **125 known errors** across 12 months. The rules found **all 125, with no false
alarms** (`output/validation_report.md`). The December close summary
(`output/close_summary_2025-12.md`) shows 64 exceptions, $6,035 of unbilled charges (3.4 × the
Jan–Nov average), and 10 engineering charges on non-billable tasks.

## My role

I defined the business rules from experience designing work-order billing, reviewed the generated data,
and verified every result against the answer key. AI wrote the first draft of the code; the matching is done
by fixed SQL rules so every flagged dollar is traceable. The AI assistant is used only to explain results
(`ai_questions.md`).

## Run it

```
python3 generate_data.py      # writes data/ (seeded, reproducible) and data/answer_key.csv
python3 run_reconciliation.py # writes output/ exceptions, validation report, December summary
```

Requires only Python 3 (standard library, SQLite).

## Files

| Path | Contents |
| --- | --- |
| `generate_data.py` | Builds made-up work orders, tasks, charges, billing lines and postings with planted errors |
| `rules.sql` | The 11 reconciliation rules |
| `run_reconciliation.py` | Runs the rules for each month and checks results against the answer key |
| `ai_questions.md` | How to ask an AI assistant about the results, and how to check its answers |
| `data/` | Generated input files and `answer_key.csv` |
| `output/` | Exceptions per month, `validation_report.md`, `close_summary_2025-12.md` |
