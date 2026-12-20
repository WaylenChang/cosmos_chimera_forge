# Tailor 51 world-space hem trajectory

[Open the preview](http://127.0.0.1:18400/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&pose=sleeve). Keep the fitting icon, scrubbing, free camera and original motion catalog. [50](tailor50.md) is rejected for reverse travel during arm descent. In the original live control the right corner rose from 873 mm at frame 36 to 912 mm at 54 while the wrist descended from 1262 to 1151 mm. Relative cuff distances alone missed that reversal.

## Scope

Use each style's T cut as the height reference. The shoulder attachment occupies columns 0 to 5. Constrain all 51 free hem points to descend with damped arm progress. Fade in the vertical offset near the attachment, increasing the drop from 16 mm through the middle to 38 mm at the corner. Distribute displacement through the adjoining panel and solve hem length in the horizontal plane to avoid reintroducing lift. The guiding curve is a fitting approximation, not a dynamic cloth simulation.

Trial a used the normal idle endpoint. Large sections of the hem disappeared inside the skirt. Trials b and c retain the wider upper arm endpoints of 50 in this study only. Trial b stretched a right panel line at idle. Use c for the preview. No release, standard idle or gait changes.

## Verification

Run the [47 workflow](tailor47.md#reproduction) with --version 51. Keep evidence under Art/_incoming/astraArt18/fitting/tailor51 and the player under tailor51-room. The ledger records wrist Y and each free hem height in metres. Check both directions over frames 18–78 and 108–168. Allow 0.001 mm per step for floating-point error and require at least 30 mm of tip travel. Keep the earlier length, area and inward direction checks. Local strain and self-contact need separate review.

    python -B tools/acg-character/tailor47.py --version 51 --check Art/_incoming/astraArt18/fitting/tailor51/bake
    python -B tools/acg-character/tailor47.py --version 51 --serve

Both styles passed. The original tips descended from 892.71 to 854.71 mm and the alternate tips from 856.71 to 818.71 mm. Maximum combined area drift was 0.0113% and measured row drift was under 0.018%. Nine screens per style detected no body or hand pairs. At idle the garment pair counts increased from 4 and 3 to 9 and 10 respectively. Inspect skirt and sling visually before transfer.

Verified served model, player, metadata and both grids. The 66 samples in tailor51-room/live51.json cover both styles and an original remount including fractional frames. Tips descended throughout the sampled lowering phase. The largest sampled upward step anywhere on the free hem was under 0.007 mm at the shoulder end during interpolation. Lip deviation from the forearm stayed below 0.003 degrees. Visual review pending.
