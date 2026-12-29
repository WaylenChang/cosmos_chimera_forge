# Amemori local study 223

Local candidate only. Keep the selected release and the 155 room unchanged. See [217](cloth217.md) for previous stress cases. The 223 room is served on 19023. Its player must hash to e8482e2c8ce3befbac3c2e7e6110a87623279f4fecf89938ee537ae0a9e6312e. The independent hold in rain82cloth217/probe223 used this same player. Raw intermediate rooms are temporary and use immutable shared GLBs.

## Material reference

Run tools/acg-character/widthBaseline.py to compare the original mesh, mounted 155 and 217. The last 155 hold step has hem arc lengths 562.3 and 603.6 mm on a 460.3–460.4 mm cut. Even the straight chords are 526.2 and 569.3 mm. Matching both endpoint positions would require stretching the original material. Preserve the cut and compare drape, movement and surface quality separately. Inspect rain82cloth217/widthBaseline.json for all eight sampled grids.

## Physics

The old midpoint velocity damper also opposed rigid spin on a bent sheet. hinge220.js applies a scalar impulse using the angle gradient on the three stations. It includes both transverse directions at straight hinges and limits the correction near a folded-back fixed span. 223 assigns rest area to each particle including both contributions at the shared seam. The same inverse masses enter the link, angular, strip, width and midpoint contact projections. Gravity is still applied once at each substep. No action name controls these constraints.

Run node tools/acg-character/test_hinge220.cjs and test_fabric195.cjs with the generated studio.js path. The latter checks the actual generated weighted code, mass conservation, shared hem, rigid rotation, energy and momentum. The same thirteen 217 regression checks and test_prior215.cjs passed. Inspect rain82cloth217/compareHolds.html using the intermediate toggle for failed experiments. 221 tangent integration and 222 local winding both caused new folds. Neither enters 223.

## Open checks

In the 61-step mining hold there were no sampled arm crossings, maximum edge length error was 0.0521 mm or less, and final five-step peak travel was 0.134 mm or less. The right and left tips still end 55.3 and 65.8 mm higher than 155. The left sleeve bunches near the elbow at impact. Zero upward travel on a measured edge does not establish smooth drape across the panel.

Validation uses CLOTH_STUDY=223, ROOM_CDP_PORT=19383 and validate215.py after preparing surface166 for 223. Never relaunch an existing job. Open validation223/status.html in rain82cloth223. Check the actual paired poses, exact replay, contact and gauge before further selection. Earlier full surveys do not cover this material. Real-time performance is unverified.
