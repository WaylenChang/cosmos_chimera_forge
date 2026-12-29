# 399 | Current panel walls for first contact

Derived from 392. Use only the freshly joined contiguous double positions
for the initial thigh query. A correction, replay trace, busy slot or
unmatched slot takes the vector path. Keep triangle order and winding.
Rebuild packed indices on changes to the Three.js index, array, version,
length or wall size. In-place index edits must signal needsUpdate.

Build with python -B tools/acg-character/perf399.py. Run node
tools/acg-character/test399.cjs Art/_incoming/astraArt18/fitting/perf399/studio.js.
The synthetic checks passed for both walls, a corrected position, an
occupied slot, remount, index changes and a bounds violation.

Room 19209. measure399.py follows measure398.py. See
perf399/status1798175096501331400.log. No adoption.

Rejected. match1798175794637428700 had matching draw inputs, but native
pair index 21 had one different pixel [166,74,67,255] vs [204,86,73,255].
Do not infer the cause or accept the path. The comparison stopped before
live timing. The alert was acknowledged and the private server stopped.
