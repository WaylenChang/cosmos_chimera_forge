# Measured support preview

[Amemori](http://127.0.0.1:19858/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit) · [Roen](http://127.0.0.1:19858/character-skill-demo.html?character=chr_protagonist_roen&version=local:chr_protagonist_roen:astra_fit) · [Yeh](http://127.0.0.1:19858/character-skill-demo.html?character=chr_protagonist_yeh_chengxi&version=local:chr_protagonist_yeh_chengxi:astra_fit) · [Control](shared-motion.md)

Local experiment. No adoption, export or Release change. The [receipt](../../../Art/_incoming/astraArt18/fitting/shared-motion-828-ik/motion.json) identifies the tested meshes and inputs. Keep the sibling on port 19858 and the original on 19857. Do not rebuild or restart either during an audit.

## Editing

Use [shared_motion.json](../../../tools/acg-character/shared_motion.json) for shared edits, by_profile.height_cm angles per measured centimetre and role overrides in that order. Leave legacy gait gains alone. This preview ignores them and rejects gender, weight and muscle curves. The builder reads the 828C bank and uses the existing shared preview as a pinned geometry and channel layout template. Rebuild only the sibling with the commands below. Reload the preview after a rebuild.

    python -B tools/acg-character/support_room.py --build
    python -B tools/acg-character/support_room.py --serve

Use --serve only if absent. Check with --live. To repeat this build's offline comparison, run python -B Art/_incoming/astraArt18/fitting/shared-motion-828-ik/acceptance/review.py. Its unchanged-channel assertions describe this specific edit. Preserve unique receipts before testing new edits.

## Coordinates and constraints

The fitting surface spans 166.81, 165.53 and 165.78 cm in Amemori, Roen and Yeh order. The measured segment lengths, hip widths, ankle-local bounds and four heel-to-toe stations per side come from indexed meshes and inverse binds. Forward and rear extents are relative to the ankle in standing model axes. Local XYZ uses the actual foot bind axes. Barefoot sampling uses the lower 26 cm of the body mesh. The player selects original, alternate or off rotation arrays when visibility changes. The GLB alone contains the original shoe solution.

The [solver](../../../tools/acg-character/support_ik.py) samples weighted geometry at native keys, holds world foot orientation and toe animation, and projects the existing knee pole onto the new reach plane. It corrects penetration and eases out positive gaps from 4 to 16 mm. Jump samples 10 through 21 are protected for this bank. Recheck that interval on a new source. No world anchor, horizontal lock or terrain query is applied. Arbitrary interpolated times may still penetrate. The two-bone solve cannot close unreachable gaps.

## Evidence and limits

See [per-action results](../../../Art/_incoming/astraArt18/fitting/shared-motion-828-ik/acceptance/results.md) and [both feet and all variants](../../../Art/_incoming/astraArt18/fitting/shared-motion-828-ik/acceptance/comparison.json). All 158 time grids matched per actor. Idle and the other 152 unaffected actions retained their core channels. A known-angle test covered shared, measured-height and local edits. Yeh retained both jump arm tracks. IK changes rotations only. Disabling legacy excursion gains restores donor root excursions. Against 19857 the largest absolute root component change is 1.298 mm and hip component change is 3.237 mm. Fore-aft translation is unchanged. Ankle vertical span changes by up to 32.67 mm as low poses clear the floor. Peak running and jumping clearance is unchanged by IK and foot orientation error stays below 0.00001 degrees.

[Original shoe walks](../../../Art/_incoming/astraArt18/fitting/shared-motion-828-ik/acceptance/walk/progress.log) use the dressed player. [Switch captures](../../../Art/_incoming/astraArt18/fitting/shared-motion-828-ik/acceptance/switch4/) sample four rendered frames per selection with the current actor. Earlier probes retained a stale view. These captures do not prove uninterrupted blends. Roen still places both hands near harness hardware in the crouch. [Short playback](../../../Art/_incoming/astraArt18/fitting/shared-motion-828-ik/acceptance/live/progress.log) missed 30 FPS on all roles. Short runs overlapped another diagnostic and cannot establish a performance regression.

The [terminal audit](../../../Art/_incoming/astraArt18/fitting/shared-motion-828-ik/acceptance/audit/status.json) completed five phases. Read the adjacent shoe, contact and performance summaries together. Amemori webbing was excluded. Use the [horizontal follow-up](stance-xz.md) for slip and the [physical profiles](body-profile-1229.md) after resizing.
