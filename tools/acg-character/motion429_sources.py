"""Reconcile Amemori 428 embedded skeletons with the actual donor and reference catalogs.

Run from any directory with Python and NumPy. For the first run pass --references
pointing at the Drive _motion_video_references directory. Only JSON source records
and historical Profile evidence are cached locally. Supply --blender with the Blender executable when refreshing. Reruns use those snapshots unless --references is supplied.
"""
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

import numpy as np
from human_deformation import read

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "Art/_incoming"
FIT = ART / "astraArt18/fitting"
ROOM = FIT / "cloth428"
LIB = ART / "humanoid_motion_library"
DRIVE = FIT / "drive83"
OUT = ART / "motion429/sources"
STUDIO = "c3ebc5be8cebdb3325be7d399bc6447da04b28050fe6dca65331e5d09af65d39"
MODEL = "5867ebc7e16596991ba967f8510413f2dd4940fb8a4c0e0f379be0fa6a5cefe1"
PASS = ART / "current/pass{}/amemori_sumiha/candidate/chr_protagonist_amemori_sumiha.glb"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def tracks(path):
    raw, g, array = read(path)
    joints = {i: g["nodes"][i]["name"] for i in g["skins"][0]["joints"]}
    result = {}
    for clip in g["animations"]:
        name = clip["name"]
        if not name.startswith("chr_"):
            continue
        require(name not in result, f"Duplicate action {name}")
        channels = {}
        for channel in clip["channels"]:
            target = channel["target"]
            if target["node"] not in joints or target["path"] == "weights":
                continue
            sampler = clip["samplers"][channel["sampler"]]
            bone = joints[target["node"]]
            key = (bone, target["path"])
            require(key not in channels, (name, key))
            times = array(sampler["input"])
            values = array(sampler["output"])
            interp = sampler.get("interpolation", "LINEAR")
            require(interp == "LINEAR" and len(times) == len(values), (name, key, interp))
            channels[key] = (interp, times, values)
        result[name] = channels
    return sha256(raw).hexdigest(), g["asset"]["extras"], result


def compare(name, current, donor, earlier):
    require(current.keys() == donor.keys() == earlier.keys(), f"Channel set differs {name}")
    counts = Counter()
    signature = sha256()
    max_residual = 0.0
    for key, (interp, t, a) in sorted(current.items()):
        bone, kind = key
        di, dt, b = donor[key]
        ei, et, c = earlier[key]
        require(di == ei == interp and t.tobytes() == dt.tobytes() == et.tobytes(),
                f"Sampling changed {name} {bone}")
        require(c.tobytes() == b.tobytes(), f"30/40b change {name} {bone}")
        signature.update(json.dumps([bone, kind, interp, len(t)]).encode() + t.tobytes() + a.tobytes())
        if a.tobytes() == b.tobytes():
            counts[kind] += 1
        else:
            require(kind == "translation", f"Unexpected change {name} {bone} {kind}")
            delta = a.astype(float) - b
            residual = float(np.abs(delta - delta[:1]).max())
            require(residual < 1e-6, (name, bone, residual))
            max_residual = max(max_residual, residual)
            counts["shifted_translation"] += 1
    return dict(track_sha256=signature.hexdigest(), exact_rotation=counts["rotation"],
                exact_translation=counts["translation"], shifted_translation=counts["shifted_translation"],
                exact_scale=counts["scale"], max_shift_residual_m=max_residual,
                seconds=max(float(t[-1, 0]) for _, t, _ in current.values()))


def drive_buffers(ids):
    matches = defaultdict(list)
    for row in json.loads((DRIVE / "motions.json").read_bytes())["clips"]:
        # Match drive_motion.js. Packaging suffixes are distinct from directions.
        action = re.sub(r"_(body|combined|skeleton)$", "",
                        re.sub(r" \(\d+\)$", "", Path(row["path"]).stem))
        if action not in ids:
            continue
        data = (DRIVE / "tracks" / (row["key"] + ".bin")).read_bytes()
        require(sha256(data).hexdigest() == row["key"], row["path"])
        frame_width = 4 + 4 * len(row["bones"])
        require(len(data) == row["frames"] * frame_width * 4, row["path"])
        values = np.frombuffer(data, "<f4").reshape(-1, frame_width)
        require(np.isfinite(values).all(), row["path"])
        matches[action].append(dict(path=row["path"], converted_sha256=row["key"],
                                    samples=row["frames"], duration=row["duration"]))
    return matches


