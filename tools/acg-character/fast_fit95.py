"""Stage the exact-contact playback study without touching 94 or the Release."""
from hashlib import sha256
from shutil import copyfile
from pathlib import Path

from fast_skin94 import BASE, ROLES, ROOMS, accelerate, build

PIN = 'e5d8c20fcd38b5b4dd50353d4cba4d16c9ed49bf0b9d803b6e41d273f1e61fa9'


def optimize(src):
    if sha256(src.encode()).hexdigest() != PIN:
        raise ValueError('Expected the verified 94 player')

    def patch(before, after):
        nonlocal src
        if src.count(before) != 1:
            raise ValueError(before)
        src = src.replace(before, after)

    # The skirt support routines only consume positions. Publish normals once
    # after both layers have been fitted, including the reset-only case.
    patch('if(!live)normals94(t.geo);', 'if(!live)t.reset95=true;')
    patch('t.dirty=true;pos.needsUpdate=true;normals94(geo);',
          't.dirty=true;pos.needsUpdate=true;')
    patch('t.dirty=true;normals94(t.geo)', 't.dirty=true;')
    patch('if(t.dirty){p.needsUpdate=true;normals94(geo)}', 'if(t.dirty)p.needsUpdate=true;')
    patch("if(layer==='Red skirt')legs73.support(t.m,t.geo.attributes.position)\n  }",
          """if(layer==='Red skirt')legs73.support(t.m,t.geo.attributes.position)
  }
  for(const t of targets)if(t.dirty||t.reset95){
   normals94(t.geo);
   t.reset95=false;
  }""")

    kernels = Path(__file__).with_name('fit_kernels95.js').read_text()
    patch('function cloth86(view){', kernels + '\nfunction cloth86(view){')
    patch('const transforms=new Map(),blend=new M(),outerFrame=new M();',
          'const transforms=new Map(),blend=new M(),outerFrame=new M(),identity=new M();')
    patch('outerFrame.multiplyMatrices(m.matrixWorld,m.bindMatrixInverse);',
          '''outerFrame.multiplyMatrices(m.matrixWorld,m.bindMatrixInverse);
    if(outerFrame.equals(identity)&&m.bindMatrix.equals(identity)&&
       !pos.isInterleavedBufferAttribute&&!rest.isInterleavedBufferAttribute){
     pleats95(t,bones,sides[0][mode].x,sides[1][mode].x,mode==='pleat'?.271:.229);
     t.dirty=true;pos.needsUpdate=true;
     continue;
    }''')
    patch('  const fitBand86=dt=>{','  const fitBand86=dt=>{\n   const projected95=new Map();')
    patch('    for(const k of used)m.boneTransform(k,pts[k].fromBufferAttribute(p,k))',
          '''    const project=project95(m,projected95);
    for(const k of used)project(k,pts[k])''')
    patch('    const profile=rows.map((ring,j)=>{',
          '''    const project=project95(m,projected95);
    const profile=rows.map((ring,j)=>{''')
    patch('m.boneTransform(i,v.fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).applyMatrix4(frame)',
          'project(i,v).applyMatrix4(m.matrixWorld).applyMatrix4(frame)')
    patch('    for(const p of [a,b,c])if(p.mark80!==index80){\n     p.mark80=index80;chart(p);\n    }',
          '''    if(a.mark80!==index80){a.mark80=index80;chart(a)}
    if(b.mark80!==index80){b.mark80=index80;chart(b)}
    if(c.mark80!==index80){c.mark80=index80;chart(c)}''')
    # Only skip writes that the final active row will overwrite.
    patch('if(amount)write(m,dst,a.i,tmp.copy(v));',
          'if(amount&&!rain)write(m,dst,a.i,tmp.copy(v));')
    patch('a.guide=a.v.clone();','(a.guide??=new V()).copy(a.v);')
    patch('if(v.mark80===undefined)v.axis=new V(0,Math.cos(angle),Math.sin(angle));',
          'if(v.mark80===undefined&&(v!==tmp||role==="roen"))(v.axis??=new V()).set(0,Math.cos(angle),Math.sin(angle));')
    patch('     for(const a of r.ring){\n      const lift=r.rails',
          '''     const load=rain?view.cloth86.rail(r.c.x,j,pad):null;
     if(load)load.addScaledVector(r.n,-load.dot(r.n));
     for(const a of r.ring){
      const lift=r.rails''')
    patch('       const load=view.cloth86.rail(r.c.x,j,pad);\n       load.addScaledVector(r.n,-load.dot(r.n));\n','')
    patch('for(const [i,j,k] of faces){\n     const a=pts[i]',
          '''const sleeve=/^(Balloon sleeve|Puffed cotton|Shoulder facing)/.test(name(m));
    for(const [i,j,k] of faces){
     const a=pts[i]''')
    patch('f.sleeve=/^(Balloon sleeve|Puffed cotton|Shoulder facing)/.test(name(m));','f.sleeve=sleeve;')
    # Keep all four coefficients in order, including the inactive end rails.
    patch('  const previous75=new Map();','''  const previous75=new Map();
  const contacts95=[],coeff95=new Float64Array(4);''')
    patch('    const constraints=[];', '    let count95=0;')
    patch('const co=[(1-a.mix)*(1-w),a.mix*(1-w),(1-b.mix)*w,b.mix*w];',
          '''const co=coeff95;
       co[0]=(1-a.mix)*(1-w);co[1]=a.mix*(1-w);
       co[2]=(1-b.mix)*w;co[3]=b.mix*w;''')
    patch('if(norm>.05)constraints.push({start,co,norm,need});',
          '''if(norm>.05){
        const o=contacts95[count95++]??={};
        o.start=start;o.norm=norm;o.need=need;
        o.a=co[0];o.b=co[1];o.c=co[2];o.d=co[3];
       }''')
    i=src.index('     for(const {start,co,norm,need} of constraints){')
    j=src.index('    }\n    for(const [j,r] of profile.entries()){',i)
    src=src[:i]+'''     const cap=rain?.042:.088;
     for(let h=0;h<count95;h++){
      const {start,norm,need,a,b,c,d}=contacts95[h];
      const v0=nodes[start],v1=nodes[start+1],v2=nodes[start+2],v3=nodes[start+3];
      let diff=need;
      if(a)diff-=a*v0.d;
      if(b)diff-=b*v1.d;
      if(c)diff-=c*v2.d;
      if(d)diff-=d*v3.d;
      if(diff<=0)continue;
      if(a)v0.d=Math.min(cap,v0.d+a*diff/norm);
      if(b)v1.d=Math.min(cap,v1.d+b*diff/norm);
      if(c)v2.d=Math.min(cap,v2.d+c*diff/norm);
      if(d)v3.d=Math.min(cap,v3.d+d*diff/norm);
     }
'''+src[j:]
    # Isolate hot loops from the large role-specific fitting function so
    # the runtime can optimize them independently. Keep the same scan order.
    def extract(signature, start, end, call):
        i = src.index(start, src.index('const fitBand86=dt=>'))
        j = src.index(end, i)
        body = src[i:j]
        patch(body, call + '\n')
        patch('  const fitBand86=dt=>{',
              '  function ' + signature + '{\n' + body + '  }\n  const fitBand86=dt=>{')

    extract('index95(projected95)', '   let index=0;\n   for(const {m,p,faces,used,pts}',
            '   // Unwrap the chest', '   index95(projected95);')
    extract('raster95(map,index80,chart,W,H)', '   for(const {a,b,c} of tris){',
            '   function surface(v)', '   raster95(map,index80,chart,W,H);')
    extract('resolve95(nodes,count95)', '    for(let k=0;k<14;k++){',
            '    for(const [j,r] of profile.entries()){\n     if(!r.rails',
            '    resolve95(nodes,count95);')
    extract('contact95(nodes,profile,leather,pad,chart,surface)', '    let count95=0;',
            '    for(const [j,r] of profile.entries()){\n     if(!r.rails',
            '    contact95(nodes,profile,leather,pad,chart,surface);')
    patch('for(let j=top;j<=bottom;j++)for(let i=l;i<=r;i++){\n     const u=((i-x)*ey-(j-y)*ex)/det,v=(dx*(j-y)-dy*(i-x))/det;',
          """for(let j=top;j<=bottom;j++){
     const row=j*W,ux=(j-y)*ex,vx=dx*(j-y);
     for(let i=l;i<=r;i++){
     const u=((i-x)*ey-ux)/det,v=(vx-dy*(i-x))/det;""")
    patch('     const k=j*W+i;\n     map[k]=Math.max(map[k],a.radius*(1-u-v)+b.radius*u+c.radius*v);',
          """     const k=row+i;
     map[k]=Math.max(map[k],a.radius*(1-u-v)+b.radius*u+c.radius*v);
     }""")
    return src


if __name__ == '__main__':
    source = BASE / ROOMS[92][0]
    raw = (source / 'studio.js').read_bytes()
    player = optimize(accelerate(build(raw.decode())))
    dest = BASE / 'rain82perf95'
    dest.mkdir(exist_ok=True)
    for role in ROLES:
        file = source / (role + '.glb')
        target = dest / file.name
        if not target.exists():
            copyfile(file, target)
        if sha256(file.read_bytes()).digest() != sha256(target.read_bytes()).digest():
            raise ValueError(role)
    (dest / 'studio.js').write_bytes(player.encode())
    (dest / 'stage.json').write_text('{"port":18896}')
    for file in ('verify.cjs','probe.js','contact.js'):
        (dest / file).write_bytes((source / file).read_bytes().replace(b'18893/', b'18896/'))
