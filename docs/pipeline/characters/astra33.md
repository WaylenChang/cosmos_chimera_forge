# Astra Review33 handoff

## Resume

Read [MEMORY.md](../../../MEMORY.md) and the [fitting audit](../../../.agents/skills/astra-fitting-audit/SKILL.md). The [December 20 Release](static-fitting.md#character-rendering) adds the approved paint shader to this archived control. The measurements below cover the control only. Export, Drive update, second LOD and Unity validation remain separate.

Run from the owning checkout with Python 3.11+.

```powershell
python -B tools/acg-character/check_fitting_release.py
if ($LASTEXITCODE) { throw 'Release drift' }
python -B tools/acg-character/check_astra28.py
if ($LASTEXITCODE) { throw 'Historical control drift' }
python -B tools/acg-character/check_astra33.py
if ($LASTEXITCODE) { throw 'Inspect the recorded inputs and evidence' }
python -B -m unittest discover -s tools/acg-character -p 'test_check_astra*.py'
```

The archive lives outside Git under `Art/_incoming/astraArt18/fitting`. Start with `review33/review.html`, `sleeves.mp4`, `lift30.json`, `lift60.json` and `hood32.json`. The report uses Review32 images by relative path. Preserve the entire version chain. Recover missing evidence from matching backups. Never refresh digests to accept drift.

- [Review25](astra25.md) owns the three unchanged GLBs. Its 948 plays belong to that version. [Review28](astra28.md) owns the earlier diagnostics. Reviews 29 and 30 added hair changes. The Review25 workspace checker expects a different root with historical builders. Pointing it at the later local archive failed on missing `fit20.py`.
- [Review31](../../../tools/character-room/openings31.js) adds garment openings and loose attachments. [Review32](../../../tools/character-room/fit32.js) adds the collar, pack fit and head clearance. Review33 replaces the sleeve solver and hood profile. Each installer patches the previous room script. Running the old installers in place can overwrite evidence. Keep each role, model, script and matching runner together.
- The [snapshot](astra33-evidence.json) pins Review29–33 studio scripts and grouped Review31–33 evidence at handoff. It cannot prove capture-time provenance. A partial role run overwrites `served.json`. The final Review33 receipt was checked against all four live routes. Use one full-role invocation per fresh stage.

## Design corrections

| User finding | Failed approach and repair | Next check |
|---|---|---|
| Bag straps swung like boards. | Two rings, rigid rotation and uniform restoring forces hid bending. The first segmented trial snapped between frames. Roen now has 14 fixed-length sections per loose rear strip with a sewn fold, acceleration, damping and coupled directions. Yeh's cord tips carry their finials. Amemori's fringe carries its highlights. | Measure the rendered centerline against its endpoint chord through reversal. Check the rigid hardware separately. Review31 cord and fringe offsets are local vertex travel. |
| Sleeves and trousers looked solid from below. | Several trims had their own disks and the skin mask ended too early. Remove only identified cap fans, retain bevels and turnbacks, render inner walls and restore enough underlying skin. Yeh's trouser opening was the last fan. | Reidentify the topology after any export. Compare both sides, inside and outside, after remount. Recheck pocket seams and exposed upper arms. |
| Amemori's pack floated and her cuffs disappeared. | Front straps, piping, pads and buckles needed the same shoulder correction with fixed rear stitches. Forcing every slot on enabled studio clothing and obscured the actual fit. A frontal view hid silk behind the arm. | Inspect the real defaults, profile and rear with and without equipment. Check both wrists and the sleeve motif. |
| Amemori's lowered sleeves spread like boards. | Review32 pushed each panel out 119 mm and added a lateral fan. Removing it alone let skirt contact kick the hem outward. Review33 uses a gravity lattice, contact damping and gathered folds. Longer initialization reduced startup drift. | Compare lift, hold, descent and settling at matched joint angles. Look for compressed or edge-on panels, clipping into the skirt, excessive stretch and mirrored folding. |
| Yeh's front and rear collar were detached and the back looked like a square bag. | Replace separate lapels, yoke and rigid bib with a continuous curved sailor collar and two matching stripes. The blouse initially broke through at the nape. The new shoulder surface buried the pack pads. Refit both interfaces. | Check high oblique, front, profile and pack-off rear, then restore straps. Earlier waist and pocket artifacts remain separate. |
| Roen's hood hit the hair and headphones, then still looked padded. | Head-weighted headphones followed head tilt. Move the set to the upper chest and check the band above the shirt. A static hood still hit two low locks during running. Head-relative clearance fixed sampled hits, but the user rejected the thickness. Thin both surfaces, turn down the edge and refit the binding. An intermediate binding hit the ear cups in every sampled pose. | Check shell, lining, seam, hair, headband and ear cups. Inspect shape independently of intersection counts. Check the harness and shirt interfaces during movement. |

## Measurements and limits

- [Sleeve solver](../../../tools/character-room/sleeve33.js) uses 11 columns and 19 rows per arm, 20 mm spacing and 78 settling substeps on reset. The shared drop channel drives the panels, trim and motif. A pelvis-space support approximation and procedural folds supplement the lattice. These are viewer estimates.
- [Lift test](../../../tools/character-room/lift33.js) rotates both upper arms on held idle with the pack off. Each row holds seconds, commanded radians, then left tip, left middle, right tip and right middle XYZ in world units. The camera follows the chest. Only the original style has a lift ledger. The 91 rendered frames are at 30 Hz. The 181 samples at 60 Hz are numeric.
- First-to-last tip distances in mm were 14.05/14.07 for the Review32 control, 5.43/5.07 for Review33 at 30 Hz and 5.68/5.27 at 60 Hz. An intermediate short initialization gave about 53 mm. At 60 Hz compare frames i and 159-i for i from 16 through 68. Peak tip separations were 135.07/89.17 mm. At 30 Hz the matching time falls halfway between frames. Do not round it and claim matched angles. These observations are diagnostics, never universal acceptance thresholds.
- [Hood profile](../../../tools/character-room/hood33.js) uses 41 sections per half and a nominal offset up to 3.4 mm before clearance deformation. The [Blender check](../../../tools/acg-character/hood32.py) recorded zero overlapping triangle pairs between each pair of hood, sampled hair and headphones in 18 pack-off rows. Original idle, run, walk and getup use frames 6, 7, 14 and 21 at 30 Hz. Alternate idle and run use frame 6 only. Check generated children, containment, actual clearance and other layers separately.
- The room probe records 14 role/style/clip combinations, each with pack on and off. It samples short windows. Review31 used forced slots and its shots are unsuitable as a default outfit baseline. Review32 and 33 honor default-off keys. The visible mesh list can include parents with empty draw ranges and omit generated children. Inspect actual pixels, joint transforms and drawn indices. Continuous clips, pauses, transitions, repeated interruptions, full collisions and independent visual approval remain open.

## Fresh replay

Use a new sibling and an unused loopback port. The audit copies the frozen viewer, runner, probe and GLBs. Keep the shared room host, pass40b and prop inputs available. The original room used port 18363. Verify the live script before using any old address.

```powershell
$next = 'Art/_incoming/astraArt18/fitting/replay33-example'
python -B tools/acg-character/check_astra33.py --stage replay33-example --port 18364
if ($LASTEXITCODE) { throw 'Stage failed' }
python -B tools/acg-character/stage_astra22.py serve $next
```

In another shell set the same `$next` and `ROOM_CDP_PORT` from the verified dedicated Chrome process. Use Node with built-in WebSocket and Blender with NumPy. The tested versions were Node 24 and Blender 5.2. Adjust the Blender executable path locally.

```powershell
node "$next/verify.cjs" detail roen yeh_chengxi amemori_sumiha
if ($LASTEXITCODE) { throw 'Capture failed' }
& 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe' -b -t 2 --factory-startup --python-exit-code 1 -P tools/acg-character/hood32.py -- $next
if ($LASTEXITCODE) { throw 'Geometry check failed' }
python -B tools/acg-character/check_astra33.py --replay $next
```

The replay gate expects the frozen script and complete diagnostics. Keep new experiments separate. Compare the same ledger and record changed hashes, failures and visual tradeoffs. Use UTF-8 explicitly on Windows. The default CP950 decoder failed on the original records.
