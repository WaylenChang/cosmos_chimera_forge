"""Separate additional flare, pressure release and the combined cut."""
from survey323 import base,root,audit,capture,probe
from pathlib import Path
from urllib.request import urlopen
import sys,subprocess
control=root/'rain82clothC323'
pin='d370672ba9b49a18991aa97471eb23ef944334ed46ba8766c366d13abf3537a8'
ports=dict(X=19127,F=19128,S=19129)
out=root/'review324'
def verify_live(room,port):
    for f in ('studio.js',audit.MODEL):
        with urlopen(f'http://127.0.0.1:{port}/'+f,timeout=20) as r:
            audit.require(r.read()==(room/f.replace('-astra_fit','')).read_bytes(),f)
def player(k):
    code=(control/'studio.js').read_bytes()
    audit.require(audit.digest(code)==pin,'323C drift')
    code=code.decode()
    def patch(a,b):
        nonlocal code
        code=base.change(code,a,b)
    if k in 'XF':
        patch('spread?t*(red?.013:.019)','spread?t*(red?.019:.028)')
    if k in 'XS':
        patch('function slip322(',Path('release324.js').read_text()+'function slip322(')
        patch('    force.addScaledVector(rail.normalize(),5*slack*r/rows);','    force.addScaledVector(rail.normalize(),5*slack*r/rows);\n    release324(nodes,index,q,slack,rows,force,rail);')
        patch('   proposals.splice(0,3,field,flow,guided,bend,fall);','''   proposals.splice(0,3,field,flow,guided,bend,fall);
   // Transfer only measured relative travel. Keep both walls together
   // and retain the same pin, clearance and path acceptance tests.
   const side=field.map((v,r)=>{
    const across=ref.x[r*w+w-1].clone().sub(ref.x[r*w]).normalize();
    return across.multiplyScalar(v.dot(across)*r/(rows-1));
   });
   proposals.push(side,fall.map((v,r)=>v.clone().lerp(side[r],.65)));''')
        patch('  apply(solution?1:0);','''  apply(solution?1:0);
  if(transport&&window.trace318&&window.moves324){
   const dir=ref.x[n-1].clone().sub(ref.x[last]).normalize();
   window.moves324.push([s.t.m.name,1000*dir.dot(hem.clone().sub(ref.x[last+mid])),1000*field324]);
  }''')
        patch('  const proposals=[smooth,supported,direct];','  let field324=0;\n  const proposals=[smooth,supported,direct];')
        patch('   proposals.push(side,','   field324=side[rows-1].length();\n   proposals.push(side,')
    return code
def build(k,stage=False):
    room=root/('rain82cloth'+k+'324')
    code=player(k)
    if stage:
        base.source.prior.verify(True,room,player('C'),ports[k])
        for f in ['studio.js','amemori_sumiha.glb','weave.wasm']:
            audit.require(base.source.digest(room/f)==base.source.digest(control/f),f)
        (room/'studio.js').write_bytes(code.encode())
    base.source.prior.verify(False,room,code,ports[k])
    for f in ['amemori_sumiha.glb','weave.wasm']:
        audit.require(base.source.digest(room/f)==base.source.digest(control/f),f)
    return room
def run(k,group):
    room=build(k)
    verify_live(room,ports[k])
    def instrument():
        p=base.change(probe(),'window.slipTrace322=[];','window.moves324=[];window.slipTrace322=[];')
        p=base.change(p,'cut:window.cut323','moves:window.moves324,cut:window.cut323')
        return base.change(p,'for(const t of times){',"if(c.name==='chr_idle')times.length=3;for(const t of times){")
    p=capture.probe
    p.source.probe=instrument
    seq=['pet_s']
    if group=='checks':
        p.groups['standing']={'idle':[1]}
        schedule=p.schedule
        def plan(names):
            a=schedule(names)
            audit.require(a[0][1]=='chr_idle','idle')
            a[0][3]=3
            return a
        p.schedule=plan
        seq=['idle','getup','defeated','dodge_miss']
    p.run(room,ports[k],k+group,seq)
if __name__=='__main__':
    mode,k,*args=sys.argv[1:]
    if mode=='serve':
        base.source.wasm97.DST=build(k)
        base.source.wasm97.serve()
    elif mode=='stage':build(k,True)
    elif mode=='run':run(k,*args)
