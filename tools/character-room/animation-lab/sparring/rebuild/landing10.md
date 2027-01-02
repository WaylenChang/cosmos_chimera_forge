# Greatsword R10 | Push-off, landing and transfer

[Play the landing chain](http://127.0.0.1:19831/compare?weapon=sword_2h&view=landing&role=atk_jump&queue=atk_jump_right,atk_sweep_r&repeat=0&rate=0.25) · [Inspect the feet](http://127.0.0.1:19831/compare?weapon=sword_2h&view=landing&role=atk_jump&queue=atk_dash&repeat=0&rate=0.25&focus=feet&frame=174)

Use sword_2h_r10.glb for live branching and greatsword-R10-combos.glb for nine fixed sequences. JumpReturn and CrossLanding cover all four attacking directions. The original R9 bank is the left reference. No changes to the release model or saved selections are required. The comparison uses the 53-joint review mannequin.

## Timing

Read the move's landing metadata at 120 samples per second. Push is the last grounded key. Touch marks the first shoe reaching the ground. Absorb samples the knee and pelvis response 19 ticks later. This is a comparison point and may precede the lowest pose. Resume offsets have to be subtracted from these indices for the currently playing segment. On an accepted chain, cut at depart, start the connector there and continue the target at resume. Apply only the connector delta when the source recovery is skipped. Use the full source recovery and its own delta when no attack is queued. Direct spin boundaries share a key. The supplied combination and transition tables retain the original attack IDs.

The solver tracks horizontal movement at the lowest boot material point and releases the constraint in flight. The pelvis takes the landing load first. The chest follows with a delayed forward and lateral angle based on the blade lever arm. The arms, both grips and the prop follow that rotation together. On the forward heavy cut the front foot receives load before the other foot, with separate return steps in the unqueued recovery. Each connector carries both endpoint samples into the transfer. Swing-foot placement changes while the other leg supports the body.

## Checks

In r10-validation.json and r10-stance.csv, parent follows R9's lowest sole vertex over intervals with both endpoint gaps below 12 mm. Fixed evaluates that same vertex and those same intervals on R10, including deliberate changes to footfall timing. Contact repeats the measurement on the actual R10 contact intervals and vertices. Distances accumulate horizontal travel over both shoes and include rolling contact and pivots. The interpolated entries also test local track midpoints at 240 Hz for jump and connector clips. A shoe that is actually stepping in R10 can still be counted on the frozen R9 mask. Compare these measures separately.

SupportMm tracks one material point during each planted portion of the transfer. DoubleMm measures the maximum sole gap over the common support window. Weight is the combined centre of mass projected onto the ankle line before and after the transfer. It must cross the midpoint toward the receiving foot. This is a kinematic check using assumed masses of 54 kg for the body and 4.2 kg for the weapon. The tests do not measure ground reaction forces. Clearance and self-contact checks cover the comparison geometry and its screened pairs, including midpoint interpolation. Production mesh, clothing and engine retargeting require their own review.

## Rebuild

From the rebuild directory run python -B watch.py bake10 followed by python -B watch.py audit10. From the repository root run node tools/character-room/animation-lab/sparring/rebuild/landing10_test.cjs on the lab CDP session and then python -B tools/character-room/animation-lab/sparring/rebuild/landing10_pack.py. Packing verifies the served file digest, the two-key handoffs and the baked examples.

