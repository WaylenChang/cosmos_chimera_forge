# Tailor 52 bottom-first sleeve fold

[Open the fitting cycle](http://127.0.0.1:18402/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&pose=sleeve). Compare [51](tailor51.md) for the previous shared gather timing. Reuse its T cuts, wider study arm endpoints, forearm opening, controls and fixed shoulder attachment. Keep standard idle, gait and Paint Release unchanged.

## Motion

The low corner takes up slack before the middle of the hanging panel. Drive the delay from the vertical depth on the rest pattern. The inward bend travels up both faces toward the forearm, then eases into the existing idle fold. A separate world-height target keeps free hem points descending while the fold travels. The return follows the reverse order with the existing damped response. This is a guided fitting study, with no live collision solver.

Check the relative inward movement of the actual cuff edge at column 56, rows 40, 32, 24 and 16. Average the two faces and measure toward the torso from the animated forearm reference. Require strictly increasing peak frames during lowering. These times indicate peak inward travel, not first motion. Keep the 51 checks for height, material paths, surface area and direction.

## Reproduction

Follow the [47 workflow](tailor47.md#reproduction) with --version 52. The fitting folder contains tailor52/a and b for the first two trials. Trial a rolled the tip outward too early. The bake uses a longer hold near the lower corner. The viewer uses tailor52-room with tailor52/final.

    python -B tools/acg-character/tailor47.py --version 52 --check Art/_incoming/astraArt18/fitting/tailor52/final
    python -B tools/acg-character/tailor47.py --version 52 --serve

The first bake at tailor52/bake failed the alternate right direction check on return frame 138. The final solve eases the clearance limit in over fold weights 0.53–0.70. Only that interval was recomputed on both passes, retaining identical clock samples outside it. Use a fresh full capture for reproduction.

Peak frames were 38/43/46/49 and 38/44/47/49 on original, 39/44/46/62 and 42/45/46/50 on alternate. The right alternate upper band has a later peak. Maximum measured area and row drift stayed below 0.018%. Nine sampled postures per style had no detected body or hand pairs. Outfit pairs persist at idle (9 and 10), plus two alternate pairs at frame 48.

Served inputs matched disk. The 117 live samples in tailor52-room/live52.json reproduced the order including fractional frames and an original remount. Maximum sampled upward step along the free hem during descent was below 0.008 mm. Lip tangent deviation stayed below 0.003 degrees. Visual acceptance, local stretch and garment contact remain open.
