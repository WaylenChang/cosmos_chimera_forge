# Two-handed motion review K

K is a local revision 24 sibling of J (revision 23). No new performance or video was imported. J's lineage still applies. The frozen GLBs, previous selections, outfit preview, marks and comparison archives remain in place. Use the original 19831 room with `view=linkK` (J and K), `view=sourceK` (F and K for the four long weapons), or duel `version=PK`. Use `view=linkJ` for I and J.

Open [the local comparison](../../../../../../.local/rebuild40/poles/K/index.html) in a browser. The side-by-side room needs the running local server. The offline graphs and frame strips have no network dependencies. Use the native tick slider or the peak markers to change the linked time. A queued clip's local tick is added to its source departure. The main strip stays centered on the diagnostic frame unless another marked peak is selected.

## Inputs and decisions

The selection comes from the 32 rows with the arm third difference flag in J/review.csv and the four rows in J/remaining-vs-H.csv. Count aliases, shared entries and the composite and standalone greatsword finish separately, as in the original issue list. K edits 28 of the arm rows and all four support rows. Four greatsword performances retain every J output sample.

Use the native 120 Hz world-space elbow and wrist positions. An arm flag at tick t is the largest norm of the third positional difference over t−1 through t+2, in mm. A contiguous group over 14 mm gets one peak. This is a diagnostic, not a physics limit. The diagnostic includes pelvis impulses. Check root and root-relative differences, directed wrist and prop travel, timing, ankle support and the chest-relative 12 Hz high-pass signal. Read the GLB again at 240 Hz for intermediate poses, support and contact. The half-step rows in frame-samples.csv leave native-only differences empty.

- 25 rows have no remaining group above the original threshold. Most launch or replant impulses could be separated from hand motion. Other repairs fit a short free interval around an elbow or paired grip reversal.
- 21, 25, 27, 30 and 31 retain coordinated strike or braking peaks. The last two represent the same greatsword finish. 21 and 27 have other repairs outside the strike.
- 22 retains a stepped hammer acceleration at 204 before impact 209. Both hands and the tip continue forward. The separate recovery impulses are repaired. 32 retains a single coordinated guard reversal at 48. There is no damage marker or measured opponent contact for it. These two are still visual review items.
- 33 through 36 use a stance fit with conserved cut poses, a bounded ankle correction and a knee hint. The original loaded intervals and vertex indices are also evaluated against K. The loaded interval uses both endpoints at or below 12 mm. Report cumulative horizontal motion of the lowest shoe sample on each side and take the larger sum. Use both masks because floating point packing can change which near-tied vertex is lowest. One new interval is counted on the scythe sneak rise. No original loaded interval was lost.

All changes are local. Strike samples within eight native ticks of a tagged strike, time tracks, port samples, cut tangents and unedited outputs are checked byte for byte. Attack angle is measured relative to the weapon direction at the event over the preceding 36 ticks through the following 21. Compare tip velocity at contact, and each join's change of velocity. The holder's mass, inertia tensor, torque, and external forces were not measured. The collision test uses the project's sampled articulated body and mounted prop proxies. It cannot certify all skinned costume surfaces, opponent contacts or unsampled instants.

## Evidence and reproduction

From this directory run Python with assertions enabled. The original rig, upstream J and supporting modules, 19831 room and shared 19383 test session are dependencies.

1. `python -B check_k.py` verifies an existing package, earlier archives including the archived menu layers, live bytes and receipts. Leave J's historical verifier in its original archive. The four pre-K room and verifier files are under K/before in the local data directory.
2. To regenerate K only, use `python -B plan_k.py` and the detached `python -B -u watch_k.py final` with the project watchdog and alert channel. It rebuilds the banks, performs the independent readback and exercises compare and duel. `player_patch.py` records the original menu registration from archived inputs and is not a rebuild step. Do not replay it over later room edits.
3. Run `python -B report_k.py` after all receipts finish. From the repository root run `node tools/character-room/animation-lab/sparring/rebuild/K/index_test.cjs` and `node tools/character-room/animation-lab/sparring/rebuild/K/overview.cjs`. Then run `python -B check_k.py --pack` here to archive the current K review.
4. Use review.csv for the individual decisions, peaks.csv for contiguous groups, retained.csv for native velocity and direction cosine sequences from six ticks before to six ticks after, frame-samples.csv for raw measurements and all-clips.csv for the full regression screen. paths.csv lists the solo or late route and queued branch where applicable. Use locked.json for changed ticks. The archived receipts and GLBs can be checked independently.

Review and trial outputs live in `.local/rebuild40/poles/K`. Earlier prototype GLBs are retained under hash-prefixed names and excluded from K-review.zip. No adoption pointer was changed.

## Measured limits of this review

Across the 2,485 readbacks, peak arm third difference and cumulative support drift never increase. Five strike rows and two review rows still exceed the arm threshold. The four support cases retain their original weapon trajectories. Peak prop speed did not decrease, event velocity and attack angle match, and all measured entry and exit speed changes match J. Outside the protected windows the maximum change to a sampled prop tip is 8.673 mm.

These are separate measurements. The maximum chest-relative high-pass RMS increase is 0.018 mm. The largest wrist rotation increment increases by 0.359 degrees per native tick in the two long axe front entries. The maximum elbow turn over 40 half steps increases by 0.248 degrees in the hammer left roll. The largest change in tip velocity between consecutive movement intervals increases by 0.0393 m/s on the backward greatsword roll. The hammer left sweep changes rear grip draw by less than 0.029 mm. The pre-existing spear roll sole minimum remains 0.440 mm below the floor. No full costume or opponent impact approval is implied.
