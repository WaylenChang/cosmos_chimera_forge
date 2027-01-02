# Long reach, open palm and hook return

D is a local review sibling of [C](poles_c.md) on the original 53-joint combat mannequin. It adds four banks to the same player on 19831. Long axe and axe hammer retain C. No change to the fitting model, saved marks, original 828C motion, greatsword R10, archived A/B/C or adoption state.

## Inspect

- [Spear thrust and reference](http://127.0.0.1:19831/compare?weapon=spear_2h&view=reach&role=atk_dash&film=refn53&sync=event&rate=0.5)
- [Banner and spear turn](http://127.0.0.1:19831/compare?weapon=banner_2h&view=reach&role=atk_sweep_l&film=nio18&sync=event&rate=0.5)
- [Staff cast](http://127.0.0.1:19831/compare?weapon=staff_2h&view=reach&role=atk_rise&film=soloStaff&sync=event&rate=0.5)
- [Scythe hook](http://127.0.0.1:19831/compare?weapon=scythe&view=reach&role=atk_reap&film=e36&sync=event&rate=0.5)
- [Early cancel](http://127.0.0.1:19831/compare?weapon=scythe&view=linkD&role=atk_reap&queue=atk_dash,atk_whirlwind&repeat=0&rate=0.5)
- [Mixed sparring](http://127.0.0.1:19831/?weapon=staff_2h&opponent=scythe&version=PD)

The movie pane uses a playback cue in each attack. The local video is a timing and posture reference only. Existing saved cuts take priority. Default anchors are estimates, especially with occluded hands. The original mounted 828C performance through C supplies all animation data. Local frames and mounted previews were inspected. No video motion was imported and no new donor was used. For a single action use event sync to align the beat or seconds to inspect the original speed. Use the hilt camera for finger release and regrip. The element button hides the spell without changing the weapon trace.

## Motion and review

The spear and banner shift the left palm to the butt, widen the right guide first and then let the pole slide forward. The guide opens on five spear and two banner attacks. The banner supports the pole longer. Distances measure local forward travel from the hips at the recorded impact key. They are independent of root travel and the size of the target.

The staff combines a planted step, opposed chest turn, short check and seven open-palm releases. A rising strike raises the head while the sweep drives down. The scythe edge passes the target before a delayed reverse roll and draw. Its reaping stroke has a deeper pull than its other cuts. The demonstration uses cyan and gold for the staff and purple and red for the scythe. The shared WebGL pass samples the baked blade and wrist curves in local space. Seeking, pausing, repeating and queuing do not depend on past particle state. The physical hit test uses the baked weapon segment. Elemental visuals add no damage or status rule. A standalone GLB contains the movement and cues, with the procedural effects in the player.

The spear footage covers thrust rhythm (nio17), a driving step (refn53), turning sweeps (nio18), overhead action (nio19) and the tempo of a flurry (nio40). The last is only a cadence reference for a roll exit. It is not evidence for the roll mechanics. The banner borrows the same cues with separate support timing. The short lance and shield example was excluded. The staff uses the sweep (takeSweep) and upright cast (soloStaff) for different aspects of the action. The palm strike and seal are original choreography. Scythe references e36 and refn65 guide the arc and spin, with the inner cut authored from the mounted geometry.

The two keys on either side of a cut share the complete solved pose. No queued input or a missed window retains recovery. Leg channels are copied exactly. Palm errors are measured radially on the shaft. The release envelope exempts only the right hand during intentional separation. The left rear grip is always tested. A separate per-clip record includes open hand distances. Shaft contact with the fingers and palms is excluded from the full weapon triangle screen. This is a sampled screen on the mannequin. It does not certify continuous clearance, hand pressure, self-contact, fitted clothes, real-time physics, final balance or Unity.

## Reproduce locally

Use the original local lab and already-running dedicated test browser on port 19383. Run from the project root with the C receipts and capture files in place. Start the supervisor independently with a hidden window and verify the watchdog, progress log and failure notification. Each run writes to the D working area. Preserve a copy before regenerating a reviewed D.

1. Run `python -B tools/acg-character/check_greatsword_handoff.py --live`.
2. Under `tools/character-room/animation-lab/sparring/rebuild` use `poles_d_job.py self-test`, then `poles_d_job.py complete` with Python and the `-B` option. Review `.local/rebuild40/poles/D/progress.log` and the live status page.
3. Run Node against `poles_test.cjs D`, `poles_controls.cjs D`, `poles_solo.cjs D`, `poles_d_focus.cjs`, `poles_d_fx.cjs` and `poles_d_compat.cjs`.
4. Run `poles_d_report.py` with Python to check hashes, results and archive contents. The package contains the local patch, four banks and receipts. It depends on the existing room and does not redistribute reference movies.

