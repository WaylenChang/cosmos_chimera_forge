# Amemori 805 automatic weapon exchanges

[Open 805](http://127.0.0.1:19617/) · [804 control](motion804.md) · [Local evidence](../../../Art/_incoming/motion797/room805/)

Open the sequence tab, expand **預設組合** and choose **跨武器切換**, **徒手與劍盾** or **弓與長槍**. Press play. The first preset travels from greatsword to rifle, unarmed guard and dual weapons. With loop enabled the dual weapons return to the greatsword. The same rules apply to manually assembled and loaded sequences. Shared saved combinations use the room's existing endpoint.

The outgoing step owns **收武** and the incoming step owns **拔武**. Only the required half plays at an unarmed boundary. The status and time bar follow that phase while the queue retains the original actions, order and identifiers. Repeated actions, bow shot patterns and alternating sides of the same paired gun profile skip the exchange. The first step starts as selected. Stopping a sequence releases the temporary action and restores the current equipment. Explicit draw, sheathe and moveset switch clips keep their original behavior, including the original short blade in the manual 623 pair.

## Implementation

The [stage builder](../../../tools/acg-character/motion805_stage.py) verifies 804 player `86456087` and reuses its 693-clip model `b1a55f5f`. The 805 player is `675b32aa`. The [shared queue](../../../tools/character-room/room.js) uses the optional exchange API on this fitted, single-view Amemori player. Earlier players keep their existing sequence behavior. No change to Release 326, Unity, character assets or saved queues.

The [gesture generator](../../../tools/acg-character/motion805_gestures.py) derives local upper arm and forearm rotations from the torso and shoulder tracks of the two original 623 actions. It solves for waist, over-shoulder, sling, support and shield reaches on the actual rig. The [mixer](../../../tools/acg-character/motion805_exchange.js) uses the outgoing or incoming weapon's own grip and attachment, keeps the last fitted pose for the handoff and fades the equipment during the reach. These are animated inventory transfers. The equipment does not remain on a physical scabbard or sling. Each half takes 21–30 ticks (0.70–1.00 s at 1×). The actor, solver clock, garment history and pending worker updates survive the exchange.

## Checks

- [Initial fixed ticks](../../../Art/_incoming/motion797/room805/steps-1798351476232/steps.json) showed 45.60 mm of hand motion at the unarmed guard to dual draw boundary. [Revised ticks](../../../Art/_incoming/motion797/room805/steps-1798351695933/steps.json) retained the fitted pose and measured 0.00 mm at that boundary. Peak hand travel during that draw fell from 100 to 87 mm per tick. These distances describe the two wrist joints. Finger contact and blade clearance need separate review. The five preset checks include final hold, looping, replay, pause, seek, stop, manual interruption, unmodified explicit actions and a same-weapon control.
- [Initial live run](../../../Art/_incoming/motion797/room805/live-1798351545919/timing.json) measured 601 fresh frames over 20.010 s with a peak gap of 49.91 ms. This run precedes the hand correction.

- [Custom queue](../../../Art/_incoming/motion797/room805/custom-1798351914785/custom.json) checked route decisions across all 40 menu configurations and played a six-step sequence through unarmed guard, sickle and chain, sword and shield, bow, right and left gun actions. Both grips and the moving chain kit were checked for presence. The last two steps retained their paired gun profile.
- Inspect the [sword and shield draw](../../../Art/_incoming/motion797/room805/menu-1798351937563/extend.jpg), [shield release](../../../Art/_incoming/motion797/room805/menu-1798351937563/lower.jpg), [bow stow](../../../Art/_incoming/motion797/room805/menu-1798351951122/stow.jpg) and [spear draw](../../../Art/_incoming/motion797/room805/menu-1798351951122/equip.jpg). The shaft crosses the face in projection from this angle. The samples do not establish continuous clearance of the face, fingers, backpack, sleeves or other equipment. Other roles, all-pairs playback and broader adoption are outside this review.

### Final 1× timing

Each interval covers at least 20 s after warmup at 1160 × 820, DPR 1, with default hair, pack, equipment and outfit. Each new frame advanced the body and all three garment workers exactly once. No actor remounts, omitted solver ticks or prerecorded playback. The boundary column measures changes of clip or phase. The overall maximum includes stalls inside a phase.

| Sequence | Fresh frames | FPS | Boundaries | Max boundary gap | p95 | Max overall | Debt start → end |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Mixed, first run](../../../Art/_incoming/motion797/room805/live-1798351770598/timing.json) | 578 | 28.89 | 15 | 58.54 ms | 45.73 ms | 58.95 ms | 25.33 → 756.49 ms |
| [Unarmed and shield](../../../Art/_incoming/motion797/room805/live-1798351808923/timing.json) | 601 | 30.04 | 14 | 43.93 ms | 41.34 ms | 203.50 ms | 29.30 → 1.46 ms |
| [Mixed, repeat](../../../Art/_incoming/motion797/room805/live-1798351868364/timing.json) | 601 | 30.05 | 16 | 47.39 ms | 39.49 ms | 232.33 ms | 32.53 → 0.84 ms |
| [Bow and spear](../../../Art/_incoming/motion797/room805/live-1798352009799/timing.json) | 601 | 30.04 | 15 | 76.06 ms | 39.48 ms | 264.36 ms | 28.89 → 1.10 ms |
| [Greatsword walk control](../../../Art/_incoming/motion797/room805/control-1798351974188/timing.json) | 601 | 30.03 | 0 | — | 44.48 ms | 199.04 ms | 26.66 → 4.77 ms |

The first mixed run missed sustained throughput. In its last rifle draw and guard, gaps averaged about 40 and 44 ms. The same build recovered in the repeat, with one long gap during greatsword stow. The shield run had three gaps over 66.7 ms, two during stow and one during walking. The single walk control also showed four gaps over 66.7 ms with no equipment changes. Its initial receipt retained the default preset label although control mode ran the opening walk alone. Debt at the first 96 steps ranged from 0.88 to 2.84 s. Cold startup, occasional stalls and machine load remain constraints. These checks cannot guarantee 30 FPS for every system or queue.

## Reproduction

Run `python -B -X utf8 tools/acg-character/motion805_stage.py --verify` to compare the live room and model with the local manifest and shared controls. Use `--serve` on free port 19617 to restart the prepared viewer. For a rebuild use the script without arguments with 805 stopped, the pinned local 804 directory, NumPy, SciPy and Node available.

Run `node tools/acg-character/motion805_check.cjs steps` and repeat with `custom`, `menu`, `control`, `live`, `live 徒手與劍盾` or `live 弓與長槍`. Use the existing dedicated Chrome on port 19383. Serialize probes and inspect the pass value, raw gaps, cold debt and recovery in each timing receipt. The menu and deterministic step checks use a driven clock and are excluded from throughput.
