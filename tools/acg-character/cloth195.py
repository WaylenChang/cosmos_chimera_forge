"""Use only the shared fabric integrator for draped silk and lower panels."""
from cloth194 import ROOT, room as base, digest, wasm97, here
import base64,shutil,subprocess,sys

room = ROOT / 'rain82cloth195'


def stage():
    if digest(base/'studio.js') != '3e6974a18b422905e320ca9d22316560a0701be9879266cd782ae503325155d7':
        raise ValueError('194 player drift')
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
    def change(old,new):
        nonlocal code
        if code.count(old)!=1:
            raise ValueError(old)
        code=code.replace(old,new)

    # Only the rear stitches still on the shoulder cover are supports.
    change(' const startRow=7,R=(40-startRow)/3;', ''' const startRow=7,R=(40-startRow)/3;
 const rearStation=4,rearRow=startRow+3*rearStation;''')
    change('    const pin=!r||!c;', '    const pin=!r||(!c&&r<=rearStation);')
    splice(' // The sewn rear boundary is not free,', ' let ready=false; const paths=')
    change('rearReturn();','')
    change('if(r<=startRow||!c)line154[r].copy(base[i]);',
           'if(r<=startRow||(!c&&r<=rearRow))line154[r].copy(base[i]);')
    change('line154[r].lerp(base[i],1-smooth26(0,4,c));',
           'line154[r].lerp(base[i],(1-smooth26(0,4,c))*(1-smooth26(rearRow,rearRow+3,r)));')
    change('   // Start suspended from the actual skinned top.', '''   // Release the unstitched return from the end of its support.
   for(let f=0;f<2;f++){
    const sheet=sheets[f];
    let arc=0;
    for(let r=rearStation+1;r<=R;r++){
     const q=sheet[r][0];
     arc+=rest[f][index(r,0)].distanceTo(rest[f][index(r-1,0)]);
     const restDrop=d.copy(sheet[rearStation][0].end);
     restDrop.y-=arc;
     if(f&&r===R)q.x.lerp(restDrop,.5);
     else q.x.copy(restDrop);
     q.v.setScalar(0);
    }
   }
   // Start suspended from the actual skinned top.''')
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
        (room / f).write_text((base / f).read_text().replace("18995/", "18996/"))
    (room / "stage.json").write_text('{"port":18996}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
