# Grouped sleeve bounds

378 derives from 374. Compute a bounding box over up to eight consecutive
eligible wall faces. Only reject the group if it misses every current
arm leaf. Preserve original face order, segment tests and minimum id.

Build via python -B tools/acg-character/perf378.py. Run node
tools/acg-character/test365.cjs --378. 4,571 triangle ids and the full
corrected positions matched. test335.py 13 --378 confirmed 26 sleeve
outputs. time342.py --378 measured 374/378/378/374 totals of 6727, 6863,
6667 and 6478 ms. Despite 2,067,209 rejected faces per candidate run,
warm worker time increased 1.96%. Reject the change. No live claim.
