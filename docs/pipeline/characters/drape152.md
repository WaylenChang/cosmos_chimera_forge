# Amemori cloth handoff through 152

[Open mining](http://127.0.0.1:18953/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=mine_pick) · [Matched views](../../../Art/_incoming/astraArt18/fitting/rain82drape152/review.html) · [Earlier controls](motion-lessons.md#amemori-secondary-motion)

For current mining work use [155](drape155.md). This archive covers 148 through 152. Visual approval, continuous clearance, transitions, alternate outfits, live throughput, export and adoption remain open. Keep the selected Release in [MEMORY.md](../../../MEMORY.md) separate.

## Resume

From the repository root with Python 3.11+, NumPy and Node, run `python -B tools/acg-character/resume_drape152.py`. This checks stored 151 and 152 players, probes, GLBs, mounts, results, hold and stroke. Add `--history` for 148–150 and `--live` for both served 152 files. A matching server confirms identity only. Review the actual motion.

If port 18953 is free and the room is stopped, use the same command with `--serve` in a persistent process. It serves existing files. The versioned builders write fixed destinations even with `--serve`. Preserve the archive and use a new sibling for revisions. Recover missing local inputs from matching backups. Never regenerate pins to silence drift.

- Preserve `Art/_incoming/astraArt18/fitting/`, including the rooms below, `hang61fit63c`, props and the shared player dependencies. Source and evidence in ignored folders need separate backup. [Pinned files](../../../tools/acg-character/cloth152_pins.json) identify the verified set.
- Test recovery with `python -B tools/acg-character/test_resume_drape152.py`. It rebuilds the Amemori players and probes for 148–152 in temporary storage from 147 (allow 1 GB free). It does not regenerate captures.
- To collect fresh evidence, use one existing dedicated Chrome session, its verified `ROOM_CDP_PORT` and a new `OUT` directory for each run. Run `node verify.cjs detail` inside the study. Clear inherited probe flags first. Default captures the hold. Set only `CYCLE=1` for the stroke or `SLEEVE=1` for arm triangles. `BASE151=1` targets the control from 152. Serialize heavy captures. Review HTML contains recorded frames.
- To check a fresh 152 set, use a lowercase stem for the hold and prefix its capitalized form with `arms` for the arm capture. Pass the stem to `check_drape152.py`. This compares to stored control evidence. The pinned resume and review scripts continue using the archived set.

## Select evidence by defect

| Room suffix after rain82 | Evidence | User correction and decision |
|---|---|---|
| [silk147](sleeve-arm.md#candidate-147) | live | Shoulder and sleeve control. Preserve other action branches. |
| [hem148](hem148.md) | audit | Apply sleeve-like softness to thicker pleats. Preserve waist attachment. Limit collision repair to skirt against both legs, including hidden skin. |
| [hem149](hem149.md) | drape | The skirt was too puffy. Use all four original portraits. Reduce depth more than frontal width. Recheck both returns after narrowing. |
| [fall150](fall150.md) | control, motionD, checkD, arm149, armD | Slightly thicken the sleeve and inspect gait visually. Compare entry, reversal and release. Run contacts persist in frames 0–4. |
| [join151](join151.md) | return3, cycle3, arms3 | A pinched opening persisted after impact. Release along the arm tangent and carry the binding orientation. |
| drape152 | control, soft, cycleSoft, armsSoft | The user still saw folds after the opening improved. Inspect the whole unsupported middle, both profiles and dressed view. The control in this folder belongs to 151. |

The last six-action skirt audit was on 150. The later mining changes retained sampled walk and run sleeves. Do not transfer the old skirt clearance claim to a changed player without repeating the skirt test.

## Mining regression

Compare the nominal 35-step stroke and recovery with the same stroke held at sample 18 for 42 more steps, about 1.4 seconds. The hold freezes the actor while cloth time advances. Confirm support stability on fresh captures. Use [impact and settling](../../../.agents/skills/gravity-drape-review/SKILL.md#impact-and-settling) before tuning.

- A clear tip missed the left return at rows 16–22. Inspect both walls, rows 7–40 and columns 28–56 of this 41 by 57 cut. Across eight surface samples the maximum accumulated upward increments per column fell from 20.92 mm to zero. Longitudinal turns over 75 degrees at the end of the hold fell from 111 to 11. These are local diagnostics, not universal thresholds.
- Keep the 151 join. Spread bending along both axes and longer spans. Rotate shallow segments toward descent and bias free strips toward the vertical. These are artistic constraints. Gravity, drag and sleeve loft stay unchanged. Reject curve alone (remaining rise), bias alone (angular folds), wide (shelf), hang and arc (too little motion), and grain (sharp bends returned).
- Hold drop increased by 69/53 mm right/left. Peak tip distance from final hold decreased from 62.8 to 55.2 mm. Near-body upturn samples fell from 73 to 33 with none newly positive. All 35 mining samples had closed sampled joins and zero detected arm hits.
- **Next review:** recover length without recreating the fold. Left binding arc shortened by 42.5 mm at hold and up to 45.8 mm across sampled panels and times. Estimated hold area changes by panel were +1.56%, −1.65%, −3.01% and −5.25% using two triangles per grid cell. Check material strain, swing, local creases and contact again.
