# Amemori 811 · expression and social fitting study

[Open the local room](http://127.0.0.1:19641/) · [810F control](motion810.md) · [Selected Release 326](release326.md)

## Source and scope

Use the embedded rig, ordered registries, icons and quick pairs of `G:/我的雲端硬碟/project/cosmos_chimera_forge/characters_live2d/chr_protagonist_amemori_sumiha/chr_protagonist_amemori_sumiha_live2d_studio_v16_8.html`. The file SHA-256 begins with `f6dca299`. The adjacent JSON reports v16.7. The older inputSchema counts also differ from the actual v16.8 hand menus. [Catalog](../../../Art/_incoming/motion811/catalog.json) is a generated snapshot. The builder verifies it against the pinned HTML. The room runs locally without a Drive request.

The original player, study controls, saved combos, Drive files and adoption pointers remain in place. [Manifest](../../../Art/_incoming/astraArt18/fitting/motion811/811.json) pins the sibling with player `7d6ec5ee` and the identical 810F model `1539d3a3`. The GLB retains its 773 animations, plus the room's separate sleeve exercise on mount. This revision is a local player extension for the Amemori fitting rig. It adds no exported animation or Unity state. The historical Paint verifier reported pre-existing drift in character-viewer.js, tools/static_room.py and the shared room.js and room.css. The Review33 verifier passed. Leave the shared files and historical receipts intact.

## Controls

Open 換裝. The local link starts on the close-up and the original wardrobe. Use the mode selector or chain button to alternate between 臉部表情 and 情境快捷組. Face-only selection preserves the current animation and clock, including weapon playback. Each linked preset pairs the same ID across face and pose and resets the independent arm layers. Use the camera icon to switch between head and full length. The first body selection leaves the introductory close-up. The reset arrow restores the unmodified face and releases the social pose.

- The 20 expressions use the original 20 parameter sets. [Face controls](../../../tools/acg-character/motion811_face.js) modify view-local facial meshes. A masked copy of the skinned facial triangles carries mouth shapes, blush and emotion marks. It shares the actor's skeleton and face fitting controls.
- [Pose controls](../../../tools/acg-character/motion811_pose.js) interpret the 20 poses and a locked standing option on the live idle rig. The poses, arm targets, fingers and timing curves are authored for this 3D body. Preserve the normal mixer restore, shoulder corrections and cloth ticks. The Live2D item IDs, pairs, labels and action durations define the correspondence. The different geometry and joint lengths preclude identical projected poses.
- [Layer controls](../../../tools/acg-character/motion811_social.js) provide 16 actions. Speech toggles an independent mouth cycle and can continue during gestures. Each other action plays once, can be interrupted, and returns to the current stance. Body actions enter the unarmed idle when necessary. Selecting an ordinary clip releases the social body and leaves the facial choice available.
- Each arm has 20 choices including automatic. Four quick pairs plus a reset match the source. Explicit arm choices take priority over the action and pose. Each hand offers 28 selectable finger shapes plus automatic. The dominant side mirrors asymmetric poses and directional gestures retain their screen direction. Ten mouth choices include automatic. Additional settings cover three breathing rhythms, gaze, blinking and small eye movements. No audio is generated.

## Evidence

[Expressions](../../../Art/_incoming/motion811/checks-1798375206128/faces.png) · [Presets](../../../Art/_incoming/motion811/checks-1798375206128/poses.png) · [Actions](../../../Art/_incoming/motion811/checks-1798375206128/actions.png) · [Run log](../../../Art/_incoming/motion811/checks-1798375206128/progress.log)

[Offline checks](../../../tools/acg-character/motion811_contract.cjs) exercise 6,400 face, pose and action selections and 400 paired hand settings. They also check 6,552 target samples for finite positions, normalized rotations and defined finger mappings. The combinations cover state selection. Render coverage is sampled separately.

[Browser checks](../../../tools/acg-character/motion811_check.cjs) use the existing 19383 test session, a fresh tab per run and the normal room controls. The earlier prototype caught an incorrect face mesh count and inherited root redirect. Test corrections included the source hand count and avoiding serialization of an entire actor. Preserve the first receipts. At full-body scale, foreshortening of forward gestures and the distinction between finger shapes need human review. Close contact near cheeks, crossed arms, gloves and the sleeves needs separate continuous checks. No full catalog, all-pairs visual or contact sweep, other role acceptance, export or game integration was attempted.

### Focused recovery

The first [bow](../../../Art/_incoming/motion811/checks-1798375027656/bow2.png) moved the hands into the belt region. Anchoring the palms in the pelvis frame instead of following upper chest pitch brought the wrists forward from z = 97/78 mm to 264/207 mm at the sampled hold. See the corrected [front](../../../Art/_incoming/motion811/checks-1798375136152/bow0.png), [profile](../../../Art/_incoming/motion811/checks-1798375136152/bow2.png) and [bone positions](../../../Art/_incoming/motion811/checks-1798375136152/bow.json). These are projections and joint measurements. They do not bound dressed surface penetration.

### Live rendering

Use the [final run](../../../Art/_incoming/motion811/checks-1798375170366/summary.json) and [raw submissions](../../../Art/_incoming/motion811/checks-1798375170366/timing.json) for the dressed close-up at normal speed, 1160 × 820, DPR 1, with the original pack and cloth. The checker begins after the actor is mounted. A configured 96-step warm-up and natural backlog recovery took 145 observed steps in total. Peak observed warm-up debt was 856 ms. Across 630 intervals in 20.966 s, fresh submissions, body steps and all three worker completions were consecutive at 30.049/s. Observed median, p95 and worst submission gaps were 33.23, 38.54 and 50.38 ms. Debt began at 32.75 ms, peaked at 111.40 ms and ended at 0.05 ms. The separate post-window snapshot caught one subsequent job in flight per lane, with zero reported worker errors. This measures submission and current counters. It does not validate scanout or a drained worker barrier.

Keep the three earlier timing attempts on player `8ede9a7f`. The [first](../../../Art/_incoming/motion811/checks-1798374846374/summary.json) included catch-up, started 252 ms behind and finished in under 20 s. The [second](../../../Art/_incoming/motion811/checks-1798374980203/summary.json) reached 28.067/s with 1.480 s of ending debt. The [third](../../../Art/_incoming/motion811/checks-1798375040659/summary.json) reached 30.041/s. The latter two and the final run wait for recovery before starting the timed interval. No repeated stability claim, equivalence of cloth vertices or performance claim across the social catalog follows from these runs. Next compare real-time switches from the bow through a raised hand and into a weapon action with consecutive submitted geometry and worker counters.

## Recheck

From the repository root, run these commands individually. Use the serve command only when the sibling is offline. The audit expects the dedicated browser session to be available.

~~~powershell
python -B -X utf8 tools/acg-character/motion811_stage.py --verify
python -B -X utf8 tools/acg-character/motion811_stage.py --serve
node tools/acg-character/motion811_contract.cjs
node tools/acg-character/motion811_check.cjs
node tools/acg-character/motion811_check.cjs --rate
~~~

Pass a completed `checks-<timestamp>` folder name to the browser checker to assemble the three review sheets from its screenshots. For a fresh workspace with 810F and its dependencies, verify the parent live first, then use `motion811_stage.py --prepare` once to create and check unchanged hardlinks. Run the builder without arguments to replace only generated files in that new sibling. Use a fresh sibling and port for subsequent revisions.
