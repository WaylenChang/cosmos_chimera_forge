# Collar studies 78f and 79h

Unloaded [78f](http://127.0.0.1:18806/) follows [77v](collar77.md). Loaded [79h](http://127.0.0.1:18818/) adds the harness from [76](strap76.md) without replacing the revised blouse or opening. Local viewer copies only. No export or adoption.

## Unloaded

Use the four dressed reference views. Infer the hidden shirt edges from the exposed neck, waist, belt, open panels and side views. Keep the hood return above the jacket, the sailor flap over the shoulder, and the standing crossover over the lining with its tail under the obi. Do not interpret relief at a fold as a detached seam.

- Roen. The last hood stations now follow the radius of their neighbors. The maximum sampled rear extent changed from 171 to 159 mm in mesh coordinates.
- Yeh. Preserve the open front below the knot. Seat the upper inner edge over the torso and add ease behind the shoulder blades. The free-edge distance to the blouse and puffed sleeves averaged 7.96 → 5.83 mm at 150 matched idle and pickup stations. Thirteen distances increased. The full sparse screen peaked at 16.2 mm. Distances are unsigned and cannot rule out cuts.
- Amemori. Use the actual Inner mesh. The curved returns follow both collar roots and the jacket. The rear sleeve cap now covers the lining during pickup. Reject 78c and 78d. An extra patch did not cover the opening. The replay under sleeves/ with the shared motion resources reproduced all 192 unloaded images and all recorded collar measurements.

Run 'python -B tools/acg-character/check_fit78.py fit78f' and 'python -B tools/acg-character/collar77_review.py fit78f'. The baseline for the matched edge distances is fit78base/quick. The visual baseline is collar77v/review. The static source checks include the jersey seam and cropped elastic in posed space. Return triangle area alone cannot establish winding or self-contact.

## Loaded

Historical pressure experiment only. For fixed garments use [80](fit80.md) and the [current role controls](collar-handoff.md).

Keep the separate harness36 and fitting edits. The front63 function lies between them. Loading the whole donor block would overwrite the blouse. Restore cloth before each solve. Evaluate the sailor braid along the deformed panel, support the hood above the band, and let the moving shoulder facing slide against the webbing. The pad and strap use different station counts. Amemori uses 7 columns on each strap face and 9 on each pad face.

Use 'python -B tools/acg-character/check_fit79.py' for the matched 79b and 79h mesh pairs and the local HTML comparison. Idle tests include removal and remount. Run includes frames 8, 9 and 10 at 30 Hz. Walk, pickup and sneak use four phases each. Check the recorded contact positions before changing pressure. The pair screen tests webbing and pads against selected surfaces and trims. It does not test every buckle, lower attachment, sleeve against torso, hidden skin, continuous interpolation or a second LOD.

79h uses bilateral arm reach to release the shoulder support during pickup. Amemori original pickup triangle pairs were 188 in 79b, 1676 in 79g and 188 in 79h. Sampled run and sneak crossings cleared for Amemori. Across both styles 79h cleared seven mesh-phase pairs versus 79b and added none. Four existing Yeh blouse pairs increased by two or three triangles during sneak and run. Strap or pad crossings remain in 15/36 Roen, 32/36 Yeh and 8/36 Amemori samples. No direct hood, sailor collar, lapel or braid crossings appeared in the tested pairs. Check the reach transition continuously before adoption.

If stopped, restart with 'python -B tools/acg-character/fit78.py fit78f 18806 --serve' and 'python -B tools/acg-character/fit79.py fit79h 18818 --serve'. Keep the shared sleeve resources routed from hang61fit63c. Use a new name and free port when rebuilding. Use one existing Chrome session and a fresh OUT folder per capture.
