# Las Wolski · Regular quality control

**Mikołaj Zawadzki · Lab 11 · Sentinel-2 NDMI, 2025**

[Product and map](../../Lab10/submission/PRODUCT.md) · [SQLite database](ndmi.sqlite) · [Query output](results/las_wolski.txt) · [Verification](results/checks.txt)

The annual inventory contains **201 scenes on 173 dates**. All processing attempts succeeded. QC accepted 62 scenes on 54 distinct dates. The other 139 scenes remain visible with NULL mean NDMI. Duplicate scenes cannot increase the number of observed days.

| Time frame | Decision and result |
|---|---|
| [Weekly](queries/my_weekly.sql) | At the close of 8 June the latest accepted result was three days old. Display the 5 June map and its date. |
| [Monthly](queries/my_monthly.sql) | In June, 6 of 17 scenes passed. Cloud or shadow was the largest exclusion group in the other 11. The gap from 21 May to 5 June was 15 days. |
| [Quarterly](queries/my_quarterly.sql) | April, May and June had 5, 2 and 6 usable dates. At 90% coverage June falls to 5. May remains sparse under either rule. |
| [Yearly](queries/my_yearly.sql) | Only July–September meets the trial minimum of three distinct dates in every month. January, May and December each had two. Withhold a full seasonal comparison. |

The working rules are 70% usable AOI coverage, a maximum age of ten days and at least three dates per month. They are provisional decisions for this pilot. The mask grouping describes which excluded SCL classes occupy the most pixels. It cannot establish the exact cause of every invalid pixel.

## Inspect two cases

| Date (UTC) | Usable / site | Decision | Attempt |
|---|---:|---|---|
| 4 June | 239 / 11,943 | Withhold, 2.00% coverage | `attempt-c04542c07eec477ca00940329eb6c7b3` |
| 5 June | 11,751 / 11,943 | Publish, 98.39% coverage, mean 0.3621 | `attempt-19a5259e341a42b3ab3618b6e1675c24` |

For peer review, ask which map is fit to publish and trace its attempt through the weekly output to the [assessment file](../../Lab10/submission/result/assessments.json). The missing-scene replay removes the 5 June output in memory only. At week close the last valid result becomes 21 May, 18 days old and stale. No invented measurements enter the submitted database.

## Reproduce from this directory

```bash
python run.py 2025-06-05
python verify.py
```

The runner uses the course calendar and formatting helpers. Each SQL file has one or two queries with UTC intervals including the start and excluding the stop. To rebuild with Python's standard library, run `python build.py ../../Lab10/submission/result/assessments.json`. This replaces only the personal ndmi.sqlite database. The build starts from the [expected inventory](../../Lab10/submission/inventory.txt), then uses a LEFT JOIN to retain items without verified results. The observations table carries processing and QC states separately, coverage, pixel counts and links to the original attempts. The source catalogue database for Lake Erie stays unchanged.

## Lake Erie warm-up

[Four example reports as query output](results/lake_erie.txt) · [Additional SQL](warmup.sql) · [Answers from SQLite](results/warmup.txt)

1. On 16 August 2025, four candidates out of five usable pixels represent 80% of a tiny sample. The coverage column shows just 5 of 9,235 site pixels (0.054%). Withhold the estimate.
2. Excluding 11 August moves the latest usable observation to 6 August. At 17 August close its age is 11 days. Showing the removed observation would conceal a stale result.
3. At 95% coverage the 26 August scene drops out. Its 8,175 usable pixels out of 9,235 cover 88.52% of the site. August falls from five accepted dates to four.
4. Two accepted scenes share 23 April. Count 33 distinct usable dates when measuring sampling, and 34 scenes when counting accepted products.
