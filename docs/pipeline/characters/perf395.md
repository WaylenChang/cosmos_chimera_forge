# 395 | Combined membrane residual passes

Isolated 389 sleeve experiment. Within each solve iteration the projected
directions remain unchanged across three residual sweeps. Share their
length sums, preserve row order for area and column order for yarns, and
accumulate the next residual while applying the preceding correction.

Build via python -B tools/acg-character/perf395.py. test335.py 13 --395
matched 26 captured arm outputs. time342.py --395 measured warm totals
of 2875.94/3276.43/2940.70/2916.38 ms in 389/395/395/389 order, 7.33
percent slower on aggregate with concurrent local load. 182 remote
jobs per trial and none local. No room adoption or speed claim.
