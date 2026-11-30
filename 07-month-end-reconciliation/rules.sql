-- Month-end unbilled revenue & cutoff reconciliation rules (SQLite).
-- :m = month being closed, 'YYYY-MM'. Each query returns:
--   rule, ref_id, wo_id, dept, amount, detail
-- Engineering, labor, overtime and misc follow the TASK's billable flag; parts are always billable.

-- name: R1  Unextracted charge (dated in the month, never picked/extracted)
SELECT 'R1', c.charge_id, t.wo_id, w.dept, c.amount,
       c.charge_type || ' dated ' || c.charge_date || ' never extracted'
FROM charges c JOIN tasks t USING (task_id) JOIN work_orders w USING (wo_id)
WHERE substr(c.charge_date,1,7) = :m
  AND NOT EXISTS (SELECT 1 FROM billing_lines b WHERE b.charge_id = c.charge_id);

-- name: R2  Cutoff late (charge from an earlier month extracted in this run)
SELECT 'R2', c.charge_id, t.wo_id, w.dept, b.amount,
       'dated ' || c.charge_date || ', extracted in ' || b.run_month || ' run'
FROM billing_lines b JOIN charges c USING (charge_id) JOIN tasks t USING (task_id) JOIN work_orders w USING (wo_id)
WHERE b.run_month = :m AND substr(c.charge_date,1,7) < :m;

-- name: R3  Cutoff early (charge dated after month-end extracted in this run)
SELECT 'R3', c.charge_id, t.wo_id, w.dept, b.amount,
       'dated ' || c.charge_date || ', extracted in ' || b.run_month || ' run'
FROM billing_lines b JOIN charges c USING (charge_id) JOIN tasks t USING (task_id) JOIN work_orders w USING (wo_id)
WHERE b.run_month = :m AND substr(c.charge_date,1,7) > :m;

-- name: R4  Labor rate (hours x classification rate)
SELECT 'R4', c.charge_id, t.wo_id, w.dept, c.amount,
       'billed ' || printf('%.2f', c.amount) || ', expected ' || printf('%.2f', c.hours * r.hourly_rate)
       || ' (' || c.hours || ' h x ' || r.class_code || ' ' || r.hourly_rate || ')'
FROM billing_lines b JOIN charges c USING (charge_id) JOIN tasks t USING (task_id) JOIN work_orders w USING (wo_id)
JOIN employees e ON e.employee_id = c.employee_id JOIN labor_rates r ON r.class_code = e.class_code
WHERE b.run_month = :m AND c.charge_type IN ('LABOR','ENG') AND c.reverses_charge_id = ''
  AND abs(c.amount - round(c.hours * r.hourly_rate, 2)) > 0.005;

-- name: R5  Parts price (qty x marked-up weighted-average price)
SELECT 'R5', c.charge_id, t.wo_id, w.dept, c.amount,
       'billed ' || printf('%.2f', c.amount) || ', expected ' || printf('%.2f', c.qty * p.wavg_marked_up_price)
FROM billing_lines b JOIN charges c USING (charge_id) JOIN tasks t USING (task_id) JOIN work_orders w USING (wo_id)
JOIN parts_prices p ON p.part_id = c.part_id
WHERE b.run_month = :m AND c.charge_type = 'PARTS' AND c.reverses_charge_id = ''
  AND abs(c.amount - round(c.qty * p.wavg_marked_up_price, 2)) > 0.005;

-- name: R6  Billable flag
SELECT 'R6', c.charge_id, t.wo_id, w.dept, c.amount,
       CASE WHEN c.charge_type = 'ENG' AND t.billable = 'N' THEN 'engineering charge on non-billable task'
            WHEN t.billable = 'N' THEN 'labor on non-billable task posted as billable'
            ELSE 'labor on billable task posted as non-billable' END
FROM billing_lines b JOIN charges c USING (charge_id) JOIN tasks t USING (task_id) JOIN work_orders w USING (wo_id)
WHERE b.run_month = :m AND c.reverses_charge_id = ''
  AND ( (c.charge_type = 'ENG' AND t.billable = 'N')
     OR (c.charge_type = 'LABOR' AND b.posted_billable <> t.billable) );

-- name: R7  Overtime (approval, billable task, 1.5x rate)
SELECT 'R7', c.charge_id, t.wo_id, w.dept, c.amount,
       CASE WHEN c.ot_approved <> 'Y' THEN 'overtime extracted without supervisor approval'
            WHEN t.billable = 'N' THEN 'overtime on non-billable task'
            ELSE 'billed ' || printf('%.2f', c.amount) || ', expected 1.5x = '
                 || printf('%.2f', c.hours * r.hourly_rate * 1.5) END
FROM billing_lines b JOIN charges c USING (charge_id) JOIN tasks t USING (task_id) JOIN work_orders w USING (wo_id)
JOIN employees e ON e.employee_id = c.employee_id JOIN labor_rates r ON r.class_code = e.class_code
WHERE b.run_month = :m AND c.charge_type = 'OT' AND c.reverses_charge_id = ''
  AND ( c.ot_approved <> 'Y' OR t.billable = 'N'
     OR abs(c.amount - round(c.hours * r.hourly_rate * 1.5, 2)) > 0.005 );

-- name: R8  Double extraction
SELECT 'R8', b.charge_id, t.wo_id, w.dept, sum(b.amount) - min(b.amount),
       'extracted ' || count(*) || ' times'
FROM billing_lines b JOIN charges c USING (charge_id) JOIN tasks t USING (task_id) JOIN work_orders w USING (wo_id)
WHERE b.run_month = :m
GROUP BY b.charge_id HAVING count(*) > 1;

-- name: R9  Reversals that do not net to zero
SELECT 'R9', c.charge_id, t.wo_id, w.dept, c.amount,
       CASE WHEN o.charge_id IS NULL THEN 'reverses ' || c.reverses_charge_id || ', which does not exist'
            ELSE 'reversal ' || printf('%.2f', c.amount) || ' vs original ' || printf('%.2f', o.amount) END
FROM billing_lines b JOIN charges c USING (charge_id) JOIN tasks t USING (task_id) JOIN work_orders w USING (wo_id)
LEFT JOIN charges o ON o.charge_id = c.reverses_charge_id
WHERE b.run_month = :m AND c.reverses_charge_id <> ''
  AND (o.charge_id IS NULL OR abs(c.amount + o.amount) > 0.005);

-- name: R10 Orphan billing line
SELECT 'R10', b.charge_id, '', b.dept, b.amount, 'extracted line ' || b.line_id || ' has no matching charge'
FROM billing_lines b LEFT JOIN charges c USING (charge_id)
WHERE b.run_month = :m AND c.charge_id IS NULL;

-- name: R11 Control totals (extracted vs posted, by department and billable flag)
SELECT 'R11', x.dept || '/' || CASE x.billable WHEN 'Y' THEN 'billable' ELSE 'non-billable' END, '', x.dept,
       round(x.extracted - coalesce(l.amount,0), 2),
       'extracted ' || printf('%.2f', x.extracted) || ', posted ' || printf('%.2f', coalesce(l.amount,0))
FROM (SELECT dept, posted_billable AS billable, sum(amount) AS extracted
      FROM billing_lines WHERE run_month = :m GROUP BY dept, posted_billable) x
LEFT JOIN ledger_postings l ON l.post_month = :m AND l.dept = x.dept AND l.billable = x.billable
WHERE abs(x.extracted - coalesce(l.amount,0)) > 0.005;
