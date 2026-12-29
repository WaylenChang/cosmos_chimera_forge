# Amemori motion study 417B

[Open the room](http://127.0.0.1:19229/) · [Mining](http://127.0.0.1:19229/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=mine_pick) · [Action index](../../../Art/_incoming/astraArt18/fitting/motion417b/review417b.csv) · [416 control](perf416.md)

This fitting study preserves the 416 Amemori GLB and runs the corrections in its own player on port 19229. It changes no selected Release, Unity clip, Drive file or save. The 417 room on 19228 contains an earlier pass. Keep the model and player together.

## Scope

The [game contracts](../../../Data/character-anims/character-anims.json) give 151 distinct actions. The mounted room adds seven directional variants and one sleeve exercise. A pass covers the first duration of each clip at 30 Hz, starting at zero and excluding the duplicate wrap endpoint. A clip with N source samples can cover N−1 intervals. The player retains the original durations, event definitions and secondary-motion solver.

* [Gear and arm correction](../../../tools/acg-character/gear417.js) runs before surface and cloth updates. It handles 88 action entries, including one-handed tools, dual wielding, simultaneous sword and shield, two-handed holds and bow draw. Five unarmed clips use the finger profile only. The existing selector still offers manual tools and off. The player chooses a representative weapon when the contract allows several. Cooking uses ladle and pot, forging uses hammer and tongs, and revival selects the brazier.
* The local fitting archive supplies the mesh files, grip stations and Amemori finger profiles. All 18 embedded files are checked against the archive manifest. Seven unavailable families use labeled approximations on 18 actions. These are GreataxeHammer, Longbow, HeavyCrossbow, HarpoonGun, Blowgun, Sickle and Sling. Projectile and chain paths, environmental contacts and gameplay effects are outside this preview.
* Roll root translations rotate about the first sample onto the intended travel axis, retaining horizontal distance and vertical keys. The field beacon and trap separate at their game events and settle on the preview ground. The pack moves as a complete assembly during the search. This is a draw transform and does not simulate removing each strap or opening a flap.
* The rear shaft screen uses spheres at six joints for long tools. It is a clearance approximation. Palm error compares calibrated grip centers with intended stations. Neither screen measures digit or garment triangle penetration. The source body, elbow rings, hands, pack and attached equipment still require review at full scale through interrupted transitions. Standing controls and equipment screens do not certify the 30 Hz live target.

## Evidence

The CSV supplies the last measured pass, player hash, contact sheet and one-based cell per action. Keep the passes separate. The later passes retested changed families and controls. Screenshots use the first event or midpoint. The CSV records each event even when several occur in a clip.

1. [416 baseline](../../../Art/_incoming/astraArt18/fitting/motion417/match1798209095006829900) and [first full 417](../../../Art/_incoming/astraArt18/fitting/motion417/match1798209545455350000/comparison.json) each covered 159 clips and 5,723 ticks. First-pass manual review included each event image. The largest new grip error was 12.55 mm. Four actions exceeded 0.5 mm. Roll endpoints changed from 1,076 mm of unintended lateral travel to at most 2 mm of lateral hip offset over approximately 3.42 m.
2. [417 focused revision](../../../Art/_incoming/astraArt18/fitting/motion417/match1798209901737574000/comparison.json) covered 30 clips and 1,138 ticks. The [second camera](../../../Art/_incoming/astraArt18/fitting/motion417/match1798209901737574000/sheet0.jpg) includes the handoff of the backpack. Both deployed objects settled at floor level. The rear shaft still approached the torso on several attacks.
3. [417B long weapons](../../../Art/_incoming/astraArt18/fitting/motion417b/match1798210214479754700/comparison.json) covers 33 clips and 1,166 ticks across every long-shaft family, mining and walking. [Event poses](../../../Art/_incoming/astraArt18/fitting/motion417b/match1798210214479754700/sheet0.jpg) and [additional poses](../../../Art/_incoming/astraArt18/fitting/motion417b/match1798210214479754700/sheet1.jpg) use a wider camera for long tools. The offline rig test additionally exercises all 88 equipped actions, including the off switch, both wrist paths, finger controls, grip targets and six-joint shaft screen. Keep the final study separate from the first pass.

## Reproduction

Run from tools/acg-character with the existing CDP session on 19383. Use one room test at a time. The original 416 room must be verified before an initial build.

* On a fresh directory only, run python -B stage417.py --rebuild followed by python -B stage417.py --stage. Start a stopped room with python -B stage417.py --serve. Running python -B stage417.py verifies the active files and HTTP responses. Use node test417.cjs for the offline rig and python -B smoke417.py for the sword and shield deep link and selector.
* Run python -B audit417.py with action IDs without chr_ for a focused replay. Omitting the IDs runs the complete catalog. Each capture writes its own progress.log, served.json, mount.json, trace.json and contact sheets. Use python -B compare417.py MATCH_FOLDER with --partial for focused runs. The historical index is rebuilt with python -B index417.py match1798210214479754700.
