# Amemori action sleeves from 126

This contact study used [126](silk126.md). For the subsequent mining and gait correction see [133](silk133.md). Its player SHA-256 is 9f811ef9c604fa2599c3d71adc449ecf928e5444e9ff026bfe4748122ea9209e. The same dressed GLB is used in every room. This pass is confined to mining, rescue and pickup on Amemori. Retain 126, the earlier controls and the selected Release separately.

## Method

After the fitted skirt, sample both sleeve faces in world space. Evaluate depth against the current pleat envelope. Spread the pressure on the material grid, retaining the facing as a unit. Apply the same world displacement to both layers through their own inverse skin matrices. Reduce very short kinks with a single bounded local bend correction, fading to zero at the supported cuff, facing and stitched hem. Do not feed displacement back to the simulation. Keep 126 gravity, wrist loads, interpolation and actor motion. Gains and the preferred outward directions are estimates. A convex envelope cannot resolve the gap between pleats or the correct side of every deep fold.

- 127 used the same outward field on all three gestures. Pickup improved with minimal arc change. Reject the other two paths. Mean arcs shortened by 36 and 44 mm, with large changes to lip motion.
- 128 applied pressure-dependent yaw. The contact screen increased pleat pairs on all three actions. No full motion claim.
- 129 reduced pressure and aimed forward on mining and rescue. Mining added six pleat combinations and one strap combination. The two mean arcs shortened by 5 and 7 mm.
- 130 attenuated deep, ambiguous contact and released the lip. All measured relative speed peaks retained their frame. Mining and rescue pleat pairs increased by 46 and 8. [Review 130](../../../Art/_incoming/astraArt18/fitting/rain82silk130/review.html).
- 131 concentrates pressure on the middle span and tapers it towards the moving lip. Pickup retains the field from 127.

## Verification

Use Python 3.11+, NumPy, Node and the existing dedicated ROOM_CDP_PORT. Run python -B tools/acg-character/silk127.py VERSION --serve for an existing study only when the corresponding port is free. Omit --serve only for a fresh build. Never overwrite a capture. Run node tools/acg-character/test_gesture.cjs VERSION. Mounted captures require the dressed rig, original equipment, player and model hashes.

Run verify.cjs detail twice with OUT=checkhit and CONTACT=1, then OUT=check and DENSE=1, unsetting unused flags. Both use the eight-action order. From tools/acg-character run gesture_audit.py VERSION, curve122.py ROOM 126, gesture_motion.py ROOM, summary122.py ROOM, review115.py VERSION 126 and play_sleeves.py ROOM 126. ROOM is the absolute study directory. The node review_test.cjs script in ROOM exercises both axes, all eight selections and pause/scrub. The grid is a diagnostic of sampled outer points, separate from real-time play.

Each contact screen uses four instants per clip. Counts are intersecting triangle pairs. Parentheses show worsened and newly affected mesh-pose combinations. The seam-filtered subset belongs to opposing panels. See contacts.json for exact names and times. For motion, remove rigid rotation and translation independently per panel. Exclude two loop samples from mean residuals and check wrap separately. Peak offsets use the free edge relative to row 10 at column 52. Curvature uses the coarse lower grid. Screened surface area is not fabric cut area. A small change in arc or speed alone cannot establish softness.

Open checks include between-sample collisions, full hidden skin, held props, binding coverage, interrupted transitions and settling, alternate outfits, live performance, visual approval and adoption.

## 131 paired motion

[Live room](http://127.0.0.1:18932/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk) and [replay](../../../Art/_incoming/astraArt18/fitting/rain82silk131/review.html). The room starts in walk. Select the action in the normal controls. The replay starts on mining. Node and the existing browser verified both projections, pause, scrubbing and static image decoding.

All 453 samples matched 126 bones, loads, cuff anchors and panel order. The five unrelated clips retained the sampled outer surfaces and primary contact counts. Mean drop matched on each target action. One mining panel reached its peak relative speed one sample earlier. The largest lip residual change at wrap was 0.048 mm. Mean lower area ratios relative to 126 were 0.992, 0.983 and 0.985. Some local strain increased. See regressions.json for 335 panel samples with higher p99 or maximum edge ratio. Review the observed loss of area and the large folds at the waist before adoption.

### Original four contact phases and full motion
| Action | Same panel | Opposing | Excluding seams | Pleats | Kosode | Strap |
|---|---|---|---|---|---|---|
| chr_mine_pick | 18682 → 17567 (0/0) | 5671 → 5642 (4/0) | 5330 → 5317 (4/0) | 10320 → 10133 (28/1) | 6832 → 6827 (1/0) | 514 → 516 (1/1) |
| chr_revive_ally | 28291 → 26307 (0/0) | 8951 → 8730 (3/0) | 8632 → 8427 (3/0) | 14609 → 13957 (51/1) | 6126 → 6091 (0/0) | 503 → 412 (0/0) |
| chr_interact_pickup | 9516 → 9217 (4/0) | 1327 → 1254 (3/0) | 947 → 887 (3/0) | 6841 → 5105 (4/0) | 5707 → 5522 (0/0) | 742 → 742 (0/0) |

| Action | Lower residual mm | Lip residual mm | Bend ° | Speed ratio | Arc change mm | Peak shift in steps |
|---|---|---|---|---|---|---|
| chr_mine_pick | 7.383 → 7.369 | 2.463 → 2.551 | 16.88 → 16.90 | 0.9960 | -2.213 | [0, -1, 0, 0] |
| chr_revive_ally | 8.895 → 8.700 | 5.994 → 5.865 | 19.73 → 19.69 | 0.9950 | -2.544 | [0, 0, 0, 0] |
| chr_interact_pickup | 11.085 → 11.008 | 5.975 → 5.974 | 24.43 → 24.15 | 0.9986 | -0.040 | [0, 0, 0, 0] |

### Eight contact phases

The second pass uses between.cjs with CONTACT=1, BASE126=1 and OUT=between126, followed by the same probe with BASE126 unset and OUT=between. Run gesture_audit.py 131 --between. Both passes step by one sixteenth of a cycle. The second samples the intervening eighths. Load history in each pair is matched. Combined triangle-pair results follow.

| Action | Same panel | Between panels | Pleats | Shoulder strap |
|---|---|---|---|---|
| Mining | 40175 → 37764 | 10340 → 10304 | 25154 → 24303 | 1071 → 1099 |
| Rescue | 51446 → 48019 | 17524 → 17241 | 33604 → 31837 | 704 → 613 |
| Pickup | 12796 → 12138 | 2354 → 2285 | 11996 → 8944 | 1108 → 1108 |

New combinations include mining pleats .039 at 0 and .019 at 1.021 s, mining strap at 0.583 s, rescue pleat .019 at 1.325 s and rescue panels .001 and .002 at 1.546 s. The latter remains after excluding common seams. Increased existing or new pleat combinations number 67, 107 and 7 respectively. Six pickup same-panel combinations worsened. See between/contacts.json alongside contacts.json. Keep this candidate separate from 126.
