# Sleeve matrix preparation and lining writes

364 builds on [363](perf363.md). Reuse the outer-first binary64 product
for the complete skin blend of each sleeve wall. The first vertex of a
group supplies its four source indices and weights. All skeleton transforms
are reloaded on every evaluation of one sleeve. The second wall uses its
own mapping. The source cut is immutable over a mount, so the original
gap plus loft from thickness172 can be used for the final displacement.
The preliminary world-space direction was overwritten by dirs172 before
use. Preserve the two original position transforms and inverse offsets.

Build with python -B tools/acg-character/perf364.py and serve with --serve
on 19174. Run node tools/acg-character/test364.cjs from the root. It
extracts the 326 and 364 sleeve readers and final write loops, exercises
seven changing poses, sparse weights, separate lining blends, a batch
split and zero direction. All 65,436 matrices and inverses, base vectors
and both final float32 walls matched. The native paired probe restores
the original lining write for the baseline, records draw inputs and reads
the raw WebGL pixel at (266,202) before saving each PNG. The standalone
test also compares against the original write.

measure364.py additionally requires four panel reads per step and a
stable positive current row count during the dressed climb. The first queue
(perf364/status1798168408525880500.log) stopped on the 363 failure before
opening a tab. The independent run uses perf364/status1798168488046732400.log.
Keep the earlier pixel evidence regardless of this result.

Failed native comparison match1798168489167387100 at run tick 4,
(266,202), alpha -64. All 24 pose records and recorded draw inputs
matched. The raw pixel changed from [63,43,64,255] to [47,32,48,191]
before PNG export. Its origin is unresolved. The gate remains failed.
