"""Read the AF review without running a builder, player, installer or ZIP member."""
import argparse
import csv
import hashlib
import json
import math
import struct
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / ".local/rebuild40"
AF = DATA / "SingleAF"
ROOM = ROOT / "tools/character-room/animation-lab/sparring/rebuild"
ARCHIVE = "79f9cd1faabe7c4fb7f7cc48560192bb7035a021c50b65135e9b8697724151b1"
STEMS = {"dual": 45, "dagger_wand_1h": 39, "sword_1h": 37, "sword_shield_guard": 38, "axe_1h": 40}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(stream):
    return hashlib.file_digest(stream, "sha256").hexdigest()


def hash_file(path):
    with path.open("rb") as f:
        return digest(f)


def rows(name):
    with (AF / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def proof(name):
    return json.loads((AF / (name + ".json")).read_bytes())


def winding(points):
    """Signed yaw about the vertical axis on a densely sampled active interval."""
    angles = []
    for x, z in points:
        require(math.isfinite(x) and math.isfinite(z) and math.hypot(x, z) > 1e-5, "Invalid radius")
        angles.append(math.atan2(x, z))
    steps = [math.degrees(math.remainder(b - a, math.tau)) for a, b in zip(angles, angles[1:])]
    require(steps and min(steps) > 0 and max(steps) < 180, "Stall, reversal or ambiguous increment")
    return sum(steps)


def phase_check(edge, slot, start, end):
    if edge["mode"] == "queue":
        if edge["first"] == slot:
            require(edge["depart"] >= end, "Queue cuts the stroke short")
        if edge["last"] == slot:
            require(edge["resume"] <= start, "Queue skips the start of the stroke")


def midpoint(a, b, rotation):
    sign = -1 if rotation and sum(x*y for x, y in zip(a, b)) < 0 else 1
    value = [(x + sign*y) / 2 for x, y in zip(a, b)]
    if rotation:
        length = math.hypot(*value)
        require(length > 0, "Invalid rotation")
        value = [x / length for x in value]
    return value


def track(doc, blob, start, clip, node, prop):
    """Read this rig's dense float channels and their glTF LINEAR midpoints."""
    def accessor(index):
        a = doc["accessors"][index]
        view = doc["bufferViews"][a["bufferView"]]
        fmt = {"SCALAR": "<f", "VEC3": "<3f", "VEC4": "<4f"}[a["type"]]
        size = struct.calcsize(fmt)
        require(a["componentType"] == 5126 and view.get("byteStride", size) == size, "Unexpected layout")
        base = start + view["byteOffset"] + a.get("byteOffset", 0)
        return [struct.unpack_from(fmt, blob, base + i*size) for i in range(a["count"])]

    channels = [v for v in clip["channels"] if v["target"] == {"node": node, "path": prop}]
    require(len(channels) == 1, (clip["name"], node, prop))
    sampler = clip["samplers"][channels[0]["sampler"]]
    require(sampler.get("interpolation", "LINEAR") == "LINEAR", "Unexpected interpolation")
    keys = accessor(sampler["output"])
    times = accessor(sampler["input"])
    n = clip["extras"]["frames"]
    require(len(keys) == len(times) and len(keys) in (1, n), "Channel length")
    require(all(abs(t[0] - i/120) < 1e-6 for i, t in enumerate(times)), "Unexpected clock")
    if len(keys) == 1:
        return keys * (2*n-1)
    result = [keys[0]]
    for a, b in zip(keys, keys[1:]):
        result.extend((midpoint(a, b, prop == "rotation"), b))
    return result


def check_spin(doc, blob, offset, clip, measurements, baseline):
    meta = doc["asset"]["extras"]
    info = clip["extras"]
    hit = info["event"]["tick"]
    first, last = info["level"]
    require([first, last] == [hit-20, hit+48] and 0 < first < last < info["frames"]-1, "Strike interval")
    for edge in meta["edges"].values():
        phase_check(edge, clip["name"], first, last)
    cut = slice(2*first, 2*last+1)
    hips = track(doc, blob, offset, clip, 1, "translation")
    for node, key in enumerate(meta["props"], 54):
        if "shield" in key:
            continue
        mount = doc["nodes"][node]
        require(mount["name"].endswith(key.split("-")[0]), key)
        mesh = doc["meshes"][mount["mesh"]]
        pos = mesh["primitives"][0]["attributes"]["POSITION"]
        length = doc["accessors"][pos]["max"][1]
        scales = track(doc, blob, offset, clip, node, "scale")
        require(all(min(s) > .99 and max(s) < 1.01 for s in scales[cut]), key)
        grips = track(doc, blob, offset, clip, node, "translation")
        axes = [(2*(x*y-z*w), 1-2*(x*x+z*z), 2*(y*z+x*w))
                for x, y, z, w in track(doc, blob, offset, clip, node, "rotation")]
        tips = [tuple(p+length*a for p, a in zip(g, d)) for g, d in zip(grips, axes)]
        def relative(points):
            return winding((v[0]-h[0], v[2]-h[2]) for v, h in zip(points[cut], hips[cut]))
        def center(i):
            coords = [v[i] for v in tips[cut]]
            return (min(coords) + max(coords)) / 2
        cx, cz = center(0), center(2)
        values = dict(hiltTravel=relative(grips), tipTravel=relative(tips),
                      axisTravel=winding((x, z) for x, _, z in axes[cut]),
                      fixedTravel=winding((x-cx, z-cz) for x, _, z in tips[cut]))
        row = measurements.pop((meta["stem"], key))
        require(int(float(row["first"])) == first and int(float(row["last"])) == last, "Window drift")
        for field, angle in values.items():
            require(angle >= 360 and abs(angle-float(row[field])) < .002, (key, field, angle))
        old = baseline.pop((meta["stem"], key))
        require(len(old) == len(tips[cut]), "Missing height samples")
        require(all(abs(float(r["key"])-(first+i/2)) < 1e-6 and
                    abs(float(r["y"])-v[1]) < .0003 for i, (r, v) in enumerate(zip(old, tips[cut]))),
                "AD height path changed")
        print(key.split("-")[0], "tip %.2f, fixed center %.2f degrees" %
              (values["tipTravel"], values["fixedTravel"]))


def packed_length(edges, prop_count):
    expected = 0
    for edge in sorted(edges.values(), key=lambda x: x["offset"]):
        require(edge["offset"] == expected and edge["density"] in (1, 2, 4), "Packed edge layout")
        require(edge["frames"] > 0, "Empty connector")
        if edge["swaps"]:
            require(edge["density"] == 4, "Grip change clock")
        expected += (1+(edge["frames"]-1)*edge["density"])*(215+10*prop_count)
    return expected


def graph(stem, path, measurements, baseline):
    blob = path.read_bytes()
    magic, version, size, length, kind = struct.unpack_from("<5I", blob)
    require((magic, version, size, kind) == (0x46546C67, 2, len(blob), 0x4E4F534A), path)
    doc = json.loads(blob[20:20+length])
    meta = doc["asset"]["extras"]
    require((meta["stem"], meta["stage"], meta["revision"], meta["rate"]) == (stem, "SQAF", 41, 120), stem)
    require(meta["parent"] == hash_file(DATA / "B" / (stem + "_sqAD.glb")), "Wrong pose parent")
    clips = {a["name"]: a for a in doc["animations"]}
    require(len(clips) == len(doc["animations"]) == STEMS[stem], stem)
    edges = meta["edges"]
    expected = packed_length(edges, len(meta["props"]))
    require(4*expected == doc["bufferViews"][meta["edgeView"]]["byteLength"], "Truncated transitions")
    queues = 0
    for a, b in product(clips, repeat=2):
        out, into = meta["transitions"][a][b]
        require(edges[out]["first"] == a and edges[into]["last"] == b, (stem, a, b))
        key = meta["combinations"].get(a, {}).get(b)
        if key:
            queues += 1
            require((edges[key]["first"], edges[key]["last"]) == (a, b), key)
    if stem == "dual":
        require("takeoff" in edges["sq_attack__atk_flurry_loop"] and
                "touchdown" in edges["sq_atk_flurry_loop__attack"], "Missing flight phase")
    check_spin(doc, blob, 28+length, clips["atk_spin" if stem == "dual" else "atk_charged_spin"],
               measurements, baseline)
    return len(edges), queues


def check_grasp(contact):
    require(int(contact["under90"]) == int(contact["underTwo"]) == 0 and
            float(contact["minDeg"]) >= 90 and int(contact["minDigits"]) >= 2,
            "Missing opposition on " + contact["slot"])


def evidence():
    poses = [r for r in rows("pose-control") if r["bank"] == "AF"]
    require(len(poses) == 6 and all(
        float(r["maxCoreMM"]) < .001 and float(r["coreRotationError"]) < 1e-6 and
        float(r["heightKeyMM"]) < .001 and float(r["heightHalfMM"]) < .28 and
        float(r["pitchDeg"]) < .03 for r in poses), "AD posture changed")
    attacks = [r for r in rows("amplitude") if r["active"] == "True"]
    require(len(attacks) == 94 and all(
        min(float(r[k]) for k in ("arc", "span", "peak", "contact")) >= .9999
        for r in attacks), "Loss of active stroke amplitude or speed")
    lanes = [r for r in rows("lanes") if r["bank"] == "AF"]
    require(Counter(r["kind"] for r in lanes) == {"forward": 16, "reverse": 31, "cut": 6}, "Stroke coverage")
    for r in lanes:
        if r["kind"] == "cut":
            require(float(r["drop"]) > 1.7 and float(r["across"]) < .003, r["slot"])
        else:
            require(float(r["feed"]) > .24 and float(r["minimumCos"]) > .97 and
                    float(r["lateral"]) < .01 and float(r["withdrawal"]) > 0, r["slot"])
    pivots = set()
    for r in rows("contact"):
        if r["bank"] == "AF":
            check_grasp(r)
            if r["motion"] == "pivot":
                pivots.add((r["stem"], r["slot"], r["tool"]))
    grips = rows("grips")
    require(len(pivots) == len(grips) == 955 and pivots == {(r["stem"], r["edge"], r["hand"]) for r in grips},
            "Missing grip transition")
    for r in grips:
        require(min(float(r[k]) for k in ("leadMM", "duringMM", "afterMM")) > 1 and
                abs(float(r["degrees"])-180) < .1, r["edge"])
    controls = {r["bank"]: r for r in rows("balance-control")}
    for field in ("minTilt", "maxTilt", "rmsTilt", "pathDeg"):
        low, mid, high = [float(controls[b][field]) for b in ("AD", "AF", "AE")]
        require(low < mid < high, field)
    for field in ("kneeL", "kneeR", "elbowL", "elbowR"):
        require(float(controls["AF"][field]) > .95 * float(controls["AE"][field]), field)
    rolls = rows("queued-roll")
    require(len(rolls) == 824 and len({r["tool"] for r in rolls}) == 2, "Dual blade samples")
    for tool in {r["tool"] for r in rolls}:
        samples = [r for r in rolls if r["tool"] == tool]
        require(len(samples) == 412 and abs(float(samples[384]["unwrappedDeg"])-1080) < .01 and
                min(float(r["angularDPS"]) for r in samples) > 300, tool)
    require(len(rows("charge")) == 12 and len(rows("shields")) == 6, "Shield phases")
    for r in rows("charge"):
        if r["bank"] == "AF":
            require(float(r["workingCos"]) > .97 and float(r["nearFloorMM"]) < 12, r["stem"])
            if r["stem"] == "axe_1h":
                require(abs(float(r["gripZmm"])) < 45, "Axe trails the shield")
    playback = proof("playback")
    require({(39, 41), (40, 41)} <= set(map(tuple, playback["banks"])), "Missing paired view")
    require([r[-1] for r in playback["memory"]] == [1, 1, 0, 0], "Grip state")
    require(len(proof("reload")) == 8 and len(proof("cycles")) == 15, "Playback evidence")


def audit(live=False):
    archive = AF / "SingleAF-verified.zip"
    require(hash_file(archive) == ARCHIVE, "Unexpected AF archive")
    measurements = {(r["stem"], r["tool"]): r for r in rows("level") if r["bank"] == "AF"}
    baseline = {k: [] for k in measurements}
    for row in rows("horizontal"):
        if row["bank"] == "AD":
            baseline[row["stem"], row["tool"]].append(row)
    edges = queues = 0
    with ZipFile(archive) as package:
        def match(path, route=None):
            with package.open(path.relative_to(ROOT).as_posix()) as f:
                expected = digest(f)
            require(hash_file(path) == expected, path)
            if live and route:
                with urlopen("http://127.0.0.1:19831/" + route, timeout=60) as reply:
                    require(digest(reply) == expected, route)
        for name in ("compare.js", "versions.js"):
            match(ROOM / name, name)
        for name in ("pose-control", "amplitude", "level", "horizontal", "contact", "grips", "lanes", "balance-control",
                     "queued-roll", "charge", "shields"):
            match(AF / (name + ".csv"))
        for name in ("playback", "reload", "cycles"):
            match(AF / (name + ".json"))
        for stem in STEMS:
            for bank in ("AD", "AE", "AF"):
                path = DATA / "B" / (stem + "_sq" + bank + ".glb")
                match(path, "B/" + path.name)
            n, q = graph(stem, DATA / "B" / (stem + "_sqAF.glb"), measurements, baseline)
            edges += n
            queues += q
    require(not measurements and not baseline, "Unused stroke evidence")
    require((edges, queues, sum(n*n for n in STEMS.values())) == (2668, 2186, 7959), "Route counts")
    evidence()
    print("AF archive, 15 banks, 199 clips, 2668 edges, 7959 orders, 955 grip changes,")
    print("94 active strokes and playback records OK.")
    if live:
        print("19831 control and GLB bytes match.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Compare the served 19831 files")
    try:
        audit(parser.parse_args().live)
    except (OSError, KeyError, ValueError, BadZipFile, IndexError, struct.error) as exc:
        sys.exit("Single-hand audit failed: " + str(exc))
