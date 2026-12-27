-- Evidence transcribed from the instructor's figure and configuration files.
-- No processing attempt or catalogue assessment is inferred.
SELECT name,
       json_extract(policy,'$.minimum_coherence') AS coherence_min,
       json_extract(policy,'$.minimum_valid_fraction') AS area_min,
       json_extract(policy,'$.transect') AS endpoints,
       valid_samples, total_samples,
       total_samples - valid_samples AS excluded,
       round(100.0 * valid_samples / NULLIF(total_samples, 0), 2) AS profile_pct
FROM demonstrations ORDER BY rowid;
