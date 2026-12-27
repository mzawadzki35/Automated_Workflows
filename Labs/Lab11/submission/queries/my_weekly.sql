-- Decision: Can the ranger use the latest map at Sunday close?
-- Rule: Accepted coverage must be at least 70%. Flag a map older than 10 days.
-- Action: Keep its date visible and flag stale data or show no result.
-- Q1. Which scenes were usable this week?
SELECT acquired_at, state, valid_pixels, aoi_pixels, round(100*coverage,2) AS pct,
       round(mean_ndmi,4) AS ndmi, attempt_id
FROM observations WHERE day >= :start AND day < :stop ORDER BY acquired_at, item_id;

-- Q2. Latest accepted observation, including earlier weeks.
WITH latest AS (
  SELECT day,mean_ndmi,attempt_id,CAST(julianday(:stop)-julianday(day)-1 AS INTEGER) AS age_days
  FROM observations WHERE day < :stop AND state='accepted'
  ORDER BY acquired_at DESC, item_id LIMIT 1
)
SELECT day, age_days, round(mean_ndmi,4) AS ndmi, attempt_id,
       CASE WHEN day IS NULL THEN 'no result' WHEN age_days > :fresh THEN 'stale' ELSE 'current' END AS status
FROM (SELECT 1) LEFT JOIN latest ON 1;
