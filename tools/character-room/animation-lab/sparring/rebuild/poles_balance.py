"""Final support correction. Keep the prior clearance bank and reject adverse local trials."""
from poles_clearance import *
import shutil

PARENT=WORKP/'clearance'
def probe(x,w,foot):
    p=points(x);g=p[:,foot];line=(g-p[:,41-foot])*Z
    mass=shift_load(x,w)
    fraction=dot(mass-p[:,41-foot],line)/np.maximum(.001,dot(line,line))
    ix=[int((len(fraction)-1)*u) for u in (.14,.565)]
    return fraction[ix],line[ix]

def transfer(x,w,foot):
    # Move the closed upper-body chain while solving the original sole trajectory again.
    z=copy7(x);p=points(x);h,q,o,m=z;t=phase(len(h))
    a,line=probe(x,w,foot)
    delta=limit9(np.array([min(0,.445-a[0]),max(0,.565-a[1])])[:,None]*line,.145)
    lean=bell(t,.016,.158,.425)[:,None]*delta[0]+bell(t,.24,.554,.90)[:,None]*delta[1]
    edge=window(np.arange(len(h)),1,6,len(h)-7,len(h)-2)
    lean*=edge[:,None]
    h+=lean;o+=lean
    goals=[p[:,i] for i in feet]
    # Ease the additional compression out before the velocity samples.
    stepped(z,goals,edge)
    legs10(z,goals,np.ones(len(h)))
    for a,b in zip(z,x):a[:2]=b[:2];a[-2:]=b[-2:]
    z=friction10(z,action='transfer')
    return z

def old_block(x,w):
    # Preserve the guard endpoints and the original mounted compatibility block through recoil.
    z=copy7(x)
    a,_=read_stage(w,'A',w.slot('wpn_block'))
    u=window(phase(len(x[0])),.01,.185,.815,.99)
    pivot=points(x)[:,4];other=points(a)[:,4]
    target=move(a,pivot-other)
    d=blendpose(x,target,u)
    st=mix(grips(x,w)[:,:,1],grips(target,w)[:,:,1],u)
    for j in [11,34]:z[1][:,j:j+19]=d[1][:,j:j+19]
    z[2][:]=d[2];z[3][:]=d[3]
    seat(z,w,st,polish=True)
    for a,b in zip(z,x):a[:2]=b[:2];a[-2:]=b[-2:]
    return z

def improve(stem):
    w=Weapon(stem);parts=mesh(w)
    PARENT.mkdir(exist_ok=True)
    for file in [path(stem,'B'),WORKP/(stem+'-audit.json')]:
        if not (PARENT/file.name).exists():shutil.copyfile(file,PARENT/file.name)
    before=json.loads((PARENT/(stem+'-audit.json')).read_bytes())
    file=PARENT/path(stem,'B').name
    assert before['hashes']['B']==sha(file)
    doc=w.doc('B',sha(path(stem,'A')))
    parent=load(file);doc.doc['asset']=parent['asset']
    doc.doc['asset']['extras']['supportParent']=sha(file)
    changes=[]
    for ix,a in enumerate(parent['animations']):
        k=a['name'];e=a['extras']
        t,p,q,it,_=get('poles/clearance',named(stem,'B'),k)
        v=it[w.key];x=p[:,1],q,v[:,:3],matrix(v[:,3:7])
        row=before['transitions'][k] if e['transition'] else before['public'][e['route']]['B']
        balance=row.get('loadProjection');trial=None
        if balance and not balance[0]<.5<balance[1]:
            trial=transfer(x,w,e['swingFirst'])
            value,_=probe(trial,w,e['swingFirst'])
            if not value[0]<.5<value[1]:trial=None
        if stem=='axe_2h' and e['route']=='wpn_block':trial=old_block(x,w)
        if trial is not None:
            c,g,f,d,y=check(w,trial,parts)
            oldSlip=sum(r['actualMm'] for r in row['shoes'].values())
            if (c<=row['crossingSamples'] and g<=max(2,row['midGripMm']+.02)
                 and f>=min(0,row['minWeaponMm'])-.01 and d<=oldSlip+1.5
                 and y>=min(0,row['minBodyMm'])-.01):
                x=trial
                e['hips']=x[0].tolist()
                changes.append(k)
        items={};emit(items,w.key,x[2],x[3])
        doc.take(k,t,(points(x),x[1]),items,e)
        if ix%40==0:print(stem,ix,len(changes),'rebalanced',flush=True)
    w.save(doc,'B')
    dump(WORKP/(stem+'-balance.json'),changes)
if __name__=='__main__':improve(sys.argv[1])
