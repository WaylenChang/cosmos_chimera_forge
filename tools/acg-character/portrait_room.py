"""Build a standalone appearance study from the fitted 19861 room."""
import argparse
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
from unittest.mock import patch

import body_ground as control
from body_ground import b, m, require
from free_motion1229 import replace_once
import support_room

HERE = Path(__file__).resolve().parent
SOURCE = control.DEST
DEST = SOURCE.with_name("portrait-1229")
PORT = 19862
PIN = "3a7d751a3bfcf151a3b592a856afcc9eeca01b7a2f772faecd3b4657e24f248f"


def linear(byte):
    c = byte / 255
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4


def unpack(raw):
    magic, version, size, n, kind = struct.unpack_from("<4sIII4s", raw)
    require((magic, version, size, kind) == (b"glTF", 2, len(raw), b"JSON"), "GLB")
    return json.loads(raw[20:20+n]), raw[20+n:]


def tint(role, target, palette):
    doc, binary = unpack((SOURCE / (role + ".glb")).read_bytes())
    require(doc["scenes"][0]["extras"]["rainProfile"] == role, role)
    used = {p.get("material") for mesh in doc["meshes"] for p in mesh["primitives"]}
    for idx, (name, color) in palette.items():
        mat = doc["materials"][int(idx)]
        require(int(idx) in used and mat["name"] == name, (role, idx, name))
        require(re.fullmatch("#[a-f0-9]{6}", color), color)
        pbr = mat["pbrMetallicRoughness"]
        require("baseColorTexture" not in pbr and "emissiveTexture" not in mat, name)
        old = pbr["baseColorFactor"]
        rgb = [linear(c) for c in bytes.fromhex(color[1:])]
        if "emissiveFactor" in mat:
            mat["emissiveFactor"] = [
                e * c / v if v else e for e, c, v in zip(mat["emissiveFactor"], rgb, old)
            ]
            require(max(mat["emissiveFactor"]) <= 1, name)
        pbr["baseColorFactor"] = rgb + [old[3]]
    header = json.dumps(doc, separators=(",", ":")).encode()
    header += b" " * (-len(header) % 4)
    target.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, 20+len(header)+len(binary),
                                   len(header), b"JSON") + header + binary)
    require(unpack(target.read_bytes()) == (doc, binary), role + " readback")


def player():
    source = (SOURCE / "studio.js").read_text(encoding="utf8")
    shader = (HERE / "portrait.glsl").read_text(encoding="utf8")
    edits = [
        ("體態 1229 · 接地'", "體態 1229 · 接地 · 人物精修 01'"),
        ("渲染 · 手繪＋柔光", "渲染 · 人物精修"),
        ("const variantKey=recut?mode+'-seam1229':mode;",
         "const role=asset.model.userData.rainProfile;\n"
         "    const variantKey=role+'-'+mode+(recut?'-seam1229':'');"),
        ("+'#define '+mode+'\\n'+varying+strokes",
         "+'#define ROLE_'+role+'\\n#define '+mode+'\\n'+varying+strokes"),
        ("outgoingLight = pow(max(paint,vec3(0.)),vec3(2.2))+totalEmissiveRadiance;", shader),
    ]
    for old, new in edits:
        source = replace_once(source, old, new)
    return source.encode()


def build(info):
    # Copy the unmodified control first, including any hard-linked resources.
    DEST.mkdir(exist_ok=False)
    for name in ["studio.js", "motion.json", *[r + ".glb" for r in m.ROLES]]:
        path = DEST / name
        shutil.copyfile(SOURCE / name, path)
        require(b.hash_file(path) == b.hash_file(SOURCE / name), name)
    inputs = [Path(__file__), HERE / "portrait.glsl"]
    for role in m.ROLES:
        palette = HERE / ("portrait_" + role + ".json")
        inputs.append(palette)
        target = DEST / (role + ".glb")
        colors = json.loads(palette.read_bytes())
        tint(role, target, colors)
        info["roles"][role].update(sha256=b.hash_file(target), colors=len(colors))
        print(role, len(colors), flush=True)
    (DEST / "studio.js").write_bytes(player())
    subprocess.run(["node", "--check", str(DEST / "studio.js")], check=True)
    info["player"] = b.hash_file(DEST / "studio.js")
    info["appearanceSource"] = PIN
    info["inputs"].update({p.name: b.hash_file(p) for p in inputs})
    (DEST / "stage.json").write_text(json.dumps(dict(port=PORT)))
    (DEST / "verify.cjs").write_bytes(
        (SOURCE / "verify.cjs").read_bytes().replace(b":19861/", b":19862/"))
    (DEST / "motion.json").write_text(json.dumps(info))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for mode in ("build", "serve", "live"):
        parser.add_argument("--" + mode, action="store_true")
    args = parser.parse_args()
    require(b.hash_file(SOURCE / "motion.json") == PIN, "Source changed")
    with patch.multiple(support_room, DEST=SOURCE, URL='http://127.0.0.1:19861/'):
        support_room.check(False)
    if args.build:
        build(json.loads((SOURCE / "motion.json").read_bytes()))
    require(json.loads((DEST / "motion.json").read_bytes())["appearanceSource"] == PIN,
            "Wrong stage")
    with patch.multiple(support_room, DEST=DEST, PORT=PORT, URL=f"http://127.0.0.1:{PORT}/"):
        support_room.check(args.live)
    if args.serve:
        with b.duo.base.room(DEST) as server:
            res = b.duo.base.RESOURCES
            for file in [*res.glob("*.bin"), res / "original.json", DEST / "motion.json"]:
                server.room_overrides["/" + file.name] = file
            server.serve_forever()
