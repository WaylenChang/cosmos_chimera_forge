# Two-handed combat handoff, January 1, 2027

## Resume

This records the C and F controls. For current banks, later repairs and the next consolidation use the [G–L review](handoff-melee.md#resume).

The user asked to reuse the greatsword review process, then explicitly required fresh skeleton sources for spear, banner, staff and scythe. Preserve natural movement over cosmetic clearance. Keep the previous performers selectable. No mannequin revision was adopted for the dressed game.

| Selection | Actual motion | Inspect |
|---|---|---|
| Greatsword R10 | Requested 828C performance with R9 as comparison parent | [R10 handoff](handoff-0101.md#resume-the-right-room) |
| Axe hammer and long axe | C, based on the mounted 828C transfer through A and B | [A/B/C axe finish](http://127.0.0.1:19831/compare?weapon=axe_2h&view=refine&role=atk_whirlwind_finish&rate=0.5) · [B/C queue](http://127.0.0.1:19831/compare?weapon=axe_2h&view=polish&role=atk_roll_right&queue=atk_sweep_r&repeat=0) |
| Spear and banner | F, rear grip at the butt, sliding guide, selective release and catch | [Spear film](http://127.0.0.1:19831/compare?weapon=spear_2h&view=sourceF&role=atk_front&film=refn53&sync=event&rate=0.5) · [Banner input](http://127.0.0.1:19831/compare?weapon=banner_2h&view=sourceF&role=atk_dash&rig=1) |
| Staff and scythe | F, light martial casting and an inward harvesting cut | [Staff palm](http://127.0.0.1:19831/compare?weapon=staff_2h&view=sourceF&role=atk_rise&rig=1) · [Scythe film](http://127.0.0.1:19831/compare?weapon=scythe&view=sourceF&role=atk_reap&film=refn65&sync=event&rate=0.5) · [Queue](http://127.0.0.1:19831/compare?weapon=scythe&view=linkF&role=atk_reap&queue=atk_dash&repeat=0) |

Use the existing [19831 room](http://127.0.0.1:19831/compare), [duel](http://127.0.0.1:19831/?weapon=staff_2h&opponent=scythe&version=PF), [status](http://127.0.0.1:19831/status) and dedicated test browser on 19383. PF resolves both axes to PC. The public menu version alone cannot establish which actor loaded. Preserve 19830, 19829, all older banks, manual marks and the cast pause. Follow the [room prerequisites](../../../tools/character-room/animation-lab/sparring/rebuild/README.md#choose-the-baseline) before any restart.

Run from the project root. Omit `--live` for offline checks.

```text
python -B tools/acg-character/check_greatsword_handoff.py
python -B tools/acg-character/check_poles_handoff.py --live --inputs --route scythe atk_reap atk_dash atk_whirlwind_loop
python -B tools/acg-character/test_poles_handoff.py
```

The [read-only checker](../../../tools/acg-character/check_poles_handoff.py) verifies pinned C/F archives, retained ancestors, source and playback receipts, action routing and stored sample coverage. The optional `--inputs` check reads the original 3D track names and bytes plus the four tracked movie hashes. Skip it when the private cache is absent. The live option compares served GLBs and current player files. It does not drive a browser or recalculate collisions. The example cuts at 79, resumes at 117, strikes 11 keys later, then enters the spin through its start. [Synthetic tests](../../../tools/acg-character/test_poles_handoff.py) require no local banks.

## Which source wins

- [A and B](../../../tools/character-room/animation-lab/sparring/rebuild/poles.md#scope-and-inputs) mapped 237 public IDs across six two-handed loadouts, including 117 attacks. Check the actual mounted prop. The hammer pursuit is `chr_atk_dash`. The axe owns `chr_atk_axe_hammer_2h_dash` and `chr_wpn_axe_hammer_2h_block`. Keep five projectile branches, dual wield, shields, chain throws and one-handed tools separate. A is the 120 Hz grip prototype. B adds support and 1,905 links. Spin dispatch expands to 2,289 ordered pairs.
- [C](../../../tools/character-room/animation-lab/sparring/rebuild/poles_c.md) refines all six. [D](../../../tools/character-room/animation-lab/sparring/rebuild/poles_d.md) adjusts reach, grip and effects for four while retaining earlier body motion. Its films were references. D cannot satisfy the later independent-source request.
- [M → E](../../../tools/character-room/animation-lab/sparring/rebuild/poles_e.md) and [N → F](../../../tools/character-room/animation-lab/sparring/rebuild/poles_f.md) are two distinct draft/refinement pairs. Both use D's dispatch metadata and separate skeletal inputs. For F use `originalF` for 828C/F, `beforeF` for C/F, `draftF` for E/N, `craftF` for N/F, `sourceF` for E/F and `linkF` for synchronized E/F queues. The mixed input skeleton precedes the prop solve. It includes edits. Method A/B is independent of both bank letters and the lab's A–F estimators.
- F uses 25 distinct Mesh2Motion takes for 155 IDs. The apparent scythe file contained `Golf_Drive`. Exclude it. Verified file names, licenses, hand mirroring and clocks live in the GLB extras and `sources.csv`. Existing RTMW3D-x estimates contribute elbow direction and hand midpoint to 15 spear, 15 banner and five scythe actions. Keep observed frames, interpolated joints and inferred depth separate. The other 120 IDs have no film input. A spear example cannot prove a banner landing or cloth response. The staff film is timing only. Direct banner, monk and scythe capture remains incomplete. Use the [missing takes and actor prompts](../../../tools/character-room/animation-lab/sparring/rebuild/poles_f.md#missing-direct-capture-and-actor-prompts).

## Failed approaches and reusable fixes

| Symptom | Decision and regression |
|---|---|
| B reduced total intersections while making clean rolls worse. A planted knee could arrive before the soles. A pelvis-only shift added 30–50 mm of slip. | Keep the stronger earlier phase. Compare original and actual shoe masks. Transfer load, push off, turn, contact, then sink. Check the moving branch and its parent together. C reduced scythe right-roll crossings from 149 to zero and axe finish from 128 to zero. The scythe wrist angle still increased from 68.2° to 75.3°. |
| Rotating the wrist alone moved the shaft through the arm. A later edit restored old link defects by reading an earlier parent. | Pin the exact previous pass, protect both seam keys and the impact, compare untouched links, and inspect the next half keys. Check the whole hull, both soles and signed edge travel. Preserve the axe braking step and widen the hands only after the cut window. |
| Playback clocks agreed while the model had cut low during the actor's high guard. A short rotation chosen independently each frame could flip the chest. | Anchor the unwrapped rotation across the transfer. Align refn65 frames 53–61 before the hook. Verify decoded film, rig and weapon together. Preserve user trims. Keep the effects deterministic under seeks. |
| A world-facing free palm crossed the staff through the spin and contaminated incoming links. The first F trial counted 48 public and 416 transfer hits on the staff. | Follow the rotating shaft during that release. Test the incoming queue and catch. Check the rear grip across the entire front and dash. F held 7.2 cm from the spear butt and 8 cm on the banner. Forward reach from the pelvis was 2.46 and 2.42 m. |
| Clean contacts hid five near-full elbow revolutions. Smoothing alone retained winding. Rigid rotation of both arm bones shifted the snap to the wrist. | [Transport the bend plane](../../../.agents/skills/blender-game-motion-extended/SKILL.md#elbow-continuity), remove redundant winding and reconstruct twist against chest and hand. Staff backward-roll peak local wrist step fell from 49.3° to 13.4°. The largest public elbow excursion over 20 keys was 126.9°. |

## Evidence and next work

Keep `.local/rebuild40/B/*_p*.glb`, `.local/rebuild40/poles`, the motion cache, local tracking inputs and [rebuild code](../../../tools/character-room/animation-lab/sparring/rebuild/poles_f.py). These local review archives depend on prior banks, local assets and the room. Preserve C's pre-wrist and pre-twist inputs and F's pass1–pass3. Build future studies in a sibling directory with new filenames, overlay IDs and receipts. The old job launchers write their named banks. For a long build verify the failure test, detached supervisor, workers, live log and interruption alert. Stop manual polling after startup.

| Retained screen | Public contacts | Link contacts | Worst held grip at half keys, public / links |
|---|---:|---:|---:|
| B, six families | 3,945 | 4,767 | 12.00 / 8.34 mm |
| C, six families | 805 | 1,711 | 3.09 / 4.48 mm |
| E, four families | 42 | 0 | 6.47 / 3.39 mm |
| F, four families | 0 | 0 | 6.47 / 2.49 mm |

These are affected time samples on the mannequin, with intentional hand-to-shaft contact excluded. F covered 75 attacks, 1,163 links and 1,407 ordered pairs. Its 231,498 samples include 120 Hz keys and local interpolation midpoints. Do not extend the zero to the two C axes. They retain 380 affected samples together. Check per-clip regressions in `poles/F/comparison.csv`. Relative to E, 16 public takes and 13 links added over 0.5 mm of peak grip error. Ten takes and 86 links added over five degrees of wrist bend.

The F review flagged scythe backward-roll shoe travel (264 mm cumulative), scythe dash (239 mm), spear roll grip, banner parry wrist speed and the C axe contacts. Inspect actual fingers, dressed gear, opponent contacts, cloth, live pacing and Unity separately. The elemental visuals carry no damage or status logic.

## Coverage

The [thread inventory](../../../tools/acg-character/handoff_threads.py) found the parent and delegated conversation in three verified log segments. The latest segment alone omitted A through E. The review covers six completed turns, later build and browser receipts, and the consolidation request. Reproduce with `--since 2027-01-01T10:18:30.070Z --through 2027-01-01T15:09:33.169Z --boundaries`. The [prior checkpoint](handoff-0101.md#coverage) owns earlier work.

The G–L review started after this turn's actual completion. If unresolved, inspect the verified segments with `--boundaries` before choosing a cutoff.

```text
python -B tools/acg-character/handoff_threads.py --after-turn 01a2d0c3-2af2-75b3-95e7-120cead26036 01a2d1cc-8b00-71e2-b034-ec88f68ce6d4 --boundaries
```
