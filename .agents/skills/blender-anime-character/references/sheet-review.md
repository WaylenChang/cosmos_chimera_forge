# Review a character against approved sheets

For the coordinator after [independent art is sealed](../../../../docs/pipeline/characters/static-fitting.md#independent-art), or for a scoped revision. Keep the artist's inputs isolated. For static work stop after the visual review. This check does not start fitting, reopen older work or authorize adoption.

## Establish correspondence

1. Record role, revision, approved view IDs and hashes, output hashes, and a short list of features to preserve. Include the character's own left and right, part order and any asymmetric cues. Use the approved front, three-quarter, profile and rear as available. Mark conflicting, concealed or absent details as uncertain. Additional render angles can reveal a defect but cannot supply missing design evidence.
2. Use the [production checks](character-production.md) for the figure and [head alignment](head-and-expressions.md) for a separate face crop. Match yaw, pitch, lens, pose, outfit, visible layers and lighting. Align once per view by uniform scale and translation. Record the landmarks, transform and crop. Keep them fixed across revisions, including close-ups cut from that view. If the target is an alignment landmark, choose unaffected anchors or also inspect it in the locked full view. Never fit each feature to itself.
3. Inspect the reopened export in silhouette, clay, unlit color and [production light](../../../../docs/pipeline/characters/static-fitting.md#character-rendering) as relevant. Compare the sheet, registered overlay and candidate together. Include a prior capture only for an authorized comparison. If the pose, projection or subject cannot be matched, describe the difference visually and leave numerical comparison pending.

## Localize the first mismatch

- Compare bare proportions and dressed silhouettes separately. Hide the suspected occluder at the same pose and check the support and its neighbor. A plausible front can hide an open shoulder seam. Restore the full design at play scale.
- Rotate the face through both obliques to true profiles and inspect high and low views. At a fixed scale check eye corners, iris and lashes with the fringe hidden and restored. A good outline can hide a changed expression.
- For [individual locks](targeted-repairs.md#hair-and-insignia), trace root contact, crossing order and tips. In a section sweep keep width, depth, twist and taper separately editable. Inspect a raised edge without its artwork before changing its shape.

## Choose a construction change

For authorized modeling or revision work, decide which part owns the discrepancy before refining it. Keep unaffected controls, proportions and attachment points fixed.

| Observation | Modeling decision | Countercheck |
|---|---|---|
| Frontal width is right but the oblique jaw is flat | Inspect horizontal sections at cheek, lip and chin. Adjust depth and the transition under the jaw within the allowed patch. | Compare near and far sides, profile and mouth-open jaw. Check that a collar is not hiding the chin. |
| The iris bows only on rotation | Check the centerline against the chord between visible ends. Inspect unlit UVs and the eye surface separately. Adjust the offending projection or curvature only if authorized. | Preserve front eye size, lid closure and far-eye occlusion. Do not force an intentionally curved design flat. |
| The outer hair mass fits but reads as a helmet | Check gaps and staggered roots before adding fine strands. Refine the responsible section depth or path. | Hide the outer layer, then restore it and check both profiles and the crown. |
| The sleeve looks rounded at a bent elbow | Compare uncovered and dressed sections at the same tick. Trace a shared collapse to the joint or weights. For a garment-only fault inspect cut, attachment and fold direction. | Keep the accepted bend and return. Check the straight arm and adjacent seam. |

## Optional mask measurements

Run [compare_sheet_masks.py](../../../../tools/acg-character/compare_sheet_masks.py) from the project root with Python, Pillow and NumPy. Register masks before running it. Use one view and one visible subject per run. Supply equally sized binary grayscale PNGs (white subject, black background). Exclude uncertain pixels with one fixed valid mask (white known). Preserve the original views and mark exclusions before comparing. Keep each diagnostic in a fresh folder outside the sealed files.

```powershell
python -B tools/acg-character/compare_sheet_masks.py qa/sheet.png qa/current.png --before qa/before.png --valid qa/known.png --view front --part jaw --front-face 256 180 380 --out qa/sheets/front-jaw-r2
```

Omit `--before` for a first delivery and `--valid` for fully observed views. Use `--front-face` only on a frontal, filled face mask. Replace the example values with the fixed reference center X, eye Y and chin Y in pixels from the upper left. The optional rows sample 50%, 65%, 75%, 85% and 95% of the distance from eye level to chin. Positive edge errors extend outward. Left/right in the file refer to the image. A clipped, split or uncertain section is unmeasured.

Read `report.json` alongside the maps. In `current.png` and optional `before.png`, cyan is missing and orange is excess. With a prior capture, `change.png` marks fixed pixels in green, new errors in pink and persistent errors in yellow. Purple is excluded everywhere. IoU is intersection divided by union on known pixels. Inspect missing and excess areas separately, including local regressions when total overlap improves. Never average away a failed view or use a score to approve art, infer contact or certify a rig. No external example sets an acceptance threshold.

## Revision order

Use the user's named starting revision for each role. For the [lead sequence](../../../../MEMORY.md#current-review), work from a verified sibling. Compare the untouched baseline again after rebuilding. Capture the exact viewer as well as the exported GLB. Keep the measurement-only audit free of model changes.

| Stage | Repair first | Reject or revisit |
|---|---|---|
| [P0 structure](../../../../docs/pipeline/characters/structure-p0-1229.md) | Trace openings, collar depth, strap supports and missing print from bind geometry through player visibility. Probe both palettes and remounts. | Folding cloth into a masked arm, fitting a band inside skin or forcing a hidden node visible globally. Check the reverse and neckline for stray projected ink. |
| [P1 proportions](../../../../docs/pipeline/characters/portrait-p1-1229.md) | Freeze P0 protections. Check cheek sections, fringe-to-eye spacing, root attachment, shoulder depth and hem height. Separate pack depth from the wearer. | Narrowing the whole head to repair one section, hiding eye whites, introducing a crotch gap or improving the front at the expense of rear volume. |
| [P2 details](../../../../docs/pipeline/characters/detail-p2-1229.md) | Pivot ornaments at the mount. Inspect mouth seams, glove openings, wrist walls, cuff thickness, sole and tread with both palettes and exposed hands. | A clean masked wrist with unmasked intersections, a displaced stud or changed contact during interpolation. Preserve grip and sole support. |

## Registration checks

- Bind reference IDs, decoded RGBA, render digests, player, camera transform, handedness and shot to each view. Use the native resolution. PNG bytes can differ with identical pixels. If framing changes, rerender every slot. Never credit a better camera fit as a shape gain.
- Keep one alpha threshold across slots. Inspect detached pixels, translucent cloth, crop borders, trailing props and occlusion. Test nearby thresholds or a bounded translation separately as sensitivity diagnostics. A dark or white background alone can erase matching foreground colors. Check both backgrounds when recovering a mask.
- Use matched facial landmarks and section widths. Separate the mean landmark displacement from the residual spacing error after removing that displacement. Record units, uncertain points, denominators and inaccessible eyes. Follow a narrow hand or lock by its connected span instead of measuring through an unrelated component. Keep unsupported sections blank.
- Compare all views and local regions, including regressions and newly exposed skin. Distinguish silhouette, interior artwork, visible contact and unmasked intersections. Compare IoU only within a fixed role and registration. Preserve approved design evidence independently from style targets.

## Repair and handoff

Record a numbered mark with the view, part, visible symptom, suspected cause, protected features and comparison image. For a revision change the smallest authorized owner in a sibling, then repeat the failing view, an adjacent view and the full assembly. Recheck dependent evidence only where the inputs changed.

| Change | Evidence to refresh |
|---|---|
| Head or body shape | Recheck proportions, neck join, affected seams and silhouette. For fitted work check binds, weights, morphs and neighboring garments. |
| Facial surface or control | Follow [face protections](targeted-repairs.md#face). Distinguish lids, lashes, pupils, separate lip rims and brows. Check neutral, intermediate, extreme, mixture and reset. In the [mounted room](../../character-room-review/SKILL.md#expressions-and-social-layers) exercise smile with blink, gaze and speech. Trace double application or unexpected suppression by channel. Distinguish exported morphs from texture or shader effects. |
| Hair or garment support | For authorized motion work compare the same pose with and without the cover. Follow the moving root, adjacent strips and tip surfaces through the relevant bend, return and settling. Check only the requested contact pairs. Restore [actual defaults](../../character-room-review/SKILL.md#restore-the-default-outfit). |
| Materials or viewer only | Verify geometry and controls remained unchanged. Check the unlit, exported and mounted appearance separately. Keep engine parity open until tested. |

For an existing [compact review](quality-gate.md), link the diagnostics from the single technical evidence file and record the worst view and neighboring result in the existing notes. Keep defect IDs across retries. Refresh stale evidence and re-prepare when the candidate changes. Keep visual approval, rig tests, playback, Unity and adoption separate. See the [comparison and limits](../../../../docs/pipeline/characters/modeling-comparison.md) for the source evidence.

## Select a revision

- Compare the unchanged control and reopened candidates in randomized order. Keep the key and builder notes away from the reviewer. Save a per-view ranking with ties and blind spots. Keep later refinements outside earlier rankings. If tied, favor preserved controls, attachment, lower contact risk and simpler edits. Reject a visually preferred change that fails a protected constraint.
- For global color, hold lighting and camera fixed. Check front, rear, side, exposed cloth and gear before lifting darks. Compare fixed-region luminance and chroma distributions with local losses visible. Distinguish panel color from cast shadow, normals and occlusion. Label regions confounded by pose. Do not convert these differences to a fidelity percentage.
- Separate a reference for one feature from the parent model. For a hair arc, inspect both profile spans against the reference, then check hidden cores, neighboring locks, headgear, neck and the pack through bends. Preserve blink and speech. Recheck internal pair increases even when the silhouette improves.

## Controlled modeling trials

Use this comparison for a requested A/B/C study. Keep independent art isolated until sealed. A revision starts each branch from a separate, byte-verified copy of the same approved input. Preserve the production player and avoid mixing a new rig, a different shader or a new camera into a shape test. Keep the original as a fourth control. Use only the supplied artwork, project-owned inputs and local tools. Record human input, program versions and rebuild commands.

1. Register the approved sheets once. Record facial landmarks, profile depths, hair roots and silhouette, head-to-shoulder scale, occlusions and asymmetric details. For a portrait pass limit edits to the head, hair, neck and shoulders. Decide what must remain invariant before building.
2. **A · Blender Python**. Edit native geometry with BMesh. Keep named, editable parts and a repeatable export. **B · C++**. Evaluate explicit sections or splines and emit a GLB. Keep the source, parameters and validation results. **C · topology first**. Inspect loops, seams, borders and attachment before shaping. Use a quad control cage where justified, preserve vertex correspondence and test the triangulated result. Use the same budget and subject across branches. Separate method differences from changes to the design.
3. Compare the unoccluded face, then restore the fringe and inspect both sides at 15°, 30°, 45°, 60° and profile, plus high, low and rear views. Protect eyelid closure, pupils, expression, cheek depth and jaw-to-neck continuity. Check separate lock roots, cross-sections, twist, taper, overlap and ornaments. Verify the neck and shoulder seams under motion. Extend to clothing and equipment only for an authorized full-body stage.
4. Reopen the actual exports. Check vertex attributes, winding, morphs, skin, clips, materials, both outfits, pack removal and remount. Test relevant expression mixtures, motion and recovery. Keep observed clipping separate from measured internal intersections. Report time and rendering cost independently. Require in-engine evidence for game acceptance.
5. Have an independent reviewer compare randomized exports against the same sheets without builder notes. Record evidence per view and preserve each trial. For this portrait comparison weight identity 25%, facial appeal and expression 25%, multiple views 15%, hair 15%, deformation 10%, topology and performance 10%. Leave missing categories unscored. Do not infer beauty from mask overlap or promote a winner across an unresolved regression.

The [modeling research](../../../../docs/pipeline/characters/modeling-comparison.md) is for coordinators. Never supply a previous model, research recipe or comparison result to an isolated artist.
