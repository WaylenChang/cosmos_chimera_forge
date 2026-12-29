# 386 | Isolated relaxation and back substitution experiment

Keep the original operation order for the two contributions to each
chain point and consume the completed right endpoint immediately. Keep
flat-pattern lengths for all twelve passes of one call, including the
edges that were initially collapsed. Both switches are opt-in in ring386.c.

Build via python -B tools/acg-character/perf386.py and use node on
test355.cjs --parallel --split --386 and test386.cjs in that directory.
All 48 coupled jobs (2,832 rows, 144 groups), 320 direct strip buffers
and 64 serial outfits matched. In 380/386/386/380 order, strip times were
77.78/78.89/75.40/76.01 ms and serial coupled times 242.51/334.63/266.30/
241.64 ms under concurrent local work. No demonstrated improvement.
Do not advance this variant to live tests.
