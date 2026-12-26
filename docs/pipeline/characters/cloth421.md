# Amemori 421 and 422 · Walking sleeves

[420 control](cloth420.md) · [414 visual reference](perf414.md) · [421 matched walk](../../../Art/_incoming/astraArt18/fitting/cloth421/walk.html) · [421 checks](../../../Art/_incoming/astraArt18/fitting/review421_1798222762214776000/status.html) · [422 checks](../../../Art/_incoming/astraArt18/fitting/review422_1798222952577285400/status.html)

Both local studies start from the verified 420 room. The same GLB, fixed clock, mounted outfit, contact passes, lining and original backpack are retained. No clip-specific physics, replay cache or change to the selected Release.

The 420 sleeve could project nearly horizontally when the hanging arm suppressed the free fold. The first trial restored downward travel but generated 11,357 wall flags. Rolling the projecting surface produced 4,426 and large changes on reversal. The third build lets the hanging load slide along the arm axis before bending both walls with the integrated tangent. The original cut sets the available arc length. Its player hash starts with a74fd21e. The other trials remain under cloth421/trials.

## Matched walk

The 35 samples include entry and 34 advances. All three runs matched on bones, clock, phase and clip. The 421 trace took 13 seconds approximately including mount. See [420](../../../Art/_incoming/astraArt18/fitting/cloth420/match1798222458517456800), [414](../../../Art/_incoming/astraArt18/fitting/perf414/match1798222469455249300) and [421](../../../Art/_incoming/astraArt18/fitting/cloth421/match1798222706813290800).

| Median | 420 | 421 | 414 |
|---|---:|---:|---:|
| Tip drop mm | 172.36 | 318.56 | 300.23 |
| Tip deformation mm/step | 0.724 | 0.769 | 1.697 |
| Tip bend degrees | 2.48 | 7.33 | 26.67 |
| Hem motion mm/step | 6.69 | 7.11 | 14.50 |
| Skirt bend degrees | 3.68 | 4.44 | 5.12 |

[Walk audit](../../../Art/_incoming/astraArt18/fitting/cloth421/control416_1798222719881870300/summary421.json) · [Contact and cut differences](../../../Art/_incoming/astraArt18/fitting/cloth421/control416_1798222719881870300/vs420-137.json) · [Wall changes](../../../Art/_incoming/astraArt18/fitting/cloth421/control416_1798222719881870300/wall-deltas421.json)

No sampled sleeve-arm or skirt-thigh hits on 34 walk poses. Maximum sleeve length error fell from 9.98 to 7.30 mm. Wall flags rose from 171 to 567 with increases on 55 wall/pose pairs, 30 previously clear. Largest increase was 64 on wall 0 at step 18. Knife_pleat009 gained 11 inversions at entry. Pennant gained 14.82 mm of width error at step 13. The 422 variant restores 420 waist integration including the accessory tethers, limits extra sliding to unloaded pleats and strengthens the free corner response. The [422 walk interval](../../../Art/_incoming/astraArt18/fitting/cloth422/live1798223118710271000/timing415.json) failed at 29.711 FPS with growing debt. The user also identified rotation around the arm, visible shoulder detachment and a stiff walk in 421. [423](cloth423.md) restarted from 420.

## Live 421

Each warmed interval advanced and drew 601 current poses at 1× without growing end debt. Start-up and interval jitter remain open. The walk warm-up had 1.63 seconds of debt before recovery.

| Clip | FPS and Hz | p95 ms | Worst ms |
|---|---:|---:|---:|
| Walk | 30.042 | 40.32 | 67.66 |
| Get-up | 30.039 | 39.57 | 51.02 |
| Axe dash | 30.009 | 40.06 | 49.00 |

The [65-pose trace](../../../Art/_incoming/astraArt18/fitting/cloth421/match1798222807877032000) took 15.34 seconds with 63 advances and two entries. Bones, clocks, calls and insets matched through wrap. The get-up tip still reaches out past the hand at step 8. Tip deformation medians fell from 3.35 to 2.22 mm on get-up and 1.07 to 0.89 mm on dash. Keep visual parity open.

## Reproduction

In tools/acg-character set the PowerShell environment variable AMEMORI_STUDY to 421 or 422. Run python -B stage421.py for live verification and node test421.cjs for the kernel. Use --serve only if the corresponding port 19233 or 19234 is free. For a new sibling use --rebuild then --stage with a verified 420 room. Run python -B perf421.py --watch only after checking the shared CDP session and existing jobs. The watchdog writes status.html, receipts.txt and worker.log and raises an alarm on failure or stalled progress. 421 finished with 33 climb arm records and 78 petting thigh records. The [422 worker](../../../Art/_incoming/astraArt18/fitting/review422_1798222952577285400/worker.log) exited on its failed live gate after recording the controls. No full catalog, swept clearance, Unity or adoption claim.
