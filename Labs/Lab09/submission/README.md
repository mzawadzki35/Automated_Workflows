# Lab 09 · Kraków, 15 June 2025

**Native run and relocation verified.** Docker and the partner handoff remain outstanding. The measurements below come from the supplied Sentinel-2 scene S2C_T34UDA_20250615T095047_L2A. EO Processing 1.4.0 passed the release check on Linux x86-64 with Python 3.12.16, NumPy 2.3.5, Rasterio 1.5.2 and GDAL 3.12.2.

| MNDWI cutoff | Usable pixels / AOI | Candidate water pixels | Area | QC |
|---|---:|---:|---:|---|
| > 0.00 | 11,830 / 11,926 | 586 | 23.44 ha | Accepted |
| > 0.15 | 11,830 / 11,926 | 463 | 18.52 ha | Accepted |

The stricter cutoff removed 123 pixels, or 4.92 ha (21.0% of the original candidate area). The two index rasters and validity masks matched pixel for pixel. The lost pixels had MNDWI between 0.00085 and 0.14761. Their classification changed because the threshold is applied after masking and index calculation. Both results describe the same acquisition, so the difference cannot establish a change in river extent over time.

## Relocation evidence

The original directory was renamed before verification. In the copy named “Krakow moved”, the manifest resolves the project root one level above native/batch.json and finds native.sqlite there. The copied report's three raster links and log resolved. The original and moved native reports refer to attempt-8fee2d116d9e4668a364b662f4d976fe. The threshold run used attempt-4fd0ec3cd4214a76a227fd86aefac333.

[SQLite and raster checks](threshold_results.json) · [Moved status](native_status.json) · [Database integrity](integrity.json)

## Reproduction and remaining comparison

From Lab09 with EO Processing 1.4 installed, run `bash submission/reproduce.sh --native` for the tested native workflow. For the complete comparison, load the course image or build it from Labs/eo-processing per the [lab instructions](../README.md), then run

```bash
bash submission/reproduce.sh --docker
```

Each invocation creates a separate lab09.* directory. The Docker route writes comparison.json, verified_attempt.txt, status.json, integrity.json, threshold_results.json and both doctor outputs there. Check the two environment versions and open the moved container report. The native attempt above cannot substitute for the container attempt.

## Las Wolski NDMI handoff

For the 5 June 2025 result, transfer the following together.

- Lab06 source at commit 3a49c2b7a2f17c527f1190bdfe4229bbd15154cd, including eo_processing 1.0.0, environment.yml, requirements.txt, extensions/my_product.py 1.0.1, config/personal_acquisition.json and config/personal_batch_v3.json.
- work/personal/catalogue.sqlite, batch_v3.json, report/report_v3_check.json, logs and outputs/attempt-6f61505784044c0193297fd3a2d10608/ with index.tif, valid_mask.tif and receipt.json. Close the database before copying. Keep the original directory layout.
- For a rerun, include the registered bundle with its manifest, metadata, calibration, nir08, swir16 and SCL subsets for S2C_T34UDA_20250605T095638_L2A. Include the environment export and [science plan](../../Lab06/submission/science_plan.md).

The Lab06 work directory is absent from the repository. Obtain it from the original run before testing the transfer. Have a partner open the copied result from a different location, verify the checksums in the [Lab06 report](../../Lab06/submission/report.md), and check 11,751 valid pixels and mean NDMI near 0.3621. Check for absolute paths in the older manifest before attempting a rerun.
