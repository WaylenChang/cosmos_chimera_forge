# 394 | Stage ornament results during chest and sleeve work

Start from 389. Combine 385's current chest projection with guarded
early attachment work. The 371 batch split keeps bottom and shared
geometry on the late path. Only private standard position and normal
streams may be staged. Restore both attribute arrays even on exceptions.
Reject any intervening write before copying staged data into the original
attributes at the ordinary commit point. Preserve hardware timing.

Build with python -B tools/acg-character/perf394.py and serve on 19204.
Run node on test371.cjs --394 and test394.cjs. The twelve batches with
scratch overwrite and visibility changes matched. 28 position and normal
streams matched including update versions. Duplicate work, absent work,
intervening writes and restoration on an exception were exercised.

measure394.py follows measure393.py with live counters for the chest,
both accessory batches, both sleeves and current panel work. See
perf394/status1798174098543485500.log. No adoption.

24 native pairs and ordered draw inputs matched. The independent
histories passed. live1798174542358817700 recorded 63 remote chest
projections with 13,794 early and 5,914 late ornament vertices each.
Early work averaged 8.432 ms, late attachments 8.848 ms, and sleeve join
44.751 ms. Overall 3.1427 FPS with 17.938 s additional debt. No adoption.
