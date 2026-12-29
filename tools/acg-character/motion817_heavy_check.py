from motion816_stage import Study, STAGE, HOME, write
from motion817_heavy import h, AXES, apply, carry, grips, hull, load, BONES, np
from motion814_heavy import check
from motion815_heavy import saved, Scan
import sys
import base64


def mass_model(s, stem):
    """Adapt 742's hypothetical shell model to the actual mounted mesh."""
    k = "chr_adv_" + stem + "_idle"
    part = s.kit(s.menu[k]["camera"])["parts"][s.track(k)["held"]]
    v = (
        np.frombuffer(base64.b64decode(part["position"]), "<f4")
        .reshape(-1, 3)
        .astype(float)
    )
    faces = v[np.frombuffer(base64.b64decode(part["index"]), "<u2").reshape(-1, 3)]
    head = faces[faces[:, :, 1].min(1) > 0.45]
    a, b, c = head.transpose((1, 0, 2))
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) * 0.5
    center = np.average(head.mean(1), axis=0, weights=area)
    thickness, density = (0.00105, 2700) if stem == AXES[0] else (0.00062, 7800)
    hm = area.sum() * thickness * density
    top = faces[faces[:, :, 1].min(1) < 0.1, :, 1].max()
    shaft = (top + 0.381) * np.pi * 0.01745**2 * 730
    cap = (8 * np.sin(np.pi / 8) * 0.02**2 - np.pi * 0.01745**2) * 0.03 * 8500
    axis = [
        (center[1] * hm * z + (top - 0.381) * 0.5 * shaft - 0.366 * cap)
        / (hm * z + shaft + cap)
        for z in (0.8, 1, 1.2)
    ]
    first = head[:, :, 1].min()
    target = np.floor((first - 0.055) * 200) / 200
    assert abs(carry(stem)["Right"] - target) < 1e-6
    return dict(
        head_shell_mm=thickness * 1000,
        head_density=density,
        shaft_kg=shaft,
        cap_kg=cap,
        head_kg=hm,
        estimated_axis_m=axis,
        first_head_m=first,
        grip_m=target,
    )


s = Study(STAGE)
apply(s)
out = {}
scans = {}
for k, q in s.edits.items():
    stem = s.menu[k]["stem"]
    cam = s.menu[k]["camera"]
    held = s.track(k)["held"]
    v = hull(s.kit(cam)["parts"][held])
    old = s.read(k)
    e = s.clips[k]["extras"]["events30"]
    f = load(old, k, e, s.routes.get(k, {}).get("tick", 0))
    info = out[k] = {}
    for tag, take in (("before", old), ("after", q)):
        x = check(take, dict(clip=k, event=1, frames=2), v, saved(stem))
        g = grips(take)
        info[tag] = dict(
            floor_mm=x["floor_mm"],
            wrist_deg=max(z["wrist_deg"] for z in x["grips"].values()),
            joint_step=x["worst"],
            rear_min_mm=float(g["Left"][0][:, 1].min() * 1000),
            front_start_mm=float(g["Right"][0][0, 1] * 1000),
            front_end_mm=float(g["Right"][0][-1, 1] * 1000),
        )
        if k.startswith("chr_atk_"):
            info[tag]["front_events_mm"] = (
                g["Right"][0][4 * np.array(e), 1] * 1000
            ).tolist()
    error = abs(
        grips(q)["Right"][0][:, 1] - ((1 - f) * carry(stem)["Right"] - 0.144 * f)
    )
    info["error_mm"] = float(error.max() * 1000)
    if k.startswith("chr_atk_"):
        ix = 4 * np.array(e)
        info["event_displacement_mm"] = float(
            np.max(np.linalg.norm(old["origin"][ix] - q["origin"][ix], axis=1)) * 1000
        )
        if k.endswith(("_front", "_burst", "_jump", "_roll")):
            j = 4 * np.arange(e[0] + 8, e[0] + 24)
            info["ground_after_mm"] = (1000 * h.elevation(q, v)[j]).round(1).tolist()
            print(k, info["ground_after_mm"], flush=True)
    assert all(
        np.array_equal(old[b], q[b])
        for b in q.keys() - set(BONES) - {"rotation", "origin"}
    )
    if (
        info["error_mm"] > 0.01
        or info["after"]["joint_step"][1] > 14
        or info["after"]["floor_mm"] < 0
        or info.get("event_displacement_mm", 0) > 0.01
        or info["after"]["wrist_deg"] > 90
    ):
        print(k, info, flush=True)
    if (
        "--skin" in sys.argv
        and (len(sys.argv) < 4 or any(k.endswith(z) for z in sys.argv[3:]))
        and k
        in {
            f"chr_{part[0]}_{stem}_{part[1]}"
            for part in (
                ("adv", "roll_forward"),
                ("atk", "front"),
                ("atk", "sweep_l"),
                ("atk", "dash"),
                ("atk", "roll"),
                ("atk", "jump"),
                ("atk", "rise"),
            )
        }
    ):
        h.kit = {cam: s.kit(cam)}
        if stem not in scans:
            scans[stem] = Scan(s.d, s.a, dict(held=held, camera=cam))
        ticks = (
            [16, 22, 28, 33, 33.25, 36]
            if not e
            else [e[0] + i for i in (-12, -8, -4, 0, 6, 9, 12, 15, 18, 20)]
        )
        for tag, take in (("before", old), ("after", q)):
            info[tag]["contact"] = scans[stem].audit(
                take, (4 * np.array(ticks)).astype(int)
            )
        print(
            k, "skin", info["before"]["contact"], info["after"]["contact"], flush=True
        )
path = HOME.with_name("motion817") / "heavy"
path.mkdir(parents=True, exist_ok=True)
assert len(out) == 78
for k, entry in out.items():
    assert (
        entry["error_mm"] < 0.005
        and entry["after"]["floor_mm"] >= 0
        and entry.get("event_displacement_mm", 0) < 0.001
    ), k
write(path / (sys.argv[1] + ".json"), out)
write(path / (sys.argv[1] + "-mass.json"), {stem: mass_model(s, stem) for stem in AXES})
print(len(out), max(row["error_mm"] for row in out.values()))