def snapshot(directory):
    path = OUT / "reference_manifests.json"
    if directory:
        docs = {}
        for file in sorted(directory.glob("*/Batch*_manifest*.json")):
            raw = file.read_bytes()
            docs[file.relative_to(directory).as_posix()] = dict(sha256=sha256(raw).hexdigest(),
                                                               manifest=json.loads(raw))
        require(len(docs) == 25, "Expected batches 35 through 59")
        dump(path, docs)
    return json.loads(path.read_bytes())


def references(docs):
    by_id = defaultdict(list)
    for path, d in docs.items():
        doc = d["manifest"]
        for section, rows in doc.items():
            if not isinstance(rows, list):
                continue
            for row in rows:
                if not isinstance(row, dict):
                    continue
                action = row.get("cid") or row.get("action_id", "")
                source = row.get("source_file") or row.get("fn") or row.get("source") or row.get("derivation")
                if not source:
                    continue
                for name in re.findall(r"chr_[a-z0-9_]+", action):
                    by_id[name].append(dict(manifest=path, section=section, take=source,
                        original_clip=row.get("original_clip"), license_record=row.get("license") or (None if section.endswith("candidates_for_review") else doc.get("license")),
                        repository=row.get("source_url") or row.get("source_repo")
                            or doc.get("source_repo") or doc.get("source_repository"),
                        samples_reported=row.get("nf", row.get("frames")), status=row.get("status")))
    return by_id


def library_matches(catalog):
    assets = {a["id"]: a for a in catalog["clips"]}
    matches = {}
    for name, action in catalog["game_actions"].items():
        row = dict(status=action["coverage_status"])
        origin = action.get("hybrid_action") or action.get("retargeted_action")
        if origin:
            take = origin["profiles"]["female"]
            asset = assets[take["clip_id"]]
            require(digest(LIB / asset["path"]) == asset["sha256"], asset["path"])
            row.update(take=take, asset=asset, source=catalog["sources"][asset.get("source_id", asset["id"].split("/")[0])])
        matches[name] = row
    return matches


def overlays(name):
    if name in {"chr_walk", "chr_run"}:
        return "walk/run mixer L14068, run-weight correction L288"
    if name in {"chr_throw_card", "chr_throw_cube", "chr_throw_bead"}:
        return "release clock L906"
    if name == "chr_recall":
        return "right-hand clearance L493"
    if name == "chr_mine_pick":
        return "shoulder surface exception L463"
    return ""


