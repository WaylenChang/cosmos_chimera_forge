"""Rebuild 416 independently, then mount verified Drive gear in the original viewer."""

from pathlib import Path
import base64
import hashlib
import json
import sys
import zipfile
from urllib.request import urlopen
import stage417 as previous
from stage417 import HERE, catalog, release, base

ROOM = base.ROOM.with_name("motion418")
PORT = 19230
URL = f"http://127.0.0.1:{PORT}"
DRIVE = Path(
    "G:/我的雲端硬碟/project/cosmos_chimera_forge backup/procedural_gear_tryon_archived_20261222"
)
ARCHIVES = {
    "qa_verified_v2/procedural_tryon_qa_fixed_all.zip": "76e55dab7e2b8422e73766131807cd73633f74ab689bf775f7371849b7e750d7",
    "action_tools_supplement/action_tools_supplement_20_all.zip": "bb0640273901c191f0409c4aec8e02d62175b4db2b61e1e8672605241c260af1",
}
KINDS = "Sword Shield Greatsword Axe Dagger Wand Spear MagicStaff Scythe WarBanner Boomerang Pickaxe FishingRod ForgeHammer ForgeTongs ForageSickle Ladle CookingPot GreataxeHammer Longbow HeavyCrossbow HarpoonGun Blowgun Sickle Sling".split()


def snapshot():
    for name, pin in ARCHIVES.items():
        out = ROOM / Path(name).name
        data = (DRIVE / name).read_bytes()
        release.require(hashlib.sha256(data).hexdigest() == pin, name)
        if not out.exists():
            out.write_bytes(data)
        release.require(release.digest(out) == pin, name)


def assets():
    gear = {}
    for name, pin in ARCHIVES.items():
        path = ROOM / Path(name).name
        release.require(release.digest(path) == pin, name)
        with zipfile.ZipFile(path) as z:
            for member in z.namelist():
                if not member.endswith(".glb"):
                    continue
                key = (
                    Path(member)
                    .stem.lower()
                    .removeprefix("tryon_")
                    .removeprefix("tool_")
                    .removesuffix("_t3")
                )
                release.require(key not in gear, member)
                gear[key] = z.read(member)
    return gear


def generate():
    manifest = json.loads((ROOM / "control.json").read_bytes())
    release.require(
        release.digest(base.ROOM / "studio.js")
        == manifest["inputs"]["studio.js"]
        == previous.PIN,
        "416 drift",
    )
    # Keep the previous transport and pose entry points pinned. Replace the entire gear module.
    _, writes = previous.generate()
    src = writes["studio.js"].decode()
    release.require(
        hashlib.sha256(writes["studio.js"]).hexdigest()
        == "f4586fd30f855febffa5ffcfbcaf7d0aebaed200e0aae4746cd2664037328f24",
        "Motion integration drift",
    )
    a = src.index(" const rollClips417=")
    b = src.index(" clipTime=(view,elapsed)=>", a)
    ext = (HERE / "gear418.js").read_text(encoding="utf8")
    gear = assets()
    ext = ext.replace(
        "// SUPPORT418", (HERE / "support418.js").read_text(encoding="utf8")
    )
    media = {key: base64.b64encode(gear[key.lower()]).decode() for key in KINDS}
    for key in "DivingMask DivingRebreather MountSaddle WeaponScabbard ClimbingRopeCoil OverloadBracer GliderWing".split():
        item = key.lower() if key == "GliderWing" else "action_" + key.lower()
        media[key] = base64.b64encode(gear[item]).decode()
    events = {k[4:]: v[2][0]["frame"] for k, v in catalog().items() if v[2]}
    for key, value in [
        ("MEDIA417", json.dumps(media)),
        ("HANDS417", (ROOM / "hands418.json").read_text()),
        ("EVENTS417", json.dumps(events)),
    ]:
        release.require(ext.count(key) == 1, key)
        ext = ext.replace(key, value)
    src = (src[:a] + ext + "\n" + src[b:]).replace(
        "417B · 動作與裝備", "418 · 武器與握姿"
    )
    # Direct selection used to skip shoulder initialization for the legacy pick
    # stroke, disabling the body worker. Use the same fold as a warm switch.
    old = "if(view.clip?.name!=='chr_mine_pick')easeShoulders(view,mat);"
    release.require(src.count(old) == 1, "416 shoulder initialization drift")
    src = src.replace(old, "easeShoulders(view,mat);")
    writes["studio.js"] = src.encode()
    writes["verify.cjs"] = writes["verify.cjs"].replace(b":19229/", b":19230/")
    for name, data in writes.items():
        manifest["inputs"][name] = hashlib.sha256(data).hexdigest()
    return manifest, writes


