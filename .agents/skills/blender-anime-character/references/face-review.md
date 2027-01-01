# Staged character and face review

Use this for an authorized revision. Preserve the [sheet workflow](sheet-review.md) and the requested baseline. A review or question alone calls for findings. For independent creation, follow [art isolation](../../../../docs/pipeline/characters/static-fitting.md#independent-art) before accessing prior work.

## Scope and order

1. Record the requested roles, exclusions, exact parents, stop condition and protected features. If agents are requested sequentially, finish one role before assigning the next. Use one model writer and separate evidence folders. Accept reviews only for the matching candidate hash. A later single-role correction freezes the other roles.
2. For a full staged refinement, establish multiview identity, then face, hair, proportions, each garment's fit on the body, each garment's construction and appearance, then expressions. For a local repair run the affected stage and its dependent checks. Keep any explicitly requested order.
3. At every stage capture the **front first**. Compare at display size and inspect the exposed support. When identity and protected features hold, review both obliques, both true profiles, back, crown, high and low views and angles between sheet poses. Restore hair, gear and default clothing. A failure returns to the owning stage. Repeat front and rotation after the fix.
4. Save the matched before/after views, settings, worst angle, reason to accept or revise and outstanding gaps. A camera script or assignment log alone cannot establish a visual decision. Keep uncertain or unobserved sides labeled.

For a full pass, separate dressed height from anatomical proportions. Measure widths and centerlines on the exposed body at fixed joint-relative heights. Test the strongest bends and adjacent frames for volume loss and inverted faces, even if static contours match. Check both fitted and uncovered states. Hold the approved pose when front and rear drawings disagree. Follow the [root checks](targeted-repairs.md#hair-and-insignia) and [garment checks](targeted-repairs.md#garment-contact) before expressions.

## Registration and stopping rule

- Use approved front and multiview sheets only. Keep key art out of the comparison. If only an archived approved panel survives, preserve its digest, crop, original coordinates and display scale. Clearly distinguish it from a newly recovered source.
- Freeze orthographic scale, yaw, pitch, lighting, expression and crop per view. Register by the visible near eye and chin using a single similarity transform. Record unaligned model coordinates as well as projected errors. Estimate head yaw separately from shoulders. Keep both comparisons when they differ.
- Once the likeness reads correctly, prefer a natural turn over closing the last pixel gap. Check off-sheet angles for flattened relief, silhouette notches, fixed highlights, detached markings and changes in occlusion. Stop if a closer match in one view would damage a protected view or carve a ridge into a transition. Record the remaining error.

## Isolate a horizontal band

Start with the head skin alone. Hide hair, eyes, mouth pieces, ornaments and markings. Compare the same pose with normals rebuilt from triangle areas, authored GLB normals, unlit color, neutral clay, reversed key, grazing light and the project's approved shader. Repeat on the assembled character.

| Where the band survives | Next check |
|---|---|
| Recomputed geometry and authored normals | Inspect long sections across the cheek, mouth support, jaw and temple. Local residuals and intact topology can miss a broad wave. |
| Authored normals only | Check split normals, seam ownership, interpolation and morph normal changes before moving vertices. |
| Unlit color or one material pass | Check baked light, vertex color and shader thresholds. Compare the same triangle and barycentric point under changing light. |
| Mounted parts or a pose only | Hide one owner at a time. Inspect contact, layer order, control deltas and transitions into and out of that pose. |

Use [face_band_scan.py](../../../../tools/acg-character/face_band_scan.py) with Python 3.11+, NumPy and SciPy. Run from the repository root on the original and candidate with the same box. The following coordinates reproduce one [Roen case](../../../../docs/pipeline/characters/duo-face-review.md#roen). Recalibrate every other head.

```sh
python -B tools/acg-character/face_band_scan.py model.glb --node "Fitting surface" --y 1543 1567 --z 16 80
python -B tools/acg-character/face_band_scan.py model.glb --node "Fitting surface" --y 1596 1617 --z 16 56
```

- Supply a single indexed, uncompressed skin primitive in mesh-local metres, +Y up, +Z forward. Center the head on X = 0. Bounds are millimetres. Ensure both outer X surfaces are skin throughout the box and filter margins. Avoid neck, hair, cavities and unrelated geometry. The tool skips scene transforms, rigging and material evaluation. It reads the base plus explicit targets such as `--weight JawWidth -1`. Posed approval still needs evaluated geometry.
- At fixed depth Z, descend in Y. Compute normal elevation in degrees as `asin(n_y)`. Measure the largest rise above the running minimum in each column. Compare raw and vertically smoothed peaks, median, P90 and affected width on both sides. Defaults are a 0.25 mm grid and 1 mm Gaussian sigma. Use `--sigma 0` for raw columns. A flat result applies only to the sampled area. This measure has no universal passing threshold.
- For a broad ridge, taper a local curvature correction across its full width. A cotangent Laplacian with mass-weighted bending energy and stronger positional constraints near protected features can preserve the form. Lock the neck and test the jaw underside before accepting. A global smoothing pass can move the neck and erase the nose. Recompute and blend shading normals only where needed. Re-seat brows and cheek marks on the new support in depth, keeping their front coordinates.
- Follow [patch protections](targeted-repairs.md#face). Inspect changed peak vertices, their one-ring neighbors and long sections separately. Measure actual vertex displacement independently of fit residuals. Check triangle orientation, open seams, degeneracy and hard folds on the reopened mesh.

## Ears, smile and expression transitions

- Move the helix, antihelix, concha and lobe together when correcting placement. Check root embedding, relief, side hair, ear accessories and jaw clearance from above and below. Keep existing ear shape and local expression offsets unless explicitly changing them.
- Separate mouth-corner location, visible span and end-to-end distance. Adjust depth along the cheek with a tapered support area. Preserve frontal opening and smile. Rotate through disappearance of the far corner. Do not lengthen the profile by stretching a line over the skin.
- Check the lip wall, cavity, incisors and tongue separately. Exercise neutral, smile, open, closed, each vowel, half and full blink, unilateral wink, mixed speech and blink, control extremes and reset. Sample neighboring frames and intermediate weights. Recheck both directions at high resolution. Count teeth or tongue outside the lip boundary, skin inside the opening, split tooth edges, closed-eye whites and missing irises.
- Inspect suspect pixels in the decoded movie and a same-weight redraw. A tiny isolated sample inside the mouth can be aliasing. Verify with a larger crop and record the frame index, time and finding. Check far-eye visibility with and without the fringe through adjacent angles. For apparent flicker, verify surface identity and occlusion before changing color.
- Reopen the BLEND and GLB independently. Verify each edited base, shape key and protected delta, skin weights, topology, clip channels, bindings, packed resources and control reset. Compare evaluated vertices at matched weights. Record numerical tolerance, coordinate system, units, changed owners and coverage.

## Playback evidence

Follow [full-speed playback](motion-preview.md) and the [project review](quality-gate.md#playback-and-layers). Use matching final media for dialogue, moving light and game-view actions. Keep real clip IDs, timing, root travel and actual transition events. Compare the same timestamps and include the complete roll and recovery when in scope.

1. Verify hashes, full decode, timestamps and expected frame counts. Then play every clip to its end at 1×, logging elapsed time, submitted and presented frames, reported drops, stalls and errors. Preserve failed runs. Pause competing renders before a native-size short retry and full replay.
2. For software readback, compare each full-resolution buffer and record lateness beyond one frame interval separately from drops. A correct late frame can still cause a visible hitch. Keep browser, software, engine and human evidence distinct.
3. Set `watched_1x` only from a genuine uninterrupted human viewing of the exact clips at original speed with reviewer and observations. Keep the form locked on loss, interruption, tab hiding, unsupported quality counters or stale media. Preserve a reported failure. Automated replay, screenshots and full decoding leave the manual verdict pending.
4. Bind [each role's portable packet](../../character-model-delivery/SKILL.md#portable-face-packets) to the final model pair. Rebuild dependent evidence after any model change. Keep static look and motion outcomes separate. Do not fill unmeasured body, wrist or grip counts with zeros. Scope a conclusion to the formats, controls, versions and playback actually checked.
