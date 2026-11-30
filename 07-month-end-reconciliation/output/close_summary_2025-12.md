# Month-end close summary – December 2025

_Made-up demonstration data. No County data is used._

- Charges extracted in the December run: billable $741,238.01, non-billable $92,989.79.
- Control totals (R11): extracted and posted amounts match for every department.
- Exceptions found: **64** across 10 rules.
- Unbilled revenue at risk (R1, never extracted): **$6,035.01** on 15 charges.

| Rule | Check | Exceptions | Amount |
| --- | --- | ---: | ---: |
| R1 | Unextracted charge | 15 | $6,035.01 |
| R2 | Cutoff: late | 8 | $1,051.61 |
| R3 | Cutoff: early | 4 | $2,399.20 |
| R4 | Labor rate | 6 | $1,142.60 |
| R5 | Parts price | 4 | $998.73 |
| R6 | Billable flag | 15 | $3,702.95 |
| R7 | Overtime | 4 | $609.13 |
| R8 | Double extraction | 3 | $1,155.25 |
| R9 | Reversal mismatch | 3 | -$549.45 |
| R10 | Orphan billing line | 2 | $535.00 |

## What needs attention
- **Engineering on non-billable tasks:** 10 charges ($3,337.20). Engineering must be charged to a billable task; move these to billable tasks or confirm they are free.
- **Unextracted charges:** 15 December charges were never picked up; they should be extracted before the books close.
- **Cutoff:** charges from November and from January were picked up in the December run; review whether they belong to this month.

## Trend: unextracted charges by month (R1)

| Month | Charges | Amount |
| --- | ---: | ---: |
| 2025-01 | 6 | $1,003.90 |
| 2025-02 | 4 | $613.98 |
| 2025-03 | 3 | $1,731.90 |
| 2025-04 | 6 | $1,439.70 |
| 2025-05 | 7 | $2,984.70 |
| 2025-06 | 6 | $1,070.40 |
| 2025-07 | 5 | $3,452.28 |
| 2025-08 | 3 | $1,386.15 |
| 2025-09 | 6 | $1,314.95 |
| 2025-10 | 7 | $2,224.48 |
| 2025-11 | 7 | $2,284.55 |
| 2025-12 | 15 | $6,035.01 |

December's unextracted amount is 3.4 times the January–November average ($1,773.36).

## Other months

- 2025-10 R11 (Control totals): Transit/billable, extracted 103198.88, posted 101948.88.
