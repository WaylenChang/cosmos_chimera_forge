"""Replay matched material tests in an isolated sibling of the 160c room."""

from pathlib import Path
import shutil
import subprocess
import sys
from cloth160c import room as base, digest, ROOT, wasm97
from poses157 import prepare

room = ROOT / "rain82cloth161"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "7ca6c5940901974f22d1e567f33c3c0dc26b3b761c68f3bed56b40750370bb4a"
    ):
        raise ValueError("160c drift")
    player = (base / "studio.js").read_text(encoding="utf8")

    def replace(a, b):
        nonlocal player
        if player.count(a) != 1:
            raise ValueError(a)
        player = player.replace(a, b)

    def splice(start, end, new):
        nonlocal player
        a = player.index(start)
        b = player.index(end, a + 1)
        player = player[:a] + new + player[b:]

    splice(
        " const grad=faces.map",
        " const error=[0,0]",
        (here / "modes161.js").read_text(encoding="utf8"),
    )
    splice(
        "   for(let pass=0;pass<32;pass++){",
        "\n  }\n };\n}",
        "   for(let pass=0;pass<24&&lengthStep(c);pass++){}",
    )
    replace(
        " return ()=>{\n  for(let k=0;k<7;k++){",
        (here / "tension161.js").read_text()
        + "\n return (balance=false)=>{\n  if(balance){tension161();soften160();contact();return}\n  for(let k=0;k<7;k++){",
    )
    replace(
        "surface154();wrap160();weave();paths();",
        "surface154();wrap160();weave();paths();for(let k=0;k<8;k++){weave(true);if(k%2)paths()}",
    )
    replace(
        "const roll=Math.atan2(across.y,normal.y)*smooth26(.2,.8,Math.hypot(fore.x,fore.z))*smooth26(36,56,c);",
        "const roll=Math.max(-1.3,Math.min(1.3,Math.atan2(across.y,normal.y)))*smooth26(.2,.8,Math.hypot(fore.x,fore.z))*smooth26(36,56,c);",
    )
    replace(
        "for(let attempt=0;attempt<(c>42?3:1);attempt++){",
        "for(let attempt=0;attempt<1;attempt++){",
    )
    replace(
        "for(let r=1;r<H;r++)for(let c=0;c<W;c++){",
        "for(let r=0;r<H;r++)for(let c=0;c<W;c++){",
    )
    replace(
        "const row=r<H-1,across=c>0&&c<W-1;", "const row=r>0&&r<H-1,across=c>0&&c<W-1;"
    )
    splice(
        " function wrap160(){",
        " function advance(dt){",
        (here / "loop161.js").read_text(),
    )
    replace("wrap160();weave();paths();", "wrap161();weave();paths();")
    # A hidden tab may suspend workers for longer than the interactive deadline.
    for timer, limit in (("t", 250), ("t", 500), ("start", 500)):
        before = f"performance.now()-{timer}>{limit}"
        replace(
            before,
            f"performance.now()-{timer}>(window.materialSurvey161?10000:{limit})",
        )
    subprocess.run(["node", "--check"], input=player.encode(), check=True)
    room.mkdir(exist_ok=True)
    for f in base.glob("*.glb"):
        target = room / f.name
        if not target.exists():
            shutil.copyfile(f, target)
        if digest(target) != digest(f):
            raise ValueError(f)
    for f in (
        "mineHold.js",
        "mineJoin.js",
        "sleeve.js",
        "quick.js",
        "screen156.js",
        "survey.js",
    ):
        shutil.copyfile(base / f, room / f)
    for f in ("verify.cjs", "screen.cjs", "survey.cjs"):
        text = (base / f).read_text().replace("18961/", "18962/")
        if f == "survey.cjs":
            text = text.replace(
                "await send('Network.enable');",
                """await send("Page.addScriptToEvaluateOnNewDocument",{source:"window.materialSurvey161=true"});
 await send('Network.enable');""",
            )
        (room / f).write_text(text)
    (room / "studio.js").write_bytes(player.encode())
    (room / "stage.json").write_text('{"port":18962}')
    prepare(room)
    poses = (room / "poses.js").read_text()
    survey = (room / "survey.js").read_text().replace("c<=56;c+=2", "c<=56;c++")
    (room / "survey.js").write_text(survey)
    poses = poses.replace("c<=56;c+=2", "c<=56;c++")
    metrics = survey[
        survey.index(" const stations=") : survey.index(
            " const a=new V(),b=new V(),inside"
        )
    ]
    poses = poses.replace(
        " const clips=[...asset.actualClips];",
        metrics + "\n const clips=[...asset.actualClips];",
    )
    poses = poses.replace(
        "results.push({motion,stats,hits,",
        "results.push({motion,stats,hits,strain:panels.map(strain),",
    )
    (room / "poses.js").write_text(poses)
    subprocess.run(["node", "--check", room / "poses.js"], check=True)
    print(room, digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
