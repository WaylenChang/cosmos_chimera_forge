# Sparring rig

This is a local, read-only companion to the existing Animation Lab. The original 19829 origin, saved selections, film intervals, releases and Unity assets remain independent. Generated files live in `.local/sparring-0101`. The server listens only on 127.0.0.1 and exposes local reference video through an eight-key allowlist. Keep the source footage in the local pose cache.

## Review

- [Exchange](http://127.0.0.1:19830/) loads two mannequins. Select the attack and defense loadouts independently. Use the distance and response selectors, swap sides, or choose manual defense. J blocks, K parries and L rolls. Space toggles playback, arrows step 1/30 s, Home resets the run and clears manual inputs. Pick the unarmed attacker for an optional CC0 jab and cross.
- [Equipped takes](http://127.0.0.1:19830/#single) exposes the per-loadout clips. B on the keyboard toggles the skeleton. The version dropdown changes the physical take. Drag to orbit, scroll to zoom, double-click to restore framing. The download icon saves the current left-hand pack with all its takes.
- [Body library](http://127.0.0.1:19830/#library) groups the 1,653 active project IDs and 45 Quaternius actions. Six selectably corrected floor-contact takes have a second track. The library omits mounted tools and scene objects. Counts overlap the equipped set.
- [Video comparison](http://127.0.0.1:19830/#video) follows the media clock. V toggles superposition and resets the view. Orbit to inspect depth, then reset for screen comparison. The A and B tracks are local research variants, independent of the original lab's A–F pose estimators. Do not treat the estimated hand, finger, foot or prop orientations as captured data.
- [Source review](http://127.0.0.1:19830/#review) lists weak references, time windows and new performance briefs. The English prompts are proposed original performances. Guessed exits and staging do not describe confirmed frames. The page links to the provenance of each reference. [Progress](http://127.0.0.1:19830/status) and [measurements](http://127.0.0.1:19830/audit.json) are readable separately.

## Scope and evidence

The skinned dummy uses 53 joints, 3,876 vertices and 7,416 triangles before props. Each rigid shell has one bone owner. Units are metres with Y up and Z forward. The target bind pose comes from the pinned C150 lab actor. The source includes 828C combat clips. The 40 loadout IDs include unarmed combat, left and right hands and ranged fire modes. The 360 equipped or unarmed actions are existing project takes. The open pack adds two punch clips to this set. The [Quaternius Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) is CC0. See `pack.py` for the exact mirror and SHA-256.

A preserves the sampled project motion and prop transforms with starting pelvis travel normalized. B retimes the impulse, checks all vertices of the foot and toe shells, and adds an approach to the 27 in-place pursuits. Root and prop corrections share a single displacement. Retiming preserves key order and clip length. Each exchange plans two actions at 120 Hz using the working end and a sampled blade segment or an approximate flight path against a moving torso capsule. The exchange can shorten the pursuit and apply recoil separately from the untouched files. A miss is valid. The capsule and defense time windows do not measure weapon-on-shield mesh contact. The 120 Hz label describes the planner, independent of the rendering rate. No cloth, body-fitting, physics-engine or Unity acceptance is implied.

- `checks.json` contains the matrix of 40 × 40 × 5 responses per version. `A-contact.jpg` and `B-contact.jpg` sample actual browser renders. `library.jpg` shows 25 sample body actions.
- `audit.json` records channel readback, key times, visible prop translation invariance and shoe-shell heights at authored keyframes. It does not establish continuous subframe ground contact or rule out sliding.
- `*-ab.jpg` compares the source and both mannequin tracks at five matched timestamps. `overlay.jpg` compares reprojection and an oblique view. `live.json` records the 1× playback checks. Visible-limb error uses the mean 2D distance relative to the pelvis divided by a 1.62 m body height. A single camera cannot resolve absolute depth. Source rights beyond local review have not been cleared. No film lift replaces a mounted motion.
- `review.json` includes all 179 published references. A weak reference has recorded coverage below 80%. The diagnostic 2D run requires the first 13 landmarks with confidence above 0.35 and a 1.5% image margin. Existing 3D layers are compared by consecutive complete joint masks with large jumps excluded. No different estimators are stitched across gaps. After one screen-space correction, use the visual decision in `decisions.json` and stop. Reach problems require different footage or a separately authored solution.

## Reproduction

Use the repository root as the working directory. To serve an existing build, run `python -B tools/character-room/animation-lab/sparring/serve.py` if port 19830 is free. The runtime needs Python 3 and the project's vendored Three.js files. Rebuilding uses Python 3.11, NumPy, SciPy, Pillow, FFmpeg, FFprobe and Node with WebSocket support. Browser tests attach to the existing project automation session at port 19383. They never start a browser profile.

The local build depends on the existing Animation Lab at 19829, its actor, pose annotations and the pinned CC0 pack at `.local/sparring-0101/ual.glb`. The raw indexed motion bank already exists. Export only to refresh an intentionally changed bank. Refine after inspecting A.

```powershell
$d = "tools/character-room/animation-lab/sparring"
python -B "$d/monitor.py" export
python -B "$d/monitor.py" prepare
python -B "$d/monitor.py" refine
python -B "$d/monitor.py" library
python -B "$d/extra.py"
python -B "$d/monitor.py" video
python -B "$d/monitor.py" audit
python -B "$d/report.py"
python -B "$d/monitor.py" verify
python -B "$d/monitor.py" allcheck
node "$d/review.cjs"
python -B "$d/monitor.py" live
python -B "$d/metrics.py"
python -B "$d/bundle.py"
```

Run each stage after the preceding one succeeds. The supervisor records starts, completions, errors and stalled progress. The original allcheck failure from three static pistol holds is retained in the log. Preserving the source root time span fixed the zero-duration clips and the subsequent complete readback passed. `alert-test.txt` is the intentional supervisor self-test.
