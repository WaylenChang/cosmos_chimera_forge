# Static art and fitting prototypes

## Independent art

The coordinator locates original front, three-quarter, side and back sheets through the Drive character handoff index. Record input hashes. Use a fresh directory per role and revision. For delegated work use a fresh context per character with no prior art context. Supply only the approved sheets and creative brief. Exclude key art, prior models, scripts, screenshots, measurements, previous prompts, style presets and production recipes.

Prioritize static fidelity. Inspect the face, expression, hair silhouette, garment construction, materials and accessories from multiple angles. Leave implementation choices open. Reopen the GLB, inspect geometry and record editable BLEND, GLB, beauty, detail and multi-angle outputs. Seal at least the BLEND, GLB and beauty image with SHA-256 before accessing the old version. Never overwrite a sealed study to rebuild it.

Before assignment, the coordinator records identifying cues and uncertainties from the approved sheets in the review notes. After sealing, use the [sheet review](../../../.agents/skills/blender-anime-character/references/sheet-review.md) to compare this delivery with those sheets. Keep diagnostics outside the seal. Keep the research examples, tooling and measurements out of independent briefs. A static review grants no authority to open a previous version or begin rig transfer.

When comparison is authorized, verify the adopted main GLB against its Drive pointer. Compare normalized full height, rest pose, camera, light and exposure. Separate studio effects from portable materials. Keep the comparison read-only. Record tradeoffs per character. A successful study alone cannot establish the cause of an improvement.

## Local studies

