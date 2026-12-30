# Horizontal stance preview

[Amemori](http://127.0.0.1:19859/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit) · [Roen](http://127.0.0.1:19859/character-skill-demo.html?character=chr_protagonist_roen&version=local:chr_protagonist_roen:astra_fit) · [Yeh](http://127.0.0.1:19859/character-skill-demo.html?character=chr_protagonist_yeh_chengxi&version=local:chr_protagonist_yeh_chengxi:astra_fit) · [Vertical control](shared-support.md)

Keep the 19858 control and its receipt. The 19859 sibling inherits its shared, measured-height and role curves. Rebuild only after audits stop and a matching vertical control is available. Run python -B tools/acg-character/stance_room.py --build then --live against the existing server. Use --serve only when absent. Do not change adoption pointers.

## Scope and interpretation

The [solver](../../../tools/acg-character/stance_xz.py) estimates a constant ground velocity per clip from bilateral sole movement. X and Z in m/s are (0, 1.20) for walking, (0.195, 3.99) for running, (-0.375, 0.75) for sneaking, (0, -0.435) for crouched movement and (0, 0) for jumping. These estimates are shared between control and candidate. Verify against actual game displacement before deployment.

Track the lowest indexed material point into the next key. Subtract treadmill movement before fitting a smooth horizontal correction bounded by each ankle's original extrema and reach. Protect jump samples 10–21. Keep foot world rotation, toe motion, root, pelvis, timestamps and the existing knee plane reference. During double contact a reversing shoe can clear the floor by up to 13 mm if the opposite sole is supporting. Avoid flattening the ankle arc. The fit retains the uncorrected horizontal track if the candidate worsens full-mask distance or peak. Barefoot left walking on Amemori and Roen used that fallback.

[Offline table](../../../Art/_incoming/astraArt18/fitting/shared-motion-828-ik-xz/acceptance/offline.md) · [Switch captures](../../../Art/_incoming/astraArt18/fitting/shared-motion-828-ik-xz/acceptance/switches/) · [Mounted results](../../../Art/_incoming/astraArt18/fitting/shared-motion-828-ik-xz/acceptance/audit/results.md) · [Supervisor](../../../Art/_incoming/astraArt18/fitting/shared-motion-828-ik-xz/acceptance/audit/status.json)

The five actions improved on aggregate per actor and style. The short mounted comparison on Yeh agreed with the fixed-mask offline sums to 0.04 mm for walking and sneaking. The worst remaining common interval is about 142 mm on Yeh's sneak. The previous control recorded arm and torso intersections on Amemori and a left hand vs upper leg contact during jumping. Check the per-frame evidence separately from equipment and visual approval. Roen still brings hands near the buckles in the switch capture. The prior full running tests missed 30 FPS for every actor. The previous webbing screen excluded Amemori.

The [terminal audit](../../../Art/_incoming/astraArt18/fitting/shared-motion-828-ik-xz/acceptance/audit/status.json) completed eight phases. All three runs missed 30 FPS. Use the [recalibrated results](body-profile-1229.md#acceptance) for the revised bodies.
