# Amemori 415 | Live fitting study on 414

[Open the local room](http://127.0.0.1:19225/) · [Climb at 1×](http://127.0.0.1:19225/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=climb_move) · [Original 414](perf414.md) · [Local Release](release326.md) · [Verification status](../../../Art/_incoming/astraArt18/fitting/review415_1798203641202333600/status.html)

Keep this room separate from Release. The 30 Hz study retains the original GLB, outfit, pack, textures, materials, shading, camera, rig and action timing. It changes the simulation and therefore the visible shape of moving textiles and accessories. The contact and dimensional regressions below prevent an appearance sign-off.

| Input | SHA-256 |
|---|---|
| Original 414 player | `9cdc5176da8afecded00d9f3195470ecf3a72bac17757c92e1e9f90aa892cbb1` |
| Local 415 player | `4ae4a3c688b623e8d73eb4c75b129b738e7267acbd8591d6775e887684274e29` |
| Shared Amemori GLB | `5867ebc7e16596991ba967f8510413f2dd4940fb8a4c0e0f379be0fa6a5cefe1` |

## Reproduction

Use the existing local 414 study and its checked dependencies. Run from `tools/acg-character`. The generated room and evidence live under `Art/_incoming/astraArt18/fitting/perf415`. Retain the single Chrome test profile on CDP 19383. Serialize room tests on that browser.

* `python -B kernels415.py` builds the three pinned WebAssembly kernels with the local Zig toolchain. The local source includes the original batch, body and contact kernels. The working directory for the generated files is `fitting/kernels415`.
* `python -B stage415.py --stage` stages a new sibling or verifies an existing one. The builder checks the complete 414 source SHA before extracting specific ranges. `python -B stage415.py --serve` starts the loopback server on free port 19225. Without an option the command checks the live redirect, player, model and dependencies.
* `node test415.cjs` compares seven normal buffers with 414 including the oversized fallback, and rejects an incomplete triangle, a singular skin and an oversized grid. `python -B test412.py` covers the existing failure alarm with a mocked notification.
* `python -B check415.py` compares 25 mounted poses using the paired 414 control. `python -B check415.py --mount` removes and restores the pack, bottoms and middle layer. `python -B audit415.py` replays the 61-sample flexion motion first. Append `more` for the other four selected actions.
* `python -B time415.py --live climb_move run idle` runs separate live windows. `python -B perf415.py --watch` runs the bounded verification queue with the existing watchdog. An incomplete exit or eight minutes without progress triggers the local failure file and desktop notification. Keep one queue at a time. A completed queue indicates that the checks ran. Read the individual verdicts.
* `budget415.py` measures intentionally incomplete diagnostic frames on 414. `pose415.py` inspects the moving thighs in hip coordinates. Neither tool yields live acceptance evidence.

## Implementation and concessions

[Builder](../../../tools/acg-character/stage415.py) · [Dispatch](../../../tools/acg-character/lane415.js) · [Workers](../../../tools/acg-character/worker415.js) · [Surface kernel](../../../tools/acg-character/grid415.c)

The first rebuild was checked byte for byte against 414. Its [receipt](../../../Art/_incoming/astraArt18/fitting/perf415/rebuild414.json) records every matched file. The [trial snapshots](../../../Art/_incoming/astraArt18/fitting/perf415/trial-players.zip) preserve intermediate player hashes.

The original clock still owns every 1/30 s step. Every measured paint consumes one new pose. No frame or action is baked. The worker paths require the isolated headers, WebAssembly, Web Workers and shared memory of the local test environment. Left sleeve, right sleeve and waist own separate evolving state. The body evaluation runs in parallel. A single outstanding ticket per garment protects shared input and output. The main thread waits for the matching completion before use. Topology and skin identity changes invalidate the owner. Each worker sleeps on its mailbox when idle.

The sleeve and skirt integrators take one 30 Hz step in place of four 120 Hz subdivisions per displayed tick. Contacts use a sampled body surface moved by the live skeleton, arm capsules, thigh tangents and a hip field. They do not reproduce every local body fold or triangle intersection. A Wasm surface pass distributes strain and reapplies the lining gauge. The body kernel uses bounded trigonometric and hyperbolic approximations. The paired pose checks detected no changed body position or normal hashes in the sampled views. The skirt uses a single displacement history for each cut and its transport, with piping tied to the material triangle. Reduced slip, fewer iterations and sampled pressure change folds, lift and recovery. Webbing contacts sample both edges and the centre, with one inverse frame per width station. The strap spring retains two subdivisions. The accessory springs remain active with reduced final correction. These choices are shared across actions.

## Live measurements

The [414 timings](perf414.md#full-load-timing) are historical controls from this machine. The two prior 20 s climbs averaged 3.7383 paints and current physics steps per second. The first [415 interval](../../../Art/_incoming/astraArt18/fitting/perf415/live1798203382785984800/timing415.json) retained 1160 × 820, DPR 1, 430 calls and 766,544 triangles. Verified 159 mounted clips, 276 bones, the dressed default and the original pack. The browser reports viewer paints. OS display scanout was not measured.

The live probe waits for at least 96 steps and allows up to 45 additional seconds for naturally accumulated work to fall below one step. It leaves the transport and all debt intact. This differs from the earlier control that began at step 96 even while behind. Report startup separately. The first 415 run had 2.257 s of debt at the minimum warm-up, then started the interval after 737 steps. It incurred a 382 ms stall and reached 0.981 s of debt inside the window before recovering. Average throughput alone does not imply smooth pacing.

| Motion | Receipt | Steps | Wall s | FPS and Hz | P95 ms | Worst ms | Start → end debt ms | Pass |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Climb | live1798203382785984800 | 601 | 20.012 | 30.0319 | 42.03 | 382.04 | 21.35 → 0.42 | Yes |
| climb_move | [live1798203654883382700](../../../Art/_incoming/astraArt18/fitting/perf415/live1798203654883382700/timing415.json) | 601 | 20.008 | 30.0381 | 39.70 | 162.57 | 24.22 → 0.57 | Yes |
| run | [live1798203702067885100](../../../Art/_incoming/astraArt18/fitting/perf415/live1798203702067885100/timing415.json) | 601 | 20.002 | 30.0467 | 40.58 | 73.18 | 28.95 → 1.77 | Yes |
| idle | [live1798203764006761100](../../../Art/_incoming/astraArt18/fitting/perf415/live1798203764006761100/timing415.json) | 550 | 20.057 | 27.4220 | 48.81 | 471.76 | 39.93 → 1585.97 | No |
| idle (60 s) | [live1798203938325427800](../../../Art/_incoming/astraArt18/fitting/perf415/live1798203938325427800/timing415.json) | 1801 | 60.001 | 30.0163 | 41.10 | 300.91 | 32.49 → 0.19 | Yes |

climb_move started after 659 warm-up steps and reached 0.235 s peak debt in its measured interval. run started after 1104 warm-up steps and reached 0.081 s peak debt in its measured interval. idle started after 798 warm-up steps and reached 1.586 s peak debt in its measured interval. idle (60 s) started after 519 warm-up steps and reached 0.666 s peak debt in its measured interval.

The first idle interval failed. The same original outfit remained mounted throughout. The idle view reports 429 draws and 765,796 triangles. Its initial 200 frames caught up and the median interval over the last 50 frames was 22.38 ms, but 11 of those last 50 exceeded 60 ms. The longest interval reached 471.76 ms. The data show concentrated stalls. They cannot isolate the contribution from thread scheduling, contact work, garbage collection or other processes. The independent 60 s idle run uses the command `python -B -c "import time415 as t; t.stage.check(live=True); t.measure(t.stage.ROOM,'idle',60000,96)"` and retains the same entire scene and physics checks. All idle measurements are retained.

The check requires at least 20 seconds, at least 30 new poses per second at 1× within 0.3%, no clock resets or gaps, less than a tick of debt at both endpoints and at most 1 ms added debt. Each garment must complete once per step without errors. The raw result retains per-paint camera, time, body and phase counters.

## Matched views and contact evidence

[414 climb](../../../Art/_incoming/astraArt18/fitting/perf414/match1798201614625418700/chr_climb_move-15.png) · [415 climb](../../../Art/_incoming/astraArt18/fitting/perf415/match1798203446434231200/chr_climb_move-15.png) · [414 flexion](../../../Art/_incoming/astraArt18/fitting/perf414/match1798201614625418700/chr_pet_s-8.png) · [415 flexion](../../../Art/_incoming/astraArt18/fitting/perf415/match1798203446434231200/chr_pet_s-8.png) · [Geometry differences](../../../Art/_incoming/astraArt18/fitting/perf415/match1798203446434231200/pair415.json)

In the paired samples the skeleton, clip, clock, animation phase and visible mesh names matched. The 441 visible mesh entries in the first pose include 150 names with a changed position or normal hash in at least one pose. Differences are concentrated in the textile, webbing, hardware, fringe and pendant assemblies. The sleeve tips hang closer to the torso during the raised-arm climb. The skirt opens and the banner compresses differently in flexion. The [remount test](../../../Art/_incoming/astraArt18/fitting/perf415/match1798203460703742000/result.json) restored all 430 calls after each removal.

[Flexion evidence](../../../Art/_incoming/astraArt18/fitting/perf415/focus415_1798203474692578300/versus414.json) covers 61 samples in 51.4 seconds. Even with lower peak vertical extension and lower red-skirt transverse extension, sleeve and thigh crossings remain significant. At sample 8 the moving thigh intersects Knife_pleat019. The worst thigh count occurs during recovery at sample 56. Peak sleeve extension increased from 13.08 to 269.34 mm. Peak vertical shortening increased from 11.41 to 86.22 mm. The banner at sample 22 adds 138 wall flags. The per-action changes files retain the added and removed triangle identities, per-piece flags, and pose indices. Contact counts measure triangle records and may include many records from a single visible intersection.

| Action | Samples | Sleeve / arm peak 414 → 415 | Skirt / thigh peak 414 → 415 | Wall flags peak 414 → 415 | Added / removed records |
|---|---:|---:|---:|---:|---:|
| pet_s | 61 | 0 → 45 | 82 → 629 | 356 → 367 | 7531 / 932 |
| [getup](../../../Art/_incoming/astraArt18/fitting/perf415/focus415_1798203818623381300/changes87.json) | 31 | 0 → 62 | 5 → 610 | 251 → 948 | 8589 / 5 |
| [climb_move](../../../Art/_incoming/astraArt18/fitting/perf415/focus415_1798203818623381300/changes65.json) | 32 | 0 → 30 | 0 → 430 | 7 → 6 | 10873 / 0 |
| [mine_pick](../../../Art/_incoming/astraArt18/fitting/perf415/focus415_1798203818623381300/changes103.json) | 36 | 0 → 26 | 0 → 114 | 3 → 0 | 898 / 0 |
| [atk_axe_1h_dash](../../../Art/_incoming/astraArt18/fitting/perf415/focus415_1798203818623381300/changes0.json) | 28 | 0 → 55 | 0 → 302 | 0 → 4 | 2536 / 0 |

The [four additional motions](../../../Art/_incoming/astraArt18/fitting/perf415/focus415_1798203818623381300/versus414.json) took 115.7 seconds for 127 poses.

* getup had 407 newly flagged piece and pose pairs. Largest additions by contact type included arm3 at sample 1 (+22), Knife_pleat018 at sample 5 (+134). Peak sleeve extension was 293.40 mm and peak vertical shortening was 75.08 mm.
* climb_move had 21 newly flagged piece and pose pairs. Largest additions by contact type included arm1 at sample 24 (+16), Knife_pleat002 at sample 25 (+75). Peak sleeve extension was 93.92 mm and peak vertical shortening was 10.82 mm.
* mine_pick had 0 newly flagged piece and pose pairs. Largest additions by contact type included arm1 at sample 12 (+10), Knife_pleat002 at sample 13 (+64). Peak sleeve extension was 234.67 mm and peak vertical shortening was 10.59 mm.
* atk_axe_1h_dash had 10 newly flagged piece and pose pairs. Largest additions by contact type included arm1 at sample 26 (+17), Knife_pleat001 at sample 6 (+68). Peak sleeve extension was 193.77 mm and peak vertical shortening was 9.62 mm.

An additional late projection trial (`46b858f39ba5`) cut the flexion peak thigh records to 246 but raised the sleeve peak to 149 and the vertical extension to 435.69 mm. Its [rejection evidence](../../../Art/_incoming/astraArt18/fitting/perf415/focus415_1798203577333270900/versus414.json) remains separate. The room was restored to the verified `4ae4a3c688b6` build before the repeat timings.

Scope excludes full-catalog evaluation, alternate outfit acceptance, all-camera approval, other roles, export, deployment and Release changes.
