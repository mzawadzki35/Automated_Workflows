# Lab 08 · Katowice InSAR

**Status** · The graph, both inventories and SQL column names were checked. SNAP GPT, SNAPHU and the three SLC archives were unavailable. The following predictions still need to be tested on radar data.

## Processing and assessment

The first join in [overview.xml](../eo_processing/insar_graphs/overview.xml) is Align (Back-Geocoding). It takes Orbit-ref and Orbit-sec after each image has been split and orbit-corrected. Both pairs use ascending track 175, IW2, VV and SNAP bursts 6–7.

For 8–20 December 2019, increasing the coherence cutoff from 0.35 to 0.55 excludes pixels in [0.35, 0.55). I expect fewer usable samples and possibly longer gaps in the LOS profile. The usable count cannot increase if the reference component stays fixed. The dominant component and median reference are recalculated, so check both before attributing a profile change to motion. The acceptance rule requires at least 15% usable coverage. Fewer than ten reference pixels trigger review if coverage passes.

The two assessments should share a processing attempt. Changing the 10 × 3 coherence window would instead alter the interferogram calculation and require a new request. For 20 December–1 January, the 20 December split and orbit correction can be reused if the input, graph, software and cached files still match. Back-geocoding and phase formation depend on both scenes.

## Reproduce

From Lab08 in the course environment, run `python submission/katowice.py` to print the required filenames. Put the original ZIPs in `data/katowice/slc/`. With GPT and SNAPHU on PATH, run

```bash
python submission/katowice.py --run --january
```

Alternatively pass `--gpt "/path/to/gpt" --snaphu "/path/to/snaphu"`. Omit `--january` for December alone. Keep the same workspace to test reuse later. The script uses the local Lab08 package and writes separate runtime configs under work/katowice.

Inspect [the generated comparison](../work/katowice/evidence/comparison.md) after execution. Keep both report directories with it. The comparison links the phase, coherence, LOS and transect plots. Use the two transect.csv files to locate a gap, then inspect coherence and component membership there. The profile runs from 18.500° E, 50.068° N to 18.660° E, 50.046° N. Compare qc.csv for attempt IDs and usable counts, and stages.csv for the 20 December split_orbit state. These files are generated only after processing.
