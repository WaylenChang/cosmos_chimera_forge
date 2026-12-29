"""Exact local reuse for Release 326. Keep the selected room immutable."""
import json
import sys
import amemori_release326 as release

room = release.BASE / 'perf328'
port = 19138


def optimize(src):
    release.require(src.count("function inner292(") == 1, "Inner solver drift")
    prefix, src = src.split("function inner292(", 1)

    def change(old, new):
        nonlocal src
        release.require(src.count(old) == 1, old)
        src = src.replace(old, new)

    # A committed vertex change invalidates precisely its incident faces.
    change('function valid(fan,save){\n   for(const f of fan){',
           '''function valid(fan,save){
   for(const f of fan){
    if(save&&f.before>=0)continue;''')
    change('const reference=y.map((p,i)=>p.clone().sub(x[i]).normalize());',
           '''for(let i=0;i<fans.length;i++)for(const f of fans[i])if(f.i===i)f.before=-1;
  const reference=y.map((p,i)=>p.clone().sub(x[i]).normalize());''')
    change('residual[c]=next;ok=true;break;', '''for(const f of fans[i])f.before=-1;
    residual[c]=next;ok=true;break;''')
    # No face below the threshold means target remains exactly zero.
    change('for(let r=0;r<x.length;r++)for(const f of s.fans[r])if(f.i===r)f.axis.copy(face(x,f.i,f.j,f.k)).multiplyScalar(f.sign);',
           '''const active=new Uint8Array(x.length);
  for(let r=0;r<x.length;r++)for(const f of s.fans[r])if(f.i===r){
   const {i,j,k,axis,scale,sign}=f;
   axis.copy(face(x,i,j,k)).multiplyScalar(sign);
   const z=axis.dot(g.subVectors(y[i],x[i]).add(v.subVectors(y[j],x[j])).add(v.subVectors(y[k],x[k])))*scale;
   if(z<(repair?0:.65))active[i]=active[j]=active[k]=1;
  }''')
    change('if(!fan.length||gap[i]<1e-9)continue;', 'if(!active[i]||gap[i]<1e-9)continue;')
    change('y[i].copy(best);\n   if(repair)', '''if(!old.equals(best))for(const f of fan)active[f.i]=active[f.j]=active[f.k]=1;
   y[i].copy(best);
   if(repair)''')
    change('if(!paired&&!sharp(i))continue;', '''if(tension){
    if(i%w===0||i%w===w-1||Math.abs(error[Math.floor(i/w)])<.00008)continue;
    const l=cut[i].distanceTo(cut[i-1]),r=cut[i].distanceTo(cut[i+1]);
    if(Math.abs(p[i].distanceTo(p[i-1])-l)<.15*l&&Math.abs(p[i].distanceTo(p[i+1])-r)<.15*r)continue;
   }
   if(!paired&&!sharp(i))continue;''')
    return prefix + "function inner292(" + src


if __name__ == '__main__':
    release.verify()
    if not room.exists():
        room.mkdir()
        release.build(room)
        release.verify(room)
    for name in release.MANIFEST['inputs']:
        data = (release.DEST / name).read_bytes()
        if name == 'studio.js':
            data = optimize(data.decode()).encode()
        elif name == 'verify.cjs':
            data = release.replace_once(data, ':19136/', f':{port}/')
        path = room / name
        current = path.read_bytes()
        if current != data:
            release.require(current == (release.DEST / name).read_bytes(), f'Unexpected edit in {name}')
            release.require(name in ('studio.js', 'verify.cjs') and '--serve' not in sys.argv, name)
            path.write_bytes(data)
    stage = room / 'stage.json'
    if '--serve' in sys.argv:
        release.require(json.loads(stage.read_bytes()) == dict(port=port), 'Wrong candidate port')
        release.amemori_room.serve(room, release.MANIFEST, release.ENTRY)
    else:
        stage.write_text(json.dumps(dict(port=port)))
