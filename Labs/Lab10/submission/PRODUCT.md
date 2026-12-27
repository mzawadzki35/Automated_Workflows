# Las Wolski · Sentinel-2 vegetation moisture response

**Mikołaj Zawadzki · Lab 10 · Kraków, Poland**

## Question and user

Where in the Las Wolski study area is the moisture-related spectral response relatively low on the latest usable date? A municipal forest manager can use the map to select patches for inspection. Low NDMI alone cannot establish drought. The rectangular area includes mixed surfaces, water and built areas, so its mean describes all valid pixels within the box.

## First result and output

![NDMI map for 5 June 2025 and accepted dates per month](las_wolski.png)

On 5 June 2025 at 09:56 UTC, the mean NDMI was **0.3621** over 11,751 of 11,943 pixels (98.39%). Values ranged from −0.2083 to 0.5577. Much of the northern area appears green, while a narrow band of lower values crosses the southern part. I would check surface cover and the mask along this band before interpreting it as vegetation stress.

[NDMI GeoTIFF](result/index.tif) · [Validity mask](result/valid_mask.tif) · [Run receipt](result/receipt.json) · [Source scene](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2C_T34UDA_20250605T095638_L2A)

## Inputs and repeatable calculation

I adapted the [Lab06 NDMI extension](../../Lab06/extensions/my_product.py) for the course package 1.4.0. The calculation uses Sentinel-2 Collection 1 Level-2A tile 34UDA, longitude 19.84–19.87° E and latitude 50.04–50.06° N. It applies the recorded reflectance scale and offset once, masks invalid pixels before averaging reflectances to a 20 m grid (EPSG:32634), and resamples SCL by nearest neighbour. SCL classes 0, 1, 2, 3, 7, 8, 9, 10 and 11 are excluded.

**NDMI = (B8A − B11) / (B8A + B11)**, dimensionless. The [plugin](extensions/my_product.py) uses a denominator tolerance of 0.000001. The map retains missing pixels as NoData. The summary is the arithmetic mean of finite pixel indices. [Index definition, USGS](https://www.usgs.gov/landsat-missions/normalized-difference-moisture-index).

## Update and quality rules

For each new matching scene with B8A, B11 and SCL, run the same configuration. Release the map only after a successful run and an accepted assessment. Use the latest accepted acquisition time for display. Keep the date visible during gaps and mark a result stale after ten days.

Clouds can remove most of the site. My provisional coverage rule requires at least 70% of all AOI pixel centres to be usable. Below this threshold withhold the mean and inspect the mask. The course checks also flag disabled cloud screening or more than 2% out-of-range values among valid pixels. These thresholds need field and peer review. On 4 June only 239 of 11,943 pixels survived, so publishing that mean would have represented a small part of the site.

## Reproduction

The [2025 inventory](inventory.txt) freezes all 201 matching item IDs from the [Earth Search query](https://earth-search.aws.element84.com/v1/search?collections=sentinel-2-c1-l2a&bbox=19.84,50.04,19.87,50.06&datetime=2025-01-01T00:00:00Z/2025-12-31T23:59:59Z&limit=1000). The [cloud run](https://github.com/mzawadzki35/Automated_Workflows/actions/runs/52147026371) processed every item. The first map agrees pixel for pixel with an independent rerun of the same procedure.

From Labs/Lab10/submission install the course package with `python -m pip install ../../eo-processing`. Run `python figure.py` for the submitted map. To recompute the full series in a clean checkout run `python process.py` with internet access. This writes a new work/export directory with new attempt IDs. Keep the matching assessment export, receipt and rasters together. The [Lab11 queries](../../Lab11/submission/README.md) evaluate that series.
