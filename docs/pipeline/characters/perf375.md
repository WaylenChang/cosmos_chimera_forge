# Current bone products for sleeves and webbing

375 derives independently from [372](perf372.md). Use a fresh per-sleeve
map for the two sleeve mesh reads. Blend the same four weights in order
and compute each bone product once per skeleton and map. Arm contact
uses current geometry because the bundled Three.js boneTransform reloads
the position from mesh.geometry. Preserve the supplied fitting position
for custom implementations. The first test using the fitting source for
all readers failed on deliberately different attributes and was fixed
before serving. A webbing mesh owns its exact influence groups across
poses. Rebuild the inverse on first use in every new projected95 map.
Replace the groups on geometry, attribute or version changes.

Build with python -B tools/acg-character/perf375.py and serve on 19185.
Run node tools/acg-character/test364.cjs --375 and node
tools/acg-character/test375.cjs. Fourteen sleeve panels with moving bones
matched the original matrix, inverse, base and both written walls. 28,800
arm samples and webbing writes matched 326 across 12 evaluations with a
changed weight, replaced attribute, singular blend, different position
source and custom bone transform. The fixture used 432 webbing inverses.
measure375.py checks actual per-step work and raw native parity. Log
perf375/status1798171105252267900.log.

match1798171163408584600 matched the ordered native draw inputs, all 24 images
and pose histories. Independent trajectories matched but the separate
scaled images still differ. live1798171289469371200 completed 58 steps at
2.8603 FPS. The current reader processed 913,906 arm points, 232 panels
and 177,480 webbing writes with 27,724 inverses. Mean contact phase
9.489 ms. Debt grew 18.359 s, failing sustained playback. No adoption.
