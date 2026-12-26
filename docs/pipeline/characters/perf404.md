# 404 | Pair contiguous body field cells

Independent 392 derivative. Use strict binary64 WebAssembly SIMD for
pairs of neighboring cells only when the eight-column footprint fits
within an unwrapped hip row. Preserve the original arithmetic order,
strict comparison and immediate Float32 write after each point.
Keep scalar processing for seam crossings, exact integer centers,
arms and linings. No change to body samples or field resolution.
The candidate requires WebAssembly SIMD in addition to shared memory.

Build with python -B tools/acg-character/perf404.py. Run node
tools/acg-character/test404.cjs. Compare the actual 147,624-vertex body
against the Release and 392. All 24 maps matched. Timing in two mirrored
sequences of 32 calls per leg measured 6.974 ms for 392 and 6.266 ms
for 404 per 45,294 current hip samples. Concurrent mounted testing limits
timing precision. The extracted fixture also passed test397.cjs on all
16 maps and 431,088 leg outputs.

The [single live run](../../../Art/_incoming/astraArt18/fitting/perf404/status1798175967617776700.log) on 19214 reached 3.1494 FPS and added 17.893 s of debt. The 30 Hz gate failed. Use [407](perf407.md) for the repeated 392/405/406 comparison.
