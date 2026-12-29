"""Overlay reviewed studies on the baked recovery library, preserving unrelated tracks exactly."""

import json
import sys
import csv
import subprocess
from pathlib import Path
from copy import deepcopy
from hashlib import sha256
from tempfile import TemporaryDirectory
from human_deformation import read
from motion630_core import BASE, skeleton, channels, build, audit, require
from motion670_parity import compare

OLD = BASE / "motion630/667/recovery"
GLB = "Amemori-428-motions.glb"
EXTRA = {
    "chr_atk_smg_2h_line",
    "chr_atk_sniper_2h_line",
    "chr_atk_marksman_2h_line",
    "chr_atk_rocket_launcher_2h_line",
    "chr_atk_revolver_1h_line",
}


def merge(version):
    folder = BASE / f"astraArt18/fitting/motion{version}"
    model = "amemori_sumiha.glb"
    raw, live, get = read(folder / model)
    pins = json.loads((folder / f"{version}.json").read_bytes())["inputs"]
    require(sha256(raw).hexdigest() == pins[model], "room")
    js = (folder / "studio.js").read_bytes()
    require(sha256(js).hexdigest() == pins["studio.js"], "player")
    old, lib, arr = read(OLD / GLB)
    require(
        sha256(old).hexdigest()
        == json.loads((OLD / "manifest.json").read_bytes())["sha256"],
        "recovery",
    )
    require(skeleton(live)[0] == skeleton(lib)[0], "bind")
    tags = (
        [744, 745, 754, 755]
        + ([756, 762] if version >= 762 else [])
        + ([764] if version >= 764 else [])
        + ([772] if version >= 772 else [])
        + ([785] if version == 785 else [])
    )
    jobs = {}
    for n in tags:
        for r in json.loads((BASE / f"motion{n}/trial.json").read_bytes()):
            k = r["clip"]
            require(
                k not in jobs
                or (
                    n == 785
                    and (jobs[k][0], r["design"])
                    in {(745, 781), (755, 782), (762, 783)}
                )
                or (n == 764 and jobs[k][0] == 755 and k in EXTRA),
                k,
            )
            jobs[k] = (n, r)
    catalog = {c["name"]: c for c in lib["animations"]}
    require(
        len(catalog) == 213
        and {c["name"] for c in live["animations"]} - catalog.keys() == EXTRA,
        "scope",
    )
    slot = skeleton(live)[1]
    offset = len(lib["accessors"])
    lib["accessors"].extend(live["accessors"])
    for c in live["animations"]:
        name = c["name"]
        if name not in jobs:
            continue
        track = deepcopy(c)
        for ch in track["channels"]:
            dest = ch["target"]
            dest["node"] = slot[dest["node"]]
        for s in track["samplers"]:
            for key in ("input", "output"):
                s[key] += offset
        if name in catalog:
            a, b = [channels(x, skeleton(lib)[1]) for x in (track, catalog[name])]
            require(set(a) == set(b), name + " channels")
            for marker, s in a.items():
                require(
                    abs(
                        get(s["input"] - offset)[-1].item()
                        - arr(b[marker]["input"])[-1].item()
                    )
                    < 1e-6,
                    name + " duration",
                )
        catalog[name] = track
    lib["animations"] = list(catalog.values())
    return (
        lib,
        lambda i: arr(i) if i < offset else get(i - offset),
        jobs,
        pins,
        js.decode(),
    )


def compact_meshes(meshes, props):
    # Alias only identical topology, positions and colors. Keep independent hand sockets.
    unique = {}
    lookup = {}
    for name, mesh in sorted(meshes.items()):
        same = next((k for k, m in unique.items() if m == mesh), name)
        lookup[name] = same
        unique[same] = mesh
    for row in props.values():
        row["mesh_keys"] = [lookup[k] for k in row["mesh_keys"]]
    require(
        set(unique) == {m for row in props.values() for m in row["mesh_keys"]},
        "mesh references",
    )
    return unique


