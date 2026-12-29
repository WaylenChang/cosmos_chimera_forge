# Amemori 425 · Shared free sleeve

[Run](http://127.0.0.1:19237/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=run) · [Walk](http://127.0.0.1:19237/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk) · [Matched views](../../../Art/_incoming/astraArt18/fitting/cloth425/compare425.html) · [424](cloth424.md) · [Five-action audit](../../../Art/_incoming/astraArt18/fitting/review425_1798250108975278600/status.html)

Local trial on 19237, player b2f868e15ba80a5ad341c9ab5b452e1e1229f71d3a7a2fee26ef71108ec97715. The model is 5867ebc7 from 424. The player retains 424's 40b shoulder motion, arm swing, body corrections, original equipment, camera, 30 Hz clock, solver history, collision passes, skirt code and draw detail. Release 326 remains selected.

## Response

The [425 kernel](../../../tools/acg-character/drape425.h) removes the flexion-weighted crown target and the subsequent rotation of the hanging section around the elbow. The actual hinge still describes the supporting arm. A signed torque from the integrated sheet turns the crown. Both faces follow the same free midline with a gradual vertical bias over material distance. The inertial corner and independent wall curvature remain active. The material solver has no action input. The previous 424 functions are unused. The build reuses 424's attachment, arm bounds and skirt through the original header.

Contact at individual vertices left some long edges crossing the arm during deep flexion. In the final relaxation the new check projects the midpoint of edges at least 25 mm long against the two arm capsules. The correction acts across the edge. Width relaxation and the original attachment and arm passes follow. This does not guarantee continuous collision clearance.

## Matched gait

[Measurements](../../../Art/_incoming/astraArt18/fitting/cloth425/match1798250111223672100/gait425.json) cover 35 observations per motion, including the wrap at walk 33 and run 23. The fixed-clock pass took 17.75 s with two entries and 68 advances. The upper and lower landmarks are the outermost material column on the mounted panels. Relative width is the difference in absolute world X separation at the lower and upper landmarks, evaluated per pose before taking the median. Negative values indicate inward drape.

| Median | Walk 424 | Walk 425 | Run 424 | Run 425 |
|---|---:|---:|---:|---:|
| Tip separation in 3D, mm | 261.1 | 310.2 | 627.3 | 497.6 |
| Relative width, mm | −224.0 | −207.7 | +190.0 | +4.3 |
| Downward drop, mm | 311.1 | 339.6 | 328.7 | 363.7 |
| Tip deformation after removing rigid motion, mm/step | 1.54 | 1.70 | 6.65 | 6.25 |

The run silhouette no longer projects both tips far outside the upper edge at step 5. The walk still folds inward behind the arms. A narrow crease remains at the start of the run. The camera orbits between observations. Use the same step across versions. Inter-gait transitions and long interactive sessions require separate checks.

## Validation against 424

[First run](../../../Art/_incoming/astraArt18/fitting/review425_1798250108975278600/progress.json) · [Comparison including local turns](../../../Art/_incoming/astraArt18/fitting/review425_1798250108975278600/comparison425.json) · [Separate timing intervals](../../../Art/_incoming/astraArt18/fitting/review425_1798250108975278600/retest425.json) · [Run contact changes](../../../Art/_incoming/astraArt18/fitting/cloth425/control416_1798250129899590900/vs424-120.json)

The geometry audit took 52.2 + 32.9 + 54.5 = 139.6 s. It measured all 149 scheduled poses to the exact end, separately from fixed-clock wrap. Matched replay took 17.75 + 21.94 s for 165 advances and five entries. The original outfit, panel names, bone hashes, clock, action, phase and draw counts matched in all 170 observations. All 14 remount draws matched the control counts with finite geometry. The shoulder sample gaps stayed below 0.00008 mm. A hit counts a contact test entry. A wall flag measures relative surface direction. Neither is a count of visible defects.

| Clip | Poses | Arm hits 424 → 425 | Thigh hits 424 → 425 | Longitudinal error mm | Transverse excess mm | Wall flags |
|---|---:|---:|---:|---:|---:|---:|
| Run | 24 | 202 → 175 | 0 → 0 | 133.2 → 160.2 | 294.2 → 364.6 | 27,664 → 18,253 |
| Walk | 34 | 0 → 0 | 0 → 0 | 55.4 → 72.1 | 48.2 → 48.0 | 17,307 → 13,685 |
| Climb | 32 | 61 → 0 | 40 → 40 | 50.0 → 123.1 | 122.7 → 123.7 | 18,764 → 26,146 |
| Get up | 31 | 0 → 0 | 56 → 56 | 67.8 → 240.7 | 73.1 → 144.8 | 14,224 → 26,310 |
| Axe dash | 28 | 0 → 0 | 60 → 60 | 108.4 → 60.1 | 102.5 → 112.0 | 28,192 → 16,068 |

There are 11 new run step/wall/limb combinations at steps 0–3, 18 and 20, including the left forearm on wall 3 at steps 1 and 2. The greatest transverse excess occurs at run 1 on wall 0. Peak area gain thereabouts reached 36.8% across the run versus 5.2% for 424. No other action gained contact combinations. Wall flag increases occurred on 30, 62, 99, 112 and 10 pose/wall pairs in table order. Retain these regressions for follow-up.

The outermost lip stayed downward in all five traces. Checking rows 38 to 40 at every fourth column on both walls reveals local rises over 0.1 mm. Walk stayed at zero, run fell from 152 to 22 samples (peak 4.61 mm at step 13), climb from 148 to 110 (peak 9.44 mm), and axe dash from 77 to zero. Get-up gained one rise at step 2 on wall 2, column 32 (3.00 mm). These observations are independent of the outer lip metric.

## 1× performance

Each interval uses a warmed, unmodified player at 1160 × 820, DPR 1, for at least 20 seconds. Each counted frame advances one 30 Hz physics step and joins both sleeve workers and the waist worker without errors. Steps, paints, and worker completions are individually checked. Retain initial failures.

| Clip | First FPS = Hz | Repeat | Paired | Latest p95 / worst ms | Latest debt in → out ms |
|---|---:|---:|---:|---:|---:|
| Walk | 30.021 | — | — | 40.33 / 61.33 | 20.5 → 4.4 |
| Run | 30.011 | — | — | 39.69 / 48.61 | 20.5 → 4.0 |
| Climb | 28.521 | 30.038 | — | 39.83 / 122.06 | 23.2 → 0.2 |
| Get up | 24.530 | 30.022 | — | 39.35 / 48.31 | 22.5 → 0.5 |
| Axe dash | 28.740 | 27.842 | 30.024 | 43.24 / 90.07 | 26.5 → 5.6 |

Only walk and run passed on the first attempt. Climb had a 905 ms interval. Get-up and dash accumulated 3.64 and 0.84 s of additional debt. The dash repeat started with 7.10 s of debt after the warm-up limit and ended with 8.55 s. Its main-thread skirt stage averaged 9.81 ms. In the [paired test](../../../Art/_incoming/astraArt18/fitting/review425_1798250108975278600/paired425.json) the 424 control ran first at 29.898 FPS and 425 followed at 30.024 with the skirt stage back to 3.08 ms. The cause of the variance is unresolved. Each action has one successful 601-step interval. Sustained performance across repeated runs is unproven. No full catalog, Unity, export, or adoption.

## Reproduction

Run from tools/acg-character. Use python -B stage425.py to verify or pass --serve to restart on a free 19237. For a fresh sibling run --rebuild with the verified 424 server, then --stage. Run node test425.cjs for layout, seam, response and reset invariants. Run python -B perf425.py --watch only with the existing 19383 session free. The first receipt is the gait folder for python -B compare425.py match1798250111223672100. Retest with time415.measure(stage425.ROOM, action, 20000, 96, insets=True) and keep each result separately.

The trials folder retains rejected kernels, including the 17570505 and 3d91bb11 lining derivative failures. The contact diagnostics are partial samples. Use the five-action audit for the final b2f868e1 player. The two original controls and the selected Release remain intact.
