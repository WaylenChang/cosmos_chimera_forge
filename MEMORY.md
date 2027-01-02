# Character handoff

## Current review

Choose by role and task. An explicit revision takes priority. Review candidates and selected Releases have separate owners. Preserve existing selections, the original viewer origins and every compatible earlier correction.

| Task | Open first | Keep separate |
|---|---|---|
| Single-hand melee | [AF on 19831, controls and checks](docs/pipeline/characters/handoff-single.md#resume) · [Read-only audit](tools/acg-character/check_single_handoff.py) | AF is a review sibling built from AD. Preserve AD ground poses and the two aerial controls. AE flattened the strikes and exaggerated axis tilt. No adoption. |
| Two-handed melee | [19831 L, G–L evidence and replay links](docs/pipeline/characters/handoff-melee.md#resume) · [Read-only verification](tools/acg-character/check_melee_handoff.py) | L is the latest mannequin comparison across seven weapons. Keep J and F selectable. K is L's parent. Review [five retained strike rows and four support repairs](docs/pipeline/characters/handoff-melee.md#frame-decisions) before smoothing. |
| Earlier pole controls | [C and F family map](docs/pipeline/characters/handoff-poles.md#resume) · [Read-only verification](tools/acg-character/check_poles_handoff.py) | PF uses F for spear, banner, staff and scythe, C for both axes. Preserve the earlier comparisons. Reuse the review process without transferring greatsword performance. |
| Weapon prototypes and greatsword | [19830 archive, 19831 review and R10 evidence](docs/pipeline/characters/handoff-0101.md#resume-the-right-room) · [read-only check](tools/acg-character/check_greatsword_handoff.py) | Preserve the 828C performance for the greatsword. R9 is the comparison parent. R10 is a mannequin candidate. Keep the other weapon drafts and fitting Release separate. |
| Amemori C studies | [Branch map and corrected contact evidence](docs/pipeline/characters/amemori-portrait-abc.md) · [Offline resolver](tools/acg-character/check_amemori_study.py) | C150 combines C149 colors with C140 gear and C145 hands. Fresh full-skin checks cover C149 versus C150. C153 is the selected fitting Release. Keep 828C for combat. |
| Three-lead cast slots | [19866 review and slot decisions](docs/pipeline/characters/cast-1230.md#lead-decisions) | P2 is the cycle's initial slot. Yeh's motion choice differs from her static best. No adoption. |
| Earlier art stages | [19862 color](docs/pipeline/characters/portrait-1229.md) → [19863 P0](docs/pipeline/characters/structure-p0-1229.md) → [19864 P1](docs/pipeline/characters/portrait-p1-1229.md) → [19865 P2](docs/pipeline/characters/detail-p2-1229.md) | [19868 comparisons and archive recovery](docs/pipeline/characters/cast-1230.md#archive-viewer-and-p2-controls). The old working folders are partial. |
| Physical shape and grounding | [19861 calibrated body](docs/pipeline/characters/body-profile-1229.md) · [shared tracks and support chain](docs/pipeline/characters/gameplay-motion-plan.md#handoff) | Bare heights 163, 172 and 165 cm in Amemori, Roen, Yeh order. Weight and muscle are normalized inputs. Foot contact, slip and sustained performance remain open. |
| Roen and Yeh unarmed fitting | [19856 completed screen](docs/pipeline/characters/duo1230.md#terminal-results) · [19853 control](docs/pipeline/characters/duo1229.md) | Only 29 empty-hand actions. No timed window passed. Use the actual current model when transferring a repair. |
| Reference selection and 3D poses | [19829 Animation Lab](tools/character-room/animation-lab/README.md) · [preserve manual choices](.agents/skills/character-room-review/SKILL.md#animation-lab) | Separate browser marks, ranges and methods from recommendations and game clips. |

For consolidation use the [latest turn boundary](docs/pipeline/characters/handoff-single.md#coverage). Earlier reviews cover [two-handed melee](docs/pipeline/characters/handoff-melee.md#coverage), [C through F](docs/pipeline/characters/handoff-poles.md#coverage), [greatsword and lab](docs/pipeline/characters/handoff-0101.md#coverage), [cast and portrait studies](docs/pipeline/characters/handoff-1231.md) and [preceding work](docs/pipeline/characters/handoff-1230.md).

## Supporting cast

**The user paused the December 30 cycle.** [Current roster, rooms and receipts](docs/pipeline/characters/cast-1230.md#current-state) cover 52 of 80 roles. No active workers. Do not start the remaining 28 without an explicit continuation. Use the [coordinator skill](.agents/skills/character-studio-batch/SKILL.md) and [model delivery checks](.agents/skills/character-model-delivery/SKILL.md). The [December 28 rig queue](docs/pipeline/characters/studio-1228.md) closed independently. Its thirteen roles overlap the later roster.

## Selected Amemori fitting room

- **Amemori selected fitting Release.** [C153 and Drive receipts](docs/pipeline/characters/release-C153.md) · [Default fitting room and future revisions](http://127.0.0.1:19829/?lab) · Start with `python -B tools/acg-character/animation_lab.py`. Use `python -B tools/acg-character/amemori_release153.py --serve` for isolated checks on 20153 and `--live` to verify. [Hair and suspended trim](docs/pipeline/characters/release-C153.md#repair-history) require the matching player. Retain [C150](docs/pipeline/characters/release-C150.md) on 20150 for rollback. [828C](docs/pipeline/characters/release828.md) remains the combat and lab control. Use `amemori_release828.py` for it.
- **Earlier Amemori rollback.** [326](docs/pipeline/characters/release326.md) · [Open](http://127.0.0.1:19136/). Preserve the older [324F](docs/pipeline/characters/release324.md), [Paint 326](docs/pipeline/characters/paint326.md) and [cloth comparison](docs/pipeline/characters/cloth326.md). Keep rejected [325](docs/pipeline/characters/cut325.md) stopped.
- **Roen and Yeh Release.** [63c](docs/pipeline/characters/fit63.md) · [Open Release 63c](http://127.0.0.1:18581/) · `python -B tools/acg-character/fit_release.py --live`. Preserve [62e](docs/pipeline/characters/fit62.md) and check [Release cleanup](docs/pipeline/characters/fit63.md#local-storage) for archived inputs.

## Playable character motion

- **Amemori armed gameplay source** — [828C repeat playback and 827B sweep control](docs/pipeline/characters/equipped-lessons.md) · [Room](http://127.0.0.1:19747/) · [Weapon workflow](.agents/skills/equipped-motion-review/SKILL.md). Verify player, controls and model together. 827B shares the model. Keep contact, sustained 30 FPS, visual approval and Unity open.
- **Source and export** — [428 rig, 785 player and 786 library](docs/pipeline/characters/gameplay-motion-428.md#user-review-handoff). Keep the 218-take package separate from subsequent room models and game contracts. For other scenarios use the [motion workflow](.agents/skills/blender-game-motion-extended/SKILL.md#gameplay-motion).
- **Room and social layers** — [Actions and saved combos](.agents/skills/character-room-review/SKILL.md#actions-and-combos) · [811 expression study](docs/pipeline/characters/motion811.md). Check whether the requested stage serves shared or pinned controls.

## Amemori working copies

Use the [C153 release audit](tools/acg-character/check_trim_handoff.py) for the selected fitting. Use [live cloth and motion decisions](docs/pipeline/characters/live-cloth.md) for the comparison windows and [retained controls](docs/pipeline/characters/release828.md#storage) for retained inputs. Run the [offline check](tools/acg-character/check_amemori_handoff.py) with `python -B tools/acg-character/check_amemori_handoff.py`. Add `--live` only for running rooms. Use the [live timing audit](.agents/skills/character-playback-audit/SKILL.md) for performance claims.

- Cloth and transitions — [428](docs/pipeline/characters/cloth428.md) · [427](docs/pipeline/characters/cloth427.md) · [426](docs/pipeline/characters/cloth426.md) · [425](docs/pipeline/characters/cloth425.md). Use 428 for current cloth and 427 for transition comparisons.
- Legacy equipment — [Restored 416](docs/pipeline/characters/perf416.md). Keep 417, 417B and rejected [418](docs/pipeline/characters/motion418.md) stopped. The 428 gameplay branch is independent.
- Visual controls — [414](docs/pipeline/characters/perf414.md) · [415](docs/pipeline/characters/perf415.md) · [Cut, drape and sleeve recovery](docs/pipeline/characters/motion-lessons.md#amemori-secondary-motion) · [shared cloth](docs/pipeline/characters/shared-cloth.md).

## Other character work

- **User corrections.** Keep Roen's neckline hollow. Yeh's blouse parts below the scarf knot, showing a narrow dark insert. End the blue trim on each front. Keep the cropped inner hem above the visible navel and stripes on moving trousers. Use soft webbing that follows the dressed torso through walk and run. Avoid rigid arcs, floating edges and wrinkle tracing. Remove straps with the pack. Preserve the skeleton. See [earlier corrections](docs/pipeline/characters/astra33.md#design-corrections).
- **Adopted assets.** [Resolve live Drive pointers, evidence and backups](docs/pipeline/characters/motion-lessons.md#restore-the-right-inputs). Separate editable adoption, viewer selection and game acceptance.
- Art and paint — [Isolate and seal each study](docs/pipeline/characters/static-fitting.md#independent-art) · [Paint Release, 2026-12-20](docs/pipeline/characters/static-fitting.md#character-rendering) · [Review28](docs/pipeline/characters/astra28.md). Verify the requested study against its own inputs. Historical rebuilds may require archived dependencies.
- Collar, strap and body controls — [Resume by role](docs/pipeline/characters/collar-handoff.md) · [80i](docs/pipeline/characters/fit80.md) · [75 and 76](docs/pipeline/characters/strap76.md) · [Body 84](docs/pipeline/characters/body84.md).
- Garment and accessory history — [72 and 73 notes](docs/pipeline/characters/motion-lessons.md) · [69–71](docs/pipeline/characters/rain71.md) · [64–66 corrections and replay](docs/pipeline/characters/hair66.md) · [61d](docs/pipeline/characters/hang61.md) · [60d](docs/pipeline/characters/strap60.md) · [59f](docs/pipeline/characters/strap59.md) · [Tailor 39–58](docs/pipeline/characters/motion-lessons.md#early-sleeve-controls).
- Historical motion — [Motion 36](docs/pipeline/characters/motion36-release.md) · [Motion 39](docs/pipeline/characters/motion39.md#next-replays) · [40 and 40b](docs/pipeline/characters/motion40.md).
