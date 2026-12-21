# Walk fitting study 65f

Local study only. Preserve [63c](fit63.md) and the 64a simulation. The source and evidence directories under `Art/_incoming/astraArt18/fitting` are `hang61motion64a` and `hang61walk65f`. Open the [walk candidate](http://127.0.0.1:18590/) and select `chr_walk`. To restart an inactive server run `python -B tools/acg-character/hang61.py hang61walk65f serve`.

## Method

Use the same GLBs, walk tracks, sleeve cache and simulation as 64a. Restore presentation geometry before the next fit evaluation and before disposal. Route Amemori's sling, clasp, pennant and pleats through sleeve pressure before drawing. The corrections apply only during walk. Transitions into and out of walk still need visual review.

- Roen. Lift the front of the headphone band over the storm guard. Retain the earcup connections and the rear hair clearance. Drop the free tool loop away from the jacket.
- Yeh. Seat the net bag forward and the crystals deeper within it. Extend the wallet bracket toward the wallet while retaining contact with the leg harness. Check the cuff edge separately.
- Amemori. Raise the sling and clasp together. Give the skirt side a shallow inward contour. Move the console and lantern assemblies with their trim. Retain the authored sleeve swing.

65a transferred contacts to the sleeve and collar. 65b still applied the sling correction after sleeve pressure. 65c missed the pressure hook during staging. 65d failed to resolve the callback across scopes. Do not use their results as 65f evidence.

## Recheck

Run `node tools/acg-character/test_walk65.cjs`, `node tools/acg-character/test_suspension64.cjs` and `python -B tools/acg-character/walk65_report.py 65f`. The last command checks the role receipts against 64a, compares the pose ledger and peak angles, and writes `index.html`, `walk.csv` and `walk.json` in the study directory. Each role has its own audit output folder. A new build needs a fresh destination. Never overwrite the recorded source or captures.

The scan covers named hanging families against drawn geometry and the fitting body. It measures intersecting triangle pairs at four phases per pack state per style. Inspect assembly contacts separately. The CSV retains individual pieces, unlike the grouped summary. Peak angles concern the 64a suspension groups, not the entire mesh trajectory. No continuous sweep, full hidden skin, independent garment self-contact, strain, grip, export or game acceptance.


## Walk evidence

65e verified the pressure hook but squeezed the hardware and skirt against one boundary. 65f reserves up to 22 mm for the outer layer on compressed side pleats. Keep the 65e comparison. All six rows matched 64a peak angles. The 48 samples cleared headband/jacket, net/palm and clasp/pleat cuts. Sling/pleat fell from 78,566 to 9,468. Check the remaining tool loop, cuff edge, game strap, pennant, sling and glove contacts. The recessed crystals have more net contacts. Inspect the displaced pleats against skin and neighbouring folds before adoption.
