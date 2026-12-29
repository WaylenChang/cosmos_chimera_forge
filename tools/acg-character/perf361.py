"""Recheck only changed sleeve triangles between probes of a single arm pose."""
import perf329
import perf342
import perf355
import perf356
from perf329 import release,here

room=release.BASE/'perf361'
port=19171


def transform(source,binary,room=room):
    return arm_probes(perf356.transform(source,binary,room))


def arm_probes(src):
    start=src.index('function armContact196(',src.index('function worker335('))
    end=src.index('function sleevePaths(',start)
    part=src[start:end]
    def change(a,b):
        nonlocal part
        release.require(part.count(a)==1,a)
        part=part.replace(a,b)
    change(' function check(p,activeOnly=false){', """ // These arrays are local to this arm. A new body pose invalidates every
 // result, including zero-time edits. Full correction passes never skip work.
 const previous361=new Float64Array(12*N),changed361=new Uint8Array(4*N);
 let clean361=false;
 function check(p,activeOnly=false,probe=false){
  const reuse=probe&&clean361;
  if(probe)for(let f=0;f<2;f++)for(let i=0;i<2*N;i++){
   const v=p[f][i],j=f*2*N+i,k=3*j;
   changed361[j]=!Object.is(v.x,previous361[k])||!Object.is(v.y,previous361[k+1])||!Object.is(v.z,previous361[k+2]);
   previous361[k]=v.x;previous361[k+1]=v.y;previous361[k+2]=v.z;
  }""")
    change('   if(activeOnly&&!active[',"""   if(reuse){
    const base=f*2*N;
    if(!(changed361[base+ix[k]]|changed361[base+ix[k+1]]|changed361[base+ix[k+2]]))continue;
   }
   if(activeOnly&&!active[""")
    change('  let hits=check(p);\n  if(probe)return hits;',"""  let hits=check(p,false,probe);
  if(probe){clean361=hits===0;return hits}""")
    change('contact226.invalidate=()=>{prepared226=false}', 'contact226.invalidate=()=>{prepared226=false;clean361=false}')
    return src[:start]+part+src[end:]


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room,panel=perf355.panel))
