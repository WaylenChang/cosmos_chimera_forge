# Tailor 53 sleeve handoff

[Open the local fitting cycle](http://127.0.0.1:18404/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&pose=sleeve). **Pending visual review.** The user confirmed the [43 opening direction](tailor43.md). The later fold sequence is a candidate. Keep [39 gait](tailor39.md), authored idle and Paint Release separate. The requested [gait transfer](tailor56.md) retains this cycle as a separate control.

## Design contract

Use one front T cut per style across actions. Preserve the diagonal hem, continuous opening, forearm direction, cloth quantity and motif placement. Natural gravity takes priority over matching the sketch or a fixed number of pleats. The corner falls to the vertical through the moving mouth, then gathers toward the torso. Let the lower panel, middle and upper panel follow. Favor one broad inward fold. Open from the arm down on lift. Inspect the rear panel and axial view independently.

The native T-pose icon drives a 6.2 s study at 30 Hz with pack off. Lower on frames 18–78 and lift on 108–168. Drag to orbit, pause and scrub. As in [50](tailor50.md), open the left and right upper arms by 0.235 and 0.215 radians at the study endpoint. This changes absolute hand positions. The solver uses damped pose progress, calibrated idle heights and shared tension across both faces. It approximates drape. See [gravity review](../../../.agents/skills/gravity-drape-review/SKILL.md).

## Decisions and failures

| Evidence | What changed the next decision |
| --- | --- |
| [43](tailor43.md), [44](tailor44.md), [45](tailor45.md) | The approved lip hid chaotic rear folds. Stacking sections improved one rear pose. The original right hem still measured 280 mm at idle, 504 mm at T and 774 mm in running. Check the same material across poses. |
| [46](tailor46.md), [47](tailor47.md) | A 22 mm inner hem adjustment interprets the front sheet. Stable area and perimeter hid a 351–401 mm middle path. Constrain neighbouring paths too. Replace video-only review with the native pose icon, reversible playback, seek and free orbit. |
| [48](tailor48.md), [49](tailor49.md) | Early loading overstretched the middle. Rearward gathering was rejected. Roll toward the torso and compare signed inward and rear offsets. Excess inward roll hides the low corner. |
| [50](tailor50.md) | Normal idle buried silk in the skirt. Forcing the hem out crossed the hand. The wider study still failed because the right tip rose 39 mm while the wrist descended. Preserve that failed control. |
| [51](tailor51.md), [52](tailor52.md) | World-height constraints stopped the rising hem. Simultaneous gathering still looked forced. Delay by material depth, then ease clearance to remove the frame 138 return jump. |
| 53 trials a–e | Early guides stretched the middle and let it rebound above the tip. Settle on the plumb line before bending. Project both faces together. Extra length iterations reduced a 3.27 mm transient hem excess. Preserve trials and initial bake separately. |

## Replay

Run from the repository root. Use the pinned archive first. The checker needs local fitting assets, the full patch chain and the recorded grids. If missing, recover matching copies using [input recovery](motion-lessons.md#restore-the-right-inputs). Keep a fresh rebuild separate from historical evidence.

    python -B tools/acg-character/verify_sleeve53.py
    python -B tools/acg-character/tailor47.py --version 53 --serve

Start the server only if the intended room is absent and port 18404 is free. In another terminal run the following checks. For capture use Node with built-in WebSocket, set ROOM_CDP_PORT to the verified existing dedicated Chrome debug port, and choose an unused output filename.

    python -B tools/acg-character/verify_sleeve53.py --live
    python -B tools/acg-character/verify_sleeve53.py --capture Art/_incoming/astraArt18/fitting/tailor53-room/review-new.json

The first command checks archived samples plus five served routes. Only capture opens a new isolated tab and resamples. REVIEW lines identify unresolved diagnostics. A successful exit confirms the checked identities and measurements, without granting visual acceptance.

## Rebuild

The solver and player are distinct. Stage the solver in a fresh fitting sibling on an unused loopback port. Use the generated audit.js and audit.cjs. Avoid copying old probe.js, run.cjs or partial-cache flags. Example PowerShell commands follow.

    $d = 'Art/_incoming/astraArt18/fitting/tailor53-replay'
    python -B tools/acg-character/tailor47.py --version 53 --solver $d --port 18405
    python -B tools/acg-character/stage_astra22.py serve $d

In a second terminal define the same $d and ROOM_CDP_PORT. Stop on any failed command. Choose a fresh OUT on retry.

    $env:OUT = 'full'
    node "$d/audit.cjs" detail amemori_sumiha
    python -B tools/acg-character/tailor47.py --version 53 --check "$d/full"

The standard player reads tailor53/final and runs from tailor53-room. Use --stage only for a missing player directory. A fresh solve needs its own served receipt. The archived solver and reconstructed source differ in whitespace. Never replace frozen hashes with a new run. The archived final reused clock-matched samples already within 0.015 mm of target hem length.

## Evidence and next review

Measure column 56 at rows 40, 32, 24 and 16 from corner to arm. The centre of each face pair approached the plumb line within 1 mm at frames 31, 36, 40 and 44. On lift the upper edge aligned at 145 followed by 149, 153 and 158 or 159. Check both passes and actual heights at the 51 free hem stations. The maximum baked deviations were under 0.011% for combined shell area, 0.006% for the shared hem and 0.018% for row 30. Nine screens per style found no body or hand pairs. At idle 9 original and 10 alternate garment pairs remain near the skirt and sling.

The 102 live samples include original, alternate and original remount. Sampled lip deviation stayed below 0.003 degrees. The free hem showed under 0.009 mm upward travel during descent. Review the alternate left row at frame 72.5 (0.943 mm difference from key 72) and the alternate right face from 132 to 136 (5.058 mm opposite travel). These are sampled differences. Inspect per-face strain, shear, lining, self-contact and rendered folds before judging severity. Stable centrelines and aggregate paths do not establish local conservation.
