# Collar seat and webbing 80

Local studies only. No change to Release, GLBs, animations or wardrobe defaults outside these rooms. The unloaded control is [78seat1](http://127.0.0.1:18821/) and the equipment candidate is [80i](http://127.0.0.1:18830/). See [78f and 79h](collar78.md) for the previous controls.

## Fixed garment

Use the same unloaded support in both states. Lower the Roen hood fold, reduce the Yeh placket stand-off and collar bulge with both stripes, and draw Amemori's crossover and binding closer before constructing its returns. The model and clip resources stay fixed. At 150 matched idle and pickup samples the Yeh edge mean changed from 5.83 to 4.15 mm. The closest Amemori under-return span is 0.542 mm. Review that tight fold separately. Distance alone cannot exclude a cut.

## Strap-only adjustments

The player samples clothing in chest coordinates on a cylindrical chart with vertical front and rear extensions. Adjacent stations constrain two edge heights. Roen uses horizontal rays for the lower turn. Bilateral reach changes the route beside the sleeves without driving arm bones. Check the high shoulder, lower turn, hood edge and pickup with the same cameras. The new path over the collar can bridge a ridge and produce visible lift. Trials 80a through 80h are diagnostic. In 80h the two styles had 8/36 affected Roen samples and 3/36 Yeh samples, with residual Amemori pickup contacts. In 80i the Roen band turns lower and draws inward beside a raised sleeve, and the Yeh band has a local allowance over the braid. Amemori retains the 80h route.

## Recorded results

The 80i screen found strap or pad contact in 6/36 Roen, 1/36 Yeh and 4/36 Amemori samples. The separate walk/run replay found 6/112, 2/112 and 0/112 respectively. Amemori still crossed the shoulder facing during pickup. Use [the handoff checker](collar-handoff.md) to list affected gait frames. Do not transfer these results to 81 or 82.

## Replay

- From the repository root run `python -B tools/acg-character/check_fit78.py fit78seat1` for the unloaded ledger. Existing rooms restart with `python -B tools/acg-character/fit80.py fit80i 18830 --serve` or the unloaded name and port. Rebuilds require a fresh folder and port. Use the existing room CDP port.
- In Art/_incoming/astraArt18/fitting/fit80i, status.html reports review and motion. The watch_fit80.py supervisor runs the matched screen, check_fit80.py, then 30 Hz walk and run including the endpoints. It writes failure.log and requests a Windows alert on worker failure or prolonged inactivity. Check surviving processes before restarting.
- review.html compares the loaded player with the unloaded room. contacts.csv compares triangle pairs against 79h. edges.csv records unsigned distances to the closest tested cloth triangle at both edges and the section minimum. Review covers mounted and unmounted clothing position arrays at matched clip times. Gait tests use the mounted outfit continuously. These checks exclude some hardware, second LOD, hidden skin, fabric self-contact and arbitrary transitions. Remaining contact, stored animation fidelity and visual acceptance are separate decisions.
