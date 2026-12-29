# 401 | Packed sleeve matrices

Derived directly from 392. Each panel owns a contiguous double buffer.
Each Three.js matrix reads its own fixed slice of that buffer. Transfer
the current complete blocks after each kernel call, including any partial
last block. Keep independent outer and lining transforms. Convert typed
slices to arrays for the original flat trace format.

Build with python -B tools/acg-character/perf401.py. Test with node
tools/acg-character/test391.cjs --401 --time. The synthetic fixture
uses both repeated and unique skin weights and crosses 4,096 rows.
It matched 93,480 written vertices, both matrices for every reference,
and the return to the scalar read. The original test391.cjs also passed.
The 400 warmed two-panel evaluations per variant took the following
aggregate times in milliseconds, in two mirrored sequences.

| Path | Read | Write | Total |
| --- | ---: | ---: | ---: |
| 392 | 370.813 | 138.907 | 509.720 |
| 401 | 209.362 | 163.750 | 373.112 |

Writes regressed. The combined local cost fell 26.8 percent. The fixture
does not measure the sleeve solve or predict mounted throughput.
Room 19211. measure401.py follows measure400.py with a check on every
current matrix block. Log perf401/status1798175470790143300.log.
No adoption.

match1798176018918890800 had 24 matching native pairs and equal draw
inputs. Independent history passed. live1798176146696221800 delivered
65 consecutive steps at 3.21223 FPS with 17.987 s added debt. Sleeve
start averaged 42.764 ms. No clear end-to-end gain or sustained pass.
