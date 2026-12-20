# Tailor 44 idle handoff

[Paint Release](static-fitting.md#character-rendering) remains selected. [39](tailor39.md) controls gait. [43](tailor43.md) supplies the user-confirmed opening direction. 44 is a local idle preview awaiting review. Keep walking and running unchanged until requested. No adoption, export or Unity acceptance.

## Evidence

Open `Art/_incoming/astraArt18/fitting/tailor44/idle.html` locally. Compare `prior` (43) with `h` (44) at 22/30 s of chr_idle, index 92. `outfit` is a separate 44 contact replay. All three folders have their own receipts. Ignore intermediate trials including i. View binding and opening along the same clipped axis, then inspect unclipped dressed rear, side and oblique shots with and without the pack.

| At the sampled pose | 43 | 44 |
| --- | --- | --- |
| Rear reach from cuff center | 200–222 mm | 174–181 mm |
| Farthest free vertex along outward axis | 39–55 mm outside | 5–13 mm inside |
| Opening | Reference | Same sampled outline at 0.1 mm resolution |

Use both outer panels, rows 10–40 and columns 0–51. World coordinates are rounded to millimeters. Rear reach uses negative world Z. Positive projection on the signed forearm axis indicates protrusion. Check both arms and styles. Longitudinal arc errors on the shell, lining and rendered tape were below 0.001 mm. Terminal tangent error was below 0.002 degrees.

**Open defect.** The sampled body and hand screens passed. The separate pack-off bottoms probe found 29 intersecting mesh pairs per style including Knife_pleat, Pennant and Waist_sling. These counts are neither penetration depths nor distinct visible defects. Inspect `outfit.results` and `outfit.detail` in the corresponding rows. Preserve the opening when diagnosing local contact. No exhaustive hidden-skin, self-contact, equipment, strain or motion clearance follows.

## Design history

- [40](tailor40.md) was rejected. Start from 39. [41](tailor41.md) restored longitudinal length but fixed returns looked angular. Translating the outer rail stretched shorter inner rails by up to 11.08 mm.
- [42](tailor42.md) solved coupled segment distances, allowed bending slack and fitted each rail separately. The last 1.5 mm of the continuous tape sets the opening direction. Measure the actual binding mesh and indices. The older chord spans the taper. A reused body index can produce a zero vector.
- [43](tailor43.md) followed the user's axial sketch. Preserve four rounded falls with similar, slightly unequal depths and open valleys. Keep asymmetry fixed in material space. Match the tangent across the center join and verify the refined arc after subdivision. The user accepted the outline direction but flagged rear flare and an inner spike.
- 44 carries the arcs through the hanging panel. Blend back to the fitted cut under the arm band. Extending full-depth folds to the shoulder made rigid ridges. Excessive root-to-tip separation overstretched the elbow. Keep bending slack, solve in the posed frame and invert mixed skin weights before writing back. Moving the whole mouth for skirt clearance displaced the reference and left collisions. Keep the original rim and report the residual contact.

## Replay

Run from the repository root with Python 3.11+, Git and the local fitting inputs.

```powershell
python -B tools/acg-character/paint_release.py
python -B tools/acg-character/check_astra33.py
python -B tools/acg-character/tailor_idle.py --live
```

Omit `--live` for offline receipts. The live check also compares studio.js and all three GLBs on port 18386. Use `--require-clear` to fail with exit 2 on bottoms contact. Default success means matched evidence and passing geometry screens. The current strict result is expected to fail.

[The stager](../../../tools/acg-character/tailor_idle.py) applies only the studio changes from 41 through 44 to the pinned 39 rebuild, verifying each CRLF digest. The 41 patch omitted its audit inputs. Use the dedicated idle probe and runner shipped beside the stager. Never copy the 39 gait runner into the idle study. Staging adds the output-directory guard once.

For a fresh comparison choose an unused sibling and loopback port. Stop on any failed command. Reuse the existing isolated Chrome session and set ROOM_CDP_PORT to its verified debug port.

```powershell
$d = 'Art/_incoming/astraArt18/fitting/idle44-replay'
python -B tools/acg-character/tailor_idle.py --stage $d --port 18387
python -B tools/acg-character/stage_astra22.py serve $d
```

In a second shell set the same $d and run

```powershell
$env:OUT = 'sample'
node "$d/audit.cjs" detail amemori_sumiha
python -B tools/acg-character/tailor_idle.py --capture "$d/sample"
```

Use a fresh OUT name on retry. If the original prior ledger is absent, repeat on a different sibling and port with `--version 43` at staging. Supply that sample folder as `--control` alongside `--capture`. A zero wrist candidate count can follow broad-phase filtering. Check the tested input count before interpreting it.
