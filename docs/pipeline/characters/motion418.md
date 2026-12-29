# Amemori 418 | Rejected equipment and hand pose study

**Rolled back to [416](perf416.md).** [Open the restored 416 room](http://127.0.0.1:19226/). The user rejected 418 for backward arm bends and unnatural poses. The 418 server on 19230 was stopped. Keep this study as evidence only. Resume any future work from 416. The [restored player and model](../../../Art/_incoming/astraArt18/fitting/perf416/restored416_1798217613181302000/served.json), [default outfit](../../../Art/_incoming/astraArt18/fitting/perf416/restored416_1798217613181302000/mount.json) and [walk playback](../../../Art/_incoming/astraArt18/fitting/perf416/restored416_1798217613181302000/result.json) were verified. [Local Release 326](release326.md) remains unchanged.

## Archived 418 study

The following evidence and reproduction instructions describe the rejected trial. Grip and direction checks did not establish natural arm posture. Reference viewing covered selected examples only.

This is a separate local Amemori fitting study. It leaves 416, 417B, Release 326, the Drive originals, Unity content and saves unchanged. Choose an action in the index to see the event pose, grip views where available and the room link. The normal automatic setting follows the action. Where an action admits several weapons this is one representative loadout.

## Inputs and changes

* [Control receipt](../../../Art/_incoming/astraArt18/fitting/motion418/control.json) records the independent 416 rebuild. Amemori GLB SHA-256 `5867ebc7e16596991ba967f8510413f2dd4940fb8a4c0e0f379be0fa6a5cefe1`, 416 player `886a7b90aec707599fdd2b13977876f9a5ec607c70f950e61728f3c15f310563`. The builder reuses the pinned 417B transport integration and replaces its equipment module.
* [Drive archive](https://drive.google.com/drive/folders/1sUOZpEKgakKfpiJ-rVQY0C17GckB2M2I) supplies `qa_verified_v2/procedural_tryon_qa_fixed_all.zip` and `action_tools_supplement/action_tools_supplement_20_all.zip`. [stage418.py](../../../tools/acg-character/stage418.py) pins both digests and verifies each of the 13 shared tool GLBs against the extracted bytes. The player embeds 25 equipment models and seven additional accessories.
* [Grip fitting](../../../tools/acg-character/grip418.py) solves five fingers and the placement for each hand at eight diameters from 24 to 44 mm. [Equipment](../../../tools/acg-character/gear418.js) and [accessories](../../../tools/acg-character/support418.js) use the active rig and event times. Corrections to handles, working axes, bow rig, shield and placement are applied locally at runtime. The hand, elbow and forearm follow the grip. The assembly retains the original motion clock.
* Visual study used [Breath of the Wild combat](https://www.youtube.com/watch?v=ABWkPVkOCvk&t=138s), [archery](https://www.youtube.com/watch?v=ABWkPVkOCvk&t=766s) and [Monster Hunter Wilds heavy bowgun](https://www.youtube.com/watch?v=ZcjGwUo8vjE&t=3s) for general stance, separation of the hands, aim and recovery. No footage is shipped.

## Evidence

[Per-action loadouts and source hashes](../../../Art/_incoming/astraArt18/fitting/motion418/index418.csv) · [Direction checks](../../../Art/_incoming/astraArt18/fitting/motion418/directions.csv) · [Merged measurements](../../../Art/_incoming/astraArt18/fitting/motion418/summary418.json) · [Full run](../../../Art/_incoming/astraArt18/fitting/review418_1798214907552656300/status.html)

Full pass `match1798214909395521800` took 298.8 s. It visited 159 motions, 5,723 fixed steps and 109 links. The index lists 113 motions with equipment, including worn items and the pack. The 88 motions with the new equipment rig and the 13 using shared props have separate handling. The screen records 17 landmark positions, event views and 145 hand close-ups. It does not grade every joint and in-between pose by eye.

Final pass `match1798215675582791500` took 18.5 s. It replayed 184 steps across the two wand arcs, banner plant, pick stroke and idle control. The wand tips were turned upward and the planted pole brought to the ground. Direct selection of the old overhead pick stroke had skipped shoulder initialization. The new pick stroke uses the standard shoulder fold on cold and warm entry. The pick's recorded tracks and hand measurements agree exactly with the earlier replay. The idle control also matched. Other rows retain the previous player's evidence. The [final player receipt](../../../Art/_incoming/astraArt18/fitting/motion418/418.json) identifies the current build.

* 82 event checks in 64 clips passed the thresholds in [direction418.py](../../../tools/acg-character/direction418.py). These cover selected working axes, velocities, release directions and supports. Other directions require visual judgement.
* Across 4,719 held-hand steps, the 23,595 per-digit minimum surface offsets ranged from 0.138 mm (ladle, right thumb) to 2.448 mm (one-handed axe idle, right thumb). The closest palm point was 0.140 mm. Zero sampled hand vertices fell inside the tested bindings. [scan418.js](../../../tools/acg-character/scan418.js) groups skinned points by dominant joint and tests the side planes and ends of each designated 24-sided handle. This is a sampled test of closed grips. It excludes triangle intersections between vertices, other weapon surfaces, shared props, trigger and string contact, and the open phases of releases.
* Directional rolls traveled about 3.42 m along the expected axes. The four directional jumps land near their starting root position. Verify horizontal displacement with the gameplay controller. Targets, terrain, mounts, enemy contact, projectile physics, flexible chains and lines, arbitrary interruptions, all weapon variants, clothing clearance and Unity acceptance remain open. This study does not select a new Release.

## Live playback

Direct pick startup in [the previous player](../../../Art/_incoming/astraArt18/fitting/motion418/live1798215405990561500/result.json) failed at 26.91 FPS. Body worker completions stalled and time debt grew from 7.371 to 9.638 s. The [diagnostic](../../../Art/_incoming/astraArt18/fitting/motion418/live1798215555715026500/result.json) found the missing shoulder bands. The [retest](../../../Art/_incoming/astraArt18/fitting/motion418/live1798215626023515300/timing415.json) at 1160 × 820, DPR 1 and 1× delivered 661 rendered intervals and 661 current physics steps over 22.002 s after warm-up. The measured rate was 30.042 FPS and 30.042 Hz. Debt fell from 26.77 ms to 0.43 ms, peaking at 59.17 ms. P95 was 39.42 ms and the slowest interval was 69.10 ms. The 416 interval gate passed for this clip. The catalog replay is independent of wall-clock performance.

## Reproduce locally

Run from `tools/acg-character`. Reuse the existing dedicated CDP session at 19383 and serialize browser work.

1. Check the running build with `python -B stage418.py`. If stopped, use `python -B stage418.py --serve` on free loopback port 19230. Restart only that service when the selected capture directories change.
2. For a fresh sibling with the original dependencies and active 416 control, use `python -B stage418.py --rebuild`, `python -B stage418.py --snapshot`, `python -B grip418.py` and `python -B stage418.py --stage` in order. Preserve existing evidence and pinned controls.
3. Run `node test418.cjs` for rig checks. Use `python -B finish418.py match1798214909395521800 match1798215675582791500` to regenerate this index from the retained receipts. Run `node check418.cjs` against the restarted room for image decoding, search, filtering and layout at 1240 and 390 px.
4. For a new focused correction capture, omit the last directory from the finish command. For a new full catalog pass only when explicitly requested, use `python -B review418.py --watch`. Its watchdog writes a live status page and raises a desktop alert on failure. Retain the player alongside its evidence before making further edits.
5. Repeat the pick timing with `python -B -c "import stage418 as s,time415 as t; s.check(live=True); t.measure(s.ROOM,'mine_pick',22000,96)"`.
