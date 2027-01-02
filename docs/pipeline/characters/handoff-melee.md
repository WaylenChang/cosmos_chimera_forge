# Two-handed melee review, January 2, 2027

## Resume

**L, revision 25, is the latest local mannequin comparison on 19831.** Keep F and J selectable as requested. Keep K for the immediate comparison. The [original 828C performance, R10](handoff-0101.md#resume-the-right-room), [two C axes and four F controls](handoff-poles.md#resume) remain independent. Preserve 19829 marks and trims, the 19830 archive, the [current fitting selection](../../../MEMORY.md#selected-amemori-fitting-room), player saves and cast pause. No game or fitting adoption.

Run the [read-only check](../../../tools/acg-character/check_melee_handoff.py) from the project root with Python 3.11 or later. Add options independently as their prerequisites become available. The [synthetic tests](../../../tools/acg-character/test_melee_handoff.py) work without either.

```text
python -B tools/acg-character/check_melee_handoff.py
python -B tools/acg-character/check_melee_handoff.py --inputs --live --poses
python -B tools/acg-character/test_melee_handoff.py
```

The default checks the archives, maps mounted L action IDs, verifies every connector against the first and last accents, reconstructs J/K flags and shoe travel from frame tables and checks playback receipts. It does not launch Chrome or recompute collisions.

- `--inputs` checks the earlier pole donor and tracking cache. `--live` compares served bytes with retained files.
- `--poses` needs the original rig environment, NumPy, SciPy, `.local/sparring-0101` and `.local/rebuild40/sources`. It reopens the seven L series and checks every native body and prop pose against the actual start, both loops and finish. All seven matched. Apply the animated parent transform before subtracting world travel. Raw sword hip coordinates differ by up to 64 mm on one axis after simple offset subtraction.

| Compare | Entry |
|---|---|
| F and G | [Spear film](http://127.0.0.1:19831/compare?view=sourceG&weapon=spear_2h&role=atk_front&film=refn53&sync=event&rate=0.5) · `draftG` compares F/O and `craftG` compares O/G |
| F and L, four long weapons | [Film](http://127.0.0.1:19831/compare?view=sourceL&weapon=spear_2h&role=atk_front&film=refn53&sync=event&rate=0.5) · [Input rig](http://127.0.0.1:19831/compare?view=sourceL&weapon=staff_2h&role=atk_whirlwind&rig=1) |
| Earlier queues | `linkH` compares standalone G/C/R10 with queued H. `linkI`, `linkJ`, `linkK` and `linkL` compare adjacent queued banks. [J/K scythe roll into rise](http://127.0.0.1:19831/compare?view=linkK&weapon=scythe&role=atk_roll_right&queue=atk_rise&frame=270&repeat=0&focus=feet) |
| K and L | [Hammer roll at 204](http://127.0.0.1:19831/compare?view=linkL&weapon=axe_hammer_2h&role=atk_roll_left&repeat=0&rate=0.5&frame=204) · [Staff release](http://127.0.0.1:19831/compare?view=linkL&weapon=staff_2h&role=atk_whirlwind_start&queue=atk_whirlwind_loop,atk_whirlwind_loop&repeat=0) · [Scythe into dash](http://127.0.0.1:19831/compare?view=linkL&weapon=scythe&role=atk_reap&queue=atk_whirlwind,atk_dash&repeat=0) |
| Duel | [J](http://127.0.0.1:19831/?weapon=staff_2h&opponent=scythe&version=PJ) · [L mirror parry](http://127.0.0.1:19831/?weapon=sword_2h&opponent=sword_2h&version=PL&policy=counter&at=contact) |

Local evidence below is relative to `.local/rebuild40/poles/`. Open `J/index.html` for the catalog, `K/index.html` for 36 cases and `L/index.html` for nine follow-up checks. Reuse the dedicated browser on 19383. Check [room dependencies](../../../tools/character-room/animation-lab/sparring/rebuild/README.md#choose-the-baseline) before any restart.

## What changed and why

The user required fresh long-weapon inputs, weapon-specific mechanics and broad review beyond the examples. Preserve natural attack range and momentum. A timely queue redirects the previous follow-through. Only missing or late input gets full recovery. Apply the [frame review](../../../.agents/skills/equipped-motion-review/references/frame-review.md) before suppressing an impulse.

- **[O and G](../../../tools/character-room/animation-lab/sparring/rebuild/G/README.md#input-inventory-and-exclusions)** used D's dispatch and clocks. The playable O draft and G refinement use new pose layers. Mirrored 0 A.D. pike channels support spear and banner. The flag attack contained a carnyx action. Only the standard idle and jog contributed stance cues. Keep the Wildfire Games attribution and CC BY-SA 3.0 restrictions with the local adaptations. Mesh2Motion CC0 martial, staff, hook and limited harvest layers support the light weapons. The scythe edge and pull are authored. Exclude the shield, single-hand and sword-with-hammer substitutes. Keep gated or occluded footage as leads. No external distribution clearance.
- **Film provenance** remains in `J/sources.csv` by weapon, ID, source hashes, clocks, accepted range and gap. Of 155 actions, 79 have partial estimates, 13 reference only, four composites and 59 missing film intervals. The 96 decoded seeks include references and composites. Staff sweep frames 4–8 show load only, jump 20–29 elevation only. Exclude the hand swap, turn and landing. Scythe high guard uses an analogous implement with frame 52 interpolated. H–L add authored refinements. No new film drives them. G's public shoe mean improved but 359 connectors worsened by over 1 mm and mean peak wrist bend rose.
- **[H](../../../tools/character-room/animation-lab/sparring/rebuild/H/README.md#what-changed)** brought in each axe from C and the sword from R10. Retain their ancestry. Whole flurries previously entered near the finish. Staff head speed jumped from about 8 to 52 to 6 m/s. Rebuild the [phase sequence](../../../.agents/skills/equipped-motion-review/references/heavy-combat.md#sustained-attacks) from start, two moving loops and one finish. Test both automatic release and nine visual accents into dash. Keep damage unchanged. Preserve R10's corrected movement timing. Reusing the generic prefix caused a jump. Staff entry timing needed a separate chest clearance check. H retained 365 affected samples.
- **[I](../../../tools/character-room/animation-lab/sparring/rebuild/I/README.md#direction-and-actual-inputs)** corrected narrow lateral jump attacks and a spear already retracting at the marker. Drive from the rear shoulder and butt hand through contact. Use a sliding guide, longer banner brace, oblique axe pull and delayed hammer drop. The axes retain historical shared poses. No new sword donor. Public contact samples dropped from 211 to 105 while connector contacts rose from 154 to 232. I retained 337 affected samples in 46 clips. A 285.1 ms callback gap under contention did not recur on isolated replay. Keep both traces.
- **[J](../../../tools/character-room/animation-lab/sparring/rebuild/J/README.md#mechanical-changes)** moved the butt around the forearm, fed the shaft through the grip during rolls and repaired the hammer's shared 84-tick back-roll prefix. Wrist-only correction brought the shaft back through the arm. Reject larger spear winds that hit the torso. Check right shoe load around ticks 52.5–70.5 before the roll. Sword finish peak velocity change fell from 19.98 to 11.58 m/s at a 0.054 mm increase in arm high-frequency RMS. Sampled crossings reached zero. J still had 32 arm flags and four queued slips over 1 mm worse than H.

## Frame decisions

**[K](../../../tools/character-room/animation-lab/sparring/rebuild/K/README.md#inputs-and-decisions)** used the arm tag in `J/review.csv` including the mixed row, plus `J/remaining-vs-H.csv`. Keep both compatibility aliases and duplicated movement entries. The 36 cases cover 17,956 native and half-step rows in `K/frame-samples.csv`. Inspect `K/peaks.csv` for 63 original groups and `K/review.csv` for linked frames. K edited 28 arm rows and four support branches. Of 32 arm rows, 25 cleared the original screen, five retained strike or brake peaks and two required further review. Seven small support regressions during arm repair needed a second foot pass.

| Branch | H / J / K cumulative mm | K on J support |
|---|---|---|
| Scythe right roll to rise | 2.145 / 4.800 / 2.023 | 2.023 |
| Scythe right roll to sneak rise | 2.120 / 3.157 / 1.359 | 1.217 |
| Axe sweep to whole or start, two routes | 4.439 / 5.789 / 3.170 | 3.170 |

No original loaded interval was lost. The sneak rise added one. L preserves K shoe travel. Keep the earlier spear roll sole minimum of −0.440 mm visible. Inspect the sword sweep into right jump (21.290 mm cumulative) separately. Its in-place run, walk and sneak need engine travel before interpreting drift.

**[L](../../../tools/character-room/animation-lab/sparring/rebuild/L/README.md#motion)** changes six public outputs. Four long-weapon pose streams stay identical to K. See `L/locked.json`, `L/frame-samples.csv`, `L/all-clips.csv` and `L/arm-screen.csv`.

- Cases 22 and 32 were resolved by timing. Hammer left roll peak arm difference dropped from 19.214 to 13.015 mm with speed peak at 207 and contact at 209 preserved. The sword parry reversal at 48 precedes blade contact. Blend world and chest fits at 42–54 and keep 55 onward. Peak difference fell from 14.708 to 9.152 mm.
- Redistribute wrist twist on both axe front IDs and the hammer left jump. The early sword back-roll correction reduced tip velocity change at 26 from 9.054 to 4.297 m/s. Peak roll speed rose 0.047 m/s. The largest elbow turn increase was 0.00012 degrees or less.
- Retain hammer jump 143, sword pursuit 128, back-roll hit 205 and the same sword finish at composite 511 and standalone 79. These five flagged rows represent four coordinated events. Keep the 14 mm screen unchanged.
- The [mirror parry](../../../tools/character-room/animation-lab/sparring/rebuild/L/README.md#duel) checks two 116-triangle blades. At close and default distance the decision at 57.6 precedes first sampled contact at 58.5. Delay only the successful visual hold and spark by 7.5 ms. Keep the 100 ms duration. All 16 K/L outcome pairs agree, including the grazing miss at +0.45 m. Other opponents remain open.

## Recovery and limits

- Preserve `.local/rebuild40/B`, all drafts including M, N and O, the [rebuild tree](../../../tools/character-room/animation-lab/sparring/rebuild/README.md), local data, archives and each successor's `before` snapshot. Check occupancy before creating a sibling. Old player patches, pack and build commands write their own stage. Historical menu bytes differ from the live menu. Never repack an earlier comparison to fix a hash mismatch.
- G and J loaded older functions with matching names. Isolate imports and qualify the solver. K encountered shared glTF storage, a shadowed clone variable and two altered sword entry samples. Separate edited storage and lock both sides of the cut. L initially moved a palm without its fingers. Preserve descendant transforms before comparing constant channels.
- For long builds verify a detached supervisor, interruption watcher, failure self-test and updating [status](http://127.0.0.1:19831/status). Report failures promptly. Retained `alert.txt` files describe earlier attempts. Match stage, time, terminal log, bank hash and later receipts before diagnosing a current failure. Resume the failed step from verified bytes after checking surviving workers.
- L covers 277 public clips, 2,134 connectors and 74 stance transfers. The 10,971 ordered public pairs include 2,650 attack queue cases, 28 of them direct phase joins. In L's inherited `paths.csv` column names, `jEdge` means K and `kEdge` means L. Zero sampled prop crossings across 469,559 native and interpolated poses covers the tested mannequin proxies only. Maximum half-step grip error was 1.891 mm rounded up. Check remaining support, fingers, full skin, gear, cloth, opponents, unsampled contact, sustained rendering and physics separately. Gravity and inertia were estimated. Full-body film coverage, visual approval and Unity acceptance remain open.

## Coverage

The [previous review](handoff-poles.md#coverage) ended at 2027-01-01T15:22:05.355Z. The parent contains the request and the delegated thread contains the work. All three segments across both project threads were readable. The review covers the delegation, six completed work turns and the request for this consolidation. Reproduce the window with the [inventory](../../../tools/acg-character/handoff_threads.py).

```text
python -B tools/acg-character/handoff_threads.py --after-turn 01a2d0c3-2af2-75b3-95e7-120cead26036 01a2d1cc-8b00-71e2-b034-ec88f68ce6d4 --through 2027-01-02T05:55:58.970Z --boundaries --starts
```

For the next review use this turn's unique completion. A start ID identifies the turn but cannot replace its completion timestamp.

```text
python -B tools/acg-character/handoff_threads.py --after-turn 01a2d1ed-48e6-7402-9a73-7e5b66ae594b 01a2d4f8-182c-7673-912b-ca63fd474c6f --boundaries --starts
```
