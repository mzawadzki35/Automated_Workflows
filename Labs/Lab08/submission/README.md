# Lab 08 · Katowice southwest

**Mikołaj Zawadzki · Sentinel-1B · ascending track 175 · IW2 · VV · bursts 6–7**

[Processing run](https://github.com/mzawadzki35/Automated_Workflows/actions/runs/52140346087) · [SQLite catalogue](results/catalogue.sqlite) · [SQL queries](../lab-insar/queries.sql) · [QC output](results/evidence/qc.csv) · [Stage history](results/evidence/stages.csv)

Both pairs completed in SNAP on GitHub Actions. I assessed the 8–20 December 2019 interferogram twice using the same southwest area, reference box and north–south transect. The threshold change removed 37,803 usable pixels and 86 profile samples. Both assessments passed the 15% minimum coverage rule.

| Minimum coherence | Assessment ID | Usable pixels / 170,910 | AOI coverage | Valid profile samples | Decision |
|---|---:|---:|---:|---:|---|
| 0.05 | 1 | 103,522 | 60.57% | 225 / 300 | Accepted |
| 0.55 | 2 | 65,719 | 38.45% | 139 / 300 | Accepted |

## December maps and profile

**8–20 December 2019 · coherence ≥ 0.05.** The gold line runs south at 18.532° E from 50.049° N to 50.012° N. Green marks show usable samples. Phase is in radians, coherence is dimensionless and relative line-of-sight displacement is in millimetres.

![SNAP maps at 0.05](results/report_southwest/maps.webp)

![LOS profile at 0.05](results/report_southwest/transect.png)

**Same pair and geometry · coherence ≥ 0.55**

![SNAP maps at 0.55](results/report_southwest_qc055/maps.webp)

![LOS profile at 0.55](results/report_southwest_qc055/transect.png)

[Profile data at 0.05](results/report_southwest/transect.csv) · [Profile data at 0.55](results/report_southwest_qc055/transect.csv)

At both thresholds 63 samples have no unwrapped LOS and 12 belong to another component. The gap from 0.88 to 1.50 km has no unwrapped LOS. Raising the threshold removes another 86 samples for low coherence, including the stretch from 0.70 to 0.87 km. A gap does not imply zero displacement.

Near the southern end the minimum is −86.85 mm at 3.675 km for 0.05 and −86.50 mm at 3.689 km for 0.55. Negative LOS indicates relative motion away from the sensor. The strongest negative signal persists under stricter screening, but a single viewing direction cannot establish vertical subsidence. I would compare another pair and inspect the component boundaries before interpreting it as ground motion.

## Processing evidence

Query 1 returns the same processing attempt for both assessments, `attempt-80591254434d48389e2bd5b55a6d0ebe`. The reference component stayed at 7. The reference median changed from −1.468 to −1.479 mm as the reference sample count fell from 5,263 to 3,030. Changing the coherence estimation window would require new processing.

Query 2 shows that the 20 December 2019–1 January 2020 pair, `attempt-6bf0866197594bef906cd656ed95b423`, reused the 20 December split and orbit correction (0.202 s). It processed 1 January separately and repeated interferogram formation, filtering, unwrapping and terrain correction.

The [December manifest](results/snap-27e7c9f505a7.json) and [January manifest](results/snap-269fa9032767.json) preserve run metadata. Absolute paths in the database and manifests refer to the temporary runner. Raw scenes and GeoTIFFs are excluded. The exported HTML reports use lossless WebP maps and local links.

[Run in GitHub Actions](../cloud/README.md) · [Instructor demonstration and earlier comparison](demonstration.md)

The demonstration has 226 valid samples at 0.05. The table above uses the 225 valid samples from this run. The separate profile.sqlite file records only the demonstration.
