# Amemori 342 sleeve study

[340 scheduling](perf340.md) and 341 current-pose matrix reuse are included.
This is a sibling room on 19152. The selected 326 player is unchanged.

The worker compiles weave342.c against the selected weave.c and uses the
same Wasm buffers for yarn projection and routed contact. Immutable lengths
are calculated when the rest panel is uploaded. Each pose uploads the same
planes, bound, bias, arm segments and positions. Seven rounds of bending,
weft, warp and collision are followed by three rounds of bending and contact.
The two walls are joined in every contact pass. The local fallback and the
paired control retain the original kernel. No poses are cached.

Run these checks from the project root with python -B and the indicated file
under tools/acg-character.

- perf342.py builds the room. Add --serve to verify and serve it.
- test335.py 13 --342 matched all 26 captured sleeves across bow, backward
  dodge and swim. The test compares both walls, directors, warm supports and
  the eligibility bit in separate threads against the Release 326 solver.
- time342.py measured total worker time on 340/342/342/340 as 9746, 8481,
  7598 and 8029 ms. The reduction was 9.55% overall or 14.28% excluding the
  first three poses. The ranges overlap. These sums include both threads
  and are unsuitable as wall-clock playback estimates. Offline tests shared
  the host with the 340 study, so treat the timings as exploratory.
- measure342.py queues after the 340 worker. It requires 24 native pairs,
  independent capture and a single live sample in the existing Chrome.
  See perf342/status1798164346705432400.log. A single sample cannot
  establish a repeatable improvement.
## Profiling and rejected worker experiments

profile342.py sampled both Node worker threads during the 26-sleeve check.
The worker1798164408428575600 profile includes startup. Tree construction
accounted for 27.0% of active samples, coupled182 for 20.12%, contact226
for 11.43% and support172 for 9.24%. Inclusive percentages overlap.
Worker timing below excludes setup. Neither measure represents viewer FPS.

Each trial starts from 342 independently. Run its perf script, then
test335.py 13 and time342.py with the same version flag, e.g. --345.
All three matched the 26 original sleeve outputs including supports and
directors. The time reductions compare 342/trial/trial/342. Warm excludes
the first three poses.

| Trial | Change | All jobs | Warm |
|---|---|---:|---:|
| 343 | Cache original lengths, width and triangle areas | +2.29% | +1.00% |
| 344 | Pack upper arm samples in bin order per pose | +3.08% | -1.56% |
| 345 | Partition triangle boxes in place and traverse flat bounds | +1.17% | -3.82% |

The host was also running browser diagnostics. The timing ranges overlap.
Keep 342 as the worker control. Do not combine these variants based on
these results. Node test345.cjs also matched 4,600 individual triangle
queries and the final corrected surfaces after repeated refits, including
equal bounds, duplicate triangles and coplanar inputs.

## 346 scheduling

The 342 native comparison in match1798164676335786000 recorded no changed
pixels across the 24 matched states. 346 uses 342 directly. No changes from
343 through 345 are included. After joining the body and integrating the
waist, prepare the current thigh tree and material frames before joining the
sleeves. A skeleton's double-precision bone products are reused only within
this invocation. The pressure field and actual deformation stay after the
sleeve join. The instrumented reference still computes the full frame at
the original point in the step.

Use perf346.py to build and --serve on 19156. measure346.py uses the same
native, independent and single-sample checks as 342 with its own supervisor.
See perf346/status1798164806112586000.log. The prior benchmark must release
the browser before this test can navigate.

342 completed the diagnostic in live1798164818500571900 at 1.926 FPS with
39 current steps and 18.915 seconds of additional debt. All 78 sleeve and
1,755 panel jobs finished without a stall or fallback. This single trial
does not establish an improvement over the 340 measurements.

See [347](perf347.md) for the two-wall search after thigh recovery.

The initial 346 and 347 rooms failed. Both are stopped. See the [348 correction](perf347.md#invalid-346-and-347-rooms-and-corrected-348).
