"""Stage, verify or serve the separate noncombat fitting room. No release changes."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
from urllib.request import urlopen

import body1229
from check_collar_handoff import BASE, ROLES, require, verify
from fit_release import SOURCE as RESOURCES, room
from free_motion1229 import CLIPS, replace_once, with_scope
import roen1229
import yeh1229

SOURCE = BASE / "seat81c3pack"
TARGET = BASE / "seat81cDuo1229pack"
PORT = 19853
PLAYER = "1c06014260431f27df73389c204a45cc17ac93a23b1dac7f8538700042fec4b8"


def digest(data):
    return sha256(data).hexdigest()


def player(source):
    source = with_scope(source)
    source = body1229.revise(source)
    marker = "function tailor27(view,role,parts,streams){"
    lining = Path(__file__).with_name("lining1229.js").read_text(encoding="utf8")
    source = replace_once(source, marker, lining + "\n" + marker)
    marker = " openings31(meshes,role,cleanup);"
    source = replace_once(source, marker, marker + "\n lineShorts1229(view,role,find,cleanup,updates);")
    # Use the room's normal dressed coverage for the very same triangles
    # as the lining. Uncovered inspection always restores the full index.
    source = replace_once(source, "const key=partial?[inner,middle,outer,lower,shoes,hands,",
        "const lined=partial&&!!mesh.lining1229?.visible;\n  "
        "const key=partial?[lined,inner,middle,outer,lower,shoes,hands,")
    mark = "    if(shoes&&y<(roen?.338:yeh?.35:.389))continue;"
    source = replace_once(source, mark, mark + "\n    if(lined&&underShorts1229(role,y))continue;")
    source = roen1229.revise(source)
    source = yeh1229.revise(source)
    # Restore occluders at first draw. Keep the existing diagnostic toggle.
    source = replace_once(source, "let isolate=true;", "let isolate=false;")
    source = replace_once(source, "toggle.textContent='還原遮擋物';", "toggle.textContent='隱藏遮擋物';")
    require(source.count(SOURCE.name) == 2, "Unexpected revision labels")
    return source.replace(SOURCE.name, "洛恩與葉 · 1229")


def test_scope():
    tools = json.loads((BASE / "props/tools.json").read_bytes())["tools"]
    mapped = {name for tool in tools for name in tool["mapped_clips"]}
    require(not mapped.intersection(CLIPS) and len(set(CLIPS)) == len(CLIPS), "Tool or duplicate")
    catalog = json.loads((SOURCE / "review/roen.json").read_bytes())
    names = [s[1] for s in catalog]
    require(len(set(names)) == 158 and set(CLIPS) <= set(names), "Incompatible catalog")
    gate = with_scope("function harness36(").split("function harness36(")[0]
    check = """
const assert = require('node:assert/strict');
const prop = {value:'auto'};
const {tools, names, clips} = JSON.parse(require('node:fs').readFileSync(0,'utf8'));
for (const name of [...names, 'chr_unknown', null]) {
 const view={clip:{name}};
 for(const value of ['auto','off',...tools.map(t=>t.tool_id),'unknown']) {
  prop.value=value;
  assert.equal(freeMotion1229(view), clips.includes(name) && ['auto','off'].includes(value));
  assert.equal(freeMotion1229({...view,studioProp:{}}), false);
  assert.equal(freeMotion1229({...view,studioPropId:'held'}), false);
 }
}
prop.value='auto';
tools[0].mapped_clips.push('chr_idle');
assert.equal(freeMotion1229({clip:{name:'chr_idle'}}),false);
"""
    subprocess.run(["node", "-e", gate + check], check=True,
                   input=json.dumps(dict(tools=tools, names=names, clips=CLIPS)).encode())


def run(build=False, live=False):
    pins = verify(SOURCE, ROLES, False)
    require(pins["studio.js"] == PLAYER, "Unexpected 81c3pack player")
    test_scope()
    data = player((SOURCE / "studio.js").read_text(encoding="utf8")).encode()
    subprocess.run(["node", "--check"], input=data, check=True)
    runner = replace_once((SOURCE / "verify.cjs").read_text(encoding="utf8"),
                          "127.0.0.1:18837/", f"127.0.0.1:{PORT}/")
    outputs = {"studio.js": data, "stage.json": json.dumps(dict(port=PORT)).encode(),
               "verify.cjs": runner.encode(), "audit.js": (SOURCE / "audit.js").read_bytes()}
    if build and not TARGET.exists():
        TARGET.mkdir()
        for role in ROLES:
            shutil.copyfile(SOURCE / (role + ".glb"), TARGET / (role + ".glb"))
        for name, content in outputs.items():
            (TARGET / name).write_bytes(content)
        (TARGET / "generated.sha256").write_text(digest(data), encoding="ascii")
    if build and (TARGET / "studio.js").read_bytes() != data:
        old = (TARGET / "studio.js").read_bytes()
        require(digest(old) == (TARGET / "generated.sha256").read_text(encoding="ascii"),
                "Preserve an unrecognized revision")
        (TARGET / ("trial-" + digest(old) + ".js")).write_bytes(old)
        tmp = TARGET / "pending.js"
        tmp.write_bytes(data)
        tmp.replace(TARGET / "studio.js")
        (TARGET / "generated.sha256").write_text(digest(data), encoding="ascii")
    for name, content in outputs.items():
        require((TARGET / name).read_bytes() == content, "Candidate drift: " + name)
    pins["studio.js"] = digest(data)
    require((TARGET / "generated.sha256").read_text(encoding="ascii") == digest(data), "Stale receipt")
    shared = json.loads((RESOURCES / "review/served.json").read_bytes())
    for name, expected in shared.items():
        if name.endswith(".bin") or name == "original.json":
            pins[name] = expected
    if live:
        with urlopen(f"http://127.0.0.1:{PORT}/", timeout=15) as response:
            require(response.url.endswith("/character-skill-demo.html?character=chr_protagonist_yeh_chengxi"
                                          "&version=local:chr_protagonist_yeh_chengxi:astra_fit"), "Unexpected room")
    for name, expected in pins.items():
        folder = RESOURCES if name.endswith(".bin") or name == "original.json" else TARGET
        require(digest((folder / name.replace("-astra_fit", "")).read_bytes()) == expected, name)
        if live:
            with urlopen(f"http://127.0.0.1:{PORT}/{name}", timeout=30) as response:
                require(digest(response.read()) == expected, "Wrong live " + name)
    print("Verified", TARGET.name, PORT, pins["studio.js"], len(CLIPS), "tool-free actions", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    for name in ["build", "serve", "live"]:
        mode.add_argument("--" + name, action="store_true")
    args = cli.parse_args()
    run(args.build, args.live)
    if args.serve:
        with room(TARGET) as server:
            for path in [*RESOURCES.glob("*.bin"), RESOURCES / "original.json"]:
                server.room_overrides["/" + path.name] = path
            server.serve_forever()
