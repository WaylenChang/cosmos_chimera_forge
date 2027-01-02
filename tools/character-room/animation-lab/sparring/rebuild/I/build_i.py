"""Build I without modifying H, G or the 828C action set."""
from path_i import *
from build_h import store,combine_phases,save_sword

def build(stem):
    w=config(stem);w.tags['revision']=22
    w.tags['directionI']=dict(parent=w.name,method='Authored reach, lift, draw and catch. Two-hand IK and transported swivel. Constrained pelvis correction.')
    doc=Asset();doc.add_prop(w.prop);doc.doc['asset']['extras']=w.tags
    shots={}
    whole=w.roles[WH]
    def prepare(k):
        if k in shots:return shots[k]
        x,_=read(w,k);e=copy.deepcopy(w.entries[k]);start=0
        if e.get('entry'):
            parent,a,b=e['entry'];start=b*4-1
            if not w.sword:
                p=prepare(w.byid[parent])
                for u,v in zip(x,p):u[:start+2]=v[4*a:4*a+start+2]
            if e['event']:e['event']['tick']-=start
        suffix=part(x,slice(start,None))
        y=refine(w,suffix,e)
        for u,v in zip(x,y):u[start:]=v
        shots[k]=x
        return x
    for k in w.roles.values():
        if k!=whole:prepare(k)
    combine_phases(w,shots)
    def save(k,x):
        e=w.entries[k];store(doc,w,k,x,e)
        e['revision']=22
    for k in w.roles.values():save(k,shots[k])
    for i,(k,e) in enumerate(w.entries.items()):
        if not e.get('transition'):continue
        x,_=read(w,k)
        if e.get('combo'):
            l=shots[e['attack']];r=move(shots[e['target']],e['delta'])
            a=e['depart'];b=e['resume']
            y=connect_i(w,x,e,part(l,slice(a,a+2)),part(r,slice(b-1,b+1)))
        else:y=refine(w,x,e)
        save(k,y)
        if i%40==0:print(stem,i,k,flush=True)
    dest=path(stem,'I')
    if dest.exists():
        backup=ROOT_I/(sha(dest)[:16]+'-'+dest.name)
        if not backup.exists():backup.write_bytes(dest.read_bytes())
    w.save(doc,'I') if not w.sword else save_sword(doc,dest)
if __name__=='__main__':build(sys.argv[1])

