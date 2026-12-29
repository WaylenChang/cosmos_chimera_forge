"""Stage a separate raised-arm player using the pinned 89 solver and mesh."""
import json
from pathlib import Path
from resume_amemori import PORTS
from check_sleeve_builders import prepare

src, dst, write = prepare(90)
here = Path(__file__).parent
def read(name):
    return (src/name).read_text(encoding='utf8')

s=read('studio.js').replace(src.name,dst.name)
def edit(old,new):
    global s
    if s.count(old)!=1:
        raise ValueError(old)
    s=s.replace(old,new)

key='function sleeveBend89(silk){'
edit(key,(here/'fold90.js').read_text(encoding='utf8')+'\n'+key)
begin=s.index('  function write(){',s.index(key))
end=s.index('  axis.setScalar(0);span.setScalar(0);',begin)
edit(s[begin:end],'''  return {read,p,base,position,refs};
 });
 const finish=fold90(silk,panels);
 return ()=>{
''')
edit('  for(const panel of panels)panel.write();','''  for(const {p} of panels)for(const {i,fan} of nodes)p[i].addScaledVector(axis,fan);
  finish();''')
edit(' const work=vectors(),axis=new V(),span=new V(),tmp=new V(),d=new V();',' const work=vectors(),axis=new V(),span=new V(),tmp=new V();')
write('studio.js',s)
write('stage.json',json.dumps(dict(port=PORTS[90])))
runner=read('verify.cjs').replace('18890','18891').replace('18889','18890').replace('rain82motion88b',src.name).replace('BASE88','BASE89')
runner=runner.replace("process.env.RUN88?'run.js':","")
write('verify.cjs',runner)

contact=read('contact.js').replace(' function tree',' let separate=0;\n function tree')
contact=contact.replace('faces.push({i,tri,','faces.push({i,tri,ids:index.subarray(i,i+3),')
contact=contact.replace('cut(y.tri,x.tri)))n++;','''cut(y.tri,x.tri))){
    n++;
    if(!self&&!x.ids.some(k=>(k%2337<57||k%2337>=2280)&&y.ids.includes(k)))separate++;
   }''')
contact=contact.replace('const hits=count(a.t,b.t,false);','''separate=0;
    const hits=count(a.t,b.t,false);
    if(a.key==='Draped silk'&&b.key===a.key&&hits)result['separate:'+a.n+'|'+b.n]=separate;''')
contact=contact.replace('Object.values(q.hits).reduce','Object.entries(q.hits).filter(([key])=>!key.startsWith("separate:")).map(([,n])=>n).reduce')
write('contact.js',contact)
probe=read('probe.js')
extra="""const bands=[0,0,0,0],paths=[0,0,0,0];

    for(let k=0;k<idx.length;k+=3){
     const i=idx[k],j=idx[k+1],l=idx[k+2];
     const band=Math.min(i%2337,j%2337,l%2337)<570?0:1;
     const area=(p,q,r)=>a.subVectors(q,p).cross(b.subVectors(r,p)).length()/2;
     bands[band]+=area(pts[i],pts[j],pts[l]);
     bands[band+2]+=area(new V().fromBufferAttribute(rest,i),new V().fromBufferAttribute(rest,j),new V().fromBufferAttribute(rest,l));
    }
    for(let n=0;n<4;n++)for(let c=1;c<57;c++){
     const i=[0,10,25,40][n]*57+c;
     paths[n]+=pts[i].distanceTo(pts[i-1]);
    }
    values.push({bands,paths,maxEdge:edges[edges.length-1],n:m.name"""
probe=probe.replace('values.push({n:m.name',extra)
write('probe.js',probe)
