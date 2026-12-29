# Amemori body motion 83 and 84

Use the [dressed room](http://127.0.0.1:18843/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit) for this revision. [MEMORY.md](../../../MEMORY.md) tracks separate feature studies and the selected Release. Body 84 is a local player correction in `rain82body83`. It uses the unchanged [82cpack](rain82.md) GLB. No Blender, GLB, Unity or Release adoption.

## Replay

Run from the repository root with Python 3.11+.

1. Run `python -B tools/acg-character/verify_body84.py` for the archive and `python -B tools/acg-character/test_body84.py` for negative controls. The verifier checks the reconstructed player, model, catalog, sample grid, overlapping phases, mounted outfit, wrists, contact rows and image markers. It never rewrites the study.
2. Use `--live` on the verifier to compare served bytes. If port 18843 is free and the room is stopped, run `python -B tools/acg-character/rain82.py rain82body83 18843 --serve`. The server reads the staged port and sleeve resources from `hang61fit63c`. Never run this command without `--serve` on the reviewed folder. The generator selects its base by name suffix.
3. See [mounted views and results](../../../Art/_incoming/astraArt18/fitting/rain82body83/motion84.html). Recover missing local inputs under `Art/_incoming/astraArt18/fitting` from the matching archive. Keep `rain82cpack` with its review receipts, `rain82body83` with its stage, models and evidence, and the shared gait resources together. Preserve rejected trials. Use a fresh sibling for edits. [body83.py](../../../tools/acg-character/body83.py) verifies by default. Its `--build` overwrites the staged player.

For a new spot check, reuse the existing dedicated Chrome session. Set `ROOM_CDP_PORT` to its verified port. Use Node 24. Keep the output name unique. The example checks recall and bead throw at phase 15/36.

```powershell
$env:OUT = 'body84_' + (Get-Date -Format yyyyMMddHHmmss)
$env:LIVE = '1'
$env:IDS = '[114,132]'
$env:PHASES = '[0.4166666666666667]'
node tools/acg-character/check_body84.cjs detail
python -B tools/acg-character/verify_body84.py --compare $env:OUT
```

Use a scoped shell or restore the environment after the run. Omit `LIVE` for the fast body path, `IDS` for all clips and `PHASES` for `N` uniform samples (default 12). Compare only archived phases against the same version. Use `--live` for a byte check, `LIVE=1` for player evaluation. Capture the original mount before any wardrobe action. The recorded full-player checks use props off.

## Evidence and limits

- [verify_body84.py](../../../tools/acg-character/verify_body84.py) owns the replay plan. Merge 16 clips at 36 phases in `review84` with 142 at 12 in `other84`. Replace 20 of the latter with `dense84` only after matching every third phase. Join by clip ID, duration and phase. Never add the duplicate rows.
- 158 clips, 2,760 distinct poses, 457 poses with local shoulder or hip overlap, zero detected non-joint crossings. [check_body84.js](../../../tools/acg-character/check_body84.js) restores all 295,244 skin triangles including hidden faces, refits a bounding hierarchy and checks edges in both directions. The fast path replays body corrections without cloth. The 16 `worn84` poses match contact rows and both wrist positions within 1e-9 model units. These checks do not validate every vertex.
- The first vertex's strongest bone labels a face. Rest coordinates bound shoulder and hip exceptions. Inspect ambiguous boundaries visually. Same-region faces, adjacent limb segments, head versus torso, shared vertices, coplanar contact and full containment are outside this screen. Distance in a hit row is rest-space separation in mm. Never interpret it as penetration depth.
- Samples exclude the end point. Swept clearance, transitions, interruptions, other LODs and styles, clothing, props, grip accuracy and continuous naturalness remain open. Review these separately before adoption. [Body policy](../../../.agents/skills/blender-anime-character/references/human-deformation.md#body-overlap) governs acceptance.

## Repairs and failed approaches

| Observation | Decision |
|---|---|
| A sharp elbow replaced a crossing. Wider knee bands and shoulder corrections accumulated after seeks. | [body83.js](../../../tools/acg-character/body83.js) shapes the bend in a halfway frame and inverts the skin blend. Read rest positions outside the freshly evaluated knee band. Reset shoulder vertices before reuse. Check silhouette and repeated seeks. |
| Finger weight diffusion improved fists but worsened hip folds. Overhead mining regressed at three phases. | Diffuse along hand topology only. Roll the posterior fold around the hip. Bypass axillary easing for `chr_mine_pick`. Compare each phase even when totals improve. |
| Six samples missed the pickup fold at 7/18. The early body screen counted all joint creases. | Densify around reversals. Allow local folds while preserving range. Keep distal arm against chest, hand against thigh and opposing hands in scope. Earlier triangle totals in `body-review.html` use different rules. |
| Face avoidance left fingertips inside the sternum on recall. Swimming and two-handed attacks crossed hands. Deployment and throws crossed legs. | Apply face and recall clearance before [reach84.js](../../../tools/acg-character/reach84.js). Use moving torso and leg volumes, both hands and projected fingertips. Limit shoulder rotation, preserve wrist orientation and restore before the next mixer update. Recheck real triangles and held-object contact independently. |
| Collar isolation hid hair, ears and bag at draw time. Forcing Studio layers covered the approved collar. A capture that selected the dressed layer masked a bare startup. | Use the packed player, disable isolation initially and apply the character preset on first mount. Keep optional Studio layers off. Compare clean load with remove-all and restore, then review front and rear in idle, walk, run and pickup. |
| A standalone probe lost the smoothing helper. Matching GLBs hid different player behavior. | Verify both served files, include closure dependencies in fast probes and cross-check full playback. Keep localized UI strings intact using UTF-8. |
