# Tailor 55 — Amemori continuous sleeve deformation

[Idle](http://127.0.0.1:18413/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=idle) · [Walk](http://127.0.0.1:18413/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk) · [Run](http://127.0.0.1:18413/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=run)

Historical continuity control for [56g](tailor56.md). The T icon retains [53](tailor53.md). The [54](tailor54.md) gravity guide, authored arm poses, left and right acceleration histories and damped hem motion are the starting grids. Neither the selected Paint Release nor the gait control changed.

## Diagnosis and response

The user saw two separate pieces. The original panels already met at the crown and hem. Reversals inside each face made the free section appear detached. A separate rule straightened the tape only through row 9. The gait preview now lets the axial binding handle that edge. Both sides relax across the old boundary with longitudinal and transverse springs referenced to the T cut. The springs resist stretch more than compression. Broad arc corrections return slack to the fabric. The final area adjustment is shared by both faces of each sleeve. This is a baked approximation with the same acceleration response at the free corner as 54. Speed changes retime playback.

Simple smoothing shortened the rim. The first constrained trial in tailor55-room shifted a sharp bend to row 10. The current tailor55b-room distributes that correction over adjacent rows. In 140 baked poses the crown and free hem coordinates remain identical to 54. The two-face area estimate for rows 10–40 differs by less than 0.008% per sleeve. This estimate uses grid triangles including the tape before runtime subdivision. Individual edge lengths and local shear can still vary.

Mean turning angles in degrees across columns 20–51 of both arms and faces. The band spans rows 5–18, so a displaced crease still contributes.

| Clip and style | Row 9 before → after | Band before → after | Largest row mean after |
| --- | ---: | ---: | ---: |
| Idle original | 35.9 → 9.5 | 22.2 → 9.6 | 23.3 |
| Idle alternate | 35.6 → 9.9 | 20.1 → 9.4 | 23.5 |
| Walk original | 79.4 → 14.8 | 26.0 → 13.0 | 27.4 |
| Walk alternate | 77.2 → 16.4 | 26.4 → 13.6 | 27.1 |
| Run original | 62.6 → 13.1 | 26.4 → 14.5 | 19.5 |
| Run alternate | 61.7 → 13.1 | 26.4 → 15.0 | 19.3 |

## Replay

Run `python -B tools/acg-character/tailor55.py report`. The serve command reopens the existing local room. Build only in a fresh destination using build with the same 53 and 54 inputs. The inspect command needs the 54 solver audit.js, a fresh capture destination and ROOM_CDP_PORT for the existing dedicated Chrome session. The capture covers six keys and two half keys per motion on original, alternate and original remount. The contact screen runs on the six keys of each first mount with pack off. Preserve earlier trials.

## Mounted findings

All 72 samples loaded four faces. Original remount matched the sampled hem heights and the maximum lip axis error was 0.00236° rounded up. Each style had the same contact pattern across the six checked keys per action.

- Idle had skirt or waist intersections at all six keys and no detected body or hand crossing.
- Walk had skirt or waist intersections at all six keys. Frame 18 also had a body to binding crossing.
- Run had body crossings at all six keys, including the left panel throughout. No bottoms crossings were detected. The elbow still bunches in the rear view.
- No hand-scope crossing was detected across 36 screens. That includes the original run frame 4 regression check. Neither depth nor self-contact was measured.

The baked area bound excludes player interpolation. At alternate run 21.5 the right hem shortened to 482.07 mm from about 492.59 mm. At alternate walk 0.5 the left rim measured 389.76 mm. Row 30 also compresses in run, down to 334.08 mm on original. Keep these samples for follow-up. Separate local deformation improvements from visual acceptance, transitions, pack tests and game export.
