"""Contact-aware continuous Amemori sleeve study on the 55b arm tracks."""
import json,sys,subprocess,tempfile
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter, gaussian_filter, map_coordinates, gaussian_filter1d
from tailor55 import ROOT as REF, SPAN, J,C,norm,unit,ramp,area,base,stats
from tailor47 import BASE,SOURCE,room,windows,stage,require
from tailor_idle import sha
from resume_tailor import live_digest

ROOT=BASE/'tailor56g-room'
PORT=18420
CACHE=BASE/'tailor56'
CLIPS={'run':22,'idle':16,'walk':32}


def prepare():
    # Compress mounted garment samples into a side-specific lateral envelope.
    CACHE.mkdir(exist_ok=False)
    for line in (REF/'cloud56.jsonl').open():
        row=json.loads(line)
        cloud=np.array(row['cloud'])
        skirt=cloud[cloud[:,0]==0,1:]
        surfaces=[]
        for sign in [-1,1]:
            grid=np.zeros((65,101),dtype=float)
            x,y,z=skirt.T
            h=np.rint(y/8+24).astype(int)
            k=np.rint(z/8+50).astype(int)
            np.maximum.at(grid,(h,k),x*sign)
            surfaces.append(gaussian_filter(maximum_filter(grid,3),.9))
        np.savez(CACHE/f"{row['motion']}-{row['style']}-{row['frame']}.npz",
                 surfaces=surfaces,center=row['center'],bones=[q[2:] for q in row['arms']],
                 upper=[q[0] for q in row['arms']])


def smooth(v,sigma):
    return gaussian_filter(v,(0,0,sigma,sigma,0),mode='nearest')


