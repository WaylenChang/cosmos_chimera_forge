"""Read-only checks for the local Astra fitting handoff. Standard library only."""
import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "Art/_incoming/astraArt18"
FIT = ART / "fitting"
ROLES = ("roen", "yeh_chengxi", "amemori_sumiha")
SLOTS = set("inner middle outer bottoms hat footwear hands studio_frames ear pack".split())
EVENTS = {"card": 12, "bead": 15, "cube": 18}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inputs(role):
    seal = {key.replace(chr(92), "/"): value for key, value in load(ART / f"{role}.seal.json").items()}
    for name in ("final.blend", "final.glb", "beauty.png"):
        key = f"{role}/{name}"
        require(digest(ART / key) == seal.get(key), f"Seal mismatch: {key}")


def exported(path):
    with path.open("rb") as stream:
        magic, version, size, length, kind = struct.unpack("<4s4I", stream.read(20))
        require((magic, version, size, kind) == (b"glTF", 2, path.stat().st_size, 0x4E4F534A), path)
        return json.loads(stream.read(length))


def wardrobe(doc):
    groups = {}
    for node in doc["nodes"]:
        meta = node.get("extras", {})
        if meta.get("reviewLayer") != "clothes":
            continue
        slot = meta.get("wardrobeSlot")
        pair = meta.get("wardrobeMeshes", [])
        require(slot in SLOTS and len(pair) == 2 and all(
            type(i) is int and 0 <= i < len(doc["meshes"]) for i in pair), node["name"])
        groups.setdefault(slot, []).append(node["name"])
    require(set(groups) == SLOTS, "Wardrobe slot mismatch")
    return groups


def check_throws(role):
    traces = load(FIT / f"{role}-flights.json")
    world = load(FIT / f"{role}-world.json")
    require(len(traces) == len(world) == 3, "Missing or repeated throw")
    require({t["suffix"] for t in traces} == set(dict(world)) == set(EVENTS), "Throw IDs")
    peak = 0
    for throw in traces:
        key = throw["suffix"]
        cut = EVENTS[key] / 30
        samples = throw["trace"]
        require(len(samples) == 9 and math.isclose(samples[3]["time"], cut), f"{key} event")
        require(throw["velocity"][2] > 0 and throw["meshes"] >= 5, f"{key} speed or digits")
        offsets = (-cut, -.07, -.001, 0, .001, .09, .18, -.07, .18)
        for sample, delta in zip(samples, offsets):
            require(math.isclose(sample["time"], cut + delta, abs_tol=1e-7), f"{key} probe timing")
            require(len(sample["pos"]) == 3 and all(map(math.isfinite, sample["pos"])), f"{key} position")
            parent = "flight" if sample["time"] >= cut else "Socket_HandR_Prop"
            require(sample["parent"] == parent, f"{key} attachment")
            if delta > 0:
                predicted = [p + v * delta for p, v in zip(samples[3]["pos"], throw["velocity"])]
                predicted[1] -= 4.905 * delta**2
                require(math.dist(sample["pos"], predicted) < .0001, f"{key} flight drift")
        for i, j in ((1, 7), (6, 8)):
            require(samples[i]["time"] == samples[j]["time"] and
                    math.dist(samples[i]["pos"], samples[j]["pos"]) < .0001, f"{key} seek drift")
        readings = dict(world)[key]
        require([t for t, _ in readings] == [-.1, -.025, -.001, .02, .07], f"{key} sample times")
        for _, digits in readings:
            require(len(digits) == 5, f"{key} incomplete probe")
            for gap, depth in digits.values():
                require(all(math.isfinite(v) and v >= 0 for v in (gap, depth)), f"{key} distance")
                peak = max(peak, depth)
    return peak


