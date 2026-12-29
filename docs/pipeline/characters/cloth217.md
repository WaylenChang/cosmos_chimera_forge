# Amemori local material study 217

The 155 cut, lining and motion are unchanged. Do not promote or change Release. Use the same Chrome session. The active player is local port 19018. Player SHA-256 is d4810ea1bb3c97b6c2c3b541daf4251457a3ad1c6828d08a0093e86bad4c54a0.

215 completed six clips and a mining hold. Its front hold still looks shorter and has visibly kinked folds despite small arc errors. At the last hold step the tip inclinations were 38.91 and 36.89 degrees, against 26.08 and 28.36 in 155. World displacement on the final backward roll step includes a 3.42 m root jump at the clip boundary. Check relative216/result.json on 215 before interpreting it as a sleeve jump.

216 changed the transverse direction estimate. Reject it. Running step 21 had 14 triangle hits, maximum grain error reached 19.67 mm and maximum width error reached 213.35 mm. Its server was retired.

217 branches from 215. For transverse overload it tries both contact states starting halfway between the current particle surface and the last eligible surface. Require lower strain energy and peak tensile load, bounded face errors, unchanged or improved hem error, valid grain and no contact hits. Never use the history directly as the output. No motion identifiers enter the material solve.

The first 72 steps in risk217/review.html had zero arm hits. Maximum transverse error in mm for run, bow and backward roll changed from 85.95, 56.26 and 49.02 to 70.87, 52.64 and 49.02. No panel gained peak width error at a matched step. Bow step 20 panel 0 gained 78 thin and 11 opposed triangles. Step 21 panel 1 gained 23 reversed triangles. Step 22 panel 0 peak travel grew by 80.14 mm. This remains a regression. Check the dressed and isolated views. The 212 full survey does not cover this player.

Validation runs through validate215.py with CLOTH_STUDY=217 and ROOM_CDP_PORT=19383. See validation217/status.html. Do not start a duplicate. New travel185 runs discard the checkpoint only after audit and exact comparison with the final record. Keep survey checkpoints for the live report. GLB files share immutable storage with 156. Never write them in place.
