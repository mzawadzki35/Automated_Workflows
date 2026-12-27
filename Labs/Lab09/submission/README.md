# Lab 09 · Kraków, 15 June 2025

**Native and Docker comparison passed.** The [GitHub Actions run](https://github.com/mzawadzki35/Automated_Workflows/actions/runs/52137381605) processed S2C_T34UDA_20250615T095047_L2A independently in both environments. Each used EO Processing 1.4.0, Python 3.12.16, NumPy 2.5.5, Rasterio 1.5.2 and GDAL 3.12.2 on Linux x86-64. The maximum absolute MNDWI difference was zero. Both masks and NoData locations matched exactly on the 114 × 110 grid in EPSG:32634.

| MNDWI cutoff | Usable pixels / AOI | Candidate water pixels | Area | QC |
|---|---:|---:|---:|---|
| > 0.00 | 11,830 / 11,926 | 586 | 23.44 ha | Accepted |
| > 0.15 | 11,830 / 11,926 | 463 | 18.52 ha | Accepted |

The stricter cutoff removed 123 pixels, or 4.92 ha (21.0% of the original candidate area). The two index rasters and validity masks matched pixel for pixel. The lost pixels had MNDWI between 0.00085 and 0.14761. Their classification changed because the threshold is applied after masking and index calculation. Both results describe the same acquisition, so the difference cannot establish a change in river extent over time.

## Relocation evidence

The script copied the project to “Krakow moved” and renamed the original before checking it. The container manifest resolves the project root one level above container/batch.json, where container.sqlite resides. The copied report links, database integrity and producing attempt ID passed verification before the report was regenerated.

| Run | Attempt |
|---|---|
| Native 0.00 | attempt-cbb6dbda633e4cc982c025bde89038b5 |
| Container verified after relocation | attempt-7d23cb9260194fdeadf49b142664ddae |
| Native 0.15 after relocation | attempt-640c1ae94fcd4236b4b1bbfa5a9a1a39 |

[Comparison](docker/comparison.json) · [Moved status](docker/status.json) · [Threshold results](docker/threshold_results.json) · [Integrity](docker/integrity.json)

Run `bash submission/reproduce.sh --docker` from Lab09 with the course package and image installed. The docker directory contains the outputs from the linked run. The separate JSON files in the submission root document an earlier native-only verification.

## Las Wolski NDMI handoff

For the 5 June 2025 result, transfer the following together.

- Lab06 source at commit 3a49c2b7a2f17c527f1190bdfe4229bbd15154cd, including eo_processing 1.0.0, environment.yml, requirements.txt, extensions/my_product.py 1.0.1, config/personal_acquisition.json and config/personal_batch_v3.json.
- work/personal/catalogue.sqlite, batch_v3.json, report/report_v3_check.json, logs and outputs/attempt-6f61505784044c0193297fd3a2d10608/ with index.tif, valid_mask.tif and receipt.json. Close the database before copying. Keep the original directory layout.
- For a rerun, include the registered bundle with its manifest, metadata, calibration, nir08, swir16 and SCL subsets for S2C_T34UDA_20250605T095638_L2A. Include the environment export and [science plan](../../Lab06/submission/science_plan.md).

The Lab06 work directory is absent from the repository. Obtain it from the original run before testing the transfer. Have a partner open the copied result from a different location, verify the checksums in the [Lab06 report](../../Lab06/submission/report.md), and check 11,751 valid pixels and mean NDMI near 0.3621. Check for absolute paths in the older manifest before attempting a rerun.
