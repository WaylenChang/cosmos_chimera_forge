# Human deformation

<a id="&#26657;&#28310;&#33287;&#23450;&#20301;"></a>
## Controlled comparison

For every role compare uncovered skin in identical pose, view, light and time, including covered regions. Match scale, anatomical axes and intent. Simple clothing gives no advantage in this test. Separate a static joint sweep, baked GLB playback, then playback with grip IK, wrist constraints and avoidance enabled one at a time. Keep contact and support controls. A failure before the viewer implicates the asset. A failure introduced during playback needs stage-by-stage replay.

Run from the repository root on fresh output paths.

```powershell
python -B tools/acg-character/human_deformation.py main.glb main.json
python -B tools/acg-character/human_deformation.py lod.glb lod.json
python -B tools/acg-character/arm_sections.py --dense --out sections main.glb lod.glb
```

Check joint centers, local and parent axes, skin weights, UV splits, end caps and seams. Three-point flexion is unsigned with straight at zero. Calibrate character-specific limits before using --limits. Examine hyperextension, lateral bend and axial roll separately. Inspect all 46 arm contours, missing stations, minimum area relative to bind, minor axis, nonplanarity and silhouette at the same key. Measure knees separately. Section area alone cannot establish anatomical quality.

<a id="&#20381;&#26681;&#22240;&#20462;&#27491;"></a>
## Diagnose before correction

- Tube-like bend. Check weight spread, supporting loops and volume at the joint. Compare flexion with unchanged endpoints before tuning corrective shapes. Distribute rotation across partial-angle helpers. Preserve elbow point, patella, condyles and compressed inner crease. Inspect the entire tangent arc in deep flexion, including upper rings before the nominal elbow. Recompute normals and check both outfits.
- Shoulder collapse. Plot slice centers, signed progression along the limb, spacing, radius and adjacent normals. Reorder inverted sections and unwrap twist over time. Adjacent principal angles can choose opposite branches. Split swing and twist along the anatomical axis and carry a continuous branch across rotations. A per-pose shortest arc can flip in sequence. Check helper bones after IK and check both sides independently.
- Inward elbow. In chest space measure shoulder, elbow and wrist against the torso. Search outward and downward elbow poles while preserving both grip stations. Verify roll, helper volumes, wrist limits and fingertip clearance. Blend toward the first solved pose while equipment is hidden. Warm-start from the previous valid solve, reset on seek or incompatible clip, and retest at first visibility. Tiny endpoint error cannot establish surface clearance.
- Stiff hands. Measure local rotations relative to bind, peak flexion, excursion, lag, neighboring digit synchrony and skinned fingertips. A channel, a peak angle or a bone count cannot prove natural movement. Use wrist motion relative to the shoulder for free-hand response. Vary digit and joint timing, thumb opposition and relaxation. Protect pointing, gripping, release and contact events. Report untouched clips.
- Human reference. Use actor metadata and verified BVH hashes. Solve world transforms in recorded channel order. Align cycles using foot exchanges, compare support, flight, trunk opposition, shoulder yaw, elbow swing and knee poles. Preserve task timing and planted foot orientation during partial correction. Compare adjacent angular steps before and after smoothing. Preserved foot positions can retain old sliding. Label partial adaptations and designed fingers explicitly.

<a id="&#20154;&#39636;&#20132;&#21449;&#27298;&#26597;"></a>
## Body overlap

Allow local compression at bending joints. For vigorous actions, treat penetration between distinct body regions as a failure. Keep natural motion and verify [body self-contact](../../blender-game-motion-extended/SKILL.md#body-self-contact). Record region, time span, depth if measured, spatial extent, visibility, effect at 1x and nearby controls. Retain minor reviewed contacts. Flag visible breakthrough, collapse, large or persistent folding, lost support and unnatural constraints. Leave uncertain severity pending. Never trade reach, cadence, wrist freedom or hand articulation for zero hits. Keep held items under [their own rules](motion-source-coverage.md#held-objects-and-transitions).

Scan actual deformed triangles on both LODs including hidden skin, palms, face and shared-vertex folds. Separate tangency, coplanar contact, strict crossing and containment. Replay original failures and neighbors, loops, cancels and repeated interrupts. Densify near hits from half frames to quarters or eighths and use swept checks for fast motion. Reproduce Float32, shortest-arc SLERP and native channel interpolation. Count positive samples and triangle pairs separately. Neither gives penetration depth. Track newly affected poses and removed contacts by ordered scene, clip, time, region and LOD.

<a id="&#22686;&#37327;&#35079;&#39511;&#33287;&#20941;&#32080;"></a>
## Freeze and retest

Reuse measurements only for proven identical topology, binding, morphs, masks, transforms and test settings. Retest affected interpolation intervals and transitions. Rescan fully after topology or bone changes or unknown impact. Freeze reviewed skin before wardrobe baking. For compatible Fabric16 assets use the following separately per LOD and outfit after calibrating regions and bone names.

```powershell
python -B tools/acg-character/rebake_character_fabric.py input.glb fresh-output
```

Inspect the bake manifest, fixed and free ends, loop seam and hashes. Reopen both outputs and check unrelated channels and body geometry before [full-speed review](motion-preview.md).
