# Tailor 54 — Amemori locomotion sleeve study

[Idle](http://127.0.0.1:18411/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=idle) · [Walk](http://127.0.0.1:18411/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk) · [Run](http://127.0.0.1:18411/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=run)

Historical acceleration control for [56g](tailor56.md). The user requested transfer from [53](tailor53.md). Keep the 53 icon, [39](tailor39.md) control and Paint Release separate. The three native clips retain their arm tracks. Only the T cycle uses wider endpoints. The garment solution uses the 53 cut, shared hem constraint and axial lip with a moving gravity guide. A centered five-sample span estimates each mouth's acceleration in the in-place room. Damped response over six cycles supplies the periodic offset. The corner travels farther than the upper folds. A backward bias near vertical arms, a forearm capsule and a symmetric skirt envelope approximate support. These are art-directed assumptions. Changes in player speed retime the baked response. Transitions do not have an independent cloth solve.

## Reproduce

Use `python -B tools/acg-character/tailor54.py` with the indicated command. Art/_incoming/astraArt18/fitting contains the following separate folders.

- tailor54, tailor54b and tailor54c contain stopped trials. The pinned heights stretched the running hem. Uncentred skirt support overextended one side. Releasing heights without wrist clearance introduced hand crossings.
- tailor54d/d contains the selected six binary grids, pose paths, damped offsets, served hashes and per-frame JSONL. Preserve the solver order because it initializes folds from idle. To rebuild on a clean checkout run prepare, serve tailor54d with stage_astra22.py serve, then run node on its audit.cjs with arguments detail amemori_sumiha, OUT=d and ROOM_CDP_PORT set to the existing isolated Chrome session. Never overwrite a run.
- tailor54-room contains the native preview. Run serve on port 18411. Run capture once in a fresh player with ROOM_CDP_PORT set, then report. Preserve live.json and its screenshots.

## Review

At 30 Hz in original walk the right and left mouth front peaks occur at frames 10 and 19. The corners peak at 12 and 20. In run both corners peak one frame after their supports. The right rear peak lags three frames and the left rear peak coincides. Idle uses 16 samples over two seconds. Check the waist where both styles still intersect the skirt. Running needs further upper-panel clearance. Original run frame 4 includes a hand-region binding hit. The body scope includes gloves and bracelets. The hand scope also includes other hanging trim. Pair counts do not measure penetration depth. Inspect individual folds, shear, self-contact, lining, pack and interrupted motion before adoption.

## Local results

Across 140 baked frames, shared hem ranges were 454.56–454.90 mm and 492.59–492.61 mm. Row 30 reached 440.97 and 461.07 mm in walking. A stable lower edge does not establish constant interior lengths. In 45 mounted samples including half keys and original remount, matched keys reproduced the measured bands and hem heights. Maximum axial deviation was 0.00236 degrees rounded up. In the rear running view the material still bunches around the bent elbows. The swinging lower edge is clearer from the side.

Each cell counts sampled poses with one or more crossing pairs out of six, in order of body scope, hand scope and bottoms. Scopes can overlap.

| Clip | Original | Alternate |
| --- | --- | --- |
| Idle | 0 / 0 / 6 | 2 / 0 / 6 |
| Walk | 2 / 0 / 6 | 2 / 0 / 6 |
| Run | 6 / 1 / 0 | 6 / 0 / 0 |

The gait preview starts without a pack. No source animation, export, adoption or release pointer changed.
