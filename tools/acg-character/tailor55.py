"""Continuous sleeve relaxation on the loaded Tailor 54 motion grids."""
import sys
import json
import subprocess
import numpy as np
from scipy.ndimage import gaussian_filter1d
import tailor54 as base
from tailor47 import BASE, require, room, stage, windows
from tailor_idle import sha
from resume_tailor import live_digest

ROOT = BASE/'tailor55b-room'
PORT = 18413
SPAN = (2,2,41,57,3)
J,C = np.mgrid[:41,:57]


def ramp(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)


def norm(x):
    return np.linalg.norm(x,axis=-1,keepdims=True)


def unit(x):
    return x/np.maximum(norm(x),1e-8)


def relax(x,cut):
    # Use the same gravity and periodic acceleration targets as 54. Spread
    # their load through the arm tube and free panel before limiting strain.
    active=ramp(5,17,C)*ramp(0,5,J)*ramp(40,30,J)
    load=active[...,None]
    def smooth(a,depth,width):
        b=gaussian_filter1d(a,depth,axis=-3,mode='nearest')
        return gaussian_filter1d(b,width,axis=-2,mode='nearest')
    target=smooth(x,3.25,1.65)
    # Keep room for the wrist while unfolding compressed rows. Opposite
    # faces share the centreline but retain their own rest separation.
    span=target-target[:,:,::-1]
    opening=norm(cut-cut[:,:,::-1])
    allowance=np.maximum(0,opening-norm(span))*.5
    target+=unit(span)*(allowance+.005)*ramp(25,11,J)[...,None]
    a=x+(target-x)*load
    anchor=a.copy()
    edges=[]
    for axis in (-3,-2):
        s=[slice(None)]*a.ndim
        s[axis]=slice(None,-1)
        t=s.copy()
        t[axis]=slice(1,None)
        i,k=tuple(s),tuple(t)
        edges.append((i,k,norm(cut[k]-cut[i])))
    for _ in range(26):
        delta=(anchor-a)*.075
        for i,k,rest in edges:
            d=a[k]-a[i]
            excess=norm(d)-rest
            pull=unit(d)*np.where(excess>0,.24,.065)*excess
            delta[i]+=pull
            delta[k]-=pull
        # Curvature regularization works across the old row-10 boundary.
        a+=load*(delta+.23*(smooth(a,1.15,.65)-a))
    # Distribute lost arc along each rail. Use a smoothed arc gradient so
    # slack returns as broad folds instead of a sharp pleat at one stitch.
    goal=norm(np.diff(cut[...,10:,:,:],axis=-3)).sum(axis=-3,keepdims=True)
    # The 54 facing uses two distinct calibrated rim lengths.
    rim=norm(np.diff(x[...,10:,-1:,:],axis=-3)).sum(axis=-3,keepdims=True)
    goal=goal+(rim-goal[...,-1:,:])*ramp(45,56,C[:1])[...,None]
    mask=(ramp(3,14,J)*ramp(40,32,J)*ramp(6,18,C))[...,None]
    flat=a.copy()
    for _ in range(16):
        d=np.diff(a[...,10:,:,:],axis=-3)
        t=unit(d)
        grad=np.zeros_like(a)
        grad[...,10:40,:,:]-=t
        grad[...,11:41,:,:]+=t
        flow=smooth(grad,2.45,1.7)*mask
        den=(flow*grad).sum(axis=(-3,-1),keepdims=True)
        gap=goal-norm(d).sum(axis=-3,keepdims=True)
        shift=np.clip(gap/np.maximum(.01,den),-.035,.035)
        a+=flow*gaussian_filter1d(shift,1.2,axis=-2)
    # Keep the longitudinal force from concentrating on the first
    # measured rail. Relax both sides of the old tube boundary together.
    ease=(ramp(1,6,J)*ramp(22,14,J)*ramp(6,18,C)*ramp(56,49,C))[...,None]
    def distribute(grid):
        relaxed=grid+(smooth(grid,2.2,1.35)-grid)*ease
        across=relaxed-relaxed[:,:,::-1]
        spread=np.maximum(0,norm(grid-grid[:,:,::-1])-norm(across))
        return relaxed+unit(across)*spread*ease*.45
    a=distribute(a)
    flat=distribute(flat)
    # Match the integrated area of each moving sleeve without moving the
    # shared hem, shoulder, crown or lip. Share a coefficient across faces.
    original=area(x)
    def blend(f):
        return a+(flat-a)*f*(1-ramp(42,56,C))[...,None]
    lo=np.zeros_like(original)
    hi=np.ones_like(original)
    for _ in range(12):
        mid=(lo+hi)*.5
        large=area(blend(mid))>original
        lo=np.where(large,mid,lo)
        hi=np.where(large,hi,mid)
    return blend(mid).astype('<f4')


