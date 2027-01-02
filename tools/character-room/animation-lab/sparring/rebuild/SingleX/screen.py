"""Screen working segments against a head witness and floor."""
from audit_x import *
for s in STEMS[:4]:
    capture(s)
    rows,edges,keys,meta=tracks(s,'X')
    for id,(x,c) in rows.items():
        if not c['stroke'] and id!='idle':continue
        p=fk(world(matrix(x[:,3:215].reshape(-1,N,4))),x[:,:3])
        for i,k in enumerate(keys):
            if 'shield' in k:continue
            v=x[:,215+10*i:225+10*i];axis=matrix(v[:,3:7])[:,:,1]
            head=p[:,6]+[0,.086,.025];o=v[:,:3]
            diff=head-o
            closest=norm(diff-axis*dot(axis,diff).clip(.12,length(k))[:,None])
            floor=(o+axis*length(k))[:,1]
            if closest.min()<.125 or floor.min()<-.025:
                print(s,id,k[:10],'head',round(closest.min(),3),closest.argmin(),'floor',round(floor.min(),3),floor.argmin())
