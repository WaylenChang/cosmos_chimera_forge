"""Use only the shared fabric integrator for draped silk and lower panels."""
from cloth195 import ROOT, room as base, digest, wasm97, here
import base64,shutil,subprocess,sys

room = ROOT / 'rain82cloth196'


def stage():
    if digest(base/'studio.js') != '45b253f9c1172a303385cf82291c260c6390617e35c556eab06dcc6973e8c38b':
        raise ValueError('195 player drift')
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

    change(' const coverage=new WeakMap();',""" const coverage=new WeakMap();
 window.armSurface196=g=>coverage.get(g)?.indices||g.index.array;""")
    change('function sleevePaths(rest,faces,clear){',(here/'armContact196.js').read_text()+'\nfunction sleevePaths(rest,faces,clear){')
    change(' const bins172=',""" const armIds196=window.armSurface196(body172.geometry.fittingSource||body172.geometry);
 const armFaces196=[];
 for(let j=0;j<armIds196.length;j+=3){
  for(let k=j;k<j+3;k++){
   const i=armIds196[k];let best=4*i;
   for(let m=best+1;m<4*i+4;m++)if(attr172.skinWeight.array[m]>attr172.skinWeight.array[best])best=m;
   const name=body172.skeleton.bones[attr172.skinIndex.array[best]].name;
   if(!/UpperArm|LowerArm|ForeArm/.test(name))continue;
   if(name.startsWith(side))armFaces196.push([armIds196[j],armIds196[j+1],armIds196[j+2]]);
   break;
  }
 }
 const contact196=armContact196(THREE,armFaces196,silk.map(q=>[q.geo.index.array,q.binding.index.array]),
  (i,v)=>body172.boneTransform(i,v.fromBufferAttribute(attr172.position,i)).applyMatrix4(body172.matrixWorld),side);
 const bins172=""")
    change(' function support172(){',""" const shell196=rest.map(()=>Array.from({length:2*N},()=>new V()));
 function resolve196(){
  for(let f=0;f<2;f++)for(let i=0;i<N;i++){
   shell196[f][i]=draw154[f][i];
   shell196[f][i+N].copy(draw154[f][i]).addScaledVector(dirs172[f][i],thickness172[f][i]);
  }
  contact196(shell196);
 }
 function support172(){""")
    change('route185();trace163("final");','route185();resolve196();trace163("final");')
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
        (room / f).write_text((base / f).read_text().replace("18996/", "18997/"))
    (room / "stage.json").write_text('{"port":18997}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