def paired(js, row, log, item, meshes):
    from motion772_stage import PAIRS, SOURCES
    from motion744_stage import digest

    k = row["clip"]
    camera = row["camera"]
    require(
        digest(SOURCES[k][1]) == row["source"] and log["tool_delta"] < 1e-5, k + " pair"
    )

    def read_const(name):
        text = f"const {name}="
        return json.JSONDecoder().raw_decode(js[js.index(text) + len(text) :])[0]

    def add(owner, key, part):
        name = f"{owner}/{key}"
        meshes[name] = {b: part[b] for b in ("position", "color", "index")}
        return name

    item.update(prop_group=camera, prop=row["held"], event_frame_30=row["event"])
    record = dict(group=camera, role_order=PAIRS[camera], event_frame_30=row["event"])
    if camera == 452:
        mounts = read_const("mounts452")
        kit = read_const("kit433")
        cut = json.loads((BASE / "motion771/solve.json").read_bytes())
        check = json.loads((BASE / "motion771/contacts.json").read_bytes())
        require(
            check["body"] == row["source"]
            and check["samples"] == 93
            and not check["skin"]
            and not check["weapon"]
            and cut["edge_dot"] > 0.90
            and cut["velocity"][1] < 0,
            "sword edge",
        )
        record.update(
            label="單手劍下斬",
            track=dict(
                held="Right", mount=mounts["Right"], left_mount=mounts["Left"], set={}
            ),
            mesh_keys=[add(433, s, kit[s]) for s in PAIRS[camera]],
            candidate_blade_point_m=cut["contact_m"],
            edge_dot=cut["edge_dot"],
        )
        item["trial"] = (
            "Right sword and left shield only. Dual wield requires separate mounts."
        )
    else:
        group = read_const(f"props{camera}")
        record.update(label=group["labels"][k], track=group["tracks"][k])
        if camera == 579:
            record["mesh_keys"] = [
                add(t, s, read_const(f"props{t}")["parts"][s])
                for t, s in zip([548, 530], PAIRS[camera])
            ]
            item["trial"] = "Right sword and left shield only."
        else:
            record["mesh_keys"] = [
                add(623, s, group["parts"][s]) for s in PAIRS[camera]
            ]
            seat = json.loads((BASE / "motion772/seat.json").read_bytes())[k]
            require(seat["seated"] == row["event"], k + " seat")
            record["seat"] = seat
        if k == "chr_weapon_sheathe":
            item["event_frame_30"] = record["event_frame_30"] = None
            item["trial"] = (
                "Dagger with hip sheath. Seating cue is separate from game events."
            )
    return record


