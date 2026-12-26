# 406 | Five garment workers after sleeve completion

Standalone 392 derivative on 19216. Raise the panel pool ceiling from
three to five while retaining the existing hardware concurrency reserve.
The two sleeve helpers keep their assigned ports. After the sleeve join
all ready lanes participate in component partitioning and independent
panel claims. Preserve sequential seam order within components and
replay uncertain rows using the original algorithm.

Build with python -B tools/acg-character/perf406.py. Run node on the
following scripts from tools/acg-character.

* test355.cjs --parallel --split --406 matched 48 solves, 3,408 rows
  and 240 component batches including four partial restarts. No stall
  or fallback. The earlier --387 fixture still passed with 144 groups.
* test374.cjs --406 matched 196 panels. The two extra lanes claimed
  nine and two jobs. The --folded diagnostic matched another 196 panels
  and exercised 22 lining and 13 unfolding reversions. These synthetic
  counts do not measure live load balance.

The [single live run](../../../Art/_incoming/astraArt18/fitting/perf406/status1798176319589993100.log) on 19216 reached 3.4315 FPS and added 17.825 s of debt. The 30 Hz gate failed. Use [407](perf407.md) for the repeated 392/405/406 comparison.
