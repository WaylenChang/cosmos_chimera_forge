# Animation test laboratory

Run `python -B tools/acg-character/animation_lab.py` from the repository root. Use [C153](../../../docs/pipeline/characters/release-C153.md) for subsequent Amemori fitting work. Keep its C150 model input and AG-03 equipment. Keep the original loopback origin on port 19829. The launcher requires both local Releases, the verified AG-03 R1 Micro archive at `.local/ag03lab/gear.zip` and `.local/ag03lab/package/meshopt_decoder.js`. It rebuilds the derived actor if missing. Preserve the pose cache and browser selections. The sleeve texture uses the C150 artwork and equipment alignment remains provisional. Open [the laboratory](http://127.0.0.1:19829/?lab) or [dual flurry](http://127.0.0.1:19829/?wheel). The original 828C room on 19828 remains pinned. The lab needs the local Release and room dependencies listed in [release828](../../../docs/pipeline/characters/release828.md).

## Compact action icons

The lab overlays the shared 810F icon regions from `tools/character-room/room.js` through `with_compact_icons` at staging time. The pinned 828C release retains its own playback code and presets. For the extended 815 actions, movement icons use travel direction. Attacks use the sweep or rising blow from `motion815_pack.py`. Verify 35 × 34 px buttons, the action and combo SVG pairs, shield offhands and movement marks on both wide and narrow screens after staging.

## Review

Use the mounted actions and [manual mark workflow](../../../.agents/skills/character-room-review/SKILL.md#animation-lab). A film can have multiple actions with independent ranges. Each action can have several films, one preferred film and a separate skeleton selection. Preserve the browser origin, reclassifications and exclusions across upgrades. Recommendations never select a clip.

Compare synchronized playback, single steps and orbitable poses. Inspect the actual actor, equipment, timing and continuity. Distinguish video-only references from skeleton candidates. Verify local tracks before enabling equipment and finger controls.

## Motion selection and trimming

The laboratory clones the mounted controls' SVG and fold paths. It keeps separate fold preferences. Stars in the tree identify saved picks. Hover a star-marked button to see the selected reference and time bounds. Search and progress filters apply to the mounted action IDs.

Intervals are local to one action and source pair. The dropdown shows annotated windows, energy-based proposals and full playback. Drag the two gold endpoints or use the bracket buttons. The reset button beside the dropdown restores the suggested interval. Editing a saved choice updates its exported range. Draft bounds survive switching away or reloading. Only enable a local timeline when a corresponding local clip is available.

Run analyze.py after focus.py to refresh the motion proposals and detail tracks. Energy uses actor-region frame differences and visible joint displacement. Motion peaks do not identify attack semantics. Reviewed windows and phase-specific defaults take precedence. Inspect each suggestion for the correct actor, action and camera continuity.

For the reviewed source frames, equipment.py records visible blade axes and shield spans in image space. These are manual annotations. Hand candidates use MediaPipe Hands near the measured wrist. Only reviewed seeds and short optical-flow tracks passing return and body checks are displayed. Clicking the detail counts seeks to the next annotated frame. Finger results are estimates, especially for curled hands. Treat new crops, edits or frame timing as new sources and review annotations again. Detail availability does not increase the body score.

## Evidence and recovery

The December 29 local fill completed 143 of 143 sources. The additional download and recognition runs finished 21 of 21 each. Check `.local/pose-lab/detail-fill-1/status.json` and `.local/pose-lab/youtube/{download,recognize,ready}.json`. Verify each usable track and interval. Completion counts do not measure visibility or correctness.

The local analysis cache lives in `.local/pose-lab`. The catalog records the title, GameWith article, instructional video URL, rounded readable percentage, duration and count of large visual changes. Keep the source attribution with the review. The source URL belongs to the article publisher. Do not package the analysis cache with a game build.

The local video is silent. The pose view plots image-space measurements at the nearest presentation timestamp, approximately 15 samples per second. It retains screen-space scale, camera motion and orientation. It cannot recover camera extrinsics, weapon trajectories or an unambiguous 3D facing. Low scores and missed detections leave gaps. Armor, distant subjects, target switches, occlusion and fast turns can cause wrong joints or wrong actor assignments.

A readable sample has at least eight points above the display cutoff (MediaPipe visibility 0.45 or RTMPose response 0.30). The metrics are screening heuristics. An abrupt thumbnail change can be a flash, and an edit may escape detection. In the initial run 5,310 of 9,378 samples met the cutoff across 98 distinct videos. 54 clips reached 50% and 23 reached 80%. All 98 silent video hashes and paired timestamps were checked. The two aerial dual blade examples had 22/106 and 22/54 readable samples. Review the timing alongside the alternate focus strike.

## Expanded collection

The 143 distinct silent pairs include 45 additions, of which 32 reached 80% across the whole clip. The combined collection has 7,867 readable samples out of 12,679. The optional seventh element in a source record contains the game, review note, attack window in seconds and readable / total sample counts for that window. The audit counts timestamps from the start inclusive to the end exclusive. Twelve clips have review windows. Use the loop button beside the note to preview only the attack. This leaves previously saved bounds intact. Use the bracket controls to change saved bounds.

For dual flurry the first comparison is a lateral flip with two blades (nio42, 10/12 during the attack). A forward flip and a spinning dive have different axes. Review each separately. The focus pass interpolates only the search crop and angle, then transforms per-frame measurements back to video coordinates. It never fills missing joints by interpolation. Two older Wilds clips often tracked the monster. Their restricted scores are 2/106 and 0/54 across the full clips. The original measurements remain available under the comparison toggle and are excluded from the new counts.

## Rebuild

For a missing cache use Python 3.11, FFmpeg and FFprobe on PATH. The existing local environment is `.local/pose-lab/env`. Its primary packages are mediapipe 0.10.21, opencv-contrib-python 4.11.0.86, numpy 1.26.4, onnxruntime, rtmlib 0.0.16, tqdm and requests. The capture scripts use pinned model hashes. Run from the root with the environment active.

```powershell
python -B tools/character-room/animation-lab/capture.py
python -B tools/character-room/animation-lab/recover.py
python -B tools/character-room/animation-lab/focus.py
python -B tools/character-room/animation-lab/analyze.py
python -B tools/character-room/animation-lab/audit.py
node tools/character-room/animation-lab/check.cjs .local/pose-lab/rows.json
```

The first two commands also accept selected source keys. Use new keys if source videos change. The audit verifies a unique silent stream, hash, monotonic timestamps and duration for each pair, then refreshes catalog statistics. The final command checks the captured public choice list from the mounted room, including per-action candidate counts. Recheck against the mounted version after any changes to the action picker.

## Noncommercial model comparison

In the library, choose a source from the noncommercial comparison group. A keeps the original measurements. B runs the [RTMW-l* 384 × 288 checkpoint](https://github.com/Tau-J/rtmlib#readme) on the reviewed crop and a mirrored view. The time, camera, playback speed and saved cut are shared. The selector is for inspection only and does not change the release or the export format. On three clips the equipment menu also offers [CoTracker3](https://github.com/facebookresearch/co-tracker/tree/82e02e8029753ad4ef13cf06be7f4fc5facdda4d). Its [noncommercial license](https://github.com/facebookresearch/co-tracker/blob/82e02e8029753ad4ef13cf06be7f4fc5facdda4d/LICENSE.md) and individual dependency terms apply. Keep this study separate from distribution and production animation.

A and B both report samples with at least eight visible body points. The raw model scores are not comparable. B rejects joint pairs with over 8% crop-height disagreement and uses two separate response floors. Fingers require agreement on all 21 points. These cutoffs are screening heuristics. An occluded wrist can be estimated in both views and still be wrong. Check each overlay in the player. Grip counts use the nearest visible wrist within 12 pixels of an annotated grip after scaling to 400 × 225. They cannot verify hand identity. CoTracker3 follows manually seeded visible endpoints. Where independent annotations exist, samples with either endpoint over 9 pixels away at that scale are dropped. The greatsword has no additional endpoint check.

The trial used local CPU inference. Rebuild with the matching source files in the existing cache. The first and second commands below use the laboratory environment. The third uses Python 3.11 with NumPy and PyTorch CPU. The tracker expects a clean checkout at the revision above in `.local/pose-lab/ct3src` and the [official offline checkpoint](https://huggingface.co/facebook/cotracker3/blob/main/scaled_offline.pth) in `.local/pose-lab/scaled_offline.pth`. Checkpoint hashes are pinned in the scripts. The report is `.local/pose-lab/trial-report.json`. Rebuild after replacing the underlying measurements.

```powershell
.local/pose-lab/env/Scripts/python.exe -B tools/character-room/animation-lab/wholebody_trial.py
.local/pose-lab/env/Scripts/python.exe -B tools/character-room/animation-lab/point_trial.py --prepare
python -B tools/character-room/animation-lab/point_trial.py
python -B tools/character-room/animation-lab/publish_trial.py
node tools/character-room/animation-lab/check.cjs .local/pose-lab/rows.json
```

## Six-way screen-space evaluation

Choose the noncommercial comparison group in the clip library. On the nine reviewed sources the buttons A–F keep the playhead and cut unchanged. Open the comparison table to locate the next reference, isolated jump or repaired sample. The first count follows the current cut. Other columns describe the entire source. The JSON report also includes the curated attack window where available. No method switch changes the selected production motion.

* C and D use the [ViTPose++-L and DWPose-L exports listed by RTMLib](https://github.com/Tau-J/rtmlib#readme). See `method_trials.py` for the exact URLs, ONNX digests, crop transform, response floors and mirrored agreement. The two models share B's actor boxes and timestamp grid. A can have a different crop and estimator. Compare pipelines, not raw confidence scores.
* E keeps one observed point in a cluster of at least two agreeing pipelines at the same joint index. It can preserve a shared error. Hands need additional cluster agreement. F fills only short E gaps using native-rate bidirectional Lucas–Kanade flow. Both bracketing anchors must be within 201 ms of the sample. The two traces must agree within 12 pixels at 800 × 450 and a per-frame estimate must lie within 16 pixels. Purple rings show repairs. Neither method generates missing fingers or weapons.
* The approximate head, wrist and ankle references in `pose_marks.py` were read from a small sample of original frames. Count distinct predictions within 12 pixels at 400 × 225, ignoring left/right identity. Unmarked points are unscored. Missing predictions at marked locations count as misses. Grip proximity is a separate check. Fingers, weapon axes and handedness have no accuracy score here.
* An isolated jump is a visible joint that moves more than 25 pixels from both neighbours while they are within 18 pixels of each other, at 400 × 225. The denominator counts eligible three-sample windows per joint for the head and 12 limb points. A genuine fast movement can trigger this check. Omissions can lower it.
* The pooled counts weight longer clips more heavily. The short `m59_11` overlaps `m59_6` and is retained for playback only. Neither Wilds clip has reliable manual landmarks. Use the overlay to check subject identity before interpreting coverage.

After the A/B build, run from the repository root with the same cached sources. The CPU comparison writes `.local/pose-lab/comparison-report.json` and updates the local tracks. Preserve the inputs when reproducing results. Model terms and source rights require separate review before redistribution.

```powershell
.local/pose-lab/env/Scripts/python.exe -B tools/character-room/animation-lab/method_trials.py
.local/pose-lab/env/Scripts/python.exe -B tools/character-room/animation-lab/compare_methods.py
node tools/character-room/animation-lab/check.cjs .local/pose-lab/rows.json --all-methods
```

## Orbitable body pose

The right pane opens in 3D. Drag to orbit, use the wheel to zoom, select a camera preset or double-click to reset. With focus on the viewer use arrows, +/− and Home. Switching 2D and 3D shares the same playhead, clip boundaries and pose source. On first load, trial clips start with B and other clips use A. A–F compare the 2D inputs to one shared lifting model. Their comparison table still reports 2D measurements.

The local Python CPU pass uses [MotionBERT-Lite](https://github.com/Walter0807/MotionBERT) with the [published H36M checkpoint](https://huggingface.co/walterzhu/MotionBERT/tree/main/checkpoint/pose3d/FT_MB_lite_MB_ft_h36m_global_lite). It checks the model digest and source movie, maps screen joints to H36M, constructs virtual spine and head references, infers both mirrored inputs and averages their predictions after undoing the reflection. Clips longer than 243 samples use overlapping windows. Each skeleton uses clip-median segment lengths and a fixed pelvis. The camera-relative depth is ambiguous in monocular footage. Scale is relative. There is no camera localization, world-space travel or hand or equipment depth. A reliable silhouette and fore/aft ordering need visual checks. No production character poses or saved selections change.

Cache field `pose3d.layers[method][sample]` follows the exact 2D time grid. An entry is null or [support flag, joint support bit mask, 51 XYZ values in H36M order]. Coordinates are right, down and away. The viewer changes the signs of Y and Z. Green samples have at least eight of the 13 main body landmarks including shoulder and hip evidence. Purple samples have at least four and are bracketed by supported poses within two samples on each side. Orange samples have no displayed 3D pose. Missing input coordinates are filled for temporal inference with zero confidence. The coverage count measures evidence, not accuracy.

Rebuild after changing the 2D tracks. Use Python with CPU PyTorch, NumPy, requests and FFprobe on PATH. Supply clip keys to limit inference.

```powershell
python -B tools/character-room/animation-lab/lift_pose.py
node tools/character-room/animation-lab/check.cjs .local/pose-lab/rows.json --all-methods --3d
```

## Direct RGB pose trial

The nine trial movies also offer two independent RGB methods. The 2D toolbar and film overlay describe A–F. Choosing an A–F button returns the viewer to MotionBERT with that input. The 3D toolbar compares its output with RTMW3D-X and MediaPipe at the same timestamp and camera angle. The counts include bridged poses. Direct RGB results use no gap filling. The finger button seeks across the full movie and centres the camera on the estimated wrist. Double-click for the full body.

The [RTMW3D project](https://github.com/open-mmlab/mmpose/tree/main/projects/rtmpose3d) provides the SimCC conventions. This CPU pass uses the digest-pinned [ONNX conversion](https://huggingface.co/Soykaf/RTMW3D-x), a mirrored agreement check, and a weak-perspective torso scale estimate. The MediaPipe pass uses the existing [Pose Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker) world landmarks on independent frames. Both use the reviewed crops, undo in-plane rotation, normalize bone lengths over the clip and place the pelvis at the origin. Each RTMW hand is an optional fourth sample element containing [wrist index, 21 XYZ triples flattened relative to the wrist]. Finger poses are exploratory. There is no weapon reconstruction or grip validation.

Run with the existing laboratory environment after the six-way comparison and 3D lifting pass. The script stores raw outputs per clip in the local cache. Use --publish-only to re-evaluate these without another inference run.

```powershell
.local/pose-lab/env/Scripts/python.exe -B tools/character-room/animation-lab/direct_pose.py
node tools/character-room/animation-lab/check.cjs .local/pose-lab/rows.json --all-methods --3d --direct3d
```

The JSON report compares MotionBERT with B input, RTMW3D-X and MediaPipe. It excludes m59_11 from pooled totals. The marks metric reprojects the final skeleton using a scale and translation fit to that pipeline's own available shoulders, elbows, hips and knees. The head, wrists and ankles are tested against the same 12-pixel reference tolerance. Missing poses count as misses. This can reveal image-plane mismatches but cannot verify depth. Depth jumps count eligible visible joint triplets with a centre Z excursion over 0.15 normalized body heights on both sides and endpoint separation under 0.08. Real movements and uneven coverage affect this diagnostic.

## Colab wheel comparison

The local packer in `colab/pack.py` writes `.local/pose-lab/Wheel3D.ipynb` and `WheelClips.zip`. Invoke it with the lab Python environment. It uses nio42, nio5 and m59_6, retaining the source hashes and 221 sample timestamps. No Drive mount or licensed weights are included. The notebook needs a user-authorized Colab GPU runtime. Execute setup and either available model, then export the completed records as WheelResults.json. The Colab VM holds ephemeral files. Export before disconnecting.

* GVHMR uses the reviewed actor boxes, upstream HMR2, ViTPose and SimpleVO, with SMPL-X neutral joints in camera and world space. Inputs at 59.94 Hz are decimated by two before recovery. Camera poses use a fixed pelvis. World poses retain translation relative to the first pelvis in normalized body heights. Camera motion, airborne translation and foot contact require inspection. The renderer does not load the SMPL mesh.
* SAM 3D Body uses the DINOv3 checkpoint and MHR on reviewed, roll-corrected crops. The runner restores the camera axes and exports relative wrist chains. These 3D values and projected bounds are model estimates. Neither model identifies weapons or shields.
* The model buttons stay disabled until import. Use the Colab GPU row on any study clip in the 19829 room. The JSON is checked for the source digest, exact timestamps, pinned revision, topology and coordinate ranges. The browser stores the results locally at that origin. These structural checks do not authenticate the producer or measure accuracy. Keep the original JSON.
* Run `node tools/character-room/animation-lab/colab/check_import.cjs` for isolated format tests. Do not count a notebook build, offline clip decode or test fixture as a GPU result.

## Duel practice

Open the crossed-swords tab or [start a duel](http://127.0.0.1:19829/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=atk_sword_2h_sweep_r#duel). The room composes `duel.js` into its staged controls. Rebuild the stage after source changes. Both fighters use independent clones and mixers of the mounted rig with AG-03 sword and shield. The tinted opponent closes distance and alternates attack timing. Fixed timing and stationary practice are available in the mode selector.

Move with WASD and chain J, J, J, K. Space rolls backward or along the movement input. L opens a 220 ms parry. A successful parry allows a J counter for 950 ms. P starts or pauses, R resets and Escape returns. Range, lateral separation and simulation time determine impacts at 120 Hz. Blade trails follow the hand pose. The duel does not validate mesh contact, cloth simulation or production combat balance.

Run `node --test tools/character-room/animation-lab/test_duel.cjs tools/character-room/animation-lab/test_marks.cjs` for regression coverage.
