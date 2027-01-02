# Roen and Yeh refinement and face review

This handoff covers the staged passes and two Drive face packets through the Roen-only clay correction. It leaves the [project-wide review boundary](handoff-1231.md#coverage), stopped queues, viewer selections and game adoption unchanged. Do not resume the cast from this note.

## Resume safely

- Use the [role index](../../../MEMORY.md#current-review), then the [staged review](../../../.agents/skills/blender-anime-character/references/face-review.md). For this series Amemori was excluded. The full pass stopped at Yeh. The subsequent face passes ran Roen then Yeh. The last correction applied only to Roen. The user accepted Yeh's clay shape.
- Resolve the [original Drive folder](https://drive.google.com/drive/folders/1Ys75BphitDDk-ZDRed6Jmldar-jD8d4L) and the IDs below. The links are mutable. Compare current bytes with these receipts before reusing measurements. Preserve a newer revision if it differs. The historical fitting Release, cast slots and old Yeh progress card describe different work.
- Use the exact role folder, matching editable BLEND, primary GLB and that role's own QA.html. Earlier uncertainty about missing QA and skill execution made per-role evidence essential. The review page includes matched views, media and a downloadable ZIP. Open offline in a browser. Section 02 compares turns and section 05 records a new viewing. A missing page or unbound file leaves that role incomplete.

## Earlier stage findings

These are regression cases from earlier candidates. Recheck them on the named target before claiming a defect or a fix.

- **Registration.** The front and back arm spans were 0.771 and 0.674 of dressed height for Roen, 0.761 and 0.631 for Yeh. Keep the frontal pose. Use the back to check construction. Roen's first pass improved leg taper, hood height and pocket projection. That pass covered only the silhouette.
- **Eyes and hair.** Yeh's early dark sclera had reversed winding. Profile-only inspection missed far brow, lash and eye drift near 85°. Check without the hat and hair. Ten locks missed the scalp and one ponytail missed its tie. After re-seating, y3c still had four reversed triangles. In y3d all 42 first rings reached their hosts and 70 checked meshes had no reversed faces. Retest strap contacts during climbing and jumping.
- **Legs.** Matching widths hid a displaced shin axis. A later knee fold appeared only under flexion. Yeh y4c preserved the static profiles and 16,508 animation channels while redistributing helper weights. Recheck `chr_defeated` keys 13–14. The lowest section area ratio was 0.595 at key 13 even after the inversion cleared.
- **Clothing.** Roen's open cuffs and hems inflated skin counts. Reconstruct each opening before interpreting hits. On Yeh y5m `0f0f7875a0ea`, the alternate shorts showed a separate three-pixel skin triangle at `chr_defeated` key 15, 0.5 s, yaw 135°. It vanished at 163°. A close view confirmed it. Inspect lining overlap, shin badges and rear bag fasteners independently. The default run tested 2,090 keys and the alternate sampled 80. Use the [fit reader](../../../tools/acg-character/rank_fit_hits.py) separately for each.
- **Delivery.** The initial Roen receipt listed three files and Yeh's listed two. A model pair did not establish a QA page. The later packets below each contain their own QA.html. Compare the actual files, recorded measurements and embedded media for each role.

## Roen

Parent R3 `67535158925a` moved the eight ear parts forward 4.30 mm, inward 2.75 mm and down 0.75 mm. Head yaw estimated from eye spacing was about 22°, while shoulder yaw was about 40°. Forcing the latter match would have moved the ear too far in profile. Preserve the residual. The R4 concha is about 19.13 px behind at 40° and 1.29 px ahead in the true left profile.

The user spotted horizontal structures after the ear review passed. That review checked attachment, local fits and folded faces but missed a coherent wave on the main skin. The band survived removal of hair, facial parts and material. The first smoothing trial pulled the neck. The retained patch tapered curvature correction away from the neck and facial landmarks, updated shading normals and re-seated both brows and six cheek marks in depth. It moved 7,638 skin vertices by at most 2.05 mm. It kept prior ear placement, skin weights, indices and morph deltas.

| Local box in mm | Geometry before → after | Authored normals before → after |
|---|---|---|
| Right cheek, −X, Y 1543–1567, Z 16–80 | 6.92° → 0.32° | 4.17° → 0.22° |
| Left cheek, +X, same bounds | 7.02° → 0.26° | 4.13° → 0.16° |
| Both temples, Y 1596–1617, Z 16–56 | Zero measured rebound after repair | Zero measured rebound after repair |

Use the [scan command](../../../.agents/skills/blender-anime-character/references/face-review.md#isolate-a-horizontal-band) on node `Fitting surface`. These are smoothed maxima. The 69 poses gave 31 distinct skin states. At `JawWidth=-1` the worst cheek fell from 7.71° to 1.08°. Some eye and chin fit peaks rose. The two largest increases involved vertices moving less than 0.002 mm with no adjacent fold. The true side lip line remains short. A sliver of the far eye appears between fringe and bridge near 62–68° on the right. Check the full turn before treating occlusion as penetration.

## Yeh

Parent `e1d28e97a251`. Moving the corners back along the cheek by a mean 1.91 mm kept frontal placement and improved left-profile mouth span from 11.72 to 13.07 px against 18.90 px. Extending it to the drawing would hollow the cheek. Retain the natural curve. The opposite profile is inferred.

A red line over the teeth came from tongue depth. Move the tongue and incisors behind the lip wall through the affected controls. Check zero-based frames 65, 81, 131 and 177 for broken tooth edges, and 108 for a tongue fragment. Enlarged frames 86–87 and 154 retain small irregularities inside the mouth. The isolated samples at 149 and 154 stayed inside the rim. Check decoded frames against adjacent weights before reshaping. The remaining pink reflection moved with lighting.

## Open checks

- Both pairs were reopened. Roen had 4,400 control comparisons and Yeh 4,444. Static facial results do not clear Unity, LOD, wardrobe release or the separate body, wrist and grip checks. Keep missing counts unknown.
- Both reviews contain dialogue, lighting and ten game actions at 24 fps, with 184, 73 and 267 frames respectively. Final full Chromium retries reported 7 and 10 dropped frames for Roen and Yeh. Both software readbacks matched all 524 frames, with 12 and 21 late. Yeh's legacy SDL report stores lateness under `reportedDroppedFrames`. Do not add it to browser drops.
- **Human 1× review remains pending for both.** Bind any later witness to the unchanged role, pair and three media hashes. Keep failed runs. A changed candidate requires fresh evidence.

## Verified files

### [chr_protagonist_roen](https://drive.google.com/drive/folders/1RrQoMz2-n3WyE0L3KPROwFGLz0rzKBx0)

| Drive file | Bytes | SHA-256 |
|---|---:|---|
| [GLB](https://drive.google.com/file/d/1ykzzgSVNSvSvNmU8Lam_yIQmCwjnlOsF/view) | 62962820 | `d68bf15b6408cdda8a9be89af6a5bd1924a3c59fcc8e6527126dfb7e515c4066` |
| [BLEND](https://drive.google.com/file/d/1eXIZnnkfpK-OL1JDOhHoKd1z4Nae9Xod/view) | 72215199 | `8a8ea92adbb9c90f6e666a254765229efacc111f328495ae19b65f8626f21c11` |
| [QA.html](https://drive.google.com/file/d/1g0BFJNl_mkboJ1G4ixVB0f6ze7mHbk1D/view) | 38283821 | `2fde68dda7b25fc6a035fca703ec282e224ed9a467e9838c07f19dc1c64f86a6` |

### [chr_protagonist_yeh_chengxi](https://drive.google.com/drive/folders/1quv1mbdoifocMj-tc3-jU14xnjqO24HP)

| Drive file | Bytes | SHA-256 |
|---|---:|---|
| [GLB](https://drive.google.com/file/d/12r7HE2eTekZZad6lnmhtAPigcUBRrzKl/view) | 75311008 | `3434e0bc8a9298dd073ae9d4bf0f72a91a5097e7e3e4f39b634c00e4b225e889` |
| [BLEND](https://drive.google.com/file/d/1Roi6ZvTqbbQCHR-G5GC-7BWM80qClSJl/view) | 73902509 | `9e2faef5c6ce13c15ffeaf3cb561ff89d49536930b80311a8cf71d9dca9493c8` |
| [QA.html](https://drive.google.com/file/d/1AH1SdFKFCHM62afBTGqPYkjvb3Hn6cVF/view) | 34330037 | `7fa632ea38455cd824c2eec42e125ca66008d2e09ff557dbf5d5769f90a84f75` |

From the project root, substitute fresh download folders. The connector can append `.bin` to a BLEND download. Check the ID and digest before restoring its filename in staging.

```sh
python -B tools/acg-character/check_face_qa.py --role chr_protagonist_roen staging/roen --role chr_protagonist_yeh_chengxi staging/yeh
```

The [packet check](../../../tools/acg-character/check_face_qa.py) runs offline. Compare its file sizes and hashes with fresh provider metadata, and verify the active file IDs and parents separately. Never rely on a previous run's upload flags. The original working copies were removed after verification. For an authorized update follow [delivery and cleanup](../../../.agents/skills/character-model-delivery/SKILL.md#portable-face-packets).

Run [face regressions](../../../tools/acg-character/test_face_review.py) without character files using `python -B -m unittest discover -s tools/acg-character -p test_face_review.py`. Repeat with `test_rank_fit_hits.py` for clothing. Install NumPy and SciPy for section tests. Run `python -B tools/acg-character/check_guidance.py` and `python -B -m unittest discover -s tools/tests -p test_character_quality_gate.py` after changing chapters. Map new subjects in the supplemental index to preserve legacy card hashes.
