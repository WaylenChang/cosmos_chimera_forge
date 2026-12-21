"""Bake the authored locomotion clips with the Tailor 53 sleeve constraints."""
import sys
import json
import subprocess
from resume_tailor import live_digest
from tailor_idle import sha
from tailor47 import BASE, SOURCE, stage, solver, viewer, windows, require, room

WORK = BASE / 'tailor54d'
PLAYER = BASE / 'tailor54-room'


def edit(src, start, end, replacement):
    require(src.count(start) == 1, start)
    a = src.index(start)
    return src[:a] + replacement + src[src.index(end, a + len(start)):]


def prepare():
    files = solver(53)
    js, probe, runner = [files[n].decode().replace('\r\n', '\n')
                         for n in ('studio.js', 'audit.js', 'audit.cjs')]
    js = js.replace("view.clip?.name==='chr_idle'", "window.study46!=null")
    js = js.replace('const inward=out.clone()', '''const drive=window.drive54?.[key] || new V();
   const lag=drive.clone().applyMatrix3(new T.Matrix3().setFromMatrix4(inverse));
   const inward=out.clone()''')
    js = edit(js, '   // Constrain height in world space.', '   function support()', '''
   // A free corner follows the accelerating support more slowly than the
   // upper folds. Preserve the shoulder seam and the double-sided lip.
   const world=upper();
   const mouth=pivot.clone().applyMatrix4(world);
   const length=.205+Math.max(0,.893-cut[2336].y);
   const pivotY=mouth.y-length;
   const shoulder=p[2285].clone().applyMatrix4(world).y;
   const hip=view.bones.get('Hips').getWorldPosition(new V());
   for(let c=6;c<=56;c++){
    const reach=S(9,56,c);
    const k=2280+c;
    const natural=shoulder+(pivotY-shoulder)*S(5,56,c);
    const y=natural+drive.y*reach;
    const dy=p[k].clone().applyMatrix4(world).y-y;

    for(let f=0;f<2;f++)for(let j=11;j<=40-f;j++){
     const a=p[point(f,j*57+c)],depth=(j-10)/30;
     // Sweep behind the fingers when a lowered forearm crowds the skirt.
     a.addScaledVector(back,.079*S(.6,.98,axis.dot(fall))*S(8,24,j)*S(12,40,c));
     a.addScaledVector(fall,(dy+drive.y*reach)*S(15,40,j))
      .addScaledVector(lag,reach*depth**1.5);
    }
   }

''')
    js = edit(js, '    // Project the two faces together.', '    if(pass<87', '')
    js = edit(js, '   // The first fitting sample', '   fixed.forEach', '')
    js = edit(js, '   // Settle onto the plumb line', '   // A free corner', '')
    js = edit(js, '   function support(){', '   support();', '''
   function support(){
    const pos=new V(),radial=new V();
    p.forEach((v,i)=>{
     const c=i%57,j=Math.floor(i%N/57);
     if(c<8||j<8)return;
     pos.copy(v).applyMatrix4(world);
     const gap=window.skirt54(pos)-side*(pos.x-hip.x);
     if(gap>0)v.addScaledVector(out,Math.min(.005,gap)*S(10,24,j)*S(8,18,c));
     // Approximate the wrist and palm by a segment in forearm space.
     radial.subVectors(v,pivot);
     const axial=radial.dot(axis);
     radial.addScaledVector(axis,-Math.max(-.08,Math.min(.20,axial)));
     const r=radial.length(),radius=.054+.012*S(.03,.11,axial);
     if(r<radius && r>1e-7)v.addScaledVector(radial,(radius/r-1)*S(11,23,c));
    });
   }
''')
    js = js.replace('delta[i].addScaledVector(fall,-delta[i].dot(fall));','')
    js = js.replace('if(pass<123)support();','if(pass<75 && pass%4===0)support();')
    js = js.replace('pass<360','pass<150').replace('pass>=142','pass>=95').replace('pass<138','pass<92')
    js = js.replace('if(window.study46==null || !study)restDrape();', 'if(!study)restDrape();')
    probe = edit(probe, "c.name!=='chr_idle'", '  function panels()', """
    !['chr_idle','chr_run','chr_walk'].includes(c.name))throw Error(c.name);
  const tex=[],result={},frames=c.name==='chr_idle'?16:Math.round(D*fps),dt=D/frames;
  asset.outfit.set('pack','off');applyVisibility();
  v.mixer.stopAllAction();v.clip=c;v.id=id;
  v.mixer.clipAction(c).reset().play();
  const pose=i=>{v.mixer.setTime(i*dt);v.clone.updateMatrixWorld(true)};
  window.study46=null;window.drive54=null;
  const paths={Left:[],Right:[]},forces={};
  for(let i=0;i<frames;i++){
   pose(i);window.fitFrame(v,i*dt);
   for(const key in paths)paths[key].push(new V(key==='Left'?.405:-.405,1.323,0)
     .applyMatrix4(v.fabric26.streams.get(key).frame));
  }
  for(const [key,path] of Object.entries(paths)){
   // Centred periodic stencil attenuates key interpolation noise.
   const at=i=>path[(i+frames)%frames];
   const acc=path.map((x,i)=>at(i+2).clone().add(at(i-2)).addScaledVector(x,-2).multiplyScalar(.25/dt**2));
   const lag=new V(),speed=new V();
   forces[key]=[];
   for(let i=0;i<frames*6;i++){
    const a=acc[i%frames];
    const target=new V(-.42*a.x,-.24*a.y,-a.z).multiplyScalar(.008).clampLength(0,.148);
    // The pendulum rises at large excursions, even at constant support height.
    target.y+=(target.x**2+target.z**2)/.56;
    for(let n=0;n<4;n++){
     speed.addScaledVector(target,196*dt/4).addScaledVector(lag,-196*dt/4)
      .multiplyScalar(1-21*dt/4);
     lag.addScaledVector(speed,dt/4);
    }
    forces[key][i%frames]=lag.clone();
   }
  }
  window.study46=1;
""")
    probe = edit(probe, '  result.bones=', '   const data=panels();', '''
  const visible=()=>v.fabric26.parts.filter(q=>q.binding&&q.mesh.visible);
  result.order=visible().map(q=>q.key);
  result.frames=frames;result.paths=paths;result.forces=forces;
  window.bake47=frame=>{
   window.drive54={Left:forces.Left[frame],Right:forces.Right[frame]};
   pose(frame);window.fitFrame(v,frame*dt);v.clone.updateMatrixWorld(true);
''')
    probe = probe.replace('frame,a,fold:', 'frame,fold:').replace('[18,33,48,63,93,123,138,153,185].includes(frame)', 'frame%Math.ceil(frames/6)===0')
    probe = probe.replace('  function panels()', (SOURCE/'skirt54.js').read_text()+'  function panels()')
    probe = probe.replace('pose(frame);window.fitFrame', 'pose(frame);window.skirt54=skirt();window.fitFrame')
    runner = runner.replace("await send('Runtime.enable')", "await send('Runtime.enable');await send('Page.setWebLifecycleState',{state:'active'})")
    runner = runner.replace("['chr_idle']", "['chr_idle','chr_walk','chr_run']").replace('order.length!==1','order.length!==3')
    runner = runner.replace("+'/'+style+'.", "+'/'+key+'.").replace('frame<186','frame<row.frames')
    for name, src in zip(('studio.js','audit.js','audit.cjs'), (js,probe,runner)):
        files[name] = windows(src)
    stage(files, WORK, 18410)


