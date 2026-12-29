# Amemori secondary motion 85

[Open the dressed study](http://127.0.0.1:18885/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit). This is a player derivative of [Body 84](body84.md). The GLB and selected Release stay unchanged.

## Reproduction

Run from the repository root. Reuse the dedicated Chrome session for the two probes. Set ROOM_CDP_PORT to its active port. Choose a fresh OUT folder per run.

~~~powershell
python -B tools/acg-character/verify_body84.py
node tools/acg-character/test_swing85.cjs
python -B tools/acg-character/resume_amemori.py
# Start once if the port is free, in a separate terminal.
python -B tools/acg-character/rain82.py rain82swing85 18885 --serve
# With the room running
$env:OUT = 'catalog' + (Get-Date -Format yyyyMMddHHmmss)
$env:CATALOG = '1'
node Art/_incoming/astraArt18/fitting/rain82swing85/verify.cjs detail
$env:OUT = 'worn' + (Get-Date -Format yyyyMMddHHmmss)
$env:CATALOG = '0'
node Art/_incoming/astraArt18/fitting/rain82swing85/verify.cjs detail
~~~

## Model and scope

[swing85.js](../../../tools/acg-character/swing85.js) tracks a rest mass point below each support in scene metres. Differencing its world trajectory includes character translation, parent rotation and local motion once. A damped spring integrates transverse gravity minus support acceleration in substeps up to 1/240 s. Travel limits, mass locations and stiffness are estimates. The player can only respond to movement present in the world transforms. In-place gait has no extra forward acceleration.

- Track two earrings, two bow tails, four tassels, two lanterns, handheld console, banner, prayer slip, pennant and two slings. Keep rigid details on a common swing. Long tails get a second moving support. Four head samples drive the free hair and highlights through the existing scalp mask. Keep crown, pins and secured belts anchored. Sleeves and loaded shoulder straps retain their own solvers.
- Restore display geometry before sampling. Keep the mounted shoulder replacements as expected geometry so that the sleeve fit does not invalidate history each frame. Reset on clip changes, outfit changes, reverse seeks outside wrap, steps above 160 ms or jumps above 45 cm. A short forward seek can resemble playback.
- The catalog probe samples the mixer and solver without final cloth, IK or rendering. The worn probe uses the full frame hook and compares position attributes in mesh space. It tests repeated timestamps, reverse seeks, wrap and outfit reset. Neither establishes swept contact, physical calibration, material strain, seamless interrupted transitions, alternate wardrobe coverage or engine adoption.

## Local evidence

The final matching receipts are in rain82swing85/test150647 (158 clips, 5,748 mixer samples, 29 dynamic nodes) and test150624 (128 dressed steps with loop wrap across idle, walk, run and mining). At each midpoint, disabling secondary motion changed the maximum absolute position component by 11.73, 40.98, 38.27 and 71.01 mm for accessories and panels, and 1.62, 1.32, 7.00 and 6.31 mm for hair. These are local mesh differences, not penetration depths. Both repeated timestamp and reverse seek checks returned zero difference. Four run views are embedded in result.json. No continuous collision clearance claim.

An earlier run fed fitted skirt coordinates back into the support, causing up to 7.86 mm of paused drift. Keep the bind ring immutable while sampling its live bone weights.
