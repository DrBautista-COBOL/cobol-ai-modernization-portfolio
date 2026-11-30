# Sample AI session – December 2025 close

_Illustrative example on made-up data. The reconciliation rules found the exceptions; the AI assistant was
given only the exception files and the close summary, and asked to cite the charges behind every statement.
Each answer below was checked line by line against the exception files._

---

**Q: Why is November unbilled revenue higher than October?**

**AI:** It is only slightly higher. Both months had **7 unextracted charges**: October $2,224.48 and
November $2,284.55, a difference of **$60.07 (2.7%)**. The mix changed more than the total:

| | October | November |
| --- | --- | --- |
| Parts | 5 charges, $1,920.60 | 4 charges, $1,555.80 |
| Labor | 2 charges, $303.88 | 3 charges, $728.75 |

Labor left unextracted more than doubled ($303.88 → $728.75), mostly Parks labor (charge C037714,
$374.00). Parts went down. This is normal month-to-month variation, not a new problem: both months sit
inside the January–November range of $613.98 to $3,452.28.

---

**Q: Why is December so much higher?**

**AI:** December has **15 unextracted charges totaling $6,035.01**, about **3.4 times** the
January–November average of $1,773.36 and well above the highest earlier month (July, $3,452.28).

- **Parts drive it:** 10 parts charges account for $5,559.25 (92%).
- **One charge stands out:** C037721, Water & Sewer, $2,061.50, a third of the month by itself.
- **By department:** Water & Sewer $2,212.76 (4 charges), Fire Rescue $1,198.40 (3), Police $1,130.10 (3),
  Transit $587.85 (2), Libraries $529.10 (2), Parks $376.80 (1).

All 15 are dated December and were never picked up by the month-end run. Extracting them before close
would add $6,035.01 to December billing.

---

**Q: Which engineering charges were entered on non-billable tasks?**

**AI:** **10 charges, $3,337.20**, flagged by R6:

| Department | Charges | Amount |
| --- | ---: | ---: |
| Parks | 4 | $1,606.80 |
| Libraries | 3 | $947.60 |
| Police | 2 | $700.40 |
| Water & Sewer | 1 | $82.40 |

Engineering must be charged to a billable task. Each one should be moved to a billable task, or the
department should confirm the work was meant to be free.

---

**Q: Draft a short reconciliation note to the billing supervisor.**

**AI:**

> December 2025 close – reconciliation results
>
> Control totals balance: extracted and posted amounts match for every department. The rules found
> 64 exceptions to resolve before close:
>
> 1. **Unextracted charges:** 15 December charges ($6,035.01) were never picked up. Please extract
>    them in a supplemental run. The largest is C037721 (Water & Sewer, $2,061.50).
> 2. **Engineering on non-billable tasks:** 10 charges ($3,337.20), mostly Parks and Libraries.
>    Please move them to billable tasks or confirm they are free.
> 3. **Cutoff:** 8 November charges ($1,051.61) and 4 January 2026 charges ($2,399.20) were picked up
>    in the December run. Please confirm which month they belong to.
> 4. **Pricing:** 6 labor-rate, 4 parts-price and 4 overtime exceptions need correction.
> 5. **Other:** 3 double extractions, 3 reversals that do not net to zero, and 2 billing lines with
>    no matching charge.
>
> Full list: exceptions_2025-12.csv.

---

**Q: What should we expect for January 2026?**

**AI:** From January–November 2025, a normal month has **3 to 7 unextracted charges, averaging
$1,773.36** (range $613.98–$3,452.28). Expect January 2026 to fall in that range once December's
backlog is cleared. Anything above about **$3,500** would be unusual and worth investigating.

December 2025 was far above every earlier month. With only one year of history, I can't yet say
whether December spikes every year; with two or more years, the tool can compare each December with past
Decembers and warn ahead of time.

---

### What was checked

Every charge ID, count and total above was compared with `exceptions_2025-12.csv`, the October and
November exception files and the close summary. The AI was not allowed to add, remove or reclassify
exceptions; it only explained what the rules found.
