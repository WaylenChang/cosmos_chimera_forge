# Amemori 179 | Local sleeve strain

Study only. Preserve 155, the selected release and saved data. The fitting room requests amemori_sumiha-astra_fit.glb. Its SHA-256 is 0d23a4d257b1a701bd5e5a8223532691172840f27d1b303979e42b1cf990f2f1, identical to the 155 fitting asset. The bare amemori_sumiha.glb URL resolves to a different asset. Check faces/served.json before comparison.

Build with cloth179.py from the pinned [178](cloth178.md) room. Serve with --serve on 18980. Run test_transfer179.cjs, test_shape178.cjs, test_clock174.cjs and test_corner164.cjs against the staged room. Repeat the 178 capture sequence with version 179, followed by review179.py. Open review.html from disk. The shared fabric integrator advances the lower panels and sleeves with separate constraints. The body shoulder exception for mining remains outside the material solve.

transfer179.c redistributes spacing while preserving the sum of two successive distances along each yarn. Each candidate remains on the spheroid defined by the adjacent points. Reject changes that collapse or sharply rotate an incident triangle or violate arm clearance. angle179.js limits lining rotation using neighboring triangles. Neither step reads a motion name. The synthetic transfer test preserved 1368 column lengths within 5e-16 m.

## Comparison with 178

Three continuous clips cover 78 poses and 312 panel samples. No sampled arm contacts. Peak longitudinal error was 0.120 mm and peak paired distance error was 0.000174 mm. The latter does not establish physical thickness. Of 1397760 rendered triangle samples, thin projections fell from 18604 to 18180, including 5198 reversed projections, formerly 5319. Opposing lining faces fell from 2830 to 2551. Thin, reversed and opposing counts increased on 91, 65 and 28 panel samples respectively. Peak panel area deviation fell from 5.623 to 5.610 percent with 130 panel samples worse. See faces/vs178.json. Lower measurements changed on 57 steps within 0.01 mm length and 0.001 mm gap. The ten separate captures matched the continuous wall statistics.

Across those captures all 40 panel samples improved in mean absolute local area error, averaging 43.97 percent from 45.86. The 95th percentile principal stretch increased on 19 samples and the peak on two. Running step 21 panel 0 still stretches the vertical edge at row 10 column 20 from 4.415 to 54.087 mm and the transverse edge at row 2 column 41 from 4.604 to 46.138 mm. Both remain unchanged from 178. Peak principal stretch remains 20.58. The pickup cuff still forms a point. Trace the strain before and after support and arm projection before further tuning.

Peak transverse error is 109.375 mm. Median offline fit costs 360 to 393 ms per sample. Remaining work includes local stretch and bending, thickness, general contact, all motions and transitions, visual acceptance and live 30 Hz parity. No release change.
