# Amemori 326 local fitting Release

Superseded by [828C](release828.md). Retained for rollback.

[Open 326](http://127.0.0.1:19136/) · [Source](paint326.md) · [Rollback](release324.md) · [Cloth comparison](cloth326.md)

The user selected Paint 326 after reviewing the 326 and 327 comparison. The [manifest](../../../tools/acg-character/amemori-release326.json) pins the paired model, player, motion inputs and generated files. The player differs from Paint 326 only in two role-specific labels. 327 is excluded. This selection affects only Amemori in local fitting. Preserve other roles, game assets, Drive pointers and saves.

## Recovery

Run python -B tools/acg-character/amemori_release326.py from the project root. Use --stage to restore a missing release-326 directory from the verified paint326 archive. Restore the [324F rollback](release324.md) first if rebuilding Paint 326. Use --live to verify an existing server or --serve in a hidden background process if 19136 is free. The old room remains on 19133 through amemori324.py.

## Verification

The rebuild matched the manifest. A modified temporary player failed verification. The root redirect, served player, three fitting models and nine motion inputs passed. Run python -B tools/acg-character/smoke_release326.py with existing Chrome CDP 19383 for a mounted check. Receipt release-326/smoke1798158644968254600 matches the source outfit, 159 catalog entries and idle steps 0–2 for measured sleeves, lower cuts, extension, waist and contacts. The first three-view JPEG column at step zero had mean absolute channel difference 0.013 on a 0–255 scale. It was not pixel-identical.

The complete action survey belongs to the source. Selection leaves the observed contact and wall flags open. Continuous visual clearance, natural motion and real-time performance remain unverified.
