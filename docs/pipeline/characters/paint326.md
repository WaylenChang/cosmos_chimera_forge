# Amemori painted surfaces 326

[Open fitting copy](http://127.0.0.1:19134/) · [324F control](release324.md) · [Builder](../../../tools/acg-character/paint326.py)

The user flagged detached sleeve stripes and requested a full audit of similar flat marks. Study 326 uses the accepted 324F model and player as its source. Keep both versions paired. Cut 325 was rejected. The user selected [326 for local fitting](release326.md). No external publication.

Across both styles, 30 categories account for 422 removed mesh definitions and 276 removed mesh nodes. These counts measure different things. The GLB gained 38 embedded images and shrank from 141,146,004 to 108,595,300 bytes.

| Support | Painted details |
| --- | --- |
| Sleeve panels | Rank stripe, Shoulder facing, Paw print, Crest arch, Tail |
| Obi and front banner | Obi stripe, Banner trim, Thread, Footer, Embroidered crest |
| Ribbon binding and tassels | Brocade, Gold thread, Silk gleam |
| Wristband and watch screen | Bracelet silk, Watch thread, Time glyph, Time pad |
| Socks and tongue inserts | Sock quatrefoil, Cuff seam |
| Pack flap, indigo patch and lanterns | Seam, Sewn patch, Toe bean, Paw pad, Spot, Dapple |
| Hair locks and face | Fiber light, Ink separation, Ribbon of light, Cheek dash, Nose light |

Keep the raised piping, folded hems, sleeve edge, actual patch backing, boot panels, ribbing, straps, cords, hardware, independent locks and articulated facial features. The old sleeve print projection and shoulder trim correction are omitted. The bow now uses the remaining ribbon as its motion support. The torso crossover already carries surface artwork.

## Failure history

| Observation | Cause and correction |
| --- | --- |
| Raised stripes separated from the shoulder | In `Art/_incoming/astraArt18/amemori_sumiha/sculpt.py`, two Rank stripe surfaces and one Shoulder facing per panel were offset from Draped silk. The player fit them separately before solving the sleeve. Recover the original pattern coordinates on each 57 × 41 panel. The inner wall shares the chart in this study. |
| Paw elements used a separate per-frame projection | Bake the crest and tail with the stripes. Keep the surviving sleeve edge and its skin attributes. The player already retired the old cuff overlay. |
| First pass left a white break across the stripes | Both panels stopped short of the join. Extend the artwork to the common boundary and clamp sampling. Compare `check/side.png` with `verify2/side.png` at the seam. |
| First alternate outfit inherited red and navy | Repeated material names hid different factors. Select the palette by the actual material index. Default absent base color to white. Compare `check/alt.png` and `verify2/alt.png`. |
| Removing ornament nodes also affects playback | Replace the Brocade anchor with Ribbon binding and remove Silk gleam from required pouch lookups. Preserve the rig, remap both wardrobe entries and compact referenced buffers. |
| An ignored room alone cannot reproduce the review | Use the versioned [capture probe](../../../tools/acg-character/paint326_capture.js) with the pinned runner. Never copy a different study's GLB into the room. |

## Recovery

Run `python -B tools/acg-character/paint326.py` from the repository root. The default is read-only. The tested environment used Python 3.11, NumPy 2.4.6 and Pillow 12.3.0. Restore the ignored [324F inputs](release324.md#recovery) first if missing.

| Option | Effect |
| --- | --- |
| `--verify` or no flag | Check the source, paired files, audit and retained geometry, weights, morphs and clips. |
| `--rebuild` | Build in a temporary sibling and verify pinned output before editing. A mismatch requires investigation. |
| `--stage` | Restore a missing local study. Existing output is verified in place. |
| `--live` | Check the redirect, served player, models and clip inputs on 19134. |
| `--serve` | Start the verified room only if 19134 is free. Use a hidden background process. |
| `--capture` | Verify live files, reuse Chrome CDP 19383 and create a fresh review folder. Close only the probe tab. |

Evidence lives in `Art/_incoming/astraArt18/fitting/paint326/`. Keep `audit.json`, rejected `check/`, corrected `verify2/` and `review1798113529975335500/`. The last folder records the served hashes, default mount, five observations and nine views. The old local `check.cjs` and `capture.txt` are superseded.

## Open checks

The 766 retained meshes and 158 embedded clips passed data comparison. The viewer adds a sleeve study. Walking and mining without a held prop, alternate style, pack removal and default restoration were sampled asynchronously. These views do not establish fixed-step parity, sustained performance, full catalog coverage or visual approval.

Inspect reverse faces, folded sleeves and bow settling at matched ticks before adoption. Small accents are approximations. Some gold marks have low contrast. Light patches on straps and interruptions on the hanging slip remain visible in some poses. Track those separately from paint attachment.
