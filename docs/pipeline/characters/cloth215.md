# Gravity isolation, damping and contact retries

These local studies use the [212 reference](cloth212.md) and the original 155 mesh. Keep Release separate. Production selection uses geometry, current velocities and the previous supported shape only. Action and step names belong to the measurements.

## 213 and 214

213 removes the additional world-down angular drives. The selected local constraints are rotation invariant in test_frame213.cjs, but the dressed result is unstable. Bow step 21, backward roll step 14 and run step 21 had 26, 46 and 17 arm triangle hits respectively. The hold comparison uses the same mineHold.js as 155. The 61 steps have matching arm bones and the same cut. Both tips swing too far. Archived 213 raw close-up and hold coordinates were removed after validating its standalone galleries.

214 adds relative air resistance and curvature-rate damping at each fixed substep. The latter distributes momentum by inverse mass between a point and its two material neighbours. Fixed anchors use the velocity of their moving support. test_damp214.cjs checks uniform translation, rotation, energy, momentum and fixed supports. The numerical coefficients are experimental. A 13-pose same-engine post-particle replay matched exactly. The six-clip test still had 9 arm triangle hits at run step 21, a peak longitudinal error of 99.657 mm and a peak transverse error of 256.873 mm. Do not adopt it.

The mining gallery in hold214/review.html compares 155, 212 and 214. The maximum tip movement over the final five steps fell from 5.830 mm in 213 to 0.391 mm in 214 (155 had 0.526 mm). The two tip angles in 214 were 38.91 and 36.89 degrees from downward, compared with 26.08 and 28.36 degrees in 155. The upper turn and outward spread remain visible.

## 215

At bow step 17 the simulated hem was 460.3 mm long. After resampling, two contact choices and several projection passes, 214 rejected a 459.0 mm seam and used a 329.2 mm one because one panel had about 1 mm more peak tension. load215.py now accepts a small increase only if each affected panel reduces its peak and weighted load. A previously untensioned panel is protected. The relative weight is a study parameter.

When both limiting states penetrate the arm, the solver can use the last supported surface as an initial estimate for the current joint geometry. It discards this estimate at reset or nonpositive time and requires a valid previous length and contact probe. No cached pose is used as output. test_prior215.cjs checks the fallback branches and data isolation. The direct six-step screen improved run step 21. The full three-clip risk215/review.html covers all 72 steps. No hits were measured, but run peak width error remained 85.954 mm, and bow thin samples increased relative to 214. The backward roll endpoint has about 3.53 m of world travel even in 212. Compare relative to body movement before attributing it to cloth motion.

validate215.py runs the remaining three clips, combines only matching mounts and players, captures close views and the hold, checks replay and compresses raw coordinates. Its status page is validation215/status.html. Do not relaunch an existing job. The separate full survey on 212 cannot certify 215. Run surface166 as an import with arguments unused and 215 before a new isolated validation to build the capture driver. Keep the existing Chrome session.
