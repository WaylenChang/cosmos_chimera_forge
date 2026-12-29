# Current webbing ray pruning

367 keeps the fixed face order, 16-face leaves, hierarchy and intersection
tests from [365](perf365.md). A parent box already encloses its child
faces with additional slab padding. If the query point is outside this
box expanded by the original 46 mm tolerance, every descendant fails
the original per-face point predicate. Remaining tests retain the slab,
sleeve exclusion, both barycentric tests, point tolerance, returned
distance and traversal order. Reject a negative first barycentric
coordinate before computing the second.

Build with python -B tools/acg-character/perf367.py. Run node
tools/acg-character/test367.cjs to compare the compiled kernel with
the actual module embedded in Release 326. All 16,000 queries matched,
including 9,290 hits, zero direction components, both sleeve options,
threshold cases, partial leaves and 131,072 faces. In the synthetic
fixture the new test rejected 757,208 of 3,790,896 visited nodes.
A single isolated trial measured 92.30 versus 78.62 ms for the large
cases combined. This does not establish live performance.

Serve on 19177. measure367.py enables query-by-query comparison with the
original method during the paired diagnostic and checks positive query
and rejection counts per timed step without this extra comparison. See
perf367/status1798169008396544100.log.

All 24 native pairs and 29,653 individually checked query distances
matched. Independent histories passed. live1798169283476360700 measured
56 steps, 69,395 queries, 2.775 FPS and 18.304 seconds of additional
debt. The ray interval averaged 19.726 ms. This single result does not
establish a gain over 365.
