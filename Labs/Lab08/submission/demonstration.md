# Lab 08 · Katowice southwest

[Run Lab08 in GitHub Actions](../cloud/README.md) · [Open workflow](https://github.com/mzawadzki35/Automated_Workflows/actions/workflows/lab08.yml)

**Sentinel-1B · 8–20 December 2019 · ascending track 175 · IW2 · VV**

The corrected SNAP demonstration provides 226 relative line-of-sight (LOS) values along a 300-point transect. The 74 gaps must remain unobserved. The profile covers 75.33% of the sample locations. The QC criterion of 15% uses all pixels in the analysis area as its denominator, so the profile alone cannot establish the QC outcome.

![Wrapped phase in radians, coherence and relative LOS in mm](maps.webp)

![North to south LOS profile in mm against distance in km](transect.webp)

*Instructor demonstration, 8–20 December 2019. The gold line marks the transect and green dots mark valid samples.*

## Reading the maps and profile

The gold transect runs south along 18.532° E from 50.049° N to 50.012° N. The first 0.8 km stays close to the reference, with a small positive excursion. A dark band in the coherence map coincides with the long gap around 0.9–1.5 km. The wrapped phase looks noisy there. A gap may reflect weak coherence, missing unwrapped LOS or a different connected component. The exact reason for each point requires the original transect.csv.

Around 1.8 km, the line reaches approximately −35 mm and then gradually returns to around −7 mm by 3.0 km. Farther south, a tight fringe pattern and a red patch coincide with a short segment reaching approximately −87 mm near 3.7 km. Its proximity to a gap warrants checking the component labels and another date pair before interpreting the magnitude. Negative LOS indicates relative motion away from the sensor under the course convention. A single viewing direction does not establish vertical subsidence.

## Why the first profile was blank

The original reference selected a connected component that did not cover the transect. Across a decorrelated boundary the unwrapping cannot reliably fix the relative number of phase cycles. The updated analysis selects the most frequent eligible component inside a local reference box and subtracts its median LOS. A different area, reference, transect and coherence cutoff were used together. The improvement cannot be attributed to the cutoff alone.

| Setting | Original | Southwest |
|---|---|---|
| Minimum coherence | 0.35 | 0.05 |
| Minimum usable AOI fraction | 0.15 | 0.15 |
| Reference box, west/south/east/north | 18.450, 50.113, 18.485, 50.140 | 18.526, 50.046, 18.536, 50.055 |
| Profile | Long oblique line | Local north–south line |

## SQLite evidence

[SQLite database](profile.sqlite) · [Query](profile.sql) · [Output](profile.csv) · [Rebuild](profile.py)

The standalone table records the two supplied configurations and the count printed on the instructor’s plot. Unknown original counts are NULL. This documents the QC settings independently of the course catalogue. No run ID, processing status or separate 0.55 result was supplied.

## Reassessment of existing outputs

The instructor’s Southwest update is included in Lab08. Run `python submission/profile.py` to recreate the table. On a machine with the existing December workspace, run `python submission/katowice.py --reassess`. If January is current, add `--manifest work/katowice/<saved-December-manifest>.json` using the actual saved name. This runs assess and report at 0.05 and 0.55 for the same geometry and exports evidence from the original catalogue. No new interferogram is needed.

At 0.55 fewer samples should survive if the dominant component stays fixed. The processing attempt should remain the same. A change to the coherence window would change the product itself. For the second pair, the 20 December split and orbit step is eligible for reuse. Confirm the actual state in stages.csv before claiming reuse.

For a new run, the first join in overview.xml is Align (Back-Geocoding). With the original SLC archives, SNAP GPT and SNAPHU installed, use `python submission/katowice.py --run --january` from Lab08. The analysis above uses the instructor's demonstration and does not claim a new SAR run.
