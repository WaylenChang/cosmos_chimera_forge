# Amemori 419 · Sleeve wrap and pleat insets

[Open get-up](http://127.0.0.1:19231/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=getup) · [Open one-handed axe dash](http://127.0.0.1:19231/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=atk_axe_1h_dash) · [416](perf416.md) · [414](perf414.md) · [Release 326](release326.md)

This local prototype is built from the restored 416 player. Keep the room and model together. 417 and 418 equipment work is excluded. No motion keys, weapon choices, default outfit, saves, Drive assets, Unity assets or Release pointers changed. The fixed-time replay and live gate support this study only. The visual target of 414 remains open.

## Build and verification

From `tools/acg-character` use `python -B stage419.py` to verify the room, HTTP model and redirect. If stopped, use `python -B stage419.py --serve` on free loopback port 19231. For a fresh sibling only, run `python -B stage419.py --rebuild` with the 416 room active and then `python -B stage419.py --stage`. Staging requires the project Zig environment and 415 kernel headers. [Control receipt](../../../Art/_incoming/astraArt18/fitting/cloth419/control.json) and [419 manifest](../../../Art/_incoming/astraArt18/fitting/cloth419/419.json).

| File | SHA-256 |
|---|---|
| Amemori GLB | 5867ebc7e16596991ba967f8510413f2dd4940fb8a4c0e0f379be0fa6a5cefe1 |
| 416 player | 886a7b90aec707599fdd2b13977876f9a5ec607c70f950e61728f3c15f310563 |
| 419 player | 7ca53f380c773bb0f77da75f5defadaf00e2e4ef5001f5e540921692ad63436a |
| 419 Wasm | c8151520e956739a0cce82858429c83bf821e5717af019abf620c33c24f28b01 |

* [Sleeve section](../../../tools/acg-character/sweep419.h) uses the moving upper arm and forearm, the integrated load on the free hem, a turning arc outside the elbow, and a shortened inside path. A common cylindrical bend lets the two walls turn together below the support. [Grid](../../../tools/acg-character/grid419.c) balances the total path about a shared chord and handles individual wall error through curvature. The 416 support grid, integration, contact work, binding, lining thickness and fine output resolution are retained. The surface reconstruction uses a common load, so local free folds can still look too stiff. Each step derives the current shape, with no stored playback samples or action-specific rules.
* A moving rear waist pin can cross the pelvic axis. In 416 the middle point of Knife_pleat011 changed from about 16 mm behind it to 5 mm ahead between get-up steps 3 and 4. The inferred outward direction reversed. The new lift pass uses the cut's original radial direction in pelvis coordinates with limited steering from the moving pin. It accepts greater lift immediately and relaxes the support floor over time. This affects both pleated layers. The apron and other supports retain the standard 416 path.
* [Inserts](../../../tools/acg-character/pleats419.js) connect neighboring lining edges through all 19 rows, including the last-to-first join. The 22 red and 20 outer panels have separate double-sided inserts. Every boundary uses the final source position, indices and weights after pressure. The inserts are allowed unlimited stretch and exert no force. They add two draws and 1,512 triangles. They can pass through other meshes and cannot hide a view from under the open hem.

## Matched results

The [final survey](../../../Art/_incoming/astraArt18/fitting/cloth419/focus415_1798218821751984500/summary419.json) advanced and measured all 59 scheduled poses from clip entry in 56.8 s at 30 Hz including the endpoint. The [414](../../../Art/_incoming/astraArt18/fitting/perf414/focus414_1798194051171691200) and [416](../../../Art/_incoming/astraArt18/fitting/perf416/focus415_1798205893237698600) controls use the same GLB, mounted preset, clip schedule and survey. Counts include hidden skin. A station can appear more than once. The per-piece comparisons deduplicate triangle or station identities. The orientation column sums reversed and opposing wall flags, which may overlap.

| Clip and build | Arm records | Leg records | Max sleeve path error mm | Width change mm, min to max | Worst lost area | Orientation flags | Hem jump mm, before endpoint |
|---|---:|---:|---:|---:|---:|---:|---:|
| Get-up 414 | 0 | 5 | 0.08 | −1.42 to 39.66 | 3.44% | 27 | 182.82 |
| Get-up 416 | 16 | 0 | 143.75 | −23.91 to 102.80 | 33.39% | 14,995 | 488.39 |
| Get-up 419 | 0 | 0 | 7.86 | −18.46 to 12.46 | 14.89% | 695 | 266.36 |
| Axe dash 414 | 0 | 0 | 0.08 | −6.12 to 4.55 | 2.91% | 156 | 37.06 |
| Axe dash 416 | 104 | 0 | 97.46 | −45.06 to 8.25 | 21.77% | 11,925 | 59.29 |
| Axe dash 419 | 0 | 0 | 16.02 | −56.49 to 18.14 | 22.09% | 2,896 | 42.73 |

The jump measure is the second difference of hem travel relative to the waist, including character rotation. The endpoint returns to the entry pose. Including it, the peak for get-up is 358.67 / 488.39 / 483.89 mm and for dash 49.75 / 59.29 / 59.06 mm in 414 / 416 / 419. On get-up the peak skirt wall count fell from 889 to 45. On dash it stayed zero. No new arm or thigh contact identities appeared. Forearm and upper-arm checks exclude the new stretch fabric, other clothing, hands and weapon contacts. Sampled clearance does not establish swept clearance.

* [Get-up differences](../../../Art/_incoming/astraArt18/fitting/cloth419/focus415_1798218821751984500/vs416-87.json). The largest local jump increase is 130.64 mm on Knife_pleat028 at 7. At 11, Knife_pleat021 gains 28 inversion and six opposing flags. At 18, Knife_pleat022 gains 19.66 mm of vertical extension. [Dressed views](../../../Art/_incoming/astraArt18/fitting/cloth419/focus415_1798218821751984500/87.jpg) show much better rear coverage, but the free corner can project stiffly to the side at [step 8](../../../Art/_incoming/astraArt18/fitting/cloth419/match1798218878833113100/chr_getup-8.png).
* [Dash differences](../../../Art/_incoming/astraArt18/fitting/cloth419/focus415_1798218821751984500/vs416-0.json). The largest local jump increase is 25.42 mm on Knife_pleat040 at 11. Width excess grows 4.40 mm on Knife_pleat016 at 25. Most of the remaining sleeve orientation errors are on panels 0 and 2. [Dressed views](../../../Art/_incoming/astraArt18/fitting/cloth419/focus415_1798218821751984500/0.jpg) show the hanging sleeve remains more pointed than 414. Transverse contraction, width excess and area loss still need improvement.

[Wrap check](../../../Art/_incoming/astraArt18/fitting/cloth419/match1798218878833113100/pair419.json) compared 65 dressed poses through both wraps including 63 advances and two initializations. Clocks, mixer times, bone hashes and pre-existing visible mesh names matched 416. All 1,596 inset boundary vertices matched their skinned lining stations on every pose. The largest bridge span reached 350.50 mm. [Remount check](../../../Art/_incoming/astraArt18/fitting/cloth419/match1798218893459781800/result.json) covered 14 renders. Removing the bottoms removed both inserts and restoration brought back 432 calls. Pack and middle layer toggles also returned to 432. This is separate from the two priority actions' draw counts.

## Live playback

The original 1× gate ran at 1160 × 820, DPR 1 in the shared dedicated Chrome session, including the default pack. Each interval used 431 calls and 767,308 triangles. Every measured paint had one fresh physical step. Both sleeves, the waist and the body completed all steps without worker errors. No display scanout measurement was made.

| Interval | Seconds | Paints and steps | FPS and Hz | Median / P95 / worst ms | Debt start / end / peak ms |
|---|---:|---:|---:|---:|---:|
| [Get-up](../../../Art/_incoming/astraArt18/fitting/cloth419/live1798218717966421700/timing415.json) | 20.032 | 601 | 30.002 | 30.85 / 41.89 / 460.27 | 22.70 / 12.54 / 474.94 |
| [Dash](../../../Art/_incoming/astraArt18/fitting/cloth419/live1798218764426830100/timing415.json) | 20.019 | 601 | 30.021 | 29.75 / 43.55 / 483.26 | 25.13 / 10.55 / 474.70 |

Both interval gates passed after natural recovery lasting 588 and 399 warm-up steps. Startup still incurs debt. One get-up interval and two dash intervals exceeded 400 ms near loop entry. The measured solver and render phases alone do not account for the whole stall. Smooth pacing on every cycle remains unresolved.

## Reproduction and limits

Use a single CDP 19383 browser, one test at a time. Run `node test419.cjs` for the grid, pause, gauge, pins and release. `python -B audit419.py` measures both priority clips. Use `python -B audit419.py live` for timing. `python -B check419.py match1798218484046611100` checks both wraps against the recorded 416 control. Use `python -B perf419.py --watch walk control` for the additional [walk, climb, mining and flexion job](../../../Art/_incoming/astraArt18/fitting/review419_1798218959799802000/status.html). Its [log](../../../Art/_incoming/astraArt18/fitting/review419_1798218959799802000/worker.log) and receipts are separate. The watchdog raises a desktop alarm on an unexpected worker exit or eight minutes without progress. Check existing processes before restarting.

Earlier builds are preserved by digest in the study's trials folder. Direct vertex lag added 114 thigh records on get-up step 16. The first rounded elbow sweep added 104 arm records at dash entry. Projecting path error independently caused large transverse extension. A second axial bend on top of the current solution reduced some dash compression but cost up to 24.63% sleeve area on the sampled rise. That trial was reverted and the original tested player hash was verified. Full catalog, alternative outfits, uninterrupted transition coverage, all camera angles, equipment clearance, Unity export and broader adoption remain open.
