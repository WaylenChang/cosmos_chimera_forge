# Amemori cloth 169

[Local room](http://127.0.0.1:18970/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=run) · [Control and remaining defects](cloth167.md)

Performance study only. Keep 155 and release pointers intact. Build with cloth169.py using the pinned 167 room and Zig from the 97 study. Use --serve on a free port 18970. Reuse CDP 19383. From tools/acg-character run stress164.py fused 169 on a fresh build, audit164.py fused 169 and parity168.py 169. Preserve prior output folders. To repeat use a fresh output name and compare against the frozen control.

weave169.c runs both panels in double precision. weave169.js uploads the support planes, orientation bias and arm pose at the first balance iteration of each frame. Refresh again if support changes between iterations. Keep all 18 tension, area, smoothing and contact passes. The optimizer does not change motion, collision padding, the simulation step, grid resolution or cloth dimensions.

The 167 frozen replay in replay161.py with surface166.cjs and surface/result.json matched all ten samples within 0.000001 mm and retained zero sleeve-arm hits. Local timing over two passes of the ten bilateral samples was roughly 1.60 s for the original balance stage, 1.55 s with separate JS contact, and 0.82 s after merging contact. This excludes the rest of the viewer and cannot establish real-time performance.

Rejected experiments in bench include altered orientation limits, increased axial sliding, and independent quad area projection. The latter reduced the running step 22 area loss to 25.61% at gain 0.25 but introduced 21 arm hits there and lost length convergence on other steps. None are enabled. The control still loses 38.09% of panel area near a deep elbow bend. Keep transverse strain, shear, normal thickness, uninterrupted dynamics and sustained playback open.
