"""Emit a game adapter index and a contact constraint example for the motion-only export."""

from pathlib import Path
import csv
import json
from hashlib import sha256
from collections import Counter
import numpy as np
from motion429_rig import require

from motion668_review import PACK, CONTRACT, controller

ART = Path(__file__).resolve().parents[2] / "Art/_incoming"


def rows(path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def support():
    k = "chr_ledge_climb_up"
    source = ART / "motion641/views" / (k + ".json")
    frames = json.loads(source.read_bytes())["frames"]
    require(
        len(frames) == 104
        and all(abs(f["time"] - i / 30) < 1e-5 for i, f in enumerate(frames)),
        "climb clock",
    )
    # The controller owns approach and release. Do not apply a root delta and the same displacement in IK.
    p = np.array(
        [
            [f["joints"][side + "Hand"][:3] for side in ("Left", "Right")]
            for f in frames[24:54]
        ]
    )
    centre = p.mean(axis=1)
    delta = centre[0] - centre
    targets = p[0]
    residual = targets - p - delta[:, None, :]
    require(
        np.allclose(p + delta[:, None, :] + residual, targets)
        and np.allclose(residual.sum(axis=1), 0),
        "anchor residual",
    )
    require(
        np.max(np.linalg.norm(residual, axis=2)) < 0.07 and 0.89 < delta[-1, 1] < 0.90,
        "support changed",
    )
    return dict(
        clip=k,
        reference="wrist centres in the fitted room, metres, Y up, frame 24 origin for displacement",
        source=sha256(source.read_bytes()).hexdigest(),
        anchors=targets.tolist(),
        samples=[
            dict(
                frame=i + 24,
                time_s=(i + 24) / 30,
                actor_offset_m=d.tolist(),
                left_residual_m=left.tolist(),
                right_residual_m=r.tolist(),
            )
            for i, (d, (left, r)) in enumerate(zip(delta, residual, strict=True))
        ],
    )


def main():
    manifest = json.loads((PACK / "manifest.json").read_bytes())
    glb = sha256((PACK / "Amemori-428-motions.glb").read_bytes()).hexdigest()
    require(glb == manifest["sha256"] == manifest["playback"]["sha256"], "package")
    meta = json.loads((CONTRACT / "summary.json").read_bytes())
    require(meta["glb"] == manifest["source"], "contract basis")
    clips = rows(PACK / "clips.csv")
    register = {r["clip"]: r for r in rows(ART / "motion438/register.csv")}
    branches = rows(CONTRACT / "branches.csv")
    unbound = {r["clip"] for r in rows(CONTRACT / "outside.csv")}
    covered = {r["clip"] for r in branches}
    require(
        len(branches) == 349
        and len(covered) == 151
        and len(unbound) == 62
        and not covered & unbound
        and set(register) == covered | unbound == {r["clip"] for r in clips},
        "coverage",
    )
    require(
        Counter(register[k]["batch"] == "428" for k in unbound) == {True: 7, False: 55},
        "extra directions",
    )
    records = []
    for r in clips:
        k = r["clip"]
        reg = register[k]
        require(r["study"] == reg["study"] and r["batch"] == reg["batch"], k)
        spec = []
        for b in branches:
            if b["clip"] != k:
                continue
            require(
                not b["beyond_end"]
                and abs(float(b["clip_seconds"]) - float(r["duration_s"])) < 1e-5,
                k,
            )
            spec.append(
                dict(
                    mode=b["mode"],
                    loop=b["loop"] == "True",
                    root_motion=b["root_motion"] == "True",
                    frames=int(b["frames"]),
                    duration_ms=int(b["duration_ms"]),
                    clock=b["clock"],
                    events=b["events"],
                    hand=b["hand"],
                )
            )
        records.append(
            dict(
                clip=k,
                bound=bool(spec),
                batch=r["batch"],
                study=int(r["study"]),
                trial=reg["design"],
                seconds=float(r["duration_s"]),
                branches=spec,
                controller=controller(k),
            )
        )
    data = dict(
        glb_sha256=glb,
        contract_sha256=meta["contract"],
        status="viewer trials, not engine-tested",
        clips=records,
    )
    for file, payload in [
        ("adapter.json", data),
        ("ledge-constraints.json", support()),
    ]:
        dest = PACK / file
        value = json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False)
        require(
            not dest.exists() or dest.read_text(encoding="utf-8") == value,
            "changed output",
        )
        dest.write_text(value, encoding="utf-8")
        require(json.loads(dest.read_bytes()) == payload, "round trip")
    print(len(records), len(branches), len(unbound), support()["samples"][-1])


if __name__ == "__main__":
    main()
