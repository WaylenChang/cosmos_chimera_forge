"""Dense check against mounted triangles on the bare fitting surface."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from motion788_stage import m,STAGE,OUT,BODY,SPEC,read,write
from motion742_check import linear
from motion431_contact import binary
from motion434_screen import fk,skin_mesh
from motion732_skin import regions,hits
from motion445_skin import test
import numpy as np,base64,sys,json
def run(k):
 kind,n,e=SPEC[k]
 q=dict(np.load(BODY/(k+'.npz')))
 nodes,delta=fk(d,a,q)
 row=trial[k]
 tag=row['camera']
 owner=510 if tag==582 else tag
 group=json.JSONDecoder().raw_decode(js.split(f'const props{owner}=')[1])[0]
 weapons={}
 for part,prefix in ([('left','left_'),('right','')] if kind=='dual' else [(row['held'],'')]):
    mesh=group['parts'][part]
    v=np.frombuffer(base64.b64decode(mesh['position']),'<f4').reshape(-1,3).astype(float)
    idx=np.frombuffer(base64.b64decode(mesh['index']),'<u2').reshape(-1,3)
    tri=v[idx]
    weapons[prefix]=np.array_split(tri,int(np.ceil(len(idx)/160)))
    if kind=='dual':print(part, v[np.argmax(v[:,1])],flush=True)
 mats=np.stack([delta[b][:,:3] for b in names],1).transpose(0,1,3,2).reshape(len(q['time']),-1,3)
 gap=[]
 report=dict(body={},weapon={},pair=[],source=row['source'],samples=len(mats),digit_order=digits)
 for i,mat in enumerate(mats):
    v=skin@mat
    found=hits(v,blocks,checks)
    if found:report['body'][i]={k:int(t) for k,t in found.items()}
    dist=np.full(len(digits)+1,1e9)
    blades=[]
    for prefix,parts in weapons.items():
        o,r=q[prefix+'origin'][i],q[prefix+'rotation'][i]
        if kind=='dual':blades.append(np.vstack(parts)@r.T+o)
        local=np.ascontiguousarray((v-o)@r,dtype=float)
        for tri in parts:
            low=tri.min((0,1))-.004
            high=tri.max((0,1))+.004
            rows=np.arange(len(faces))
            for ax in np.argsort(high-low):
                x1=local[:,ax]
                lo=x1>=low[ax];hi=x1<=high[ax]
                j1,j2,j3=faces[rows].T
                rows=rows[(lo[j1]|lo[j2]|lo[j3])&(hi[j1]|hi[j2]|hi[j3])]
            if not len(rows):continue
            val=measure(local,faces[rows],codes[rows],tri,len(dist))
            owned=slice(1,6) if prefix else slice(6,11) if kind=='dual' else slice(1,11)
            dist[owned]=np.minimum(dist[owned],val[owned,0])
            for b in np.flatnonzero(val[:,3]):
                report['weapon'].setdefault(i,[]).append(str(labels[faces[rows[int(val[b,1])],0]]))
    if len(blades)==2 and test(*blades):report['pair'].append(i)
    gap.append(np.sqrt(dist[1:])*1000)
 report['max_mm']=np.max(gap,axis=0).tolist()
 report['min_mm']=np.min(gap,axis=0).tolist()
 print(k,len(gap),len(report['body']),len(report['weapon']),len(report['pair']),round(np.max(gap),4),flush=True)
 write(OUT/(k+'.contact.json'),report)
if __name__=='__main__':
 _,d,a=m.read(STAGE/m.MODEL)
 js=(STAGE/'studio.js').read_text(encoding='utf8')
 names,x,_,_,f,j,w=skin_mesh(d,a)
 faces=np.ascontiguousarray(f,np.int32)
 blocks,checks=regions(names,faces,j,w,x)
 labels=np.asarray(names)[j[np.arange(len(j)),w.argmax(1)]]
 digits=[s+b for s in ('Left','Right') for b in ('Thumb','Index','Middle','Ring','Little')]
 codes=np.zeros(len(faces),np.int32)
 for i,b in enumerate(digits,1):codes[np.char.startswith(labels,b)[faces[:,0]]]=i
 measure=binary()
 skin=linear(names,x,j,w)
 trial={r['clip']:r for r in read(OUT/'trial.json')}
 for k in sys.argv[1:] or SPEC:run(k)
