# Amemori 827B · stepping into two-handed sweeps

[Play 827B](http://127.0.0.1:19736/) · [Compare 826C and 827B](../../../Art/_incoming/motion827/827b/826c-vs-827b.mp4) · [Watch the 1× preview](../../../Art/_incoming/motion827/827b/sweeps-827b.mp4) · [826C control](motion826.md)

Use 長槍左右橫掃 and 重錘滑握上撈 in the original combo tab. The first four shots match the 826C camera, time and order. The two final shots show the right greatsword and hammer in profile from 7.33 and 9.17 seconds. The grid, trace and labels belong to the preview. The 30 Hz recording advances all physical steps and is separate from live frame pacing.

## Motion decisions

The [support and stride solver](../../../tools/acg-character/motion827_step.py) turns the pivot foot ahead of the hips, keeps the rear foot down through the cast and reaches the free leg forward. The pelvis moves over the bent front knee as the trailing leg opens. The 21 right-hand takes preserve the complete turn and rear arc. In all seven standing reverse takes, the support foot, hip and midpoint of the two hands pass halfway through their respective horizontal turns in that order. In the greatsword reverse they cross at 19.75, 19.25 and 14.5 ticks before the strike. The standing right stance has 0.80 m of fore-aft spacing with 99° of front knee flexion and 48° in the rear. Airborne strikes retain their original marker and settle into a lunge on landing.

The [release and pickup curves](../../../tools/acg-character/motion827_drive.py) retain shared movement prefixes, hit times, recovery endpoints and clip durations. The forward stroke travels across the crest while rising. All standing forward strokes retain positive travel at the crest and accelerate from there through the last four and two ticks to impact. The right arm pair trails the hip through the cast. The blade or hammer face still follows the working point. A retimed low phase leaves time to take the load before the hands raise the weapon. These effects are authored on the 826C rig without a new motion capture or live external force solver.

### Matched measurements

Each entry uses [matched poses](../../../Art/_incoming/motion827/827b/transfer.json). Speed is the 3D speed of the blade tip or hammer head centre at 120 Hz. Ground clearance is the lowest point of the weapon, 100 ms after the first displayed ground tick. Event timing is unchanged.

| Standing take | 826C hit speed | 827B four ticks before | 827B hit speed | 826C clearance | 827B clearance |
|---|---:|---:|---:|---:|---:|
| Greatsword left | 16.83 m/s | 7.85 m/s | 23.17 m/s | 146.9 mm | 11.7 mm |
| Greatsword right | 18.78 m/s | 11.85 m/s | 27.34 m/s | 165.5 mm | 13.3 mm |
| Hammer left | 9.45 m/s | 4.93 m/s | 13.01 m/s | 70.8 mm | 5.1 mm |
| Hammer right | 10.88 m/s | 7.01 m/s | 15.85 m/s | 56.9 mm | 4.2 mm |

## Checks and limits

- The [export check](../../../Art/_incoming/motion827/827b/reopened.json) covers 57 sweeps, 15,713 native poses, intervening samples and 42 unchanged movement and thrust controls. Weapon speed at the marker reaches 1.77–3.65 times the speed four ticks earlier. The full weapon clears the floor by at least 216 mm eight ticks after the load. The 41 oriented weapons stay within 1.60° at impact and 4.94° over the two ticks either side, projected across the handle. The scythe can still lift the shaft as the hook descends.
- No upward bend pole at keys or midpoints, no reversal at a shoulder crossing and no reverse grip. Maximum hand station or radial change against the retimed source is 0.158 mm. During the measured loaded window each ankle moves less than 0.68 mm. After 827A briefly lifted both feet in standing forward attacks, 827B keeps at least one foot within 3.1 mm of the ground in the standing approach and strike window, using two bind-plane probes per shoe. This does not validate every shoe vertex.
- The [body screen](../../../Art/_incoming/motion827/827b/contact.json) found zero arm-to-body and arm-to-arm flags among 1,548 samples. The [earlier dash entry window](../../../Art/_incoming/motion827/827b/dash-entry.json) retains the 826C flags on sword, staff and scythe at ticks 18 and 19. Full cloth, equipment and continuous collision acceptance remain open.
- The [mounted measurements](../../../Art/_incoming/motion827/827b/mounted.json) compare the weapon and hip rotation on [six filmed takes](../../../Art/_incoming/motion827/827b/check-1798439299723/) and [eleven additional dressed takes](../../../Art/_incoming/motion827/827b/check-1798439352552/).

### Live playback

The [1× submission checks](../../../Art/_incoming/motion827/827b/live/review.json) each covered 727 consecutive submissions. Render, body and all three physics completion counters advanced in sync. Neither run sustained 30 FPS. No worker errors were recorded.

| Combo | Cold FPS | Warm FPS | Intervals over 66.67 ms | Worst interval | End debt |
|---|---:|---:|---:|---:|---:|
| 長槍左右橫掃 | 28.674 | 28.723 | 4 | 153.66 ms | 1.128 s |
| 重錘滑握上撈 | 28.293 | 28.576 | 3 | 125.13 ms | 1.474 s |

## Reproduction

Use tools/acg-character with ROOM827 set to 827b. The [builder](../../../tools/acg-character/motion827_stage.py) pins the 826C player 01b2417c and model d508f205. The sibling player starts with 900cd139 and its model with c5fbd07c. The builder refuses to overwrite a room. For an existing stage use python -B motion827_stage.py --serve if stopped and --verify when running. Run [motion827_check.py](../../../tools/acg-character/motion827_check.py), [motion827_transfer.py](../../../tools/acg-character/motion827_transfer.py) and [motion827_contact.py](../../../tools/acg-character/motion827_contact.py). On the existing 19383 browser run node motion827_views.cjs 827b sequentially with --film, --views and each quoted preset name followed by 726. Use [motion827_evidence.py](../../../tools/acg-character/motion827_evidence.py) for mounted measurements and --live to audit submissions. Keep 826C, prior controls, Release 326, Drive assets, player saves and Unity adoption unchanged.
