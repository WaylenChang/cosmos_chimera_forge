"""Resolve the free seam jointly before projecting each panel."""
from cloth188 import ROOT, room as base, digest, wasm97, here
import base64,shutil,subprocess,sys

room = ROOT / 'rain82cloth189'


def stage():
    if digest(base/'studio.js') != '4c0814462eb80ae13d99124c447abe9c660c648ebc8addff4657785355b07a4b':
        raise ValueError('188 player drift')
    room.mkdir(exist_ok=True)
    code=(base/'studio.js').read_text(encoding='utf8')
    original=base64.b64encode((base/'weave.wasm').read_bytes()).decode()
    if code.count(original)!=1 or digest(base/'weave.c')!='ac1cad9942a3b9b2f9181b5f88ea66bd08b307d9fa0d351ae6b6da711af82fe4':
        raise ValueError('188 kernel drift')
    c=(base/'weave.c').read_text()
    c=c.replace('it<10;it++){\n  normals182()', 'it<16;it++){\n  normals182()').replace('.08*row182[r]', '.14*row182[r]')
    c=c.replace('void coupled182(void){',(here/'hem189.c').read_text()+'\nvoid coupled182(void){hem189();')
    binary=room/'weave.wasm'
    source = room / "weave.c"
    source.write_text(c)
    subprocess.run([
        wasm97.BASE / "zig97/ziglang/zig.exe", "cc", "-target", "wasm32-freestanding",
        "-nostdlib", "-O3", "-ffp-contract=off", "-fno-builtin",
        "-Wl,--no-entry,--export=buffer,--export=balance,--export=area176,--export=pattern177,--export=modes177,--export=spread177,--export=redistribute179,--export=coupled182",
        "-o", binary, source
    ], check=True)
    code=code.replace(original,base64.b64encode(binary.read_bytes()).decode())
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
        (room / f).write_text((base / f).read_text().replace("18989/", "18990/"))
    (room / "stage.json").write_text('{"port":18990}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
