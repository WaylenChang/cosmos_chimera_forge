"""Last local corrections on the checked J follow-through bank."""
from extend_j import *
from scipy.ndimage import maximum_filter1d

def impact(w,x,e,locks):
    p=points(x)
    d=norm(np.diff(p[:,[13,14,36,37]],n=3,axis=0))
    t=int(np.unravel_index(d.argmax(),d.shape)[0])+1
    locked=locks.copy()
    locked[:max(0,t-14)]=True;locked[t+16:]=True
    if not windows(locked):return x,None
    a,f=measure(w,x,e);best=x;record=None
    def cost(b,h):return b['armJerkMm']+b['tipStep']*1.9+h*9
    score=cost(a,high(x))
    modes=[('tool',.8),('tool',1.25)]
    if not w.sword:modes+= [('whole',.78),('whole',1.32)]
    if norm(np.diff(p[:,1],n=3,axis=0)[t-1])>.003:modes=[('hip',1.2),('hip',.72)]+modes
    for mode,s in modes:
        z=move_local(w,x,locked,mode,s)
        if z is None:continue
        b,g=measure(w,z,e)
        if b['crossings'] or b['floorMm']<min(.1,a['floorMm']-.05) or b['soleMm']<min(-.45,a['soleMm']-.06):continue
        if b['step']>max(10,a['step']+.1) or b['elbow']>max(126,a['elbow']+.2):continue
        if b['halfGripMm']>max(.42,a['halfGripMm']+.06) or b['nativeGripMm']>max(.12,a['nativeGripMm']+.008):continue
        if b['armJerkMm']>=a['armJerkMm']-.6 or b['tipStep']>a['tipStep']+.09 or high(z)>high(x)+.018:continue
        if max(norm(w.tip(z)-w.tip(x)))>.045:continue
        if e['event']:
            u=np.array(a['velocityAt']);v=np.array(b['velocityAt'])
            if norm(u-v)>max(.21,norm(u)*.12) or b['angle']<a['angle']-1.6:continue
        if any(travel(r,old)[0]>travel(old,old)[0]+.00025 for r,old in zip(g,f)):continue
        val=cost(b,high(z))
        if val<score-.35:
            score=val;best=z;record=[mode,t,s,a['armJerkMm'],b['armJerkMm']]
    return best,record

def vertical(x,locks):
    y=copy7(x);p=points(x);f=footprint(*dense(x)[:2])
    for j,row in zip(feet,f):
        if row[3].min()>-.0004:continue
        height=row[3][::2]
        lift=maximum_filter1d((.0004-height).clip(0),3)
        lift=np.maximum(lift,fit(lift,1.1));lift[locks]=0
        goal=p[:,j]+np.maximum(lift[:,None],0)*[0,1,0]
        leg(y[1],j-2,p[:,j-2],goal,p[:,j-1])
        keep=locks|(lift<1e-6)
        y[1][keep,j-2:j]=x[1][keep,j-2:j]
    g=footprint(*dense(y)[:2])
    if any(travel(r,b)[0]>travel(b,b)[0]+.0002 for r,b in zip(g,f)):return None
    if min(r[3].min() for r in g)>=-.00045:return y

def tread(w,x,e,locked):
    from stance9 import ranges9
    y=x;log=[]
    for i,j in enumerate(feet):
        f=footprint(*dense(y)[:2])[i]
        for a,b in ranges9(f[1]):
            if norm(slips(f[0],f[2]))[a:b].sum()<.029:continue
            lock=locked.copy()
            lock[:max(0,int(a/2)-16)]=True;lock[int(b/2)+18:]=True
            p=points(y);row=footprint(*dense(y)[:2])[i];before=travel(row,row)
            for stiff,cap in [(.075,.26),(.4,.155),(1.,.095)]:
                z=plant(y,row,p,j,lock,stiff,cap);q=points(z)
                if np.any(excursion(q,j)>excursion(p,j)*1.06+[.4,.8,.8]):continue
                if norm(q[:,j]-p[:,j]).max()>.124 or norm(np.diff(q[:,j]-p[:,j],axis=0,n=2)).max()>.009:continue
                after=travel(footprint(*dense(z)[:2])[i],row)
                if after[0]>before[0]-.002 or after[1]>before[1]+.0002 or after[2]<-.00035:continue
                if collisions(w,z):continue
                log.append([j,int(a),int(b),before[0],after[0]])
                y=z;break
    return y,log