def pack(version, test):
    doc, arr, jobs, pins, js = merge(version)
    out = BASE / (
        "motion758"
        if version == 755
        else "motion786"
        if version == 785
        else "motion773"
        if version == 772
        else "motion765"
        if version == 764
        else "motion760"
    )
    with TemporaryDirectory(dir=BASE) as tmp:
        file = Path(tmp) / GLB
        file.write_bytes(build(doc, arr))
        _, stats = audit(doc, arr, file, count=218)
        smoke = json.loads(
            subprocess.check_output(
                [
                    "node",
                    str(Path(__file__).with_name("motion630_play.cjs")),
                    str(file),
                    "218",
                ]
            )
        )
        require(smoke["sha256"] == stats["sha256"] and smoke["clips"] == 218, "replay")
        print(stats, smoke, flush=True)
        if test:
            return
        _, d, a = read(file)
        old = {
            r["clip"]: r
            for r in csv.DictReader((OLD / "review.csv").open(encoding="utf8"))
        }
        report = []
        mapping = json.loads((OLD / "game-adapter.json").read_bytes())
        clips = {c["clip"]: c for c in mapping["clips"]}
        props = {}
        meshes = {}
        for c in d["animations"]:
            k = c["name"]
            if k not in jobs:
                report.append(old[k])
                continue
            tag, r = jobs[k]
            root = BASE / f"motion{tag}"
            log = json.loads((root / "audit.json").read_bytes())[k]
            data = (root / f"views/{k}.json").read_bytes()
            digest = sha256(data).hexdigest()
            require(digest == log["receipt"], k + " receipt")
            frames = json.loads(data)["frames"]
            errors = compare(d, a, c, frames)
            peak = max(z.max() for z in errors.values())
            require(len(errors) == 53 and peak < 0.01, k + " parity")
            report.append(
                dict(
                    clip=k,
                    room=tag,
                    receipt=digest,
                    keys=len(frames),
                    peak_deg=round(float(peak), 8),
                    changed=" ".join(r.get("updated", ["addition"])),
                    contacts120="",
                )
            )
            if k in EXTRA:
                clips[k] = dict(
                    clip=k,
                    bound=False,
                    batch="firearm proposal",
                    seconds=len(frames) / 30,
                    branches=[],
                )
            item = clips[k]
            item.update(
                study=tag,
                design=r["design"],
                trial="Local 428 weapon revision",
                source_npz=r["source"],
            )
            if tag == 772:
                props[k] = paired(js, r, log, item, meshes)
                continue
            camera = r.get("camera")
            if camera:
                item.update(prop=r["held"], event_frame_30=r["event"] or None)
            if tag == 744:
                camera = 612 if r["design"] == 743 else 613
            if not camera:
                from motion715_stage import base

                camera = base()[k]
                if camera == 632:
                    camera = 627
            marker = f"const props{camera}="
            group = json.JSONDecoder().raw_decode(js[js.index(marker) + len(marker) :])[
                0
            ]
            gear = group["tracks"][k]
            props[k] = dict(label=group["labels"][k], track=gear, group=camera)
            item["prop_group"] = camera
            geo = gear.get("profile", gear["held"])
            owner = (
                510
                if camera == 582 and geo == "hammer"
                else 516
                if camera == 585 and geo == "spear"
                else camera
            )
            start = f"const props{owner}="
            meshset = json.JSONDecoder().raw_decode(js[js.index(start) + len(start) :])[
                0
            ]["parts"]
            ids = [geo] if camera != 613 else ["left", "right"]
            for key in ids:
                meshes[f"{owner}/{key}"] = meshset[key]
            props[k]["mesh_keys"] = [f"{owner}/{key}" for key in ids]
            if tag == 744:
                props[k]["event_frame_30"] = log["event"]["frame"]
            if r["design"] in (752, 763):
                info = json.loads((BASE / f"motion{r['design']}/{k}.json").read_bytes())
                props[k].update(
                    muzzle_at_event=info["muzzle"],
                    aim_at_event=info["aim"],
                    recoil_visual=info.get("visual_recoil_frames", []),
                )
            from motion767_events import proof

            if tag == 785:
                from motion785_stage import evidence

                evidence(r, log, frames, props[k], item)
            else:
                proof(tag, r, frames, props[k])
            if r["design"] in (746, 757):
                if "game_marker_m" in props[k]:
                    item["candidate_hit_marker_m"] = props[k]["game_marker_m"]
                if props[k].get("travel_m"):
                    item["candidate_hip_travel_m"] = props[k]["travel_m"]
                    item["controller_warning"] = (
                        "Use clip displacement once. Retest the hit marker and movement before adoption."
                    )
            if r["design"] in (747, 748, 752, 763):
                item["muzzle"] = props[k].get("muzzle_at_event")
                item["aim"] = props[k].get("aim_at_event")
            if r["design"] == 763:
                require(info["body"] == r["source"], k + " optic proof")
                props[k]["aim_windows"] = info["aim_windows"]
            if tag == 744 and r["design"] == 743:
                item["prop"] = gear["profile"]
                props[k]["local_muzzle"] = (
                    __import__("motion743_props")
                    .weapon(gear["profile"])
                    .MUZZLE.tolist()
                )
                props[k]["contact"] = log["event"]
            if k in EXTRA:
                item["proposed_events"] = [dict(name="ev_spawn_fx", frame=r["event"])]
                item["hand"] = "right" if camera == 605 else "both"
        meshes = compact_meshes(meshes, props)
        mapping.update(
            glb_sha256=stats["sha256"],
            clips=list(clips.values()),
            status="Local 428 import study. 158 mapped IDs, 55 prior proposals and five unbound firearm proposals. No game data modified.",
        )
        require(sum(bool(r["bound"]) for r in clips.values()) == 158, "mapped scope")
        stats.update(
            playback=smoke,
            stage=version,
            replacements=len(jobs) - 5,
            extra=sorted(EXTRA),
            parent=json.loads((OLD / "manifest.json").read_bytes())["sha256"],
            player=pins["studio.js"],
        )
        for name, obj in [
            ("manifest", stats),
            ("game-adapter", mapping),
            ("weapon-tracks", props),
            ("weapon-meshes", meshes),
        ]:
            (file.parent / f"{name}.json").write_text(
                json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf8"
            )
        with (file.parent / "review.csv").open("w", encoding="utf8", newline="") as fd:
            w = csv.DictWriter(fd, fieldnames=report[0])
            w.writeheader()
            w.writerows(report)
        require(not out.exists(), "immutable")
        file.parent.rename(out)
        print(out)


if __name__ == "__main__":
    pack(
        785
        if "--handoff" in sys.argv
        else 772
        if "--followup" in sys.argv
        else 764
        if "--optic" in sys.argv
        else 762
        if "--heavy" in sys.argv
        else 755,
        "--test" in sys.argv,
    )
