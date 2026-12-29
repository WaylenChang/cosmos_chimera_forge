"""Measure both walls of each lower garment after all skinning and contact."""
from cloth288 import room,digest
from cloth283 import room as reference
from pathlib import Path
from tempfile import TemporaryDirectory
import base64,json,os,subprocess
import numpy as np


def capture(folder=room,clip='chr_run',steps=(0,1,5),*,probe=False,trace=False):
    src=(reference/'surface.js').read_text()
    port=json.loads((folder/'stage.json').read_bytes())['port']
    runner=(reference/'surface.cjs').read_text().replace('19083/',f'{port}/').replace('const room=__dirname;', 'const room=path.dirname(__dirname);').replace('process.chdir(room);','process.chdir(__dirname);')
    shot=src[src.index('  function shot('):src.index(' for(const [id,c] of clips.filter')]
    shot=shot.replace("straight:['Hips',[0,1.323,0],[0,.02,.78]]","straight:['Hips',[0,.94,0],[0,.02,1.36]]").replace("left:['Hips',[0,1.323,0],[-0.72,.02,0]]","left:['Hips',[0,.94,0],[-1.36,.02,0]]")
    shot=shot.replace("if(['axis','edge'].includes(kind)){","if(isolate){").replace("m.userData.drapeSide!=='L'","m.userData.wardrobeSlot!=='bottoms'")
    survey=(folder/'survey.js').read_text()
    test=survey[survey.index(' const contacts='):survey.index(' const stations=')]
    test=test.replace('/UpperArm|LowerArm|ForeArm/','/UpperLeg/').replace('No arm skin','No thigh skin').replace('[q.geo,q.binding]','[m.geometry]').replace('[label,Math.floor(k%2337/57),k%57,k>=2337?1:0]','[label,i/3]')
    test=test.replace('return panels.map(q=>inspect(root,q));','return Object.fromEntries(panels.map(q=>[q.mesh.name,inspect(root,q)]));')
    js=src[:src.index('   const g=body')]+test+''' const M=THREE.Matrix4,role=asset.model.userData.rainProfile;
 let isolate=false;
'''+shot+'''
 const [id,c]=clips.find(([,c])=>c.name===CLIP);
 v.mixer.stopAllAction();v.clip=c;v.id=id;
 const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
 action.clampWhenFinished=true;action.reset().play();
 const steps=STEPS,cuts={};
 for(let j=0;j<=Math.max(...steps);j++){
  const t=Math.min(j/30,c.duration);
  action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
  v.clone.updateMatrixWorld(true);window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
  if(!steps.includes(j))continue;
  const walls={},pins={};
  for(const {mesh:m} of v.meshes){
   if(!m.visible||m.userData.wardrobeSlot!=='bottoms')continue;
   const p=m.geometry.attributes.position,cut=m.geometry.userData.cut156;
   const width=p.count===570?15:p.count===1458?27:/^(Pennant|Prayer_slip)/.test(m.name)?4:0;
   if(!width)continue;
   if(!cut||walls[m.name])throw Error('Invalid cut '+m.name);
   const read=(a,i)=>new V().fromBufferAttribute(a,i);
   cuts[m.name]??={width,part:m.userData.studyPart,indices:Array.from(m.geometry.index.array),rest:Array.from({length:p.count},(_,i)=>read(cut,i).toArray())};
   pins[m.name]=Array.from({length:width},(_,i)=>m.boneTransform(i,read(cut,i)).applyMatrix4(m.matrixWorld).toArray());
   walls[m.name]=Array.from({length:p.count},(_,i)=>m.boneTransform(i,read(p,i)).applyMatrix4(m.matrixWorld).toArray());
  }
  const pictures=[shot('straight'),shot('left')];
  try{isolate=true;pictures.push(shot('straight'),shot('left'))}finally{isolate=false}
  const hits=contacts(v.meshes.filter(q=>Object.hasOwn(walls,q.mesh.name)));
  results.push({j,walls,pins,pictures,hits});
 }
 return {summary:steps,cuts,results};
})([0,0,true])'''.replace('CLIP',json.dumps(clip)).replace('STEPS',json.dumps(steps))
    if probe:
        js=js.replace('const root=surface();','const root=surface();contacts.skin={tri:tri.map(e=>e.t),p:Object.fromEntries([...arms].map(([i,v])=>[i,v.toArray()]))};').replace('results.push({j,walls,','results.push({j,skin:contacts.skin,walls,')
    if trace:
        assert probe
        js=js.replace("v.clone.updateMatrixWorld(true);window.fitFrame(v,t);","window.record308=steps.includes(j);v.clone.updateMatrixWorld(true);window.fitFrame(v,t);").replace("skin:contacts.skin,","skin:contacts.skin,yarns:window.yarns308,")
    dest=folder/'lower289'/clip
    with TemporaryDirectory(dir=folder) as tmp:
        d=Path(tmp)
        (d/'surface.js').write_text(js)
        (d/'capture.cjs').write_text(runner)
        subprocess.run(['node',d/'capture.cjs','detail'],env={**os.environ,'OUT':'sample','FAST':'1'},check=True,timeout=600)
        sample=d/'sample'
        served=json.loads((sample/'served.json').read_bytes())
        assert served['studio.js']==digest(folder/'studio.js')
        assert served['amemori_sumiha-astra_fit.glb']==digest(folder.parent/'rain82drape155/amemori_sumiha.glb')
        assert json.loads((sample/'mount.json').read_bytes())==json.loads((reference/'challenge/mount.json').read_bytes())
        data=json.loads((sample/'result.json').read_bytes())
        assert data['summary']==list(steps)
        if probe:
            assert all(s['skin']['tri'] and s['skin']['p'] for s in data['results'])
            return data
        dest.mkdir(exist_ok=True,parents=True)
        for s in data['results']:
            for i,img in enumerate(s.pop('pictures')):
                (dest/f"{s['j']}_{i}.jpg").write_bytes(base64.b64decode(img.split(',')[1],validate=True))
        data['served']=served
        import gzip
        (dest/'walls.json.gz').write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode()))
        return data


if __name__=='__main__':capture()