The ignored study root is `Art/_incoming/astraArt18/`. Each role owns `refs/`, `final.blend`, `final.glb` and renders. The adjacent role seal covers the BLEND, GLB and beauty image. Keep derivatives under `fitting/`. The 2026-12-18 static comparison used historical Motion 26 for Roen and Yeh and December 15 Profile for Amemori. Recheck [live adoption](motion-lessons.md#restore-the-right-inputs) for any new comparison.

Start with the [audit skill](../../../.agents/skills/astra-fitting-audit/SKILL.md). The [historical Profile hashes](astra18-evidence.json) record bytes observed during consolidation. They cannot establish capture-time provenance or recover missing files. If Art is absent, recover the matching inputs, donor receipt, motion library and room dependencies. Preserve intermediates consumed by pass37, pass39 and pass40b. Keep unverified files.

## Retained inputs and cleanup

December 20 cleanup records live in `Art/_incoming/release-room/cleanup-20261220`. Preserve this folder and the pass40b candidate GLBs together. From the project root run `python -B Art/_incoming/release-room/cleanup-20261220/restore.py` to verify all 14 model reconstructions. Append an empty destination directory to extract under its `current/` tree. Use these inputs in separate copies for historical passes 28, 29, 30, 37, 38 and 40 or metric exports. Restore the relevant inputs before starting historical rooms 18336–18338 or 18340. The live Paint Release needs no extraction.

- Extract `hair-probes.zip` into an empty staging folder for Review29/30 raw hair checks. Compare against `outputs.json`. Review33 retains the full control for the disposable handoff test. The Release comparison harness reads models directly from the selected Release.
- Review26–32 GLBs are identical read-only NTFS hard links within the historical archive. Never clear their read-only attributes or edit them in place. Copy to independent files before experimentation. Review33, the approved replay and the Paint Release remain separate.

Keep the sealed `astra_art` studies, 40b donor and the pass30, pass37–40 inputs and captures used by the 40b rebuild and review. The Yeh main and LOD1 inputs match the recorded pass37→38→39→40→40b hashes; see `Art/_incoming/release-room/audit-yeh-rebuild-chain.json`. The pass30→37 source path is recorded but its input hash was not recorded in the pass37 output. Keep the pre-neck and pre-digit comparison records. The local Release viewer uses the [resource manifest](../../../tools/character-room/release-resources.json).

Superseded candidate GLBs and trial geometry were removed while their editable sources, scripts, diagnostics and reports were retained. Their exact historical output bytes are not locally reproducible until verified; regenerate trials in a separate staging copy and treat them as new evidence. The `Art/_incoming/release-room/cleanup-*.json` receipts identify removed paths, hashes and retained or downloadable sources. Old Roen and Yeh baseline BLEND files and the Motion 36 ZIP can be restored from the Drive IDs in those receipts; the Amemori baseline has a matching local copy.

The 40b recorded dependency audit found all 73 files present, with four shared viewer files changed since the recorded run. See `Art/_incoming/release-room/audit-40b-dependencies.json`; preserve the distinction between recorded evidence and current playback.

## Character rendering

Use the [63c local Release](fit63.md) for fitting. Keep the December 20, 2026 Paint Release as the rendering reference for all future character beauty renders and room previews. Keep approved outfit design, hairstyle, proportions and palette. Use Arcane-inspired sculpted values, directional highlights and restrained brushwork on hair and clothing. Use Genshin Impact-inspired clean cel shading on faces and bodies. Share one light direction. Avoid strong complementary contrasts. Reserve small contrasting accents for characters with an established changeable personality. Keep diagnostic views and original references available.

The user selected Roen, Yeh and Amemori in [Review33](astra33.md) with the [paint shader](../../../tools/character-room/paint-preview.js). For a new rig, verify face, body, hair and wardrobe assignments before adapting the shader. Keep independent studies isolated and apply the rendering brief without exposing prior assets.

- [Open the historical Paint reference](http://127.0.0.1:18375/). Verify with `python -B tools/acg-character/paint_release.py`. When offline, add `--serve` to materialize a missing release and launch it. The [pin](paint-release.json) covers three GLBs, the approved preview script and its relabeled Release. Keep `release-paint-20261220` and `replay33-ink` read-only under the fitting root. Stage changes separately.
- All 24 comparison images matched the approved preview byte for byte across both outfits, three roles, portrait, full body, rear and pack-off rear. Local evidence is in `paint-release-check`. This selection covers local rendering and fitting. Drive adoption, exported shaders and Unity validation remain separate.

For local clothing studies resolve the pose in [MEMORY.md](../../../MEMORY.md). Use the [idle replay](tailor44.md#replay) for sleeve studies and the [historical inspector](tailor35.md) for full runs 34 and 35.

## Open replays

The measurements and reproduction commands below describe the December 18 Release. Use [Review33](astra33.md) for the pre-paint control history, [Review28](astra28.md) for historical repairs, [Review25](astra25.md) for garment inputs and [review22](astra22.md) for the single-surface migration. Keep the Release tree read-only. Stage legacy writers in a separate checkout with copied inputs.

The user selected the local fitting revision as Release on 2026-12-18; Drive adoption and Unity acceptance remain separate. The Release room reads [its resource manifest](../../../tools/character-room/release-resources.json) and the local copies under `Art/_incoming/release-room/`. The room offers this Release and the retained 40b models; 40b playback uses its own correction layers. Historical room routing remains separate. The previous evidence receipt records the earlier `tools/static_room.py` and `studio.js`; their hashes intentionally differ after the room relocation and Release label update. Run `python -B tools/acg-character/check_fitting_release.py` from the root to check model consistency and the selected Release, viewer and 40b files against the [post-cleanup receipt](fitting-release-evidence.json). The [earlier 40b receipt](astra40b-evidence.json) remains unchanged; `check_astra40b.py --candidate` checks internal consistency without comparing historical hashes. Neither receipt proves which code ran at capture or certifies visual quality. Preserve each when recording a successor.

Each role has 158 game actions, 5,748 uncovered samples at 30 Hz and 2,432 dressed poses at 12 Hz including endpoints. Open `fitting/articulation.html`, `body-review.html` and `wardrobe-motion.html` together. Compare each row with its own control under the study root.

| Role | Control | Skin hits | Layer hits | Garment peak | Neck region peak |
|---|---|---:|---:|---|---|
| Roen | pre-roen-neck | 777 to 875 | 3178 to 2794 | 2.48x Hem.001, getup 0.417 s | 1.402x block 0.367 s |
| Yeh | pre-digit40b | 1193 to 1316 | 4704 to 4719 | 2.87x Piping.001, pet_s 1.500 s | 1.616x roll_dodge 0.367 s |
| Amemori | pre-digit40b | 1665 to 1681 | 8796 to 8776 | 2.76x Knife pleat.031, getup 0.417 s | 1.621x roll_dodge 0.367 s |

Roen's chin-to-surface gap at 105 mm from center fell from 79.0 to 55.5 mm. His neck-region peak increased from 1.333x to 1.402x on the upper back. Sampling changed with topology. Six garment groups had no sampled face incursions in the last ring test. Inspect hidden skin, hair, contacts, mixed outfits, morph extremes, interruptions, both LODs where available and Unity separately. Check the prior hip concerns in getup at 0.63 s and defeated at 0.43 s.

Each export has 50 directly weighted joints, three additional ancestors, seven sockets and 216 without a skin path. All 30 digit joints are weighted. Individual tips exceeded 0.1 mm palm-relative range in 144 to 158 actions across the two skins. Inspect toe, arm, leg, hair and garment helpers before claiming donor equivalence. See [failure cases](astra40b-lessons.md).

## Local reproduction

The local 40b fitting candidate uses the 276-joint Amemori main GLB in `Art/_incoming/current/pass40b/amemori_sumiha/candidate/`. Keep the donor hash check in the builder. Each role uses all 158 chr_ actions with their synchronized helper tracks. The five other donor takes are outside the game inventory. Roen's ten ACCAD overrides remain in the earlier backup at `Art/_incoming/astraArt18/pre40b-fit/fitting/`. Do not mix their pose buffers with this run. The 40b buffer stores 276 unpadded matrices plus six drape values per sample.

Preserve the recipient meshes and adjust the bind centers. Roen uses separate lower-neck and jaw gradients. One shoulder station per side contributes directly to the fitted skin. Keep room for the neck influence where the trapezius meets the arm. A hard cutoff on tiny weights caused 7–10× spikes. The studio applies the donor shoulder relaxation and female stride adjustment during playback. The old Yeh walk overlay requires a different rig with Volume_LeftUpperArm. Do not apply it to the Amemori skeleton.

The earlier 122-joint Profile remains a recovery dependency for the historical inspector. Check the December 15 donor against `amemori_sumiha-old.json`. Retain ACCAD attribution and the motion catalog in `Art/_incoming/humanoid_motion_library/`. The fitting builder imports the catalog even with the overrides disabled.

Build only changed roles. Commands below replace local derivatives or reports. Preserve baselines in a separate revision directory first. Use Python 3.11+ with NumPy, SciPy and scikit-image. The local installation uses the optional path below. Windows Python should read UTF-8 explicitly. The implicit surface builder avoids the blocked manifold3d binary.

```powershell
$env:PYTHONUTF8 = "1"
$env:PYTHONPATH = "Art/_incoming/astraArt18/fitting/lib"
python -B tools/acg-character/inspect_static_fitting.py --sources-only
python -B tools/acg-character/build_static_fitting.py roen yeh_chengxi amemori_sumiha
python -B tools/acg-character/inspect_static_fitting.py --inventory
```

Compare the printed ownership inventory with `fitting/wardrobe-owners.json`. Save the checked JSON in the new run after reviewing changes. Refresh shared props only when needed. Reuse the verified loopback server on port 18343. If absent, run `python -B tools/static_room.py` with the room dependencies and enabled marker in `tools/character_room.py`. The existing viewer serves `astra_art` and `astra_fit`. Verify the mounted role, 276 bones and exact clip IDs.

## Integration checks

- **Body** — Use the approved height, weight, skin tone, chest and muscle proportions. The current profiles estimate shape from the studies. Numeric measurements remain unconfirmed. Preserve the original head rings and interpolate around each depth center before polygonizing the jaw and neck with the body. Recompute normals. Check a connected closed surface, opposite edge directions, jaw width, eye spacing and eye height together. Restore controls and inspect both profiles. Hair, ears and facial detail remain separate.
- **Visibility** — Body mode uses the complete skin. The Release uses separate exposed parts for full dress and can switch to a masked continuous skin on partial removal. Use one shared surface in [new fitting copies](astra22.md#single-surface-candidate). The earlier body-only assumption caused exposed gaps and overlapping surfaces. Honor `fittingOnlyLayer` in other consumers. Check open fronts, cuffs, socks and armholes. Masks cannot establish physical clearance.
- **Weights** — Keep the pelvis continuous across the crotch. Use one side for each separate trouser leg and its cuff. Carry rigid pack hardware with the torso. Anchor hanging panels to the upper arm before pose-dependent drape. Keep trim and fabric under the same deformation. Recheck shoulder influence on neck vertices. A lower peak alone once concealed an increase to 12,703 layer hits for Yeh. Reroute harness and sliders together around the collar.
- **Viewer** — Recheck static/fitted switching, face reset, clothing-only filters, individual removal, alternate styles, full removal, restoration, 2D comparison and console failures. Reacquire views after each change.

## Wardrobe and shared props

`fitting_wardrobe.py` assigns at most three upper layers and one each of bottoms, headwear, footwear, gloves or hand jewelry, glasses, earrings and backpack. Belts, ties, straps, pockets and charms move with the parent. Resolve repeated names by source group and position. Yeh's shoe bows and hair bows share a name. The high Braid belongs to the sailor collar. Amemori's hair and chest ornaments reuse Knot and Petal. Roen's puzzle charm belongs to the pack.

Amemori's alternate middle style controls top and skirt together. Hide the separate bottom selector while preserving its previous state. Her cap replaces the original hair ornaments. Travel variants change selected cuts and palettes. Some small items only change material.

With Drive mounted, `python -B tools/acg-character/import_shared_props.py` checks the archive mapping against `procedural_gear_tryon/action_tools_supplement/` and stages 13 hand tools under `fitting/props/`. Keep these preview objects out of character GLBs. CaptureCard represents the talisman card. Auto mode uses the first mapped item for shared clips. Test manual selection, cleanup and late loads.

## Throw timing

Match `game_actions.md` and the exported hand path. The catalog defaults to the left hand. The right wrist leads the three fitted throws. Using the original clock at release sent the bead backward. Current preview values apply only to these clips.

| Object | Hybrid source references | Forward swing frame | Event at 30 Hz |
|---|---|---:|---:|
| Card | CMU 22_22 | 6 | 12 |
| Bead | CMU 22_24 | 5.5 | 15 |
| Cube | CMU 113_24 and 33_01 | 14 | 18 |

Keep event time distinct from source phase. Sample prop-center velocity across release and integrate gravity from the event in world space. Spin is illustrative. Drag, impact, catches and measured loads remain open. [Ball release research](https://pubmed.ncbi.nlm.nih.gov/21775713/) informs finger opening only. Check numbered mesh suffixes, thumb opposition, moving-surface clearance and follow-through. Static grip checks missed later thumb crossings.

## Articulated 40b fitting copies

- **Skins** — Start uncovered. Full dress uses separate neck and digit shapes. Partial removal can switch to masked continuous skin. Check both and inspect the actual outfit that failed.
- **Roen** — The head dropped 33 mm from the scaled reference, including 15 mm after the digit pass. Keep the face, morphs, hair, frames, hat and earrings aligned. Measure chin height above the shoulder at 85, 105 and 125 mm from the centerline. Hidden endpoints extend into the collar and skull.
- **Accessories** — Both earcups and the band share 75% neck and 25% upper-chest weights. The torso supports the hood. Inspect earcups in block and roll at 0.333 s. Check the upper-back peak in block at 0.367 s, the rear hood in run at 0.667 s and deep flexion in pet_s at 1.5 s. The face-ring test excludes hair and expression changes.
- **Hands** — Check all 30 digit joints on both skins. Preserve wrist weights and blend adjacent chains through the web. Test palm-relative fingertip motion with props off. During contact the active hand blends to the solver's bind frame. Verify animation resumes after release.

## Uncovered motion diagnostics

`verify-wardrobe.cjs body` runs `scan-fitting.js` in a disposable mounted view. The scan takes over the mixer. Reuse replay edges only on identical topology. Neutral-face edge ratios include upper back samples. Inspect the rendered proportions as well.

## Dressed clip replay

Use Node with built-in WebSocket. Set `ROOM_CDP_PORT` to the verified dedicated Chrome debug port. The verifier changes that profile's choices. Keep player sessions separate. Preserve matching controls and update report paths for a new comparison. Never run two producers against one output or read a partially written bake. Re-bake after changing the rig, animation, timing, sleeve or playback code.

Run from the repository root after [local reproduction](#local-reproduction). Stop on any failed command. The full example covers shared changes. For a single role pass its ID to the viewer commands and articulation audit. The wardrobe scanner processes all three by default. Use its `scan((role, 'cloth-reviewed'))` function for a single role. The neck audit is Roen-only. Shared HTML reports read all roles.

```powershell
$roles = @("roen", "yeh_chengxi", "amemori_sumiha")
node tools/character-room/verify-wardrobe.cjs body @roles
node tools/character-room/verify-wardrobe.cjs bake @roles
python -B tools/acg-character/audit_articulation.py @roles
python -B tools/acg-character/audit_roen_neck.py
python -B tools/acg-character/scan_wardrobe.py cloth-reviewed
node tools/character-room/verify-wardrobe.cjs detail @roles
node tools/character-room/verify-wardrobe.cjs validate @roles
python -B tools/acg-character/check_astra40b.py --candidate
python -B tools/acg-character/report_fitting.py
python -B tools/acg-character/report_articulation.py
python -B tools/acg-character/report_wardrobe.py
```

The 12 Hz scan includes endpoints, both style sets and optional items. It samples garment edges against nearby triangles. It can miss crossings and does not simulate full cloth. Probe density and geometry can change counts. A missing eligible edge means unknown coverage. The dressed throw probe sampled five digit meshes at −100, −25, −1, +20 and +70 ms. It reported no inside vertices in 45 pose samples. Single-ray parity cannot exclude edge crossings or certify support. At Release the other ten tools had mount and cleanup checks only. See [later contact experiments](astra22.md#inputs-and-failure-history) before interpreting this result.
