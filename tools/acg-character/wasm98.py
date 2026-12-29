"""Stage the independent 98 study against a pinned 97 room."""
import base64
import hashlib
import shutil
import subprocess
import sys
import wasm97
from wasm97 import BASE, ROLES, HERE

SRC=BASE/'rain82perf97'
DST=BASE/'rain82perf98'


def build():
    src=(SRC/'studio.js').read_bytes()
    if hashlib.sha256(src).hexdigest()!='647e13695b33da5a29eb10cf4803593ade1cb267eab64a023babdcb55060d873':
        raise ValueError('97 player changed')
    DST.mkdir(exist_ok=True)
    for role in ROLES:
        f=role+'.glb'
        if not (DST/f).exists():
            shutil.copyfile(SRC/f,DST/f)
        if (SRC/f).read_bytes()!=(DST/f).read_bytes():
            raise ValueError(f)
    binary=DST/'batch.wasm'
    subprocess.run([BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
                    '-nostdlib','-O3','-matomics','-mbulk-memory','-ffp-contract=off',
                    '-Wl,--no-entry,--shared-memory,--import-memory,--initial-memory=33554432,--max-memory=33554432,--export=__stack_pointer,--export=work,--export=strain,--export=tension',
                    '-o',binary,HERE/'batch98.c'],check=True)
    js=(HERE/'batch98.js').read_text().replace('BATCH98',base64.b64encode(binary.read_bytes()).decode())
    text=src.decode()
    def patch(a,b):
        nonlocal text
        if text.count(a)!=1:
            raise ValueError(a)
        text=text.replace(a,b)
    def before(anchor,code):
        patch(anchor,code+'\n'+anchor)
    patch('  draw(){\n   for(const piece of pieces){','''  draw(){
   if(window.batch98){
    const {data,run}=window.batch98;
    const pose={};
    let n=0;
    for(const {m,p} of pieces)if(m.visible)n+=p.count;
    let j=n*5,i=0;
    for(const piece of pieces){
     const {g,m,p,rest,normal,group:a,fade}=piece;
     rest.set(p.array);normal.set(g.attributes.normal.array);
     if(!m.visible)continue;
     const part=j;
     a.origin.toArray(data,j);a.q.toArray(data,j+3);
     data[j+7]=a.top;data[j+8]=fade||0;data[j+9]=a.tail?.joint||0;
     if(a.tail){
      delta.copy(a.tail.pivot).sub(a.origin).applyQuaternion(a.q).add(a.origin);
      delta.toArray(data,j+10);a.tail.q.toArray(data,j+13);
     }
     j+=17;
     const ids=groups94(piece),src=p.array;
     for(let v=0;v<p.count;v++){
      const group=ids[v];
      if(group.pose!==pose){
       const f=group.forward.copy(skin(piece,v));
       if(Math.abs(f.determinant())<1e-9)throw Error('Singular skin '+m.name);
       group.pose=pose;group.offset=j;
       f.toArray(data,j);group.inverse.copy(f).invert().toArray(data,j+16);j+=32;
      }
      data[i++]=src[3*v];data[i++]=src[3*v+1];data[i++]=src[3*v+2];
      data[i++]=group.offset;data[i++]=part;
     }
    }
    if(j>data.length)throw Error('Accessory capacity');
    run(0,n);
    i=0;
    for(const {m,p,g} of pieces)if(m.visible){
     for(let v=0;v<p.count;v++,i+=5)p.setXYZ(v,data[i],data[i+1],data[i+2]);
     p.needsUpdate=true;normals94(g);
    }
    drawn=true;return;
   }
   for(const piece of pieces){''')
    before(' for(const {a,b,sign,center,ids,leg} of arms){',''' const batch=window.batch98;
 let at98=0,part98=arms.reduce((n,b)=>n+9*b.ids.length,0);
 if(batch&&part98+43*arms.length>batch.data.length)throw Error('Joint capacity');''')
    before('  for(const [i,u,t] of ids){','''  if(batch){
   const data=batch.data;
   let j=part98;
   for(const v of [center,axis,inside,along,delta]){v.toArray(data,j);j+=3}
   half.toArray(data,j);twist.toArray(data,j+4);j+=8;
   data[j++]=cos;data[j++]=sin;data[j++]=gain;data[j++]=+leg;
   rel.toArray(data,j);
   for(let k=0;k<ids.length;k++){
    const entry=ids[k],i=entry[0],u=entry[1],src=leg&&Math.abs(u)<=.104?out.array:p.array;
    const offset=3*i;
    data[at98++]=p.array[offset];data[at98++]=p.array[offset+1];data[at98++]=p.array[offset+2];
    data[at98++]=src[offset];data[at98++]=src[offset+1];data[at98++]=src[offset+2];
    data[at98++]=u;data[at98++]=entry[2];data[at98++]=part98;
   }
   part98+=43;
   continue;
  }''')
    before(' // The overhead pick stroke folds', ''' if(batch){
  batch.run(1,at98/9);
  let j=3;
  for(const {ids} of arms)for(let i=0;i<ids.length;i++,j+=9)
   out.setXYZ(ids[i][0],batch.data[j],batch.data[j+1],batch.data[j+2]);
 }''')
    patch('edges.push({u:p[i],v:p[j],x:x/(x+y+.16)', 'edges.push({i:i+N*f,j:j+N*f,u:p[i],v:p[j],x:x/(x+y+.16)')
    before('  for(const edges of groups)for(let pass=0;pass<6;pass++){',
           '  if(window.batch98)return window.batch98.tension(groups,left.p,right.p);')
    before('  if(changed&&width){\n   // The two faces share','''  if(changed&&width&&window.batch98){
   window.batch98.fit(buffer,rest,width);
   p.needsUpdate=true;
   return true;
  }''')
    (DST/'studio.js').write_bytes((text+'\n;'+js).encode())
    (DST/'verify.cjs').write_bytes((SRC/'verify.cjs').read_bytes().replace(b'18898/',b'18899/'))
    (DST/'stage.json').write_text('{"port":18899}')
    subprocess.run(['node','--check',DST/'studio.js'],check=True)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=DST
        wasm97.serve()
    else:
        build()
