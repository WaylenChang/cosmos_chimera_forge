# Two-handed melee review

[828C / A / B](http://127.0.0.1:19831/compare?weapon=axe_hammer_2h&view=poles&role=atk_front&trail=1&rate=0.5) · [Continuous chain](http://127.0.0.1:19831/compare?weapon=spear_2h&view=chain&role=atk_jump&queue=atk_jump_right,atk_sweep_r,atk_dash&repeat=0&rate=0.5) · [Sparring](http://127.0.0.1:19831/?weapon=axe_2h&version=PB&opponent=scythe) · [Log](http://127.0.0.1:19831/status)

This is an independent 53-joint mannequin study. The 828C, R10, earlier family banks, selected fitting model, origin and personal markings remain separate. All six families use the same controls and the original browser. Choose the three-way view for a synchronized solo take or the chain view to compare A playing the full takes with B making a moving transfer. The clocks diverge on purpose after a queued cut. For an unqueued recovery turn repeat off. The button for the working point tracks the physical head, hook or tip. The duel schedules attack and pursuit and uses its existing capsule proxy. A miss is possible, including when the target evades. Arbitrary attack orders belong to the comparison room.

## Scope and inputs

The heavy group in motion.py agrees with the mounted tools. Start with catalog.actions and catalog.combo. Include generic menu aliases and resolve ownership against each mounted prop. The hammer pursuit is chr_atk_dash. The two compatibility IDs chr_atk_axe_hammer_2h_dash and chr_wpn_axe_hammer_2h_block carry the axe. The front and sweep melee aliases carry the hammer, while melee_burst carries the axe. The five ranged branches of spear, banner and staff are recorded separately. Keep sword R10, dual wield, shield, one-hand, chain throw and dedicated ranged loadouts out of this overlay.

| Loadout | Public | Attacks | Orders | Moving transfers |
|---|---:|---:|---:|---:|
| axe_hammer_2h | 41 | 21 | 441 | 361 |
| axe_2h | 41 | 21 | 441 | 361 |
| spear_2h | 40 | 19 | 361 | 289 |
| banner_2h | 39 | 19 | 361 | 289 |
| staff_2h | 38 | 18 | 324 | 256 |
| scythe | 38 | 19 | 361 | 289 |

The user selected the original movement and timing. Every public take has a mounted 828C source at 30 Hz, including the short scythe reap and spear thrust phases. No missing public action required an external donor, new video reconstruction or actor prompt. Prior KayKit mappings and displayed videos belong to separate studies. No performance is attributed to a video or an unobserved source. The 828C control transfers rotations relative to the original inverse bind and preserves hip and tool travel on the review skeleton. Different limb lengths can separate its hands from the shaft.

A resamples each source at 120 Hz, estimates sliding stations in the original tool frame, fits the two arms and wraps all digits. A real-time browser check plays the public clips in parallel and records the loaded hashes before B reads A. B rebalances support, moves yaw into flight, absorbs landing through the legs, delays upper body response, adjusts hand roll and elbow poles, and restores common stance and movement samples. Tool mass, balance, inertia and braking effort are estimates. A heavy head loads the wide carry and narrows the grip under acceleration. Spear drive, the banner surface, staff head and scythe hook have independent geometry. The estimated working point and primary event are review markers. The player has no full per-hit damage model.

B records 10 stance changes per family. Spin entries and exits pass through their actual opening and finish phases. A moving connector shares two source samples on each end, including the target displacement. Read depart and resume from the selected bank. A late input goes through recovery. Use the same resolver for aliases, armed idle, guard, hit and crouched variants. The viewer retains fractional time, actor offset and the unconsumed part of the next clip.

## Verification and replay

Use the original dedicated CDP session on 19383 and the running lab and sibling on 19829 and 19831. Run these commands from the repository root for an intentional rebuild only. Preserve the current banks before regenerating them. The Python supervisor records progress and sends a desktop alert on worker failure or timeout. Use separate runs and review A before B. B includes measurement. The clearance stage preserves the first measured B banks in the first directory. It trials a coordinated rotation about the shoulder line, elbow swivel and a second support correction. It protects shared keys, evaluates the changed samples and rejects a trial that adds crossing samples or exceeds the local grip, slide and floor limits. It repeats full readback, both player checks and packaging. The balance stage preserves the clearance parent. It retries weight transfer on the original tread path and protects both velocity samples, with at most 1.5 mm additional cumulative shoe travel per accepted trial. It also tests the original hand placement in the legacy axe block. Keep any unresolved cases in review. The audit stage repeats measurement, browser verification and packaging without rebuilding.

```powershell
$r = 'tools/character-room/animation-lab/sparring/rebuild'
python -B tools/acg-character/check_greatsword_handoff.py --live
node $r/poles_capture.cjs
python -B $r/poles_job.py self-test
python -B $r/poles_job.py A
node $r/poles_snap.cjs proto
python -B $r/poles_job.py B
python -B $r/poles_job.py clearance
python -B $r/poles_job.py balance
node $r/poles_snap.cjs poles
node $r/poles_controls.cjs
python -B $r/poles_report.py
```

Look under .local/rebuild40/poles. Inventory maps each public ID and excluded branch. Public compares contact and slip per action. Review lists all B takes including transfers, sorted by surface crossings. Each audit JSON records per-pair intervals with exclusive ends, indexed in samples at its stated rate. The ZIP contains all eighteen GLBs and audit evidence. The running lab, source captures, scripts and personal selections are separate.

The surface test checks all weapon triangles against all rigidly owned mannequin regions using bidirectional edge tests. It exempts hands and fingers against the central shaft. The crossing count is unique per sample. It cannot detect pure containment, coplanar rubbing, crossings between sampled times, correct pressure at each finger or clothing contacts. Palm offsets and finger radii are separate diagnostics. Shoe travel follows the lowest material vertex across each interval with both endpoint heights at most 12 mm. A and B use 120 Hz keys and local interpolation at 240 Hz. B fixed uses A intervals and vertices. B actual reselects both. The original control uses 30 and 60 Hz and contains in-place gait tracks. Root travel, pivots and deliberate sliding affect comparisons. Load projection uses a 54 kg body and is a kinematic estimate. Values outside the stance may occur on dynamic turns.

Inspect the residuals in the report before adopting a take. This review does not establish clean skin contact, production character fitting, live cloth, weapon damage, sustained live physics, Unity playback or release approval.
