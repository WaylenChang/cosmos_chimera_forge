# Amemori free sleeves 133

[Mining](http://127.0.0.1:18934/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=mine_pick) · [Walk](http://127.0.0.1:18934/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk) · [Run](http://127.0.0.1:18934/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=run) · [Matched replay](../../../Art/_incoming/astraArt18/fitting/rain82silk133/review.html)

Local candidate only. Preserve the [131 control](silk131.md), other clips and Release 63c. The user saw upward mining hems and rigid walking and running even after contact metrics improved. Do not start a collision pass or parameter sweep. Reproduce the defect and test a single cause.

## Runtime ownership

131 used interpolated gait grids in sleeveCycle47.apply followed by strip rotation in cloth86.sleeve. Mining used the general path and late corrections. A moving intermediate grid did not establish final hem motion. Trace sleeveFinishes after skinning, including binding and prints.

In [silk133.py](../../../tools/acg-character/silk133.py), active132 selects the three clips. The function named hanging132 comes from [hanging133.js](../../../tools/acg-character/hanging133.js). Do not substitute the rejected 132 source. For these three actions keep the supported upper and rear edges. Replace the free span after skinning with two world-space 15 by 11 particle sheets sharing the hem. Use cut lengths for stretch, shear and weak bending chords. Substep at up to 1/120 s. Motion reaches the panel through moving pins. The free span bypasses the old strip rotation, swing and pressure corrections. 132 overran the support at running reversals. 133 includes quadratic drag against air moving with the upper sleeve and allows more slip below. Air velocity and 80 g/m² are estimates. No collision tuning.

Warm up one cycle and sample the next at about 30 Hz. Then hold the mixer at the start pose for one second while fitting time advances. Check both shell faces, both arms, columns 24–56 every fourth column. An upturn means row 40 sits above row 30 at that station. Local motion removes each panel's proper rigid transform before taking RMS over rows 10–40. The control and candidate used identical bones and times.

| Clip | Upturns 131 → 133 | Mean drop mm | Local mm per step | 133 first → last five held steps RMS mm |
|---|---|---|---|---|
| Mining | 8 → 0 / 1260 | 205 → 227 | 7.23 → 8.95 | 5.85 → 2.52 |
| Walk | 6 → 0 / 1152 | 125 → 206 | 2.07 → 5.87 | 12.04 → 2.75 |
| Run | 179 → 52 / 792 | 152 → 197 | 13.68 → 19.77 | 34.83 → 3.53 |

## Read the evidence

- Run still turns up at zero-based steps 0–2, 8–13 and 18–21 of 22, worst 76 mm. The earlier five-step count averaged faces and hid reversals. The replay shows every second moving sample and omits the hold. Use the numeric trace for odd steps.
- Only walk passed the sampled stationary-support check. The column 52 hem centres moved about 83 and 50 mm over five held steps and reversed. Horizontal correlation showed no consistent positive lag. Motion remained after one second.
- The one-second mixer hold is confounded for mining and run. Sampled pins drifted 1.04 and 35.55 mm. Run bones changed too. The last table column describes observed displacement only. For a new settling claim lock the final support transforms and pin coordinates while advancing the cloth clock. Verify them before interpreting decay.
- The mounted mining clock advanced. Sustained frame rate, transitions, alternate clothing, contacts, visual approval and adoption remain open.

## Resume from the repository root

1. Run `python -B tools/acg-character/resume_silk133.py` first. Add `--json` for per-panel counts, coarse arc, relative travel and hold flags. The 0.01 mm sampled pin tolerance detects numerical drift. It is not a visual acceptance threshold.
2. Run `python -B tools/acg-character/silk133.py` to verify the generated player and three GLBs. If port 18934 is free and the service is down, add `--serve`. Then run `python -B tools/acg-character/resume_silk133.py --live`. Stop on mismatches. Restore matching files before changing any pin.
3. Preserve the ignored local directories under Art/_incoming/astraArt18/fitting. The 131 player and verify.cjs are build inputs. The **131 capture** is in rain82silk132/control. The **133 capture** is in rain82silk133/live. Keep the probe, receipts, stage, shared room files and model copies. Git alone cannot recover these folders. Build only to an absent destination.
4. Reuse the existing Chrome session via ROOM_CDP_PORT. For a new sibling use its own verify.cjs, expected player and port, and the exact probe132.js as motion.js. Set OUT to a fresh directory name. Leave BASE131, CONTACT and DENSE unset. Run `node PATH/verify.cjs detail` and `python -B tools/acg-character/resume_silk133.py --compare PATH/OUT` with the actual capture path. A changed probe needs a new matched pair. The legacy audit132.py writes a replay against 131 and overwrites motion.json and review.html. It does not compare to 133.
5. Run `python -B tools/acg-character/test_resume_silk133.py` after changing diagnostics.
