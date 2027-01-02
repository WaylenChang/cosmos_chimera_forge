# Amemori fitting Release C153

Selected on 2027-01-02 for Amemori. [Drive delivery](https://drive.google.com/drive/folders/1zpY-p4Jkz04y9_eOIcOZBmTOEBH2Ve-h) · [Adoption record](https://drive.google.com/file/d/1gpigVohH4-8L3ZRZQXtZIERFA8ZQmin2/view?usp=drivesdk) · [Release archive](https://drive.google.com/file/d/1BIhjAD5vX4fXAsA2tVFRQZETLojJ8Mni/view?usp=drivesdk) · [Evidence](https://drive.google.com/file/d/1mLpk8L-xi2Yuy3sw_AFGAzUhgER7Xwym/view?usp=drivesdk).

## Reproduce the selected look

[Open the active fitting lab](http://127.0.0.1:19829/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=atk_sword_2h_sweep_r). Keep the same origin and saved selections. The C150 wardrobe, AG-03 props and shared 828C player carry the C151 hair, C152 earrings and C153 accessory fitting. The [frozen manifest](../../../tools/acg-character/amemori-release153.json) records both source and labelled player hashes. The actor stays unchanged. Keep [828C](release828.md) for combat.

- Verify with `python -B tools/acg-character/amemori_release153.py`. Use `--serve` for the [isolated room](http://127.0.0.1:20153/) and `--live` from a second terminal to check its entry and 119 HTTP inputs. Stop the temporary check when done.
- Use `--stage PATH_TO_C153-release.zip` to restore a missing local release directory. For standalone replay extract the archive and run `python -B amemori_release153.py --serve` from it with Python 3.11 or newer. This GET-only snapshot excludes other actors, local film caches, manual marks and game saves.
- The [portable GLB](https://drive.google.com/file/d/1mD2gceqIJjgoiAJ8rfHvO2qy-oYewxxW/view?usp=drivesdk) has both palettes and 158 actions. The [editable Blender file](https://drive.google.com/file/d/1UvxnuWMVIIFlFZ_HseW96gr7eMyBF53V/view?usp=drivesdk) has Original and seven rehearsal actions. These include resting trim placement. The room uses its own 1,654-clip input and builds the procedural locks, shading and gravity at runtime. Substituting the portable GLB would apply fitting twice.

## Repair history

Use the [mounted lab](../../../tools/acg-character/c150_lab.py) to trace the actual changes. The lab keeps its legacy C150 directory and 828C input. Its Amemori override applies hair, earrings and trim in that order, then labels the player. Preserve the hard-linked source. For comparison append `&hair=c150`, `&ear=c151` or `&trim=c152` to the fitting URL to isolate earlier layers. These switches are diagnostic. Use the pinned launchers for exact rollback.

| Layer | Failure and repair | Review |
|---|---|---|
| [C151 hair](../../../tools/acg-character/amemori_hair.py) | A generated emissive crown formed a pale band over the authored locks. Removing it exposed a gap below the bun. Recess the support, match the deep violet shading and retain orange accents, knot, flyaways and swing. Tuck the two exposed tips under the travel hat. | [Hair checks](../../../.agents/skills/blender-anime-character/references/targeted-repairs.md#hair-and-insignia) in both profiles, both styles and after removing the hat. |
| [C152 earrings](../../../tools/acg-character/amemori_earrings.py) | The braided drops rotated about 3 cm above the visible studs. Seat each stud on the earlobe, anchor seven braid sections and the bead to it, then settle in world gravity. | Check both sides, root gap and stud-to-bead length during idle, gait and swing. Hold the support still for one second with dynamics running. Test paused redraw separately. |
| [C153 trim](../../../tools/acg-character/amemori_trim.py) | Four tassels pivot at their caps. Keep lantern cords routed over side pockets and swing the free sections. Derive handheld case and strap anchors per outfit. Carry screen and controls with the case. Pin both rear belt ends, transport clasps and join ribbon surfaces to their borders. | [Suspended trim](../../../.agents/skills/blender-game-motion-extended/SKILL.md#suspended-trim) checks cover edge swaps, root separation, stops and pack removal and remount. |

## Checks and rollback

Run `python -B tools/acg-character/check_trim_handoff.py` for the [offline evidence audit](../../../tools/acg-character/check_trim_handoff.py). It needs the staged release and `.local/release-c153-20270102`. It checks the frozen Drive receipt and selection, both archives against their embedded and external inventories, the paired PNGs and recorded geometry. Add `--live-lab` to compare the 19829 actor, viewer and labelled player. Use the served digest for the labelled player. The pre-label source digest differs. This command neither publishes nor queries Drive. Recheck the remote selection before future publication.

The selected room matched all 44 detail and action renders and 29 wardrobe renders from the source lab. The 64 measurements include both styles, remounts, 57 frames across idle, run and two-handed sweep, and a held pose. All three lab roles passed both styles and pack removal and remount. Blender 5.2.2 reopened the file and checked 44 fittings and three posed frames. No new full-skin collision or sustained frame pacing claim is made. Existing contact limitations and Unity acceptance remain open.

The release and review ZIPs, preview, current files and [C150 backups](https://drive.google.com/drive/folders/1UnKd5WY00AddKNyV875lk8D6q1b7F44K) were checked by Drive ID, parent, size, SHA-256 and mounted readback. See `.local/release-c153-20270102/drive-verified.json` and the member lists for CRC and hash checks. [C150](release-C150.md) remains available on its original launcher. For an authorized rollback restore the two models in place first, verify them and restore the previous selection JSON last.
