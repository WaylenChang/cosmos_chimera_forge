# Single-hand Z review

This sibling uses the mounted Y banks on port 19831. Stable public slots keep their original IDs, 120 Hz durations and event keys. The original 828C transfer, earlier siblings, player saves, lab marks and adoption choices remain separate. The project capture ledger in SingleQ/catalog.csv documents the source intervals and mounts. The rig has 53 joints. It is a mannequin with proxy shoes and hand geometry.

## Motion sources

Y supplies each corresponding body take. W supplies the fitted finger curves. X and Y supply the two-link support, inertia and transfer methods. The additional forward grips are authored from idle and adv_watch. Kit605 and both Kit613 blades have the two grip states. The axe and sword shield rush uses the mounted block posture at key 39, idle and the running stride around keys 88 through 176. The three phases have separately authored pelvis, shoulder, arm and step targets. The normal sword bank hides its compatibility shield and has no rush. A dagger with a shield is absent in these mounts. Ranged and thrown actions stay outside this bank. No new mocap or video joint reconstruction was performed.

Official gameplay videos were inspected as visual timing references only. Rights stay with their owners. No video, audio or character assets from these references are packaged or played in Z.

- [Akali E](https://www.leagueoflegends.com/en-us/champions/akali/) around 0–1 and 2.2–3.3 seconds. Compact body during direction change and extension on re-entry.
- [Riven Q](https://www.leagueoflegends.com/en-us/champions/riven/) around 3.1–4.1 seconds. Separation of the launch, airborne pass and loaded landing.
- [Garen E](https://www.leagueoflegends.com/en-us/champions/garen/) around 0.35–4.25 seconds. Radius opens through rotating footwork and closes through braking.
- [Pantheon E](https://www.leagueoflegends.com/en-us/champions/pantheon/) around 0–2.2 and 4.5–7.5 seconds. Stable facing under foot motion and a final push.

## Performance and playback

Use linkZ for queued inputs. The optional linkXZ and sourceXZ views use the older X control. Raw sourceZ shows standalone poses. The left pane uses unmodified control guard, run and block controls for the three new rush phases, and control idle or watch for new stances. Labels identify these substitutes. The comparison pane retains the existing clock matching behavior for longer Y transfers. The duel version QZ loads the new banks under the existing decision policy. This does not add a new combat AI choice.

Every dagger clip carries one grip through the whole take. Recovery chooses the corresponding idle. Opposite-grip requests use a short quintic pivot during a moving arm arc. Fingers follow the existing fitted contact curve. The two hands lead at different times. The measured angle comes from the exported blade in palm space. Native angular sums and half-frame extrema are separate checks.

Grounded entries play the takeoff before an isolated loop or finisher. Airborne exits include the landing before ground attacks. The wheel uses a banked cyclic axis, alternating arm radii and knee tuck. Cubic interpolation through the existing 30 Hz knots carries the velocity through takeoff and descent. The contact keys stay fixed. A shared axial solution transports the same wrist frame through launch, repeat and landing. The one-shot concatenates the launch and landing. Repeats use a stylised sustaining impulse. The ground spin stages a torso coil, trailing blade and counterweight with different lag for each weapon. The shield has separate support anchors, a loaded step and an extending arm. The active witness is 180 mm along the shield face normal. Gravity, segment mass, balance and rotational inertia are kinematic estimates.

## Reproduction and limits

Run job.py check from a detached process with the interruption monitor. The log retains failed prototypes. The retained alerts cover the initial stance aliasing error and a later empty-slice error at frame zero. Both have later successful builds. Use the latest matching terminal audit per stem. Then run install.py, report.py, ledger.py, stroke_test.py, inspect_z.py, seams.py, play.cjs, cycles.cjs, look.cjs, switch.cjs, legacy.cjs and verify.py. The player tests reuse CDP 19383. pack.py refuses to overwrite an archive. The archive relies on the pinned project for the rig library, capture ledger and viewer.

The audit reopens served GLB bytes, reconstructs native and intermediate local rotations and measures grip seats, both finger contacts, feet, weapon boxes and both ends of every bridge. Near-floor displacement includes toe roll. Whole-take speed and arc include Y's old flip and exclude Z's new entry edge. Use strokes.csv and lanes.csv to compare attack mechanics. Axial travel measures cumulative relative rotation about the parent shaft. It can include carriage during a body roll. High jerk flags include intentional impacts. Visual checks sample the two viewing angles and selected grip changes. Full skin, all opponent contacts, clothing, gameplay AI, sustained live physics and Unity remain unverified.
