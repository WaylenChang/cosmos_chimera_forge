# Amemori climbing sleeves 87

[Climb movement](http://127.0.0.1:18887/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=climb_move) · [Climb hold](http://127.0.0.1:18887/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=climb_idle)

Local player revision of [Cloth 86](cloth86.md), original outfit, pack on. Keep the GLB, actor motion and prior players intact. This repair targets chr_climb_idle and chr_climb_move only.

## Cause and repair

The world-space grid already fell under gravity. The last cuff operation then projected the hanging edge onto the forearm cross section. A one-sided roll constraint could send the hem upward when the arm was raised. [Climb 87](../../../tools/acg-character/climb87.js) keeps the opening around the forearm, allows the hanging portion to move along its axis and turns the material toward world down with the live grid's inertial deflection. The two faces spread around the arm before sharing a common lower seam. The original binding, lining and motif updates still run.

Use world-space heights after skinning on both panels of each sleeve. For the opening compare row 10 with row 40 at column 56 and sum positive rises between consecutive rows. Check intermediate columns separately. An upward tip can be hidden by averaging the whole panel.

## Replay

Run from the repository root. Reuse the existing Chrome test session. Provide ROOM_CDP_PORT and a fresh OUT per run. Keep both local servers available. Use the [read-only handoff](motion-lessons.md#amemori-secondary-motion) before staging changes.

~~~powershell
python -B tools/acg-character/resume_amemori.py
# Run the following in a separate terminal only if stopped
python -B tools/acg-character/rain82.py rain82climb87 18887 --serve
~~~

Run node Art/_incoming/astraArt18/fitting/rain82climb87/verify.cjs detail. Use BASE86=1 only for the control. Set DENSE=1 only for the final candidate at approximately 30 Hz including wrap. Use CONTACT=1 with DENSE unset for the separate triangle screen. The control and early trials used approximately 12 Hz. The matching contact grid uses four phases per clip.

~~~powershell
# Optional image extraction overwrites the matching JPEGs
python -B tools/acg-character/verify_climb87.py base154745 dense155555 finalHit155625
python -B tools/acg-character/report_climb87.py base154745 bend155404 hitsBase154847 finalHit155625
~~~

Earlier try155003 and measure155208 trials left excessive face crossings or opening stretch. The bend155404 player predates the optional direct clip URL. The contact screen counts nonadjacent face intersections per visible named mesh, between the two main panels and against selected nearby clothing. It excludes generated trim, full skin, coplanar contact, containment and swept contact. The forearm proxy measures distance to a line segment for outer free material only. No alternate outfit, transitions, other LODs or engine acceptance.

## Results

The dense dressed replay passed 62 hold and 33 movement frames including wrap. Minimum finished opening drop (left/right) was 291.7/287.05 mm in hold and 290.32/289.63 mm in movement. Neither edge reversed upward below row 10. The baseline reached 261.2 mm above the reference in hold and 154.5 mm above in movement. The free panel sample from row 16 and column 36 stayed at least 98.55 mm from the approximate forearm axis. This does not measure skin clearance. The paired 12 Hz screen shows opening arc variation from 345.5 to 391.3 mm and individual main panel areas from 0.1815 to 0.2737 square metres. Stretch and area conservation remain open.

| Triangle pair screen | Hold 86 to 87 | Move 86 to 87 |
|---|---:|---:|
| Same panel | 1659 to 1536 | 3057 to 3081 |
| Opposing panels | 458 to 467 | 504 to 488 |
| Strap | 792 unchanged | 868 unchanged |
| Pad | 1122 unchanged | 1180 unchanged |
| Kosode | 321 unchanged | 618 unchanged |

No newly affected mesh pair at the eight matching phases. Local self-contact persists. See [control](../../../Art/_incoming/astraArt18/fitting/rain82climb87/dense155555/chr_climb_move_86_front.jpg) and [revision](../../../Art/_incoming/astraArt18/fitting/rain82climb87/dense155555/chr_climb_move_87_front.jpg).

See [garment motion 88b](motion88.md) for the separate moving-support trial and contact regressions.
