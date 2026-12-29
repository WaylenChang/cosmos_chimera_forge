"""Sample drawn material positions on consecutive fixed ticks and through wrap."""

import json
import sys
import time
import base64
from pathlib import Path
import numpy as np
import stage414
import stage419
import check419
from measure328 import run, read

SAMPLE = """
   const panels=[];
   for(const {mesh:m} of v.fabric26.parts){
    if(m.geometry.attributes.position.count!==4674||!m.visible)continue;
    const xyz=[];
    for(let r=0;r<=40;r+=2)for(let c=0;c<=56;c+=4)xyz.push(point(m,57*r+c).toArray());
    panels.push([m.name,xyz]);
   }
   if(panels.length!==4)throw Error('Sleeves '+panels.length);
   snapshots.at(-1).panels=panels;
   snapshots.at(-1).skirt=pieces.map(m=>[m.name,...[7,67,142,202,277].map(i=>point(m,i).applyMatrix4(hips).toArray())]);
"""


def capture(stage):
    def edit(code, probe, out):
        src = (
            probe[: probe.index(" const plan=")]
            + " const plan="
            + json.dumps(check419.PLAN)
            + ";\n"
            + probe[probe.index(" const snapshots=") :]
        )
        a = src.index("    if([0,3,n,")
        b = src.index("     images.push", a)
        src = (
            src[:a]
            + """    if([0,5,6,8,12,15,16,21,22,26,n].includes(j)){
     const canvas=renderer.domElement;
"""
            + src[b:]
        )
        marker = " }\n for(const [name,n] of plan)"
        assert src.count(marker) == 1
        src = src.replace(
            marker,
            check419.BRIDGES.replace("EXPECTED", str(0 if stage is stage414 else 2))
            + SAMPLE
            + "\n"
            + marker,
        )
        return code.replace(json.dumps(probe), json.dumps(src)).replace(
            "fs.writeFileSync(process.env.OUT+'/result.json'",
            "if(failure)throw failure;fs.writeFileSync(process.env.OUT+'/result.json'",
        )

    start = time.monotonic()
    out = run(True, True, stage.ROOM, False, edit)
    print(out, time.monotonic() - start, flush=True)
    data = read(out, "result")
    for row, img in zip(
        [
            s
            for s in data["snapshots"]
            if s["j"]
            in (0, 5, 6, 8, 12, 15, 16, 21, 22, 26, dict(check419.PLAN)[s["clip"][4:]])
        ],
        data["images"],
        strict=True,
    ):
        (out / (row["clip"] + "-" + str(row["j"]) + ".png")).write_bytes(
            base64.b64decode(img.split(",")[1])
        )
    return out


def residual(p):
    a = p[:-1].reshape(len(p) - 1, 4, -1, 3) * 1000
    b = p[1:].reshape(a.shape) * 1000
    a = a - a.mean(axis=2, keepdims=True)
    b = b - b.mean(axis=2, keepdims=True)
    u, _, v = np.linalg.svd(a.swapaxes(-1, -2) @ b)
    u[..., :, -1] *= np.linalg.det(u @ v)[..., None]
    return np.sqrt(np.mean(np.sum((a @ (u @ v) - b) ** 2, axis=-1), axis=-1))


def metrics(rows):
    panel = np.array([[q[1] for q in r["panels"]] for r in rows]).reshape(
        len(rows), 4, 21, 15, 3
    )
    skirt = np.array([[p[1:] for p in r["skirt"]] for r in rows])
    ds = skirt[:, :, -1] - skirt[:, :, 0]
    # Signed downward displacement and change of direction in the free corner.
    droop = panel[:, :, 0, -1, 1] - panel[:, :, -1, -1, 1]
    lip = panel[:, :, -4, -1, 1] - panel[:, :, -1, -1, 1]

    def bend(p):
        a = np.diff(p, axis=-2)
        a /= np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-10)
        return np.rad2deg(
            np.arccos(np.clip((a[..., :-1, :] * a[..., 1:, :]).sum(axis=-1), -1, 1))
        )

    def summary(p):
        return [round(float(x), 3) for x in np.percentile(p, [0, 50, 95, 100])]

    return dict(
        drop=summary(1000 * droop),
        lip=summary(1000 * lip),
        reverse=int((lip < 0).sum()),
        lip_bend=summary(bend(panel[:, :, 10::2, -1])),
        free=summary(residual(panel[:, :, 11:, :])),
        tip=summary(residual(panel[:, :, 16:, 9:])),
        skirt_bend=summary(bend(skirt)),
        swing=summary(1000 * np.linalg.norm(np.diff(ds, axis=0), axis=-1)),
        jump=summary(1000 * np.linalg.norm(np.diff(ds, n=2, axis=0), axis=-1)),
        radius=summary(1000 * np.linalg.norm(skirt[:, :, -1, [0, 2]], axis=-1)),
    )


def report(out):
    rows = read(out, "result")["snapshots"]
    assert len(rows) == 65
    assert read(out, "served")["studio.js"] == stage419.release.digest(
        out.parent / "studio.js"
    )
    for name, n in check419.PLAN:
        r = [x for x in rows if x["clip"] == "chr_" + name]
        assert [x["j"] for x in r] == list(range(n + 1))
        stats = metrics(r[: 31 if name == "getup" else 28])
        print(name, stats, flush=True)
        (out / (name + ".json")).write_text(json.dumps(stats, indent=2))


if __name__ == "__main__":
    for item in sys.argv[1:]:
        if item.isdigit():
            import importlib

            stage = importlib.import_module("stage" + item)
            stage.check(live=True)
            out = capture(stage)
        else:
            out = Path(item)
        report(out)