CLIPS = {'chr_idle': 92, 'chr_walk': 137, 'chr_run': 120}
STYLES = ('original', 'alternate')
BAKE = WORK / 'd'


def player():
    files = viewer(54)
    js = files['studio.js'].decode().replace('\r\n','\n')
    js = js.replace('view.clip?.name===sleeveCycle47.name','sleeveCycle47.has(view)')
    js = js.replace("['chr_idle',sleeveCycle47.name].includes(view.clip?.name)", "sleeveCycle47.has(view)||view.clip?.name==='chr_idle'")
    js = js.replace("if(sleeveCycle47.has(view)||view.clip?.name==='chr_idle'&&", "if((sleeveCycle47.has(view)||view.clip?.name==='chr_idle')&&")
    js = js.replace('const data={};\n const ease=', '''const data={};
 const gait=new Map();
 const startup=url.get('gait');
 function has(view){return view.clip?.name===name||gait.has(view.clip?.name)}
 const ease=''')
    js = js.replace('  clip=makeClip(meta.bones);', '''  const entries=await Promise.all(['chr_idle','chr_walk','chr_run'].map(async motion=>{
   const grids={};
   for(const style of styles){
    const buffer=await (await get(motion+'-'+style+'.bin')).arrayBuffer();
    grids[style]=new Float32Array(buffer);
   }
   return [motion,grids];
  }));
  for(const [motion,grids] of entries)gait.set(motion,grids);
  clip=makeClip(meta.bones);
  if(['idle','walk','run'].includes(startup)){
   asset.outfit.set('pack','off');
   state.orbit=false;
   asset.outfit.set('middle','original');
   $('wardrobeSlot').onchange();
   selectLayer('dressed');applyVisibility();
   selectMotion(startup);
   views[0].transition=null;
   $('again').click();
   yaw=0;pitch=0;zoom=1.04;
  }''')
    js = edit(js, '  const grid=data[asset.outfit', '  const offset=(frame*4', '''
  const grids=gait.get(view.clip.name)||data;
  const grid=grids[asset.outfit.get('middle')==='alternate'?'alternate':'original'];
  const count=grid.length/(4*span);
  const time=(view.mixer.existingAction(view.clip).time/view.clip.duration*count)%count;
  const frame=Math.floor(time),u=time-frame;
''')
    js = js.replace('return {apply,name,sync}', 'return {apply,name,sync,has}')
    require(js.count('sleeveCycle47.has(view)')==3, 'Wrong sleeve hooks')
    files['studio.js'] = windows(js)
    return files


