# 396 | Current skin batches for pressure and contact

Separate 392 derivative on 19206. Project the current position through
bind, individual influence matrices, inverse bind and world with the
original double arithmetic. Preserve full weights, order, perspective
divisions and unnormalized sums. Upload arm positions before body join,
leg positions after join and each moving skirt independently. Retain
the fallback triangle tree and a JS path for nonstandard layouts.

Build via python -B tools/acg-character/perf396.py and run node on
test396.cjs. All 48 synthetic streams matched Three.js through changes
of position, bone pose, index and weight version, and array replacement.
Two timings per path averaged 2.27 ms direct and 1.56 ms batched in
Node. This is not a browser speed estimate.

measure396.py follows compare392.py. Log perf396/status1798174445305536400.log.
Check counts for every live step separately from native and independent
pose history. No adoption.

The native comparison had equal draw inputs and no pixel changes.
live1798175286954423900 ran 66 consecutive steps at 3.26567 FPS with
18.009 s additional debt. Zero skin fallback. The thigh and early skin
phases averaged 7.196 and 2.523 ms, while sleeve join averaged 26.378 ms.
The changed overlap limits the end-to-end benefit. No 30 Hz pass.
