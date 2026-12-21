# Walk fitting 66c

Follow [65f](walk65.md) for the local control. This is a walk-only viewer study. Keep the 65f inputs and selected Release intact. [Open the candidate](http://127.0.0.1:18593/) and select `chr_walk`. Restart an inactive server with `python -B tools/acg-character/hang61.py hang61walk66c serve`.

## Support

65f moved the pouch, binding and flap separately from the clip. In the thigh frame the bag and strap boxes were separated by 5.5–9.1 mm on original and 7 mm on alternate. The alternate strap sits 80 mm lower. Both source straps also had end faces spanning the leg.

Sample the right thigh for each belt row and transfer the skin weights at the radial contact. Replace the disc caps with an inner return wall. Keep a local reinforced seat. Attach the pocket assembly at that seat, including the clip. An independent replay checks pocket-to-strap triangle contact on every frame, separately from signed lateral box separation. Contact at a mount is intentional and does not establish attachment strength.

66a retained the crossing caps. 66b closed the belt but drove the sling into more pleats. 66c changes the lower pressure allowance and the free sling path. Keep the source clocks and damped motion. No trial changes the authored actions.

## Recheck

Use `node tools/acg-character/test_walk66.cjs` for topology and restoration. Run `python -B tools/acg-character/verify_pocket66.py 66c check` for the recorded attachment replay and `python -B tools/acg-character/compare_walk66.py 66c` for the paired report. The latter writes `index.html`, `walk.csv` and `walk.json` under `Art/_incoming/astraArt18/fitting/hang61walk66c`. The 66base probe replays the original served 65f script with added strap and clip coverage. Use a fresh study directory for new recordings.

Count triangle pairs at four phases per style and pack state, including assembly contacts. The mount replay alone covers 68 frames per style. The matched 26 angle peaks do not certify all garment trajectories. Full hidden skin, independent cloth self-contact, strain, interrupted transitions, all other clips, export and adoption remain untested.
