# Amemori 408–411 | Hardware cloth study

[407 performance control](perf407.md) · [411 supervised run](../../../Art/_incoming/astraArt18/fitting/review411_1798189105056239200/status.html) · [Work log](../../../Art/_incoming/astraArt18/fitting/review411_1798189105056239200/worker.log) · [Experimental room](http://127.0.0.1:19221/) · [Selected 326](release326.md)

[Completed results and 412](perf412.md) · The supervised run failed both performance and lower-garment checks. Preserve this trial and its strain veto.

## Scope

Keep 326 and its 324F rollback untouched. All trials use the existing room controls and the same source GLB. 405 remains the runtime comparison. The original CPU coarse integrators advance pins, gravity, air drag, inertia, relative slip and the 120 Hz main cloth substeps once. The GPU operates on the dense world-space reconstruction, with no additional external forces. Only the single-view fixed player enables the study. Original role and other view paths remain on the original solver.

The WebGPU worker uses a separate compute device. Its output returns to Three.js WebGL through a synchronous shared-memory bridge. This is a hybrid prototype. The final beauty render, coarse dynamics, hair, webbing, charts, hardware and several recovery passes still run through 405. Full GPU-resident presentation and the 30 FPS target remain open. The contact grid implements short-range signed nearest-triangle queries. There is no swept collision certificate, general self-contact replacement or persistent volumetric SDF.

| Mode | Implemented work |
|---|---|
| 408 | Skin all current body positions. Keep full arm and thigh triangles in a bounded spatial hash. Render the collision mesh to a diagnostic depth attachment directly from the resident position buffer. Check every skinned body vertex against the mounted CPU path. |
| 409 | Apply the current arm wrap, recover chart directions, solve both panels and linings with a parallel compliant distance projection, shared tip and signed thickness. Veto proposals using arm intersections and material paths. |
| 410 | Solve 45 lower panels together with separate cuts, looser red weft, unilateral neighbour limits and paired thickness. Retain exact thigh contact, lining recovery, spread, trim and hardware. |
| 411 | Compose the above in the existing player. Recompute unsafe proposals through 405 on the same tick. Count rejection, strain and contact work. No stored playback. |

Files under tools/acg-character are [stage411.py](../../../tools/acg-character/stage411.py), [gpu408.js](../../../tools/acg-character/gpu408.js), [worker408.js](../../../tools/acg-character/worker408.js), [body408.wgsl](../../../tools/acg-character/body408.wgsl), [contact408.wgsl](../../../tools/acg-character/contact408.wgsl) and [cloth409.wgsl](../../../tools/acg-character/cloth409.wgsl). The private root is Art/_incoming/astraArt18/fitting/perf411. Revisions are archived under players by SHA-256. Each test folder pins its player and model in served.json. No generated asset here is a Release.

## Evidence and failures

- Test device reported intel/xe-2lpg without software fallback. The first CPU comparison exposed 42.34 mm of drift. The bundled bone transform reloads the corrected mesh. Use the current draw position attribute for skinning and only the unmasked source index for collision coverage.
- In smoke408_1798188530734757100 eight diagnostic samples each covered 147,624 vertices, 31,178 arm and 53,304 thigh triangles. Peak world position error was 0.0003503 mm. This is skin evidence only. A worker and readback interval includes queue and scheduling time.
- In smoke409_1798188544746561500 all 16 sleeves needed full retries. Restoring arm routing before projection cleared these retries on the eight-pose pilot smoke411_1798188642842041700. The first deep flexion trial focus411_1798188691537252500 then stopped after 15 steps on an unstable lower proposal. Relaxation was reduced and the bridge now validates the entire result before publishing any CPU coordinates. The experimental 30 mm maximum local displacement rejects a proposal. It does not restrict the actor.
- Rejected player 32789f2e474323433bcd06b468575303bd9acefb796af0b66a87d43811ad11e1. The 61 samples in [focus411_1798188778136641700](../../../Art/_incoming/astraArt18/fitting/perf411/focus411_1798188778136641700/111.jpg) gave peak sleeve transverse extension 156.33 mm at step 1 versus 13.08 mm at step 54 on [326](../../../Art/_incoming/astraArt18/fitting/paint326/all326v1/111.jpg). Altered sleeve folds are visible in side views. The measured thigh and sleeve contact keys had no additions or removals, yet Knife_pleat024 had nine extra reversals at step 1. The counter diagnostic spanned 63 calls across 61 steps because it sampled outside the synchronous replay. Exclude its workload and rate claims. The revised harness records a delta inside each individual pose.
- Player 8d5f2a2fff358c64ebd33e07b60ecda7a17296b390c7017e7f39c6863f8356e2 preconditions long material paths. It vetoes outer length errors above a trial 10 mm margin before and after contact. This is a fallback threshold only. In smoke411_1798189027718942000 all 16 sleeve attempts retried for strain and one of eight skirt attempts retried. This is a rejection signal for performance. Do not relax the guard or adopt this path on visual similarity alone.

## Verification and recovery

Use python -B tools/acg-character/stage411.py to verify. Use --stage only in an inactive private room with the verified 405 server available, then --serve on a free port 19221. The default mode is 411. Append &study=408, &study=409, &study=410 or &study=405 to the actual fitting URL to isolate a mode. Preserve the existing dedicated CDP 19383 browser. Use python -B tools/acg-character/test411.py for offline gate tests. The synthetic marks cannot establish speed.

Run python -B tools/acg-character/watch407.py 411 in a hidden background process for a new supervised comparison. Do not overlap a live job. Check pids.json, worker.log, alarm.txt, active.txt and Node descendants before restarting. The watchdog refreshes status.html and flags nonzero or incomplete exit and eight minutes of missing activity via a local Windows dialog. The host and watchdog must stay running for desktop alerts.

[The queue](../../../tools/acg-character/perf411.py) runs chr_pet_s first, a separate unprofiled live climb after warmup, then chr_getup, chr_climb_move, chr_mine_pick and the clean chr_atk_axe_1h_dash control. [Focused replay](../../../tools/acg-character/focus411.py) checks every scheduled pose including the clamped endpoint and writes review.json, per-action changes and dressed sheets. Compare all new contact identities, reversals, wall opposition, strain, skirt motion and camera views separately. A completed queue can still fail both quality and speed. No full catalog, pack remount, alternate style, continuous clearance, visual acceptance or game release is implied.

The next architectural experiment should time an entire tick with the current control and a GPU-only surface consumer. Separate GPU timestamps from worker wall time. Keep the current sleeve control until a material-space long-path solve preserves both directions through bends. A readback after each branch plus full same-tick CPU recomputation is unlikely to close the remaining gap.
