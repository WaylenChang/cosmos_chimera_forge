# Astra fitting handoff | 2026-12-19

## Resume

For subsequent fitting work start with [review25](astra25.md). These commands target the earlier control.

The local Release remains the December 18 Astra fitting selection with Roen's neck fix. The user chose the conversation-start Release as the rollback point and approved a shared body and grip across outfits. Review22 is the original shared-surface control. Preserve the Release, sealed art, 40b donor and review21 control. No Drive adoption, second-LOD parity, visual sign-off or Unity acceptance follows from this work.

From the repository root with Python 3.11+, locate the external Windows workspace and run both read-only checks.

```powershell
$work = @(Get-ChildItem -Path "$HOME/OneDrive*/*/ChatGPT/cosmos_chimera" -Directory | Where-Object { Test-Path (Join-Path $_.FullName 'review22/sources.json') })
if ($work.Count -ne 1) { throw 'Resolve the original workspace first' }
$work = $work[0].FullName
python -B tools/acg-character/check_fitting_release.py
if ($LASTEXITCODE) { throw 'Release drift' }
python -B tools/acg-character/check_astra22.py $work
if ($LASTEXITCODE) { throw 'Candidate evidence drift' }
```

The [snapshot](astra22-evidence.json) records local dependencies after the run. The original playback hash list covers studio, inspector, runner and three GLBs. A clean check confirms archived receipts only. Missing or changed files require matching recovery or a separately identified rebuild. The repository alone lacks ignored art and external results.

## Stage a replay

After both checks pass, choose a fresh sibling directory and an unused port. The staging tool copies only review inputs. It refuses existing destinations and uses the original room. Keep the directory and port identical across shells.

```powershell
$next = Join-Path $work 'next-review'
python -B tools/acg-character/stage_astra22.py stage $work $next --port 18353
if ($LASTEXITCODE) { throw 'Staging failed' }
python -B tools/acg-character/stage_astra22.py serve $next
```

In a second shell use Node with built-in WebSocket. Set `ROOM_CDP_PORT` to the verified dedicated Chrome debugging port. It differs from the HTTP room port. Confirm the served GLBs and studio.js match the staged files. The tests change preview selections. Never point them at a player profile.

```powershell
$roles = @('roen', 'yeh_chengxi', 'amemori_sumiha')
foreach ($mode in 'preview','paired','grips','detail') {
    node "$next/verify.cjs" $mode @roles
    if ($LASTEXITCODE) { throw "Failed $mode" }
}
```

Use a fresh stage for new inputs. The runner writes inside its own directory. Its paired and grip modes replace existing reports. For full playback, run mode `show` through a monitored background worker, freeze inputs and verify the source history before resuming. Use the original watch22.py only as a reference. It hardcodes the old path and Chrome port. Its retry count alone cannot prove pose continuity. Do not run body22.py build or archived verifiers in place. The staged modes above need no external Python packages. Historical generation scripts also depend on the local numerical libraries.

## Inputs and failure history

- **Source.** The three fitted exports inherit Amemori pass30 through pass40b. The pass30 and 40b joint tracks matched. In `build_static_fitting.py`, `rig.plan.clear()` bypasses Roen's planned ACCAD substitutions. All three fitted models had empty `maleClips`. Each retained 41,396 donor rotation tracks with recipient-specific bind and translation changes. Roen and Yeh's individual 40b motion variants are distinct. Never infer the active source from a menu label, dormant plan or motion name.
- **19 and 20.** Same GLB motion as Release, different playback. Removing the run backswing correction moved Yeh and Amemori hands by up to 71.19 and 73.61 mm. The 180 ms entry blend and experimental grip adjustments are excluded from 21 and 22. The earlier test stepped through a blend and reset the clock to zero. It cannot certify continuous transitions. Broad garment expansion reduced some skin hits while increasing layer hits. Inspect local regressions before reusing weights.
- **Contact.** Vertex gaps and ray parity missed triangle crossings. Use bidirectional triangle intersections, face distances including edge pairs, and independent inside probes. Retain disagreements. Review20 sampled 585 digit poses across ten non-throw props with no crossed face pairs, 13 discordant samples and corrections approaching 25 mm. Those measurements belong to the retired split hand. They do not validate 22 or prove plausible support.
- **21.** Release motion and playback restored, selected clothing edits retained. Verify `review21/*-changes.json`, `clothing.csv` and the Release motion buffers. All 2,432 poses per role, 276 matrices and sleeve controls matched the original at 12 Hz with props off. The real-time worker stopped after Roen play 249 near handbook to hit reaction. The original exception cause remains unknown. Preserve the failed log.
- **Layer diagnosis.** Release through 21 used a continuous bare surface and separate dressed pieces. With props off, one matched time per clip gave equal bones despite different skinning. Automatic grips ran only when dressed and changed 15 active digit bones in the item and throw probes. Older tests compared bare props off against dressed auto. See `paired21/comparison.csv` and `layers21.js`.

