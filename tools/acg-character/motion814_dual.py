"""814 paired blades and fist attacks, on the native 813B clocks."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import base64
from motion807_stage import once, dumps
from motion797_travel import solve_legs
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R
from motion813_stage import STAGE, OUT as SOURCE, parent, META, m, read, write
from motion812_blades import (
    HANDS,
    Weapons,
    pose,
    unpack,
    base,
    np,
    world,
    mount,
    matrix,
    tr,
    quat,
    h,
    align_arm,
    mix,
    unit,
    mv,
    rot,
    ease,
    FULL,
)

OUT = SOURCE.parent.with_name("motion814") / "dual"


class Rig(Weapons):
    def __init__(self):
        pins = read(META)["inputs"]
        for key, prefix in ((m.MODEL, "509e232e"), ("studio.js", "4d2c6929")):
            assert m.digest(STAGE / key) == pins[key] and pins[key].startswith(prefix)
        self.js = (STAGE / "studio.js").read_text("utf8")
        self.dual = base.catalog(self.js, "paired794")[2]
        self.menu = {
            k: r
            for k, r in base.catalog(self.js, "combat794")[2].items()
            if r["family"] == "dual"
            or (r["family"] == "unarmed" and k.startswith("chr_atk_"))
        }
        _, self.doc, self.a = m.read(STAGE / m.MODEL)
        self.b = h.b = base.profile(self.doc, self.a)
        self.clips = {c["name"]: c for c in self.doc["animations"]}
        self.previous = {
            r["clip"]: r
            for path in (
                parent.OUT / "trial.json",
                parent.OUT / "added.json",
                SOURCE / "trial.json",
            )
            for r in read(path)
        }

    def source(self, k):
        c = self.clips[k]
        q = pose(self.doc, self.a, c)
        n = round(q["time"][-1] * 30)
        events = c.get("extras", {}).get("events30", [])
        r = dict(
            self.menu[k],
            clip=k,
            template=k,
            folder=OUT.name,
            file=k + ".npz",
            frames=n,
            events=events,
            event=events[0] if events else 0,
        )
        if r["family"] == "dual":
            t = self.kit(613)["tracks"][k]
            for side, p in HANDS:
                q[p + "mount"] = np.array(t[p + "mount"]).reshape(4, 4).T
                mount(q, self.b, side, p)
            r.update(sides=self.previous.get(k, {}).get("sides", []), held=t["held"])
        else:
            r.update(sides=["Right"] * len(events), held="unarmed")
        if len(c["channels"]) != 54:
            assert len(c["channels"]) == 446 and len(q["time"]) == n + 1
            for ch in c["channels"]:
                node = ch["target"]
                name = self.doc["nodes"][node["node"]]["name"]
                if node["path"] == "translation" and name in {"Root", "Hips"}:
                    q[name + "Translation"] = self.a(
                        c["samplers"][ch["sampler"]]["output"]
                    ).astype(float)
            q["hip"] = q["RootTranslation"] + q["HipsTranslation"]
        else:
            assert np.array_equal(
                q["time"].astype("f4"), (np.arange(4 * n + 1) / 120).astype("f4")
            ), k
        return q, r


def length(x):
    return np.linalg.norm(x, axis=-1)


def center(q, b):
    W = world(q, b)
    return (
        W,
        0.4 * W["Chest"][1] + 0.6 * W["Neck"][1],
        W["UpperChest"][0] @ b["UpperChest"][:3, :3].T,
    )


def brace(old, r, g, head, mixed=False, clearance=False):
    # Put the shoulders square over a loaded stance. This makes the
    # projected centre coincide with the centre of the moving chest.
    q = old.copy()
    t = np.arange(len(q["time"])) / 4
    e = r["event"] or 20
    hold = r["mode"] == "guard"
    w = ease(t, 0, 9 if hold else 10) * (1 - ease(t, 30 if hold else 14, t[-1]))
    W, _, A = center(q, g.b)
    turn = rot("x", -8 * w)
    for key, parent_name, f in (
        ("Spine", "Hips", 0.4),
        ("Chest", "Spine", 0.76),
        ("UpperChest", "Chest", 1),
        ("Neck", "UpperChest", 0),
    ):
        M = mix(turn, 0 * t + f) @ W[key][0]
        q[key] = quat(tr(W[parent_name][0]) @ M)
        W[key] = M, W[key][1]
    W, c, A = center(q, g.b)
    metrics = {}
    for side, p in HANDS:
        right = side == "Right"
        j = 1 if right else -1
        v = unpack(g.dual[head][side.lower()]["position"])[:, 1]
        mid = 0.5 * (v.max() + v.min())
        # Long blades need a lower crossing angle to reach the centre
        # without lengthening the arms or sliding along either handle.
        spec = {
            "sword": (-19, 0.239, 0.153),
            "axe": (24, 0.335, 0.228),
            "mace": (24, 0.335, 0.228),
            "hammer": (36, 0.391, 0.218),
        }
        angle, front, back = spec.get(head, (36, 0.386, 0.235))
        if head == "twin":
            back = 0.249
        if head == "wand":
            if clearance:
                angle, front, back = 54, 0.383, 0.213
            else:
                front, back = 0.403, 0.214
        if mixed:
            if head in ("axe", "mace"):
                angle, front = -14, 0.356
            if clearance and head == "sword":
                angle, front, back = -7.5, 0.165, 0.165
            else:
                front = back = 0.18 if head == "sword" else front
        depth = (front if right else back) - (
            0.0 if hold else 0.016 * (ease(t, e, e + 3) - ease(t, e + 3, e + 10))
        )
        wrist = W[side + "Hand"][1]
        local = -q[p + "mount"][:3, 3]
        C = A @ rot("z", 0 * t + j * (angle - 36)) @ tr(A)
        if head == "sword" or (mixed and head in ("axe", "mace")):
            C = (
                R.from_rotvec(
                    (C @ W[side + "Hand"][0] @ q[p + "mount"][:3, :3])[:, :, 1]
                    * j
                    * np.deg2rad(-44 if head == "sword" else 0)
                ).as_matrix()
                @ C
            )
        R0 = C @ W[side + "Hand"][0]
        axis = (R0 @ q[p + "mount"][:3, :3])[:, :, 1]
        goal = c + np.c_[0 * t, 0 * t, 0 * t + depth] - mid * axis + R0 @ local
        target = wrist + w[:, None] * (goal - wrist)
        reach = length(target - W[side + "UpperArm"][1])
        assert reach.max() < 0.372, (r["clip"], side, head, reach.max())
        align_arm(q, W, side, target, mix(C, w))
        # The blade fixes the wrist. Rotate the elbow on its reach circle
        # toward the forearm direction implied by the hand.
        if head in {"sword", "axe", "mace"} or (not right and r["mode"] == "parry"):
            V = world(q, g.b)
            u, a, f = [V[side + j] for j in ("UpperArm", "LowerArm", "Hand")]
            ray = unit(f[1] - u[1])
            arm = a[1] - u[1]
            pole = -f[0][:, :, 1]
            spin = h.basis(ray, pole) @ tr(h.basis(ray, arm))
            angle3 = R.from_matrix(spin).as_rotvec()
            radians = np.unwrap(np.sum(angle3 * ray, axis=1))
            radians -= 2 * np.pi * np.rint(radians[4 * e] / (2 * np.pi))
            amount = np.deg2rad(38) * np.tanh(radians / np.deg2rad(38)) * w
            F = R.from_rotvec(ray * amount[:, None]).as_matrix()
            q[side + "UpperArm"] = quat(tr(V[side + "Shoulder"][0]) @ F @ u[0])
            q[side + "Hand"] = quat(tr(F @ a[0]) @ f[0])
        if (
            clearance
            and not mixed
            and not right
            and r["mode"] != "parry"
            and head in ("dagger", "wand", "hammer")
        ):
            V = world(q, g.b)
            u, a, f = [V[side + j] for j in ("UpperArm", "LowerArm", "Hand")]
            ray = unit(f[1] - u[1])
            arm = a[1] - u[1]
            pole = A @ [1, -0.88, 0.06]
            spin = h.basis(ray, pole) @ tr(h.basis(ray, arm))
            F = mix(spin, 0.6 * w)
            q[side + "UpperArm"] = quat(tr(V[side + "Shoulder"][0]) @ F @ u[0])
            q[side + "Hand"] = quat(tr(F @ a[0]) @ f[0])
        mount(q, g.b, side, p)
        d = q[p + "origin"] + mid * q[p + "rotation"][:, :, 1] - c
        mask = w == 1
        V = world(q, g.b)
        bend = np.rad2deg(
            np.arccos(
                np.clip(
                    (
                        V[side + "Hand"][0][:, :, 1]
                        * unit(V[side + "Hand"][1] - V[side + "LowerArm"][1])
                    ).sum(1),
                    -1,
                    1,
                )
            )
        )
        metrics[side] = dict(
            center_mm=float(length(d[mask, :2]).max() * 1000),
            depth_mm=float(d[4 * e, 2] * 1000),
            chest_mm=float(length(mv(tr(A), d)[mask, :2]).max() * 1000),
            normal_dot=float(
                abs((A[:, :, 2] * q[p + "rotation"][:, :, 1]).sum(1)[mask]).max()
            ),
            max_reach_mm=float(1000 * reach.max()),
            wrist_deg=float(bend[e * 4]),
            worst_deg=float(bend.max()),
        )
    return q, metrics


def landing(q, r, g):
    # Set up the feet before contact. Keep their landing stations through
    # recovery, instead of stepping backward 31 cm to transition to idle.
    t = np.arange(len(q["time"])) / 4
    e = r["event"]
    jump = r["mode"] == "jump"
    fade = ease(t, e - 5, e + 1)
    carry = ease(t, e + 5, e + 19)
    anchor = q["hip"][4 * (e + 5), 2]
    hip = q["hip"].copy()
    hip[:, 0] = hip[:, 0] * (1 - carry)
    hip[:, 2] += carry * (anchor - hip[:, 2])
    hip[t <= e - 5] = hip[4 * (e - 5)]
    c = dict(time=q["time"], hip=hip, roll=t * 0)
    for j in (1, -1):
        z = anchor + j * 0.191 if jump else anchor + (0.19 if j == 1 else -0.30)
        foot = np.tile([j * 0.17, 0.145, z], (len(t), 1))
        if jump and j == -1:
            foot[:, 1] += 0.089 * (1 - ease(t, e, e + 5))
        c[str(j)] = foot
        c["foot" + str(j)] = rot("y", j * 12 + 0 * t)
    if not jump:
        hip[:, 2] -= 0.055 * carry
    sol = solve_legs(c, g.b)
    hip = q["hip"] + fade[:, None] * (hip - q["hip"])
    prev = matrix(q["Hips"])
    fixed = tr(matrix(q["Root"])) @ g.b["Hips"][:3, :3]
    q["Hips"] = quat(mix(fixed @ tr(prev), fade) @ prev)
    q["Spine"] = quat(tr(matrix(q["Hips"])) @ prev @ matrix(q["Spine"]))
    q["hip"] = hip
    for name, v in sol.items():
        A = matrix(q[name])
        q[name] = quat(mix(matrix(v) @ tr(A), fade) @ A)


def planted(q, r, g):
    # Alternate load across the original attacking hips while keeping a
    # single staggered stance under the whole sequence.
    t = q["time"]
    c = dict(time=t, hip=q["hip"].copy(), roll=t * 0)
    for s in (1, -1):
        c[str(s)] = np.tile(
            [s * 0.167, 0.145, 0.219 if s == 1 else -0.114], (len(t), 1)
        )
        c["foot" + str(s)] = rot("y", s * 14 + 0 * t)
    q.update(solve_legs(c, g.b))
    prev = matrix(q["Hips"])
    q["Hips"] = quat(tr(matrix(q["Root"])) @ g.b["Hips"][:3, :3])
    q["Spine"] = quat(tr(matrix(q["Hips"])) @ prev @ matrix(q["Spine"]))
    assert np.max(abs(q["hip"] - c["hip"])) < 1e-5


def curve(q, r, g):
    # Use signed quaternion curves and a smooth, broad residual through
    # the original event orientations. No slowdown or holds at key times.
    k = r["clip"]
    n = r["frames"]
    step = (len(q["time"]) - 1) // n
    t = np.arange(len(q["time"])) / step
    legacy = step == 1
    events = sorted(set(r["events"]))
    if legacy:
        W = world(q, g.b)
        events = [int((W["RightHand"][1][:, 2] - q["RootTranslation"][:, 2]).argmax())]
        r.update(preserve_channels=True, reach_tick=events[0])
    anchors = np.array(events)
    width = 1.86 if legacy else 3.8
    G = np.exp(-0.5 * ((t[:, None] - anchors[None, :]) / width) ** 2)
    w = ease(t, 0, 2.5 if legacy else 5) * (1 - ease(t, n - (2.5 if legacy else 5), n))
    from scipy.interpolate import CubicSpline

    channels = [
        "Spine",
        "Chest",
        "UpperChest",
        "Neck",
        "Head",
        *(
            s + j
            for s, p in HANDS
            for j in ("UpperArm", "LowerArm", "Hand", "Shoulder")
        ),
    ]
    shift = np.zeros_like(t)
    if not legacy and r["family"] == "dual":
        for e in events:
            x = t - e
            shift += (
                (0.29 if k.endswith("dagger") else 0.23)
                * x
                * np.exp(-0.5 * ((x - 0.49) / 1.8) ** 2)
            )
    if "spin" in k:
        shift *= 0.68
        channels += [
            "Hips",
            *(s + j for s, p in HANDS for j in ("UpperLeg", "LowerLeg", "Foot")),
        ]
    for name in channels:
        A = matrix(q[name])
        v = matrix(
            gaussian_filter1d(quat(A), 0.74 if legacy else 4.3, axis=0, mode="nearest")
        )
        delta = R.from_matrix(A @ tr(v)).as_rotvec()
        ii = anchors * step
        correction = G @ np.linalg.solve(G[ii], delta[ii])
        new = R.from_rotvec((correction - delta) * w[:, None]).as_matrix() @ A
        q[name] = quat(matrix(CubicSpline(t, quat(new))(t + shift)))
    if r["family"] == "dual":
        for s, p in HANDS:
            mount(q, g.b, s, p)


def inspect(q, r, g):
    rate = round(1 / q["time"][1])
    step = rate // 30
    W = world(q, g.b)
    out = {}
    for s, p in HANDS:
        if r["family"] == "dual":
            v = unpack(g.part(r, s)["position"])
            pos = q[p + "origin"] + q[p + "rotation"][:, :, 1] * v[:, 1].max()
            floor = float(
                (q[p + "origin"][:, 1] + (q[p + "rotation"][:, 1] @ v.T).min(1)).min()
            )
        else:
            pos = W[s + "Hand"][1]
            floor = None
        jerk = length(np.diff(pos, n=3, axis=0)) * rate**3
        speed = length(np.diff(pos[::step], axis=0)) * 30
        out[s] = dict(
            jerk=float(jerk.max()),
            rms=float(np.mean(jerk**2) ** 0.5),
            floor_m=floor,
            events=[
                dict(tick=e, speeds=speed[e - 4 : e + 4].round(3).tolist())
                for e, side in zip(r["events"], r["sides"])
                if s == side
            ],
            peak=float(speed.max()),
            ankle_peak=float(h.leg(q, s)[0][:, 1].max()),
        )
    return out


def patch(js, clearance=False):
    # Bind authored local rotations to this actor's existing interpolants.
    # Keep the glTF animation, bones, sockets and mixer clock intact.
    values = read(OUT / ("armsB.json" if clearance else "arms.json"))
    assert set(values) == {"chr_def_dual_" + m for m in ("parry", "guard", "block")}
    marker = " window.armed803={resolve:variant803,menu:combat794};"
    js = once(
        js,
        marker,
        marker
        + """
 const arms814=ARMKEYS814;
 const bound814=new WeakMap();
 window.armPair814=(v,action)=>{
   const c=v.clip, set=arms814[c.name];
   if(!set)return;
   const left=left794.value,right=right794.value;
   const previous=bound814.get(action);
   if(previous?.left===left&&previous.right===right)return;
   const slots=((left==='sword')!==(right==='sword'))?set.mixed:set.regular;
   let count=0;
   for(let i=0;i<c.tracks.length;i++){
      const track=c.tracks[i], m=/(Right|Left)(UpperArm|LowerArm|Hand)\\.quaternion$/.exec(track.name);
      if(!m)continue;
      const name=m[1]+m[2], source=slots[m[1]==='Left'?left:right];
      if(typeof source[name]==='string'){
        const raw=atob(source[name]);
        source[name]=new Float32Array(Uint8Array.from(raw,x=>x.charCodeAt(0)).buffer);
      }
      const target=action._interpolants[i], value=source[name];
      if(!target||value.length!==track.values.length)throw Error('Invalid paired defense track '+track.name);
      target.sampleValues=value;
      count++;
   }
   if(count!==6)throw Error('Incomplete paired defense '+c.name);
   bound814.set(action,{left,right});
 };
