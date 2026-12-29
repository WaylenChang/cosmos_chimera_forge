# Amemori shared cloth handoff

## Resume without restarting

For the later 309-based skirt and attachment study, start with [315](cut313.md). This page covers the earlier solver and loop controls. No visual approval, export or Release change. Keep the original 155 model, motion, cut lengths, thickness, binding and free swing. Use one shared physical integrator across the entire action set. No action-specific garment corrections.

From the repository root on Windows with Python, NumPy, psutil, Pillow and Node available, run these read-only checks.

```powershell
git status --short
python -B tools/acg-character/resume_cloth312.py
python -B tools/acg-character/resume_cloth312.py --live 309 312
```

Use the last command for already served rooms only. The offline check verifies pinned files, mount receipts, complete JSONL lines, clocks, worker identity and status paths. A missing port is independent of an offline result. Shared 155 geometry lives under `Art/_incoming/astraArt18/fitting`. Derivative rooms are `rain82clothNNN`. Keep shared GLB hard links immutable.

| Version | Role | Evidence relative to room |
|---|---|---|
| [155](drape155.md) | Requested reference, near-approved mining silhouette. Existing player mixed simulation and action overrides. | `rain82drape155`, port 18956 |
| 294 | Earlier shared control. | `survey294/status.html` |
| 307 | Sleeve and skirt comparison control. | `survey307/status.html`, `loads307/index.html`, `pairedFaces/status.html` |
| 309 | Control for 313 through 315, port 19109. | `survey309/status.html`, `lower289/index.html`, `wrap309/status.html` |
| 312 | Root translation experiment only, port 19112. No adoption. | `cycle312/status.html`, `comparison.json` inside that job |

