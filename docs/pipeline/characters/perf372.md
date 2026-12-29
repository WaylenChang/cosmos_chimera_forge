# Same-step lining recovery

372 starts from [370](perf370.md), independently of the ornament study.
Use the current triangle query to choose between the full loaded recovery
and the clear wall path. In the latter, the shell stays fixed. Walk the
original fans in order twice, preserving pinned-row width in the length
budget. Recalculate the flags of every incident triangle after a successful
move. Keep the original lining until the corrected wall passes the current
thigh veto. A veto restores all moved positions. The following unfold pass
can consume the same clear result because no geometry changed between
these checks. Never retain a clearance result after changing either wall
or advancing the pose.

Build with python -B tools/acg-character/perf372.py. Run node
tools/acg-character/test372.cjs and node tools/acg-character/test347.cjs
perf372. All 288 fixture comparisons matched 326 immediately after
recovery and again after unfolding. 264 clear, 24 loaded, 117 corrected,
24 restored on contact. Synthetic loaded cases use a null nearest point.
The full room supplies the real moving surface. Recovery took 44.10 ms
in JS and 6.32 ms in the candidate over this fixture. The separate
unfold test reported 120 jobs, 70 changed, 24 reverted, zero fallback.

Serve on 19182. measure372.py checks all 45 panel recoveries per live step,
native draw inputs and images, independent trajectory and live throughput.
Its worker waits for the 371 browser test but does not depend on that
candidate. Log perf372/status1798170396973309700.log.

24 native pairs matched including draw inputs. The 1,080 clear wall
checks included 12 changed linings. Independent histories matched, but
each of the eight separate scaled images had 6 to 16 differing pixels
with maximum channel delta 7. In 57 current live steps the trial reported
2,565 clear walls, four corrections, zero loaded or reverted recoveries,
90.14 thigh queries per step and 16.40 ms recovery time. Live rate was
2.8165 FPS with 18.338 seconds of added debt. No adoption. The parallel
study [374](perf374.md) retains the original loaded path.
