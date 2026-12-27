# Lab 08 in GitHub Actions

[Open Lab08 Katowice InSAR](https://github.com/mzawadzki35/Automated_Workflows/actions/workflows/lab08.yml) and select **Run workflow** on the **main** branch. A remote Linux runner handles the processing. You can run the exercise without installing SNAP, SNAPHU, WSL or Docker on your laptop.

| Mode | What it does |
|---|---|
| `probe` | Checks the tools and tests anonymous access without downloading full scenes. |
| `december` | Processes the 8–20 December 2019 pair in SNAP, assesses the southwest area at coherence thresholds of 0.05 and 0.55, generates reports and exports SQL query results. |
| `both` | Also processes the 20 December 2019–1 January 2020 pair in the same workspace. The stage history shows whether the second pair reused the 20 December scene. |

## One-time setup for `december` and `both`

1. Create and activate a free [NASA Earthdata account](https://urs.earthdata.nasa.gov/users/new). Sign in to [ASF Vertex](https://search.asf.alaska.edu/) and approve ASF access if prompted.
2. Select **Generate Token** in [Earthdata Login](https://urs.earthdata.nasa.gov/). See [NASA’s instructions](https://urs.earthdata.nasa.gov/documentation/for_users/user_token).
3. [Create a GitHub Actions secret](https://github.com/mzawadzki35/Automated_Workflows/settings/secrets/actions/new) named `EARTHDATA_TOKEN`. Paste only the token into the value field. Keep it out of source code, task descriptions and chat messages. After processing, you can delete the secret and revoke the token.
4. Choose **both** to test data reuse. Each workflow run starts on a fresh runner. Only the download step receives the secret.

## Inspect the results

After processing, download **Lab08-Katowice** from **Artifacts**. This public repository’s artifact contains the exercise results and processing metadata. It excludes the raw SLC archives. Some report links point to rasters on the temporary runner. Use the included figures, CSV files and SQLite database for offline review.

- In `evidence/qc.csv`, compare the coherence thresholds, usable pixel counts and QC decisions. Both assessments should have the same `attempt_id`.
- Compare the plots and `transect.csv` files in `report_southwest` and `report_southwest_qc055`. The fraction of valid transect samples and the fraction of usable pixels across the study area measure different things.
- In `evidence/stages.csv`, find the second pair’s `split_orbit` entry for 20 December. A state of `reused` confirms reuse.
- Open `catalogue.sqlite` and run the first two queries in [queries.sql](../lab-insar/queries.sql).

A successful `probe` confirms the tool checks only. Producing an interferogram requires access to the scenes, orbit files and a digital elevation model. If the run fails, check the first failed step. An incomplete run may still produce a partial artifact.
