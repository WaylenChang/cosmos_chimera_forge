# Amemori 819D · two-hand guard support

[Greatsword block](http://127.0.0.1:19690/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=def_sword_2h_block) · [818C control](motion818.md) · [819D records](../../../Art/_incoming/motion819/819d/) · [Weapon workflow](../../../.agents/skills/equipped-motion-review/SKILL.md)

The new support-hand exception applies to guard, block and parry. Keep the primary hand on its existing axial grip, allow the other hand farther forward and center the projected mass at the sternum with the long axis parallel to the chest. Keep the blade's broad face parallel as well. Continue to use the [818C carry and strike rules](motion818.md#carry-and-grip) everywhere else. The hammer and axe centers lie inside the heads. Preserve their closest usable forward shaft positions in travel and the fixed rear grip outside defense. The grip return follows the recorded swing speed. The greatsword still trails on the ground in walk, run and sneak.

The [private builder](../../../tools/acg-character/motion819_stage.py) copies the verified 818C room into a sibling. Player prefix `6d920a16` and GLB prefix `1dcafbbf` identify this study. Keep the original room, game, saves, shared UI, Release 326 and adoption pointers unchanged. Open Combos for 大劍托面格擋, 重武器前移格擋 or 長槍支撐與回收. The [owner list](../../../Art/_incoming/motion819/819d/owners.json) covers 16 weapons and 48 takes. Shield mounts, archery, SMG, launcher, harpoon and other loadouts retain 818C poses.

## Greatsword

The [hand solver](../../../tools/acg-character/motion819_sword.py) opens the left fingers along the inner broad face. The wrist moves from −52 to +605 mm along the sword. The right hand stays at +52 mm. The blade projects across the chest, with its near face against the glove. The solver allows a small in-plane turn and up to 16 mm of recoil in depth. It uses a surface-based balance estimate at +455.86 mm. The projected error during the held window fell from about 268 mm to under 0.001 mm. Preparation and release lower the point by up to 6 mm. Measured blade normal and axis errors stayed below 0.001°. Peak left and right wrist angles were 49.61° and 57.21°.

- [Side view](../../../Art/_incoming/motion819/819d/check-1798397189287/def_sword_2h_guard-24.jpg) shows the palm. The sword obscures the fingers from the [front](../../../Art/_incoming/motion819/819d/check-1798397189287/def_sword_2h_block-12.jpg).
- The [reopened glove screen](../../../Art/_incoming/motion819/glove/motion819d-Left-d11397a17313.json) checked 193 guard, 153 block and 153 parry samples at 120 Hz. The left glove was about 0.45 mm off the face with 23–25 vertices within 2 mm. The nearest edge distances were 23.82 mm for the combined hand and glove and 43.24 mm for the wrist. None of the 499 poses crossed the blade. These geometric checks do not establish forces or finger pressure. The separate [arm and body screen](../../../Art/_incoming/motion819/819d/sword.json) sampled 89 poses, excluding faces influenced by the gripping hands from the weapon test.
- The old mixer applied the incoming support socket immediately. The [transfer](../../../tools/acg-character/motion819_support.js) now moves the hand relative to the evolving weapon transform, opening around the crossguard before settling on the face. Retain a 0.34 s transfer where clip length permits. Other long weapons slide along the shaft and the banner hand lifts to pass the primary grip.
- Replaying the actual buttons retained the [819B failures](../../../Art/_incoming/motion819/819b/transfer.json) at idle entry and walk and run release. Raising the hands and opening the elbows in the chest frame reduced seven flagged sword samples to [one](../../../Art/_incoming/motion819/819c/transfer.json). The last contact was the pommel on the knee at tick 4 of block to run. The new lift is restricted to run release. The [six replayed transfers](../../../Art/_incoming/motion819/819d/transfer.json) cleared all 55 sword and 11 hammer samples in 819D. The sword rows cover idle and walk to guard, run to block, and block to run and walk, with no detected hand-to-blade or hand-to-crossguard intersections. The hammer rows cover walk to guard. These 30 Hz button replays are separate from the 120 Hz authored samples.

## Other guards

[Mounted shaft checks](../../../Art/_incoming/motion819/brace/motion819d-skin-hands.json) cover 18 takes. The active projected center error was below 0.001 mm. The earlier hammer and axe guard errors were 357 and 343 mm. The shaft axis stayed in the chest plane. All 90 selected body samples and 72 hand samples cleared the tested pairs. These are grip stations in millimetres along each model's own shaft.

| Weapon | Left carry | Left defense | Right, both |
| --- | ---: | ---: | ---: |
| Hammer | −280 | 310 | 415 |
| Axe | −280 | 305 | 410 |
| Spear | 356 | 424 | 594 |
| Staff | 250 | 383 | 488 |
| Scythe | 511 | 644 | 749 |
| Banner | 253 | 610 | 491 |

[Nine stocks](../../../Art/_incoming/motion819/819d/stock.json) use the tilted forward handle. The left hand advances 12 mm along the cylinder and rotates 38° about it. The right grip stays fixed. The active projected center error stayed below 0.001 mm. Peak right and left wrist angles fell from 95.62° and 95.35° to 86.27° and 83.65°. Review the remaining deep bends on the cannon. The [separate stock screen](../../../Art/_incoming/motion819/stock/README.md) sampled head, body and stock contacts before export.

## Reproduction and limits

Use Python from the repository root with ROOM819 set to 819d. Run the builder with --verify for a live comparison or --serve to restore a stopped preview. Use [the audit](../../../tools/acg-character/motion819_audit.py) with no flags for parity and --pose for sword and stock measurements. Use [the shaft audit](../../../tools/acg-character/motion819_brace.py) with the private stage directory and --skin --hands. Use [the glove audit](../../../tools/acg-character/motion819_glove.py) with --stage pointing to that directory and --side Left. Give [the mixed pose screen](../../../tools/acg-character/motion819_transfer.py) the shot folder name check-1798397189287.

[Integrity](../../../Art/_incoming/motion819/819d/integrity.json) confirmed 1,605 untouched takes, 668 routes and 34,876 shared keys. The 653 mounted prefixes passed. The [room review](../../../tools/acg-character/motion819_review.py) exercised the original Actions, Combos, early, exact, late and low handoffs. [Launch checks](../../../Art/_incoming/motion819/819d/live/launches.json) and [frame pacing](../../../Art/_incoming/motion819/819d/live/review.json) are independent. All three presets ran and none passed the continuous 1× gate. The submission audit counted 28 gaps above 66.67 ms in 2,178 intervals. The greatsword run overlapped part of the mixed-pose audit. The records do not isolate the cause of the delays. Physics settings and the acceptance threshold are unchanged.

| Sequence | Cold FPS | Warm FPS | Long intervals | Worst interval | Final debt |
| --- | ---: | ---: | ---: | ---: | ---: |
| Greatsword | 30.008 | 30.352 | 3 | 270.04 ms | 18.56 ms |
| Heavy | 29.490 | 29.852 | 15 | 297.75 ms | 447.96 ms |
| Stock | 27.552 | 27.196 | 10 | 143.14 ms | 2,154.91 ms |

The stock timing sample in 819C overlapped the 819D build. Treat that batch separately. Keep arbitrary interruption times, continuous collision between samples, garment and pack contact, full equipment coverage, gameplay, export and visual acceptance open. The focused review ran on December 28 from about 02:29 to 02:49 local time.
