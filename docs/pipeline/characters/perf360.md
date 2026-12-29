# Independent connected skirt groups

360 starts from 356. Split complete seam cycles and open pieces across
available panel workers. Preserve original piece order within each lane
when accumulating reactions. After all lanes publish, merge into original
vertex order before the final sweeps with their single global peak.
If an unclaimed job is cancelled, drain all claimed jobs and compute the
original solve from the untouched master inputs. Never mix partial results.

Build with python -B tools/acg-character/perf360.py. Run node
tools/acg-character/test355.cjs --parallel --split. The 48 synthetic solves
covered 2,832 rows and 144 lane jobs with no stalls or fallbacks. World
positions and seam offsets matched 326 exactly. The synthetic callback
does not execute webbing. Serve on 19170 and use measure360.py for the
full dressed comparison with remote group counters.

status1798167660256734300.log recorded 24 native pairs with no changed
pixels and 72 lane jobs. Independent histories matched. In the single
live1798167794127708500 diagnostic all 147 lane jobs returned for 49
steps with no stall or fallback. Ring join averaged 0.624 ms. The skirt
phase averaged 85.992 ms and sleeve join 39.032 ms. The full player ran
at 2.432 FPS and gained 18.487 s of debt, below the 30 Hz target. This
does not establish an overall improvement over the 356 comparison.
