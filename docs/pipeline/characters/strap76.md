# Amemori backpack 76

[Open 76](http://127.0.0.1:18676/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit) · [73 control](http://127.0.0.1:18673/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit) · [Webbing workflow](../../../.agents/skills/astra-fitting-audit/SKILL.md#backpack-webbing)

## Resume here

Replay both styles of `chr_run` from frame 0, inspect frames 5–11 at 30 Hz. On both styles `Shoulder strap.001 / Shoulder facing.002` hit at frames 8 and 9 (34 and 30 triangle pairs). The logged first vertices span rows 15–17. Between frames 9 and 10 the second tracked band moved 41.82 mm at station 15 in chest space. Trace the support triangle, hit distance, fallback and slope through that change. Verify mesh identity before attributing the jump to a specific collision. Preserve the original gait.

## Inputs

The user corrected the choice of outfit. [74](strap74.md) and [75](strap75.md) used 63c on all roles. Start Amemori from the [73 model and player](rain73.md). Preserve the crossover, sleeve, skirt, glove, boot and initial pack corrections. Keep its 63c hair. Hair66 is independent. Transplant only the verified 75 harness block and update the room label. The selected Release remains 63c.

## Evidence

| Check | Result |
| --- | --- |
| 73 → 76, four phases of idle, walk and run per style | 43,530 → 0 triangle pairs, 114 mesh/phase keys cleared |
| 1,776 free sections | Mean minimum 11.47 → 3.49 mm, worst minimum 41.9 → 8.8 mm |
| Sampled edges | Mean 18.32 → 6.16 mm, p95 42.8 → 12.5 mm |
| 76 continuous walk | 0 of 33 frames per style, peak step 3.42 mm |
| 76 continuous run | 2 of 23 frames per style, residuals above |

The original 73 screen is sparse. Only 76 has the matched final continuous tracks here. One four-station chord on run varied by 25.11 mm. This combines bending and stretch. Sampling includes the endpoint and does not prove loop continuity or real-time speed. Unsigned distances exclude stitched returns. Recheck the full trim, hardware, hidden skin, strap self-contact, arm lifts, interruptions, other LODs and Unity separately. Visual approval remains open.

## Trial history

- The direct port in `review` cleared idle intersections but left a 48.3 mm section gap. Its inward probe stopped at 38 mm. On a front miss, repeat 41 mm farther inward along the same line, accounting for the offset. Keep the first valid hit. Carry belt ends with their buckles.
- `seated` reduced the original idle maximum to 5.8 mm. `walking` still hit the lapel in run frames 5–11. The final solve steers the pad, leather and strap around the raised collar before casting and guides the front edge inward beside the facing. These distances and row numbers depend on this mesh.
- Keep interrupted trials separate. Never combine receipts across player revisions. The 158 normal clips can be ready before the sleeve cycle loads. Wait for its ID and compare the entire ordered catalog of 159.

## Replay

Run from the repository root with the local Art inputs. The checker verifies the frozen inputs and reports remaining defects. Add `--live` for the 18673 and 18676 servers. Use `python -B tools/acg-character/test_strap76.py` after tool changes.

```powershell
python -B tools/acg-character/check_strap76.py
python -B tools/acg-character/verify_rain73.py --matrices
python -B tools/acg-character/stage_strap76.py --copy strap76_replay --port 18677 --serve
```

Choose a fresh sibling and free port. To restart that unchanged copy use `--replay strap76_replay --serve`. Alone, `--serve` starts the archived 76 room. For a new revision keep its source, player pins and measurements separate.

In another shell reuse the dedicated Chrome port in `ROOM_CDP_PORT`. Leave QUICK, LIMIT and FPS unset. Each runner creates its own output. The original watcher is bound to archived paths.

```powershell
$room = 'Art/_incoming/astraArt18/fitting/strap76_replay'
$env:OUT = 'final'
node "$room/verify.cjs" detail amemori_sumiha
$env:OUT = 'motion'
node "$room/continuous.cjs" detail amemori_sumiha
python -B tools/acg-character/check_strap76.py --replay strap76_replay
```

The replay reuses the verified 73 sparse control. Inspect both frame histories before attributing a difference to the solver. A clean screen on another outfit cannot close these failures.
