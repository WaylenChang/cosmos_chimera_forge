# Combined current skin products and parallel recovery

377 combines [374](perf374.md) and [375](perf375.md) without the SIMD
study. Build with python -B tools/acg-character/perf377.py and serve with
--serve on 19187. Repeat test374.cjs --377 --folded, test375.cjs --377
and test364.cjs --377 under tools/acg-character with Node. 196 folded
panels, 28,800 webbing and arm samples and 14 sleeve panels matched.
measure377.py requires positive parallel recovery and current matrix
group use, unchanged geometry and one full physics step per rendered
frame. Supervisor log perf377/status1798171298214463400.log.

Rejected on live tick drift in live1798171488690643000. Two consecutive
observations went from 130 to 132 physics steps while paints increased
from 132 to 133. Time advanced from 4.2667 to 4.3333 s. No missing
physics step was inferred. One presentation was skipped. Native draw
inputs and the independent trajectory passed, but this live interval is
invalid for speed reporting. See [380](perf380.md).
