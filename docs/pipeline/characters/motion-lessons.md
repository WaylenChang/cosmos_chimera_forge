# Character motion evidence and recovery

For independent static work, follow [input isolation](static-fitting.md#independent-art). The recovery steps below apply to existing assets and motion evidence. For local Astra derivatives use the [fitting handoff](static-fitting.md#local-studies) and [40b transfer lessons](astra40b-lessons.md).

## HTML playback

Resolve the action in [MEMORY.md](../../../MEMORY.md). For equipped branches, preset playback, cold starts and the 811 social layer, use [equipped lessons](equipped-lessons.md). For the 414–428 timing series use [live cloth decisions](live-cloth.md#performance-decisions) and the [playback audit](../../../.agents/skills/character-playback-audit/SKILL.md). [105 recovery](playback105.md#resume) belongs to the earlier solver. Keep the [93–96 clock and timing controls](playback96.md), [97 collision kernels and timeout failures](playback97.md) and [98–100 solver and preview experiments](playback100.md) as history. Preserve the unresolved [92 contact findings](silk92.md). A parity pass can reproduce existing defects.

## Amemori secondary motion

Use [current working copies](../../../MEMORY.md#amemori-working-copies) for 414–428, including the [equipment rollback](live-cloth.md#equipment-rollback) and [sleeve regression cases](live-cloth.md#sleeve-regressions). Keep the following earlier evidence available.

For 155 use `python -B tools/acg-character/resume_drape155.py --live`. Preserve the soft bends in 154 and check both tips for outward lean. Limit collision review to sleeves against arms. For 105 use `python -B tools/acg-character/resume_live105.py`.

### Early sleeve controls

- **Historical sleeve guidance.** See [58q](tailor58.md) for run and [57p](tailor57.md) for idle and walk. The 58q room includes both unchanged 57p clips. Reject the 57p run. Both candidates are local, pack off, pending visual review. Run `python -B tools/acg-character/verify_sleeve58.py` from the root. Add `--live` only for 58q on 18456.
- **Sleeve corrections.** Preserve the authored swing and fabric area. Fix self-crossings and cuff shrinkage together. The user saw a detached hem despite joined seams. Keep one continuous fall under gravity, hand acceleration and tension. [56g](tailor56.md) supplies loaded paths and motion history. Keep [55b](tailor55.md) for continuity and [54d](tailor54.md) for acceleration.
- **Amemori T cycle.** [53](tailor53.md) remains a separate study. Run `python -B tools/acg-character/verify_sleeve53.py`. Preserve the [confirmed opening](tailor43.md) and each style's front cut. Keep wider arm endpoints exclusive to the study. The user requested gait transfer. Neither study has visual approval.
- **Historical gait control.** [Tailor 39](tailor39.md) is the early walking and running reference. Verify with `python -B tools/acg-character/resume_tailor.py --live`. [40](tailor40.md) was rejected. Keep studies separate from the selected Release and Paint reference.

## Motion 36 recovery

## Restore the right inputs

From the repository root run the following read-only discovery. Unicode escapes identify existing Drive names independently of shell encoding.

```powershell
python -B -c "from tools.project_drive import project_drive_root as root; p=root()/'characters'; print(*p.glob('*/\u5168\u89d2\u8272\u63a5\u624b\u7d22\u5f15.md'), sep='\n'); print(*p.glob('chr_protagonist_*/\u76ee\u524d\u63a1\u7528\u7248\u672c.json'), sep='\n')"
```

Read the handoff index first. Follow each adopted pointer and verify model, rig, motion, scripts, dependencies, review and recovery hashes. Consult backup volumes if restoring. Never infer the current version from a dated release name. The roles are `roen`, `amemori_sumiha` and `yeh_chengxi`.

The local `Art/_incoming/` tree is ignored by Git. If absent, retrieve matching artifacts or rebuild in a separate staging directory from verified inputs. A recreated run needs new evidence. Preserve character data and the original runs. For pass 36 specifically, resolve these dependencies relative to `Art/_incoming/current`.

| Input | Purpose |
|---|---|
| pass30/show/models.json and pass30/*/candidate | SHA-256 for six preview GLBs, distinct from adopted source files |
| pass30/show/media, pass31/show/media, pass36/show/sources.json | Procedural gear and field tools, creature previews and generator provenance |
| pass31/*/external.py, pass31/roen/distance.py, pass32/roen/scan.py | External body and distance routines used by the local harness |
| pass36/server.py, show, per-role fix.js, handles and grips | Shared viewer and corrections. Inspect server routes for earlier fallback grips, root viewer, shaders and vendor dependencies |
| pass36/dense/version.json | Partial source fingerprints. Also record imported scripts, tool GLBs, viewer, shader and model hashes before future runs |

For Motion 36 reproduction retain style 05. Roen uses silver gray, cyan accents and small orange pieces. Amemori uses plum, amber and vermilion. Yeh uses marine blue, white and a red scarf. Check full body, facial shading and skin at both LODs. Preserve character-specific contrast.

## Inspect before editing

```powershell
python -B tools/acg-character/inspect_motion_run.py Art/_incoming/current/pass36 --json
python -B tools/acg-character/test_inspect_motion_run.py
```

The inspector understands the pass 36 schema, verifies recorded source and model bytes and separates frames, hands, raw contacts and item pairs. Exit 2 indicates incomplete or inconsistent inputs, 1 indicates detected body or loadout violations with complete inputs, 0 means the diagnostic finished without these flags. None grants release. Check issues and known failures together. Keep unknowns separate from zero. The inspector reads saved data and cannot establish that a process is alive, test geometry or certify evidence freshness outside the manifest.

Use `index.html`, `progress.html`, `dense/log.txt` and the individual JSON reports. Check the process and command line before restarting. Avoid automatic retries on observation timeout. The audit writes reports and can overwrite evidence. Copy only inputs into a new pass, update routes, version checks, paths and report labels, and test one high-risk scene first. Reuse the same CDP session. Freeze all contributors before the integrated run. Keep each agent's experiments apart from common code. For long jobs follow [project instructions](../../../AGENTS.md).

## Recorded regression cases

Motion 36 was selected as the viewer Release with known QA failures. See the [later candidate and changed overlap preference](motion39.md) before continuing. These counts are observed body-intersection frames in the integrated main mesh, not LOD1 clearance. Recompute for each new revision.

| Character | Seeded changes, 296 | Re-interrupts, 76 | Full clips at 30 Hz |
|---|---:|---:|---|
| Roen | 0 | 0 | 0 / 2,129 |
| Amemori | 38 | 2 | 136 / 1,905 |
| Yeh | 18 | 2 | 140 / 1,902 |

- Replay Amemori at finalcheck index 117, banner plant to mining at 0.1667 s, and dense index 254, one-handed sword to greatsword at 1.2333 s. Replay Yeh at finalcheck index 22, block to greatsword at 0.2000 s. For Yeh also replay dense indices 220 and 221 at 0.2000 and 0.2333 s. Include adjacent frames and unaffected controls. Preserve the input history and time step, especially for rate-limited joints.
- The completed dense run flagged 5, 0 and 209 joint steps over 30 degrees for Roen, Amemori and Yeh respectively. These count joint events, not distinct frames or calibrated anatomical violations. Inspect `jumps.json` alongside body reports. The zero for Amemori coexists with 136 self-crossing frames.
- Seed 739 sampled 37 changes, 8 poses each, only 32 distinct destination scenes. Each role had 128 equipped frames and 90 visible weapon/tool frames. In finalinterrupt, 28 to 198 ms fell before the 200 ms equip delay. All 76 samples per role had zero weapon/tool hand measurements despite 12 equipped frames. Add post-visibility interrupts, same-loadout carryover, mid-blend interruption and re-entry after actual contact. Pair random trials with all legal edges, trigger frames and swept collision checks.
- Main and LOD1 scene playback covers functionality. Dense, finalcheck and finalinterrupt geometry reports are separate. Raw intersections include finger candidates. Body, hand-object and gear-gear outcomes must remain distinct. Always compare additions and removals, not just totals.

## What changed the result

| Failure | Repair or test |
|---|---|
| An early angle fix reduced twist but introduced new self-crossings | Check auxiliary shoulder and elbow volumes, adjacent segment quaternion paths, wrist limits and skinned geometry together. Compare consecutive quaternions with sign continuity. Reset motion history on seeks, clip changes and backward time. Reproject both grip constraints after damping. |
| Amemori's forearm jumped almost 176 degrees between 30 Hz samples | Rate limiting reduced that jump, but the dense body scan still failed. A velocity cap can shift work to the upper arm. Recheck acceleration, torso, contact and cancellation after each adjustment. |
| Roen's sparse thumb vertices exaggerated gaps | Compare surfaces, not only vertices. Check residual palm weights. Interpolating finger closure with handle roll reduced the local five-weapon support-hand gap to 0.173 mm. That result excludes the new pickaxe and cannot establish pressure. |
| A near-zero two-hand target error still put the pickaxe through skin | Separate the roughly 40 mm end collar from the tapered shaft. In the local model use main/support stations +80/-170 mm for Roen and Yeh, +105/-185 mm for Amemori. Use the right hand closer to the head. Refit each regenerated mesh. The isolated 48 visible poses per role still had finger contacts to adjudicate. |
| Item avoidance missed the opposite fingertips or pommel | Include each distal finger, off-hand, legs, guard, tip, butt, shield rim and straps. Moving both greatsword stations together retained the 160 mm span. Check all new contacts and avoid forcing the wrist. |
| Shared clips gave tongs a hammer swing and treated different kitchen tools alike | Separate support and lift from strike. Check jaw closure, workpiece, cutting board, liquid, net resistance and line tension. A supported pose is an approximation until actual task evidence exists. |
| Force peaks came from frame discontinuities | The local calculator approximates a uniform shell and compares 0.5 and 1.5 kg on the same path. These are sensitivity cases. Inspect the raw pose pairs, time steps, mode changes and contact conditions before attributing a spike to impact. |

Follow [human operation](../../../.agents/skills/blender-anime-character/references/human-tool-motion.md) and [formal review](../../../.agents/skills/blender-anime-character/references/quality-gate.md). Keep renderer-only modifications, unmeasured loads, ambiguous finger overlap, missed surfaces, absent continuous tests, incomplete 1x observation and untested Unity behavior explicit.