def serve():
    files=player()
    if not PLAYER.exists():
        stage(files, PLAYER, 18411)
    for file in ('studio.js','amemori_sumiha.glb'):
        require((PLAYER/file).read_bytes()==files[file], file)
    with room(PLAYER) as server:
        for file in ('original.json','original.bin','alternate.bin'):
            server.room_overrides['/'+file]=BASE/'tailor53/final'/file
        for motion,index in CLIPS.items():
            for style in STYLES:
                path=BAKE/f'amemori_sumiha-{style}-{index}.bin'
                meta=json.loads(path.with_suffix('.json').read_bytes())
                require(meta['clip']==motion and meta['order']==['Right','Right','Left','Left'], str(path))
                require(path.stat().st_size==meta['frames']*4*2337*12, 'Partial '+str(path))
                server.room_overrides[f'/{motion}-{style}.bin']=path
        server.serve_forever()


def probe_source():
    src=(SOURCE/'sample_sleeve.cjs').read_text(encoding='utf8')
    src=src.replace("await send('Page.navigate', {url});", '''await send('Emulation.setDeviceMetricsOverride',{width:1120,height:880,deviceScaleFactor:1,mobile:false});await send('Page.navigate', {url});''')
    src=src.replace("style, frame) {", "style, frame, motion, count) {")
    src=src.replace('clock = frame / 30;', '''
    if(state.motion!==motion)selectMotion(motion);
    views[0].transition=null;
    zoom=1.18;yaw=frame===0?0:frame===.5?1.57:frame===count-.5?3.14:-.75;
    clock=views[0].clip.duration*frame/count;''')
    src=src.replace("view.clip.name !== 'chr_sleeve_cycle'", "view.clip.name !== 'chr_'+motion")
    src=edit(src, '            ready = await read(', '        fs.writeFileSync(destination', """
            ready = await read("typeof sleeveCycle47!=='undefined' && typeof asset!=='undefined' && !!asset && !!views[0]?.clip && sleeveCycle47.has(views[0]) && asset.actualClips.size===159");
        }
        assert(ready,'Gait room mount failed');
        const report=[];
        for(const [motion,count] of Object.entries(JSON.parse(frames))){
            for(const style of ['original','alternate','original']){
                for(const i of [0,.5,Math.floor(count/4),count/2,count-.5]){
                    const args=JSON.stringify([style,i,motion,count]);
                    const row=await read('('+sample.toString()+')(...'+args+')');
                    assert.equal(row.data.length,4);
                    assert(row.angle<.01);
                    if(report.length%15<10){
                        const snap=await send('Page.captureScreenshot',{format:'jpeg',quality:90});
                        fs.writeFileSync(destination+'-'+motion+'-'+style+'-'+i+'.jpg',Buffer.from(snap.data,'base64'));
                    }
                    report.push(row);
                }
                console.log(motion,style,report.length);
            }
        }
""")
    return src.replace('Math.floor(count/4)', 'motion==="run"?4:Math.floor(count/4)')


