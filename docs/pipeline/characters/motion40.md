# Motion 40 — first body deformation trial

Local, 2026-12-18. No release selection. The existing room now accepts a server-specific revision and resource overrides. Normal startup remains on 39. The pass40 directory is local ignored evidence. Keep it with the pass39 dependencies. No saved player data, editable BLEND, Drive release or Unity output was replaced.

## Reopen

From the repository root run python -B Art/_incoming/current/pass40/server.py for [40](http://127.0.0.1:18340/) or add --baseline for the [39 control](http://127.0.0.1:18341/). Check /versions before starting another instance. Both use the same current tools/character-room files. The current room.js and room.css differ from the archived 39 receipt. This is a new control. Aborted candidate list requests during early tab closure appeared as HTTP 500. A direct retry returned 200. All six candidate mounts and six controls loaded. Optional external sources were not verified.

See the role READMEs under Art/_incoming/current/pass40. Roen and Yeh use candidate/ GLBs. Amemori still uses the pass30 pair with shoulder40.js after the 39 cuff and shoulder layers. Do not substitute Roen's rounded experiment. Its unadopted GLBs were removed during local cleanup; `refine.py`, diagnostics and images remain. Recreating it produces new evidence and should use a separate staging copy. The inner knee still folds poorly. See sections.png and round.png.

## Matched integrated replay

Run from Art/_incoming/current with the original dedicated Chrome session available. Preserve audit39 and audit40 by staging scripts in a fresh directory for new tests. Use capture.cjs directly. For each REV environment value 39 and 40 run node pass40/capture.cjs ROLE and repeat with _LOD1 as a second argument. Run python -B pass40/scan.py ROLE ROLE_LOD1 with the same REV. Use python -B pass40/compare.py for the matched results and dependency hashes. The post-check hashes are not proof of capture-time provenance.

Each mount replayed the 40 ordered selections at 30 Hz simulation time. Body visibility and switching back were checked at the end. Scans reconstruct uncovered geometry from captured skeleton matrices and morphs. Of 38 snapshots exclude the first four (visit 1) for every comparison because the first blend depends on mount time. The remaining 34 are from visits 21–23, 36 and 38–40. Both detail levels gave the same counts.

| Role | Positive samples before and after | Triangle pairs before | After |
|---|---:|---:|---:|
| Roen | 0/34 | 0 | 0 |
| Amemori | 11/34 | 2172 | 2080 |
| Yeh | 17/34 | 6430 | 6346 |

No added or cleared positive samples. Matrices match within 1e-5 except for the intended 12 Amemori shoulder helpers. Pair counts cannot establish depth, visual severity or clearance across clips. Review sustained intersections in mining, transitions, and free motion. Inspect the slight increase in Yeh elbow compression and Roen deep knee corners at real speed. Check all three in the same uncovered and dressed views.

## Open anatomy work

Yeh measures 7.317 heads in bind space but only 1.520 m sole to scalp against 1.650 m in designed.js. No root scale or root scale animation compensates for this. Amemori body mesh bounds alone do not establish standing stature. Confirm common scene units, neutral pose, head and sole landmarks and approved turnarounds before changing body scale, torso, waist or legs. Recheck reach, grip, footwear and wardrobe together. No full silhouette approval, garment scan or arbitrary interruption test is implied.

## 40b — integrated body revision

Use [the 40b room](http://127.0.0.1:18342/) with the same controls and [40 control](http://127.0.0.1:18340/). Check /versions before restarting. Local entry point is python -B Art/_incoming/current/pass40b/server.py. Files below refer to that local pass40b directory. Retain the earlier dependency chain. This is an unadopted GLB and viewer experiment.

- Roen has three additional rings at each shoulder, elbow and knee. See roen/README.md for full-key tests. Running knees show a less abrupt corner. Walking still has a high shoulder line and a narrow axilla. The neighboring faces still show sharp shoulder folds on 17 side-key observations.
- Yeh uses yeh_chengxi/fit.py and walk.js. Playback showed that the first helper setting straightened the arm but introduced chest crossings. Use the final 54% correction with entry blending and bow54.py for the steady-state estimate (median 18.42 to 7.74 mm). The upper thigh join still looks abrupt. Walk and stride corrections are viewer-only.
- Amemori uses amemori_sumiha/wrap.py, then copy both wrap/ models into candidate/. The prior build.py is superseded. See wrap.json and wrap.txt. The shared field includes both arm seams, uncovered and dressed body surfaces and both tops. Restrict its lateral extent to keep wrist seams stationary. Conventional dressed bind crossings are 150/150 main and 137/137 LOD1. One new LOD1 pair persists. Combining the full body with both tops still has 477/479 main and 409/411 LOD1 pairs. No dynamic wardrobe signoff.
- Both adult female torso profiles are estimates from design data and clothed references. metric.py adds a parent transform for 165 and 163 cm bind stature to separate metric/ GLBs. The room uses native rig units for grip, attachment and IK. The metric exports preserve binary payloads and baked clips. Viewer motion overlays are not baked into them.
- The original hair sampler bypassed deformation helpers for free clips. Keep walk40b, stride and shoulder40 in that order before hair. The free path now restores helper state and evaluates body corrections without fitting IK. The two female run clips still have high arm swings and pronounced torso rotation.

### Playback evidence

In Art/_incoming/current set REV to 40 or 40b and use node pass40b/replay.cjs ROLE with optional _LOD1. Use python -B pass40b/scan.py ROLE ROLE_LOD1 with matching REV. Run python -B pass40b/verify.py after both sets. Stage new copies for future tests. See verified.json and the PNG sheets with walk, run and jump rows. Each clip ran on the viewer clock before six phase captures. Some concurrent baseline playback experienced scheduling stalls. Do not use these timings as performance tests. Both revisions have 0 positive samples across 108 matched body snapshots each. This is a small test, distinct from the earlier equipment sequence. No continuous clearance, arbitrary transition, full wardrobe, metric runtime or Unity acceptance.
