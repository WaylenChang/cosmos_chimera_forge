---
name: character-playback-audit
description: Profile live character cloth, audit fixed-step viewer timing and worker fallbacks, and separate frame pacing from physical, draw and pixel parity. Includes offline Amemori timing checks.
---

# Live character playback

## Choose the comparison

Resolve the [selected room, visual target and motion baseline](../../../MEMORY.md) separately. Verify the candidate against its own manifest and served bytes. Use the actual viewer, default outfit, pack, camera, detail and collisions. Preserve the requested physics budget. A solver redesign with explicitly relaxed substeps needs new motion and contact evidence. Never transfer that allowance to a parity task.

- **Equivalent computation** — Match [each physical tick](../blender-game-motion-extended/SKILL.md#fixed-step-physics), contact decisions, skinning and output. Exercise the new path on the dressed actor and record actual invocation, fallback and completion counts. Zero invocations invalidate an acceleration claim even with perfect images.
- **Changed dynamics** — Preserve the skeleton inputs, motion range and timing. Compare [final dressed geometry](../gravity-drape-review/SKILL.md#focused-regression), folds, nonrigid response, settling, seams and new contacts at the same steps. Report altered integration, proxy coverage and any artistic reconstruction. Draw count and unchanged topology cannot certify quality.

## Isolate the bottleneck

1. Profile the full tick. Separate integration, body fields, packing, joins, pressure, final surfaces, trim, uploads and rendering. Map overlap before adding durations. Compare the critical path with 33.33 ms. Check total time after each change in both orders on the same browser. Keep diagnostics out of timed runs.
2. Follow [worker ownership](../character-room-review/SKILL.md#parallel-solvers). Key reuse by pose generation, skeleton, bind transforms, source buffers, weights, indices and layout. Invalidate when any producer changes. Test oversized layouts, singular frames, remounts, slot reuse, stalled writers and recovery.
3. Stage speculative fits in scratch space. Validate actual current pressure before publishing. On a push, discard all dependent work, restore the prior state and refit without a second integration. Recheck contact after each wall change. Exercise accepted and vetoed paths.
4. For GPU trials count readback, synchronization, strain vetoes and CPU retries. For generated players verify the owning scope, all embedded kernels and actual worker execution. Stop tuning a faster isolated phase when the dressed comparison regresses. See [measured failures](../../../docs/pipeline/characters/live-cloth.md#performance-decisions).

## Separate parity evidence

Match entry route, prior clip, same event yields, time origin, clock injection, visibility and warm-up. Test direct launch and in-room selection separately. Check bones and loads before attributing drift to physics. Compare the ordered submissions including duplicate draws, render state, targets, raw native pixels and encoded images separately. Repeat the control across mounts and compare in one document with cleared targets. Keep every strict mismatch with coordinates and channel deltas. A repeat failure on the control narrows attribution. It cannot waive the requested gate.

## Live measurement

Reuse one idle dedicated browser. Serialize tests. At 1× measure elapsed wall time, simulation advance, fresh viewer renders, body and worker completions in the same window. Keep startup, warm-up debt and recovery. Exclude precomputed playback, profiling, frame capture and repeated UI redraws. Verify current inputs and errors before counting completions.

For the Amemori [time415](../../../tools/acg-character/time415.py) protocol use 1160 × 820 at DPR 1, 96 warm-up steps and up to 45 s of natural catch-up. A strict interval needs at least 20 s, one new 1/30 s step per paint, at least 30 FPS within 0.3% of 30, both endpoint debts below one tick and at most 1 ms growth. Check expected draws by build and clip. The 419 inserts change climb counts. Removing a separate cuff changes them again.

Report **interval**, **pacing** and **repeatability** separately. Give median, p95, worst fresh-frame gap, peak debt, recovery and gaps above two ticks. Preserve first failures alongside repeats. Count zero-time redraws separately for [live gait switches](../blender-game-motion-extended/SKILL.md#gait-transitions). Even when average throughput recovers, report any strict failure, long pause or incomplete blend. These are viewer renders, not display scanout.

## Continuous fitted checks

Use the [empty-hand screen](../../../docs/pipeline/characters/duo1230.md#reading-the-evidence) only on its allowlist. Keep the fitted object stable across ordinary frames and rebuild on actual wardrobe changes. Count replacements, long intervals, history loss and clock drift. A faster isolated fit can still miss the frame budget.

Separate fresh timed runs from geometry probes. Replay from entry through wrap and the next tick. Track occupied endpoints, confirmed intervening intersections and unresolved brackets separately. Linear swept triangles cannot certify a nonlinear trajectory. Inspect the dressed result at the worst frames. Keep skin, hands, clothing, equipment and deliberately overlaid artwork distinct. Never count repeated occupied ticks as independent incidents.

For compact previews use the [draw and restoration checks](../character-model-delivery/SKILL.md#gate-a-render-optimization).

## Preset recovery

At preset launch reacquire the mounted view after the click. Accept a replacement only with the expected starting clip, skeleton and slot. Fail unexpected replacement during playback, skipped counters, missing wraps, non-finite poses or absent draws. Preserve the interrupted run and revalidate its completed rows against raw records. Resume only the missing slots in a separate directory. Merge by preset identity, ordered clip list and stage, including last-to-first joins. Compare newly flagged and resolved joins separately. See [822D recovery and 823F](../../../docs/pipeline/characters/motion823.md#recovery-of-the-822d-batch).

## Continuous weapon playback

If a cold comparison fails before the first pose, record the script responses, load order and first error. Retry separately in the same test session and retain both outcomes. A successful reload cannot establish the cause of the failure.

For the [812 recorder](../../../tools/acg-character/motion812_check.cjs) and compatible successors retain first-pose latency and start at live tick zero. Prepare shaders, bindings and pools on disposable actors. Clear their ownership and give the live actor fresh physics. Confirm the requested preset actually plays in order. Keep diagnostic stepping, parity, capture and real time separate.

- Use submissions 0–726 and 96–726 for cold and warm measurements. Each window needs at least 20 s, 30 ≤ FPS < 30.09, endpoint debts below one tick and growth ≤ 1 ms. Require consecutive paints, body and all three completion counters with unchanged initialization, valid draws and no errors. Both windows must pass and no cold gap may exceed two ticks. Keep repeat runs separate.
- A callback trace can expose stalls or skipped beats. Pair a busy run with an isolated replay in the same session and retain both. Count [combat phases](../character-room-review/SKILL.md#combat-comparisons) separately from fresh renders and completed physics steps.
- Trace a stall from input through pose sample, last matching worker completion, render entry and submission. Capture scheduling and CPU activity during the incident. Waiting includes preemption. Avoid attributing the whole delay to solver computation. Compare both orders at similar load. Preserve the original collisions, steps, surface detail and history.
- Compare ordered and named mesh results separately when traversal changes. Check unique identities, transforms, bones and geometry before reporting equivalence. Retain raw mismatches and test pixels separately. See [failed alternatives](../../../docs/pipeline/characters/equipped-lessons.md#playback-failures).

From the repository root, run [audit_submissions.py](scripts/audit_submissions.py) on a single-stage review directory containing `review.json`. Use the stage itself for 812 and its batch subdirectory for 813–815. Diagnostic entries without timing fields are excluded. Pass the expected number of timed runs to catch partial batches. Exit 0 means every recorded interval passed, 1 means timing failed, 2 means evidence was inconsistent or unavailable. Verify launch coverage separately with the owning stage.

```powershell
python -B -X utf8 .agents/skills/character-playback-audit/scripts/audit_submissions.py Art/_incoming/motion815/815f/timing --expected 8
python -B -X utf8 .agents/skills/character-playback-audit/scripts/audit_submissions.py Art/_incoming/motion815/815f/isolated --expected 2
```

## Recheck saved runs

From the repository root use Python 3.11+ and [audit_playback.py](scripts/audit_playback.py) for saved 419–428 rooms. It checks the current local manifest, served hashes, default 414 outfit, raw ticks and matching timing summaries. It does not start a room. The supported clips are walk, run, climb, get-up and axe dash. For 427/428, expect four fewer draws and 14,720 fewer triangles after cuff conversion. Confirm each new clip against its own render. Only the 427 live switch interval has been measured for this painted topology. Other draw counts are predictions from the same mesh change. The older climb assertion in `time415.py` predates this change. Keep unknown layouts separate.

```powershell
python -B .agents/skills/character-playback-audit/scripts/audit_playback.py 426
python -B .agents/skills/character-playback-audit/scripts/audit_playback.py 427
```

Review every matching interval and any excluded captures. Gap statistics are in milliseconds. Debt and time to recover from peak debt are in seconds. A null recovery means the interval ended before recovery. Exit 0 means all audited intervals met the strict screen, 1 includes failed intervals, 2 indicates missing or inconsistent evidence. Check action coverage separately. For interrupted jobs verify the terminal receipt and [recover only the failed stage](../character-room-review/SKILL.md#capture-recovery). Never infer a visual pass or Release choice from timing.
