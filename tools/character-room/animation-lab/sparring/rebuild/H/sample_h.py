from inertia import *
for stem in BASES:
    w=config(stem);x,e=read(w,w.roles[LOOP]);w.rate=port_rate(w,x)
    print(stem,w.rate)
    for r in [START,LOOP,FINISH]:
        x,e=read(w,w.roles[r])
        y=seam(w,x,e)
        link=next(iter(w.links.values()))
        locks=[e['event']['tick'],*e.get('beats',[])]
        z=polish_arc(w,y,e,locks)
        v=np.diff(w.tip(z),axis=0)*120
        print(r[14:],np.round([quality(w,x),quality(w,y),quality(w,z),w.floor(z).min(),norm(v[0]),norm(v[-1]),norm(np.diff(v,axis=0)).max()],4),[(k,len(v)) for k,v in collisions(w,z).items()])

