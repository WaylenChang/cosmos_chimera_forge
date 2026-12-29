"""Compare every gameplay branch with a study GLB without assuming game adoption."""

from pathlib import Path
import argparse
import json
import csv
from collections import Counter
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
from human_deformation import read
from motion430_stage import require, MODEL

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "Art/_incoming"
CONTRACT = ROOT / "Data/character-anims/character-anims.json"


def describe(clip, d, a):
    times = []
    steps = []
    movement = {}
    for channel in clip["channels"]:
        target = channel["target"]
        k = d["nodes"][target["node"]]["name"]
        s = clip["samplers"][channel["sampler"]]
        t = a(s["input"]).ravel()
        require(t[0] == 0 and np.all(np.diff(t) > 0), "time")
        times.append(float(t[-1]))
        x = a(s["output"])
        if target["path"] == "rotation":
            q = R.from_quat(x[[0, -1]])
            steps.append((float(np.degrees((q[0].inv() * q[1]).magnitude())), k))
        if target["path"] == "translation" and k in ("Root", "Hips"):
            movement[k] = (x[-1] - x[0]).tolist()
    peak, bone = max(steps)
    return dict(
        clip_seconds=round(max(times), 7),
        track_end_spread=round(max(times) - min(times), 6),
        end_rotation_delta_deg=round(peak, 3),
        bone=bone,
        root_end_delta_m=json.dumps(movement.get("Root")),
        hip_end_delta_m=json.dumps(movement.get("Hips")),
    )


def main(tag):
    out = ART / "motion509" / tag
    out.mkdir(parents=True, exist_ok=True)
    base = ART / "astraArt18/fitting" / ("motion" + tag)
    data = CONTRACT.read_bytes()
    raw, d, a = read(base / MODEL)
    digest = sha256(raw).hexdigest()
    require(
        digest == json.loads((base / (tag + ".json")).read_bytes())["inputs"][MODEL],
        "stage",
    )
    clips = {c["name"]: describe(c, d, a) for c in d["animations"]}
    with (ART / "motion438/register.csv").open(encoding="utf-8-sig") as f:
        reg = {r["clip"]: r for r in csv.DictReader(f)}
    with (ART / ("motion" + tag) / "agreement.csv").open() as f:
        mounted = {r["clip"]: r for r in csv.DictReader(f)}
    require(len(clips) == len(reg) == 213 and clips.keys() == reg.keys(), "register")
    grouped = set()
    branches = []
    for mode in json.loads(data):
        grip = mode["grip_mode"]
        groups = {g["group_id"]: g["weapon_types"] for g in mode["weapon_anim_groups"]}
        fps = mode["fps"]
        require(fps == 30, "fps")
        for ch in mode["clips"]:
            k = "chr_" + ch["action_id"]
            grouped.add(k)
            info = clips[k]
            group = ch.get("weapon_anim_group", "")
            variant = reg[k]["design"] if k in mounted else "none"
            require(
                k not in mounted or mounted[k]["study"] == reg[k]["study"],
                "use matching register",
            )
            if variant == "one_hand_shield only" and grip != "one_hand_shield":
                variant = "none"
            if variant == "bare only":
                variant = "bare only / equipment unverified"
            right = "Socket_HandR_Prop" in ch["active_sockets"]
            left = "Socket_HandL_Prop" in ch["active_sockets"]
            end = info["clip_seconds"] * fps
            frame_count = ch["frames"]
            diff = round(end - frame_count, 3)
            events = ch["events"]
            branches.append(
                dict(
                    clip=k,
                    mode=grip,
                    description=ch["description"],
                    hand=ch["hand"],
                    group=group,
                    group_weapons=" | ".join(groups.get(group, [])),
                    right_socket=right,
                    left_socket=left,
                    trial_candidate=variant,
                    game="untested",
                    loop=ch["loop"],
                    root_motion=ch["root_motion"],
                    frames=frame_count,
                    duration_ms=ch["duration_ms"],
                    **info,
                    end_minus_frames=diff,
                    clock="inclusive keys"
                    if diff == -1
                    else "full duration"
                    if diff == 0
                    else "review",
                    events=" | ".join(f"{ev['name']}@{ev['frame']}" for ev in events),
                    beyond_end=" | ".join(
                        ev["name"] for ev in events if ev["frame"] > end + 0.001
                    ),
                    on_last_key=" | ".join(
                        ev["name"] for ev in events if abs(ev["frame"] - end) < 0.001
                    ),
                )
            )
    require(
        len(grouped) == 151
        and len(branches) == len(set((z["clip"], z["mode"]) for z in branches)) == 349,
        "mode count",
    )
    other = [
        dict(clip=k, batch=reg[k]["batch"], **clips[k])
        for k in sorted(set(clips) - grouped)
    ]
    require(
        len(other) == 62 and sum(r["batch"] == "428" for r in other) == 7,
        "missing branches",
    )
    for rows, name in [(branches, "branches"), (other, "outside")]:
        with (out / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    summary = dict(
        stage=tag,
        glb=digest,
        contract=sha256(data).hexdigest(),
        branches=len(branches),
        clip_ids=len(grouped),
        outside=len(other),
        clock=Counter(x["clock"] for x in branches),
        late_events=sorted({x["clip"] for x in branches if x["beyond_end"]}),
        last_key=sorted({x["clip"] for x in branches if x["on_last_key"]}),
        loop_end_over_20deg=sorted(
            {
                x["clip"]
                for x in branches
                if x["loop"] and x["end_rotation_delta_deg"] > 20
            }
        ),
    )
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    print(summary)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("tag", type=int)
    main(str(p.parse_args().tag))
