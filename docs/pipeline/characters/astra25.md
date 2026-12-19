# Astra fitting handoff · December 19, 2026

## Resume

Review25 supplies the GLBs and baseline viewer for [Review26–28](astra28.md). Keep the selected December 18 Release with Roen's neck correction, sealed studies, pass40b and earlier reviews intact. No change to Drive, Unity, second LOD or release selection was authorized. The [earlier handoff](astra22.md) explains the donor, split skins and interrupted playback.

Run from the owning checkout with Python 3.11+. The external OneDrive folder contains local evidence outside Git. Missing art, scripts or receipts require matching recovery. A rebuild needs its own identity.

```powershell
$roots = @(Get-ChildItem "$HOME/OneDrive*/*/ChatGPT/cosmos_chimera" -Directory | Where-Object { Test-Path (Join-Path $_.FullName 'review25/stage.json') })
if ($roots.Count -ne 1) { throw 'Resolve the matching review workspace' }
$work = $roots[0].FullName
python -B tools/acg-character/check_fitting_release.py
if ($LASTEXITCODE) { throw 'Release drift' }
python -B tools/acg-character/check_astra25.py $work
if ($LASTEXITCODE) { throw 'Review evidence drift' }
```

- Open `review25/fit.html` for 24 matched comparisons, `status.html` for progress and `recovery.log` for observer state. Use `--require-complete` for a strict playback gate. Default success permits incomplete playback. Neither mode certifies appearance.
- [Stable file hashes](astra25-evidence.json) pin the tested inputs, builders and settled evidence. Review25 live receipts stay outside this snapshot. Check the actual server, role and dependency hashes again before live work. Ports 18353–18355 and Chrome ports are historical.
- Follow [the fitting skill](../../../.agents/skills/astra-fitting-audit/SKILL.md) for edits. Keep the matching GLB, studio.js and original room together. The GLB alone omits the knee, grip, drape and coverage behavior.

## Verify an apparel edit

Use the [fixed-layout guard](../../../tools/acg-character/check_garment_delta.py) for this export family. It compares the GLB headers, JSON, bounds of changed positions and bytes outside wardrobe position, joint and weight streams. It rejects shared body accessors and unsupported layouts. It does not check artistic fit, normalized weights, normals or viewer code. List only independently reviewed transfers. This example verifies the four trouser bands. Omit the transfer flags for Roen and Amemori.

```powershell
python -B tools/acg-character/check_garment_delta.py "$work/review24/yeh_chengxi.glb" "$work/review25/yeh_chengxi.glb" --transfer Braid.002=bottoms --transfer Braid.003=bottoms --transfer Braid.004=bottoms --transfer Braid.005=bottoms
```

Run `python -B -m unittest discover -s tools/acg-character -p 'test_check_astra*.py'` for offline regression tests.

## Stage a replay

Choose an unused sibling name and room port. Staging copies viewer inputs only. It refuses existing destinations. Serve using the shared room host in one shell.

```powershell
$next = Join-Path $work 'next-review'
python -B tools/acg-character/check_astra25.py $work --stage next-review --port 18356
if ($LASTEXITCODE) { throw 'Staging failed' }
python -B tools/acg-character/stage_astra22.py serve $next
```

In another shell set the same `$next` and set `ROOM_CDP_PORT` from the verified dedicated Chrome session. Use Node with built-in WebSocket. Confirm the served `/studio.js` and `/<role>-astra_fit.glb` hashes. Start with `node "$next/verify.cjs" detail yeh_chengxi roen amemori_sumiha`. It writes only in the stage. Compare actual outfit dictionaries, pose and visible meshes. Preserve defaults before testing alternate styles.

Use `preview` for run, roll, get-up and repeated run. For full work adapt the supervisor on a new copy. Precompute the new ledger before freezing hashes. Replace all hardcoded paths and Chrome settings. Run bake, grips, paired and show in order with independent supervision. Never execute archived builders, monitors or runners in place. Their paths can overwrite earlier evidence. Do not run two long foreground tests in the same browser.

## What changed

| Review | Reuse | Rejection or remaining risk |
|---|---|---|
| 23 | Shared review22 skin and grip. Local clothing trials 4/12/4 for Roen/Yeh/Amemori. See `sealed.json`, `clothing.csv`, `switch.js` and `contact.csv`. | A short screen favored edits that increased full-scan crossings. Expanding Amemori's layers worsened skin hits. Separate skin, layer and stretch outcomes. |
| 24 | Same GLBs as 23. View-local knee correction in `studio.js`. See `audit.py`, `fold.py`, `*-bands.csv`, `*-fold.csv` and `knees.html`. | The first thickness correction worsened knee folds. The final version raises local peak edge strain. Review get-up wrap and deep bends. |
| 25 | Garment positions, weights and ownership in `build.py`. Visibility and independent coverage indices in `studio.js`. See `*-changes.json`, `*-strain.csv`, `*-wardrobe.json`, `*-shots.json` and `before/`. | Matched screenshots and strain samples do not establish all-frame clearance. No complete new skin/layer collision scan or independent visual sign-off. |

