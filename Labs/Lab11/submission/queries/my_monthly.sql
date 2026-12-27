-- Decision: Why were maps withheld this month?
-- Rule: Investigate each missing or withheld result and gaps over 10 days.
-- Action: Check acquisition logs for missing inputs and masks for rejected scenes.
-- Q1. Scene counts by decision and dominant exclusion group.
SELECT state, loss_group, count(*) AS scenes, count(DISTINCT day) AS dates
FROM observations WHERE day >= :start AND day < :stop
GROUP BY state, loss_group ORDER BY scenes DESC, state, loss_group;

-- Q2. Long gaps ending in this month. Include the previous usable date.
WITH dates AS (SELECT DISTINCT day FROM observations WHERE day < :stop AND state='accepted'),
gaps AS (SELECT day, lag(day) OVER (ORDER BY day) AS previous_day FROM dates)
SELECT previous_day, day, CAST(julianday(day)-julianday(previous_day) AS INTEGER) AS gap_days
FROM gaps WHERE day >= :start AND day < :stop AND julianday(day)-julianday(previous_day) > :fresh
ORDER BY day;
