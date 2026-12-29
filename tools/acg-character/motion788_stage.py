"""785 player sibling. No substitution of old motion channels."""
import sys,json,struct,os
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion785_stage as p
from motion785_stage import m,ENTRY
from motion787_body import OUT as BODY,SPEC,OLD
from motion466_stage import detail
REV=int(os.environ.get("AMEMORI_STUDY","788"))
assert REV in (788,790)
BODY=BODY.with_name(f"motion{REV-1}")
OUT=BODY.with_name(f"motion{REV}")
STAGE=p.STAGE.with_name(f"motion{REV}")
PORT=19600+REV-788
URL=f'http://127.0.0.1:{PORT}'
META=STAGE/f'{REV}.json'
TITLE=f'{REV} · 雨森 大劍、大槌與雙劍'
def read(file):return json.loads(file.read_bytes())
def write(file,x):file.write_text(json.dumps(x,indent=1,ensure_ascii=False,allow_nan=False),encoding='utf8')
def build():
 meta=read(p.META)
 m.room.verify(p.STAGE,True,meta,p.URL,ENTRY)
 assert meta['inputs']['studio.js']==read(OLD/'manifest.json')['player']
 assert m.digest(OLD/'Amemori-428-motions.glb')==read(OLD/'manifest.json')['sha256']
 OUT.mkdir(exist_ok=True)
 raw,d,a=m.read(p.STAGE/m.MODEL)
 binary=bytearray(raw[28+struct.unpack_from('<I',raw,12)[0]:])
 js=(p.STAGE/'studio.js').read_text(encoding='utf8')
 assert js.count(p.TITLE)==2
 js=js.replace(p.TITLE,TITLE)
 trial=[]
 library=read(OLD/'weapon-meshes.json')
 for tag in (499,510,582,601,613,618):
    marker='const props'+str(tag)+'='
    i=js.index(marker)+len(marker)
    group,z=json.JSONDecoder().raw_decode(js[i:])
    if tag==601:group['parts']['blade']=library['499/sword']
    for k,obj in group['tracks'].items():
        if k not in SPEC:continue
        kind,n,e=SPEC[k]
        metrics=read(BODY/(k+'.metrics.json'))
        assert metrics['peak'][1]<9 and max(metrics[s][4] for s in ('Left','Right'))<.1,k
        q=dict(np.load(BODY/(k+'.npz')))
        changes=m.patch(d,a,binary,k,q)
        if kind=='dual':
            for field in ['mount','left_mount']:obj[field]=q[field].T.ravel().tolist()
        else:
            count=len(obj['pose'])
            loc=m.sample(q['time'],q['origin'],count)
            rot=m.sample(q['time'],R.from_matrix(q['rotation']).as_quat(),count,True)
            obj['pose']=np.c_[loc,m.continuous(rot)].tolist()
            mesh='499/sword' if kind=='sword' else '510/hammer'
            assert tag==582 or group['parts'][obj['held']]==library[mesh],k
        trial.append(dict(clip=k,trial=True,design=REV-1,camera=tag,event=e,held=obj['held'],source=m.digest(BODY/(k+'.npz')),updated=changes))
    js=js[:i]+json.dumps(group,separators=(',',':'))+js[i+z:]
 assert len(trial)==17 and {r['clip'] for r in trial}==set(SPEC)
 m.assemble(p,STAGE,OUT,META,PORT,meta,m.encode(d,binary),js.encode(),[],replacements=list(SPEC),compact=True)
 write(OUT/'trial.json',trial)
def check(args):
 m.room.verify(STAGE,True,read(META),URL,ENTRY)
 _,d,a=m.read(STAGE/m.MODEL)
 for row in read(OUT/'trial.json'):
    k=row['clip']
    if args and k not in args:continue
    assert m.digest(BODY/(k+'.npz'))==row['source']
    kind,n,event=SPEC[k]
    ev=event or n//2
    picks=sorted({0,round(ev*.5),ev-2,ev,ev+2,ev+round((n-ev)*.28),int(n*.83),n-1})
    def camera(js):
        return detail(js,str(row['camera']),','.join(map(str,picks))).replace('[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]','[.52,.18,3],[-3,.1,.18],[1.7,-.8,1.6],[-1.7,-.8,1.6]').replace('side?.175:1.31','side?.145:1.41').replace("const center=side?at(side+'MiddleProximal'):focus;","const center=side?at(side+'MiddleProximal'):focus.clone();if(!side){center.y+=.18;center.z+=.27}")
    file=OUT/'views'/(k+'.json')
    if not file.exists():
        m.capture(k,root=OUT,stage=STAGE,manifest=META,transform=camera)
    receipt=read(file)
    frames=receipt['frames']
    assert len(frames)==n and ev in receipt['cols'] and receipt['clip']==receipt['entry']==k
    c=next(x for x in d['animations'] if x['name']==k)
    err=m.compare(d,a,c,frames)
    peak=max(float(v.max()) for v in err.values())
    assert len(err)==53 and peak<.01,(k,peak)
    q=dict(np.load(BODY/(k+'.npz')))
    delta=0.
    owners={'right':'','left':'left_'} if kind=='dual' else {row['held']:''}
    assert all(set(f['objects'])==set(owners) for f in frames),k
    for owner,prefix in owners.items():
        point=m.matrix(frames,owner)
        for prop,val in [('origin',point[:,:3,3]),('rotation',point[:,:3,:3])]:
            delta=max(delta,float(abs(val-q[prefix+prop][:-1:4]).max()))
    assert delta<1e-5,(k,delta)
    write(OUT/(k+'.json'),dict(receipt=m.digest(file),peak_deg=peak,tool_delta=delta,frames=n,cols=receipt['cols']))
    print(k,peak,delta,flush=True)
if __name__=='__main__':
 if '--serve' in sys.argv:
    m.room.verify(STAGE,False,read(META),URL,ENTRY)
    m.room.serve(STAGE,read(META),ENTRY)
 elif '--preview' in sys.argv:check(sys.argv[2:])
 else:build()
