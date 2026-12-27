-- Lake Erie, read only. The week ends immediately before 18 August UTC.
SELECT day, diagnostic_pixels, valid_pixels, aoi_pixels, coverage, state
FROM observations WHERE day='2025-08-16';
SELECT day, CAST(julianday('2025-08-18')-julianday(day)-1 AS INTEGER) AS age_days
FROM observations WHERE state='accepted' AND day<'2025-08-18'
AND item_id<>'S2C_T17TLG_20250811T163124_L2A' ORDER BY acquired_at DESC LIMIT 1;
SELECT day,valid_pixels,aoi_pixels,round(100*coverage,2) AS pct
FROM observations WHERE day>='2025-08-01' AND day<'2025-09-01'
AND state='accepted' AND coverage<0.95;
SELECT day,count(*) AS accepted_scenes FROM observations
WHERE day>='2025-01-01' AND day<'2026-01-01' AND state='accepted'
GROUP BY day HAVING count(*)>1;
