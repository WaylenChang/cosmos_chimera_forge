"""Release a stone from two moving cords and reel a tethered target on a separate branch."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion626_parts as parts
import motion632_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion624_prop as sling
import motion625_prop as hook
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion633")
OUT = prev.OUT.with_name("motion633")
META = STAGE / "633.json"
PORT = 19445
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True


SLING = "chr_atk_sling_whirl"
REEL = "chr_atk_harpoon_reel"
LABELS = {SLING: "投石索迴旋出手", REEL: "肩扛魚叉收繩"}
SOURCE = {SLING: OUT.parent / "motion624/body", REEL: OUT.parent / "motion625/body"}


def config(k, x):
    return "handle" if k == SLING else "gun", {}


def camera(js):
    return (
        rig.detail(
            js,
            "633",
            "...(clip.endsWith('whirl')?[0,3,5,7,9,12,14,16,17,18,19,20,21,22,23,24,25,26,28]:[0,3,5,7,8,9,10,11,12,14,16,18,20,22,24,26,28])",
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.46,.5,3],[-3,.26,.14],[2,.26,1.56],[-1.99,.91,1.35]",
        )
        .replace("side?.175:1.31", "side?.15:1.72")
        .replace(
            "frames.push({objects,",
            "frames.push({objects,lines:Object.fromEntries(Object.entries(kit).filter(([k])=>k.startsWith('cord')).map(([k,m])=>[k,[...m.geometry.attributes.position.array]])),",
        )
    )


def tracks(k):
    with np.load(SOURCE[k] / (k + "_117.npz")) as x:
        if k == REEL:
            return dict(
                cord=parts.cord(x["nodes"], 0.005), target=parts.rigid(x["target"])
            )
        return dict(
            stone=parts.rigid(x["left_origin"], x["left_rotation"]),
            pouch=parts.rigid(x["pouch_origin"], x["pouch_rotation"]),
            cord_a=parts.cord(x["cord_a"], 0.003),
            cord_b=parts.cord(x["cord_b"], 0.003),
        )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k in LABELS:
            shared.checked(SOURCE[k], folder, k, 30)
        g = {**sling.geometry(), **hook.geometry()}
        c = [0.413, 0.181, 0.055]
        p = np.vstack([np.eye(3), -np.eye(3)]) * 0.076
        f = np.array([[i, j, k] for i in (0, 3) for j in (1, 4) for k in (2, 5)])
        g.update(
            target=(p, np.tile([0.8, 0.155, 0.04], (6, 1)), f),
            cord=parts.links(12, [0.14, 0.07, 0.02]),
            cord_a=parts.links(8, c),
            cord_b=parts.links(8, c),
        )
        rig.build(
            study,
            prev,
            "633",
            "632 · 大鐮回身",
            "633 · 投石索與魚叉收繩",
            g,
            config,
            Path(folder),
            [],
            213,
            substeps=SUBSTEPS,
            customize=lambda src: parts.attach(src, "633", tracks),
        )


def report():
    rows = {}
    for k in LABELS:
        frames = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
        with np.load(OUT / (k + ".npz")) as x:
            expected_items = set(tracks(k)) | {config(k, None)[0]}
            require(
                all(set(f["objects"]) == expected_items for f in frames), "active items"
            )
            for key in frames[0]["lines"]:
                expected = x["nodes" if key == "cord" else key][:-1:4]
                chain = (
                    np.array([f["lines"][key] for f in frames])
                    .reshape(len(frames), -1, 2, 8, 3)
                    .mean(axis=3)
                )
                require(
                    np.allclose(chain[:, :, 0], expected[:, :-1], atol=1e-5)
                    and np.allclose(chain[:, :, 1], expected[:, 1:], atol=1e-5),
                    "cord endpoints",
                )
            if k == REEL:
                gun = parts.matrix(frames, "gun")
                end = parts.matrix(frames, "target")[:, :3, 3]
                muzzle = gun[:, :3, 3] + gun[:, :3, :3] @ hook.MUZZLE
                require(
                    np.allclose(muzzle, x["nodes"][:-1:4, 0], atol=1e-5)
                    and np.allclose(end, x["nodes"][:-1:4, -1], atol=1e-5)
                    and end[-1, 2] < end[10, 2] - 0.5,
                    "reel",
                )
                rows[k] = dict(
                    frame=10,
                    muzzle=muzzle[10].tolist(),
                    cue=end[10].tolist(),
                    end=end[-1].tolist(),
                )
            else:
                pos = parts.matrix(frames, "stone")[:, :3, 3]
                require(
                    np.allclose(pos, x["left_origin"][:-1:4], atol=1e-5)
                    and np.allclose(pos[22], x["impact"], atol=1e-5)
                    and pos[-1, 2] > pos[22, 2] + 0.8,
                    "release",
                )
                rows[k] = dict(
                    frame=22,
                    release=pos[22].tolist(),
                    end=pos[-1].tolist(),
                    target=x["target"].tolist(),
                )
    print(rows)
    (OUT / "flight.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
