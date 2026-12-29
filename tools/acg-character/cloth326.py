"""Replay mounted Paint 326 actions with the existing survey and paired probes."""
import json,os,subprocess,sys,time
from pathlib import Path
import survey315 as old
from paint326 import OUT as source
root=source.parent
folder=root/'review326cloth'
def program(port,ids):
    probe=old.probe().replace('const rows=[],sheet=', 'const history=new Map(),rows=[],sheet=')
    probe=probe.replace('   for(let f=0;f<2;f++){\n    for(let c=0;c<w;c++){','''   const mid=Math.floor(w/2),tip=world[n-w+mid].clone().sub(world[mid]);
   const prev=history.get(m.name),delta=prev?tip.clone().sub(prev.tip):null;
   rec.push(delta?1000*delta.length():null,prev?.delta?1000*delta.distanceTo(prev.delta):null,0,0,0,0);
   history.set(m.name,{tip,delta});
   for(let f=0;f<2;f++){
    for(let c=0;c<w;c++){''').replace('rec[f]=Math.max','rec[9]=Math.max(rec[9],1000*error);rec[10]=Math.max(rec[10],-1000*error);rec[f]=Math.max').replace('rec[f+2]=Math.max','rec[11]=Math.max(rec[11],1000*error);rec[12]=Math.max(rec[12],-1000*error);rec[f+2]=Math.max')
    # waist294 is outside the clip loop. Each call receives exactly one clip.
    probe=probe.replace('const history=new Map(),rows=', 'const rows=').replace('window.freeze=true;', 'window.freeze=true;const history=new Map();')
    assert 'history.set' in probe
    probe=probe.replace('const focus=new V(0,.93,.06);','const focus=new V().setFromMatrixPosition(body.skeleton.bones.find(b=>/Hips/.test(b.name)).matrixWorld);')
    probe=probe.replace("   sheet.sample(rows.length,times.length-1);","""   sheet.sample(rows.length,times.length-1);
   window.pulse326(c.name+' '+(rows.length+1)+'/'+times.length);""")
    runner=old.control.runner().replace('19109/',str(port)+'/').replace("fs.readFileSync('coverage.js','utf8')",json.dumps(probe))
    runner=runner.replace('const rows=[];',"""const catalog=await ev('[...asset.actualClips].map(([id,c])=>[id,c.name,c.duration])');
 fs.writeFileSync(process.env.OUT+'/catalog.json',JSON.stringify(catalog));
 const rows=[];""")
    runner=runner.replace('1200000','3600000').replace('if(v.id)ops.get',"if(v.method==='Runtime.bindingCalled'&&v.params.name==='pulse326')fs.writeFileSync(process.env.OUT+'/pulse',v.params.payload);if(v.id)ops.get").replace(' const probe='," await send('Runtime.addBinding',{name:'pulse326'}); const probe=")
    if not ids:
        runner=runner.replace('rows.push(...result);','rows.push({id:clip.id,name:clip.name});').replace("'/result.json'","'/completed.json'")
    if ids:
        runner=runner.replace('let i=0;i<count;i+=step','const i of '+json.dumps(ids)).replace('rows.length!==count','rows.length!=='+str(len(ids)))
    return runner
def replay(room,port,name,ids=None):
    env=dict(os.environ,OUT=name,ROOM_CDP_PORT='19383',BASE155='0',CONTINUOUS='1')
    env.pop('DENSE',None)
    subprocess.run(['node','-','detail'],cwd=room,input=program(port,ids),encoding='utf8',env=env,check=True)
if __name__=='__main__':
    replay(source,19134,sys.argv[1],[int(i) for i in sys.argv[2:]])
