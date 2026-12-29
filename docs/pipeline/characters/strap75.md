# Strap 75

[Local room](http://127.0.0.1:18675/) using the verified [74 player](strap74.md) and the same 63c models. The Release and rain73 remain separate. The player excludes swinging sleeves from lower support rays, follows posed torso surfaces, relaxes neighboring material stations and limits elastic lag. It resets garment pressure on each solve, treats underarm folds as side contact and seats each edge after compression.

## Matched screen

Both styles at four phases of idle, walk and run after pack removal and remount. The local strap position arrays matched exactly on all 18 remounts. Model and player hashes matched the live server. Counts measure triangle pairs with the tested clothing and covers. Distances are unsigned nearest edge samples in mm. A near-zero distance can also indicate penetration.

| Role | Pairs 74 → 75 | Edge mean | Edge p95 |
| --- | ---: | ---: | ---: |
| Roen | 8048 → 390 | 4.63 → 5.54 | 8.9 → 10.8 |
| Yeh | 5278 → 282 | 4.58 → 5.35 | 10.5 → 11.7 |
| Amemori | 1842 → 0 | 6.23 → 6.81 | 19.7 → 19.1 |

195 mesh/phase keys cleared, no new or worsened keys in the sparse comparison. The edge means increased. Retain these gaps as open findings.

## Continuous playback

[Amemori 76](strap76.md) supersedes this outfit for current pack work. The historical `strap75/gait/motion.json` uses 30 Hz including the last frame. Entries below count frames with contact in original / alternate style. Each run has 23 frames and each walk has 33.

| Role | Run | Walk | Next replay |
| --- | --- | --- | --- |
| Roen | 10 / 21 | 9 / 9 | Lower jacket on run and rear sleeve edge on walk |
| Yeh | 14 / 11 | 2 / 3 | Blouse on run and puffed sleeve on walk |
| Amemori on 63c | 0 / 0 | 0 / 0 | Peak run step reached 42.75 mm even without sampled intersections |

Trial C cleared idle but missed between-phase sleeve cuts. Trial D pulled the webbing through long jacket faces. Trial E let a passing sleeve replace torso support. Trial F limited chest-relative travel enough to lag the torso. The final solve follows the torso immediately and caps residual lag. Check the compressed surface again. Reject conclusions based on crossings alone.

From the repository root use `python -B tools/acg-character/check_strap75.py --screen review --motion gait` to regenerate the two reports. Add `--live` only for the matching room. The original stage script overwrites working files. Preserve the donor player and failed captures.
