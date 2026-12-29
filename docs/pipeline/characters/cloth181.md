# Amemori 180 and 181 | Strain at close arm contact

Both experiments branch from [179](cloth179.md), retaining its model, fixed clock, actions, defaults and release pointers. The fitted asset uses the -astra_fit URL. Keep the original and failed prototypes.

## Diagnostic

Run strain180.py to instrument a frozen replay of running step 21. Panel 0, row 10 column 20, longitudinal edge length in mm was 5.4 before wrapping, 7.7 after the first weave, 83.7 after the first path solve and 54.1 after final support. The transverse edge at row 2 column 41 went from 2.0 to 25.7 to 55.8 to 46.1. Endpoints are near the proxies of both arm segments. Their straight interpolants pass through the proxy volumes while the closest of 17 samples to the actual arm triangles was 9.46 and 15.46 mm respectively. These are unsigned distances, with separate triangle intersection evidence.

Global arc redistribution, reducing the proxy radii and direct spring corrections before area recovery produced intersections or excessive strain. The 180 study backtracks on the fixed-length spheroid and permits motion within 0.1 mm of a highly stretched existing edge if the proxy correction does not grow. The change failed to shorten the two target edges. In 78 samples the maximum width error fell to 106.416 mm but thin projections increased from 18180 to 18195, reversals from 5198 to 5236 and peak panel area error from 5.610 to 5.828 percent. Opposing face counts fell to 2515. See faces/vs179.json. Keep this as a rejected comparison.

## Reproduction

Build with cloth180.py or cloth181.py and run the same script with --serve on 18981 or 18982 respectively. Follow the 179 capture procedure and run review180.py or review181.py. Run clearance180.py separately for 180. Use test_transport181.cjs with the staged 181 studio.js. Its synthetic cases cover seam pins, isolated panels, redistribution of a stretched line under rotation and rollback when contact blocks length recovery.

## 181 results

transport181.js spreads excessive elongation along occupied chords in both directions, then restores each longitudinal arc by projecting the length gradient on the free span. The tangent excludes normal motion near an active contact. If length cannot recover, restore the incoming column. No action names are used in the solver. New transport, corner, clock and original transfer checks passed.

At running step 21 the two tracked edges fell to 17.49 and 19.76 mm from 54.09 and 46.14. Original lengths were 4.415 and 4.604 mm. The sampled minima to arm skin are now 9.90 and 15.17 mm. In ten captures the largest longitudinal and transverse ratios fell from 12.25 and 10.02 to 5.44 and 4.75. Mean absolute local area error fell from 43.97 to 42.86 percent. The 95th percentile principal stretch increased on five of 40 panel samples. Counts of edges over double the cut length rose from 1333 to 1690 longitudinally and 2377 to 2425 transversely. See faces/edges.json.

78 steps had no sampled arm crossings. Lower garment measurements were unchanged. Longitudinal error stayed under 0.120 mm and paired gap error under 0.000175 mm. Peak transverse error rose from 109.375 to 112.617 mm. Over 1397760 rendered triangle samples, opposing normals fell from 2551 to 2315 but increased on four panel samples. Thin projections rose from 18180 to 18474 and reversed projections from 5198 to 5341, increasing on 12 and 10 panel samples respectively. Max rendered area error rose from 5.61 to 9.23 percent with 15 panel samples worse. See faces/vs179.json. Matched views still show a pointed pickup cuff and an abrupt running crease. Median offline fit cost was 357 to 397 ms per sample.

Do not adopt. The redistribution spreads excessive strain across more neighboring edges. Couple local rest lengths, area and normal thickness during contact recovery and measure new violations alongside the peak. Full action and transition coverage, general garment contact and sustained real time remain open.
