"""Mobile attacks for ranged and thrown loadouts on the 793 rig.
Keep the authored upper-body and tool timing. Solve a new lower chain for each entry.
"""

from pathlib import Path
import json
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from scipy.interpolate import PchipInterpolator
from motion434_screen import fk
from motion431_legs import profile
from human_deformation import read, unit
from motion495_body import basis, rot, tr
from motion430_stage import continuous

HOME = Path(__file__).resolve().parents[2] / "Art/_incoming/motion794"
OUT = HOME / "mobile"
TAGS = (446, 546, 605, 609, 612, 619, 627, 628, 633)


def group(js, tag):
    marker = ("const props" + str(tag) if tag != 446 else "const bowData446") + "="
    assert js.count(marker) == 1
    i = js.index(marker) + len(marker)
    obj, n = json.JSONDecoder().raw_decode(js, i)
    return i, n, obj


def curve(t, kv):
    return PchipInterpolator(list(kv), list(kv.values()))(t)


def step(t, a, b):
    v = np.clip((t - a) / (b - a), 0, 1)
    return v * v * (3 - 2 * v)


def limb(q, b, d, a, t, air):
    world, D = fk(d, a, q)
    D = {"Hips": D["Hips"][:, :3, :3]}
    # Keep the weapon, shoulder, elbow and each hand in the same moving frame.
    h = q["hip"].copy()
    lead = 1 if world["LeftFoot"][0, 2, 3] > world["RightFoot"][0, 2, 3] else -1
    if air:
        u = np.clip((t + 7) / 14, 0, 1)
        fall = 0.5 * 9.81 * (14 / 30) ** 2 * u * (1 - u)
        height = (
            curve(
                t,
                {
                    t[0]: 0.785,
                    -13: 0.672,
                    -7: 0.799,
                    0: 0.789,
                    7: 0.799,
                    12: 0.659,
                    t[-1]: 0.785,
                },
            )
            + fall
        )
        travel = 0.246 * step(t, -10, 10)
        q["hip"][:, 0] = h[:, 0] * 0.45 + 0.018 * lead * np.sin(np.pi * u)
    else:
        u = step(t, -17, -6)
        v = step(t, -7, 3)
        w = step(t, 3, 14)
        travel = 0.5 * (0.405 * u + 0.67 * v + 0.265 * w)
        height = curve(
            t,
            {
                t[0]: 0.776,
                -16: 0.721,
                -8: 0.742,
                -2: 0.69,
                3: 0.692,
                11: 0.75,
                t[-1]: 0.775,
            },
        )
        q["hip"][:, 0] = h[:, 0] * 0.4 + lead * 0.038 * (1.0 - 2 * u + 2 * v - w)
    q["hip"][:, 1] = height + 0.18 * (h[:, 1] - h[0, 1])
    q["hip"][:, 2] = travel + 0.28 * (h[:, 2] - h[0, 2])
    for side, s in [("Left", 1), ("Right", -1)]:
        A, K, F, T = [side + x for x in ("UpperLeg", "LowerLeg", "Foot", "Toes")]
        thigh = b[K][:3, 3] - b[A][:3, 3]
        shin = b[F][:3, 3] - b[K][:3, 3]
        thigh_length, shin_length = map(np.linalg.norm, [thigh, shin])
        hip = world[A][:, :3, 3] + q["hip"] - h
        front = s == lead
        if air:
            lift = np.sin(np.pi * u) ** 2
            high = fall + (0.092 if front else 0.126) * lift
            forward = 0.246 * step(t, -7, 7) + (0.075 if front else -0.092) * lift
            pitch = (12 if front else 36) * lift
        else:
            lift = 4 * v * (1 - v) if front else 4 * (u * (1 - u) + w * (1 - w))
            high = (0.114 if front else 0.083) * lift
            forward = 0.67 * v if front else 0.405 * u + 0.265 * w
            pitch = lift * (12 if front else 17)
        ankle = np.c_[0 * t + s * 0.136, 0.145 + high, forward + s * lead * 0.084]
        axis = unit(ankle - hip)
        dist = np.linalg.norm(ankle - hip, axis=1)
        assert max(dist) < thigh_length + shin_length, (side, max(dist))
        pole = rot("y", s * 17 + 0 * t)[:, :, 2]
        knee_dir = unit(pole - axis * (axis * pole).sum(1)[:, None])
        x = (dist**2 + thigh_length * thigh_length - shin_length * shin_length) / (
            2 * dist
        )
        knee = (
            hip
            + x[:, None] * axis
            + np.sqrt(thigh_length * thigh_length - x * x)[:, None] * knee_dir
        )
        neutral = unit(thigh + shin)
        bend = thigh - neutral * (neutral @ thigh)
        D[A] = basis(knee - hip, knee_dir) @ basis(thigh, bend).T
        D[K] = basis(ankle - knee, knee_dir) @ basis(shin, bend).T
        D[T] = D[F] = rot("y", s * 13 + 0 * t) @ rot("x", pitch)
        for p, j in zip(["Hips", A, K, F], [A, K, F, T]):
            q[j] = continuous(
                R.from_matrix(tr(D[p] @ b[p][:3, :3]) @ D[j] @ b[j][:3, :3]).as_quat()
            )
    return q["hip"] - h


