---
name: blender-game-motion-extended
description: Create or repair game actions, locomotion, tool use, weapon grips, shield interactions, wrist and forearm motion, climbing, swimming, cancellation and interrupted transitions. Diagnose elbow inversion, shoulder twist, stiff digits and male motion capture adaptation. Audit integrated character previews.
---

# Game motion

1. Apply the [character handoff](../blender-anime-character/SKILL.md#handoff). Map exact clip IDs, intent, entry pose, contact, hit, release, cancel window and recovery. Retiming requires event updates. Follow [source coverage](../blender-anime-character/references/motion-source-coverage.md).
2. For every held item, read [human operation and loads](../blender-anime-character/references/human-tool-motion.md) and [collision and transition rules](../blender-anime-character/references/motion-source-coverage.md#held-objects-and-transitions). Check the actual task before reusing a clip. Test the most constrained pose first.
3. Classify locomotion from foot contacts. Walking needs alternating support and double support. Ordinary running needs flight, single-foot impact absorption, arm swing and appropriate lean. Compare cadence, stride, speed, slipping, weight transfer, starts and stops against character scale and human reference. Changing playback speed alone is insufficient.
4. Compare similar clips side by side. Enter from the evaluated preceding pose. Test normal completion, cancellation, repeated triggers and re-interruption. Check lingering pose or cloth weights, direction, support and object attachment. Retest after integrating shared code and per-character corrections.
5. Use [joint diagnostics](../blender-anime-character/references/human-deformation.md) for volume loss, digit synchrony, IK and rotation discontinuities. Consult [secondary motion](../blender-anime-character/references/targeted-repairs.md#secondary-motion) when transferring state between views.
6. Use [character-room-review](../character-room-review/SKILL.md) for current integrated candidates. For the historical Motion 36 schema only, run `python -B tools/acg-character/inspect_motion_run.py Art/_incoming/current/pass36` with the actual run directory. Use [the handoff guide](../../../docs/pipeline/characters/motion-lessons.md) to interpret output. This diagnostic cannot grant acceptance.
7. Complete the [motion review](../blender-anime-character/references/quality-gate.md#motion-checks) and [character acceptance](../blender-anime-character/SKILL.md#motion-acceptance). A missing export, load reference, angle curve or playback remains pending. Preserve known violations as failures.
