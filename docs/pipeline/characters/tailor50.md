# Tailor 50 gravity-guided sleeve study

[Open the fitting cycle](http://127.0.0.1:18398/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&pose=sleeve). The T-pose icon runs the 6.2 second cycle. Scrub or pause and drag to orbit. Compare [49](tailor49.md). Keep normal idle, locomotion, selected Release and other characters unchanged.

## Intent and limits

The user's three front silhouettes show the low corner hanging beneath the wrist during descent, then pointing down near the fingertips. Looking along the forearm, collect the underside toward the torso in one broad fold. Natural fall takes priority over tracing the sketch.

Preserve the [47 cut and playback format](tailor47.md). Blend the free panel into a gravity-aligned guide below the wrist, separating the faces with one broad arc. Relax the support envelope past the wrist. Keep the lip tangent relative to the forearm. For this study only, open the left and right upper arms by 0.235 and 0.215 radians respectively at the idle endpoint, interpolated from the unchanged T-pose. This changes the absolute hand and cuff positions. The source idle leaves insufficient space beside the skirt in trial a. Trial b forced the silk through the hand. Trials c and d explored clearance and smoothing. Trial e supplies the bake.

This is a pose-driven approximation. Total area and selected path lengths cannot guarantee constant local strain. Inspect the inner upper sleeve, narrow edge-on tip, skirt pleats and waist sling separately. The reference for tip depth is the forearm point defined in 49. A positive drop is below that point. 

## Replay

Keep trials and ledgers under Art/_incoming/astraArt18/fitting/tailor50. Rebuild the solver with the [47 workflow](tailor47.md#reproduction) and --version 50. The interactive player uses tailor50-room and reads tailor50/bake. Run from the repository root.

    python -B tools/acg-character/tailor47.py --version 50 --check Art/_incoming/astraArt18/fitting/tailor50/bake
    python -B tools/acg-character/tailor47.py --version 50 --serve

## Results

Both styles passed the 186-frame checks. Maximum deviations across both styles were 0.0021% combined panel area, 0.0168% row 30 length, 0.00006% hem and 0.00012% rim. Local segments still stretch and compress. Both tips dropped about 191 mm at frame 93, 20 mm inward and 3 mm forward. Inward displacement exceeded absolute rear displacement on frames 33 through 153. The nine sampled poses per style had no detected body or hand pairs. Idle showed four original and three alternate outfit pairs involving the waist sling and, on original, a skirt pleat.

The room ledger tailor50-room/live50.json covers 30 samples across original, alternate and remounted original. Maximum lip tangent deviation from the forearm was under 0.003 degrees. Verified served player, model, metadata and both grids. Pending visual review.
