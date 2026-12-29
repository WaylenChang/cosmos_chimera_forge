# Amemori garment motion 88b

[Open the dressed climb room](http://127.0.0.1:18889/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=climb_move). Local study derived from [87](climb87.md). The model and clips are unchanged. Keep 87 as the control.

## Loads

For sleeves, ribbons and other free cloth, sample the moving attachment in world metres at animation time. Split its position into hip translation and a relative vector in world axes. The latter includes rotation and its acceleration. Difference both terms separately using interval midpoints. Sum each derivative once. Do not infer travel from an in-place clip.

[Motion code](../../../tools/acg-character/motion88.js) uses gravity minus summed acceleration and linear drag on summed velocity. Relative damping acts separately. The still-air coefficient of 0.65 per second is an estimate. Each live sleeve column travels with its entire seam and integrates relative motion. A smooth 5 m/s² limit on the extra sleeve load approximates partial load transfer. The grid retains full gravity. Authored panels retain baked gravity and take transverse bending only. Two-stage hat ribbons sample their moving second support after the first rotation. Skirts, tassels and other existing Swing 85 and Cloth 86 modes use the shared calculation. No independent solve for tight fabric or rigid trim.

## Replay

Use [the read-only handoff](motion-lessons.md#amemori-secondary-motion) first. If the port is free, start the existing room from the repository root. Reuse the project Chrome session via ROOM_CDP_PORT for fresh captures.

~~~powershell
python -B tools/acg-character/rain82.py rain82motion88b 18889 --serve
~~~

Run node Art/_incoming/astraArt18/fitting/rain82motion88b/verify.cjs detail with a unique OUT folder per run. Set only one of DENSE, CONTACT or RUN88 to 1 each time. Verify the archived results using the command below. It writes delta.json in the contact folder.

~~~powershell
python -B tools/acg-character/verify_motion88.py dense161926 check162011 run162042
~~~

The 95 dressed climb samples including wrap passed the opening direction checks. Minimum opening drop was 286.85 mm. Panel area ranged from 0.1834 to 0.2772 square metres. The 17 run poses showed nonzero actor and relative speeds and accelerations at both elbows, wrists, skirt modes and both ribbon stages. Wrist and ribbon modes reached travel limits. These are solver readings, not calibrated fabric measurements.

Across eight matched climb poses the [triangle screen](../../../Art/_incoming/astraArt18/fitting/rain82motion88b/check162011/delta.json) rose from 90,123 to 90,755 pairs. No newly affected mesh/pose rows, 24 increased. At quarter movement the third numbered silk panel (.003) rose from 247 to 636 self hits and its pair with .002 rose from 51 to 97. The earlier 88 trial without the extra 5 m/s² limit in rain82motion88/check161737 reached 779 and 450 there. Counts include folds and sewn overlap. Full skin, continuous clearance, strain, alternative outfits, interrupted transitions, other roles, engine export and adoption remain open.

For the separate raised-sleeve contact revision see [Silk 89](silk89.md).