def stage():
    m, writes = generate()
    pin = ROOM / "418.json"
    old = json.loads((pin if pin.exists() else ROOM / "control.json").read_bytes())
    release.amemori_room.verify(ROOM, False, old, URL, release.ENTRY)
    for name, data in writes.items():
        tmp = ROOM / (name + ".pending")
        tmp.write_bytes(data)
        tmp.replace(ROOM / name)
    (ROOM / "stage.json").write_text(json.dumps(dict(port=PORT)))
    pin.write_text(json.dumps(m, indent=2))
    print(m["inputs"]["studio.js"])


def check(live=True):
    m, _ = generate()
    release.amemori_room.verify(ROOM, live, m, URL, release.ENTRY)
    if live:
        tools = json.loads(urlopen(URL + "/shared/tools.json", timeout=8).read())[
            "tools"
        ]
        all_items = assets()
        for tool in tools:
            file = tool["glb"]
            data = urlopen(URL + "/shared/" + file, timeout=8).read()
            release.require(
                data == all_items[Path(file).stem.lower().removeprefix("tryon_")], file
            )
        print(len(tools), "shared tools verified")
    print("418", URL, m["inputs"]["studio.js"], flush=True)
    return m


def serve():
    manifest = check(False)
    with release.amemori_room.room(ROOM) as server:

        class Study(server.RequestHandlerClass):
            def do_GET(self):
                if self.path == "/":
                    self.send_response(302)
                    self.send_header("Location", release.ENTRY)
                    self.end_headers()
                    return
                path = self.path.split("?", 1)[0]
                if path in pages:
                    source = pages[path]
                    if not source.is_file():
                        self.send_error(404)
                        return
                    body = source.read_bytes()
                    self.send_response(200)
                    self.send_header(
                        "Content-Type",
                        {
                            ".jpg": "image/jpeg",
                            ".html": "text/html; charset=utf-8",
                            ".csv": "text/csv; charset=utf-8",
                        }[source.suffix],
                    )
                    self.send_header("Content-Length", str(len(body)))
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers()
                    self.wfile.write(body)
                    return
                super().do_GET()

            def end_headers(self):
                self.send_header("Cross-Origin-Opener-Policy", "same-origin")
                self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
                super().end_headers()

        server.RequestHandlerClass = Study
        for name in manifest["inputs"]:
            if name.endswith((".bin", ".json")):
                server.room_overrides["/" + name] = ROOM / name
        pages = {}
        for filename in ("index418.html", "index418.csv", "directions.csv"):
            pages["/" + filename] = ROOM / filename
        # Publish only the selected evidence sheets on loopback, never source archives.
        import csv
        import re

        path = ROOM / "index418.csv"
        if path.exists():
            with path.open(encoding="utf-8-sig") as f:
                for name in {row[-2] for row in list(csv.reader(f))[1:]}:
                    release.require(
                        re.fullmatch(r"match[0-9]+", name), "Invalid capture"
                    )
                    for file in (ROOM / name).glob("*.jpg"):
                        if re.fullmatch(r"(sheet|grip)[0-9]+[.]jpg", file.name):
                            pages["/" + name + "/" + file.name] = file
        server.serve_forever()


if __name__ == "__main__":
    if "--rebuild" in sys.argv:
        previous.ROOM = ROOM
        previous.rebuild()
    elif "--snapshot" in sys.argv:
        snapshot()
    elif "--stage" in sys.argv:
        stage()
    elif "--serve" in sys.argv:
        serve()
    else:
        check()
