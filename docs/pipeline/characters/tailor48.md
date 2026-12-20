# Tailor 48 gravity and pose control

[Open the interactive cycle](http://127.0.0.1:18393/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&pose=sleeve). Select the arms-out icon under basic motions to replay. It uses the native button, tooltip, pressed state and playback controls. [47](tailor47.md) remains the geometry control. Its launcher shares the new icon.

The user's sketch illustrates a direction. Favor a natural hang over matching its exact folds. Retain the cut, cloth quantity and cuff axis. Apply extra downward displacement to free fabric late in descent and early in ascent. Ease the pull at the arm band and smooth neighboring sections before projecting lengths. This controlled study uses a damped pose guide and world gravity offsets. It does not simulate arbitrary actions.

Evidence lives in Art/_incoming/astraArt18/fitting/tailor48b/bake. Keep tailor48 as rejected evidence. The first solve overextended the mid-panel near half descent and was stopped during the alternate capture. The later onset in 48b resolved that error. At frame 93 on the original style, the lowest point relative to the row 10 rim sample dropped 12–16 mm farther per panel than 47. This relative measure is not absolute world travel. Preserve the 47 limits on interpreting sampled paths and contact.

## Replay

Use the [47 procedure](tailor47.md#reproduction) with --version 48 on both solver and viewer commands. The solver and viewer are separate siblings. The default 48 viewer reads tailor48b/bake.

    python -B tools/acg-character/tailor47.py --version 48 --check Art/_incoming/astraArt18/fitting/tailor48b/bake
    python -B tools/acg-character/tailor47.py --version 48 --serve
