# Final panel normals and radial fitting

382 derives directly from [380](perf380.md). It is independent of the
381 upload experiment. At mount, collect only the non-tube surface
targets whose positions and normals will be written unconditionally by
finish346. Skip the intermediate skirt normals only for these targets
with standard Three.js normal generation, on a prepared current pose,
and only while the geometry still matches. Preserve all other normal
updates. The in-page diagnostic poisons deferred normals with NaNs and
checks for finite final normals. Native equivalence still requires all
draw submissions, material inputs, vertex hashes and pixels to match.

Reuse the same polar angle and radius through the vertical yarn reach
test. Refresh them after displacement. Record the radial component of
each hand sample once when the current support moves. A vertical
distance above 103 mm cannot activate the 102 mm hand response.

Build via python -B tools/acg-character/perf382.py and serve with --serve
on 19192. Run node tools/acg-character/test382.cjs. All 84 synthetic fits
matched 326, including both arms, layered skirts, apron, pennant and
non-yarn material. The fixture included hand contact and moving bones.
measure382.py checks real deferred vertex counts and rendered outputs.
Log perf382/status1798172063783651500.log.

All 24 native frames and draw inputs matched. In live1798172714586895500
each step deferred 45 normal updates for 25,510 vertices. 62 consecutive
steps and paints at 3.0669 FPS. Debt grew 18.154 s. No conclusive live
gain over 380 and no adoption.
