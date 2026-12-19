# Motion 39 handoff

Local candidate, 2026-12-18. Motion 36 was the earlier user-selected viewer Release; the later local fitting Release is recorded in [the character handoff](../../../MEMORY.md). See the [recovery guide](motion36-release.md) and [Drive discovery](motion-lessons.md#restore-the-right-inputs). A newer adoption pointer takes precedence. The 36 archive alone cannot recover rounds 37 to 39.

## Resume

From the project root on Windows use Python 3.11 or later.

```powershell
python -B tools/acg-character/inspect_character_room.py
python -B tools/acg-character/inspect_character_room.py --json
```

Exit 0 means the recorded comparison is consistent, including known defects. Exit 2 indicates missing or mismatched inputs. The JSON lists added and cleared positive samples as ordered visit, scene, clip and seconds. Two visits to the same scene at the same time are distinct. The [receipt](motion39-receipt.json) pins local files at handoff, including both summaries, audit data, checked viewer dependencies and overlays. Model hashes come from the summaries. These checks cannot prove capture-time provenance of every dependency, live process identity, naturalness, continuous clearance or release approval.

The ignored directory is `Art/_incoming/current`. Recover matching inputs to an isolated location if absent. Check the receipt before replay. Use `--root` for a restored project tree. If no matching copy exists, preserve the gap, recover the selected Release separately and label any reconstruction with new evidence. Do not rerun generators in the original folders.

| Relative to current | Required contents |
|---|---|
| pass39 | enabled marker, server.py, index.html, summary.json, role folders and audit. Each role README records reconstruction and validation limits. |
| pass39/roen | candidate GLBs, smooth.py with start.py, base.py, inspect37.py and reference.py, verify2.py, sources.json. The final run used smooth outputs. Earlier build.py can overwrite them. |
| pass39/yeh_chengxi | candidate GLBs, fix.py, cheek.py, qa.py, comparison.json, fix39.js. gen.py and adj.py are experiments. The face lock maps back to pass30. |
| pass39/amemori_sumiha | fix39.js and cuff39.js. Body and sleeve corrections run in the viewer. The loaded GLBs are from pass30. |
| pass37 to pass38 | Roen sync.js in pass37, the actual pass38 candidate GLBs, cuff38.js and audit. Preserve intermediate generation scripts and evidence for reconstruction. |
| pass26 to pass36 | pass26/yeh_chengxi/full/strict_bvh.py, fresh/yeh_chengxi/runtime, pass30 and pass31 media, pass31 fallback grips, pass36 show, role hooks, handles, grips and thumb correction. |

Also retain the root HTML, JS, vendor files, character room code and the sibling humanoid_motion_library with source BVHs and catalog. Respect actor metadata and licenses. Keep BLEND, GLB, viewer effects and Unity acceptance distinct.

## Run and verify

Reuse the loopback service if its process, port and loaded versions match. The server binds only to 127.0.0.1 on port 18339. Launch once if free. If another service owns the port, leave it running. In an isolated copy change 18339 in server.py, smoke.cjs and capture.cjs to the same free port and use that URL. Record the changed hashes separately.

```powershell
python -B -X utf8 Art/_incoming/current/pass39/server.py
```

Open [the unified room](http://127.0.0.1:18339/) or its character-skill-demo.html route. The current snapshot extends tools/local_server.py through tools/character_room.py and tools/character-room. The enabled marker and shared pass36 templates are required. Preserve script order and exact template hook matches. Do not rerun pass39/compose.py. Check both entries and network errors. The original 18338 service is historical. Reuse the same source selectors, controls, reference pane, camera and player. Never attach fitting hooks to arbitrary imported rigs.

For new captures stage copies under a fresh pass. Replace hardcoded paths, route bindings, profile and port consistently. Use one existing CDP session. The stored scripts assume a profile under TEMP named cosmos-roen-stage1-preview. Verify DevToolsActivePort against the live browser. The scripts write results. Keep previous evidence immutable.

1. From the project root run the staged equivalents of `node Art/_incoming/current/pass39/smoke.cjs roen` and `capture.cjs roen` for each role. Append `_LOD1` to capture as a separate argument for LOD1. Any nonempty second argument selects LOD1. Check the actual loaded view after each switch. Capture requires 40 selections across 38 scenes and 29 distinct clips.
2. From Art/_incoming/current run the staged equivalent of `python -B -X utf8 pass39/scan.py roen roen_LOD1` for each role. Inspect logs, errors, matrices, labels and body.json for every role and LOD. The scanner assumes matching morph names, one skin, four weights, specific thumb data and known mesh labels. Check the mapping on a new export.
3. Compare matched poses using the [review skill](../../../.agents/skills/character-room-review/SKILL.md). The archived report.py is tied to rounds 38 and 39. It can skip missing outputs and leave stale summaries. Verify the full manifest independently. Publish only when explicitly authorized.

## Next replays

At 30 Hz the tests sampled approximately 10 Hz main and 5 Hz LOD1 with denser starts and mining. Columns show positive samples and summed intersecting triangle pairs. Pair counts depend on topology. Chest counts use dominant bone names. No severity threshold follows from these totals.

| Role | Main samples | Main pairs | LOD1 samples | LOD1 pairs |
|---|---|---|---|---|
| Roen | 0 to 0 / 976 | 0 to 0 | 0 to 0 / 650 | 0 to 0 |
| Amemori | 100 to 36 / 894 | 19725 to 7601 | 74 to 34 / 604 | 14891 to 7282 |
| Yeh | 90 to 96 / 893 | 83415 to 29425 | 62 to 69 / 603 | 60632 to 23866 |

- Replay the full ORDER in [the inspector](../../../tools/acg-character/inspect_character_room.py). Visits count from 1 and scene rows from 0. Inspect 0.10 to 0.23 s around tool reveal and 1.43 to 1.57 s with neighboring frames and unaffected controls.
- Visits 21 to 23 follow rows 11, 17, 18 (ranged dagger or wand, mining, forge). Visits 38 to 40 follow rows 0, 12, 17 (walk, greatsword, mining). Visit 36 enters mining on row 31 from fishing reel on row 30. Opening row 17 alone loses the incoming pose. Banner to mining is a separate Motion 36 regression case outside this ordered capture.
- Yeh's endpoint solver let the left elbow turn into the torso. Correct the pole and volume helper together, unwrap roll and blend into a preview of the first equipped pose. Chest pairs fell from 30894 to 8518, but main gained ten positive samples and cleared only four. Inspect local elbow folds and remaining jumps. Submillimeter grip targets do not establish finger clearance.
- Amemori's shoulder rings reversed order and adjacent sections chose opposing twist branches. Deep flexion extended past the original fillet into an earlier upper-arm ring. Reordering, continuous twist and extending the tangent arc reduced chest pairs from 4489 to 660. Main still added twelve positive samples. Check the left arm against chest and spine. Sleeve triangles against the trunk fell from 1899 to 1858 main and 1769 to 1435 LOD1 in a separate 1186-pose test. Some new contacts remain.
- Roen's zero sampled hits coexisted with tube-like knees and synchronized fingers. Check the running recovery silhouette at keys 15 and 48, crouch jump, braking and squat recovery. The integrated detector checks six upper-limb joints only for Roen. Roen logged no steps above 30 degrees. Use independent angle traces for other roles.

## Decisions worth preserving

- Round 37 localized Roen's collapse to the uncovered baked asset. Partial-angle helper bones improved elbow retention. Deeper running flexion reduced the first apparent knee improvement. Round 38 redistributed weights. Round 39 shaped the patella, condyles and hollow. Minimum below-knee area retention rose from about 43 to 50 to 76 to 82 percent. Preserve natural bend and compare matched silhouettes.
- Active channels hid weak and synchronous finger motion. Round 39 used wrist-relative speed and digit lag for 48 clips. Median left index PIP excursion rose from 8.70 to 10.44 degrees. The other 116 curves were inherited. ACCAD male adaptation covered walk and run in round 38 and six jumping, braking and squat clips in round 39. Filtering the crouch jump reduced one 24.53-degree step to 15.19. The original pelvis, timing and support points remain. Do not claim all actions are captured or free of foot slip.
- Yeh's 26319 head vertices did not guarantee smoothness. Round 37 reduced to 8944 with 4685 protected points and 15 expression targets. Round 38 matched the reference at the fitting radius. An alternative improved the 8 mm median but increased P90 and worsened expression deformation. Round 39 included the newly authorized chin. At 10 mm cheek P90 fell from 0.0706 to 0.0542 mm and chin median from 0.398 to 0.297 mm. At 9 mm cheek median rose slightly. Inspect at multiple scales and preserve the nose, eyes and mouth.
- The viewer had hidden the existing controls. The underlying hair cases differed. Amemori and Yeh retained animated bones while Roen was rigidly weighted to Head. At walk 23/30 s the extra layer displaced sampled ends by up to 5.82, 2.14 and 0.97 mm respectively with zero duplicate-time drift. The toggle preserves baked motion. Check hair and headgear clearance separately.
- The cuff handoff must survive view recreation and re-interruption. A thigh proxy pushed cloth toward the chest. One trial lowered pair count while adding fourteen LOD1 hit frames. Reject that trade without visual evidence. Preserve drape and velocities before tuning contact response.
