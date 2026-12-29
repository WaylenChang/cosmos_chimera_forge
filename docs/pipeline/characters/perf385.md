# 385 | Current chest projection with resident influence data

Independent 380 derivative. Combine the shared-memory chest worker in
358 with 381's version guards. Upload all moving vertices every step.
Publish a single current projection before webbing queries. The ticket
protocol keeps a delayed unclaimed job from overwriting a later projection.
The measured interval requires remote completion on every step.

Build via python -B tools/acg-character/perf385.py. Serve with --serve
on port 19195. node tools/acg-character/test358.cjs --385 matched 32
changing maps and ray pairs including one deliberately delayed ticket.
31 remote, one local, no stalls. Reconstructed 358, 381 and 385 player
scripts matched their generated files after factoring the transforms.

measure385.py follows profile380.py. See perf385/status1798172765962255300.log.
No adoption.

All 24 native captures, draw inputs and pose states matched. In
live1798173300593375900 all 60 chest projections were remote. Mean wait
0.00675 ms. Main-thread upload dropped to 0.458 ms but sleeve join grew
to 45.823 ms. Overall 2.9936 FPS with 18.081 s of added debt. This
offload alone did not improve end-to-end performance.