def area(a):
    p=a[...,10:,:,:]
    u,v,w,z=p[...,:-1,:-1,:],p[...,1:,:-1,:],p[...,:-1,1:,:],p[...,1:,1:,:]
    return (norm(np.cross(v-u,w-u))+norm(np.cross(z-w,z-v))).sum(axis=(-4,-3,-2,-1),keepdims=True)*.5


def stats(a):
    d=unit(np.diff(a,axis=-3))
    angles=np.degrees(np.arccos(np.clip((d[...,1:,:,:]*d[...,:-1,:,:]).sum(-1),-1,1)))
    p=a[...,10:,:,:]
    lip=norm(np.diff(p[...,-1,:],axis=-2)).sum(axis=-2)
    return np.array([angles[...,8,20:52].mean(),angles[...,5:16,20:52].mean(),
                     angles[...,5:16,52:].mean(),area(a).mean()*1e4,lip.mean()*1000])


def grids():
    for style in base.STYLES:
        cut=np.fromfile(BASE/'tailor53/final'/f'{style}.bin',dtype='<f4',count=np.prod(SPAN)).reshape((1,*SPAN)).astype(float)
        for clip,index in base.CLIPS.items():
            path=base.BAKE/f'amemori_sumiha-{style}-{index}.bin'
            x=np.fromfile(path,dtype='<f4').reshape((-1,*SPAN)).astype(float)
            y=relax(x,cut)
            require(np.isfinite(y).all() and np.array_equal(y[:,:,:,[0,40]],x[:,:,:,[0,40]]),'Seam drift')
            print(style,clip,stats(x).round(2),stats(y).round(2),flush=True)
            yield f'{clip}-{style}.bin',y


def build():
    files=base.player()
    src=files['studio.js'].decode().replace('\r\n','\n')
    # The separate axial binding already enforces opening direction. The
    # old straightening of just rows 0..9 introduced a step at row 10.
    old="if((sleeveCycle47.has(view)||view.clip?.name==='chr_idle')&&Math.floor(i%sheet/stride)>=10)continue;"
    require(src.count(old)==1,'Facing hook')
    src=src.replace(old,"if(sleeveCycle47.has(view)&&view.clip.name!==sleeveCycle47.name)continue;"+old)
    files['studio.js']=windows(src.replace('\u670d\u88dd\u5019\u9078 54','\u670d\u88dd\u5019\u9078 55'))
    stage(files,ROOT,PORT)
    for name,data in grids():
        data.tofile(ROOT/name)


def serve():
    with room(ROOT) as server:
        for file in ('original.json','original.bin','alternate.bin'):
            server.room_overrides['/'+file]=BASE/'tailor53/final'/file
        for clip,index in base.CLIPS.items():
            for style in base.STYLES:
                file=f'{clip}-{style}.bin'
                require((ROOT/file).stat().st_size==(base.BAKE/f'amemori_sumiha-{style}-{index}.bin').stat().st_size,file)
                server.room_overrides['/'+file]=ROOT/file
        server.serve_forever()


def probe_source():
    probe=base.probe_source()
    contact=(base.WORK/'audit.js').read_text(encoding='utf8').split('function measureSleeves')[0]
    # Only examine triangles whose Y interval touches the current bin.
    contact=contact.replace('  for(const f of c.faces){',"""
  const bins=new Map();
  for(const g of near){
   for(let j=Math.floor(g.box.min.y*100);j<=Math.floor(g.box.max.y*100);j++){
    if(!bins.has(j))bins.set(j,[]);
    bins.get(j).push(g);
   }
  }
  for(const f of c.faces){
   const candidates=new Set();
   for(let j=Math.floor(f.box.min.y*100);j<=Math.floor(f.box.max.y*100);j++)
    for(const g of bins.get(j)||[])candidates.add(g);
""").replace('for(const g of near){if(g.box.min.y>f.box.max.y)break;', 'for(const g of candidates){')
    probe=probe.replace('data.push({side:q.key, width,', """
        const turn=[];
        for(let j=5;j<=18;j++){
            let sum=0;
            for(let c=20;c<52;c++){
                const i=j*57+c,mid=point(i);
                sum+=point(i+57).sub(mid).angleTo(mid.sub(point(i-57)))*180/Math.PI;
            }
            turn.push(sum/32);
        }
        const edgeLength=(start,stride,count)=>{
            let arc=0;
            for(let i=0;i<count;i++,start+=stride)arc+=point(start).distanceTo(point(start+stride));
            return arc;
        };
        data.push({side:q.key,width,turn,hem:edgeLength(2280,1,56),rim:edgeLength(626,57,30),""")
    probe=probe.replace('    const data = [];',contact+"""
    const body=view.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
    const hits=frame%1===0?['body','hand','outfit'].map(scope=>intersections(view,body,scope).results):null;
    const data = [];""").replace('angle, data};','angle, data,hits};')
    probe=probe.replace('motion==="run"?4:Math.floor(count/4),count/2',
                        '...Array.from({length:5},(_,i)=>(i+1)*Math.ceil(count/6))')
    probe=probe.replace('frame%1===0?', 'frame%1===0 && !window.remount55?')
    probe=probe.replace('const args=JSON.stringify', "await read('window.remount55='+String(report.length%24>=16)); const args=JSON.stringify")
    probe=probe.replace('report.length%15<10','report.length%24<16 && [0,.5,4,12,count-.5].includes(i)')
    return probe