def solve(x,frame,motion):
    hip=frame['center']
    upper=frame['upper'].reshape(2,4,4)
    rot=upper[:,:3,:3]
    trans=(upper[:,3,:3]-hip)[:,None,None,None,:]
    start=np.einsum('afijc,acd->afijd',x,rot)+trans
    p=start.copy()
    bones=frame['bones']-hip
    load=(ramp(5,10,C)*ramp(0,10,J))[...,None]
    a,b,c=(bones[:,i,None,None,None,:] for i in range(3))
    running=motion=='run'
    # Feed compressed elbow folds down the free panel. Both sides of
    # the sleeve receive a common lift away from the crease.
    if running:
        p[...,1]-=.018*ramp(1,15,J)*ramp(40,23,J)*ramp(8,24,C)*ramp(53,38,C)
    else:
        p[...,2]-=.014*ramp(2,20,J)*ramp(7,22,C)*ramp(56,41,C)
    # Keep each face on the hanging side of the elbow plane. Pushing
    # individual points to their nearest side can put a triangle through
    # the entire forearm even though all its corners are outside.
    plane=unit(np.cross(a-b,c-b))*np.array([1,-1])[:,None,None,None,None]
    def barrier():
        signed=((p-b)*plane).sum(-1,keepdims=True)
        flat=p-signed*plane
        def distance(u,v):
            d=v-u
            return norm(flat-u-d*np.clip(((flat-u)*d).sum(-1,keepdims=True)/(d*d).sum(-1,keepdims=True),0,1))
        span=np.minimum(distance(a,b),distance(b,c+.15*(c-b)))
        margin=np.array([[.049,.039],[.039,.049]])[:,:,None,None,None]
        shift=np.maximum(0,margin-signed)*ramp(.084,.031,span)
        return plane*shift
    guide=p.copy()
    def arm(u,v,r0,r1):
        d=v-u
        t=np.clip(((p-u)*d).sum(-1,keepdims=True)/(d*d).sum(-1,keepdims=True),0,1)
        offset=p-u-t*d
        initial=start-u-np.clip(((start-u)*d).sum(-1,keepdims=True)/(d*d).sum(-1,keepdims=True),0,1)*d
        normal=unit(initial)
        limit=np.minimum(norm(initial),r0+(r1-r0)*t)
        gap=np.maximum(0,limit-(offset*normal).sum(-1,keepdims=True))
        return normal*gap
    def contact():
        if running:return barrier()
        correction=arm(a,b,.044,.041)+arm(b,c+.34*(c-b),.043,.047)
        for i,side in enumerate([-1,1]):
            q=p[i]
            bound=map_coordinates(frame['surfaces'][i],
                  [q[...,1]*125+24,q[...,2]*125+50],order=1,mode='constant')*.001
            gap=np.maximum(0,bound+.009-side*q[...,0])
            proposal=np.zeros_like(q)
            proposal[...,0]=side*gap
            # Slide past the wrist along the tangent of the sleeve.
            d=c[i]-b[i]
            rel=start[i]-b[i]
            radial=rel-np.clip((rel*d).sum(-1,keepdims=True)/(d*d).sum(-1,keepdims=True),0,1.4)*d
            n=unit(radial)
            into=np.minimum(0,(proposal*n).sum(-1,keepdims=True))
            proposal-=n*into*ramp(.125,.064,norm(radial))
            correction[i]+=proposal*.52
        return correction
    # Diffuse pressure through adjacent stitches. Keep the two sewn
    # edges coincident and the upper-arm attachment undisturbed.
    def arc(rail,goal,free):
        d=np.diff(rail,axis=1)
        t=unit(d)
        grad=np.zeros_like(rail)
        grad[:,:-1]-=t
        grad[:,1:]+=t
        flow=gaussian_filter1d(grad,1.1,axis=1)*free[None,:,None]
        den=(grad*flow).sum((1,2),keepdims=True)
        shift=(goal-norm(d).sum(axis=1,keepdims=True))/np.maximum(den,.01)
        return flow*np.clip(shift,-.018,.018)

    hem=norm(np.diff(start[:,0,40],axis=1)).sum(1,keepdims=True)
    rim=norm(np.diff(start[:,:,10:,56],axis=2)).sum(2,keepdims=True).reshape(4,1,1)
    width=norm(np.diff(start[:,:,30],axis=2)).sum(2,keepdims=True).reshape(4,1,1)
    hmask=ramp(5,14,C[0])*ramp(56,49,C[0])
    vmask=ramp(0,6,J[:31,0])*ramp(30,24,J[:31,0])
    for step in range(26):
        push=contact()
        bias=smooth(push,2.6 if step<7 else 1.25)
        factor=1 if step<16 else .4 if step<21 else 0
        p+=factor*load*(.48*push+.68*bias+.24*(smooth(p-start,1.12)-(p-start))+.035*(guide-p))
        p[:,:,40]=p[:,:,40].mean(axis=1,keepdims=True)
        if step>=5:
            delta=arc(p[:,0,40],hem,hmask)
            p+=delta[:,None,None]*ramp(30,40,J)[...,None]
            delta=arc(p[:,:,30].reshape(4,57,3),width,hmask)
            p+=delta.reshape(2,2,1,57,3)*(ramp(18,30,J)*ramp(40,30,J))[...,None]
            delta=arc(p[:,:,10:,56].reshape(4,31,3),rim,vmask)
            p[:,:,10:]+=delta.reshape(2,2,31,1,3)*ramp(42,56,C[10:])[...,None]
    if not running:
        for _ in range(4):
            push=arm(b,c+.42*(c-b),.044,.051)
            p+=load*(.7*push+.45*smooth(push,1.35))
            p[:,:,40]=p[:,:,40].mean(axis=1,keepdims=True)
    if running:
        for _ in range(3):
            push=barrier()
            p+=load*(.84*push+.25*smooth(push,1.4))
            p[:,:,40]=p[:,:,40].mean(axis=1,keepdims=True)
        # Protect the crown and preserve the unblocked mouth of the sleeve.
        # Retain the hem motion where the elbow does not load it.
        w=ramp(2,11,J)*ramp(40,33,J)*ramp(6,17,C)
        p=start+(p-start)*w[...,None]
        # Unroll the bundle below the bent elbow over a wider material band.
        release=(ramp(3,14,J)*ramp(38,25,J)*ramp(9,21,C)*ramp(52,39,C))[...,None]
        p+=release*(smooth(p,1.9)-p)
        p[...,1]-=.024*release[...,0]
        p+=barrier()*release
    result=np.einsum('afijd,acd->afijc',p-trans,rot)
    return x+(result-x)*ramp(5,6,C)[...,None]


