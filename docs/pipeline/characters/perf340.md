# Amemori 339 and 340 performance studies

These sibling players derive from [338](perf335.md). The selected player,
model, room controls, textures, saves and motion inputs remain on Release 326.

## Scheduling

339 fits independent skirt cuts after ring preconditioning. Each job uses
the current world and guide vectors and immutable cut data. A worker or
the main thread claims a ticket once. The main thread takes jobs in reverse
order and waits for all claimed jobs before copying both walls, material
frames and face axes back. A stalled claim aborts the step. Thigh contact,
pressure propagation and hardware still run in their original order.

340 also projects the chest mesh while the two current sleeve solves run.
It checks for shared position buffers on each pass. A possible alias,
hidden bands or absence of the band solver forces an earlier join. Both
sleeves commit before the pressure field reads them.

## Evidence and limits

Run node tools/acg-character/test339.cjs for the seeded comparison against
the original local solve. All 196 jobs matched across seven rounds including
collapsed geometry, reversed winding and zero gauge. Scheduling counts vary.
This test alone cannot validate rendered output or sustained playback.

Build with tools/acg-character/perf340.py and serve with --serve on 19150.
Use measure340.py on the existing CDP session after the preceding test exits.
The native comparison checks 24 successive states across climb, run and walk.
Independent capture and four live runs follow only after that check passes.
The supervisor writes status1798163571830951800.log under perf340 and alerts
on worker failure. Preserve failed comparisons and their deltas.

The initial queue stopped after the preceding 338 native mismatch. A separate
diagnostic with profile340.py in live1798163889550809900 recorded full draw
counts. Main-thread samples included 35.16% in the sleeve wait and 29.10%
under pressure337. Sampling included warmup and is unsuitable for FPS claims.

The offline 341 variant reuses the double precision bone matrices already
computed in the current pressure pass. test341.cjs compared 851,968 vertex
results byte for byte to vendor/three.min.js across 26 poses. Local median
time per 32,768 vertices was 2.99 ms before and 1.51 ms after. This is a
microbenchmark only.

control340.py ran the unchanged 326 player twice in the same document.
Receipt release-326/match1798163944150725000 matched every native image
and all 24 pose records. This does not explain either prior pixel difference.
After verifying that both earlier workers and their Node children had exited,
the standalone 340 supervisor started status1798164068998572300.log.

The paired 340 receipt match1798164070331083800 matched all 24 states and native images. See [342](perf342.md) for the separate sleeve study.
## Full 340 comparison

The standalone run in status1798164068998572300.log finished all four trials.
The native same-document comparison was exact for all 24 states. Independent
match1798164160483167000 matched the 24 Release trajectory records, with
7 to 16 changed pixels per 320 px image and maximum channel delta 7 across
the eight separate-document images. Retain the signed deltas and do not
claim cross-document image equality.

| Player | Steps | FPS and Hz | Debt added in seconds |
|---|---:|---:|---:|
| 340 | 40 | 1.980 | 18.824 |
| 326 | 17 | 0.818 | 20.301 |
| 326 | 21 | 1.004 | 20.189 |
| 340 | 50 | 2.461 | 18.774 |

Mean 2.2204 versus 0.9110 FPS (+143.72%). Both orders improved, but the
playback gate failed. All 180 sleeve jobs completed and all 4,050 panel jobs
completed without fallback or stall. The two runs spent 180.28 and 143.66 ms
in the skirt phase alone. The sleeve join averaged 74.92 and 59.04 ms per
step. Offline tests also ran on this host, so differences between trials
should not be attributed solely to the player. No adoption.
