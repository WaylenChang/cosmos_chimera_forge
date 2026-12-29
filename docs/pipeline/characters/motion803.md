# Amemori 803 equipped movement and defense

[Open 803](http://127.0.0.1:19615/) · [802 control](motion802.md) · [Live measurements](../../../Art/_incoming/motion797/room803/measurements.md) · [Job log](../../../Art/_incoming/motion797/room803/review.log) · [Readback](../../../Art/_incoming/motion797/room803/verified.json)

## Review routes

Select the weapon in 持武與徒手, then choose a movement, guard, reaction or attack. The 40 entries include seven two-handed families, four single-hand families, dual weapons, free hands and 27 ranged or throwing configurations inherited from 802. The action filter contains 158 movement choices, 80 guards and blocks, 40 reactions, two ready poses and 190 attacks. The [menu index](../../../Art/_incoming/motion797/room803/menu.json) maps the control to the clips. Use the head selectors for both hands on dual attacks. Variants share the public action label. The family change retains a compatible action and otherwise starts a walk. Poses are authored at 120 Hz. Action events use a 30 Hz clock.

| Focus | Review |
|---|---|
| [Greatsword](http://127.0.0.1:19615/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=adv_sword_2h_run) | The tip trails the pelvis by 27–37 cm and clears the plane by about 1 mm through walk and run. The torso leans 13–16° on the walk and 20–23° on the run. |
| [Hammer](http://127.0.0.1:19615/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=atk_axe_hammer_2h_whirlwind) · [Axe](http://127.0.0.1:19615/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=atk_axe_2h_sweep) | The front hand carries at an estimated balance point of +175 or +151 mm in shaft space. The hand slides to −144 mm for the swing and returns during pickup. The continuous whirlwind keeps the rear grip through the loop. Hammer dash uses chr_atk_dash. The established chr_atk_axe_hammer_2h_dash alias carries the long axe. |
| [Banner](http://127.0.0.1:19615/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=atk_banner_2h_whirlwind) | The banner shares spear motion, including the load into the rapid thrust chain. The gold-trimmed forked field is modeled on the shaft as a rigid prop. Flag fabric simulation is outside this study. |
| [Dual jump](http://127.0.0.1:19615/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=atk_dual_jump&right=dagger&left=sword) · [Wheel](http://127.0.0.1:19615/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=atk_dual_flurry&right=sword&left=sword) | Longer reach governs the jump. Paired short twins reach 4.18 cm, paired daggers 4.32 cm and swords 5.49 cm above the floor. The wheel winds up and rotates forward with the two tips directed outward. +Z is forward. |
| [Dagger](http://127.0.0.1:19615/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=atk_sword_1h_jump&main=dagger) · [Shield](http://127.0.0.1:19615/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=def_sword_shield_guard_block) | The 12 tested single-hand jump configurations clear the floor by about 1.8–2.9 cm. Short tools use greater shoulder, trunk and elbow travel. The middle 180–270° sector lasts two ticks in the single-hand turn and 2.5 ticks in the dual turn. |
| [Free-hand run](http://127.0.0.1:19615/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=adv_unarmed_run) · [Ground punch](http://127.0.0.1:19615/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=atk_unarmed_jump) | Free hands and short blades share a 20-tick running stride at 2.76 m/s, compared with 22 ticks at 2.31 m/s for regular dual and single-hand loads. Speeds refer to support travel on the treadmill. Free-hand impact is at tick 43. |

## Observation and coverage

- The [hammer demonstration](https://gamewith.jp/mhwilds/461260) showed a slow load at samples 42–54, acceleration at 57–60, compression at 63–66 and pickup at 69–75. The [heavy motion check](../../../Art/_incoming/motion803/heavy/audit.json) includes an authored drop from 13.78 to 0.11 m/s around the hammer jump hit.
- The [dual demonstration](https://gamewith.jp/mhwilds/461259) showed a short wind-up through 0.30 s, cuts near 0.40 and 0.80 s and further contacts around 1.2 and 1.5 s. The [dual study](../../../Art/_incoming/motion803/dual/verified.json) uses staggered contacts and an outward forward roll.
- The [spin demonstration](https://gamewith.jp/zelda-totk/article/show/408810#1-6) showed a compressed stance at 3.20–3.30 s, a flash and arrest around 3.50–3.70 s and fast continuation at 3.8–4.1 s. The [single-hand study](../../../Art/_incoming/motion803/shield/checks.json) applies the cadence to original trajectories. Other weapons use analogous timing.
- The [heavy skin check](../../../Art/_incoming/motion803/heavy/skin.json) retained four flags over 143 poses. Inspect right upper arm against trunk on greatsword run 4 and 16 and dash 14, and hammer against skin on forward roll attack 58. The wrist angle proxy reaches 69.8° on the greatsword walk. The [dual](../../../Art/_incoming/motion803/dual/review.json) and [shield](../../../Art/_incoming/motion803/shield/limbs.json) screens covered 557 and 577 sampled poses. [Free-hand measurements](../../../Art/_incoming/motion797/room803/unarmed-skin.json) include quarter steps around touchdown. The original 61 flagged snapshots in 143 free-hand samples cleared after moving the guard forward and sweeping the free elbow clear of the knee. The lowest striking hand sample cleared the floor by 0.86 mm.
- Ranged guards brace the carried equipment with weight transfer, a protected recoil and a separate unguarded response. Overlap screens do not establish continuous clearance, finger pressure, cloth and pack contact or visual approval. Impacts represent successful hits. Misses, real targets, damage, gameplay transitions and Unity integration remain separate. Release 326, 800 and 802 are unchanged.

## Two-view review

[Watch the silent 35.8 s reel](../../../Art/_incoming/motion797/room803/Amemori-803-final.mp4) · [Camera and event manifest](../../../Art/_incoming/motion797/room803/film-final.json). The 16 takes total 1,074 frames at 30 Hz. Gold ticks mark the authored contacts. This fixed-clock capture replays from entry and is excluded from the live timing tests.

| Start | Takes |
|---|---|
| 00:00.00 | Greatsword walk, hammer run and axe swing |
| 00:05.53 | Charged hammer whirlwind |
| 00:10.87 | Banner walk and rapid thrust chain |
| 00:15.33 | Free-hand sprint, ground punch and guarded impact |
| 00:21.20 | Short blade sprint and jumping cut |
| 00:25.47 | Shield block and unguarded hit |
| 00:28.40 | Single-hand turn |
| 00:31.17 | Dagger and sword jump |
| 00:33.43 | Forward wheel with paired swords |

At hammer 15 and 54 the gap between the hands visibly closes. At punch 43 the free arm clears the planted knee but the loose sleeve is near the floor. At wheel 23 and 33 the tips point out on opposite sides, followed by a two-foot landing at 45. The silver tips have low contrast on the pale background. Review their path in the interactive room. These spot checks leave final visual approval open.

## Integrated checks

The player starts with c33fbee8 and the model with b1a55f5f. The 477 prior IDs remain in the 693-clip model. The build adds 216 clips and revises 110. The 18 flag clips share the corresponding spear channels. New motion data reuses byte-identical accessors, avoiding about 43 MB of duplicate arrays before the final free-hand correction. The player reuses interpolation operands. The worker source, physics substeps, collision passes, clothing layout, precision, mesh and scheduler stay at 802 settings.

The first control pass stopped on the legacy spear idle entry because it had no action category. The final selector places spear and banner ready poses under defense. A [standalone filter test](../../../Art/_incoming/motion797/room803/filter-check.json) exercised the generated JavaScript for all 40 groups, 470 action choices and 59 head combinations. The [mounted test](../../../Art/_incoming/motion797/room803/focus.json) exercised 14 choices, 19 weapon changes and idle restoration in the dressed room. It covers both orders of a sword and dagger. The [room capture](../../../Art/_incoming/astraArt18/fitting/motion803/match1798345591726644300/room.jpg) shows the selector on direct banner entry.

The initial comparison tried to reset the clock between run and walk. The playing room retains the current gait clock and the test stopped at that assertion. The repeat uses two unchanged armed actions with identical entry routes and timestamps on 802 and 803. This is independent of the live speed checks.

## Live timing and remaining limits

Five 20 s intervals and one 40 s repeat passed the 1× playback gate. All 4,206 fresh renders had one current body step and three matching garment completions. Rates were 30.021–30.039 FPS and Hz, with p95 gaps of 39.31–40.28 ms, a worst gap of 52.74 ms and zero gaps over two ticks. The first ground punch interval briefly reached 96.59 ms of outstanding simulation time and recovered below one tick after 2.08 s. Its repeat peaked at 28.49 ms. Cold debt at 96 steps ranged from 0.929 to 1.460 s and is excluded from the measured intervals. The original 802 warm-up measurements cover other actions. No speedup over those different intervals is inferred.

The [paired check](../../../Art/_incoming/motion797/room803/parity.json) matched all 109 observations of the greatsword front attack and spear jump. The visible geometry, bone and recorded strap checks agreed. Twelve thumbnails differed in [28 pixel locations](../../../Art/_incoming/motion797/room803/pixels.json), with a maximum per-channel difference of 16. The live checks cover the five named actions at 1160 × 820 and DPR 1. Cold startup, every possible equipment combination, continuous collision and game performance remain open.

## Local recovery

Use Python with -B -X utf8 from tools/acg-character. The local Art tree and 802 stage are required. The 803 review uses Chrome on 19383 and the original player. Run motion803_stage.py --verify, or --serve on an unused 19615 for the already prepared room. Run motion803_verify.py for channel and prop readback. Keep the four author outputs under Art/_incoming/motion803. For fresh reconstruction only, run motion803_stage.py, then motion803_recover.py and motion803_finish.py (which calls motion803_panel.py) before serving. The early worker import failed on the first left sleeve ticket. Its files are preserved under failed-worker-start. The recovery restores the 802 bootstrap. The panel fix keeps action categories together when the shared range UI initializes.

Set AGC_TESTS to a space-separated list for motion803_review.py. Use focus, parity, individual action names without chr_, or film on fresh output. The monitor logs progress and alerts on child failure. Serialize runs. Check the existing worker before retrying. Use motion803_receipts.py to recheck the completed measurements.
