# Amemori 793 · heavy weapons

[Open the local room](http://127.0.0.1:19605/) · [790 control](http://127.0.0.1:19602/) · [verified numbers](../../../Art/_incoming/motion793/verified.json) · [hands and body views](../../../Art/_incoming/motion793/views/)

Requested 790 revision. The regenerated 790 GLB and player matched the served control byte for byte (3e0a6045 / 6d9b831d). 793 is a separate fitting trial (c7d8e2eb / 84caaaf8). The shared Paint check reported existing room or rollback drift. Review33 passed. Leave the selected Release, 790, other roles, styles, twin blades, guard, idle and other tools unchanged. No Drive or Unity changes.

## Reference and authorship

Only the GameWith examples below were sampled. Video time is frame / 30 after resampling. In-memory video-only decode, no audio or video in the export. The [791 observations](../../../Art/_incoming/motion791/) store frame hashes and image-plane pose landmarks with visibility for even frames through 82 or end of video. The pinned MediaPipe full pose detector found a candidate in 61 of 118 samples. The small hunter, effects, camera movement and occlusion make these noisy. Use the matched hand-registered observations in motion787_fit.py for lean. Unknown depth, hidden joints and hands were solved or designed. No game rig or motion was extracted for playback.

- [Great sword](https://gamewith.jp/monsterhunternow/article/show/414328) · [clip](https://img.gamewith.jp/common_movies/6d6a248453aa7b65b737b7149e9c565b.mp4) · frames 20–48, rear oblique. Weapon behind shoulder, lifted leg, strike across the creature above centre, pronounced low finish. 20 detections.
- [Hammer](https://gamewith.jp/mhwilds/461260) · [clip](https://img.gamewith.jp/common_movies/21b225f4cccd045e411fca0b3de74246.mp4) · frames 38–66, profile toward screen right. Lift and counterbalance before the fall, front leg catches the load. 27 detections.
- [Sweep](https://gamewith.jp/monsterhunternow/article/show/414417) · [clip](https://img.gamewith.jp/common_movies/0f40ee31179c7ce0ed216f15cf31a41f.mp4) · frames 22–50, rear view, monster above centre. Follow the head past the bright hit effect to the opposite side. 14 detections. Horizontal analogy for sword and hammer. The full turn is an original eight-step design.

## Motion

One clock for both hands, torso, feet and tool. Root stays neutral. Pelvis carries travel and heading. +X is actor left, +Y up, +Z forward. Local +Y runs down the handle toward the head, local +Z leads the impact. Arms solve against the shaft and grip frames. Left hand is toward the pommel, right toward the working end. Retain the 790 fitted closed grip across all 30 digit joints. No reopening or finger force simulation. The dash hammer now leads with the right leg. The spin has one intended forward finishing event. An earlier crossing has no gameplay damage assignment.

Frame numbers use 30 Hz. End is the maximum projected travel after the intended hit, before recovery. Travel is measured downward at sword tip or hammer face for descending strikes, laterally at the edge station or hammer face for sweeps.

| Clip suffix after chr_atk_ | 790 s | 793 s | Hit | End | Follow-through m |
|---|---:|---:|---:|---:|---:|
| sword_2h_front | 0.97 | 2.40 | 34 | 43.25 | 1.019 |
| sword_2h_dash | 0.97 | 2.13 | 29 | 38.25 | 1.019 |
| sword_2h_sweep | 1.10 | 2.33 | 33 | 42.75 | 0.801 |
| sword_2h_whirlwind | — | 3.70 | 71 | 79.50 | 0.946 |
| axe_hammer_2h_front | 1.10 | 2.60 | 37 | 46 | 0.532 |
| axe_hammer_2h_sweep | 1.17 | 2.47 | 35 | 45.50 | 0.771 |
| dash | 0.90 | 2.20 | 30 | 39 | 0.532 |
| melee_front | 0.83 | 2.07 | 29 | 38 | 0.532 |
| melee_sweep | 0.97 | 2.00 | 28 | 38.50 | 0.771 |

The intended target is a virtual opponent in front, at the selected reach. Head yaw at the event is within 7.2 degrees of forward. Lateral offset is under 0.13 m and direction cosine between working face and travel is 0.833–0.998. The lowest descending sword and hammer vertices remain about 0.30 and 0.44 m above ground. The animations finish through the target and return to guard. No floor hit, enemy, damage or sheathing was added.

## Evidence and limitations

791 had pommel crossings at the hips on both downward sword clips (39 samples each) and lower spine on sweep (10) and whirlwind (27). 792 moved the pommel outward. 793 resolved 13 left arm / leg contacts on the hammer dash. Across 2,637 samples at 120 Hz there were no flagged body pairs or mounted weapon crossings in the tested skin. Seven contact records reuse byte-identical solver outputs, mesh data and weapon parts from 791/792. Dash and spin were checked again on 793. Digit self-intersection was sampled every 30 Hz pose including endpoints. All ten digits passed mirrored curl, thumb opposition and finger order checks. Axial roll reached 83.24 degrees in magnitude. The closest-surface gap per digit ranged up to 1.51 mm for sword and 2.27 mm for hammer. Prefer the mounted triangle measurements over the older constant-radius grip proxy.

All 657 displayed frames passed direct entry, original clip selection, 53 local rotation and weapon transform comparisons. See [switches](../../../Art/_incoming/motion793/switch.json) for return interruption, equipment changes, repeat and wrap. The glove, sleeve, pack and hair are visible in the review. Some angles hide the fingers. Dressed triangle clearance, load forces, all-frame visual acceptance, gait blending and enemy hitboxes remain open.

[Initial live test](../../../Art/_incoming/motion793/timing.json) after 90 steps showed catch-up from 0.903 s debt. [Warmed test](../../../Art/_incoming/motion793/warm.json) after 480 steps measured 600 fresh paints and 600 physics steps in 20.007 s at 1×, 29.989/s, debt change +0.595 ms, p95 gap 39.75 ms, longest 45.18 ms. Strict sustained 30/30 remains open.

## Recheck

From tools/acg-character run `python -B motion791_stage.py --serve` if offline. Run `python -B motion793_verify.py` to check live files and saved receipts. Source entry points are motion791_body.py, motion791_stage.py, motion791_contact.py and motion793_verify.py. Revision 793 is selected in the body module. Reuse CDP 19383 for room probes. Dense contact and digit checks use motion791_contact.py with no options and with `--digits --dense` respectively. Do not overwrite the study to try new inputs. Keep the local 790 data, 791 reference observations and pinned solver dependencies. Next check is combat integration with an actual target and retimed event/cancel windows before adoption.
