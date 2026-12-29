"""Verify paired mounts and draw transitions on a frozen sibling of 764."""

import sys
import struct
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion745_stage as m
import motion764_stage as prev
import motion452_stage as cut
import motion579_stage as guard
import motion623_stage as draw
from motion754_stage import setup
from motion430_stage import ENTRY as ENTRY, require

OUT = prev.OUT.with_name("motion772")
STAGE = prev.STAGE.with_name("motion772")
META = STAGE / "772.json"
PORT = 19584
URL = f"http://127.0.0.1:{PORT}"
TITLE = "772 · 雨森 428 劍盾與拔收刀"
CAMS = {623: draw.camera, 579: guard.camera, 452: cut.events}
PAIRS = {623: ("dagger", "sheath"), 579: ("sword", "shield"), 452: ("Right", "Left")}
SPEC = {
    "chr_weapon_draw": (769, 69, 623, 6),
    "chr_weapon_sheathe": (769, 69, 623, 11),
    "chr_crouch_block": (770, 109, 579, None),
    "chr_atk_sword_1h_front": (771, 93, 452, 10),
}
SOURCES = {
    k: (n, OUT.parent / f"motion{n}/body/{k}_{count}.npz")
    for k, (n, count, _, _) in SPEC.items()
}


def build():
    meta, raw, d, a, js = setup(prev, sys.modules[__name__], prev.TITLE, TITLE)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    trial = []

    def replace(k, t):
        q = dict(np.load(SOURCES[k][1]))
        for name, p in [("pose", ""), ("sheath", "left_")]:
            require(len(t[name]) == len(q["time"]), k)
            t[name] = np.c_[
                q[p + "origin"],
                m.continuous(R.from_matrix(q[p + "rotation"]).as_quat()),
            ].tolist()

    js = draw.extra(js, "623", replace)
    for k, (n, path) in SOURCES.items():
        q = dict(np.load(path))
        _, count, cam, event = SPEC[k]
        updated = m.patch(d, a, binary, k, q)
        trial.append(
            dict(
                clip=k,
                trial=True,
                design=n,
                source=m.digest(path),
                updated=updated,
                held=PAIRS[cam][0],
                samples=count,
                camera=cam,
                event=event,
            )
        )
    m.assemble(
        prev,
        STAGE,
        OUT,
        META,
        PORT,
        meta,
        m.encode(d, binary),
        js.encode(),
        [],
        replacements=list(SOURCES),
        compact=True,
    )
    (OUT / "trial.json").write_text(json.dumps(trial, indent=2))


def preview():
    _, d, a = m.read(STAGE / m.MODEL)
    parts = m.skin_mesh(d, a)
    dst = OUT / "audit.json"
    report = {}
    for row in json.loads((OUT / "trial.json").read_bytes()):
        k = row["clip"]
        cam = row["camera"]
        _, file = SOURCES[k]
        require(row["source"] == m.digest(file), k)
        path = OUT / "views" / (k + ".json")
        if not path.exists():
            m.capture(k, root=OUT, stage=STAGE, manifest=META, transform=CAMS[cam])
        frames = json.loads(path.read_bytes())["frames"]
        c = next(c for c in d["animations"] if c["name"] == k)
        err = m.compare(d, a, c, frames)
        peak = max(x.max() for x in err.values())
        require(len(err) == 53 and peak < 0.01, k + " parity " + str(peak))
        q = dict(np.load(file))
        delta = 0.0
        objs = [f if cam == 452 else f["objects"] for f in frames]
        if cam != 452:
            require(all(set(o) == set(PAIRS[cam]) for o in objs), k + " pair")
        for part, p in zip(PAIRS[cam], ("", "left_")):
            mat = np.array([o[part] for o in objs]).reshape(-1, 4, 4).transpose(0, 2, 1)
            delta = max(
                delta,
                abs(mat[:, :3, 3] - q[p + "origin"][:-1:4]).max(),
                abs(mat[:, :3, :3] - q[p + "rotation"][:-1:4]).max(),
            )
        require(delta < 1e-5, k + " mounts " + str(delta))
        report[k] = dict(
            peak_deg=float(peak),
            tool_delta=float(delta),
            skin=m.analyze(d, a, parts, path),
            receipt=m.digest(path),
        )
        m.digits.OUT = OUT
        m.digits.confirm("772", k)
        dst.write_text(json.dumps(report, indent=2))
        print(k, peak, delta, flush=True)
    verify_seat()


def verify_seat():
    log = {}
    for k, seat, clear in (("chr_weapon_draw", 6, 11), ("chr_weapon_sheathe", 11, 5)):
        f = json.loads((OUT / f"views/{k}.json").read_bytes())["frames"]
        dagger, sheath = (m.matrix(f, obj) for obj in PAIRS[623])
        relative = np.linalg.inv(sheath) @ dagger
        local = (
            relative[seat : clear + 1]
            if seat < clear
            else relative[clear : seat + 1][::-1]
        )
        require(
            np.allclose(local[0], np.eye(4), atol=1e-5)
            and np.allclose(local[:, :3, :3], np.eye(3), atol=1e-5)
            and abs(local[:, [0, 2], 3]).max() < 1e-5
            and abs(local[-1, 1, 3] + draw.tools.DRAW_DISTANCE) < 1e-5
            and np.all(np.diff(local[:, 1, 3]) <= 1e-5),
            k + " sheath",
        )
        log[k] = dict(seated=seat, clear=clear, offset=relative[:, 1, 3].tolist())
    (OUT / "seat.json").write_text(json.dumps(log, indent=2))


if __name__ == "__main__":
    preview() if "--preview" in sys.argv else build()