def bake(motion,style):
    x=np.fromfile(REF/f'chr_{motion}-{style}.bin','<f4').reshape(-1,*SPAN).astype(float)
    y=[]
    for i,frame in enumerate(x):
        with np.load(CACHE/f'{motion}-{style}-{i}.npz') as data:
            y.append(solve(frame,data,motion))
    y=np.stack(y)
    if motion=='run':
        # Keep area recovery from pulling the drape back into the forearm.
        guard=[]
        for i in range(len(x)):
            with np.load(CACHE/f'{motion}-{style}-{i}.npz') as data:
                a,b,c=data['bones'].transpose(1,0,2)
                rot=data['upper'].reshape(2,4,4)[:,:3,:3]
                n=unit(np.cross(a-b,c-b))*np.array([[1],[-1]])
                guard.append(np.einsum('aj,akj->ak',n,rot))
        guard=np.array(guard)[:,:,None,None,None,:]
    # Redistribute excess area through the grain away from the attachment,
    # elbow, tape, hem and the two conserved cross sections.
    mask=(ramp(6,19,C)*ramp(52,42,C)*ramp(10,20,J)*ramp(40,34,J)*ramp(0,5,np.abs(J-30)))[...,None]
    goal=area(x)
    for _ in range(12):
        grad=np.zeros_like(y)
        for offsets in (((0,0),(1,0),(0,1)),((1,1),(0,1),(1,0))):
            slices=[(...,slice(10+j,40+j),slice(k,56+k),slice(None)) for j,k in offsets]
            a,b,c=[y[i] for i in slices]
            n=unit(np.cross(b-a,c-a))*.5
            for i,d in zip(slices,(b-c,c-a,a-b)):
                grad[i]+=np.cross(d,n)
        flow=gaussian_filter(grad,(0,0,0,1.55,1.55,0))*mask
        if motion=='run':
            flow-=guard*np.minimum(0,(flow*guard).sum(-1,keepdims=True))*(goal>area(y))
        den=(grad*flow).sum((-4,-3,-2,-1),keepdims=True)
        y+=flow*np.clip((goal-area(y))/np.maximum(den,1e-7),-.48,.48)
    print(motion,style,stats(y).round(2),'area ratio',np.percentile(area(y)/area(x),[0,50,100]).round(2),
          'hem range',np.percentile(norm(np.diff(y[:,:,:,40],axis=-2)).sum(-2),[0,50,100]).round(3),flush=True)
    y.astype('<f4').tofile(CACHE/f'chr_{motion}-{style}.bin')



def build():
    files=base.player()
    src=(REF/'studio.js').read_text(encoding='utf8')
    needle='\n }\n function play(){'
    require(src.count(needle)==1,'Player hook changed')
    src=src.replace(needle,'\n  if(grids!==data)tension56(grid,dst,offset,next,u,span);'+needle)
    src=src.replace('\u670d\u88dd\u5019\u9078 55','\u670d\u88dd\u5019\u9078 56')+'\n'+(SOURCE/'tension56.js').read_text(encoding='utf8')
    src=src.replace(' const sleeveFinishes=[];', ' const sleeveFinishes=[];const press56=role==="amemori_sumiha"?skirt56(view,meshes,parts,cleanup):null;')
    src=src.replace('for(const f of sleeveFinishes)f()', 'for(const f of sleeveFinishes)f();press56?.()')
    src+='\n'+(SOURCE/'skirt56.js').read_text(encoding='utf8')
    files['studio.js']=windows(src)
    for motion in CLIPS:
        for style in base.STYLES:
            name=f'chr_{motion}-{style}.bin'
            files[name]=(CACHE/name).read_bytes()
    stage(files,ROOT,PORT)


def serve():
    with room(ROOT) as server:
        for file in ('original.json','original.bin','alternate.bin'):
            server.room_overrides['/'+file]=BASE/'tailor53/final'/file
        for motion,count in CLIPS.items():
            for style in base.STYLES:
                file=f'chr_{motion}-{style}.bin'
                require((ROOT/file).stat().st_size==count*np.prod(SPAN)*4,file)
                server.room_overrides['/'+file]=ROOT/file
        server.serve_forever()


def routes():
    files = {"studio.js": ROOT / "studio.js", "amemori_sumiha-astra_fit.glb": ROOT / "amemori_sumiha.glb"}
    for name in ("original.json", "original.bin", "alternate.bin"):
        files[name] = BASE / "tailor53/final" / name
    for clip in CLIPS:
        for style in base.STYLES:
            name = f"chr_{clip}-{style}.bin"
            files[name] = ROOT / name
    return files


def make_probe(quick=False):
    # Replay the exact pinned probe. Keep smoke screens separate from full evidence.
    src=(ROOT/'review.cjs').read_text(encoding='utf8')
    if quick:
        src=src.replace("['original','alternate','original']","['original']")
        src=src.replace('...Array.from({length:5},(_,i)=>(i+1)*Math.ceil(count/6))','...(motion==="run"?[4,12,16]:motion==="walk"?[12,18]:[])')
    return src


