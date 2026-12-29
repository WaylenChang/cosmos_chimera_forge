"""Use only the shared fabric integrator for draped silk and lower panels."""
from cloth196 import ROOT, room as base, digest, wasm97, here
import base64,shutil,subprocess,sys

room = ROOT / 'rain82cloth197'


def stage():
    if digest(base/'studio.js') != '26d4e1849eef9c21fff751f5e6061558eb70c239b5d3039c6a962ffa9d63fff0':
        raise ValueError('196 player drift')
    room.mkdir(exist_ok=True)
    code=(base/'studio.js').read_text(encoding='utf8')

    for f in ['weave.c','weave.wasm']:
        shutil.copyfile(base/f,room/f)
    if base64.b64encode((room/'weave.wasm').read_bytes()).decode() not in code:
        raise ValueError('Kernel drift')
    def change(old,new):
        nonlocal code
        if code.count(old)!=1:
            raise ValueError(old)
        code=code.replace(old,new)

    change((here/'armContact196.js').read_text(),(here/'ordered197.js').read_text())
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
        (room / f).write_text((base / f).read_text().replace("18997/", "18998/"))
    (room / "stage.json").write_text('{"port":18998}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
