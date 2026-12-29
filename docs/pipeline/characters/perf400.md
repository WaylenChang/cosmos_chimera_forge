# 400 | Packed waist matrices

Build from 392 with python -B tools/acg-character/perf400.py.
Use node tools/acg-character/test400.cjs after generation. Serve on
19210 with --serve. The 392 recording live1798175080782017600 had
28,940 waist rows per step, 89 prepared meshes and 84 duplicate frame
tables. Share a table only for a pair of solvers constructed together for
the same mounted target. Mark the union of their node rows, including
extrapolated nodes. Keep support nodes and their physics independent.

Recompute all matrix products and inverses from the current pose. For
tables up to 4,096 rows keep the inverses contiguous. Copy forward
transforms to JavaScript only for the node rows. Validate the complete
row order before writing mapped vertices. Require the same synchronous
pose object on write. Larger tables retain the full matrix path. Expand
packed inverses before a nonstandard attribute takes the scalar path.

test400.cjs compared 110,592 inverses and the selected forward matrices
under nine changing poses and three meshes. Singular input and stale
pose tests passed. 173,572 written positions and relative slips matched
the original path across closed and open cuts, including batch boundaries.

measure400.py waits for measure399.py. See
perf400/status1798175306336289200.log for mounted checks. No adoption.

Rejected. match1798175907728580100 had equal draw inputs but one
different pixel on native index 17, [47,32,48,191] vs [63,43,64,255].
No speed claim. The alert was acknowledged and the server stopped.
