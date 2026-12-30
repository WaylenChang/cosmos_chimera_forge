# Physical fitting profiles, December 29

[Amemori](http://127.0.0.1:19861/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit) · [Roen](http://127.0.0.1:19861/character-skill-demo.html?character=chr_protagonist_roen&version=local:chr_protagonist_roen:astra_fit) · [Yeh](http://127.0.0.1:19861/character-skill-demo.html?character=chr_protagonist_yeh_chengxi&version=local:chr_protagonist_yeh_chengxi:astra_fit)

Review candidate only. Keep [19859](stance-xz.md), its vertical and shared controls, 1230, both Releases, saves and adoption pointers intact. The first shape pass is on port 19860. Port 19861 has the same physical geometry with an additional leg support pass.

## Source and dimensions

The December 26 game design mirror at commit 170c2e9d describes the stylized proportions. The December 10 briefs for [Amemori](https://docs.google.com/document/d/1uZLMy_HIzeux-foKivufTWFLlrlxM-4eqa-8NXzDDgU/edit), [Roen](https://docs.google.com/document/d/1GCOlBsygJx3tnRSZjdUHb9SUvaTjswEYMI7l0Lskst0/edit) and [Yeh](https://docs.google.com/document/d/1fJIuJKRlJKkFUQz5nFYQWT4CZ-TVvj1yZildr9lo0-w/edit) describe slender builds. None of those sources supplied a newer individual height or mass. The three [profile presets](../../../tools/acg-character/specs/README.md) supply height in cm and normalized controls. Only the four non-legacy portrait views per character under each Drive protagonist folder are used as design references. See [sheet hashes](../../../.local/body-profile-handoff-1229/sheets.json) and [reference grid](../../../.local/body-profile-handoff-1229/views.jpg).

|Role|Indexed T-pose skin height, cm|Weight / muscle|Waist width, cm|Thigh width, cm|Calf width, cm|
|---|---:|---:|---:|---:|---:|
|Amemori|166.809 → 163|0.20 / 0.30|19.24 → 18.60|12.07 → 11.69|8.59 → 8.23|
|Roen|165.527 → 172|0.38 / 0.55|21.43 → 22.39|13.48 → 14.08|9.53 → 10.00|
|Yeh|165.784 → 165|0.42 / 0.62|20.04 → 20.12|12.27 → 12.36|8.86 → 8.97|

Measure the Y extrema of the indexed Fitting surface alone in metres. Section widths use the X span within 0.003 of relative heights 0.635, 0.41 and 0.224, with positive X only on the leg. Keep bare foot, crown and joint measurements separate from hairstyle, tread, pose and equipment. There is no measured mass in kilograms. The normalized weight and muscle inputs drive bounded radial contour edits on the existing fitted topology. These are art-directed gains without an MPFB calibration. Joint axes, skin weights, UVs, materials and facial proportions stay intact. Heights are baked into all meshes, morph deltas, joint offsets, inverse binds and translation tracks. The [adapter](../../../tools/acg-character/body_units.js) converts the physical GLB to local units for the legacy fitting code and restores metres on the rendered clone. It must install before the one-shot paint hook. Use world coordinates for mounted measurements.

## Reproduce

Run from the repository root. Use `--serve` only when the corresponding service is absent. Both builders require a fresh directory. Do not overwrite evidence. Rebuild the upstream siblings separately if shared motion or overrides change. Their [contract](shared-motion.md) and the [support restrictions](shared-support.md) still apply.

```powershell
python -B tools/acg-character/body_profile.py --live
python -B tools/acg-character/body_ground.py --live
python -B tools/acg-character/check_body_profile.py
```

The isolated build order is [shape](../../../tools/acg-character/body_profile.py) then [support](../../../tools/acg-character/body_ground.py), each with `--build`. Run [the offline audit](../../../tools/acg-character/audit_body_profile.py) for both directories from tools/acg-character with `python -B -c "import body_ground as g, audit_body_profile as a; a.audit(); a.audit(g.DEST)"`. The frozen outputs are [shape receipt](../../../Art/_incoming/astraArt18/fitting/body-profile-1229/motion.json), [final receipt](../../../Art/_incoming/astraArt18/fitting/body-profile-1229-ground/motion.json), [invariants](../../../Art/_incoming/astraArt18/fitting/body-profile-1229-ground/acceptance/invariants.json) and [physical checks](../../../Art/_incoming/astraArt18/fitting/body-profile-1229-ground/acceptance/physical.json).

The horizontal pass caps additional correction at 14 mm and keeps the same 19859 world velocity estimates. It preserves foot orientation, toe tracks, ankle excursion, jump flight and the native clocks. Idle uses separate vertical IK. A straight leg can leave a small air gap. The barefoot right foot remains above ground in idle by up to 15.27 mm. Retain chr_talk_gesture as an unmodified rotation control among 152 unaffected clips. The screen for collapsed or reversed geometry excludes original triangles with double area at or below 1e-9 square metres. It covers the bind mesh only.

## Acceptance

The [visual comparison](../../../.local/body-profile-handoff-1229/index.html) uses matched cameras and pack remounts. The body-only view keeps the hair. The [completed audit](../../../.local/body-profile-handoff-1229/audit.json) covered ground, contact and playback. It checked contact in fitting units on the original outfit and excluded Amemori webbing. At 1× the mounted trials reached 0.67, 5.78 and 10.36 FPS respectively. The [review page](../../../.local/body-profile-handoff-1229/review-status.html) and [prior alerts](../../../.local/body-profile-handoff-1229/alarm.txt) are historical.

For both feet and three footwear states combined over the five requested clips, the 19859 → 19860 → 19861 slip sums in mm were 1834 → 1949 → 1595, 1512 → 1694 → 1400 and 1988 → 1982 → 1650 in table order. Use fixed 19859 intervals with both endpoints at most 5 mm high. Compare each foot separately. In particular original left walking worsened by 8.33 mm on Amemori and 11.58 mm on Roen. Yeh still reaches 118.44 mm over one sneak interval. Verify game displacement, hand and garment contacts, crouch equipment, full visual approval and Unity separately.