def inspect():
    for route in ['studio.js','amemori_sumiha-astra_fit.glb']+[f'{c}-{s}.bin' for c in base.CLIPS for s in base.STYLES]:
        require(live_digest(route,PORT)==sha(ROOT/route.replace('-astra_fit','')),route)
    require(not (ROOT/'live.json').exists(),'Keep completed review evidence')
    probe=probe_source()
    path=ROOT/'review.cjs'
    path.write_text(probe,encoding='utf8')
    url=(f'http://127.0.0.1:{PORT}/character-skill-demo.html?character=chr_protagonist_amemori_sumiha'
         '&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk')
    subprocess.run(['node',path,url,ROOT/'live.json',json.dumps(dict(walk=32,run=22,idle=16))],check=True,timeout=360)



def report():
    live=ROOT/'live.json'
    rows=json.loads(live.read_bytes()) if live.exists() else []
    if rows:
        require(len(rows)==72 and max(row['angle'] for row in rows)<.01,'Room sample count or lip')
    for clip,index in base.CLIPS.items():
        for style in base.STYLES:
            path=base.BAKE/f'amemori_sumiha-{style}-{index}.bin'
            x=np.fromfile(path,dtype='<f4').reshape((-1,*SPAN))
            y=np.fromfile(ROOT/f'{clip}-{style}.bin',dtype='<f4').reshape(x.shape)
            require(np.array_equal(x[:,:,:,[0,40]],y[:,:,:,[0,40]]),'Moved crown or hem')
            require(np.isfinite(y).all(),'Nonfinite grid')
            deviation=np.max(abs(area(y)/area(x)-1))
            require(deviation<.001,'Area drift')
            print(clip,style,'max area %',round(float(deviation*100),4))
            for a in (x,y):
                d=unit(np.diff(a,axis=-3))
                angles=np.degrees(np.arccos(np.clip((d[...,1:,:,:]*d[...,:-1,:,:]).sum(-1),-1,1)))
                turns=angles[...,4:18,20:52]
                means=turns.mean((0,1,2,4))
                print('row 9, band mean, peak row mean, % over 90',np.round([means[4],means.mean(),means.max(),100*(turns>90).mean()],2))
            if not rows:
                continue
            samples=[r for r in rows if r['style']==style and r['clip']==clip[4:]]
            require(len(samples)==(16 if style=='original' else 8),'Remount')
            checks=[r for r in samples if r['hits'] is not None]
            require(len(checks)==6,'Contact coverage')
            print('crossings',[[r['i'] for r in checks if r['hits'][i]] for i in range(3)])
            panels=[p for r in samples for p in r['data']]
            turns=np.array([p['turn'] for p in panels])
            print('live mean,peak row',turns.mean().round(2),turns.mean(0).max().round(2))
            for field in ('hem','rim','width'):
                mm=np.array([p[field] for p in panels])*1000
                print(field,mm.min().round(2),mm.max().round(2))
            if style=='original':
                for a,b in zip(samples[:8],samples[8:],strict=True):
                    for u,v in zip(a['data'],b['data'],strict=True):
                        require(np.allclose(u['height'],v['height'],atol=1e-6),'Remount drift')


if __name__=='__main__':
    if sys.argv[1]=='build':
        build()
        serve()
    elif sys.argv[1]=='serve':
        serve()
    elif sys.argv[1]=='inspect':
        inspect()
    elif sys.argv[1]=='report':
        report()