def adjust(track, tag, k, idx, offset, event):
    # After launch, keep the projectile independent of the feet.
    def move(x, free=False):
        pos = np.asarray(x, float)[idx].copy()
        delta = offset.copy()
        if free:
            delta[event:] = delta[event]
        if pos.ndim == 3:
            f = np.linspace(0, 1, pos.shape[1])[None, :, None]
            pos += offset[:, None, :] * (1 - f) + delta[:, None, :] * f
        else:
            pos[:, :3] += delta
        return pos.tolist()

    if tag == 446:
        seq = []
        for i, j in enumerate(idx[::4] // 4):
            a = track[j].copy()
            a["p"] = (a["p"] + offset[i * 4]).tolist()
            if i * 4 > event:
                a["ap"] = (
                    a["ap"]
                    + R.from_quat(a["q"]).inv().apply(offset[event] - offset[i * 4])
                ).tolist()
            seq.append(a)
        return seq
    if "pose" in track:
        track["pose"] = move(track["pose"], tag == 546)
    for part, o in track.get("parts", {}).items():
        if "pose" in o:
            o["pose"] = move(o["pose"], part in ("dart", "stone", "target"))
        if "nodes" in o:
            o["nodes"] = move(o["nodes"], part == "cord")
        if "show" in o:
            o["show"] = np.asarray(o["show"])[idx].tolist()
    return track


def build():
    OUT.mkdir(exist_ok=True)
    _, d, a = read(HOME / "baseline/amemori_sumiha.glb")
    b = profile(d, a)
    js = (HOME / "baseline/studio.js").read_text("utf8")
    clips = {c["name"]: c for c in d["animations"]}
    events = {
        action["clip"]: action["branches"][0]["events"]
        for action in json.loads(
            (HOME.parent / "motion786/game-adapter.json").read_bytes()
        )["clips"]
        if action["branches"]
    }
    # Fire cues in 748, 752 and 785 use the same 30 Hz clock.
    for variant, frame in [
        ("revolver_1h", 11),
        ("smg_2h", 10),
        ("sniper_2h", 27),
        ("marksman_2h", 18),
        ("rocket_launcher_2h", 16),
    ]:
        events["chr_atk_" + variant + "_line"] = f"preview_fire@{frame}"
    rows = []
    for tag in TAGS:
        groupdata = group(js, tag)[2]
        for k, track in groupdata["tracks"].items():
            if not k.startswith("chr_atk_") or k.endswith(
                ("_catch", "_reap", "_front", "_sweep")
            ):
                continue
            c = clips[k]
            length = round(30 * d["accessors"][c["samplers"][0]["input"]]["max"][0])
            ev = int(events[k].split("@")[1].split()[0])
            left = max(ev + 1, 20)
            right = max(length - ev + 1, 22)
            t = np.arange(-4 * left, 4 * right + 1) / 4
            idx = np.clip((t + ev) * 4, 0, 4 * length).astype(int)
            for air in [True, False]:
                name = k + ("_jump" if air else "_dash")
                q = dict(time=(t + left) / 30)
                for ch in c["channels"]:
                    target = ch["target"]
                    bone = (
                        d["nodes"][target["node"]]["name"]
                        if target["path"] == "rotation"
                        else "hip"
                    )
                    slot = c["samplers"][ch["sampler"]]
                    u = a(slot["input"]).ravel()
                    data = a(slot["output"])
                    z = np.minimum(idx / 120, u[-1])
                    q[bone] = (
                        np.stack([np.interp(z, u, v) for v in data.T], 1)
                        if bone == "hip"
                        else continuous(Slerp(u, R.from_quat(data))(z).as_quat())
                    )
                q["offset"] = limb(q, b, d, a, t, air)
                q["idx"] = idx
                np.savez(OUT / (name + ".npz"), **q)
                rows.append(
                    dict(
                        clip=name,
                        camera=tag,
                        held="bow" if tag == 446 else track["held"],
                        frames=left + right,
                        event=left,
                        template=k,
                        label=("跳躍・" if air else "衝刺・")
                        + ("弓" if tag == 446 else "")
                        + groupdata["labels"][k],
                        cue=events[k],
                    )
                )
    (OUT / "trial.json").write_text(
        json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf8"
    )
    print(len(rows), "mobile actions", flush=True)


if __name__ == "__main__":
    build()
