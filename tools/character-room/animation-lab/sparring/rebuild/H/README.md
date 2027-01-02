# H two-handed melee review

H is a local, independent review on 19831. The left lane runs the previous bank at source speed with standalone recoveries. The right lane carries a timely queue through moving exits. The two clocks may diverge. The control is G for spear, banner, staff and scythe, C for the axe and axe hammer, and R10 for the greatsword. Each H actor uses its own control. No casting, fitting, archive, save or adoption pointer was changed.

## Replays

- [Staff, two cycles and release](http://127.0.0.1:19831/compare?view=linkH&weapon=staff_2h&role=atk_whirlwind_start&queue=atk_whirlwind_loop,atk_whirlwind_loop&repeat=0)
- [Staff, sweep into all nine accents and dash](http://127.0.0.1:19831/compare?view=linkH&weapon=staff_2h&role=atk_sweep&queue=atk_whirlwind,atk_dash&repeat=0)
- [Scythe, two cycles and release](http://127.0.0.1:19831/compare?view=linkH&weapon=scythe&role=atk_whirlwind_start&queue=atk_whirlwind_loop,atk_whirlwind_loop&repeat=0)
- [Scythe, hook into the whole series and dash](http://127.0.0.1:19831/compare?view=linkH&weapon=scythe&role=atk_reap&queue=atk_whirlwind,atk_dash&repeat=0)
- [Spear](http://127.0.0.1:19831/compare?view=linkH&weapon=spear_2h&role=atk_front&queue=atk_whirlwind,atk_dash&repeat=0), [banner](http://127.0.0.1:19831/compare?view=linkH&weapon=banner_2h&role=atk_dash&queue=atk_whirlwind,atk_front&repeat=0), [axe](http://127.0.0.1:19831/compare?view=linkH&weapon=axe_2h&role=atk_whirlwind_start&queue=atk_whirlwind_loop,atk_whirlwind_finish,atk_dash&repeat=0), [hammer](http://127.0.0.1:19831/compare?view=linkH&weapon=axe_hammer_2h&role=atk_whirlwind_start&queue=atk_whirlwind_loop,atk_whirlwind_finish,atk_dash&repeat=0) and [greatsword](http://127.0.0.1:19831/compare?view=linkH&weapon=sword_2h&role=atk_whirlwind_start&queue=atk_whirlwind_loop,atk_whirlwind_finish,atk_dash&repeat=0).
- [Mixed exchange](http://127.0.0.1:19831/?weapon=staff_2h&opponent=scythe&version=PH)

## What changed

The whole series reuses the exact start, loop twice and finish samples. The first and final accents constrain incoming and outgoing cuts. Entering a complete flurry previously resumed near the finisher. In H that target uses its own start connector, then keeps both cycles. The next attack is reached from the finish connector after the final accent and before resting. Impact clocks are retained. Extra accents remain visual. The sandbox does not add damage events.

One-shot playback of a moving loop or windup ends with a finisher. A one-shot finisher stops in its ending stance. Timely actions continue the outgoing angular and linear path. A missed cut consumes the solo recovery and any necessary posture change. After commit the active link is retained. For an uninterrupted sustained attack, queue the loop as many times as needed. Repeating the entire playlist is a different control.

The solver follows the control's own anatomical path. It reallocates time from local work along the path, solves a bounded angular displacement over multiple keys with fixed boundary conditions, and rotates the whole upper chain around the spine. Its acceleration objective includes gravity and grip acceleration acting at the changing lever, with the estimated grip inertia translated by the parallel axis theorem. The torque budget scales the smoothing interval. Moving ports have a shared tangent from the measured loop. The legs, pelvis, arm rotations and rigid implement sample the same phase. Open-hand and blade supports are treated separately. Estimated masses and inertia are design inputs. This is an offline kinematic correction. It cannot demonstrate physically attainable muscle forces. A rapidly redirected hit can still have high acceleration.

## Verification and limits

Use .local/rebuild40/poles/H/actions.csv for the parent and H metrics per clip and branches.csv for every ordered pair, including the unqueued path. H research files require the parent project and its pinned data. With the original review server and CDP profile already running, use Python -B with H/watch_g.py self-test, then all, then player. Run node on H/continuous.cjs from repository root. Finish with Python -B on H/report_h.py. The supervisor uses the project progress log and the H progress log, detects interrupted workers and supervises its own exit. No browser relaunch is required.

Check the actual GLB keys plus local quaternion interpolation and FK at half steps. Timing is 120 Hz with a 240 Hz contact screen. Tip step is the norm of the difference between neighboring working-point velocity vectors in m/s. The reported public mean averages each clip's peak. Body step uses hips, chest, head, elbows and wrists. Angular speed uses radians per second. Elbow winding uses a transported plane over 1/6 second. Shoe travel is cumulative for the worse foot under the measured support mask. The tip speed minimum and low-speed time are measured over the middle 60 percent of the clip. A reversal may deliberately brake. These metrics are screens and do not constitute visual acceptance.

The R10 movement references use branch-specific adjustments and a translated crouch. Compare those attack prefixes to their own R10 controls. The six pole banks retain common prefixes. The phase test compares three successive boundaries and the direct start-to-finish edge. Native and half-step contact tests use the mounted rigid prop against the mannequin, excluding hand-to-handle contacts. Axe-family intersections, residual stronger turns and uneven foot loading remain review items. No dressed-character, PvP clearance, physical cloth, hardware frame-pacing or Unity acceptance is claimed.

