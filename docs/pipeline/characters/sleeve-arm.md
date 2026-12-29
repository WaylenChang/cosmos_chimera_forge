# Amemori sleeve handoff

For later studies see [skirt and gait](drape152.md) and [mining sleeves](drape155.md).

## Candidate 147

[Mining](http://127.0.0.1:18948/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=mine_pick) · [Running](http://127.0.0.1:18948/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=run) · [Matched replay](../../../Art/_incoming/astraArt18/fitting/rain82silk147/review.html)

Local study only. The user narrowed the follow-up to mining and running. Preserve natural inertia, gravity, local bending and the sleeve-to-coat join. Avoid arm penetration. Defer unrelated contacts. Keep 141 walking, 131 rescue and pickup, the original outfit and Release 63c. Visual approval, continuous clearance, interruptions, timing and export remain open.

| 141 to 147 | Free upturns | Near-body upturns | Peak rise mm | Drop mm | Local RMS mm/step | Shoulder median / max mm |
|---|---|---|---|---|---|---|
| Mining | 9 to 0 | 201 to 69 | 53.1 to 10.5 | 184 to 190 | 9.05 to 8.88 | 5.9 / 40.9 to 1.5 / 2.4 |
| Running | 46 to 0 | 123 to 0 | 50 to 0 | 167 to 176 | 19.46 to 18.95 | 2.3 / 8.8 to 1.9 / 8.8 |

No new upturn samples or detected arm crossings. Walking grids matched, including 66 near-body upturns. Mining retains 45 right and 24 left near-body upturns. Review shoulder stretch before further changes. Maximum root travel per step fell from 132 to 70 mm, but the largest four-column root span rose from 91 to 108 mm. Coarse upper/lower area per face changed from 271/719 to 284/748 square centimetres in mining and 243/707 to 243/708 in running.

## Recovery

From the repository root with Python, NumPy and SciPy, run the following read-only checks.

```powershell
python -B tools/acg-character/resume_silk147.py
python -B tools/acg-character/resume_silk147.py --live
python -B tools/acg-character/test_resume_silk147.py
```

- Start offline. Add `--json` for per-clip details. The live check verifies the 147 player and model on port 18948. If offline and the port is free, start `python -B tools/acg-character/silk_arm.py 147 --serve` in a persistent process. Stop on mismatches.
- Preserve the ignored rooms in `Art/_incoming/astraArt18/fitting/rain82silkN`. Restore matching copies of 133 (player, runner and three GLBs), 134 (shoulder probe and shoulder capture), 141 and 147 (stages, players, GLBs, probes, runners, live captures and receipts). Keep shared room inputs and archived replays. Git alone cannot restore this evidence. Build only into an absent destination.
- [Builder](../../../tools/acg-character/silk_arm.py) injects [147](../../../tools/acg-character/hanging147.js) and [141](../../../tools/acg-character/hanging141.js) into the verified 133 player. The wrapper selects 141 for walking. Preserve reset on clip changes. The 159th sleeve-cycle overlay, 276 bones, bend bands and original dressed slots must be present.
- For a revision, register an unused version and sibling solver, build and serve its own room. Reuse Chrome via ROOM_CDP_PORT. Use a fresh OUT, clear BASE133, CONTACT and DENSE, then run `node PATH/verify.cjs detail`. BASE133 selects 133 even in the 147 runner. Never relabel that capture as 141. Run `python -B tools/acg-character/resume_silk147.py --compare PATH/OUT --json` for a matched trial against 147. Review deltas manually. A changed shoulder mesh, pose history or probe needs new paired evidence.
- `check134.py N` writes metrics.json and review.html from live captures. For N >= 142 it compares to 141. Reserve it for intentional replay generation. The replay skips odd steps. Never use its frame rate to claim live performance.

## Measurement

Warm one cycle and sample the next at about 30 Hz. Compare 35 mining, 32 walking and 22 running poses with identical times, bones and panel order. The 31 hold steps per action do not prove settling unless supports and bones remain stationary.

- On each face count row 40 above row 30 every fourth column. Separate 0–20 from 24–56. Record upward increments, new step/face/column samples, drop, arc and motion after removing rigid movement. A descending tip can still contain a reversed bend.
- Check crown and bottom closure separately from shoulder proximity. The 133 shoulder capture is valid only while those covers and transforms are unchanged. Compare column 0 at rows 0, 5, 10 and 15 with same-side shoulder vertices. Nearest distance cannot prove a watertight seam. Refit patch indices after any topology or vertex-order change.
- [Arm probe](../../../tools/acg-character/arm134.js) copies the full skin index and restores dressed coverage. Include triangles with a vertex dominated by an arm bone. Test edges in both directions against shell, lining and binding after skinning. Count each intersecting sleeve triangle once per pose. Coplanar and swept intersections, separate axial lip, prints, hands and other layers are outside this check.

## Candidate 141

[141 replay](../../../Art/_incoming/astraArt18/fitting/rain82silk141/review.html) compares against the 133 capture in 134/control. Left/right intersecting triangle samples fell from 30928/33693 in mining, 6942/7225 in walking and 16673/14205 in running to zero. Mining gained nine free upturns. Running retained 46. Clearance did not establish natural motion or stable attachment.

## Failure history

| Study | Evidence and decision |
|---|---|
| [131](silk131.md) to [133](silk133.md) | The user still saw stiff gait and a lifted mining hem. 132 overshot reversals. 133 used world-space stitched sheets, moving pins and relative air drag. Preserve one gravity term. |
| 134–135 | Independent projections split the crown by up to 1.9 mm. Sharing the crown closed it, but the inner elbow inset ran backwards. |
| 136–138 | Shorten the inside path and fan the outside around the elbow. Vertices missed spans across the arm. Blending incompatible directions in 137 introduced crossings. Midpoint contact in 138 helped, but the mining root pulled away. |
| 139–141 | General bending resistance increased peak rise. Fixed anchors in 140 could become buried. Blending exposed neighbours in 141 improved proximity but switched patches during reversal. |
| 142–144 | Releasing the rear let the forearm through. 143 kept support and rotated adjacent stations around their midpoint. Releasing the last four stations in 144 caused upper-arm crossings near the root. |
| 145–146 | A longer chord spread the bend. Repeated nearest-patch selection increased the largest mining root step to 160 mm. Use fixed neighbourhoods chosen by bind distance and minimum clearance over the stroke. See the local 142/stations.py diagnostic. |
| 147 | Rotate the supported rear return toward a shared tip during mining. Share the turn over short and longer chords before contact projection. The downward preference is an artistic bias. Validate final geometry and stretch separately. |

Keep rejected rooms and the cancelled sweep stopped. Use the [general fitting procedure](../../../.agents/skills/gravity-drape-review/SKILL.md#sleeve-roots-and-turned-hems) for other garments.
