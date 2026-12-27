-- Decision: Is sampling dense enough to describe change across the quarter?
-- Rule: Require three distinct accepted dates in each month.
-- Action: Flag sparse months and avoid interpolating through them.
-- Q1. Sampling and sensitivity to raising coverage from 70% to 90%.
WITH RECURSIVE months(m) AS (
 SELECT :start UNION ALL SELECT date(m,'+1 month') FROM months WHERE date(m,'+1 month') < :stop
), counts AS (
 SELECT m, count(DISTINCT day) AS expected_dates,
        count(DISTINCT CASE WHEN state='accepted' THEN day END) AS usable,
        count(DISTINCT CASE WHEN state='accepted' AND coverage>=0.90 THEN day END) AS stricter
 FROM months LEFT JOIN observations ON day>=m AND day<date(m,'+1 month') AND day>=:start AND day<:stop
 GROUP BY m
)
SELECT substr(m,1,7) AS month, expected_dates, usable, stricter,
       CASE WHEN usable<3 THEN 'sparse' ELSE 'sufficient' END AS sampling
FROM counts ORDER BY m;
