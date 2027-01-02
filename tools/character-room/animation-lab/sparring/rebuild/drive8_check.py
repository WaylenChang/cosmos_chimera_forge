"""Check the R8 link tracks after actual GLB export and local midpoint interpolation."""
from drive8 import *
from armed6_check import limbs
def measure(x):
 h,q,o,m=x;p=points(x)
 scores=[]
 for j in [9,32]:
  vs=np.concatenate([p[:,k,None]+limbs[k][0]@transpose(q[:,k]) for k in (j,j+1)],1)
  height=vs[:,:,1].min(1)
  near=np.minimum(vs[:-1,:,1],vs[1:,:,1])<.012
  flat=norm(np.diff(vs,axis=0)*Z)*HZ
  slip=np.min(np.where(near,flat,999),axis=1)
  scores.append((height,slip))
 low=np.minimum(scores[0][0],scores[1][0])
 slip=np.minimum(scores[0][1],scores[1][1])
 return [float(max(low)),float(np.mean(low>.024)),float(np.mean(slip[(slip<999)])) if (slip<999).any() else -1]

def read8(k,mid):
    return sample_glb(*get('B',SLOT8,k),mid)
def inspect8():
    data={}
    dispatch=load(DEST8)['asset']['extras']['combinations']
    for l in exits:
        for r in entries:
            name=dispatch[role(l)][role(r)]
            t,p,q,o,m,e=read8(name,False)
            x=p[:,1],q,o,m
            start=part(raw(l),slice(e['depart'],e['depart']+2))
            end=move(part(raw(r),slice(e['resume']-1,e['resume']+1)),e['delta'])
            deviation=max(np.max(abs(z[:2]-a))+np.max(abs(z[-2:]-b)) for z,a,b in zip(x,start,end))
            assert deviation<1e-5 and event8(l)<e['depart'] and e['resume']<event8(r),name
            v=norm(np.diff(tip(x),axis=0))*HZ
            pause=max(np.diff(np.r_[-1,np.flatnonzero(v>.5),len(v)]))-1
            row=audit(name,True,read8)
            row.update(sole=measure(x),variant=e['variant'],limbs=self_contact(name,True,read8),metrics=scan8(x),slowFrames=int(pause),
                       error=float(deviation),depart=e['depart'],resume=e['resume'],duration=e['duration'],
                       before=float((size(raw(l))-1-event8(l)+event8(r))/HZ+sum(size(raw(s))-1 for s in chain(route(l)[1],route(r)[0]))/HZ),
                       after=float((e['depart']-event8(l)+len(v)+event8(r)-e['resume'])/HZ))
            data[name]=row
            if row['contacts'] or row['limbs'] or row['bodyMm']<0 or row['floorMm']<0 or max(row['wristDeg'])>90 or max(row['gripMm'])>1.5 or pause>7:
                print('Review',name,list(row['contacts']),list(row['limbs']),row['metrics'],pause,flush=True)
        print('Checked',len(data),'of',len(exits)*len(entries),flush=True)
    (WORK/'r8-validation.json').write_text(json.dumps(dict(sha256=sha(DEST8),links=data),indent=1))
    print('Readback completed',len(data),flush=True)
if __name__=='__main__':inspect8()

