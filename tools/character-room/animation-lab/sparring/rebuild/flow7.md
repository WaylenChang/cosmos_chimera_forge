# Greatsword R7 | 828C

Use sword_2h_r7.glb for sequences. Each animation has extras.id, route, start, end, delta, duration and event. Use asset.extras.transitions[from.end][to.start] in order between two takes. The entries are animation names. Reserve a route once it starts. Carry delta (metres, XZ) into the next actor origin exactly once, preserve the remaining fractional time, and skip duplicate boundary samples. Keep the sword on its authored track. Do not blend back to idle on every cut.

Use greatsword-R7-loops.glb for standalone review. Each ID includes the complete path back to its entry state. Carry delta on each repeat. A spin start therefore includes finishing the turn. Prefer the state bank for start, repeated loop and finish. Times in the catalog refer to the main action and closed cycle separately. Match events to their own segments when using the state bank.

The 120 Hz mannequin uses an estimated 4.2 kg prop with mass distributed over blade, guard, grip and pommel. The return clock estimates gravity and available braking effort about an accelerating grip. It is an authored trajectory model. The 54 Nm reference is a scheduling target for recovery, not a bound on the attack or a validated physical measurement. Flat support requires a temporary left-hand release during the handover. Contact screening covers the comparison rig and prop only. Retargeting, gear clearance and gameplay acceptance are separate.

Run python tools/character-room/animation-lab/sparring/rebuild/watch.py deliver7 with the existing lab and CDP test browser running. See r7-seams.json for ordered route checks and r7-catalog.csv for review links.


## Review

[Queue a sweep, guard, block and overhead](http://127.0.0.1:19831/compare?weapon=sword_2h&view=flow&role=atk_sweep&queue=guard,block,atk_front) · [Repeat a turn](http://127.0.0.1:19831/compare?weapon=sword_2h&view=flow&role=atk_whirlwind_start&queue=atk_whirlwind_loop,atk_whirlwind_loop,atk_whirlwind_finish&trail=1) · [Sparring](http://127.0.0.1:19831/?version=R7&weapon=sword_2h)

The left R6 control holds its last sample while the right R7 transfer completes. Pause to replace the take, or add one with +. During playback the action selector appends. Full-range repeat cycles the whole queue. The I/O selection is for inspecting a subsection and can cut across the motion.

The comparison scene carries the actor through each cut. Sparring uses the same states for two attacks and the defensive response. Replaying a complete sparring encounter resets the two starting positions. A route through the spin state may require a complete windup or finishing strike. Inspect individual action events before assigning damage windows. The stand-alone cycles contain a marker for the primary strike only.

The seam receipt compares 53-node mannequin transforms in the travelling actor frame. speedDelta compares scalar tip speeds. vectorDelta compares straight chords on consecutive 1/120-second intervals. tangentDelta transports those velocities by half the sampled rotation to compare them at the same instant. angularDelta is in degrees per second and bodyDelta is in metres per second. The collision reports sample the 120 Hz grid and interpolated midpoints. Intentional hand contact on the grip and normal joint folds are excluded.
