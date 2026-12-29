"""Project signed lining area on the pinned 172 room."""

from cloth172 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth173"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "4a77fa958fd21526e3050d359df142a4a0ec6590948c7cca789baf34465bf29f"
    ):
        raise ValueError("172 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    js = (here / "wall173.js").read_text()
    change(" function normals172(){", js + "\n function normals172(){")
    change("  normals172();", "  normals172();\n  for(let f=0;f<2;f++)wall173(f,draw154[f],dirs172[f],thickness172[f],inward171[f]);")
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
                "survey.js",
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
    for f in ("verify.cjs", "screen.cjs", "survey.cjs", "poses.cjs"):
        (room / f).write_text((base / f).read_text().replace("18973/", "18974/"))
    (room / "stage.json").write_text('{"port":18974}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
