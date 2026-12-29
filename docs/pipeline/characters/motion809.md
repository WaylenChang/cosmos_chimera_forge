# Amemori 809C weapon size, reach and live playback

[Local 809C](http://127.0.0.1:19631/) · [Two-camera film](../../../Art/_incoming/motion797/room809c/review/Amemori-809C-final.mp4) · [Contact sheet](../../../Art/_incoming/motion797/room809c/review/Amemori-809C-contacts.jpg) · [Live intervals](../../../Art/_incoming/motion797/room809c/timing.md) · [808B control](motion808.md) · [809B measurements before the roll repair](../../../Art/_incoming/motion797/room809b/timing.md)

In **持武與徒手**, use the third tab. **正前方斬擊** plays greatsword sweep, overhead and dash. **長槍踏步突刺** compares the planted advance and running thrust before the spear sweep. **雙持舞空輪斬** places the airborne wheel between ground cuts. **盾前弓步斬**, **胸前格擋**, **遠程架防** and **持盾側翻** cover the remaining examples. A gold tick marks an existing event in the film. The standing spear and banner originally lacked attack events. Frame 13 is the extension measurement on those takes, with no new event inserted.

This is an isolated fitting trial on [808B](http://127.0.0.1:19625/) with its original solver and transition handling. The 808D sleeve study is separate. Keep 807B and the selected Release 326. No adoption, shared viewer change, save migration, game hit test, Unity import or audio is included.

## Size and motion

The dimensions are artistic choices fitted to Amemori's hands. The reference studies used [Monster Hunter greatsword and hammer](../../../Art/_incoming/motion808/heavy/README.md), [dual blades](https://gamewith.jp/mhwilds/461259), [sword and shield](https://gamewith.jp/mhwilds/461258) and [Tears of the Kingdom](https://gamewith.jp/zelda-totk/article/show/408810#1-6) as visual references for silhouette, loading the leg ahead of the weapon, a fast approach, resistance and release. The linked family notes record the observed times and obscured views. All new motion and geometry changes are original to this character.

| Mounted mesh | 808B span in m | 809C span in m |
|---|---:|---:|
| Greatsword | 1.188 | 1.647 |
| Heavy hammer | 1.043 | 1.314 |
| Spear | 1.820 | 2.173 |
| One-handed sword | 0.996 | 1.301 |
| Paired short blade | 0.483 | 0.666 |
| Paired long sword | 0.928 | 1.153 |
| Bow limbs at rest | 1.280 | 1.560 |
| Shield width × height | 0.480 × 0.680 | 0.552 × 0.782 |

[Local mesh extents](../../../Art/_incoming/motion797/room809c/dimensions.json) include compatible remounts and individual parts. The [sizing rules](../../../tools/acg-character/motion809_size.py) preserve grip dimensions and enlarge the usable head, blade or fore-end. [The bow](../../../tools/acg-character/motion809_geo.py) retains its grip and nock through the draw samples. These lengths differ from attacking reach measured relative to the hips.

- [Two hands](../../../Art/_incoming/motion809/heavy/README.md) spread the ankles 754 mm fore to aft on a ground sweep and 770 mm on a running sweep. The standing spear lifts and advances the leading foot 456 mm into a 710 mm stance. The spear dash uses a thrust. The other armed melee dashes finish in low sweeps. The sliding grip on long thrusts avoids driving the butt through the body. The leading shoulder, wrist and working point agree within 0.028° at the sampled contacts. The leading elbow retains about 6.75° of flexion. For an axe, hammer or hook the striking edge or face determines the working point.
- [Dual weapons](../../../Art/_incoming/motion809/dual/README.md) use 719–725 mm ankle spacing and a 597 mm hip height through the low sweep. The extended ground elbow retains 4° of bend and the blade is 6° from the forearm. Separate paths let both heads pass. The wheel keeps the hip-to-neck axis across the transverse axis during ticks 21–37. The top moves forward as the body rolls 360°. Arms retain 3° of bend and the blade tips point radially outwards within 2.08°. The hip travels 0.99 m through the flight, including 0.495 m during the repeat. The repeat still needs world travel and vertical velocity handling in gameplay.
- [One hand and shield](../../../Art/_incoming/motion809/shield/README.md) step forward 492–493 mm into 683 mm ankle spacing. The shield clears the blade's path. The shaft at contact is within 1.5° of the forearm, with about 3° elbow flexion. Forward sword reach including torso extension increases from 1.345 to 1.670 m. The long axis is used for broad one-handed heads. Individual outside corners differ.
- Run-and-shoot, throwing and unarmed actions retain their own attack mechanics. Charged rotations and airborne cuts are separate from the ordinary sweep. [The staged take list](../../../Art/_incoming/motion797/room809c/trial.json) identifies changed clips, variants, split loops and compatibility IDs. The constraints do not force both elbows to lock or both blades to occupy one line.

### Timing and guards

The authored swings accumulate a rising muscle torque over time. Angular speed uses accumulated angular momentum divided by estimated inertia as the arm extends. Conservation alone would slow the rotation when inertia rises. The thrust uses integrated linear impulse divided by a normalized mass, with the moving support contributing to the forward reach. Each curve is normalized to its existing time window. These are estimated animation curves with an authored give after impact. No measured forces, actual enemy mass, damage model, frozen simulation or skipped physics steps are involved.

The last incoming 30 Hz interval is the local speed peak on 75 two-handed contact records and 56 paired hand events in their respective measured windows. All 36 single-hand contacts reach their maximum distal-axis speed and forward reach on the event grid. Counts include repeated strikes and aliases. A 30 Hz interval average cannot establish the instant of the continuous peak. Greatsword sweep arrival and the next interval measure 28.26 and 3.07 m/s. Spear rush measures 5.70 and 0.11 m/s.

The [guard surface check](../../../Art/_incoming/motion797/room809c/guard-surfaces.json) measures 111 weapon defenses without a shield plus four older weapon blocks. It tests the real mesh vertices and projected edges at the contact key or middle of a sustained guard, 75–650 mm in front of the upper chest. The first [809 test](../../../Art/_incoming/motion797/room809/guard-surfaces.json) exposed off-center equipment even with centered hands. 809B retargeted 15 bow, chain sickle and sling takes. Maximum transverse offsets are now 39, 63 and 10 mm respectively. Dual grips bracket the center, with the largest offset just under 100 mm. Shielded defenses and empty hands use the prior poses. These measurements describe coverage at selected times, without proving a block against an opponent.
## Checks and remaining limits

[Export verification](../../../Art/_incoming/motion797/room809c/verified.json) reopened the served 809C with model `90488b25` and player `303c084a`. It checked the 54 channels, events and hand-mounted props for 291 replacements and 65,295 source samples. All other 482 of 773 animations match the 808B input and output bytes. The grid error was below 2.23e−7 and the mounted component error below 2.39e−7. Independently resampling the legacy hand-parented dagger in world space differed by up to 0.059 mm in translation and 0.000383 in a matrix component. Its local mount matches the original. Workers, collision code, original and alternate cloth inputs, and the room's origin transfer match 808B.

- The [heavy skin check](../../../Art/_incoming/motion809/heavy/skin.json) covers 217 paired poses. The hammer sweep recovery still crosses the hip at tick 42, with the same 102 intersecting triangle pairs as the control. No additional or worsened issues appeared in those samples. The banner rush's largest single joint rotation is 27.1° per 120 Hz step. Inspect the quick change of support in clothing. The smallest measured heavy floor clearance is only 0.384 mm.
- The paired screen covers [311 attack and guard poses](../../../Art/_incoming/motion809/dual/skin.json) and [73 lateral roll poses](../../../Art/_incoming/motion809/dual/skin-roll.json) per version. The latter clears eight previous contact samples. The enlarged axe's lowest roll clearance improves from −52.4 to +71.6 mm.
- In the [initial 916 one-handed pose pairs](../../../Art/_incoming/motion809/shield/paired.json), 36 attacking and six defense takes were clear in the tested regions. Larger equipment increased crossing counts at three sampled poses on the two lateral rolls. A [full 30 Hz recheck](../../../Art/_incoming/motion809/rollC/checked.json) found seven axe-to-hip or thigh flags at 15–21 and four shield-to-leg flags at 32–35 on each roll, for 15 affected poses. A 22° forward shoulder adjustment with wrist compensation clears all 15. There were no flags in the 158 final samples including both endpoints. The lowest shield clearance is 17.4 mm across both rolls at 120 Hz. Per-hand grips remain identical and head orientations agree within numerical precision. These two carry tracks are the only animation changes from 809B to 809C.
- The [film](../../../Art/_incoming/motion797/room809c/review/film-final.json) includes 16 takes, 918 frames in two views, 30.6 s at 30 Hz. All fixed steps are evaluated in the loaded room. The first camera placement put the flag tip on the edge. The final version shifts the rush shots to include the trailing point and brings both rolls closer. The earlier compatibility ID `chr_atk_axe_hammer_2h_dash` actually holds an axe. Supersede the draft captions in framed and screen with the review film, which checks each mount label and uses `chr_atk_dash` for the hammer and `chr_atk_axe_2h_dash` for the axe. [The border check](../../../Art/_incoming/motion797/room809c/review/coverage.json) uses foreground contrast on both views of each encoded frame, excluding the legends and divider. Full-skin samples and selected dressed views cannot establish continuous contact, every remount, finger pressure, sleeve or backpack clearance, or visual acceptance.

## Playback

[809B timing](../../../Art/_incoming/motion797/room809b/timing.md) shows five 20 s runs at 30.024–30.049 fresh renders and physics steps per second. All 3,005 steps advanced both sleeves and waist without a reset. The longest observed gap was 59.4 ms and the longest submission gap was 59.7 ms. A first 96-step backlog reached 987.1 ms and took another 7.04 s to settle. In-window debt peaked at 165.4 ms and recovered to under one step within 337 ms.

The [seven 809C runs](../../../Art/_incoming/motion797/room809c/timings.json) each exceed 20 s at 30.036–30.059 fresh renders and physical steps per second. All 4,209 steps are sequential in each of the three workers. The seven windows have no resets or intervals over 66.67 ms. Observed p95 is 40.1–41.4 ms. The longest interval is 66.5 ms on the paired sequence, where the longest actual submission gap is 56.4 ms. That sequence reaches 76.0 ms of debt and gets below one step again after 281 ms. End debt is below 4.8 ms across all seven. The first 96 steps of the initial greatsword sequence still carry 824.5 ms of debt and require another 4.53 s to settle. The default dual sequence selects short variants. The film deliberately shows the long paired swords. No claim of uniform 33.33 ms delivery, cold-start performance or full catalog performance follows from these runs.

See [808's diagnosis](motion808.md#why-the-room-paused) for the origin jump and forced cloth resets. The new trajectories retain 808B's solution. The test counts only new draws and a corresponding completed fixed step in each worker. It checks 1× time, the original dress and pack, 1160 × 820 at DPR 1, at least 20 seconds after natural recovery and bounded endpoint debt. Submission times and animation callbacks are distinct from physical display scanout. Cold startup and worst-case pacing remain open. The recorded film has its own controlled clock and contributes no live timing evidence.

## Reproduction

Use the current isolated local 808B and the three family source sets linked above. The supplied 809C room is already built. To regenerate into an empty sibling with its port free, run the family builders, then `motion809_support.py`, `motion809_support_b.py` and `motion809_roll.py`. Set `$env:ROOM809='809c'` and run `motion809_stage.py` once. Its `--serve` mode serves the staged copy on loopback. Never rebuild over running rooms. With the original dedicated test browser and the existing room available, use the following checks.

~~~powershell
$env:ROOM809='809c'
python -B -X utf8 tools/acg-character/motion809_stage.py --verify
python -B -X utf8 tools/acg-character/motion809_verify.py
python -B -X utf8 tools/acg-character/motion809_guard.py
python -B -X utf8 tools/acg-character/motion809_film_check.py
python -B -X utf8 tools/acg-character/motion809_timing.py 809c
~~~

For a new live receipt use `motion809_review.py` with the selected preset names separated by plus signs, then recompute timing. The review monitor writes [the status log](../../../Art/_incoming/motion797/room809c/review.log). Use the film task only with an empty camera output folder. Retain the previous camera evidence and raw timing attempts.
