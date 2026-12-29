# Character handoff

## Playable character motion

Follow the [current AGC / ACG plan and next test](docs/pipeline/characters/gameplay-motion-plan.md#handoff). Preserve earlier compatible decisions across revisions. A newer experiment changes only its documented scope.

- **Amemori armed gameplay source** — [828C repeat playback and 827B sweep control](docs/pipeline/characters/equipped-lessons.md) · [Room](http://127.0.0.1:19747/) · [Weapon workflow](.agents/skills/equipped-motion-review/SKILL.md). Verify player, controls and model together. 827B shares the model. Keep contact, sustained 30 FPS, visual approval and Unity open.
- **Source and export** — [428 rig, 785 player and 786 library](docs/pipeline/characters/gameplay-motion-428.md#user-review-handoff). Keep the 218-take package separate from subsequent room models and game contracts. For other scenarios use the [motion workflow](.agents/skills/blender-game-motion-extended/SKILL.md#gameplay-motion).
- **Room and social layers** — [Actions and saved combos](.agents/skills/character-room-review/SKILL.md#actions-and-combos) · [811 expression study](docs/pipeline/characters/motion811.md). Check whether the requested stage serves shared or pinned controls.

## Supporting cast

[December 28 queue and deliveries](docs/pipeline/characters/studio-1228.md) · [Coordinator skill](.agents/skills/character-studio-batch/SKILL.md). Closed at quota reset. Thirteen unique roles have fitted 428 rigs and 114 unarmed clips. Sixty-four roles remain. Check role notes and receipts before any new assignment. Keep independent art separate from rig transfer.

## Selected Amemori fitting room

- **Amemori selected local Release.** [828C](docs/pipeline/characters/release828.md) · [Open](http://127.0.0.1:19828/) · Verify with `python -B tools/acg-character/amemori_release.py --live` or restart with `--serve`. Keep the pinned controls, player, model and motion inputs together. Copy hard-linked assets before editing.
- **Previous Amemori Release.** [326](docs/pipeline/characters/release326.md) · [Open](http://127.0.0.1:19136/) · Use `python -B tools/acg-character/amemori_release326.py --live`. Preserve [Paint 326](docs/pipeline/characters/paint326.md) and its [cloth comparison](docs/pipeline/characters/cloth326.md). 327 remains experimental.
- **Amemori Release rollback.** [324F](docs/pipeline/characters/release324.md) · [Open](http://127.0.0.1:19133/) · Use `python -B tools/acg-character/amemori324.py --live`. Preserve the original [326 study](http://127.0.0.1:19134/). Keep the rejected [325](docs/pipeline/characters/cut325.md) sweep stopped.

## Amemori working copies

Use [live cloth and motion decisions](docs/pipeline/characters/live-cloth.md) for the December 25–26 evidence, failed trials and regression windows. An explicit version takes priority. Run the listed verifier from `tools/acg-character` before editing. The same GLB hash does not identify a player.

From the root, [check the handoff](tools/acg-character/check_amemori_handoff.py) with `python -B tools/acg-character/check_amemori_handoff.py`. Add `--live` for HTTP checks. Pass specific rooms to narrow the check, for example `--live release 427 428`. No servers are started. Check [retained controls](docs/pipeline/characters/release828.md#storage) before using historical rooms. Superseded players, models and raw probes were pruned. The numbered study notes, room builders and fitting archives are local dependencies. A Git checkout alone cannot reproduce the live checks.

| Task | Start here | Boundary |
|---|---|---|
| Shoulder stripe and latest local cloth | [428](docs/pipeline/characters/cloth428.md) · [Room](http://127.0.0.1:19240/) · `python -B stage428.py` | Player `c3ebc5be`. Painted surface ridge reduced. Keep the white rim, forge folds, area and live timing open. |
| Cuff paint and walk/run transitions | [427](docs/pipeline/characters/cloth427.md) · [Room](http://127.0.0.1:19239/) · `python -B stage427.py` | Player `d0eb367a`. Use playing controls. Preserve continuous actor history. Area, swing and pacing regressed or remain open. |
| Material conservation | [426](docs/pipeline/characters/cloth426.md) · [Room](http://127.0.0.1:19238/) · `python -B stage426.py` | Player `ad55fc88`. Compare all paths, panels and contacts. Keep the [425](docs/pipeline/characters/cloth425.md) removal of forced elbow steering. |
| Legacy equipment rollback and posture reference | [Restored 416](docs/pipeline/characters/perf416.md) · [Room](http://127.0.0.1:19226/) · `python -B stage416.py` | Player `886a7b90`. The user rejected [418](docs/pipeline/characters/motion418.md) for backward arm bends. Keep it stopped. Exclude 417/417B and 418 corrections. Use for the rolled-back equipment line. The 428 gameplay branch has its own inputs. |
| Dynamic visual reference | [414](docs/pipeline/characters/perf414.md) · [Room](http://127.0.0.1:19224/) · `python -B stage414.py` | Player `9cdc5176`. Keep 414 as the quality comparison for the [415](docs/pipeline/characters/perf415.md) redesign and later cloth. It ran at 3.7383 FPS. |

Use the [live timing audit](.agents/skills/character-playback-audit/SKILL.md) for saved runs and new measurements. Stable 30 FPS with 30 current physics ticks/s at 1× and visual acceptance remain open. The [326 full survey](docs/pipeline/characters/cloth326.md) does not transfer to later players.

[Cut, drape and sleeve recovery](docs/pipeline/characters/motion-lessons.md#amemori-secondary-motion) covers 315 hardware, the 155 mining reference and older timing and rollback paths. Preserve [shared cloth](docs/pipeline/characters/shared-cloth.md) controls and stopped sweeps.

## Other character work

- **Independent art.** [Isolate and seal each study](docs/pipeline/characters/static-fitting.md#independent-art) before opening prior work.
- **Rendering reference.** [Paint Release, 2026-12-20](docs/pipeline/characters/static-fitting.md#character-rendering) supersedes the December 18 fitting. Run `python -B tools/acg-character/paint_release.py` before edits and `python -B tools/acg-character/check_astra33.py` before staging. Preserve both releases, pass40b, [Review28](docs/pipeline/characters/astra28.md), the hair stages, Review33 and the approved replay.
- **Roen and Yeh local Release, historical Amemori control.** [63c](docs/pipeline/characters/fit63.md) combines [62e](docs/pipeline/characters/fit62.md) with Yeh's open front. [Open Release 63c](http://127.0.0.1:18581/). Run `python -B tools/acg-character/fit_release.py --live` or use `--serve` to restart. For study evidence use `python -B tools/acg-character/verify_fit63.py`. Use `--live` for port 18580. The optional Yeh remount images and obsolete Roen and Yeh trial captures were removed during [Release cleanup](docs/pipeline/characters/fit63.md#local-storage). Roen was last checked in 62e. Recheck hanging items and harness contacts after garment changes.
- **Amemori body motion.** [Body 84](docs/pipeline/characters/body84.md) runs in the [dressed 83 room](http://127.0.0.1:18843/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit) on 82cpack. Run `python -B tools/acg-character/verify_body84.py`. Local player only. Keep joint folds separate from limb crossings. Preserve the complete default outfit. Transitions, props, clothing clearance and adoption remain open.
- **Collars and straps.** [Resume by role](docs/pipeline/characters/collar-handoff.md). Roen and Yeh use 81c and 81c3pack. Amemori uses 82c and 82cpack for the lower collar and shoulder release. Run `python -B tools/acg-character/check_collar_handoff.py`. These local players have sparse checks only. [80i](docs/pipeline/characters/fit80.md) is the earlier gait control. [75 and 76](docs/pipeline/characters/strap76.md) predate fixed garment fitting.
- **Historical sleeve and skirt sources.** The [72 and 73 notes](docs/pipeline/characters/motion-lessons.md) describe earlier fitting decisions. The old matrices and generated trial exports were pruned. Use 428 and the retained cloth controls for new tests.
- **Earlier clothing.** [69–71](docs/pipeline/characters/rain71.md) records the asymmetric closure correction in 71 and the full layer comparison in 70. Exclude sew67/68.
- **Amemori hair.** [64–66 corrections and replay](docs/pipeline/characters/hair66.md). For hair revisions use local study 66 on the 63c rig. Visual approval and motion remain open. Run `python -B tools/acg-character/verify_hair66.py` before staging.
- **Accessories.** [61d](docs/pipeline/characters/hang61.md) restores Roen's earcups. Yeh and Amemori have 61c samples. Review transferred contacts before adoption. [60d](docs/pipeline/characters/strap60.md) and [59f](docs/pipeline/characters/strap59.md) are historical pressure and smoothing controls.
- **Early sleeve and gait studies.** [Tailor 39–58](docs/pipeline/characters/motion-lessons.md#early-sleeve-controls) covers the accepted opening, swing, attachment failures and replay commands.
- **User corrections.** Keep Roen's neckline hollow. Yeh's blouse parts below the scarf knot, showing a narrow dark insert. End the blue trim on each front. Keep the cropped inner hem above the visible navel and stripes on moving trousers. Use soft webbing that follows the dressed torso through walk and run. Avoid rigid arcs, floating edges and wrinkle tracing. Remove straps with the pack. Preserve the skeleton. See [earlier corrections](docs/pipeline/characters/astra33.md#design-corrections).
- **Adopted assets.** [Resolve live Drive pointers, evidence and backups](docs/pipeline/characters/motion-lessons.md#restore-the-right-inputs). Separate editable adoption, viewer selection and game acceptance.
- **Historical motion.** [Motion 36](docs/pipeline/characters/motion36-release.md) was an earlier viewer Release. [Motion 39](docs/pipeline/characters/motion39.md#next-replays) controls [40 and 40b](docs/pipeline/characters/motion40.md).
