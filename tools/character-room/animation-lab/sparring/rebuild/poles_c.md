# Two-handed melee C

This local comparison sibling retains [the first A/B study](poles.md) and all its inputs. The running room reads `B/*_pC.glb` on the same 19831 origin. It uses 120 Hz keys, the original 828C roles and a separate C revision. The earlier R10 and fitting model selections remain intact.

- [Scythe roll](http://127.0.0.1:19831/compare?weapon=scythe&view=refine&role=adv_roll_right&rate=0.5&zoom=0.72)
- [Axe finish](http://127.0.0.1:19831/compare?weapon=axe_2h&view=refine&role=atk_whirlwind_finish&rate=0.5&zoom=0.76&preset=side)
- [Axe transition](http://127.0.0.1:19831/compare?weapon=axe_2h&view=polish&role=atk_roll_right&queue=atk_sweep_r&rate=0.5&repeat=0&trail=1)
- [Duel](http://127.0.0.1:19831/?weapon=axe_2h&opponent=scythe&version=PC)

Use `view=refine` for A/B/C and `view=polish` for B/C at the same point in the same chain. The latter evaluates both sets of joints against the same clip boundaries, time and accumulated travel. Retain `view=poles` to see the 828C transfer, A and B, and `view=chain` to compare separate recovery with early cancellation. Use a short queue to inspect the handoff. With no queue or a late input, the performer finishes the motion. The hilt camera follows both hands. A fixed frame in a URL pauses playback.

## Motion design

The mounted weapon and mass assumptions come from the B metadata. No new video or performance donor was used. The solution keeps the authored trunk, legs and pace. It protects two keys at each transfer boundary, both sides of each impact, the selected working face and every shared locomotion entry. A rolling attack and its matching movement accept a shared correction together.

- On the roll, carry the handle higher across the ribs, bring the butt away from the tucked shin and steer the complete head over the floor. Each family uses its own hull, grip stations and amount of shaft travel. The scythe can feed 124 mm of handle through the hands during the tuck.
- On the axe and hammer spin exit, wait for the branch window, open the hand spacing while braking, guide the head around the chest and rotate the axe flat past the forearm. The continuous spin and the standalone finish share this correction.
- Near a seam, use the incoming grip direction and elbow path before solving both arm lengths. The elbow is free to move around the shoulder-to-hand chord. Transport the palm around the shaft and rebuild the fingers. Dampen forearm twist independently of the working face. Preserve the B interval where a candidate adds crossings or loses too much angular continuity. The second review compares both swivel and physical elbow displacement near extension.

## Reproduction and evidence

Use the project root and the existing test browser on port 19383. `poles_c_job.py self-test` exercises the failure receipt. Run `complete` and then `wrist` as supervised jobs using the same script. Finish with `twist axe_2h scythe banner_2h staff_2h` to compare alternate palm paths for the remaining extreme cases. They record progress under `.local/rebuild40/poles/C` and in [the live log](http://127.0.0.1:19831/status). The second pass pins its input to the archived first complete C audit and GLBs in `pre-wrist`. The `pre-twist` snapshot pins the input to that last comparison. The separate `trial` directory predates that baseline. Retain these checkpoints when comparing variants.

After export, run the following checks against the running room.

```powershell
$r = 'tools/character-room/animation-lab/sparring/rebuild'
node "$r/poles_test.cjs" C
node "$r/poles_solo.cjs" C
node "$r/poles_c_focus.cjs"
node "$r/poles_controls.cjs" C
python -B "$r/poles_c_report.py" seal
python -B tools/acg-character/check_greatsword_handoff.py --live
```

The C report records measured regressions as well as gains. The zip is a review archive that depends on the original project, server and A/B banks. The elbow, wrist, contact and shoe metrics are screening tools. Check the cited views in motion before adopting changes. The duel uses the existing gameplay proxy.

