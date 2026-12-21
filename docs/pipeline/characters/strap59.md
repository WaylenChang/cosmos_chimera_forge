# Smooth strap support · 59f

Local shoulder study on [Tailor 39](tailor39.md). Keep the rig and motion. Sample posed clothing in chest space excluding hood and lapel. Relax the support along and across the band against wrinkle crests. Keep support near Roen's rear stitches. Fit covers above the loaded band. Restore the unloaded profile before each solve. Follow with [60d](strap60.md).

- The first close fit cut Roen's hood. Thinning the band reduced cover hits but increased jacket cuts. Denser sections in 59d increased mean gaps to 2.23 mm for Roen and 2.69 mm for Yeh. Keep rejected trials and the 59c escaped-newline failure. Run `node --check` on generated files before launch.
- A synthetic 4 mm sinusoid at four angular samples per period fell from 3.15 to 0.265 mm peak-to-peak before rear blending. This measures the filter only.
- From 39 to 59f mean unsigned nearest shoulder gaps fell from 1.80 to 1.70 mm for Roen and 2.17 to 1.82 mm for Yeh. No sampled cover cuts. Roen walking still gained 105 supporting garment triangle pairs despite lower overall totals.

Evidence in `Art/_incoming/astraArt18/fitting` uses `strap59/base/control` and `strap59f/test1`. Rebuild using `stage_strap59.py` with a fresh strap-prefixed sibling and free port. Serve via `stage_astra22.py serve`. Use the [60d audit procedure](strap60.md) with a fresh output directory.
