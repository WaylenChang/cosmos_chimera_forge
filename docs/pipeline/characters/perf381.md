# Retain influence streams in the current collision arena

381 derives from [380](perf380.md). Place the large body's skin weights
and indices at 72 MiB in the existing shared arena. Always refresh
positions, sample ids, transforms and the actual field. Refresh weights
and indices on any attribute, array, version, offset or length change.
The standard Three.js needsUpdate contract applies to in-place weight
edits. An oversized scratch upload invalidates the resident range.
A fresh token at each support update permits sharing the current bone
table with successive lining fields. Each chest projection checks against
only the previous successful layout. Invalidate before any partial write.

Build via python -B tools/acg-character/perf381.py and serve with --serve
on 19191. Run node tools/acg-character/test381.cjs. All 160 fields matched
326 with 147,624 body vertices, changing positions and bones, changed
weight and index versions, replaced attributes and arrays. The 32 chest
maps and ray pairs also matched. The fixture reused 59 body streams, 29
chest streams and 64 pose tables. It avoided 278,725,956 bytes in copies.
This is a synthetic measurement. measure381.py separately validates the
mounted room after compare380.py. Log perf381/status1798171880234745700.log.

24 native frames matched including draw inputs. live1798172501301000700
completed 62 steps and presentations at 3.0777 FPS with debt +18.087 s.
Each live step avoided 18,461,740 bytes of copying across three body,
seven chest and 44 pose reuses. The 26.928 ms upload phase is comparable
to 380. No isolated speed claim or adoption.