def capture():
    """Use the existing room sampler for each gait, including wrap and remount."""
    for name in ('studio.js','amemori_sumiha.glb'):
        require(live_digest(name.replace('.glb','-astra_fit.glb'),18411)==sha(PLAYER/name),name)
    for motion,index in CLIPS.items():
        for style in STYLES:
            path=BAKE/f'amemori_sumiha-{style}-{index}.bin'
            require(live_digest(f'{motion}-{style}.bin',18411)==sha(path),str(path))
    dest=PLAYER/'live.json'
    require(not dest.exists(), 'Preserve previous capture')
    src=probe_source()
    file=PLAYER/'gait.cjs'
    file.write_text(src,encoding='utf8')
    url=('http://127.0.0.1:18411/character-skill-demo.html?character=chr_protagonist_amemori_sumiha'
         '&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk')
    counts={k[4:]:json.loads((BAKE/f'amemori_sumiha-original-{v}.json').read_bytes())['frames']
            for k,v in CLIPS.items()}
    subprocess.run(['node',file,url,dest,json.dumps(counts)],check=True,timeout=240)


def report():
    ledgers={}
    for motion,index in CLIPS.items():
        for style in STYLES:
            file=BAKE/f'amemori_sumiha-{style}-{index}.jsonl'
            rows=[json.loads(line) for line in file.read_bytes().splitlines()]
            meta=json.loads(file.with_suffix('.json').read_bytes())
            require([r['frame'] for r in rows]==list(range(meta['frames'])),str(file))
            ledgers[motion[4:],style]=rows
            panels=[p for r in rows for p in r['data']]
            checks=[r['contact'] for r in rows if r['contact']]
            print(style,motion,'contact samples',len(checks),[sum(bool(c[k]) for c in checks) for k in range(3)])
            for field in ('hem','width','rim','tipDrop','rear'):
                vals=[p[field]*1000 for p in panels]
                print(field,round(min(vals),2),round(max(vals),2))
    samples=json.loads((PLAYER/'live.json').read_bytes())
    require(len(samples)==45,'Incomplete playback')
    errors=[]
    for r in samples:
        rows=ledgers[r['clip'],r['style']]
        require(len(r['data'])==4 and 0<=r['angle']<.01,'Missing face or lip drift')
        require(abs(r['time']-r['i']*({'idle':2,'walk':32/30,'run':22/30}[r['clip']])/len(rows))<1e-5,'Clock drift')
        if r['i']%1:continue
        ref=ledgers[r['clip'],r['style']][int(r['i'])]
        for a,b in zip(r['data'],ref['data'],strict=True):
            require(a['side']==b['side'],'Side mismatch')
            for key in ('bandY','bandZ','height','band'):
                errors.extend(abs(x-y) for x,y in zip(a[key],b['heights' if key=='height' else key],strict=True))
    print('Worst live key error mm',max(errors)*1000,'lip degrees',max(r['angle'] for r in samples))
    require(max(errors)<.00002,'Mounted grid differs from bake')


if __name__=='__main__':
    {'prepare':prepare,'serve':serve,'capture':capture,'report':report}[sys.argv[1]]()
