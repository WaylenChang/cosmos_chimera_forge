# 389 | Concurrent waist offsets and two-panel transfer

Build via python -B tools/acg-character/perf389.py. This separate 326
derivative uses the 384 waist kernel and 380 presentation guard. Use
two panel lanes during the independent sleeve pass. Alongside the solve
after each shared hem, distribute the six transfer sweeps by sleeve
face. Keep the original pass, parity, row and column order within each
face. For each new upload send the full current constraints. Only after
a successful response in that pose may later jobs send just current
positions. An unclaimed fallback keeps dirty constraints pending.

From the repository root run python -B tools/acg-character/test335.py 13
--389 and python -B tools/acg-character/time342.py --389. 26 current
sleeve outputs matched across 13 fixtures. 380/389/389/380 worker times
6240.71/5729.04/5690.92/6513.51 ms. Warm 3350.13/3028.67/2978.04/3335.65
ms, a 10.16 percent reduction. Both trials completed 182 remote jobs and
none locally. Local load was not isolated. No player speed claim.

Serve on 19199. measure389.py follows control388.py. The full room
checks require both waist counters and remote second-panel completion.
See perf389/status1798173337139564600.log. No adoption.

The 24 state, ordered draw and native image pairs matched. Independent
pose history passed. live1798173814850849000 recorded 63 consecutive
steps and renders, 252 remote secondary faces with no local fallback,
47.800 ms waist time and 18.277 ms sleeve join. 3.1245 FPS, speed
0.10415 and 18.063 s of additional debt. Single interval only.
