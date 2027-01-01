# Amemori Release C150

Selected 2027-01-01 for Amemori only. [Open the fitting room](http://127.0.0.1:20150/) or [open the Drive release](https://drive.google.com/drive/folders/15WdgENITacSwORSRq6AXPQqpfjwDp8my). Retain [828C](release828.md) for the combat player, Animation Lab, shared-motion control and rollback. The cast review, other roles, gameplay and saves remain independent.

## Local verification

Run `python -B tools/acg-character/amemori_release.py --live`. Use `--stage` to restore a missing release folder from the [sealed study](amemori-portrait-abc.md#c150-integration) or `--serve` to start it on a free 20150. The [manifest](../../../tools/acg-character/amemori-release.json) pins the model, editor file, generated labels, cast host and 20 HTTP inputs. Keep the original `.local/cast-1230` host, player resources, cast archives and the C150 study. A checkout alone cannot restore them. The original candidate stays on 20024.

The [GLB](https://drive.google.com/file/d/1mD2gceqIJjgoiAJ8rfHvO2qy-oYewxxW/view) covers both palettes and 158 clips. The [BLEND](https://drive.google.com/file/d/1UvxnuWMVIIFlFZ_HseW96gr7eMyBF53V/view) contains 379 Original wardrobe parts, 22 groups and seven rehearsal actions. The 828C label identifies the shared skeleton. Its separate 858-clip player remains available with `python -B tools/acg-character/amemori_release828.py --serve` on 19828.

## Checks and recovery

- All three roles passed matching default, pack-off and remounted views for Original and Travel. All 172 static frames agree with the source room. Roen has the same three-pixel change on first Travel pack removal in both rooms. Settled views match.
- The release replay matched both palettes at all 110 idle-entry, run and jump samples including support, joints, topology and surface digests. One Travel jump entry JPEG differed from the historical capture by 120 pixels. The same-entry replay matched the PNG and JPEG on that view. A repeat side image differed by 36 pixels with a maximum channel difference of 2. Full motion pixel identity is not claimed. This is separate from the 600-pose C149/C150 study with 38 contact screens. Existing jump and flexion contacts remain. Sustained live 30/30 performance, full-catalog clearance and engine adoption remain open.
- See `.local/release-c150-20270101/parity.json` and `drive-verified.json`. Both versioned archives and three in-place files were checked against Drive identities, parents, sizes, SHA-256 and mounted bytes. ZIP member paths, sizes, checksums and CRCs were verified. The [prior Drive selection](https://drive.google.com/drive/folders/16mt5jjBkXFHAfrQsWWninzJa-JIe4X_G) was the December 15 Profile version. Its GLB, BLEND and selection record are backed up separately. For an authorized rollback restore both binaries at their original IDs, verify readback and update the selection record last.
