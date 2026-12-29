# Amemori 349 scheduling study

Based on [348](perf347.md). The projected chest collision mesh is already
available while the current sleeve workers run. Use that interval for chest
profile construction and ray queries. The sleeve barrier still precedes
skirt pressure. Swing attachments follow the skirt and its hardware binding.
The webbing contact response remains after all three.

After waist integration, compute each visible bottom garment's current
world coordinates once in double precision. The snapshot belongs to this
call only. On any position buffer alias between garments or with the
moving sleeve surfaces, keep the original late read. A hidden pack, missing
chest kernel or absence of a pending sleeve keeps the original band ordering.
No previous-step coordinates are consumed.

Build with python -B tools/acg-character/perf349.py and serve with --serve
on 19159. Node tools/acg-character/test349.cjs matched 200 current positions
using two meshes on one skeleton with a changing pose and vertex data.
Both shared-buffer cases declined early skinning. Use measure349.py in the
existing CDP session. The supervisor writes status1798165299387083700.log
in perf349. The earlySkin phase spans waist integration, thigh preparation,
material frames and the new projection. Compare the combined phase costs
and wall time. An isolated phase reduction alone cannot establish a gain.

## 348 timing and 350 follow-up

348 live1798165268824086700 completed 38 renders and steps at 1.863 Hz,
adding 18.913 seconds of debt. The final skirt phase averaged 123.70 ms
and the earlier preparation phase averaged 232.89 ms. Sleeve wait was
0.01 ms but the full step took 536.86 ms. Use phases349.py with relative
room/live receipt paths to compare phase groups without double counting.
The 342 single sample took 519.31 ms. Do not treat earlier scheduling as
a demonstrated speed improvement.

350 reads the reference switch outside the material weight loop and shares
the current skeleton products with early pressure skinning. The map belongs
to this invocation and expires with it. The 35 poses in test350.cjs matched
2,695 material frames and inverses against 326 with one switch read per pose.
Use perf350.py to build and --serve on 19160. measure350.py separates waist,
thigh, matrix preparation and skinning timing. See
perf350/status1798165446474145300.log. Neither 349 nor 350 is selected.

## 349 result

The native 24 pairs matched. Independent 320 px images changed by zero to
four pixels each (maximum channel delta 6). The unprofiled single sample
live1798165515883077300 measured 38 steps at 1.894 FPS and added 18.719 s
of debt. Waist through early skinning cost 223.02 ms and the final skirt
phase cost 117.23 ms. All 76 sleeves and 1,710 panel jobs completed. The
single result is insufficient to attribute a gain. See [351](perf351.md)
for the waist experiments.
