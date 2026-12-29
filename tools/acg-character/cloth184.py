"""A dedicated serial WASM validation room for the pinned 183 material."""

from cloth183 import ROOT, room as base, digest, wasm97
import sys
import subprocess
import shutil

room = ROOT / "rain82cloth184"


from cloth168 import serial
from pathlib import Path

def stage():
    if (
        digest(base / "studio.js")
        != "b11cd37c46c3e44f6ab30abb1e8edb7571a38d4a20b32663325363c74e5117a7"
    ):
        raise ValueError("183 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    code = serial(code)
    subprocess.run(["node", "--check"], input=code.encode(), check=True)
    room.mkdir(exist_ok=True)
    for f in [
        *base.glob("*.glb"),
        *(
            base / f
            for f in (
                "mineHold.js",
                "mineJoin.js",
                "sleeve.js",
                "screen156.js",
                "quick.js",
                "poses.js",
            )
        ),
    ]:
        dest = room / f.name
        if not dest.exists():
            shutil.copyfile(f, dest)
        if digest(dest) != digest(f):
            raise ValueError(dest)
    probe = (
        (base / "survey.js")
        .read_text()
        .replace(
            "rows.length%6===0||t===c.duration?contacts(panels):null",
            "contacts(panels)",
        )
    )
    if "const hits=contacts(panels);" not in probe:
        raise ValueError("Sparse contact check")
    (room / "survey.js").write_text(probe)
    walls=Path(__file__).with_name("measure173.js").read_text()
    probe=probe.replace(" const contacts=(()=>{",walls+"\n const contacts=(()=>{",1).replace("  return hits;", "  measureWalls(q,pts);return hits;",1).replace("rows.push({t,fitMs,hits,", "rows.push({t,fitMs,hits,walls:panels.map(q=>wallStats.get(q)),",1)
    assert "measureWalls(q,pts);return" in probe and "walls:panels" in probe
    (room / "coverage.js").write_text(probe)
    for f in ("verify.cjs", "screen.cjs", "survey.cjs", "poses.cjs"):
        (room / f).write_text((base / f).read_text().replace("18984/", "18985/"))
    (room/"coverage.cjs").write_text((room/"survey.cjs").read_text().replace("'survey.js'","'coverage.js'"))
    (room / "stage.json").write_text('{"port":18985}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
