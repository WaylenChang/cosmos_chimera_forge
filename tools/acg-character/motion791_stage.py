"""Build a new 790 sibling with eight slower attacks and one independent full turn."""

import struct
import json
import sys
import copy
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion791_body import REV, base, OUT, SPEC, SPIN
from motion788_stage import read, write, m
from motion466_stage import detail
from motion430_stage import ENTRY

STAGE = base.STAGE.with_name(f"motion{REV}")
META = STAGE / f"{REV}.json"
PORT = 19605
URL = f"http://127.0.0.1:{PORT}"


def build():
    meta = read(base.META)
    assert meta["inputs"]["studio.js"].startswith("6d9b831d") and meta["inputs"][
        m.MODEL
    ].startswith("3e0a6045")
    m.room.verify(base.STAGE, True, meta, base.URL, ENTRY)
    raw, d, a = m.read(base.STAGE / m.MODEL)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    js = (base.STAGE / "studio.js").read_text(encoding="utf8")
    assert js.count(base.TITLE) == 2
    js = js.replace(base.TITLE, f"{REV} · 雨森 重擊與旋風斬")
    old = "chr_atk_sword_2h_sweep"
    index = {c["name"]: c for c in d["animations"]}
    extra = copy.deepcopy(index[old])
    extra["name"] = SPIN
    index[SPIN] = extra
    d["animations"].append(extra)
    rows = []
    for tag in [499, 510, 601, 618]:
        mark = f"const props{tag}="
        start = js.index(mark) + len(mark)
        g, length = json.JSONDecoder().raw_decode(js[start:])
        if tag == 499:
            g["labels"][SPIN] = "大劍旋風斬"
            g["tracks"][SPIN] = copy.deepcopy(g["tracks"][old])
        for k, track in g["tracks"].items():
            if k not in SPEC:
                continue
            kind, n, e = SPEC[k]
            q = dict(np.load(OUT / (k + ".npz")))
            metrics = read(OUT / (k + ".metrics.json"))
            assert (
                metrics["peak"][1] < 9
                and max(metrics[s][4] for s in ["Left", "Right"]) < 0.1
            ), (k, metrics)
            clock = m.append(d, binary, q["time"])
            d["accessors"][clock].update(
                type="SCALAR", min=[0.0], max=[float(np.float32(n / 30))]
            )
            c = index[k]
            c["extras"] = dict(study=str(REV), hitFrame30=e, hitSeconds=e / 30)
            assert (
                len(c["channels"]) == len(c["samplers"]) == 54
                and len(q["time"]) == n * 4 + 1
            )
            for ch in c["channels"]:
                target = ch["target"]
                b = d["nodes"][target["node"]]["name"]
                if target["path"] == "translation":
                    assert b == "Hips"
                    b = "hip"
                v = q[b].astype("<f4")
                assert np.isfinite(v).all()
                slot = m.append(d, binary, v if b == "hip" else m.continuous(v))
                if b == "hip":
                    d["accessors"][slot].update(
                        type="VEC3", min=v.min(0).tolist(), max=v.max(0).tolist()
                    )
                c["samplers"][ch["sampler"]].update(input=clock, output=slot)
            count = n * (8 if tag in [499, 510] else 4) + 1
            pos = m.sample(q["time"], q["origin"], count)
            rot = m.sample(
                q["time"], R.from_matrix(q["rotation"]).as_quat(), count, True
            )
            track["pose"] = np.c_[pos, m.continuous(rot)].tolist()
            rows.append(
                dict(
                    clip=k,
                    trial=True,
                    design=REV,
                    camera=tag,
                    event=e,
                    frames=n,
                    held=track["held"],
                    source=m.digest(OUT / (k + ".npz")),
                )
            )
        js = js[:start] + json.dumps(g, separators=(",", ":")) + js[start + length :]
    assert {r["clip"] for r in rows} == set(SPEC)
    for key, new, count in [(old, SPIN, 2), (old[4:], SPIN[4:], 1)]:
        token = json.dumps(key) + ", "
        assert js.count(token) == count
        js = js.replace(token, token + json.dumps(new) + ", ")
    m.assemble(
        base,
        STAGE,
        OUT,
        META,
        PORT,
        meta,
        m.encode(d, binary),
        js.encode(),
        [SPIN],
        replacements=SPEC,
    )
    write(OUT / "trial.json", rows)


def preview(k):
    m.room.verify(STAGE, True, read(META), URL, ENTRY + "&gait=" + SPIN[4:])
    _, d, a = m.read(STAGE / m.MODEL)
    row = next(r for r in read(OUT / "trial.json") if r["clip"] == k)
    _, n, e = SPEC[k]
    picks = (
        [0, int(e * 0.56), e - 6, e, e + 4, e + 8, e + 13, n - 9]
        if k != SPIN
        else [0, 19, 32, 41, 49, 58, 65, 71, 79, 85, 100, 110]
    )

    def camera(js):
        return (
            detail(js, str(row["camera"]), ",".join(map(str, picks)))
            .replace(
                "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
                "[.4,.13,3],[-3,.1,.2],[1.7,-.7,1.6],[-1.7,-.7,1.6]",
            )
            .replace("side?.175:1.31", "side?.14:1.53")
            .replace(
                "const center=side?at(side+'MiddleProximal'):focus;",
                "const center=side?at(side+'MiddleProximal'):focus.clone();if(!side){center.y+=.24;center.z+=.17}",
            )
        )

    file = OUT / "views" / (k + ".json")
    if not file.exists():
        m.capture(k, root=OUT, stage=STAGE, manifest=META, transform=camera)
    receipt = read(file)
    frames = receipt["frames"]
    assert (
        len(frames) == n
        and receipt["cols"] == picks
        and receipt["clip"] == receipt["entry"] == k
    )
    c = next(c for c in d["animations"] if c["name"] == k)
    err = m.compare(d, a, c, frames)
    peak = max(float(v.max()) for v in err.values())
    q = dict(np.load(OUT / (k + ".npz")))
    point = m.matrix(frames, row["held"])
    delta = max(
        float(abs(val - q[prop][:-1:4]).max())
        for prop, val in [("origin", point[:, :3, 3]), ("rotation", point[:, :3, :3])]
    )
    assert len(err) == 53 and peak < 0.01 and delta < 1e-5, (k, peak, delta)
    write(
        OUT / (k + ".preview.json"),
        dict(
            receipt=m.digest(file),
            peak_deg=peak,
            tool_delta=delta,
            frames=n,
            cols=picks,
        ),
    )
    print(k, peak, delta, flush=True)


if __name__ == "__main__":
    if "--serve" in sys.argv:
        m.room.verify(STAGE, False, read(META), URL, ENTRY)
        m.room.serve(STAGE, read(META), ENTRY + "&gait=" + SPIN[4:])
    elif "--preview" in sys.argv:
        for k in sys.argv[2:] or SPEC:
            preview(k)
    else:
        build()
