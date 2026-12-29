# Amemori 826C · two-handed sweep and full reverse turn

[Play 826C](http://127.0.0.1:19734/) · [Watch six examples at 1×](../../../Art/_incoming/motion826/826c/sweeps-826c.mp4) · [825B control](motion825.md) · [Play 825B](http://127.0.0.1:19726/)

In the combo tab, play 長槍左右橫掃 or 重錘滑握上撈. In the video the right greatsword starts at 1.83 s, the right hammer at 5.50 s and the second camera on the right greatsword at 7.33 s. The marker and the ground tick are marked under each stroke. The recording displays the actual projected weapon samples over the last third of a second. The annotations, grid and camera framing are confined to the recording.

## Motion

825B measured a short chest turn and lateral travel. A moving head could still present the flat of the sword or the side of the hammer, and the hips never completed a revolution. The [826 trajectory](../../../tools/acg-character/motion826_arc.py) winds upward while advancing around the body, blends one broad crest into the accelerating cut, follows the lower contour into ground contact and retains the loaded lift. It uses authored curves, including the [825 gravity reference](../../../tools/acg-character/motion825_arc.py) and [824 timing study](../../../Art/_incoming/motion824/heavy/README.md). No new external motion capture or live rigid-body simulation was used.

The [turn](../../../tools/acg-character/motion826_turn.py) keeps an unwrapped hip angle. All 21 right sweeps add one full revolution before contact. A planted pivot and lifted free leg carry the standing and roll exits. The jump turns in flight. The measured weapon point goes 0.622–1.754 m behind the hips in the room's forward coordinates. The 21 approaches retain their turning direction. In 826B, reaching too far at the rear hip still made a short corner in the hammer and axe. A 32 mm inward target adjustment in 826C leaves room to extend. The largest adjacent change of heading along the pre-hit 120 Hz head path fell from 36.07° to 10.57° for the standing right hammer and 45.01° to 9.52° for the axe.

The blade edge or hammer face follows the velocity of the working point projected perpendicular to the handle. The solver includes the motion of the face as it rolls. It preserves the [hand stations, distance from the shaft and finger direction](../../../tools/acg-character/motion826_grip.py) while allowing roll inside the grip. The scythe uses its hooked side. Staff and banner have no cutting-face test. Across the other 41 takes the maximum error was 1.65° at impact and 4.79° in the interval two ticks either side. These are roll errors, not angles to the full 3D velocity.

| Standing cut | 825B at impact | 826C at impact | 826C worst within two ticks |
|---|---:|---:|---:|
| Greatsword left | 46.94° | 0.19° | 0.23° |
| Greatsword right | 24.39° | 0.13° | 0.23° |
| Hammer left | 54.82° | 0.49° | 0.92° |
| Hammer right | 25.72° | 0.37° | 0.52° |

## Verification and remaining scope

- The [reopened tracks](../../../Art/_incoming/motion826/826c/reopened.json) cover all 57 two-handed sweeps and 15,713 native poses. The 42 entry and thrust controls, attack markers, shared branches and recovery endpoints match 825B. No upward bend pole at keys or midpoints, no detected reversal at a shoulder crossing and no reverse grip. Elbows finish at least 4.97 mm below their shoulders at entry and exit. The largest composite wrist angle is 127.77°.
- Ground clearance is 0.599–0.601 mm at the load. No tracked key or midpoint passed through the plane. Eight ticks later the minimum lift is 155 mm. Standing rise deviations are below 0.9 mm. The right banner roll has a 12.9 mm entry dip. During the final scythe roll about the shaft, the shaft reference can rise up to 101 mm while the hook descends. Check the lower outline separately.
- The [body screen](../../../Art/_incoming/motion826/826c/contact.json) found zero arm-to-body or arm-to-arm flags in 1,548 sampled poses. The [extended dash entry comparison](../../../Art/_incoming/motion826/826c/dash-entry.json) found six residual poses across sword, staff and scythe at ticks 18 and 19, down from 16. Tick 18 is still shared with the approach. No pair count increased. These samples exclude continuous cloth, shoe, backpack and prop collision acceptance.
- The [mounted checks](../../../Art/_incoming/motion826/826c/mounted.json) cover [six filmed takes](../../../Art/_incoming/motion826/826c/check-1798438072421/) and [eleven additional dressed takes](../../../Art/_incoming/motion826/826c/check-1798438119682/) across the seven loadouts. The room prop transforms and hip rotations match the exported samples. The filmed standing right hip spans 383° with the original stance and follow-through. Fixed-step preview capture is independent of live pacing.

## Live playback

The [1× submission audit](../../../Art/_incoming/motion826/826c/live/review.json) found 727 consecutive submissions per preset. Body, draw and all three physics completion counters advanced together. Neither run sustained 30 FPS. No physics errors were reported. The longest gaps occurred in spear idle and the hammer rise.

| Preset | Cold FPS | Warm FPS | Gaps over 66.67 ms | Worst gap | End debt |
|---|---:|---:|---:|---:|---:|
| 長槍左右橫掃 | 28.765 | 29.000 | 4 | 126.50 ms | 1.041 s |
| 重錘滑握上撈 | 28.614 | 28.569 | 12 | 159.60 ms | 1.180 s |

## Reproduction

Use tools/acg-character and set ROOM826 to 826c. The [builder](../../../tools/acg-character/motion826_stage.py) pins the 825B player c9eda269 and model de6ef174. It creates a new sibling and refuses to overwrite an existing one. The 826C player starts with 01b2417c and model with d508f205. Run python -B motion826_stage.py --serve when stopped, then --verify. Use python -B with [motion826_check.py](../../../tools/acg-character/motion826_check.py) and [motion826_contact.py](../../../tools/acg-character/motion826_contact.py) for pose and contact checks. Run node motion826_views.cjs 826c with --film, --views and the two quoted presets followed by 726 sequentially on the existing 19383 browser. Use [motion826_evidence.py](../../../tools/acg-character/motion826_evidence.py) for the mounted samples and --live for the submission audit. Keep 825B, 824G, Release 326 and player saves unchanged. This is a local study awaiting visual acceptance. No Unity integration or adoption change.
