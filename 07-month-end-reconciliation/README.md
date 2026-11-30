# 07 – AI-Assisted Month-End Unbilled Revenue & Cutoff Reconciliation

A proof of concept that finds unbilled, mis-timed and mis-priced work-order charges at month-end, then
uses an AI assistant to explain the results, draft the reconciliation note and show trends.
Built on **made-up data**; no County or client data is used.

## The business problem

Work-order systems charge labor, overtime, parts, engineering and handling costs to tasks. At month-end
every charge must be picked up once and posted to the financial system as billable or non-billable.
Missed, mis-timed, mis-priced or mis-flagged charges cause unbilled revenue, wrong department charges and
months that don't balance.

## Approach

1. **Fixed reconciliation rules** find every exception, so each flagged dollar can be traced and checked.
2. **An AI assistant** explains the results in plain English, answers questions and drafts the summary.
   It works only from the rule results and cannot invent or remove exceptions.
3. **Every result is verified** against a known answer key.

## The 11 checks

| # | Check |
| --- | --- |
| R1 | Unextracted charges (unbilled revenue) |
| R2 | Cutoff: charges from an earlier month picked up late |
| R3 | Cutoff: charges from a later month picked up early |
| R4 | Labor rate |
| R5 | Parts price |
| R6 | Billable flag, including engineering on non-billable tasks |
| R7 | Overtime approval and rate |
| R8 | Double extraction |
| R9 | Reversals that don't net to zero |
| R10 | Billing lines with no matching charge |
| R11 | Control totals: extracted vs. posted |

## Results

- 12 months of sample data with **125 planted errors**: the rules found **all 125, with no false alarms**
  ([validation report](results/validation_report.md)).
- **December 2025 close:** 64 exceptions; $6,035.01 never extracted, 3.4 times the January–November
  average; 10 engineering charges on non-billable tasks ([close summary](results/close_summary_2025-12.md),
  [exception list](results/exceptions_2025-12.csv)).
- **AI explanations:** questions like "Why is November unbilled revenue higher than October?", a drafted
  note to the billing supervisor, and a forecast for next month
  ([sample AI session](results/sample_ai_session.md)).

## Data security and privacy

Designed so that no billing data has to leave the organization:

- **Rules run in place.** The checks are plain SQL, run on the organization's own database or reporting
  server with read-only access. The reconciliation itself needs no outside service.
- **AI is optional.** The rules alone find every exception; the AI layer only explains them and can be
  turned off.
- **Approved AI only.** If used, the AI is an enterprise service the organization already licenses and
  has security-reviewed, never a public website.
- **Minimum data.** The AI sees only the exception list, not the full billing data. Employee IDs can be
  replaced with codes; no names or personal details are needed.
- **Read-only and traceable.** The tool never changes billing data. People make corrections, and every
  flagged item points back to its source record.
- **Client policies apply:** IT security review, data-handling rules and records-retention requirements.

## My role

I defined the business rules from experience designing work-order billing and month-end posting, reviewed
the sample data, and verified every result against the answer key. AI drafted the code; the matching is
done by fixed rules so every flagged dollar is traceable.

The full implementation (rules, data generator and runner) is kept in a private repository and is
available on request.
