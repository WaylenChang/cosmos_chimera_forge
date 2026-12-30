# P2 accessories, hands and footwear review

Use [archive recovery](cast-1230.md#archive-viewer-and-p2-controls) for retired paths. Verify this viewer with `python -B .local/cast-1230/cloud_room.py check 3`. Open the [verified P2 comparison](http://127.0.0.1:19868/p2/).

[Amemori](http://127.0.0.1:19865/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&p2=after) · [Roen](http://127.0.0.1:19865/character-skill-demo.html?character=chr_protagonist_roen&version=local:chr_protagonist_roen:astra_fit&p2=after) · [Yeh](http://127.0.0.1:19865/character-skill-demo.html?character=chr_protagonist_yeh_chengxi&version=local:chr_protagonist_yeh_chengxi:astra_fit&p2=after) · [P1 control](portrait-p1-1229.md)

Local review pending art approval. The top selector remounts either the independent P2 candidate or a frozen copy of the 19864 P1 GLB on the same viewer. Keep 19864 for the old origin and settings. Portrait 01, releases 828C and 63c, manual selections, animation lab and adoption pointers are unchanged. The P2 selector is local to 19865.

## Evidence

- [Review](../../../.local/p2-detail-1229/report/index.html) · [detail pairs](http://127.0.0.1:19868/p2/details.png) · offline copy (`.local/p2-detail-1229/P2-review.zip`) · [verified choices](../../../.local/p2-detail-1229/choices.json).
- [Registration](../../../.local/p2-detail-1229/report/measurements.csv) · [height bands](../../../.local/p2-detail-1229/report/bands.csv) · [face sections](../../../.local/p2-detail-1229/report/jaw.csv) · [foot heights](../../../.local/p2-detail-1229/report/feet.csv).
- The [sheet review](../../../.agents/skills/blender-anime-character/references/sheet-review.md) uses the same approved art, orthographic cameras and transforms as [P1](portrait-p1-1229.md). Compare the visible dressed outline in front, oblique, profile and back views. Keep the oblique yaw estimates of 54°, 39° and 47°. Do not refit to a new boot edge or the changed hat.
- The 19864 control is frozen independently. Of 24 full-body renders, Amemori’s rear black and white passes each differed by one pixel on repeat. All twelve registered masks matched P1 exactly. The new comparison uses `pre2` and `shot3` for Roen and Yeh. Amemori uses `shot4` because the earlier mount receipt omitted the pack. The replay restored the explicit field with 129 visible pack meshes and [11 unchanged images](../../../.local/p2-detail-1229/report/repeat.json). Exclude `pre` from sole inspection because its camera clipped the model. The corrected camera has a larger far plane. Rear wrist close-ups use matching `wrists-p1` and `wrists-p2` poses.
- The [extra player corrections](../../../.local/p2-detail-1229/adjust.py) pivot the drops at the studs and reduce shader strokes on Yeh’s white cotton crown and sleeves. The P1 path bypasses these changes. A standalone GLB does not capture every aspect of the room shader or fitting system.

## Role checks

| Character | Revision and intent | Checks and caveats |
| --- | --- | --- |
| [Amemori v6](../../../.local/p2-detail-1229/amemori_sumiha/review-final.json) | Bow tails and clip, earrings, glove seams, watch, sock cuffs, flowers, shoe buckles, side walls | Preserve the tread and footbed. An earlier recut lost support when tilted. [Earring samples](../../../.local/p2-detail-1229/amemori_sumiha/ear-motion-v6.json) and [travel variant](../../../.local/p2-detail-1229/amemori_sumiha/ear-motion-alt-v6.json) check selected skinned contacts at keys. Hardware joins are intentional. |
| Roen v4 (`.local/p2-detail-1229/roen/review-final.json`) | Cheek transition, lip contact (`.local/p2-detail-1229/roen/lip-offset-v4.json`), knee, sock rim, toe guard and arch | The original width was close. Preserve the five frontal sections. Lifting the toe guard removed a support point. The wedge restores it. Inspect the dense support screen (`.local/p2-detail-1229/roen/support-dense-v4.json`) independently of room samples, especially the inherited run penetration between keys. |
| Yeh v4 (`.local/p2-detail-1229/yeh_chengxi/review-final.json`) | Cap crown and pin, cuffs, bands, gloves, tongue, laces, heel and tread shading | The second wrist fitting exposed skin through the orange band from the rear. Check the final bands and guards (`.local/p2-detail-1229/yeh_chengxi/body_motion_v4.json`) separately with and without the existing palm mask. Hidden guard intersections remain on the fully unmasked body. |

## Verification and recovery

The [room helper](../../../.local/p2-detail-1229/room.py) preserves the scene, nodes, skins and 158 animation clips and compares 30,186 protected accessors per role. A remount can show an additional study clip. The [playback records](../../../.local/p2-detail-1229/report/playback.json) compare the uncovered body and two outfits, pack removal and return, idle entry, complete walk and run, crouch movement through tick 12 and jump through tick 9. A newly lost support sample requires P1 at or below 5 mm and both P2 feet above it at the same instant. A zero count does not establish full contact, grip or playback acceptance. Check interruptions, all other clips, live expressions and Unity separately.

The first Amemori travel idle capture mounted the original pack. Preserve it as evidence. Use the verified alternate idle from `idleRecheck` with the matched movement captures in `play2`. The [reconciliation](../../../.local/p2-detail-1229/reconcile.py) and [export log](../../../.local/p2-detail-1229/report/evidence.log) cover 720 paired samples across 45 cases. None lost support at 5 mm. Roen’s largest single-foot change was 0.178 mm. Four-view silhouette changes were −0.0142, +0.0136 and −0.0134 percentage points in role order.

Keep the original controls, release pointers, candidates and rejected evidence intact. Use a fresh output directory for new trials. The [local status](../../../.local/p2-detail-1229/status.html) and [verification log](../../../.local/p2-detail-1229/verify.log) belong to this comparison.
