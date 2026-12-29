# 397 | Current hip and thigh sample overlap

Independent 392 derivative using 396 on port 19207. A single synchronous
waist evaluation owns a fresh object token. For the hip samples retain
the current local skinned position before either final transform. Convert
to the hip map with the same field104 stencil. The first leg update with
matching token, mesh, position and influence streams may read those
positions once, applying its own world transform. Unmarked vertices are
fully skinned. Reject reuse after attribute changes. Other roles and
fallback paths do not consume these temporary positions.

Build with python -B tools/acg-character/perf397.py. Run node on
test397.cjs. The 326 GLB has 45,294 hip samples and 26,943 thigh points
of which 25,886 overlap. The test uses this geometry with synthetic
motions, and compares 16 maps and 431,088 thigh results exactly. The
changed position version and deliberately mismatched token each forced
a full recompute. The remaining 14 trials shared 362,404 samples.

measure397.py follows measure396.py. Log perf397/status1798174606164614400.log.
Require positive shared work, all arm and leg counts, current skirt
projection and no fallback. No adoption.

All 24 native pairs had zero changed pixels. live1798175491243870500
ran 65 steps at 3.23542 FPS, 17.913 s additional debt, 1,686,685 hip
samples reused and no skin fallback. The 6.512 ms thigh and 2.613 ms
early skin phases overlapped sleeve work. Join took 27.446 ms. No
evidence of an overall gain over 396. Sustained playback failed.
