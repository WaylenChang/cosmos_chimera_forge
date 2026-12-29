# Amemori 825B · two-handed sweeps

[Open the room](http://127.0.0.1:19726/) · [Six full-speed examples](../../../Art/_incoming/motion825/825b/sweeps-825b.mp4) · [824G control](motion824.md) · [Control room](http://127.0.0.1:19721/)

In the original room, play 長槍左右橫掃 or 正前方斬擊 in the combo tab. The former retains its armed idle between attacks. The right sweep and right lateral jump and roll use the reverse cut. Each cut still starts at the original shared movement or guard. The sequence queue, existing idle intervals and damage markers are unchanged. Review the reversal and the weight of the lift at 1× before adoption.

## Strike and recovery

The [solver](../../../tools/acg-character/motion825_arc.py) changes all 57 two-handed entries labelled 橫掃. There are 22 standing sweeps including the generic hammer, 7 dashes including the compatibility axe, 14 lateral rolls and 14 lateral jumps. The loadouts are greatsword, hammer, axe, spear, staff, scythe and banner. The spear dash remains a thrust. The whirlwind and the wheel sequence keep their own mechanics.

The pelvis starts unwinding ahead of the shoulders. The shoulder girdle drives the shaft through the target with a longer follow-through on the reverse side. The hands turn together about a moving grip. The lower body keeps the original foot placements and hip travel. The projected lower edge of the head follows a quadratic drop with a 9.81 m/s² reference and a short deceleration into the ground. The solver uses the actual head geometry, then tests the entire weapon including the butt. A one-tick load precedes the lift. The trajectory is authored from the requested motion and the [existing timing study](../../../Art/_incoming/motion824/heavy/README.md). These are animation curves. There is no external skeleton capture, rigid-body gravity or force simulation in this revision.

| Branch | Target tick at 30 Hz | First displayed ground tick | Lift starts |
|---|---:|---:|---:|
| Standing | 35 | 43 | 44 |
| Dash | 32 | 40 | 41 |
| Side jump | 36 | 45 | 46 |
| Side roll | 52 | 60 | 61 |

The [reopened results](../../../Art/_incoming/motion825/825b/reopened.json) cover 15,713 native poses and their intermediate elbow samples. The weapon envelope at the first displayed ground tick sits 0.599–0.601 mm above the plane. No tested prop key or midpoint passed below it. Eight ticks after contact the entire weapon clears the floor by at least 155 mm. The event-to-event comparison uses the physical working point, which can sit above the bottom face of a thick head. For example, the hammer trace follows the leading face while the lower rim touches first.

In the right greatsword sweep, upper chest rotation from six ticks before the event to seven after it grows from 78.14° to 120.56°. The signed lateral speed of the blade tip during the last 1/30 second before the event increases from 14.67 to 18.34 m/s. The right hammer increases from 8.26 to 9.88 m/s. All 57 sweeps preserve the lateral direction and increase that speed. These measurements describe the rig in ground coordinates.

## Checks and limits

- The [reopened check](../../../tools/acg-character/motion825_check.py) verifies the shared entries, recovery ends, prop and foot transforms, grips and directions. All 42 movement and thrust controls match. Both hands retain their original grip rotations with positive finger-axis alignment. The highest composite wrist angle is 124.94°. Elbows stay below their respective shoulders at the boundaries. No native or intermediate elbow points upward in the torso frame. No shoulder crossing reversals were flagged.
- The [825A paired screen](../../../Art/_incoming/motion825/825a/skin.json) found six new body contact flags in 228 sampled poses. A denser pass also flagged the left axe roll and jump and right scythe roll. 825B uses a greater share of trunk pitch in the running axe and hammer and moves the grip forward past the knee for the scythe and axe. The [final skin check](../../../Art/_incoming/motion825/825b/windows.json) at offsets −4, 0 and +3 through +17 relative to each target found zero arm-to-body or arm-to-arm flags in 969 posed samples. This excludes full cloth, equipment and continuous collision checks.
- The [preview capture](../../../Art/_incoming/motion825/825b/check-1798434364244/) uses six cuts from ticks 10–63. It adds a reference grid, phase labels and a ten-frame working-point trail in the recording only. The [room views](../../../Art/_incoming/motion825/825b/check-1798434407525/) show eight dressed takes across all seven loadouts, with five samples per take. The first 825A recording had a clipped viewport. The final capture restores viewport and scissor state after each frame. These fixed-step renders establish pose and framing separately from live pacing.

### 1× playback

The [submission review](../../../Art/_incoming/motion825/825b/live/review.json) covers 727 consecutive submissions for each preset. Body, render and all three physics completion counters advance together. Neither session met continuous 30 FPS. 長槍左右橫掃 averaged 29.824 FPS from cold and 29.884 warm, with three intervals above 66.67 ms, a worst interval of 297.85 ms during spear idle and 150.09 ms of debt at the end. 正前方斬擊 averaged 30.001 FPS from cold and 30.154 warm, with one 95.12 ms interval and 6.64 ms of final debt. No physics worker errors occurred. Keep the original detail and full physical step history.

## Reproduction

Use tools/acg-character with ROOM825 set to 825b. The [builder](../../../tools/acg-character/motion825_stage.py) creates a fresh sibling from the 824G model 8675a794 and player 4c94131c. The resulting player starts with c9eda269 and model with de6ef174. The room controls remain byte-identical. Use python -B motion825_stage.py --verify while running or --serve when stopped. Run python -B motion825_check.py, python -B motion825_clearance.py and python -B -m unittest test_motion825. Use node motion825_views.cjs 825b with --views, --film or a quoted preset and 726 on the same existing port 19383 browser. Keep those runs sequential. Keep Release 326, 824G, existing saves and Drive assets intact. Local study only. Unity integration and adoption remain open.
