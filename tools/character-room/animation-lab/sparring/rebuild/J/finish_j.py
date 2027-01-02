"""Reconcile shared movement prefixes, independent contacts and local impact motion."""
from arc_j import *
from roll_j import travel,plant,excursion

def support_again(w,x,e,r,locks):
    if w.sword and e['route'] in ('adv_run','adv_walk','adv_sneak'):return x
    y=copy7(x)
    p=points(x);f=footprint(*dense(x)[:2])
    for i,j in enumerate(feet):
        old=travel(f[i],f[i])
        if old[0]<.004:continue
        ref=excursion(p,j);best=old[0]
        for stiffness in (.055,.38,1.5):
            z=plant(y,f[i],p,j,locks,stiffness,.31 if old[0]>.08 else .15)
            now=points(z)
            if norm(now[:,j]-p[:,j]).max()>.123:continue
            if np.any(excursion(now,j)>np.maximum(ref*[1.07,1.09,1.09]+[.45,.4,.4],[18,6,4])):continue
            # Bound the change in acceleration as well as the absolute peak.
            if norm(np.diff(now[:,j]-p[:,j],axis=0,n=2)).max()>.010:continue
            ff=footprint(*dense(z)[:2])[i]
            a,b,c=travel(ff,f[i])
            if a>=best-.00025 or b>old[1]+.0003 or c<min(-.00045,old[2]-.0001):continue
            if collisions(w,z):continue
            y=z;best=a
            break
    return y

def move_local(w,x,locks,mode,scale):
    y=copy7(x);h,q,o,m=y;p=points(x)
    for win in windows(locks):
        a=part(y,win)
        if mode=='hip':
            # Carry the prop and both hands with the rib cage. Grounded
            # ankles remain on their existing contacts, including toe roll.
            d=fit(a[0],scale)-a[0]
            if norm(d).max()>.019:continue
            a[0][:]+=d;a[2][:]+=d
            for j in feet:
                base=p[win,j-2]+d;tip=p[win,j]
                height=shoe(p[win],q[win],j)[:,:,1].min(1)
                goal=tip+quint((height-.016)/.075)[:,None]*d
                hint=base+mul(aim(tip-p[win,j-2],goal-base),p[win,j-1]-p[win,j-2])
                leg(q[win],j-2,base,goal,hint)
        elif mode=='tool':
            # Filter the rigid implement first. Carry each palm around the
            # same moving axis, retaining the original finger articulation.
            old=x[3][win];origin=x[2][win]
            m[win]=orientation(old,scale)
            o[win]=fit(origin,scale)
            rot=m[win]@transpose(old)
            for j,s in HANDS:
                target=o[win]+mul(rot,p[win,j]-origin)
                if norm(target-p[win,j-2]).max()>.46298:return None
                q[win,j:j+16]=rot[:,None]@x[1][win,j:j+16]
                restore_bend(q[win],p[win],j,s,target,scale,None,p[win])
        else:smooth_arms(w,a,scale)
    for a,b in zip(y,x):a[locks]=b[locks]
    return y

def reduce_peak(w,x,locks,e):
    base,f=measure(w,x,e)
    if base['armJerkMm']<13:return x,None
    def score(r,z):return r['armJerkMm']+high(z)*7+r['tipStep']*2+max(0,r['step']-12)*1.8
    best=score(base,x);winner=x;record=None
    choices=[('tool',.95),('tool',1.55)]
    if base['hipAccelMm']>3:choices=[('hip',1.),('hip',1.7)]+choices
    if not w.sword:choices.extend([('whole',.85),('whole',1.5)])
    for mode,scale in choices:
        z=move_local(w,x,locks,mode,scale)
        if z is None:continue
        r,g=measure(w,z,e)
        if r['crossings'] or r['floorMm']<min(.15,base['floorMm']-.05) or r['soleMm']<min(-.55,base['soleMm']-.05):continue
        if r['nativeGripMm']>max(.16,base['nativeGripMm']+.02) or r['halfGripMm']>max(.35,base['halfGripMm']+.07):continue
        if r['step']>max(10,base['step']+.35) or r['elbow']>max(126,base['elbow']+.5):continue
        if r['tipStep']>base['tipStep']+.08 or high(z)>high(x)+.025:continue
        if max(norm(w.tip(z)-w.tip(x)))>.044:continue
        if e['event']:
            if r['angle']<base['angle']-1.9:continue
            v=np.array(base['velocityAt']);v2=np.array(r['velocityAt'])
            if norm(v-v2)>max(.30,.14*norm(v)):continue
        if any(travel(s,t)[0]>travel(t,t)[0]+.00022 for s,t in zip(g,f)):continue
        val=score(r,z)
        if val<best-.65 and r['armJerkMm']<base['armJerkMm']-.7:
            winner=z;best=val;record=[mode,scale,base['armJerkMm'],r['armJerkMm']]
    return winner,record

def finish(stem):
    w=config(stem);dest=path(stem,'J');digest=sha(dest)
    f=ROOT_J/(stem+'.json');data=json.loads(f.read_bytes())
    assert data['hash']==digest and data['oldHash']==sha(path(stem,'I'))
    raw=ROOT_J/'arcs';raw.mkdir(exist_ok=True)
    if not (raw/f.name).exists():(raw/f.name).write_bytes(f.read_bytes())
    assert json.loads((raw/f.name).read_bytes())['hash']==digest
    prev=load(dest);meta={a['name']:a['extras'] for a in prev['animations']}
    doc=Asset();doc.add_prop(w.prop);doc.doc['asset']['extras']=prev['asset']['extras']
    doc.doc['asset']['extras']['directionJ'].update(arc=digest,passName='contact and follow-through')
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
        z=x;rec=None
        if r['armJerkMm']>13:z,rec=reduce_peak(w,z,locks[k],e)
        if r['slip']>13 or r['slip']>w.previous[k]['slip']+1:
            z=support_again(w,z,e,r,locks[k])
        if z is not x:
            if collisions(w,z):raise ValueError(k)
            log[k]=dict(peak=rec,ankleMm=norm(points(z)[:,feet]-points(x)[:,feet]).max()*1000)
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
    dump(ROOT_J/(stem+'-finish.json'),dict(arc=digest,changed=log))
    w.save(doc,'J') if not w.sword else save_sword(doc,dest)
if __name__=='__main__':finish(sys.argv[1])