Read [the shared review procedure](../../../.agents/skills/gravity-drape-review/SKILL.md#multi-action-priority). Report measured, screened, visually accepted, failed, deferred and untested action counts separately. Prioritize broad improvements. If errors trade places, record the regression and continue elsewhere. Never narrow the scene, reduce the movement or give a named clip different cloth constants.

## Evidence and next decision

- The broad surveys compare 159 actions and 5,935 scheduled samples. Run `python -B tools/acg-character/confirm309.py` after the first full record. It cross-checks the matching subset and mounted cuts. Only 309 adds 45 individual lower panels, thigh contacts and five three-view samples per clip. Check the waist cord diameter separately. Rendered samples cannot establish continuous clearance, softness, 30 Hz playback or full acceptance.
- The completed 307 to 309 pair covers 11 actions and 309 poses. Lower-panel reversals stayed at seven. Opposed faces fell from 20 to one. Five clips became eight with both counts zero. Single axe front, hammer dash and hammer front still failed this screen. Fourteen matched poses preserved outer vertices and pins with zero sampled thigh hits. Hammer dash step 12 had a red lining error increase from 0.07246 to 0.08259 mm despite unchanged group maxima. Width deviation still reached 38.57 mm. See [the detailed comparison](cloth253.md#mounted-lining-candidate-309).
- Check `confirm_wrap309.py` separately. The historical endpoint schedule includes 53 extra intervals under one microsecond. A live tick may cross the boundary earlier or later. The 309 wrap archive covers five actions and 175 poses. Run step 23 moved left sleeve vertex 2295 by 226.46 mm in world space. Raw elbow and wrist displacements were 45.9 and 44.3 mm. Support rotation and body corrections remain unmeasured in that comparison. No velocity conclusion follows from the retained fabric object.
- `rig309.py` measured the input rig before fitting. Thirty actions moved a sampled joint over 350 mm at wrap. Only 16 had large root translations. 312 shifts previous world positions, support targets and contact history by the transformed first-minus-last root translation. It preserves velocity and does not alter the skeleton. The cutoff belongs to this fitted player. Test seeks, true teleports and remounts independently.
- The 312 pair includes all 16 travelling cases and running as a control, 443 poses per version. Each adjacent pair is 309 then 312. Compare the same phase before and after wrap, subtract root travel once and inspect both sets of images. Check individual new entries, sleeve and skirt contacts, longitudinal and transverse errors, gauge and trajectory continuity. `comparison.json` contains both regressions and contact changes. The old 309 wrap report uses raw world motion. Do not compare the two displacement columns directly. If coverage does not improve, retain 309 and leave 312 aside.
- First 312 pair only, dodge miss. After subtracting root travel, peak sleeve motion at wrap fell from 276.65 to 46.08 mm. Neither version showed an arm or thigh hit in the three compared ticks. The candidate still introduced local sleeve reversals and opposed faces. Worst single-piece increases reached 0.1911 mm in inner length and 10.82 mm in inner width. Treat this as a tradeoff, not approval. Read the live comparison for subsequent results.
- First inspect active or terminal records. Replay the shared defect with the widest impact, using the current dressed player and matching isolated views. Preserve clean controls. A failed or incomplete report warrants checking the raw data and surviving process tree before rerunning anything.

## What worked and what failed

| Evidence | Transferable decision |
|---|---|
| [156](cloth156.md), [160](cloth160.md), [164–165](cloth165.md), [169](cloth169.md) | Fixed tip positions and stronger width projection can stiffen the panel or move the crease. Check bending, swing and area through strike, hold and recovery. |
| [171–173](cloth173.md), [179–181](cloth181.md), [182–184](cloth183.md) | Preserve winding from the original cut. Matching paired distances can hide a turned lining. Couple yarn, area and contact constraints and check the final triangles. |
| [185–186](cloth186.md), [193](cloth193.md), [196](cloth196.md), [197](cloth197.md) | Shared seam nodes, released free edges and stable contact ordering matter. Keep surface reconstruction separate from inertial state. The inferred support boundary is a modeling assumption. |
| [199](cloth199.md), [205](cloth205.md), [206](cloth206.md), [223](cloth223.md) | Replay disagreement invalidates a benchmark. Compare both signed strain directions per face, not just a combined score. Area weights, moving supports and shared hem mass must conserve momentum. |
| [228–231](cloth231.md), [232–235](cloth235.md), [242](cloth242.md) | Integrate soft assemblies and straps once. Follow the moving ring and pin both strap ends. Recheck with and without the pack. Hair and rigid ornaments remain separate. |
| [253–288](cloth253.md#binding-bending-272-through-283) | Binding reactions and seam pressure improved selected bow frames but the peak moved to an earlier elbow bend. More projection iterations can switch the contact branch and harm swimming. Compare every frame. |
| [289–307](cloth253.md#detailed-lower-layers-through-294) | Keep waist pins and cumulative paths. Apply coupled shear and bending before seam closure. Check hidden thighs on both walls. Removing knee lift produced 152 thigh hits on pickup step 9. A retry identical to its control adds no value. |
| [309–311](cloth253.md#broad-review-of-lining-orientation) | The 309 lining projection preserves the outer surface and rotates offsets at fixed thickness. Partial sliding changed no peak in eight actions and worsened bow cone step 16. Local sleeve projection introduced opposed faces on hammer sweep 3 and 14, blowgun 17, bow arc 18 and cannon cone 32. Leave 310 and 311 rejected. |

Defer deep pickup, compressed pinned pennant and prayer slip, and repeated elbow parameter sweeps. The first-row width reductions of 35.81 and 16.47 mm were measured at matching skinned pins. Free-panel tension cannot undo a pinned span. Reopen only with a different mechanism or explicit user priority. Keep [the experiment ledger](cloth253.md#deferred-cases-and-review-priority) as historical evidence.

## Operations

- Check job-local `status.html`, `progress.log`, `failure.txt`, `complete.json` and `clips.jsonl`. Only a fully verified receipt certifies measurement completion. A surviving child, stale heartbeat or brief timeout is not permission to relaunch. Reuse the existing Chrome CDP session. The study used port 19383. Verify its identity before use.
- After explicit resumption, use `cloth309.py --serve` or `cloth312.py --serve` only on an unused port with the staged files present. Use a hidden background worker. Verify both model and player before editing. The 309 and 312 capture scripts depend on the specific earlier rooms recorded in their imports. Never overwrite an occupied output.
- Use `node tools/acg-character/test_cycle312.cjs Art/_incoming/astraArt18/fitting/rain82cloth312/studio.js` for the 159 root paths and 16 rotated offsets. The synthetic chain test covers 256 states. Use `test_loft309.cjs` with the fitting root for the original 9,348 sleeve allowance targets. Neither test proves mounted dynamics.
- Retain measurement receipts, failed trials, probes, control captures and reproducible sources. Use temporary directories for transient players. Remove redundant exports only after comparing every record with the durable archive. Remove obsolete launch copies only after dependency and process checks. Never delete by version range or modify a hard-linked file in place.
