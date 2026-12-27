# Character handoff

## Playable character motion

Follow the [current AGC / ACG plan and next test](docs/pipeline/characters/gameplay-motion-plan.md#handoff). Preserve earlier compatible decisions across revisions. A newer experiment changes only its documented scope.

- **Amemori armed gameplay study** — [815F and 814D control](docs/pipeline/characters/equipped-lessons.md) · [Room](http://127.0.0.1:19672/) · [Weapon workflow](.agents/skills/equipped-motion-review/SKILL.md). Keep continuous playback, contact, visual and Unity approval open.
- **Source and export** — [428 rig, 785 player and 786 library](docs/pipeline/characters/gameplay-motion-428.md#user-review-handoff). Keep the 218-take package separate from subsequent room models and game contracts. For other scenarios use the [motion workflow](.agents/skills/blender-game-motion-extended/SKILL.md#gameplay-motion).
- **Room and social layers** — [Actions and saved combos](.agents/skills/character-room-review/SKILL.md#actions-and-combos) · [811 expression study](docs/pipeline/characters/motion811.md). Check whether the requested stage serves shared or pinned controls.

## Selected Amemori fitting room

- **Amemori selected local Release.** [326](docs/pipeline/characters/release326.md) · [Open](http://127.0.0.1:19136/) · Verify with `python -B tools/acg-character/amemori_release.py --live` or restart with `--serve`. The user selected [Paint 326](docs/pipeline/characters/paint326.md) after the [full cloth comparison](docs/pipeline/characters/cloth326.md). Keep the player and model together. 327 remains experimental. Keep visible defects open.
- **Amemori Release rollback.** [324F](docs/pipeline/characters/release324.md) · [Open](http://127.0.0.1:19133/) · Use `python -B tools/acg-character/amemori324.py --live`. Preserve the original [326 study](http://127.0.0.1:19134/). Keep the rejected [325](docs/pipeline/characters/cut325.md) sweep stopped.

## Amemori working copies

Use [live cloth and motion decisions](docs/pipeline/characters/live-cloth.md) for the December 25–26 evidence, failed trials and regression windows. An explicit version takes priority. Run the listed verifier from `tools/acg-character` before editing. The same GLB hash does not identify a player.

From the root, [check the handoff](tools/acg-character/check_amemori_handoff.py) with `python -B tools/acg-character/check_amemori_handoff.py`. Add `--live` for HTTP checks. Pass specific rooms to narrow the check, for example `--live release 427 428`. No servers are started. The numbered study notes, room builders and fitting archives are local dependencies. A Git checkout alone cannot reproduce the live checks.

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
- **Roen and Yeh local Release, historical Amemori control.** [63c](docs/pipeline/characters/fit63.md) combines [62e](docs/pipeline/characters/fit62.md) with Yeh's open front. [Open Release 63c](http://127.0.0.1:18581/). Run `python -B tools/acg-character/fit_release.py --live` or use `--serve` to restart. For study evidence use `python -B tools/acg-character/verify_fit63.py`. Use `--live` for port 18580 or `--replay hang61fit63_check1` for the recorded Yeh pack remount. Roen was last checked in 62e. Recheck hanging items and harness contacts after garment changes.
- **Accessories.** [61d](docs/pipeline/characters/hang61.md) restores Roen's earcups. Yeh and Amemori have 61c samples. Review transferred contacts before adoption. Use [60d](docs/pipeline/characters/strap60.md) for strap evidence and [59f](docs/pipeline/characters/strap59.md) for the smooth support control.
- **Early sleeve and gait studies.** [Tailor 39–58](docs/pipeline/characters/motion-lessons.md#early-sleeve-controls) covers the accepted opening, swing, attachment failures and replay commands.
- **User corrections.** Keep Roen's neckline hollow. Yeh's blouse parts below the scarf knot, showing a narrow dark insert. End the blue trim on each front. Keep the cropped inner hem above the visible navel and stripes on moving trousers. Seat smooth straps on clothing beneath hood or collar without tracing wrinkles. Unload straps with the pack. Preserve the skeleton. See [earlier corrections](docs/pipeline/characters/astra33.md#design-corrections).
- **Adopted assets.** [Resolve live Drive pointers, evidence and backups](docs/pipeline/characters/motion-lessons.md#restore-the-right-inputs). Separate editable adoption, viewer selection and game acceptance.
- **Historical motion.** [Motion 36](docs/pipeline/characters/motion36-release.md) was an earlier viewer Release. [Motion 39](docs/pipeline/characters/motion39.md#next-replays) controls [40 and 40b](docs/pipeline/characters/motion40.md).
