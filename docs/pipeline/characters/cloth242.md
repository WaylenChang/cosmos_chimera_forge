# Amemori paired seam study 242

Local only. Preserve 155 and the selected release. Use [238](cloth238.md) for the visual and material control. The run comparison is in rain82cloth242/runViews/index.html. The live validation page is rain82cloth242/validation242/status.html. Do not start another copy.

## Physics and evidence

The 238 running peak was a shortened shared hem at row 40, step 21. The next row was already in tension. 239 applies common-axis rotations on a half-turned grid to preserve winding, diagonal and both material lengths. An aggregate score allowed one new bad triangle to cancel a gain elsewhere and the final wall check rejected the entire correction. 240 tracks each incident triangle during line search. Applying the guard before wall settlement added a locally opposing face on bow step 13. 241 retained the original upper seam solve and applied the new check only to the finished hem. Its 19 recorded inputs passed but its continuous run had three new thin triangles, one reversal and one opposed triangle at step 2.

242 keeps the contact warm start at the supported state before the final hem rotations. Both supported and final surfaces must pass contact and length checks for reuse. The real time step and particle history are unchanged. Neither motion identifiers nor pose indices enter the player.

The first 24-step mounted run against 238 reduced peak width error from 74.011 to 53.693 mm with no new thin, opposed or reversed count on any of 96 panel samples. The largest grain error was 0.07985 mm and target gauge error 0.000151 mm. No arm contacts were detected. Local peak travel rose up to 0.324 mm at step 21. At step 23 the new shape differs by up to 11 mm from 238. The step 2 surfaces matched exactly. Review all sample images. This does not certify full motion clearance, proper drape, absence of existing folds or real-time throughput.

## Reproduction

Use cloth242.py with retained 241 player source and shared 238 assets. A scratch rebuild verified every staged file against the mounted room. Keep the two-step chain through cloth239.py and cloth240.py if rebuilding the intermediate players. 239 and 241 duplicate runners were retired. The frozen run239 raw input was removed after verifying every image in runViews. Regenerate it with the runViews241 capture selection on 238 before offline replay. The first run is in runOnly242. compare240.compare reads the subsequent risk242 group. Use report242.py to regenerate the retained image review. The six-motion worker uses CLOTH_STUDY=242 and existing CDP 19383. Check the terminal evidence before further selection.
