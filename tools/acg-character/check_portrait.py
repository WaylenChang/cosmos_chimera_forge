"""Check the exact scope of the portrait pass independently of the builder."""
import json
import sys
from pathlib import Path

from portrait_room import SOURCE, DEST, HERE, m, unpack, require, linear, player


def check_asset(role):
    original, before = unpack((SOURCE / (role + ".glb")).read_bytes())
    candidate, after = unpack((DEST / (role + ".glb")).read_bytes())
    require(before == after, "Changed binary: " + role)
    old = original.pop("materials")
    new = candidate.pop("materials")
    require(original == candidate and len(original["animations"]) == 158, role)
    palette = json.loads((HERE / ("portrait_" + role + ".json")).read_bytes())
    changed = {str(i) for i, (a, b) in enumerate(zip(old, new, strict=True)) if a != b}
    require(changed == palette.keys(), (role, changed))
    for index, (name, hex_color) in palette.items():
        a, b = old[int(index)], new[int(index)]
        x, y = [v["pbrMetallicRoughness"].pop("baseColorFactor") for v in (a, b)]
        require(y == [linear(c) for c in bytes.fromhex(hex_color[1:])] + [x[3]], name)
        if "emissiveFactor" in a:
            for lo, hi, e, f in zip(x, y, a.pop("emissiveFactor"), b.pop("emissiveFactor")):
                require(abs(lo * f - hi * e) < 1e-7, name)
        require(a == b and a["name"] == name, name)
    print(role, len(changed), "materials, unchanged animation and binary buffers")


def check_capture(role, before, after):
    def read(root, label):
        return json.loads((root / (role + "-" + label + ".json")).read_bytes())

    a, b = [read(folder, "mount") for folder in (before, after)]
    # character-viewer.js falls back to original for absent slots on a fresh origin.
    for folder, result in ((before, a), (after, b)):
        raw = result["mount"]["outfit"]
        mounted = read(folder, "original-chr_idle")["outfit"]
        require(raw.keys() <= mounted.keys(), role)
        effective = {slot: raw.get(slot, "original") for slot in mounted}
        require(effective == mounted, (role, raw, mounted))
        result["mount"]["outfit"] = effective
    require(a["mount"] == b["mount"] and a["meta"]["catalog"] == b["meta"]["catalog"], role)
    for style in ("off", "original", "alternate"):
        for action in ("chr_idle", "chr_run"):
            label = style + "-" + action
            a, b = [read(folder, label) for folder in (before, after)]
            require(a == b, (role, label, [k for k in a if a[k] != b.get(k)]))
            if style != "off" and action == "chr_idle":
                require(b["samePack"] and b["mounted"], "Pack: " + role)
    print(role, "mounts, visible meshes and sampled poses match")


if __name__ == "__main__":
    require((DEST / "studio.js").read_bytes() == player(), "Rebuild player")
    for key in m.ROLES:
        check_asset(key)
        if len(sys.argv) > 1:
            before, after = map(Path, sys.argv[1:])
            check_capture(key, before, after)
