# 405 | Overlap ornaments with the current sleeve jobs

Compose the 398 two-face sleeve work with 396 arm, leg and skirt batch
skinning. Spend the resulting slack on 394's staged ornament writes.
Keep the chest work on the main thread as in 392. Require skin streams,
fold and interior helpers, and both early and late ornament counters in
the mounted test. Do not include rejected 399 or 400.

Build via python -B tools/acg-character/perf405.py and serve with --serve
on 19215. The factored transforms reproduced the existing player bytes
for 394, 396 and 398. Rebuilding 405 from the compiled kernels reproduced
its served player. Recompiled sleeve and skin binaries have differing
debug sections.

node tools/acg-character/test396.cjs --405 passed all 48 current skin
streams without fallback. python -B tools/acg-character/test335.py 13
--405 matched all 26 captured sleeves including draw, directors, support
and validity with 326. Neither result tests mounted ornament publication.

The [single live run](../../../Art/_incoming/astraArt18/fitting/perf405/status1798176137073949300.log) on 19215 reached 3.5872 FPS and added 17.656 s of debt. The 30 Hz gate failed. Use [407](perf407.md) for the repeated 392/405/406 comparison.
