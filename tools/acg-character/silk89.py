"""Build a separate raised-sleeve study on the pinned 88b room."""
import json
from pathlib import Path
from resume_amemori import PORTS
from check_sleeve_builders import prepare

src, dst, write = prepare(89)
here = Path(__file__).parent
def read(name):
    return (src/name).read_text(encoding='utf8')

s=read('studio.js').replace(src.name,dst.name)
def edit(old,new):
    global s
    if s.count(old)!=1:
        raise ValueError(old)
    s=s.replace(old,new)

key='function motion88(){'
edit(key,(here/'silk89.js').read_text(encoding='utf8')+'\n'+key)
edit('  const torso73=support73(view,"arm",side);','  let bend89;\n  const torso73=support73(view,"arm",side);')
key='    torso73.fit(q.mesh,q.geo.attributes.position,.014);'
edit(key,key+'''
   }
   if(climbing){
    bend89??=sleeveBend89(silk);
    bend89();
   }
   for(const q of silk){''')
write('studio.js',s)
write('stage.json',json.dumps(dict(port=PORTS[89])))
runner=read('verify.cjs').replace('18889','18890').replace('18887','18889').replace('rain82climb87',src.name).replace('BASE87','BASE88')
runner=runner.replace('retry<300','retry<900').replace('retry===299','retry===899')
write('verify.cjs',runner)
write('contact.js',read('contact.js'))
write('run.js',read('run.js'))

probe=read('probe.js').replace('const values=[];', '''const values=[],seams=new Map();
   const bones=panels[0].mesh.skeleton.bones.flatMap(b=>b.matrixWorld.toArray());
   const loads=v.cloth86.sides.flatMap(h=>[h.elbow,h.wrist].flatMap(b=>[...b.x.toArray(),...b.load.toArray()]));''')
probe=probe.replace('values.push({n:m.name,side:q.key,columns,area,armDistance});', '''const rest=q.source.attributes.position;
    const edges=[],points=[];
    let seam=0;
    if(!seams.has(q.key))seams.set(q.key,pts);
    for(let i=0;i<pts.length;i++){
     const col=i%57,row=Math.floor(i/57)%41;
     if(!row||row===40)seam=Math.max(seam,pts[i].distanceTo(seams.get(q.key)[i]));
     if(i>=2337)continue;
     if(row%5===0&&col%4===0)points.push(...pts[i].toArray());
     for(const k of [1,57]){
      if(k===1?col===56:row===40)continue;
      const len=a.fromBufferAttribute(rest,i).distanceTo(b.fromBufferAttribute(rest,i+k));
      if(len>1e-6)edges.push(pts[i].distanceTo(pts[i+k])/len);
     }
    }
    edges.sort((a,b)=>a-b);
    const strain=[.01,.5,.99].map(t=>edges[Math.floor(t*edges.length)]);
    values.push({n:m.name,side:q.key,columns,area,armDistance,seam,strain,points});''')
probe=probe.replace('results.push({name,j,t,values});','results.push({name,j,t,values,bones,loads});')
write('probe.js',probe)