def profile_snapshot(references, blender):
    from zipfile import ZipFile

    path = OUT / "profile_evidence.json"
    if blender:
        require(references, "--blender requires --references")
        base = references.parent / "chr_protagonist_amemori_sumiha"
        blend = base / "03b_blender/chr_protagonist_amemori_sumiha_03b_blender.blend"
        glb = base / "chr_protagonist_amemori_sumiha_03b_blender.glb"
        expected = "f721ea11f3274fd2c441ab923025b43131a2771515f597882a42574a59bfdc75"
        require(digest(blend) == expected, "Wrong editable Profile")
        script = """
import bpy, json
props = {a.name:{k:list(v) if k=='mocap_rows' else v for k,v in a.items()}
         for a in bpy.data.actions if a.name.startswith('chr_')}
print('PROFILE_RECORDS=' + json.dumps(props))
"""
        result = subprocess.run([str(blender), "--background", "--factory-startup",
            "--disable-autoexec", str(blend), "--python-exit-code", "1", "--python-expr", script],
            stdout=subprocess.PIPE, check=True, timeout=150)
        props = json.loads(next(line for line in result.stdout.splitlines()
                                if line.startswith(b"PROFILE_RECORDS=")).split(b"=", 1)[1])
        archive = references.parent / "_motion_sources/骨架來源與逐幀驗證.zip"
        with ZipFile(archive) as f:
            old = json.loads(f.read("amemori_sumiha/performance.json"))
            require(b"without external curves" in f.read("perform.py"), "Earlier accents changed")
        original = references.parent / "20261207_全角色接手備份/歷史模型/chr_protagonist_amemori_sumiha/previous-20261215/03b_blender"
        takes = {}
        for info in props.values():
            if info.get("mocap_source", "").startswith("CMU "):
                trial = info["mocap_source"].split()[1]
                file = original / "mocap" / (trial + ".bvh")
                if file.exists() and trial not in takes:
                    content = file.read_bytes()
                    takes[trial] = dict(sha256=sha256(content).hexdigest(),
                        frames=int(re.search(rb"Frames:\s*(\d+)", content).group(1)),
                        frame_time_s=float(re.search(rb"Frame Time:\s*([0-9.]+)", content).group(1)))
        require(digest(glb) == "71bf6909ce7d84ff695ff6143363d6c49c0f5996323d0c044a61c79675bbcda0", "Wrong Profile GLB")
        raw, doc, array = read(glb)
        joints = {i: doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]}
        rotation = {}
        for a in doc["animations"]:
            if a["name"] not in props:
                continue
            values = {}
            for ch in a["channels"]:
                target = ch["target"]
                if target["path"] != "rotation" or target["node"] not in joints:
                    continue
                sampler = a["samplers"][ch["sampler"]]
                data = sampler.get("interpolation", "LINEAR").encode()
                data += array(sampler["input"]).tobytes() + array(sampler["output"]).tobytes()
                values[joints[target["node"]]] = sha256(data).hexdigest()
            rotation[a["name"]] = values
        dump(path, dict(blend_sha256=expected, glb_sha256=sha256(raw).hexdigest(), actions=props,
             archived_sources=takes, rotations=rotation, accent_zip_sha256=digest(archive),
             older_accent_references={k:v["reference"] for k,v in old.items() if k in props}))
    return json.loads(path.read_bytes())


