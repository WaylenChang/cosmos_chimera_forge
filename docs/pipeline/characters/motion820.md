# Amemori 820D · movement and defense

[Open the room](http://127.0.0.1:19694/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=adv_sword_2h_walk) · [819D control](motion819.md) · [Movement report](../../../Art/_incoming/motion820/820d/movement/movement.md) · [Progress](../../../Art/_incoming/motion820/820d/movement/progress.log)

This is a private player and model pair. Use Combos for 大劍移動格擋, 火炮移動格擋, 弓移動格擋 and 旗幟移動格擋. Use Actions for direct changes. Studio prefix 751a7400 and GLB prefix 6789e302 identify the pair. Keep 819D, Release 326, game integration, saves and adoption pointers unchanged.

## What changed

- The [builder](../../../tools/acg-character/motion820_stage.py) reads the pinned 819D files. Only the sibling entries are replaced. [Integrity](../../../Art/_incoming/motion820/820d/integrity.json) covers 57 defensive takes and 1,596 unchanged takes. All 668 routes and 34,876 shared movement keys were checked. [Mounted prefixes](../../../Art/_incoming/motion820/820d/props.json) cover 653 branches. The [menu](../../../Art/_incoming/motion820/820d/check-1798399046624/menu.json) recorded 1,530 action buttons, 1,535 combo buttons and no missing action.
- Keep the 819D grip exceptions. The greatsword rises gradually through the knee crossing. The support hand passes around the guard and opens onto the broad face. The main grip stays at +52 mm. The banner releases its support fingers before crossing the fixed grip. Transfer both axe grips together to avoid locking the elbows. [Six shaft tests](../../../Art/_incoming/motion820/shaft/README.md) include the earlier failed exchanges.
- Share the lift between the clavicles and the arms. Solve both hands around the same moving center in chest coordinates. Read the intended landing pose at the end of the blend without advancing the clock. Transport axial roll down the forearm while keeping the hand socket. The left hand rotates around the inclined handle, then settles into support. Use the [stock study](../../../Art/_incoming/motion820/stock/README.md) and the [SMG and launcher follow-up](../../../Art/_incoming/motion820/stock/extra.md) for the cylinder offsets and rejected arcs. The launcher's cylinder differs from the other ten. [Other weapons](../../../Art/_incoming/motion820/other/README.md) include a bow roll around the two-hand line to clear the thigh and 24 defensive takes with revised bend planes.
- For an ordinary same-loadout movement switch allow 10 ticks, 12 for the bow, 13 for the greatsword and 14 for two-handed guns, subject to the clip cap and inherited heavy minimum. The existing input queue waits for the previous blend to finish. A [four-weapon interruption screen](../../../Art/_incoming/motion820/820c/check-1798398948595/metrics.json) on 820C submitted a reversal during the blend. The next clip needed 6–10 further ticks. Preserve this distinction from immediate cancel. The 820C tests used the previous SMG and launcher work. The unserved 820 draft had a missing IK seed reference and was superseded.

## Paired room evidence

[819D baseline](../../../Art/_incoming/motion820/819d/) · [820D paired records](../../../Art/_incoming/motion820/820d/check-1798399046624/paired.json) · [Dressed views](../../../Art/_incoming/motion820/820d/check-1798399046624/)

Original buttons, 30 Hz, walking tick 15 to block tick 16 to run tick 15, 34 poses per comparison. Each sequence keeps the same actor and three worker counters. Exclude the earlier equipment exchange. The single 819D batch stopped at the sickle-to-blowgun loadout change. A second tab in the same browser began on the blowgun and supplied the four remaining controls. The two receipts together cover 40 default loadouts including unarmed. These are discrete samples. A hand moving along a handle can legitimately travel relative to the weapon.

| Loadout | Peak wrist bend 819D → 820D | Largest hand step in world space, mm | Largest local arm step in 820D |
| --- | ---: | ---: | ---: |
| Greatsword | 81.24° → 64.35° | 242.85 → 106.45 | 30.28° |
| Banner | 129.15° → 60.58° | 180.31 → 136.22 | 30.52° |
| Bow, line | 111.09° → 69.12° | 424.38 → 86.36 | 44.63° |
| Cannon, arc | 164.66° → 76.22° | 294.29 → 87.74 | 55.61° |
| SMG | 161.54° → 81.99° | 370.71 → 76.41 | 42.23° |
| Shoulder launcher | 80.96° → 77.41° | 161.09 → 86.96 | 48.04° |

The arc cannon's first-frame hand displacement fell from 53.291 mm to under 0.001 mm. The largest sampled seam across all six was 0.001 mm at the recorded precision. The banner's largest weapon-relative support step increased from 79.09 to 109.97 mm during the release. Inspect the free hand separately from the stationary grip. The [greatsword skin check](../../../Art/_incoming/motion820/820d/check-1798399046624/sword-contact.json) found no tested blade, guard, body or self intersections in the 34 poses. Minimum left-hand edge clearance was 23.82 mm. These checks exclude most garment contact.

## Remaining limits

- [Reopened launcher and SMG tests](../../../Art/_incoming/motion820/gun/mounted-skin.json) use the final player functions on a local Three.js skeleton. For walk to guard, run to block and their returns, 24 of 120 sampled poses still showed weapon/body intersections. They lie at samples 0–2 of entry and 12–14 of release next to the original movement. The diagnostic key is the sample number divided by four. The middle and defense endpoints cleared the tested pairs. Changing carry requires rechecking the matching attack prefixes.
- The bow still has right arm to torso contact near the original gait. Banner finger skin intersects the shaft near the closed grip even where the glove clears it. The bow string, clothing, pack, all alternate blade choices, arbitrary activation times, continuous collision and anatomical limits on each independent axis remain open. A wrist angle here measures the forearm against the longitudinal palm axis. Assess the actual shoulder, forearm twist and silhouette before accepting a gesture.
- [Continuous replay](../../../Art/_incoming/motion820/820d/live/review.json) and [launch order](../../../Art/_incoming/motion820/820d/live/launches.json) are independent of diagnostic stepping. The two original presets completed in order. Both cold and warm throughput windows passed. Both presets still failed pacing with two gaps above 66.67 ms each, four in 1,452 intervals. The worst gap in each run was during startup on the default greatsword walk. One later gap occurred in each warm window. [820C](../../../Art/_incoming/motion820/820c/live/review.json) also failed. The captures do not isolate a single cause.

| 820D sequence | Cold / warm FPS | Cold median / P95 / worst ms | Peak / final debt ms | Ready ms |
| --- | ---: | ---: | ---: | ---: |
| Greatsword | 30.024 / 30.005 | 32.95 / 43.02 / 77.98 | 197.73 / 0.79 | 10,618 |
| Arc cannon | 30.014 / 30.041 | 32.90 / 44.09 / 95.94 | 107.75 / 0.58 | 10,090 |

## Reproduction

From the root use Python with -B -X utf8. The 820 scripts default to ROOM820=820d. Use motion820_stage.py --verify for a live comparison, --serve for the stopped room and --audit to compare channels, mounts and prefixes. Use motion820_matrix.cjs with Node, stage 820d and mode shots for a focused capture with STEMS820 set to a comma-separated list. Give the resulting folder name to motion820_compare.py or motion820_contact.py. Keep original receipts. Use a fresh BATCH820 for each new batch.

The [supervised recorder](../../../tools/acg-character/motion820_batch.py) schedules walk, run and sneak against guard, block and parry in both directions. This produces 18 transitions per default loadout, 720 scheduled. Read [the status log](../../../Art/_incoming/motion820/820d/movement/progress.log) and [per-route results](../../../Art/_incoming/motion820/820d/movement/routes.json) for actual coverage. Each row requires the original buttons, the expected destination, sequential body and worker counts, finite joint rotations and completion of the blend. Results include deliberate sliding as well as defects. Do not treat a completed row as artistic approval. The supervisor monitors worker exit and stalls, writes errors and invokes the existing Windows alert. Reuse the dedicated browser on port 19383. Avoid competing capture runs.
