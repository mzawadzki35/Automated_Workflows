-- Decision: Which calendar quarters can support a seasonal comparison?
-- Rule: All three months must each have at least three accepted dates.
-- Action: Withhold comparisons for incomplete quarters and identify sparse months.
-- Q1. Coverage of the annual sampling calendar, including months without data.
WITH RECURSIVE months(m,n) AS (
 SELECT :start,0 UNION ALL SELECT date(m,'+1 month'),n+1 FROM months WHERE date(m,'+1 month')<:stop
), counts AS (
 SELECT n/3+1 AS quarter, m, count(DISTINCT day) AS expected,
        count(DISTINCT CASE WHEN state='accepted' THEN day END) AS usable
 FROM months LEFT JOIN observations ON day>=m AND day<date(m,'+1 month') AND day>=:start AND day<:stop
 GROUP BY m,n ORDER BY m
)
SELECT quarter,sum(expected) AS expected_dates,sum(usable) AS usable_dates,
       group_concat(CASE WHEN usable<3 THEN substr(m,1,7) END) AS sparse_months,
       CASE WHEN min(usable)<3 THEN 'withhold' ELSE 'eligible' END AS comparison
FROM counts GROUP BY quarter ORDER BY quarter;

-- Q2. Count dates separately from overlapping scenes.
SELECT count(*) AS expected_scenes, count(DISTINCT day) AS expected_dates,
       count(CASE WHEN state='accepted' THEN 1 END) AS accepted_scenes,
       count(DISTINCT CASE WHEN state='accepted' THEN day END) AS usable_dates
FROM observations WHERE day>=:start AND day<:stop;
