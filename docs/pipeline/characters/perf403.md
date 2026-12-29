# 403 | Separate tape residuals

Independent 392 derivative. Keep the three ordered projection sweeps
and the original row and area calls. Compute the residual only once
for each warp column. The last five columns retain the tape response
for positive extension. This does not use 395's fused traversal.

python -B tools/acg-character/perf403.py
python -B tools/acg-character/test335.py 13 --403
python -B tools/acg-character/time342.py --403

All 26 sleeve solves matched the original draw, directors, supports and
validity. 392/403/403/392 totals were 5567.76, 5669.12, 5999.72 and
5590.25 ms. Warm totals 2844.30, 2985.17, 3354.81 and 2923.94 ms.
The full sample regressed 4.58 percent and warm work regressed 9.91
percent with mounted work concurrent. No adoption or server.