def profile_trace(name, clip, profile, catalog):
    props = profile["actions"][name]
    old = profile["rotations"][name]
    matches = []
    for (bone, kind), (interp, t, a) in clip.items():
        data = interp.encode() + t.tobytes() + a.tobytes()
        if kind == "rotation" and old.get(bone) == sha256(data).hexdigest():
            matches.append(bone)
    core = ["Hips", "Spine", "Chest", "UpperChest", "Neck", "Head"]
    core.extend(side + suffix for side in ("Left", "Right")
                for suffix in ("Shoulder", "UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot", "Toes"))
    require(all(bone in old for bone in core), name)
    mapped = props.get("reference_action")
    if props.get("run_retarget_source"):
        mapped = name
    if mapped:
        require(mapped in catalog and mapped == name, name)
    cmu = props.get("mocap_source", "")
    if cmu:
        bvh = profile["archived_sources"][cmu.split()[1]]
        require(all(1 <= row <= bvh["frames"] for row in props["mocap_rows"]), name)
    return dict(profile_cmu=cmu, profile_source_rows=",".join(map(str,props.get("mocap_rows", []))),
                profile_library=mapped or "", profile_run_override=props.get("run_retarget_source", ""),
                profile_exact_rotations=len(matches), profile_exact_core=sum(b in matches for b in core),
                profile_core_not_exact="|".join(b for b in core if b not in matches))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--references", type=Path)
    parser.add_argument("--blender", type=Path)
    options = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    require(digest(ROOM / "studio.js") == STUDIO, "428 player changed")
    model, meta, current = tracks(ROOM / "amemori_sumiha.glb")
    require(model == MODEL and meta["maleRetarget"] == {}, "428 model or retarget changed")
    donor, _, source = tracks(Path(str(PASS).format("40b")))
    early, _, earlier = tracks(Path(str(PASS).format("30")))
    require(donor == meta["sha256"], "Incorrect donor")
    require(len(current) == 158 and current.keys() == source.keys() == earlier.keys(), "Clip mismatch")
    contracts = defaultdict(list)
    for group in json.loads((ROOT / "Data/character-anims/character-anims.json").read_bytes()):
        for clip in group["clips"]:
            contracts["chr_" + clip["action_id"]].append(group["grip_mode"])
    require(len(contracts) == 151 and contracts.keys() <= current.keys(), "Forge IDs changed")
    profile = profile_snapshot(options.references, options.blender)
    catalog = library_matches(json.loads((LIB / "catalog.json").read_bytes()))
    require(current.keys() == profile["actions"].keys(), "Profile names changed")
    records = references(snapshot(options.references))
    buffers = drive_buffers(current)
    rows, details = [], {}
    for name, clip in sorted(current.items()):
        comparison = compare(name, clip, source[name], earlier[name])
        trace = profile_trace(name, clip, profile, catalog)
        lib = catalog.get(name, {})
        takes = records[name]
        paths = buffers[name]
        require(paths, name)
        details[name] = dict(comparison=comparison, profile_trace=trace, library_candidate=lib,
                             batch_candidates=takes, converted_references=paths)
        rows.append(dict(action_id=name, contract_modes="|".join(contracts.get(name, [])),
                         source="Amemori pass30 = pass40b joint tracks, fitted translations",
                         applied_original_take="unresolved", applied_license="unresolved",
                         **trace, **comparison, viewer_special_case=overlays(name),
                         library_candidate=lib.get("status", ""),
                         library_female_take=lib.get("asset", {}).get("path", ""),
                         library_license_record=lib.get("source", {}).get("license", ""),
                         drive83_entries=len(paths), batch_candidate_records=len(takes),
                         batch_takes=" | ".join(f"{t['manifest'].split('_')[0]} {t['section']} {t['take']}" for t in takes),
                         batch_license_records=" | ".join(sorted({t["license_record"] or "unspecified" for t in takes}))))
    summary = dict(model=model, player=STUDIO, pass40b=donor, pass30=early,
                   glb_attribution=meta["attribution"], clips=len(current), contract_actions=len(contracts),
                   extra_directions=sorted(current.keys()-contracts.keys()),
                   viewer_only={"chr_sleeve_cycle": "studio.js L13083, generated bind to idle, 186 frames at 30 Hz"},
                   profile_sources=Counter(("CMU + run override" if r["profile_run_override"] else
                        "CMU" if r["profile_cmu"] else "female50" if r["profile_library"] else "unmarked") for r in rows),
                   profile_core_matches=Counter(str(r["profile_exact_core"]) for r in rows),
                   historical_accent_references=len(profile["older_accent_references"]),
                   raw_take_replay_verified=0, per_clip_applied_license_proven=0,
                   same_id_library=Counter(r["library_candidate"] or "absent" for r in rows),
                   actions_with_batch_records=sum(bool(r["batch_candidate_records"]) for r in rows),
                   no_batch_records=[r["action_id"] for r in rows if not r["batch_candidate_records"]],
                   review_or_reject_only=[r["action_id"] for r in rows if not any(t["section"] in
                       {"passed_clips", "verified_passed_clips", "clips_in_batch", "archived_cmu_clips", "clips"}
                       for t in records[r["action_id"]])],
                   converted_entries=sum(map(len, buffers.values())),
                   max_shift_residual_m=max(r["max_shift_residual_m"] for r in rows),
                   totals={k:sum(r[k] for r in rows) for k in
                           ("exact_rotation", "exact_translation", "shifted_translation", "exact_scale")})
    dump(OUT / "summary.json", summary)
    dump(OUT / "actions.json", dict(summary=summary, actions=details))
    with (OUT / "actions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
