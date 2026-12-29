"""Replace generic shooting slots on the reviewed player. Keep dedicated spells and archery separate."""

import sys
import json
import struct
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation
import motion745_stage as prev
import motion752_prop as props
from motion752_body import SPECS
import motion748_props as small
from motion430_stage import ENTRY, MODEL, room, require, encode, continuous
from motion457_stage import assemble
from motion744_stage import digest

OUT = prev.OUT.with_name("motion754")
STAGE = prev.STAGE.with_name("motion754")
META = STAGE / "754.json"
PORT = 19566
URL = f"http://127.0.0.1:{PORT}"
TITLE = "754 · 槍械與長槍"
LABELS = dict(
    lmg="機槍",
    double="雙管霰彈槍",
    mortar="重型榴彈發射器",
    rifle="步槍",
    scatter="霰彈槍",
    grenade="榴彈發射器",
    burst="定點爆破",
    sniper="狙擊槍",
    smg="衝鋒槍",
    marksman="精確射手步槍",
    sidearm="手槍",
    revolver="左輪手槍",
    rocket="肩扛火箭筒",
)
SOURCES = {
    k: (752, OUT.parent / f"motion752/body/{k}_{4 * s[0] - 3}.npz")
    for k, s in list(SPECS.items())[:8]
}
SOURCES[small.PISTOL] = (748, OUT.parent / f"motion748/body/{small.PISTOL}_93.npz")


def update(js, tag, rows, extra=False):
    marker = f"const props{tag}="
    i = js.index(marker) + len(marker)
    group, z = json.JSONDecoder().raw_decode(js[i:])
    original = list(group["tracks"])
    if not extra:
        if tag == 605:
            require(
                [k for k, t in group["tracks"].items() if t["held"] == "wand"]
                == [small.PISTOL],
                "dedicated wand",
            )
            del group["parts"]["wand"]
        else:
            require(set(original) == set(rows), "slot mismatch")
            group["parts"] = {}
    for k, (style, geo, q) in rows.items():
        t = dict(held=style, set={})
        if tag == 605:
            t.update(mount=q["mount"].T.ravel().tolist())
        else:
            t["pose"] = np.column_stack(
                [q["origin"], continuous(Rotation.from_matrix(q["rotation"]).as_quat())]
            ).tolist()
        group["tracks"][k] = t
        group["labels"][k] = LABELS[style] + ("待機" if k.endswith("idle") else "")
        group["parts"][style] = prev.mesh(geo)
    js = js[:i] + json.dumps(group, separators=(",", ":")) + js[i + z :]
    if extra:
        for trim, total in [(0, 2), (4, 1)]:
            old = json.dumps([x[trim:] for x in original])
            new = json.dumps([x[trim:] for x in group["tracks"]])
            require(js.count(old) == total, "route " + old)
            js = js.replace(old, new)
    return js


def setup(parent, study, label, title):
    meta = json.loads(parent.META.read_bytes())
    room.verify(parent.STAGE, True, meta, parent.URL, ENTRY)
    study.OUT.mkdir(exist_ok=True)
    raw, d, a = prev.read(parent.STAGE / MODEL)
    js = (parent.STAGE / "studio.js").read_text(encoding="utf8")
    require(js.count(label) == 2, "owner")
    return meta, raw, d, a, js.replace(label, title)


def spec(k, n, q, path):
    if n == 748:
        return 605, small.KEYS[k], small.geometry()[small.KEYS[k]], 11
    if n == 747:
        from motion747_prop import geometry

        return 609, "rocket", geometry(k), 16
    style = SPECS[k][2]
    g, tip = props.make(style)
    rec = json.loads((path.parent.parent / f"{k}.json").read_bytes())
    require(
        digest(path) == rec["body"]
        and rec["mesh"] == sha256(g[0].tobytes()).hexdigest()
        and np.allclose(q["muzzle"], q["origin"] + q["rotation"] @ tip),
        k,
    )
    return (
        619 if k.startswith("chr_atk_ranged") or k == "chr_atk_burst_target" else 609,
        style,
        g,
        SPECS[k][1],
    )


def build():
    meta, raw, d, a, js = setup(prev, sys.modules[__name__], prev.TITLE, TITLE)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    trial = []
    groups = {}
    for k, (n, path) in SOURCES.items():
        q = dict(np.load(path))
        tag, style, geo, frame = spec(k, n, q, path)
        groups.setdefault(tag, {})[k] = (style, geo, q)
        changed = prev.patch(d, a, binary, k, q)
        trial.append(
            dict(
                clip=k,
                trial=True,
                source=digest(path),
                design=n,
                held=style,
                camera=tag,
                event=frame,
                updated=changed,
            )
        )
    for tag, rows in groups.items():
        js = update(js, tag, rows)
    assemble(
        prev,
        STAGE,
        OUT,
        META,
        PORT,
        meta,
        encode(d, binary),
        js.encode(),
        [],
        replacements=list(SOURCES),
        compact=True,
    )
    (OUT / "trial.json").write_text(json.dumps(trial, indent=2))


if __name__ == "__main__":
    if "--preview" in sys.argv:
        prev.preview(sys.modules[__name__], SOURCES)
    else:
        build()
