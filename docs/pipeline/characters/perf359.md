# Fused lining study

359 derives from 356 alone. support359.c computes the sewn-edge directions
once, preserves the three ordered filters, calls the original wall solver
and projects the same upper-arm bins. Both faces remain separate.
The new module runs in each worker's private weave instance. Oversize
support sets retain the original path.

From the repository root run python -B tools/acg-character/perf359.py,
then test335.py 13 --359, test359.py and time342.py --359 in the same
directory layout. test359.py compares the original and fused intermediate
positions and directions on every call, rejects missing calls and checks
the final outputs against Release 326. All 26 sleeve jobs on 13 bow,
roll and swim poses matched. In order 356/359/359/356 the summed worker
times were 7711/7549/7418/7805 ms. Warm totals were 4091/4106/4058/4095 ms.
The 3.54% overall difference dropped to 0.27% warm. Background workload
varied. No evidence of a useful sustained improvement. Keep this study
isolated from the browser candidate.