## Regressions to reproduce

**Grip and cloth.** In review23 the initial trials lowered peaks while increasing crossings for all three. The final sampled edge hits against review21 changed from 3436 to 3368, 4940 to 4965 and 7922 to 7854 respectively. Yeh traded 25 more total hits for 12 fewer skin hits and a lower peak. Amemori retained eight more skin hits. Avoid treating a net improvement as uniform.

Yeh's body path lost 24 mm of palm depth. A ray-only correction missed face crossings. Use actual colored prop triangles, dominant digit joints, adjacent webbing, bounded approach, swept separation and a checked fallback. Blend back through release. Refit glove trim with the same deformation. In review25 the 195 manual digit samples returned zero crossed pairs, seven nearest-vertex gaps above 2 mm and 262 disputed vertex votes. These are diagnostics. Recheck the trap little fingers, cube index and Amemori thumb opening with manual and auto tools, release and re-interruption. Review23's intermediate shots preceded the final glove changes.

**Knee.** The user spotted Yeh's run after clothing changes. The same distortion was visible uncovered. At the sampled poses the nearest lower garment and sock vertices were about 251 and 124 mm from the joint. All three had the same two-bone collapse. The named knee helpers carried no weight on the sampled ring. The [knee procedure](../../../.agents/skills/astra-fitting-audit/SKILL.md#knee-volume) preserves the skeleton.

At 0.250 s on the right and 0.667 s on the left, Yeh's tracked minor spans changed from 38.8/42.7 to 74.5/80.9 mm. Roen reached 74.9/80.9 and Amemori 74.8/80.9. Across 14,592 leg samples the minimum rose from 32.8 to 71.7 mm. None of 168 selected bent-leg samples had reversed faces by the orientation test. Peak sampled local stretch rose from 1.55 to 1.86. These are band spans and orientation tests, not enclosed volume or collision proofs. Review25 reproduces review24's saved knee points at both clocks. Its live chord summaries check sampled diameters for finite values. They cannot establish full-cycle band, fold or strain parity. For a new surface repeat the band and fold scans on its own buffers. Review24's numerical scripts use NumPy, SciPy and the external fit20.py helpers. They hardcode review23 inputs and review24 output paths.

**Clothing.** The user then identified high shorts, exposed rear skin and clothing lag. With the pack removed the waistband and undershirt gap was clear. The first corrected shorts pulled the center and pockets with the legs, reaching 3.83×. Keep the center near the pelvis and blend each leg separately. On this mesh the leg transition spanned 0.695–1.040 m in bind space. The final sampled leg peak was 1.58× and the back pocket peak 1.13×. Some individual edges worsened. The changed-piece peak on Yeh was 2.015× on Knot during swim idle. Verify both styles when defeated, petting, swimming, rising and running.

Yeh's Braid.002–005 belonged to the trousers and Piping.002 followed the chest instead of the sleeve. Inspect Roen's shoulder reflectors and rear strips with the pack off. Recenter sock shafts, ribbing and trim around the actual calves on all roles. For Amemori check the skirt underside and boots. For a fresh session absent outfit keys rendered original clothing but disabled skin coverage. An early alternate capture silently showed defaults. Verify the mounted state after switching and test original, alternate and off independently. Recompute affected normals and inspect lighting before production export.

## Playback recovery

Reviews 23 and 24 each recorded 948 plays. Review25 uses 158 clips × two layers × three roles, with 120 selected interruptions. The 12 Hz buffers cover 2,432 poses per role with 276 joints and six drape values. Paired tests cover 5,748 samples per role at 30 Hz including pre-wrap. Ordered playback does not exercise every possible transition. Keep matrix equality, ring equality, actual cloth response and perceived naturalness separate.

Review25's original Python status writer stopped at 281 on Windows access denial during HTML replacement. Node continued writing. Preserve `stopped-281.html`, `failure.txt` and `play.log`. The original exception is near the start of the log. An observer attached to the existing process. Check `recovery.log`, `recovery.json` and the audit before acting. A completed recovery requires the original failure, matching final receipt hashes, all ordered plays and successful final HTML publication. A STOPPED page with valid receipts means reporting still needs investigation. Preserve both records and inspect the observer log before deciding whether any replay is necessary. Never infer liveness from a PID file or stale HTML.

For a matching incident only, [the observer](../../../tools/acg-character/watch_astra25.py) accepts the workspace, verified Node PID and local creation time in ISO seconds. It pins the handle, retries HTML replacement, waits for exit and audits receipts. It never starts or kills playback. It refuses an existing observer log or result. Preserve failures and diagnose before retrying. If an interrupted run cannot prove input and pose history, start a fresh stage. A saved line count alone cannot restore cloth, grip or flight state.
