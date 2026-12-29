"""Verify Amemori 76 or stage an isolated copy from the verified 73 and 75 inputs."""

import argparse
import json
import re
import socket
from hashlib import sha256
from pathlib import Path

from fit_release import BASE, DEST, ROLES, SOURCE, room, verify
from verify_rain73 import PINS, digest, require

study = BASE / "strap76"
rain = BASE / "rain73"
strap = BASE / "strap75"
model = "amemori_sumiha.glb"
pins = json.loads(PINS.read_bytes())["73"]
evidence = json.loads(Path(__file__).with_name("strap76.json").read_bytes())
scripts = ("verify.cjs", "continuous.cjs", "motion.js", "audit.js")


def check_sources():
    require(DEST.is_dir(), "Missing 63c Release")
    verify()
    for name in (model, "studio.js"):
        require(digest(rain / name) == pins[name], "Wrong rain73 input: " + name)
    require(
        digest(strap / "studio.js") == evidence["strap75/studio.js"],
        "Wrong 75 harness donor",
    )


def generate():
    source = (rain / "studio.js").read_text(encoding="utf8")
    old = (DEST / "studio.js").read_text(encoding="utf8")
    donor = (strap / "studio.js").read_text(encoding="utf8")
    first = "function harness36("
    last = " band63?.();"

    def segment(s):
        require(s.count(first) == s.count(last) == 1, "Harness boundaries")
        return s[s.index(first) : s.index(last)]

    require(segment(old) == segment(source), "73 edits overlap the harness")
    # On the 73 crossover the inside face starts beyond the short ray's
    # reach. Probe again along the same line, keeping the foremost hit.
    harness = segment(donor)

    def change(old, new):
        nonlocal harness
        require(harness.count(old) == 1, old)
        harness = harness.replace(old, new)

    change(
        "function distance(v,n){",
        """function distance(v,n){
   const first=probe76(v,n);
   if(first!==null||!rain||v.z<.045||v.y<1.205)return first;
   const second=probe76(v.clone().addScaledVector(n,-.041),n);
   return second===null?null:second-.041;
  }
  function probe76(v,n){""",
    )
    change("x===null?-.05:", "x===null?(rain?-.079:-.05):")
    change(
        "Math.max(-.018,Math.min(.018,z(dst)-z(p)))",
        "Math.max(-.052,Math.min(.018,z(dst)-z(p)))",
    )
    change(
        "const amount=belt?S(.056,.095,Math.abs(x)):1;",
        "const amount=belt?S(.036,.095,Math.abs(x)):1;",
    )

    # Follow the raised crossover around the neck before casting onto the
    # shoulder. Carry the wider pad and leather on matching stations.
    change(
        "     const w=rain?1:S(1.15,1.29,c.y);",
        """     if(rain){
      const sign=Math.sign(c.x);
      const crown=pad?S(3,12,j)*(1-S(16,23,j)):S(24,31,j)*(1-S(35,41,j));
      const facing=pad?0:S(13,17,j)*(1-S(18,22,j));
      const dx=sign*((sign<0?.014:.005)*crown-.004*facing);
      c.x+=dx;
      for(const a of ring)a.v.x+=dx;
     }
     const w=rain?1:S(1.15,1.29,c.y);""",
    )
    merged = source.replace(segment(source), harness)
    # Preserve the two localized product strings in the byte-checked player.
    for a, b in [
        (
            "\u672c\u6a5f Release \xb7 63c",
            "\u80cc\u5e36\u8a66\u7a7f 76 \xb7 \u96e8\u68ee\u670d\u88dd 73",
        ),
        ("Release 63c", "\u80cc\u5e36\u8a66\u7a7f 76"),
    ]:
        require(merged.count(a) == 1, a)
        merged = merged.replace(a, b)
    data = merged.encode()
    require(
        sha256(data).hexdigest() == evidence["strap76/studio.js"],
        "Rebuilt player differs from verified 76",
    )
    return data


def check_archive():
    check_sources()
    require((study / "studio.js").read_bytes() == generate(), "Archived player drift")
    for name in scripts:
        require(digest(study / name) == evidence["strap76/" + name], name)
    for name in ROLES:
        key = name + ".glb"
        expected = pins[model] if key == model else digest(DEST / key)
        require(digest(study / key) == expected, "Archived model drift: " + key)
    require(
        json.loads((study / "stage.json").read_bytes()) == {"port": 18676}, "Port drift"
    )


def validate_target(path, port):
    require(
        path.parent == BASE and re.fullmatch(r"strap76_[A-Za-z0-9_-]+", path.name),
        "Use a fresh strap76_ sibling",
    )
    require(
        1024 <= port <= 65535 and port not in (18673, 18675, 18676), "Choose a new port"
    )
    require(
        path.resolve().parent == BASE.resolve() and path.resolve().name == path.name,
        "Unexpected target",
    )


def fresh(path, port):
    validate_target(path, port)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", port))
    path.mkdir(exist_ok=False)
    for name in ROLES:
        key = name + ".glb"
        src = (rain if key == model else DEST) / key
        with (path / key).open("xb") as out:
            out.write(src.read_bytes())
        require(digest(path / key) == digest(src), key)
    (path / "studio.js").write_bytes(generate())
    (path / "stage.json").write_text(json.dumps(dict(port=port)), encoding="ascii")
    for key in scripts:
        data = (study / key).read_bytes()
        if key.endswith(".cjs"):
            require(data.count(b":18676/") == 1, key)
            data = data.replace(b":18676/", f":{port}/".encode())
        (path / key).write_bytes(data)


def verify_copy(name):
    path = BASE / name
    require(
        path.parent == BASE and re.fullmatch(r"strap76_[A-Za-z0-9_-]+", name),
        "Unexpected copy",
    )
    require(
        path.resolve().parent == BASE.resolve() and path.resolve().name == name,
        "Unexpected copy location",
    )
    port = json.loads((path / "stage.json").read_bytes())["port"]
    validate_target(path, port)
    for file in ["studio.js", *(r + ".glb" for r in ROLES)]:
        require(digest(path / file) == digest(study / file), file + " drift")
    for file in scripts:
        require(
            (path / file).read_bytes()
            == (study / file).read_bytes().replace(b":18676/", f":{port}/".encode()),
            file + " drift",
        )
    return path, port


def serve(path):
    with room(path) as server:
        for f in SOURCE.glob("*.bin"):
            server.room_overrides["/" + f.name] = f
        server.room_overrides["/original.json"] = SOURCE / "original.json"
        server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sources = parser.add_mutually_exclusive_group()
    sources.add_argument("--copy", metavar="strap76_NAME")
    sources.add_argument("--replay", metavar="strap76_NAME")
    parser.add_argument("--port", type=int)
    parser.add_argument("--serve", action="store_true")
    args = parser.parse_args()
    if (args.copy is None) != (args.port is None):
        parser.error("Pair --copy and --port")
    check_archive()
    path = study
    if args.copy is not None:
        path = BASE / args.copy
        fresh(path, args.port)
    if args.copy or args.replay:
        path, _ = verify_copy(args.copy or args.replay)
    print("Verified", path, flush=True)
    if args.serve:
        serve(path)