## Clothing control

Release to 21, two styles, including hidden surfaces. Counts are sampled edge crossings. Peak is a deformed-to-rest edge ratio. The peak did not increase in any sampled clip. The same wardrobe buffers survive in 22. Visible coverage and grips changed, so repeat the dressed review.

| Role | All hits | Skin hits | Peak | Clips with more hits | Inspect first |
|---|---:|---:|---:|---:|---|
| Roen | 3669 to 3436 | 875 to 668 | 2.479 to 2.165 | 40 | Windbreaker, defeated 0.833 s and idle_long |
| Yeh | 6035 to 4940 | 1316 to 1123 | 2.868 to 2.150 | 27 | Wrist guard, craft_forge 1.567 s and talk_idle |
| Amemori | 10457 to 7922 | 1681 to 1218 | 2.758 to 2.237 | 12 | Studio outer, mine_pick 0.333 s and pet_l |

The archived detail shot of craft_forge at 0.083 s predates the new peak. Capture the correct time. Keep trim with its owner. The Yeh sleeve piping previously followed Head. Check shoulders, jersey, hood, backpack, obi, pleats and both styles together.

## Single-surface candidate

`body22.py` removed 24, 22 and 16 redundant mesh references respectively, remapped wardrobe indices and retained the binary payload. The fitted skin, bones, motion and clothing streams survive. The original bytes for unused geometry remain in the buffer. The matching studio wrapper controls visibility, coverage and the shared prop. A standalone GLB omits these runtime rules.

- `review22/*-paired.json` records 5,748 paired samples per role at 30 Hz including a final sample just before wrap. Compare bone matrices, surface identity, morph controls, active grip positions, tool transform and visibility. The verifier checks exact values and rest positions. It does not save every matrix or calculate every skinned vertex.
- `*-switch.json` covers 13 manual props per role with five display changes each. Automatic mapping covers 14 clips per role and picks the first matching prop. Preserve manual tests for shared actions.
- `*-show.jsonl` records 948 full plays, 120 early interruptions and ordered switching. These are adjacent and selected interrupted transitions, far short of every possible pair. The previous failure sequence passed on 22. Check live errors, individual receipts and status before declaring completion.

## Open replays

All roles reached a 0.200 s frame step. The largest wrap steps were about 3.43 m in roll_dodge or roll_dodge_backward. Entry steps reached about 1.40 m from getup to glide. These are maximum world-space landmark differences across frame boundaries. Inspect root travel, camera, timing and joint-relative motion before attributing a fault. The donor lists 40 cyclic clips. The fitting exports lack that metadata and ordinary playback uses modulo time. Do not blindly restore that flag because it changes the viewer sampling branch. Keep motion fixes separate from apparel work.

Inspect mixed outfits, uncovered seams, masks on both styles, rapid changes during flight, digit contact on the shared hand and actual cloth response. Only Amemori exposed the tested sleeve morph signal. Other garment edge probes do not establish dynamic cloth quality. Compare the previous failing frames and clean controls at full speed. Keep visual judgment and production adoption separate.