""".replace("ARMKEYS814", dumps(values)),
    )
    return once(
        js,
        "  action.paused=false;action.enabled=true;\n  if(v.exchange805)sampleTransfer805(v,t);",
        "  window.armPair814(v,action);\n  action.paused=false;action.enabled=true;\n  if(v.exchange805)sampleTransfer805(v,t);",
    )


def legacy(q, d, binary, c, r):
    # Copy untouched samplers byte-for-byte into the new range so the room
    # packer can de-duplicate their accessors alongside the new rotations.
    assert r["preserve_channels"] and len(c["channels"]) == 446
    clock = m.append(d, binary, q["time"])
    d["accessors"][clock].update(type="SCALAR", min=[0.0], max=[float(q["time"][-1])])
    keep = set(
        ["Spine", "Chest", "UpperChest", "Neck", "Head"]
        + [
            s + j
            for s, p in HANDS
            for j in ("UpperArm", "LowerArm", "Hand", "Shoulder")
        ]
    )
    for ch in c["channels"]:
        target = ch["target"]
        name = d["nodes"][target["node"]]["name"]
        samp = c["samplers"][ch["sampler"]]
        src = d["accessors"][samp["output"]]
        assert src["count"] == len(q["time"]) and src["componentType"] == 5126
        if target["path"] == "rotation" and name in keep:
            values = m.continuous(q[name])
        else:
            view = d["bufferViews"][src["bufferView"]]
            assert "byteStride" not in view
            offset = view.get("byteOffset", 0) + src.get("byteOffset", 0)
            width = {"VEC3": 3, "VEC4": 4, "SCALAR": 1}[src["type"]]
            values = np.frombuffer(
                binary, dtype="<f4", count=src["count"] * width, offset=offset
            ).copy()
        out = m.append(d, binary, values)
        dst = d["accessors"][out]
        dst.update(
            {k: v for k, v in src.items() if k not in {"bufferView", "byteOffset"}}
        )
        samp.update(input=clock, output=out)


def build(clearance=False):
    rig = Rig()
    walk = rig.source("chr_adv_dual_walk")[0]
    rows = []
    report = {}
    extras = {}
    OUT.mkdir(parents=True, exist_ok=True)
    for k in rig.menu:
        if clearance and not k.startswith("chr_def_"):
            continue
        q, r = rig.source(k)
        info = report[k] = {}
        if r["family"] == "dual":
            info["mount_error"] = max(
                float(abs(q[p + "mount"] - walk[p + "mount"]).max()) for s, p in HANDS
            )
            if not k.startswith("chr_atk_"):
                assert info["mount_error"] < 1.0e-6, k
        if k.startswith("chr_def_"):
            tracks = extras[k] = {}
            info["guard"] = {}
            old = q
            for mode in ("regular", "mixed"):
                tracks[mode] = {}
                info["guard"][mode] = {}
                for head in rig.dual:
                    trial, data = brace(old, r, rig, head, mode == "mixed", clearance)
                    for value in data.values():
                        assert max(value["center_mm"], value["chest_mm"]) < 0.002
                        assert value["normal_dot"] < 1e-6
                    info["guard"][mode][head] = data
                    tracks[mode][head] = {
                        s + j: base64.b64encode(
                            m.continuous(trial[s + j]).astype("<f4").tobytes()
                        ).decode("ascii")
                        for s, p in HANDS
                        for j in ("UpperArm", "LowerArm", "Hand")
                    }
                    if head == "twin" and mode == "regular":
                        q = trial
        elif k.startswith("chr_atk_"):
            info["before"] = inspect(q, r, rig)
            if k.startswith(FULL):
                info["preserved"] = (
                    "813B wheel and matching start/loop/finish shared keys"
                )
                continue
            if "_melee_" in k or "_dual_cross" in k:
                planted(q, r, rig)
            if r.get("mode") in ("jump", "roll"):
                landing(q, r, rig)
            curve(q, r, rig)
            if "dash" in k:
                lead = []
                step = (len(q["time"]) - 1) // r["frames"]
                for e, s in zip(
                    r["events"] or [r["reach_tick"]],
                    r["sides"] or ["Right"],
                    strict=True,
                ):
                    other = "Right" if s == "Left" else "Left"
                    lead.append(
                        float((h.leg(q, other)[0] - h.leg(q, s)[0])[step * e, 2])
                    )
                assert min(lead) > 0.15
                info["opposite_lead_m"] = lead
            info["after"] = inspect(q, r, rig)
            for s, p in HANDS:
                if "_melee_" in k or "_dual_cross" in k:
                    assert np.ptp(h.leg(q, s)[0], axis=0).max() < 1e-6
                if r.get("mode") in ("jump", "roll"):
                    assert (
                        np.ptp(h.leg(q, s)[0][4 * (r["event"] + 5) :], axis=0).max()
                        < 1e-6
                    )
                assert info["after"][s]["rms"] < info["before"][s]["rms"] * 1.04, k
        else:
            info["preserved"] = "walk sockets match"
            continue
        assert all(np.isfinite(v).all() for v in q.values())
        if clearance:
            continue
        path = OUT / r["file"]
        np.savez(path, **q)
        rows.append(dict(r, source=m.digest(path)))
        print(k, flush=True)
    if clearance:
        assert len(extras) == 3
        write(OUT / "armsB.json", extras)
        write(OUT / "auditB.json", report)
        return
    assert len(rows) == 29
    write(OUT / "arms.json", extras)
    write(OUT / "audit.json", report)
    write(OUT / "trial.json", rows)


if __name__ == "__main__":
    import sys

    build("--clearance" in sys.argv)
