# Amemori sleeve self-contact study 57p

Use idle and walk only. [58q](tailor58.md) carries these grids unchanged and replaces the failed run. For historical comparison use `python -B tools/acg-character/tailor57.py serve p 18434` on a free port.

## Deformation

Idle and walk transport the two stitched panels through the elbow bend. The fixed shoulder fades into a common tube. Each style uses its own moving tip from the gravity and acceleration bake. The free edge responds to the tip along three transported axes. A shared displacement recovers the loaded hem length. These are guided periodic poses. Retiming and interrupted motion do not generate new dynamics.

The running elbow closes too far for the same construction. The sweep trial 57d crossed the arm and skirt. Relax the original loop across both seams, retain the support planes near the arm and spread tension along the hem instead. Trial 57m lowered crossing counts at the cost of severe area loss. Restoring area in 57n put the alternate waist tab through the sleeve at run 4. Trial 57p limits recovery near that contact. It retains median lower-panel grid areas of 92.7% and 93.8% of 56g across the two styles in run. Worst cases fall to 70%. The opening still compresses in all clips. Preserving the hem does not preserve the rim or the printed design.

## Checks

From the repository root use the existing fitting workspace, Python 3.11, NumPy, SciPy, Node and the shared review browser.

    python -B tools/acg-character/tailor57.py inspect p 18434
    node tools/acg-character/check57.cjs Art/_incoming/astraArt18/fitting/tailor57p-room
    node tools/acg-character/check_tension56.cjs Art/_incoming/astraArt18/fitting/tailor57p-room

Set ROOM_CDP_PORT for inspect. Build only into a fresh sibling with a new trial identifier and port. Preserve the 56g inputs and pose cache. The quarter-step test deliberately exits unsuccessfully on self-crossings. It tests both sewn faces per sleeve, excludes shared vertices and checks the wrap. It counts proper triangle crossings on the control grid. It cannot certify coplanar contact, thickness, lining, refined tape, skirt self-contact or continuous time.

| Clip | 56g crossing pairs at keys | 57p pairs at keys | 57p affected single-sleeve samples including quarter steps |
| --- | ---: | ---: | ---: |
| Idle | 15,860 | 0 | 0 / 256 |
| Walk | 34,871 | 0 | 0 / 512 |
| Run | 91,228 | 44,517 | 352 / 352 |

## Failed approaches

- Local smoothing reduced small folds but left distant parts of the same panel crossing. Trial 57d cleared walk grid crossings yet collided with the arm and skirt in run. Retain the ordered sweep for mild bends only.
- Trial 57m reduced running intersections by about 64% against 56g while losing roughly 37% of lower-panel area on average. Reject this trade. Trial 57n recovered area but struck the alternate waist tab at run 4. Trial 57p limited inward recovery there, yet every sampled running sleeve still crossed itself. See [58q](tailor58.md) for the replacement.
- Counts describe triangle pairs, not penetration depth or separate visual defects. No export, equipment, interruption or visual acceptance.

Mounted evidence in Art/_incoming/astraArt18/fitting uses review57paifpnzkx/live.json for run and review57j3hz93v8n/live.json for idle and walk. The latter share all served hashes except the two unused run grids. All eleven 57p routes matched local hashes. The combined.json ledger in review57paifpnzkx passed the 72-sample clock, remount and 48-pose body, hand and outfit checks. The mounted grid self-test still failed run. Body checks use the 56g free-panel scope. The 0.011 mm bound on interpolation error is relative to adjacent key targets only.
