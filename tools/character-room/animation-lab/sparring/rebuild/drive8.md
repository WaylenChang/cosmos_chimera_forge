# Greatsword R8 | Queued attacks

Use greatsword-R8-combos.glb to inspect six baked examples on the 53-joint lab mannequin. Each is a one-shot with an uncut final recovery. Animation extras.events contain the original attack IDs and their primary review ticks at 120 Hz. The visual markers do not prescribe damage windows, especially on multi-hit spins.

Use sword_2h_r8.glb for runtime branching. Its 40 public actions and 14 non-attack transfers retain the R7 track data. The 289 additional links cover 17 exit phases by 17 entry phases. Read public IDs from animation extras.id and resolve the actual animation names before indexing asset.extras.combinations. The two moving spin exits and two moving spin entries meet directly at speed. To exit a spin into a regular strike, play the finish through the selected link's departure. To enter a spin loop from a regular strike, link into the spin start and continue from its moving end. The comparison room exercises all 19 by 19 attack orders.

## Playback contract

1. With no attack queued, keep the full authored recovery. For non-attack changes use the existing asset.extras.transitions table.
2. For a queued pair A and B, read the link name from combinations[A][B]. Its extras.depart and extras.resume are absolute 120 Hz frame numbers in the source clips. Leave A at depart and play the link in the same actor frame. At link end, add the link delta to the actor XZ origin once and enter B at resume. Skip duplicate samples, preserve fractional time and schedule the strike at (event.tick - resume) / 120. Do not add the omitted tail of A or the skipped prefix of B.
3. A queued action may be replaced before departure. Once the transfer has started, finish the committed movement. A late command during the solo return uses the compatible ready state. Never rewind into a swing to catch a missed window.
4. A selected full-range repeat closes the entire queue. Disable repeat to inspect the final recovery. The left R7 reference plays at its own cadence and can fall behind the R8 attack count. The mint trace covers the last 0.8 seconds of R8 motion. I/O ranges are inspection cuts.

The character loads the lead leg before turning the trunk. Both wrists travel in sword space. Arc timing includes estimated 4.2 kg mass, gravity, the accelerating grip and the R7 inertia model. The model schedules an authored trajectory. The test does not certify continuous rigid-body simulation, perfect foot locks, dressed character clearance or Unity integration. The comparator and sparring demo run on port 19831. A shorter interval between strikes changes the available time for defense. The defender can be struck during its previous recovery.

## Rebuild and checks

Run python watch.py audit8 in the rebuild folder with the R7 bank installed. From the project root, run node tools/character-room/animation-lab/sparring/rebuild/drive8_test.cjs using the existing CDP test browser and local server. Then run python tools/character-room/animation-lab/sparring/rebuild/drive8_pack.py. The archive requires matching hashes and tests every reloaded example.

The link report checks native keyframes and interpolated half-frames for body and gear contacts. The sole array uses native samples and reports peak distance of the lowest sole vertex above the floor in metres, fraction above 24 mm and average minimum near-floor vertex speed in m/s. The last measure is a drift indicator and does not track a fixed shoe material point. The original R7 self-contact exclusions still apply. Speed below 0.5 m/s counts towards slowFrames. A momentary arc reversal is expected on some cuts.