def finish(stem):
    w=config(stem);dest=path(stem,'J');digest=sha(dest)
    f=ROOT_J/(stem+'.json');data=json.loads(f.read_bytes())
    assert data['hash']==digest and data['oldHash']==sha(path(stem,'I'))
    raw=ROOT_J/'follow';raw.mkdir(exist_ok=True)
    if not (raw/f.name).exists():(raw/f.name).write_bytes(f.read_bytes())
    assert json.loads((raw/f.name).read_bytes())['hash']==digest
    prev=load(dest);meta={a['name']:a['extras'] for a in prev['animations']}
    doc=Asset();doc.add_prop(w.prop);doc.doc['asset']['extras']=prev['asset']['extras']
    doc.doc['asset']['extras']['directionJ'].update(follow=digest,passName='windup and impact')
    w.entries=meta;w.templates={r:meta[k] for r,k in w.roles.items()}
    whole=w.roles[WH];locks={k:np.zeros(e['frames'],bool) for k,e in meta.items()}
    for k,e in meta.items():
        locks[k][:2]=locks[k][-2:]=True
        if e.get('combo'):
            a,b=e['depart'],e['resume']
            locks[e['attack']][a:a+2]=True;locks[e['target']][b-1:b+1]=True
    for r,start,end in meta[whole]['phases']:locks[w.roles[r]]|=locks[whole][start:end+1]
    for k,e in meta.items():
        if e.get('entry'):
            parent,off,n=e['entry'];a=off*4;b=n*4+1
            if not w.sword:
                t=locks[w.byid[parent]]
                t[a:a+b]|=locks[k][:b]
                t[a+b-2:a+b]=True
            locks[k][:b]=True
    shots={};log={}
    def one(k):
        if k in shots:return shots[k]
        x,e=read(w,k,True);r=data['cases'][k]['after']
        if e.get('entry') and not w.sword:
            parent,off,n=e['entry'];a=off*4;b=n*4+1
            src=one(w.byid[parent])
            for v,u in zip(x,src):v[:b]=u[a:a+b]
        z=x;notes=[]
        if w.family in ('spear','banner') and e.get('event'):
            z,rec=wind(w,x,e,locks[k],r)
            if rec:notes.append(['reach',rec])
        if r['armJerkMm']>14:
            z,rec=impact(w,z,e,locks[k])
            if rec:notes.append(['impact',rec])
        if r['soleMm']<-.55:
            cand=vertical(z,locks[k])
            if cand is not None and not collisions(w,cand):z=cand;notes.append(['sole'])
        if w.sword and e['route'].startswith('adv_roll'):
            z,rec=tread(w,z,e,locks[k])
            if rec:notes.append(['roll',rec])
        if notes:
            assert not collisions(w,z)
            log[k]=notes;print(stem,k,notes,flush=True)
        if not e.get('transition'):shots[k]=z
        return z
    for k in w.roles.values():
        if k!=whole:one(k)
    combine_phases(w,shots)
    for i,(k,e) in enumerate(meta.items()):
        x=one(k)
        store(doc,w,k,x,e);e['revision']=23
        if i%100==0:print(stem,i,len(log),flush=True)
    if not (raw/dest.name).exists():(raw/dest.name).write_bytes(dest.read_bytes())
    assert sha(raw/dest.name)==digest
    dump(ROOT_J/(stem+'-contact.json'),dict(follow=digest,changed=log))
    w.save(doc,'J') if not w.sword else save_sword(doc,dest)
if __name__=='__main__':finish(sys.argv[1])
