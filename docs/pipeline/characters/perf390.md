# 390 | Sleeve wall neighborhood invalidation

Independent 389 kernel study. Within one shell invocation every vertex
starts pending. A direction change invalidates its center and all six
possible neighboring centers. The shared seams are processed last and
always through panel zero, with both faces participating. No decisions
are retained between invocations. local390.c opts into this implementation.

Build with python -B tools/acg-character/perf390.py. node on test390.cjs
matched 96 successive buffers against 389 from two to 64 rows, including
degenerate faces, seams and all search modes. It skipped 406,702 of
698,592 centers. test335.py 13 --390 matched 26 captured sleeve outputs.
time342.py --390 measured 389/390/390/389 warm times of 3068.86, 3237.33,
3021.84 and 2956.17 ms under concurrent development load. The difference
was 3.89 percent slower. No evidence for advancing to a browser run.
