# Amemori 806 physical weapon storage

[Open 806](http://127.0.0.1:19618/) · [805 comparison](motion805.md) · [Local checks](../../../Art/_incoming/motion797/room806/)

Use the sequence tab and **預設組合**. **跨武器切換** goes from greatsword to rifle, bare guard and paired blades. **徒手與劍盾** shows both directions of an unarmed exchange. **弓與長槍** starts with a walk and guard using the same bow, followed by a long spear. Use the rear or oblique view to see the mounts. Custom queues use the same rules. Manual draw and stow clips keep their original authored short blade.

## Mounts and timing

- The [builder](../../../tools/acg-character/motion806_stage.py) verifies player 805 `675b32aa` and the 693-clip fitted GLB `b1a55f5f`. This sibling keeps the original wardrobe, camera, default pack, collisions and physics. The shared [sequence tab](../../../tools/character-room/room.js) passes resolved clip choices only to a player that exposes the loadout hook. It preserves queue identifiers and the shared save service. Release 326 and game assets are unchanged.
- The [carry module](../../../tools/acg-character/motion806_carry.js) creates the loadout at playback entry using the original fitted mesh factories and both selected grips. Cached kits stay with the view. One kit per weapon identity is visible. Repeated clips retain their own authored attachments. During unarmed actions all of the sequence's weapons remain on the rig. Long items and shields use keepers on the upper torso. Blades and sidearms use belt mounts on the hips. The opposite side can take a second long weapon using a support hand. The physical inventory is scoped to a combination.
- Each transfer uses the 805 gesture, a two-bone reach, the actual hand-to-object transform and a short release at the keeper. A guided arc moves the equipment outside the body before it returns to the authored action. An axis approximation turns long weapons about the grip near the torso, head and pack. Hand contact is intentional. The short transfer does not model a sheath cavity or straps deforming under load. The nocked arrow retracts as the bow is put away. Loose projectiles and extended cords are not stored in flight.
- The single fixed clock carries all outstanding physics time. Worker completion signals release the main thread while the existing garment lanes run. Draws still require the matching tickets for both sleeves and the waist. The synchronous barrier remains available during interruption, deterministic stepping or missing browser support. A paint completed between browser callbacks gets its own display opportunity. The measured pose, clock and body counter refer to the actual render. No prebaked animation, frame skipping or reduction of physics detail.

## Reproduction

With the local 805 inputs available and port 19618 free, run `python -B -X utf8 tools/acg-character/motion806_stage.py` to build or rebuild. Use `--serve` to start the prepared viewer, or `--verify` to verify the live response and models.

Use the [browser check](../../../tools/acg-character/motion806_check.cjs) with the existing dedicated Chrome on 19383, one invocation at a time. Run `node tools/acg-character/motion806_check.cjs live`, then repeat with `live 徒手與劍盾`, `live 弓與長槍` or `control`. The modes `steps`, `custom`, `audit` and `menu` drive the clock manually and are excluded from live measurements. The last two accept a preset name. Each invocation writes a fresh directory under `Art/_incoming/motion797/room806`.

## Review evidence

The original 806 placements put the belt handles too low and the rifle partly inside the pack. In the [first mixed test](../../../Art/_incoming/motion797/room806/audit-1798352919958/audit.json) the right and left paired weapons were up to 92 and 88 mm from the hand target near pickup. Raising the belt seat and shifting the gun restored reach. The [second run](../../../Art/_incoming/motion797/room806/audit-1798353169173/audit.json) measured 5 and 4 mm in the same window. The final version also guides the weapon axis and eases the final return to the grip.

The [five preset walk-through](../../../Art/_incoming/motion797/room806/steps-1798353535020/steps.json) covers final holds, wrapping, pause, seek, replay, stop, manual interruption and the original explicit clips. The [custom sequence](../../../Art/_incoming/motion797/room806/custom-1798353507450/custom.json) checks routing across 40 configurations and follows an unarmed guard, sickle and chain, sword and shield, bow and paired guns. These checks used the first axis-guided player, before the last easing and scheduling adjustment.

Inspect [the greatsword stow](../../../Art/_incoming/motion797/room806/rear806/stow.jpg), [rear mounts](../../../Art/_incoming/motion797/room806/rear806/rack.jpg), [unarmed guard](../../../Art/_incoming/motion797/room806/rear806/bare.jpg) and [paired draw](../../../Art/_incoming/motion797/room806/rear806/reach.jpg). These captures use the same mounts as the final player. The rifle swing was revised afterwards. In player `8b9e7c1a`, the nearest-obstacle correction sometimes turned the rifle 40.1 degrees on a single tick. Player `a546dfce` guides the stock outboard and blends straight to the authored wrist, with reduced corrective torque on long firearms. The shield and bow presets do not use the revised branch.

### Timing

The original [synchronous test](../../../Art/_incoming/motion797/room806/live-1798352832993/timing.json) ran at 22.48 FPS. Its three main-thread garment joins consumed about 23.9 ms per tick. Early asynchronous trials exposed a one-step mismatch on two lanes during initial mounting. The [mixed run](../../../Art/_incoming/motion797/room806/live-1798353304107/timing.json) reached 30.05 FPS but failed the full gate. [Shield](../../../Art/_incoming/motion797/room806/live-1798353340868/timing.json) fell to 29.42 FPS. The next bow run timed out. The final player scopes the asynchronous handoff to equipped sequences, commits previous work before teardown, and retains synchronous startup. The test requires the configured opening greatsword walk and samples the worker counters at render.

Each timing row covers at least 20 s of foreground 1× playback after warmup at 1160 × 820 with DPR 1, default hair, clothes and pack. The count is fresh frames observed in browser callbacks. The gate checks ordered ticks, matching body and garment completion counts, zero remounts, throughput and ending debt. A boundary is a change in clip or exchange phase. The overall maximum includes gaps within phases.

| Run | Fresh frames | FPS | Gate | Boundary count | Peak at boundary | p95 | Peak overall | Debt start → end | Main thread wait per tick |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [跨武器切換 · before rifle revision](../../../Art/_incoming/motion797/room806/live-1798353641046/timing.json) | 601 | 30.04 | Pass | 14 | 41.28 ms | 40.46 ms | 152.81 ms | 26.95 → 1.64 ms | 0.003 ms |
| [徒手與劍盾](../../../Art/_incoming/motion797/room806/live-1798353690589/timing.json) | 601 | 30.04 | Pass | 13 | 41.32 ms | 38.88 ms | 50.03 ms | 28.88 → 3.71 ms | 0.004 ms |
| [弓與長槍](../../../Art/_incoming/motion797/room806/live-1798353731338/timing.json) | 602 | 30.06 | Pass | 14 | 41.81 ms | 39.76 ms | 49.36 ms | 28.63 → 0.34 ms | 0.003 ms |
| [跨武器切換](../../../Art/_incoming/motion797/room806/live-1798353898145/timing.json) | 601 | 30.03 | Pass | 14 | 40.00 ms | 39.50 ms | 266.26 ms | 24.13 → 0.29 ms | 0.004 ms |
| [跨武器切換](../../../Art/_incoming/motion797/room806/live-1798353972232/timing.json) | 601 | 30.05 | Pass | 14 | 43.01 ms | 39.28 ms | 46.10 ms | 29.88 → 0.64 ms | 0.003 ms |

The wait column measures synchronous spinning only. Worker computation and asynchronous waits are included in elapsed playback. In the three initial gated runs on the new scheduler, the longest of 41 clip or phase changes took 41.81 ms. Cold debt after 96 ticks ranged from 1.15 to 1.93 s. The mixed run also recorded a 152.81 ms gap within a phase. Results are machine and load dependent.

### Contact screening

The browser replays each 30 Hz tick from entry and measures every other transfer tick and every eighth action tick. The check compares sampled skinned vertices of the fitted body, moving garments and pack with weapon triangles. The skin check excludes a radius of 115 mm around the hands for deliberate grip. A near sample is a point within 3 mm of a weapon. The three proximity columns count sampled poses with at least one such point. The pickup error compares weapon origin and the derived hand target at normalized progress 0.30–0.39. Sleeve folds and other intended contact can register. These are unsigned proximity checks. They cannot prove clearance between samples, detect every intersection, establish finger placement or assess all loadouts.

| Opening motion | Ticks | Poses checked | Max pickup error | Near skin | Near cloth | Near pack |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [chr_adv_sword_2h_walk · before rifle revision](../../../Art/_incoming/motion797/room806/audit-1798353802681/audit.json) | 405 | 118 | 7 mm | 20 | 77 | 9 |
| [chr_adv_unarmed_walk](../../../Art/_incoming/motion797/room806/audit-1798353824288/audit.json) | 222 | 50 | 6 mm | 2 | 18 | 1 |
| [chr_adv_bow_line_walk](../../../Art/_incoming/motion797/room806/audit-1798353839996/audit.json) | 304 | 90 | 10 mm | 6 | 34 | 0 |
| [chr_adv_sword_2h_walk](../../../Art/_incoming/motion797/room806/audit-1798353931087/audit.json) | 405 | 118 | 7 mm | 22 | 81 | 14 |

The final mixed run reduced peak rifle rotation to 13.6 degrees per tick and peak origin travel from 153 to 71 mm. It still registered close samples on the sleeve, body and shoulder strap. Compared with the prior arc the rifle alone went from 25 to 29 near-cloth samples, 10 to 12 near-skin samples and 9 to 14 near-pack samples. Peak close sleeve vertex count fell from 671 to 179. Keep these tradeoffs visible. In the first timed run of the final arc both gaps over 66.7 ms (266.26 ms and 71.40 ms) were inside the rifle guard. Its 14 phase or clip changes peaked at 40.00 ms. The repeat passed at 30.05 FPS, with a maximum gap of 46.10 ms and no gaps over 66.7 ms. Neither run guarantees uninterrupted timing under other loads.

Review sleeve clearance, shaft travel, extra belt lanes on long custom queues, airborne motion and cold stalls before wider use. This is a local HTML study of one role. Other styles, full catalog playback, continuous collision, game integration, visual signoff and adoption remain open.
