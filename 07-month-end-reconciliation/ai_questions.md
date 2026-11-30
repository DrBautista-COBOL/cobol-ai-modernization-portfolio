# Step 4–5: Asking an AI assistant about the results

The SQL rules find the exceptions. The AI assistant only **explains** them; it never decides what is an error.

## How to use it

1. Open an AI assistant (for example Claude) and attach `output/exceptions_2025-12.csv` and `output/close_summary_2025-12.md`.
2. Paste the instructions below, then ask your questions.
3. Check every answer against the exception file, the same way the portfolio checks AI analysis of COBOL against source code.

## Instructions to paste

> You are helping close the December 2025 month for work-order billing.
> The attached CSV lists exceptions found by fixed reconciliation rules R1–R11
> (R1 unextracted charge, R2/R3 cutoff late/early, R4 labor rate, R5 parts price,
> R6 billable flag, R7 overtime, R8 double extraction, R9 reversal mismatch,
> R10 orphan billing line, R11 control totals).
> Answer only from the attached files. For every statement, cite the charge IDs or
> work orders it is based on. If the files do not contain the answer, say so.
> Do not add, remove or reclassify exceptions.

## Example questions

- Which departments have the most unbilled (R1) dollars this month?
- List the engineering charges on non-billable tasks, by department, with totals.
- Why is December's unextracted amount higher than earlier months?
- Which exceptions would change the amount billed to departments if corrected, and by how much?
- Draft a one-paragraph note to the billing supervisor about what must be fixed before close.

## What to check in the answers

- Every charge ID cited exists in the exception file, under the rule claimed.
- Totals match the close summary.
- No new "errors" appear that the rules did not flag.
