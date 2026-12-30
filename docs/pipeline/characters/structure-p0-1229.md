# Protagonist structure review

Use [archive recovery](cast-1230.md#archive-viewer-and-p2-controls) for retired paths. Verify this viewer with `python -B .local/cast-1230/cloud_room.py check 1`. Open the [verified P0 comparison](http://127.0.0.1:19868/p0/).

[Amemori](http://127.0.0.1:19863/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&p0=after) · [Roen](http://127.0.0.1:19863/character-skill-demo.html?character=chr_protagonist_roen&version=local:chr_protagonist_roen:astra_fit&p0=after) · [Yeh](http://127.0.0.1:19863/character-skill-demo.html?character=chr_protagonist_yeh_chengxi&version=local:chr_protagonist_yeh_chengxi:astra_fit&p0=after)

Review only. The top selector remounts the same character on the original player with the pre-repair GLB or the P0 revision. Keep [portrait 01](portrait-1229.md), local Releases 828C and 63c, manual selections, saved actions, and adoption pointers unchanged. The new origin uses the same shared combo handler. Keep the old browser origin available for its own preferences.

## Inputs and evidence

- [Version record](../../../Art/_incoming/astraArt18/fitting/p0-structure-1229/motion.json) and [room helper](../../../.local/p0-structure-1229/room.py). The unchanged control was independently rebuilt and verified against 19862. Local assets and utilities are required.
- [Review](../../../.local/p0-structure-1229/report/index.html) · [paired silhouette data](../../../.local/p0-structure-1229/report/measurements.csv) · [image and material evidence](http://127.0.0.1:19868/p0/summary.png) · [playback receipts](../../../.local/p0-structure-1229/report/playback.json).
- The fixed transforms come from the [original audit](../../../.local/sheet-audit-1229/projection/metrics.json). All 24 black and white baseline passes matched. Silhouette overlap cannot validate visible artwork or mesh contact. Original and travel outfits, bare body, pack removal and return, idle entry and run through tick 6 were sampled. Sustained contact and performance, facial controls, visual acceptance and Unity remain open.

## Local changes

- Amemori uses [v8](../../../.local/p0-structure-1229/amemori_sumiha/build-v8.py). Earlier folded-in sleeve attempts crossed the masked arm. Keep the outer sleeve return, selective restoration of the existing upper-arm triangles, chest attachment, pack recut, high roll support and aligned pad and leather stations together. A small sleeve aperture and pack gap remain. Check both [static pairs](../../../.local/p0-structure-1229/report/amemori_sumiha/intersection.json) and [mounted layers](../../../.local/p0-structure-1229/report/amemori_sumiha/mounted.json). The early file named candidate.glb in this role's workspace is superseded.
- Roen uses Jersey artwork (`.local/p0-structure-1229/roen/bake.py`) for both palettes. Five redundant ornament nodes retired. Preserve the UV split at the hidden neck closure. The motif remains about 1.32 percentage points higher than the drawing.
- Yeh uses a hollow collar (`.local/p0-structure-1229/yeh_chengxi/collar.py`). The original player also hid this item. Restore it only on the repaired model and preserve the sailor lapel treatment. Some side and back views are naturally covered.

## Recovery

The first switch probe incorrectly required exactly 158 mounted clips. The player can add one sleeve study on remount. Verify the original 158 GLB actions independently of that extra runtime clip.
