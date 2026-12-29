# Current arm collision traversal

365 starts from [362](perf362.md) and the same-pose clean probes of
[361](perf361.md). The sleeve worker stores a flattened, ordered copy of
the six-triangle leaves in its own module. Refit every vertex, triangle
and bound when the body pose changes. Preserve the six directed segment
tests, endpoint predicate, smallest original triangle id and correction
order. The original JS still applies normals, forces and full corrections.
A changed lining vertex invalidates every incident triangle. The original
search handles oversize inputs and is excluded from accelerated evidence.
No 363 or 364 sleeve or waist changes are included.

Run python -B tools/acg-character/perf365.py from the root. The following
tests passed locally.

* node tools/acg-character/test365.cjs checked 4,571 winning triangle ids
  including repeated, equal-bound and coplanar cases, and compared the full
  corrected positions. The public queries reported 3,272 hits in total.
* python -B tools/acg-character/test335.py 13 --365 matched the 26 sleeve
  output sets against 326, including both directions and support positions.
* python -B tools/acg-character/time342.py --365 compared 361/365/365/361
  with 399 searches per run. Total worker times were 6494/6133/6077/6521 ms.
  Excluding the first three poses gave 3341/3217/3223/3366 ms. The warm
  reduction was 3.97%. These are worker timings, not viewer rates.

Serve with --serve on 19175. measure365.py checks that both arms run the
new search on every measured step and captures draw data independently of
the live interval. Supervisor log perf365/status1798168730934586100.log.

## Release-only control 366

control366.py queues behind the candidate. It repeats all 24 controlled
326 states three times in one document and saves each original PNG before
the additional diagnostic draws. At run 4 and walk 1 it repeats the draw
12 times, clearing the target and reading raw (266,202) after each draw.
This control does not waive any earlier difference. No repeated draw is
part of performance evidence. Log perf365/status1798168773694121200.log.

365 matched all 24 native images and recorded draw inputs, with no raw
pixel difference. Independent histories passed. live1798168868985390900
completed 55 steps at 2.743 FPS. Debt grew by 18.206 seconds. Both
sleeves completed each step with 1,210 total arm queries. A sleeve averaged
134.26 ms of work and 1.05 ms of join. The single live diagnostic cannot
establish the improvement over another version or close the 30 Hz gate.

## Playback controls

transport365.py runs after the independent 367 browser job releases CDP.
Log perf365/status1798169135468766900.log. The test uses the same controls
and controlled clock in the selected Release and a separate 365 mount.
It compares 18 checkpoints including pause, seek, forward and reverse
step, restart, 0.5x, 2x, restored 1x, synthetic document visibility
and action remounts with the original pack. The simulated hidden state
does not test browser OS suspension. This is separate from live timing.

366 completed three identical 24-state histories. All 72 diagnostic
redraws retained the raw pixel. Run tick 4 was [63,43,64,255] and walk
tick 1 was [204,86,73,255]. No discrepancy was reproduced on Release
alone. The failures on earlier players remain unresolved and excluded.

The independent control test passed all 18 checkpoints. Visible
geometry, normal hashes, bones, loads, clip, time, pause state, steps,
outfit and debt matched. This covers simulated visibility and action
remounts only. Actual tab suspension and pack toggling remain untested.
