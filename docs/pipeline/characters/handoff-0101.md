# Combat handoff, January 1, 2027

## Resume the right room

| Work | Entry and owner | Boundary |
|---|---|---|
| Fitting, video selections and playable duel | [19829 lab](http://127.0.0.1:19829/?lab) · [launcher and prerequisites](../../../tools/character-room/animation-lab/README.md) | The [C150](release-C150.md) input and AG-03 now support [C153](release-C153.md). Keep [828C](release828.md) for the combat performance. The browser duel is a separate prototype. |
| Original mannequin banks | [19830](http://127.0.0.1:19830/) · `.local/sparring-0101` | Earlier A/B reuse existing motion. Preserve both banks. |
| Rebuilt weapon families | [19831 comparison](http://127.0.0.1:19831/compare) · [replay and prerequisites](../../../tools/character-room/animation-lab/sparring/rebuild/README.md) | The 40 configurations include unarmed and handed variants. Six combat and three support slots per configuration give 360 takes per original rebuild bank. Later sword revisions overlay one weapon. |
| Greatsword continuation | [R9 and R10](http://127.0.0.1:19831/compare?weapon=sword_2h&view=landing&role=atk_jump&queue=atk_jump_right,atk_sweep_r&repeat=0&rate=0.25) · [solo recovery](http://127.0.0.1:19831/compare?weapon=sword_2h&view=landing&role=atk_jump&repeat=0&preset=face&focus=feet&frame=193) · [R10 sparring](http://127.0.0.1:19831/?weapon=sword_2h&version=R10) | R10 is a 53-joint review candidate. Preserve the R9 parent, original 828C performance and earlier comparisons. No production or Unity adoption. |

Run from the repository root. Use `python -B tools/acg-character/check_greatsword_handoff.py` offline. Add `--live` only for the running 19831 room. The [checker](../../../tools/acg-character/check_greatsword_handoff.py) reads the local GLBs, catalog, test receipts, comparison CSV, demo reel and ZIP. It checks stored results and optionally served bytes. Use the [R10 rebuild instructions](../../../tools/character-room/animation-lab/sparring/rebuild/landing10.md#rebuild) for fresh measurements. Use `python -B tools/acg-character/test_greatsword_handoff.py` for [synthetic regression tests](../../../tools/acg-character/test_greatsword_handoff.py) without local assets or a room.

For an on-time queue, resolve names and cut ticks directly from the bank. The route `atk_sweep_r` maps to the internal slot `attack`, and `atk_dash` maps to `follow`. The following example should show 228/69 and 214/101 for departure/resume. Preserve R10 and create a sibling for further edits.

```text
python -B tools/acg-character/check_greatsword_handoff.py --route atk_jump atk_jump_right atk_sweep_r
```

The source directory is `tools/character-room/animation-lab/sparring/rebuild`. Treat the [pin](../../../tools/acg-character/check_greatsword_handoff.py) as the retained R10 identity. For an intentional rebuild verify the new artifact independently before supplying `--expected`. Never take the expected digest from the bank being checked. The working bank is `.local/rebuild40/B/sword_2h_r10.glb`. Review files are in `.local/rebuild40/greatsword`, including `greatsword-R10.zip`, `r10-validation.json`, `r10-player.json` and `r10-stance.csv`. Verify local inputs before resuming on another machine. Generated banks, reference caches, the test profile and private selections are outside Git. The ZIP alone lacks earlier banks and lab dependencies. Reuse the existing room and dedicated browser. Start `sibling.py` only on a free 19831 with the required local assets. No fitting-room restart is needed.

## Which source wins

- For a fresh remake, apply [Method A then B](../../../.agents/skills/blender-anime-character/references/motion-source-coverage.md#choose-inputs). The early mannequin reused tracks. The rebuilt families used KayKit 1.1 native 3D tracks with authored grip and prop motion. Inspect `sources.json`, `mapping.json`, donor clips, the old bank and both new takes. The comparison video's role may be reference only. Keep [five specialty gaps and actor briefs](../../../tools/character-room/animation-lab/sparring/rebuild/reference-gaps.md) open until qualified.
- In the earlier eight video trials the jump knee improved, the bow retained foot errors, the catch missed hand height and a side hold regressed. Keep stronger A phases. Stop low-yield reconstruction and list missing views. The lab's A–F estimators are independent of the two authoring stages.
- The later greatsword instruction selects **828C movement and timing**. Retain specific improvements from the remake. In the early family A/B, a programmed sword curve drove both arms through IK. The grip targets passed while the guard and hilt crossed the arms. R2 corrected the arc. R3 restored the requested performance. R4 coupled the whole body but left the support palm reversed. R5 corrected roll, finger closure and elbow direction. Review [R4 and R5](http://127.0.0.1:19831/compare?weapon=sword_2h&view=grip&role=attack&focus=hilt&frame=140) before editing the hand.
- [R6](../../../tools/character-room/animation-lab/sparring/rebuild/armed6.md) maps all 40 greatsword IDs, including 19 attacks. These counts differ from the 40 family configurations. [R7](../../../tools/character-room/animation-lab/sparring/rebuild/flow7.md) added 14 stance transfers and loaded recoveries. [R8](../../../tools/character-room/animation-lab/sparring/rebuild/drive8.md#playback-contract) routes 361 attack orders through 289 connectors plus moving spin phases. [R9](../../../tools/character-room/animation-lab/sparring/rebuild/stance9.md) introduced planted support and weight transfer. [R10](../../../tools/character-room/animation-lab/sparring/rebuild/landing10.md) refines takeoff, landing and transfer. Follow the [heavy-weapon workflow](../../../.agents/skills/equipped-motion-review/references/heavy-combat.md).

## R10 evidence and exceptions

The regression covers 19 attacks, four traversal jumps and 289 connectors, totaling 56,496 key and midpoint poses. Public playback and route planning cover separate sets. Offsets are metres, Y up and Z forward. The projection assumes a 54 kg body and a distributed 4.2 kg sword. The mannequin screen leaves final skin, clothing, gear, live physics, damage windows, input handling and Unity open.

| Failure | Correction and regression |
|---|---|
| Right jump turned before push-off. The forward strike bottomed out with the soles still airborne. | Release yaw in flight. At 120 Hz both leave after tick 96. The forward strike lands at ticks 174 and 176. Hips drop from 679 to 515 mm by tick 193. Check both knees and delayed chest response. |
| Locking every foot equally caused arm or boot contact. A locked return could unload the wrong leg. | Anchor the right roll at the tucked knee. Release the crossing boot in spin. The solo forward strike transfers weight before lifts at 250 and 278. The queued exit at 228 bypasses that tail. Check both paths. |
| A clean native result concealed a sliding half-step. The first corrected export repeated the previous digest. | Finish placement before touchdown, hold through toe-off, and check local interpolation. Preserve knee bend for consecutive sweeps. Reopen every changed bank, verify intended changes, then compare audit, loaded player, duel and packaged bytes. Equal hashes across a stale set cannot prove a change. |
| Improved averages hid small regressions. | At 240 Hz mean cumulative contact travel per clip fell from 108.306 to 7.771 mm for eight jumps and from 9.912 to 6.497 mm for connectors. Roll and left sweep into sneak rise increased by 0.0873 and 0.1401 mm. Track these separately. Report original-mask, actual-contact and peak results with sample rate. |

Keep lab filters separate from extraction eligibility. The C150 recovery found 130 video assignments across 89 actions and seven explicit ranges in the original in-app profile. No saved skeleton selection or preferred video was recovered. Preserve later edits. The reviewed 183-of-200 list hid nine assignments on excluded films. Keep the original files and marks, sort missing dates as unknown, and recheck the continuous full-body interval before extraction.

## Coverage

The [inventory](../../../tools/acg-character/handoff_threads.py) covered three user threads with no unreadable logs after the [previous checkpoint](handoff-1231.md#coverage). Reproduce with `--since 2026-12-31T14:56:11.956Z --through 2027-01-01T10:07:13.700Z`. This includes the resumed C150 integration and Drive release, lab migration and duel, and weapon work through R10 plus this consolidation request. Keep the cast pause in force.

For the next review run the following from the project root. The inventory resolves this turn's actual UTC completion, excludes that boundary and includes resumed work and later receipts. If completion is missing, verify the thread with `--boundaries` before selecting a cutoff.

```text
python -B tools/acg-character/handoff_threads.py --after-turn 01a2cd14-6fe9-7d32-b9e1-9dd0cf47d2b8 01a2d0b7-c12f-7580-ac39-fb260bbeab3a --boundaries
```