def review(role):
    path = FIT / f"{role}.glb"
    doc = exported(path)
    sha = digest(path)
    owners = load(FIT / "wardrobe-owners.json")[role]
    require(owners == {"sha256": sha, "slots": wardrobe(doc)}, "Owner inventory drift")
    clips = [clip["name"] for clip in doc["animations"]]
    revised = doc['asset'].get('extras',{}).get('rig') == 'amemori-40b'
    if revised:
        donor = ART.parent / 'current/pass40b/amemori_sumiha/candidate/chr_protagonist_amemori_sumiha.glb'
        require(digest(donor)==doc['asset']['extras']['sha256'], '40b donor mismatch')
        source = exported(donor)
        def joint_order(model):
            return [model['nodes'][i]['name'] for i in model['skins'][0]['joints']]
        require(joint_order(doc)==joint_order(source), '40b joint order')
        require(clips==[a['name'] for a in source['animations'] if a['name'].startswith('chr_')],
                '40b action inventory')
        if doc['scenes'][0].get('extras',{}).get('articulatedDigits'):
            motion = load(FIT / f'{role}-articulation.json')
            require(motion['hash']==sha and motion['clips']==clips, 'Stale articulation scan')
            require(list(motion['joints'])==joint_order(doc), 'Incomplete joint coverage')
            for side in ('Left','Right'):
                for digit in ('Thumb','Index','Middle','Ring','Little'):
                    key = side+digit
                    for part in ('Proximal','Intermediate','Distal'):
                        joint = motion['joints'][key+part]
                        require(joint['animated'] and joint['direct']>0, 'Unbound digit '+key+part)
                    for layer in ('body','dressed'):
                        ranges = motion['tips'][layer][key]['rangeMm']
                        require(len(ranges)==len(clips) and all(math.isfinite(t) for t in ranges)
                                and max(ranges)>.1, 'Stationary digit '+key)
        body = load(FIT / f'{role}-scan.json')
        require(body['currentKey'].endswith(role+':astra_fit') and
                [c['name'] for c in body['clips']]==clips, 'Body coverage mismatch')
        for c in body['clips']:
            for side in ('neckL','neckR','shoulderL','shoulderR'):
                region = c['regions'][side]
                require(c['frames']>0 and 0<region['min']<=region['max']<math.inf, 'Invalid body scan')
    require(len(set(clips)) == len(clips) == 158 and len(doc["skins"][0]["joints"]) == (276 if revised else 122),
            "Unexpected Profile rig or clip set")
    ledger = load(FIT / f"{role}-motion.json")
    require([c[0] for c in ledger] == clips, "Motion order mismatch")
    frames = sum(n for _, n, _ in ledger)
    require((FIT / f"{role}-motion.bin").stat().st_size == frames * (276*16+6 if revised else 4102) * 4, "Pose buffer size")
    scan = load(FIT / f"{role}-cloth-reviewed.json")
    require(scan["sha256"] == sha, "Cloth report drift")
    require([(c["clip"], c["frames"]) for c in scan["clips"]] ==
            [(name, n) for name, n, _ in ledger], "Cloth coverage mismatch")
    require(all(len(c["peak"]) == 2 and all(len(p) == len(scan["layers"]) for p in c["peak"])
                for c in scan["clips"]), "Incomplete style results")
    skin = other = 0
    for clip in scan["clips"]:
        for key, hit in clip["hits"].items():
            if key.endswith("/skin"):
                skin += hit[0]
            else:
                other += hit[0]
    worst = max(scan["clips"], key=lambda c: c["worst"]["ratio"])
    w = worst["worst"]
    peak = check_throws(role)
    return (f"{role} {sha[:12]} | {frames} frames | skin {skin}, layers {other} | "
          f"{w['ratio']:.2f}x {w['piece']} {worst['clip']} {w['time']:.3f}s | digit depth {peak} mm")


def shared(sources):
    donor = ART.parent / "rain-dec15-profile/chr_protagonist_amemori_sumiha/candidate/chr_protagonist_amemori_sumiha.glb"
    require(digest(donor) == load(ART / "amemori_sumiha-old.json")["sha256"], "Profile mismatch")
    if sources:
        return
    tools = load(FIT / "props/tools.json")["tools"]
    require(len(tools) == len({t["tool_id"] for t in tools}) == 13, "Hand tool count")
    for tool in tools:
        name = tool["glb"]
        require(Path(name).name == name and digest(FIT / "props" / name) == tool["sha256"], name)


def fingerprint():
    # Historical evidence can be checked without claiming it was signed at capture.
    paths = [ROOT / name for name in (
        "character-viewer.js", "tools/static_room.py", "tools/character_room.py",
        "tools/character-room/studio.js", "tools/character-room/verify-wardrobe.cjs",
        "tools/acg-character/scan_wardrobe.py", "tools/acg-character/report_wardrobe.py",
        "tools/acg-character/build_static_fitting.py", "tools/acg-character/rain_retarget.py",
        "tools/acg-character/fitting_surface.py", "tools/acg-character/fitting_wardrobe.py",
        "tools/acg-character/import_shared_props.py")]
    paths.append(FIT / "props/tools.json")
    for role in ROLES:
        paths.append(ART / f"{role}.seal.json")
        paths.extend(FIT / (role + suffix) for suffix in (
            ".glb", "-motion.bin", "-motion.json", "-cloth-before.json",
            "-cloth-reviewed.json", "-world.json", "-flights.json"))
    return {path.relative_to(ROOT).as_posix(): digest(path) for path in paths}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--inventory", action="store_true", help="Print owner JSON for all fitted exports")
    modes.add_argument("--fingerprint", action="store_true", help="Print current file hashes after checking")
    modes.add_argument("--baseline", action="store_true", help="Also compare the recorded Astra 18 handoff")
    modes.add_argument("--sources-only", action="store_true", help="Check study seals and Profile only")
    parser.add_argument("--role", choices=ROLES, action="append")
    args = parser.parse_args()
    if args.role and (args.inventory or args.baseline or args.fingerprint):
        parser.error("Whole-run modes require all roles")
    if args.inventory:
        paths = {role: FIT / f"{role}.glb" for role in ROLES}
        print(json.dumps({role: {"sha256": digest(path), "slots": wardrobe(exported(path))}
                          for role, path in paths.items()}, indent=2))
        return
    failures = []
    for role in ["shared", *(args.role or ROLES)]:
        try:
            if role == "shared":
                shared(args.sources_only)
            else:
                inputs(role)
                if not args.sources_only:
                    summary = review(role)
                    if not args.fingerprint:
                        print(summary)
        except (OSError, ValueError, KeyError, TypeError, IndexError, struct.error) as error:
            failures.append(f"{role}: {error}")
    if failures:
        raise SystemExit("\n".join(failures))
    if args.fingerprint:
        print(json.dumps(fingerprint(), indent=2))
        return
    if args.baseline:
        saved = load(ROOT / "docs/pipeline/characters/astra18-evidence.json")
        now = fingerprint()
        changed = sorted(k for k in saved.keys() | now.keys() if saved.get(k) != now.get(k))
        if changed:
            raise SystemExit("Handoff drift: " + ", ".join(changed))
    print("Recorded checks consistent within selected scope. Live playback and acceptance remain separate.")


if __name__ == "__main__":
    main()
