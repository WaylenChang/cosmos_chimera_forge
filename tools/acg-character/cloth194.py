"""Use only the shared fabric integrator for draped silk and lower panels."""
from cloth193 import ROOT, room as base, digest, wasm97, here
import base64,shutil,subprocess,sys

room = ROOT / 'rain82cloth194'


def stage():
    if digest(base/'studio.js') != 'ced5942ec46b510c36d0871a08e5d42ba1a2c69b688e2037f1914f1628577c30':
        raise ValueError('193 player drift')
    room.mkdir(exist_ok=True)
    code=(base/'studio.js').read_text(encoding='utf8')

    def splice(start, stop, replacement=''):
        nonlocal code
        if code.count(start)!=1:
            raise ValueError(start)
        i=code.index(start)
        j=code.index(stop,i+len(start))
        code=code[:i]+replacement+code[j:]

    for f in ['weave.c','weave.wasm']:
        shutil.copyfile(base/f,room/f)
    if base64.b64encode((room/'weave.wasm').read_bytes()).decode() not in code:
        raise ValueError('Kernel drift')
    splice('// A small world-space cloth lattice follows the sleeve seam.', '// Retain both material primitives')
    splice('  const liner=pieces.find(q=>name(q.mesh).startsWith(', '  const silk=pieces.filter', '  const wrist=new V();\n')
    splice('  // The entire opening faces along the forearm.', '  const v=new V(),u=new V(),delta=new V(),inv=new T.Matrix4()', '''  // Supply the undraped cut in its moving arm frame. The shared
  // material step owns gravity, momentum, local folds and hem motion.
''')
    splice('   toFore.copy(rel).invert();\n   // Contact is in the upper arm frame.', '  });\n  for(const q of pieces){', '''   wrist.set(side*.48,1.323,0).applyMatrix4(rel);
''')
    code=code.replace('if(q===liner||panels.has(q.mesh))continue;', 'if(sewnMeshes27.has(q.mesh)||panels.has(q.mesh))continue;')
    splice('     if(d>0){\n       cloth.sample(x,y,z,d,at,v);','     if(d===0&&Math.abs(x)<.26){')
    for token in ['sleeve33(', 'cloth.drop(swing)', ' turnEdge(', 'function drape(dt)', 'cloth.sample(x,y,z,d,at,v)']:
        if token in code:raise ValueError(token)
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
        (room / f).write_text((base / f).read_text().replace("18994/", "18995/"))
    (room / "stage.json").write_text('{"port":18995}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