def inspect(quick=False, run_only=False):
    from verify_sleeve56 import verify
    verify(live=True)
    src=make_probe(quick)
    folder=Path(tempfile.mkdtemp(prefix='tailor56-review-',dir=BASE))
    print(f'Fresh capture: {folder}',flush=True)
    (folder/'served.json').write_text(json.dumps({k:sha(v) for k,v in routes().items()},indent=2),encoding='utf8')
    dest=folder/('quick.json' if quick else 'run.json' if run_only else 'live.json')
    path=folder/'review.cjs'
    path.write_text(src,encoding='utf8')
    url=(f'http://127.0.0.1:{PORT}/character-skill-demo.html?character=chr_protagonist_amemori_sumiha'
         '&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk')
    subprocess.run(['node',path,url,dest,json.dumps({"run":22} if run_only else CLIPS)],check=True,timeout=460)
    if quick or run_only:
        validate_capture(json.loads(dest.read_bytes()),quick=quick,run_only=run_only)
    else:
        report(dest)



def validate_capture(rows,quick=False,run_only=False):
    """Check the exact 56g sample plan, including half steps on either side of wrap."""
    expected=[]
    for clip,count in CLIPS.items():
        if run_only and clip!='run':
            continue
        step=(count+5)//6
        frames=[0,.5,*(i*step for i in range(1,6)),count-.5]
        if quick:
            frames=[0,.5,*{'run':[4,12,16],'walk':[12,18],'idle':[]}[clip],count-.5]
        for mount,style in enumerate(('original',) if quick else (*base.STYLES,'original')):
            expected.extend((clip,style,i,mount) for i in frames)
    require(len(rows)==len(expected),'Incomplete player review')
    for row,(clip,style,i,mount) in zip(rows,expected,strict=True):
        label=f'{clip} {style} {i}'
        require((row['clip'],row['style'],row['i'])==(clip,style,i),'Sample order: '+label)
        rate=8 if clip=='idle' else 30
        require(abs(row['time']-i/rate)<1e-6,'Clock: '+label)
        require(0<=row['angle']<.01,'Lip: '+label)
        require([q['side'] for q in row['data']]==['Right','Right','Left','Left'],'Panels: '+label)
        for q in row['data']:
            for name,size in [('turn',14),('height',51),('band',4),('bandY',4),('bandZ',4)]:
                require(len(q[name])==size and np.isfinite(q[name]).all(),f'{label} {name}')
            for field in ('hem','width','rim'):
                require(0<q[field]<float('inf'),f'{label} {field}')
        hits=row['hits']
        if mount==2:
            require(hits is None,'Unexpected remount scope: '+label)
        else:
            require(hits==[{}, {}, {}],f'{label} missing scope or crossing: {hits}')


def report(capture=ROOT/'live.json'):
    rows=json.loads(capture.read_bytes())
    validate_capture(rows)
    for motion,count in CLIPS.items():
        for style in base.STYLES:
            group=[r for r in rows if r['clip']==motion and r['style']==style]
            checks=[r for r in group if r['hits'] is not None]
            require(len(checks)==8 and len(group)==(16 if style=='original' else 8),'Sample coverage')
            if style=='original':
                for a,b in zip(group[:8],group[8:],strict=True):
                    require(a['i']==b['i'],'Clock mismatch')
                    for u,v in zip(a['data'],b['data'],strict=True):
                        require(np.allclose(u['height'],v['height'],atol=1e-6),'Hem remount drift')
            data=[q for r in checks for q in r['data']]
            require(len(data)==32,'Face coverage')
            print(motion,style,len(checks),'clean sampled poses')
            for field in ['hem','rim','width']:
                values=np.array([q[field] for q in data])*1000
                print(field,'mm',np.round([values.min(),values.max()],2))
            print('mean turn',np.mean([q['turn'] for q in data]).round(2))
            name=f'chr_{motion}-{style}.bin'
            x,y=[np.fromfile(folder/name,'<f4').reshape(count,*SPAN) for folder in (REF,ROOT)]
            require(np.isfinite(y).all() and np.allclose(y[:,:,0,[0,40]],y[:,:,1,[0,40]],rtol=0,atol=1e-6),'Crown or hem')
            print('area change %',np.round(np.percentile(100*(area(y)/area(x)-1),[0,50,100]),2))
    subprocess.run(['node',SOURCE/'check_tension56.cjs',ROOT],check=True)


if __name__=='__main__':
    mode=sys.argv[1]
    require(mode in ('prepare','report','serve','build','player','quick','inspect','run'),'Unknown action')
    if mode=='report':report()
    if mode=='prepare':prepare()
    if mode=='build':
        require(not ROOT.exists(),'Use a fresh build destination')
        for style in base.STYLES:
            for motion in CLIPS:bake(motion,style)
        build()
    if mode=='player':build()
    if mode in ('serve','build','player'):serve()
    if mode in ('quick','inspect','run'):inspect(mode=='quick',mode=='run')
