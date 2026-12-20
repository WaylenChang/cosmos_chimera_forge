# Tailor 49 inward sleeve study

[Open the interactive cycle](http://127.0.0.1:18396/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&pose=sleeve). Keep the native T-pose icon and camera controls. This study changes the controlled cycle only. [48](tailor48.md) remains the comparison. Keep gait and Paint Release unchanged.

## Design

The user wants the underside of the extended sleeve to fold toward the torso as the arm comes down. Keep the gravity fall and forearm opening axis. Rotate the lower grid progressively around the posed forearm as the elbow descends. Use the inward direction projected perpendicular to that arm for a soft support envelope. The envelope limits crowding near the waist and keeps space around the forearm. The two arms have different rest orientations. The chosen angles are fitting parameters. No body motion or opening direction change is intended.

## Checks

Compare the shared hem tip at row 40, column 56 to the reference point at signed local X 405 mm, Y 1323 mm in the animated forearm frame. Record world X toward the torso and negative world Z toward the back. Both sides must favor inward travel on every baked frame from 33 through 153. Recheck the whole lower seam in the viewer, including offsets perpendicular to the arm. This is a direction check, not proof of contact clearance. The coarse support envelope cannot model every skirt pleat, accessory or hidden surface.

Evidence lives under Art/_incoming/astraArt18/fitting/tailor49. Keep control and trials a–d. A single unrestrained roll caused waist crossings. The accepted-for-preview solve uses the support envelope. Retain the cloth measurements from [47](tailor47.md) and check both styles independently. Use 49 for --version in the earlier workflow. The viewer reads tailor49/bake.

    python -B tools/acg-character/tailor47.py --version 49 --check Art/_incoming/astraArt18/fitting/tailor49/bake
    python -B tools/acg-character/tailor47.py --version 49 --serve

Both styles passed the directional gate. At frame 93 the original right and left tips were 40.8 and 48.2 mm inward, 5.2 and 20.0 mm rearward. The alternate pair was 40.8 and 48.0 mm inward, 7.0 and 20.2 mm rearward. The live ledger in tailor49-room/live49.json includes eight hem stations per panel, recorded as inward and rear offsets followed by the same components projected perpendicular to the forearm, in mm. Nine body and hand screens per style found no crossings. The idle bottoms pairs increased from 28 to 35 on original and remained 33 on alternate. No exhaustive collision clearance or broader adoption.
