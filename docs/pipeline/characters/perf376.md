# Two-lane sleeve experiment

376 starts from [372](perf372.md) and pairs independent panel yarn
recurrences until the current contact barrier. Keep both lanes in double
precision with contraction disabled.

Build via python -B tools/acg-character/perf376.py. Run the following
from the repository root.

* python -B tools/acg-character/test335.py 13 --376 matched all 26 sleeve
  output sets to Release 326 including directors, supports and eligibility.
* python -B tools/acg-character/time342.py --376 reported 372/376/376/372
  worker totals of 6533/7663/7559/6555 ms and warm totals of
  3418/4029/4019/3446 ms. The candidate took 17.24% longer when warm.
* node tools/acg-character/test376.cjs verifies the two output arrays
  on a synthetic deformation and measures only the routed yarn solve.
  Median times were 1.269 ms for 372, 1.554/1.246 ms for scalar/paired
  inside the SIMD module and 1.507/1.207 ms with compiler vectorization
  disabled. These isolated timings exclude the other solver stages.

Reject for worker performance. No browser trial or publication. Browser
work overlapped the measurements. [377](perf377.md) excludes this change.
