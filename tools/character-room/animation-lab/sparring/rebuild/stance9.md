# Greatsword R9 | Foot support and weight transfer

[Compare the spin and left sweep](http://127.0.0.1:19831/compare?weapon=sword_2h&view=stance&role=atk_whirlwind_start&queue=atk_whirlwind_loop,atk_whirlwind_finish,atk_sweep_l&focus=feet&repeat=0)

Use greatsword-R9-combos.glb to review seven baked sequences, including SpinToLeft. Use sword_2h_r9.glb for live branching. The 19 attacking actions and 289 outgoing transfers have revised support. Other R8 actions and stance changes retain their previous tracks. Use the 120 Hz departures, resumes, XZ offsets and events embedded in the R9 animation metadata. Do not reuse R8 offsets, add treadmill speed a second time or shorten the distance after baking. Apply delta once per fully consumed segment. At a combo cut, use the link delta in place of the abandoned action tail. See drive8.md for the shared branching rules.

## Reading the evidence

The left panel plays R8 and the right panel plays R9 on the same clock. Foot framing keeps the central area fixed against the ground grid and follows larger travel. Each small grid cell measures 0.1 m. The controlled body is the 53-joint comparison mannequin. Body mass of 54 kg and a distributed 4.2 kg sword are estimates. The solver transfers the hips, adjusts spine counter-rotation, and moves the shoulder assembly, both grasp frames and weapon origin together. Blade orientation and primary attack ticks are preserved. A pivot may turn the heel while the forefoot bears weight.

In r9-validation.json, parent and fixed compare the same sole material point on the R8 contact intervals. At each 120 Hz interval, identify the lowest R8 shoe vertex, track the same vertex to the next key in each version, and sum the horizontal distances. Both original endpoint heights must be within 12 mm of the floor. The contact values repeat the test with the R9 support mask and index. Lost and added counts report changed contact intervals. Distances sum both feet when both are down. This measurement includes intentional pivots and the edges of takeoff and landing.

For links, supportMm tracks one vertex per planted phase from 13 to 43 percent and 55 to 85 percent of the transfer. doubleMm measures the largest sole gap over the central overlap. Weight is the estimated combined centre of mass projected along the line from the original support ankle to the receiving ankle. Values below and above 0.5 indicate which side of the midpoint the projection occupies. These are kinematic estimates, not ground reaction forces. Body and weapon checks include native and interpolated midpoint keys with the same exclusions as R8. Equipment, clothing and Unity retargeting on the production body are outside this check.

Run python watch.py bake9 and then python watch.py audit9 in the rebuild directory. From the repository root, run node tools/character-room/animation-lab/sparring/rebuild/stance9_test.cjs against the active CDP test browser and lab, then python -B tools/character-room/animation-lab/sparring/rebuild/stance9_pack.py.

