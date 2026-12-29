"""Use only the shared fabric integrator for draped silk and lower panels."""
from cloth197 import ROOT, room as base, digest, wasm97, here
import base64,shutil,subprocess,sys

room = ROOT / 'rain82cloth199'


def stage():
    if digest(base/'studio.js') != 'c690fdc04b47eb96c9280fef46f8fcceeb61d4cb0d226fc60dc12ff0d4985e71':
        raise ValueError('197 player drift')
    room.mkdir(exist_ok=True)
    code=(base/'studio.js').read_text(encoding='utf8')

    from cloth168 import serial
    kernel=(base/'weave.c').read_text()
    # Only carry the accepted tangent displacement across inner iterations.
    # A rejected yarn has zero displacement. Reset momentum on every new solve.
    for old,new in [
        (' V *p=data.p;\n for(int it=0;it<16;it++){\n  normals182()', ' V velocity[N]={0}; V *p=data.p;\n for(int it=0;it<24;it++){\n  normals182()'),
        ('scale(tangent182(delta[i],i),.7/norm182[i])','tangent182(add(scale(delta[i],.7/norm182[i]),scale(velocity[i],.9)),i)'),
        ('\n }\n}\n// Both faces','\n  for(int i=W;i<N-W;i++)velocity[i]=sub(p[i],old182[i]);\n }\n}\n// Both faces'),
    ]:
        if kernel.count(old)!=1:
            raise ValueError(old)
        kernel=kernel.replace(old,new)
    code=serial(embed_kernel(base,room,code,kernel))
    publish(base, room, code, 18998, 19000)


def embed_kernel(base,room,code,kernel,*,strip_debug=False):
    source=room/'weave.c'
    binary=room/'weave.wasm'
    source.write_text(kernel)
    subprocess.run([wasm97.BASE / "zig97/ziglang/zig.exe", "cc", "-target", "wasm32-freestanding",
        "-nostdlib", "-O3", "-ffp-contract=off", "-fno-builtin",
        "-Wl,--no-entry,--export=buffer,--export=balance,--export=area176,--export=pattern177,--export=modes177,--export=spread177,--export=redistribute179,--export=coupled182",
        *(["-Wl,--strip-debug"] if strip_debug else []),
        "-o", binary, source], check=True)
    original=base64.b64encode((base/'weave.wasm').read_bytes()).decode()
    if code.count(original)!=1:
        raise ValueError("Embedded kernel drift")
    return code.replace(original,base64.b64encode(binary.read_bytes()).decode())


def publish(base, room, code, old_port, port):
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
            if f.suffix==".glb":
                shared=ROOT/'rain82cloth156'/f.name
                if digest(shared)!=digest(f):
                    raise ValueError(shared)
                dest.hardlink_to(shared)
            else:
                shutil.copyfile(f, dest)
        if digest(dest) != digest(f):
            raise ValueError(dest)
    for f in ("verify.cjs", "screen.cjs", "survey.cjs", "poses.cjs"):
        (room / f).write_text((base / f).read_text().replace(f"{old_port}/", f"{port}/"))
    (room / "stage.json").write_text('{"port":%d}' % port)
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
