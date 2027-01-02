"""Isolated J export from the checked I bytes with exact cut tangents."""
from common_j import *
from clearance_j import correct
from support_j import settle


def build(stem):
    w=config(stem);dest=path(stem,'J')
    w.tags['directionJ']=dict(parent=w.name,method='Local grip and shaft clearance, support solve using both half steps. Protected ports and queued tangents.')
    doc=Asset();doc.add_prop(w.prop);doc.doc['asset']['extras']=w.tags
    locks={k:np.zeros(e['frames'],bool) for k,e in w.entries.items()}
    for k,e in w.entries.items():
        locks[k][:2]=locks[k][-2:]=True
        if e.get('combo'):
            a,b=e['depart'],e['resume']
            locks[e['attack']][a:a+2]=True;locks[e['target']][b-1:b+1]=True
    whole=w.roles[WH]
    for r,start,end in w.entries[whole]['phases']:
        locks[w.roles[r]]|=locks[whole][start:end+1]
    support={k:v.copy() for k,v in locks.items()}
    for k,e in w.entries.items():
        if e.get('entry'):
            parent,off,n=e['entry'];a=off*4;b=n*4+1
            if not w.sword:
                src=w.byid[parent]
                support[src][a:a+b] |= locks[k][:b]
                support[src][a+b-2:a+b]=True
            support[k][:b]=True
    shots={};changed=[];corrections={}
    def one(k):
        if k in shots:return shots[k]
        x,e=read(w,k);r=w.parent[k];z=copy7(x)
        if r['crossings']:
            z,log=correct(w,z,k,locks[k]);corrections[k]=log
            if collisions(w,z):print('Pending',k,log,flush=True)
        if e.get('entry') and not w.sword:
            parent,off,n=e['entry'];a=off*4;b=n*4+1
            src=one(w.byid[parent])
            for v,u in zip(z,src):v[:b]=u[a:a+b]
        z=settle(w,z,support[k],e,r)
        for a,b in zip(z,x):a[locks[k]]=b[locks[k]]
        if any(abs(a-b).max()>1e-7 for a,b in zip(z,x)):changed.append(k)
        if not e.get('transition'):shots[k]=z
        return z
    for k in w.roles.values():
        if k!=whole:one(k)
    combine_phases(w,shots)
    for i,(k,e) in enumerate(w.entries.items()):
        x=one(k)
        store(doc,w,k,x,e);e['revision']=23
        if i%45==0:print(stem,i,len(changed),flush=True)
    if dest.exists():
        prior=load(dest)['asset']['extras']
        assert prior['stage']=='J' and prior['motionParent']==w.tags['motionParent']
        backup=ROOT_J/(sha(dest)[:16]+'-'+dest.name)
        if not backup.exists():backup.write_bytes(dest.read_bytes())
    dump(ROOT_J/(stem+'-solve.json'),dict(parent=w.tags['motionParent'],changed=changed,corrections=corrections))
    w.save(doc,'J') if not w.sword else save_sword(doc,dest)
if __name__=='__main__':build(sys.argv[1])
