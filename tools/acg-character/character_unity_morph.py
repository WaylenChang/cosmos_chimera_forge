"""Export optional Unity blend-shape curves from a matching Generic FBX package."""
import argparse
import json
import math
from pathlib import Path

from character_profile import parse
from character_timeline import _rows, mapped_glb
from character_unity import sha
from character_unity_freshness import check_readback, inventory, require


def resolve_shapes(node, mesh, meshes, vertex_counts, count):
    """Use the verified FBX order. Repeated Blender shape names receive numeric suffixes."""
    names = mesh["extras"]["targetNames"]
    matches = {}
    for renderer, actual in meshes.items():
        if len(actual) != len(names) or not names or len(set(actual)) != len(actual):
            continue
        seen = set()
        for original, key in zip(names, actual):
            prefix, dot, number = key.rpartition(".")
            if key != original and not (original in seen and dot and number.isdigit() and prefix == original):
                break
            seen.add(original)
        else:
            matches[renderer] = actual
    if len(matches) > 1:
        exact = {k: v for k, v in matches.items() if k in (node["name"], mesh.get("name"))}
        suffixed = {k: v for k, v in matches.items() if k.rpartition(".")[2].isdigit()
                    and k.rpartition(".")[0] in (node["name"], mesh.get("name"))}
        matches = exact or suffixed or {k: v for k, v in matches.items() if vertex_counts[k] == count}
    require(len(matches) == 1, f"missing or ambiguous FBX shape sequence: {node['name']} ({count})")
    return next(iter(matches.items()))


def tracks(doc, binary, animation, start, end, meshes, vertex_counts):
    require(math.isfinite(start) and math.isfinite(end) and 0 <= start < end, "invalid take range")
    result, seen = [], set()
    for channel in animation["channels"]:
        target = channel["target"]
        if target["path"] != "weights":
            continue
        node = doc["nodes"][target["node"]]
        mesh = doc["meshes"][node["mesh"]]
        count = sum(doc["accessors"][p["attributes"]["POSITION"]]["count"] for p in mesh["primitives"])
        renderer, names = resolve_shapes(node, mesh, meshes, vertex_counts, count)
        require(renderer not in seen
                and all(len(p["targets"]) == len(names) for p in mesh["primitives"]),
                "ambiguous shape names, node or width")
        seen.add(renderer)
        defaults = node.get("weights", mesh.get("weights", [0.0]*len(names)))
        require(len(defaults) == len(names), "invalid default weight count")
        sample = animation["samplers"][channel["sampler"]]
        times = [x for x, in _rows(doc, binary, sample["input"], "SCALAR")]
        values = [x for x, in _rows(doc, binary, sample["output"], "SCALAR")]
        require(len(values) == len(times)*len(names)
                and all(math.isfinite(x) for x in times + values)
                and times[0] >= 0 and all(a < b for a, b in zip(times, times[1:])),
                "invalid morph sampler")
        mode = sample.get("interpolation", "LINEAR")
        for i, name in enumerate(names):
            weights = values[i::len(names)]
            if not any(weights) and defaults[i] == 0:
                continue
            if min(weights) == max(weights):
                require(mode in ("LINEAR", "STEP"), "unsupported constant sampler")
                t, w = [0., end-start], [weights[0]]*2
            else:
                require(mode == "LINEAR" and times[0] >= start-1e-5 and times[-1] <= end+1e-5,
                        f"unsupported interpolation or range: {animation['name']}/{name}")
                t, w = [x-start for x in times], weights
                if t[0] > 1e-5:
                    t.insert(0, 0.)
                    w.insert(0, w[0])
                if t[-1] < end-start-1e-5:
                    t.append(end-start)
                    w.append(w[-1])
                t[0], t[-1] = 0., end-start
                require(all(a < b for a, b in zip(t, t[1:])), "time collapse at take boundary")
            result.append(dict(node=renderer, shape=name, times=t, weights=[v*100 for v in w]))
    return result


def export(source, package, clips):
    receipt = parse((package/"receipt.json").read_bytes())
    facts = {}
    model, requested = inventory(package, receipt["id"], receipt, facts)
    require(facts["rig"] == "Generic", "only Generic takes are supported")
    readback = package/"blender-readback.json"
    require(sha(readback) == receipt["readback_sha256"], "readback digest mismatch")
    check_readback(package, model, source.name, requested, facts)
    details = parse(readback.read_bytes())
    meta = details["clips"]
    meshes = details["readback"].get("morph_names")
    vertex_counts = details["readback"].get("morph_vertices")
    if meshes is None:
        mapping = parse((package/"shape-names.json").read_bytes())
        require(mapping["model_sha256"] == sha(model), "wrong shape name inventory")
        meshes = mapping["meshes"]
        vertex_counts = mapping["vertices"]
    assets = {x["name"]: x for x in receipt["assets"]}
    selected = set(clips) if clips else requested
    require(selected <= requested, "clip not in package")
    outputs = {}
    with mapped_glb(source) as (doc, digest, binary):
        require(digest == receipt["source_sha256"], "FBX and GLB differ")
        for animation in doc["animations"]:
            name = animation["name"]
            if name not in selected:
                continue
            row = meta[name]
            data = tracks(doc, binary, animation, *(x/row["fps"] for x in row["frames"]), meshes, vertex_counts)
            if not data:
                continue
            entry = assets[name]
            payload = dict(version=1, model=model.name, model_sha256=assets[None]["sha256"],
                           take=entry["file"], take_sha256=entry["sha256"], clip=name, tracks=data)
            path = model.with_name(model.stem+"_"+name+".morph.json")
            require(path not in outputs and not path.exists(), f"output exists: {path}")
            outputs[path] = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        require(selected <= {a["name"] for a in doc["animations"]}, "missing source animation")
    for path, data in outputs.items():
        with path.open("x", encoding="utf8") as f:
            f.write(data)
    return len(outputs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--clip", action="append")
    args = parser.parse_args()
    print(export(args.source, args.package, args.clip), "morph files")
