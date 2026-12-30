"""Build a sibling with the vertical preview's unchanged channel writer."""

import argparse
import json
from unittest.mock import patch
import numpy as np
import support_room as vertical
from support_room import b, m, FOCUS, require
from stance_xz import correct

CONTROL = vertical.DEST
DEST = CONTROL.with_name(CONTROL.name + "-xz")
PORT = 19859
URL = f"http://127.0.0.1:{PORT}/"


def check(live):
    receipt = json.loads((DEST / "motion.json").read_bytes())
    require(
        receipt["vertical"] == b.hash_file(CONTROL / "motion.json"),
        "Vertical control drift",
    )
    with patch.multiple(vertical, DEST=DEST, PORT=PORT, URL=URL):
        vertical.check(live)


def build():
    vertical.check(False)
    out = DEST / "acceptance"
    out.mkdir(exist_ok=True, parents=True)
    with patch.multiple(vertical, DEST=DEST, PORT=PORT, URL=URL, correct=correct):
        vertical.build()
    receipt = json.loads((DEST / "motion.json").read_bytes())
    receipt["vertical"] = b.hash_file(CONTROL / "motion.json")
    for file in ("stance_xz.py", "stance_room.py"):
        receipt["inputs"][file] = b.hash_file(m.HERE / file)
    rows = []
    for role in m.ROLES:
        _, g, a = b.read(CONTROL / (role + ".glb"))
        _, doc, arr = b.read(DEST / (role + ".glb"))
        require(doc == g, role)
        stats = json.loads((out / (role + ".json")).read_bytes())
        for name, clip in b.catalog(g).items():
            t, d = m.tracks(g, a, clip, b.CORE)
            t2, e = m.tracks(doc, arr, clip, b.CORE)
            require(np.array_equal(t, t2), name)
            if name in FOCUS:
                require(np.allclose(np.diff(t), 1 / 30, atol=1e-6), name)
            for k, v in d.items():
                if (
                    name in FOCUS
                    and k[1] == "rotation"
                    and k[0].endswith(("Leg", "Foot"))
                ):
                    if name == "chr_jump":
                        require(np.array_equal(v[10:22], e[k][10:22]), k)
                else:
                    require(np.array_equal(v, e[k]), k)
        for name, styles in stats.items():
            for style, feet in styles.items():
                items = list(feet.values())
                rows.append(
                    dict(
                        role=role,
                        clip=name,
                        style=style,
                        retained=sum(i["retained"] for i in items),
                        stance_mm=np.sum([i["stance_mm"] for i in items], 0),
                        stance_peak=np.max([i["stance_peak"] for i in items], 0),
                        steps=sum(i["steps"] for i in items),
                        slip_mm=np.sum([i["slip_mm"] for i in items], 0),
                        peak_mm=np.max([i["peak_mm"] for i in items], 0),
                        **{
                            k: max(i[k] for i in items)
                            for k in (
                                "span_error_mm",
                                "floor_error_mm",
                                "roll_deg",
                                "seam_mm",
                            )
                        },
                    )
                )
    (out / "summary.json").write_text(vertical.dump(rows))
    player = DEST / "studio.js"
    player.write_bytes(player.read_bytes().replace(b"828C IK", b"828C IK XZ"))
    receipt["player"] = b.hash_file(player)
    (DEST / "motion.json").write_text(vertical.dump(receipt))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for mode in ("build", "live", "serve"):
        parser.add_argument("--" + mode, action="store_true")
    args = parser.parse_args()
    if args.build:
        build()
    check(args.live)
    if args.serve:
        with b.duo.base.room(DEST) as server:
            for p in [
                *b.duo.base.RESOURCES.glob("*.bin"),
                b.duo.base.RESOURCES / "original.json",
                DEST / "motion.json",
            ]:
                server.room_overrides["/" + p.name] = p
            server.serve_forever()
