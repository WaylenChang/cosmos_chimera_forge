# Parallel sleeve studies 335–338

[Selected Release 326](release326.md) · [332 control](perf332.md) · [338 trial](http://127.0.0.1:19148/)

## Ownership and dependencies

The normal fixed-step player advances the two particle sheets locally. Only
the current fine-grid solve after surface154 is delegated. Each side takes
a separate snapshot of the skinned arm contact vertices, active blend
matrices, arm segments, hinge, surface and the last eligible support. No
future frames are evaluated. The worker owns its Wasm stack and scratch.
An atomic compare/exchange claims one ticket, and a release store publishes
the final surfaces, directions, pre-hem support and validity together.
The main thread checks that same ticket before reading. After 80 ms of
joining it can revoke an unclaimed ticket and solve from unchanged local
inputs. A stalled claimed writer is terminated after 15 seconds and fails
the evaluation. No partial or previous result is consumed.

335 attempted to initialize a worker lazily during a synchronous frame.
All 24 controlled jobs were unclaimed, causing local recomputation. The
24 native images matched but the worker gate correctly stopped the test.
See perf335/status1798162429939802900.log. Do not adopt 335.

336 factors an identical prefix between pressure variants inside a single
fine solve. Compare every wrapped position and plane including bounds with
Object.is. Clear eligibility before and after the current trial group.
Keep distinct pressure and refinement solves and contact checks. The
recorded 13-sample suite used 66 prefix solves and 50 shared results.
Offline totals of 12.58 s (326) and 9.49 s (336) exclude live presentation.

337 combines both sides and overlaps independent waist integration. Join
both before chest projection, skirt pressure sampling, trim and rendering.
338 prestarts two workers per document, imports the local Three.js build
during startup and rebinds the active instance on remount. A discarded
ticket cannot publish into a replacement buffer. The independent four-pose
climb smoke match1798162929788676200 matched the first four reference
snapshots. Including startup, 20 of 20 jobs completed without fallback,
120 folds and 60 shell solves. These climb inputs shared zero prefixes.

## Checks and recovery

Use python -B tools/acg-character/test335.py 13 and repeat with --337
after building the respective rooms. These separate-thread checks compare
both sides on recorded bow, backward dodge and swim samples including
world position, director, warm support and eligibility. Both suites passed.
Run replay333.py 13 --336 for the isolated prefix comparison and profile335.py
for nested operation attribution. Never infer viewer FPS from offline results.

Build with python -B tools/acg-character/perf338.py. Use --serve in a hidden
process if 19148 is free. Run measure338.py only after the 19383 dedicated
browser is free, with both 19136 and 19148 running. The supervisor logs
progress every 30 s and sends a local failure alert. The initial comparison
uses perf338/status1798162965999410300.log. Verify surviving processes before
restarting a failed or interrupted run. Preserve failed evidence. Native
paired verification, separate unmodified replay and four 1x live trials
are distinct checks. Worker work times overlap. Copy and join costs are
main-thread elapsed times. For the two-sleeve version include sleeveStart
and skirtStart when interpreting the phase breakdown. The selected Release,
other roles, rollback, artwork and player saves remain unchanged.

## 338 native regression and recovery

The first full pair match1798162967126411000 matched all 24 state
snapshots and completed 48 of 48 dispatched jobs, 288 fold and 144 shell
calls with zero fallback or stalls. Copy, worker and join wall times summed
to 201.045, 14747.285 and 6084.420 ms respectively over the 48 jobs.
This is a synchronous diagnostic. These costs do not establish live FPS.

Strict native image comparison failed on walk step 1 at (266,202) on the
560 × 650 canvas. Reference RGBA (166,74,67,255) became (204,86,73,255).
Keep native-deltas.json and both PNG sequences. Both 332 comparison images
had the latter color at that location. Run walk338.py for the focused
control/control/trial/trial/control check. Receipt match1798163126036898100
matched the three poses in all five passes, including the native pixels,
camera, skin matrices, morphs, state and geometry. The original one-pixel
difference remains unexplained. Neither the focused match nor the timing
experiment supersedes it.

The second supervised measure338.py run writes status1798163195199794100.log
under perf338. It records separate uninstrumented replay and live evidence
before repeating the same strict native comparison. The original supervisor
and Node child had exited before restart. The supervisor uses a hidden worker,
30-second heartbeat, overrun reporting and local failure alert. Do not
start a concurrent browser trial.

See [339 and 340](perf340.md) for independent cut fitting and chest scheduling.

## Second 338 comparison

The four receipts in status1798163195199794100.log recorded 1.554, 0.724,
0.752 and 1.623 FPS in trial/control/control/trial order. The means were
1.5886 versus 0.7382 FPS (+115.20%). All 130 timed sleeve tickets completed
without fallback or stalls. The two trial runs accumulated 19.533 and 19.235
seconds of debt. Playback failed the 30 Hz gate.

In match1798163761229267400 all 24 state records matched. One native pixel
at (266,202) differed in run step 4 by -64 alpha. This is the same location
as the previous walk delta but a different pose and channel. The strict
comparison failed. The queued 340 run exited before opening a Chrome tab.
