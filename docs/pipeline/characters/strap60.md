# Pressure under straps · 60d

Start from [59f](strap59.md). Preserve its smooth band and unmodified rig. Compress a private copy of the supporting garment against the inner strap face. Taper at edges, invert the blended skin matrix per vertex and restore positions and normals before every frame. The uniform depth in 60a pushed Roen's shoulder gap beyond 6 mm. Keep 60b's deeper adjacent profile for Roen and 60c's interpolated profile for Yeh. All 48 combined samples matched their respective trials.

| Role and gait | Triangle pairs 59f → 60d | Mean gap mm | Max gap mm |
| --- | ---: | ---: | ---: |
| Roen walk | 12853 → 6279 | 1.78 → 2.07 | 3.3 → 3.5 |
| Roen run | 11157 → 5512 | 1.61 → 1.94 | 3.3 → 4.5 |
| Yeh walk | 7164 → 4992 | 1.84 → 2.21 | 3.4 → 3.6 |
| Yeh run | 6680 → 5152 | 1.79 → 2.10 | 3.0 → 3.3 |

Two styles, six scans per clip and style including repeated holds. Gaps are nearest unsigned distances at five sections per side. No sampled hood or lapel cuts. Counts include strap and pad intersections with supports. Depth, underlying skin, trim, full waist fit, arm sweeps and other LODs remain open. Rerun after later garment changes.

## Replay

Run `python -B tools/acg-character/check_strap60.py strap60d` for archived evidence. For a replay use a fresh sibling, unused port and existing dedicated Chrome debug port in `ROOM_CDP_PORT`.

```powershell
python -B tools/acg-character/stage_strap60.py strap60_replay 18660
python -B tools/acg-character/stage_astra22.py serve Art/_incoming/astraArt18/fitting/strap60_replay
# Second shell
$env:OUT='review'
node Art/_incoming/astraArt18/fitting/strap60_replay/audit.cjs detail roen yeh_chengxi
python -B tools/acg-character/check_strap60.py strap60_replay
```
