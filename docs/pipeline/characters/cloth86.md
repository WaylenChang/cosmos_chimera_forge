# Amemori cloth 86

[Open the dressed room](http://127.0.0.1:18886/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit). Local player derivative of [Swing 85](swing85.md). Same model and actor motion. No change to the selected Release.

## Motion model

- [Cloth 86](../../../tools/acg-character/cloth86.js) uses the world trajectories of ten support samples, five per side. [Swing 85](../../../tools/acg-character/swing85.js) supplies the damped integrator. The trajectory includes parent translation and rotation. Time is animation time. Travel limits, compliance and load distribution are estimates.
- The original sleeve grid integrates gravity and moving seams on ordinary actions. Authored idle, walk, run and sleeve-cycle panels preserve their gravity drape and receive transverse inertia from the elbow and forearm. Each strip turns about its upper hinge. Both surfaces and lining use the same material stations before closure, torso support, binding and motif updates. Gravity along the hanging axis is excluded from the additional bend.
- Each skirt layer follows a blend of pelvic and thigh movement. Its hem and piping use the same bind-space field. Convert the resulting world offset through each vertex skin inverse before sleeve pressure and leg support. The waistband is pinned.
- Limit the fitted residual to 0.24 m/s in chest coordinates and apply shoulder load along the fitted surface after contact projection. This can lag a fast support change. The shoulder pad and leather share a load. Follow both edges with trim and carry the vertical correction to sliders. Earlier pre-fit loading changed ray selection. Evaluate after sleeve updates. Removing the pack keeps garment history.
- No wind model, material calibration, standalone simulation of close-fitting layers, continuous collision guarantee or game-engine export.

## Reproduction

Run from the repository root with the existing dedicated Chrome session. Set ROOM_CDP_PORT to its port. Use a unique OUT folder per probe. Run the server command once in its own terminal when stopped.

~~~powershell
python -B tools/acg-character/resume_amemori.py
node tools/acg-character/test_cloth86.cjs
python -B tools/acg-character/rain82.py rain82cloth86 18886 --serve
~~~

Run the following command with both CATALOG and CONTACT unset for the dressed test. Set CATALOG to 1 for the mixer screen. For contact comparison use CONTACT 85 then 86 in separate runs with both rooms active. Run compare_cloth86.py with the two resulting folder names. The runner waits for the 159th entry, which signals that both gait sets loaded.

~~~powershell
$env:OUT = 'probe' + (Get-Date -Format yyyyMMddHHmmss)
node Art/_incoming/astraArt18/fitting/rain82cloth86/verify.cjs detail
~~~

## Evidence

Use only cat152842 for the catalog, test152811 for dressed playback, base152454 and fit152826 for contacts. Older probes ran before gait data was ready. The 5,935 mixer samples include the study cycle. They exercise solver state without full fitting. The dressed comparison toggles the additional load at the same clock within the new player. The contact comparison uses separate players.


Only when regenerating the report, run `python -B tools/acg-character/report_cloth86.py cat152842 test152811 base152454 fit152826` to overwrite the [pair changes](../../../Art/_incoming/astraArt18/fitting/rain82cloth86/fit152826/comparison.json). The screen tests triangle edge intersections at quarter and half phases of run, walk and mining. Counts include sewn joints and intentional overlap. This excludes coplanar cuts, containment, full skin, bare hands, lining-specific classification, generated binding children, other wardrobe variants and continuous clearance.

| Triangle pairs across six samples | Swing 85 | Cloth 86 | Worsened mesh/pose rows with existing hits |
|---|---:|---:|---:|
| Same mesh | 17866 | 17903 | 14 |
| Sleeve to kosode | 9401 | 9396 | 2 |
| Between silk panels | 3947 | 3947 | 5 |
| Between pleats | 52890 | 52952 | 39 |
| Pleat to shoulder strap | 1596 | 1563 | 1 |
| Shoulder strap to pad | 4200 | 4284 | 8 |
| Silk to strap | 598 | 556 | 0 |
| Silk to pad | 438 | 478 | 3 |
| Silk to pleat | 4062 | 4075 | 8 |

One new pair at walk 0.53333 s (Draped silk.002 against Strap pad.001, 20 triangle pairs). One silk/strap row cleared. Inspect the pad interface and pleats before adoption.
The 75-step dressed replay includes wrap and eight matched poses. Two pack cycles per clip left garment positions and bone matrices unchanged. Peak repeat drift was 0.00012 mm. The maximum absolute sleeve area change was 1.33% per panel, local triangle edge change 15.78% for reference edges over 2 mm, opening rail change 3.41 mm and hem chord change 5.74 mm. These compare the same pose with extra motion disabled. They do not measure absolute strain from the original pattern.

Both strap edges in upper chest coordinates, peak adjacent displacement in mm (step pair, flattened edge index): run 32.14 (9–10, 121), walk 6.32 (14–15, 123), idle 1.89 (25–26, 4), mining 18.33 (6–7, 42). The first 122 entries belong to the first strap, alternating its two edges. Endpoints outside the loaded range retain skin motion. The preceding local test152423 variant peaked at 70.50 and 94.25 mm in run and mining. It used direct panel displacement and no final strap velocity limit. Playback used approximately 14 samples per second. No production approval.
