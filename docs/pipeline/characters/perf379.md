# Two rows of sleeve normals

379 derives from [377](perf377.md) with the pattern constants of 343.
The deformation and pressure loop keeps the current positions fixed
until all normal, link and face forces have accumulated. Compute the
incident normals in original triangle order one row ahead. Keep only
two rows of raw cross products and lengths. Preserve the separate
normalization denominators for the incident and bending forces.

Build via python -B tools/acg-character/perf379.py. Run test335.py 13
--379 and time342.py --379 from the repository root using the scripts
in tools/acg-character. 26 complete sleeve outputs matched Release.
The 377/379/379/377 worker sequence measured 6245/5917/5972/6011 ms,
3.00% less overall and 2.69% less warm. This is isolated evidence.
[380](perf380.md) adds a pending-frame guard for browser tests.
