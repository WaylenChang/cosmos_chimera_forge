# Amemori 828C · combat repeats

[Open the room](http://127.0.0.1:19747/) · [827B control](motion827.md) · [Local results](../../../Art/_incoming/motion828/828c/tests.log)

The room starts on the greatsword reverse sweep with repeat enabled. Use L or the repeat control. Use the same action twice in a combo to repeat it. Different attacks, shared movement entries and explicit start → loop → finish queues keep the 827B handoff. Switching during a return waits for it to finish. Turning repeat off during the strike stops at the last whole tick before the authored end.

## Implementation

The [sibling builder](../../../tools/acg-character/motion828_stage.py) pins the 827B player 900cd139, controls e808ee9d and model c5fbd07c. The 828C player 3d09d47a and controls cebf8cfb share the unchanged model. Only this local room has the [repeat sampler](../../../tools/acg-character/motion828_loop.js). No changes to shared controls, 827B, Release 326, saves, Drive or Unity.

- Preserve the authored time grid up to recovery. Round float32 durations to whole 30 Hz ticks. Share the repeat period across the timeline, mixer and queue. Keep stride and continuous spin cadences. Blend other returns using the mounted arm variant, hand-relative weapon and support socket. Return horizontal travel through the physics history in the translating bone's parent frame.
- 828A interpolated the support wrist through the long handle. 828B keeps the wrists on the outside of the shaft. 828C also accounts for root-driven unarmed rolls and uses the matching landing or takeoff when repeating an isolated airborne dual flurry phase. A full start or finish repeat takes 82 ticks. The continuing wheel stays at 16 ticks.
- The first picker comparison missed the basic roll alias. The initial dual test expected the public ID instead of the resolved short variant. The first detached skeleton check omitted the inverse bind matrices. Corrected the diagnostics and retained the failed runs separately.

## Verification

- [Inventory](../../../Art/_incoming/motion828/828c/check-1798440722676/catalog.json) and [seams](../../../Art/_incoming/motion828/828c/check-1798440722676/seams.json) cover all 1,501 armed IDs including 686 attacks, plus 60 related clips. Actions and Combos expose the same 1,443 enabled choices after alias resolution. 454 takes keep the source period and 1,107 have a return. The [boundary test](../../../tools/acg-character/motion828_seams.cjs) samples the served mixer logic on separate skeletons at both edges and through each return. Hip, hands and feet matched the opening sample at one and two periods. The 1,502 available primary prop positions also matched at one period. These checks do not measure full skin, secondary objects, continuous contact or perceived smoothness.
- [Dressed repeats](../../../Art/_incoming/motion828/828c/check-1798440773217/) cover greatsword reverse, left roll attack and both dual flurry halves. [Queued repeats](../../../Art/_incoming/motion828/828c/check-1798440810497/) cover greatsword reverse and continuous dual flurry. Each diagnostic crosses two wraps and checks three worker counters. The greatsword reverse retains 64 authored ticks and adds 16 return ticks. Its largest tracked final step into the next cycle is 2.04 mm. [Transport](../../../Art/_incoming/motion828/828c/check-1798440756641/transport.json) covers pause, seek, step both ways, replay, speed and disabling and re-enabling repeat.
- The wheel loop recenters 495 mm under the tracking camera each revolution. Released capture items shrink and respawn in hand for the next throw. Review recentering, foot slide, projectile resets, prop clearance and full dressed contacts before adoption. No full-catalog visual acceptance.

[Live 1× run](../../../Art/_incoming/motion828/828c/check-1798440830903/summary.json) on the greatsword reverse crossed nine wraps in 727 consecutive submissions. Body, draw and all three completion counters advanced together. Cold and warm rates were 29.069 and 29.394 FPS. The largest interval was 58.885 ms and final debt was 774 ms. No worker errors. The sustained 30 FPS gate remains open.

## Reproduction

Use the repository root. Run the [browser checks](../../../tools/acg-character/motion828_check.cjs) sequentially on the existing 19383 browser. Build only if the stage does not exist. Use --serve when stopped.

```powershell
python -B tools/acg-character/motion828_stage.py --verify
node tools/acg-character/motion828_check.cjs 828c --seams
node tools/acg-character/motion828_check.cjs 828c --transport
node tools/acg-character/motion828_check.cjs 828c --check chr_atk_sword_2h_sweep_r chr_atk_dual_flurry_start chr_atk_dual_flurry_finish chr_atk_sword_2h_roll_left
node tools/acg-character/motion828_check.cjs 828c --combo chr_atk_sword_2h_sweep_r chr_atk_dual_flurry_loop
node tools/acg-character/motion828_check.cjs 828c --live
```
