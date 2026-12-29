"""Unsimulated 428 head, locks, ornaments and pack near the tube and exhaust."""
from motion782_body import OUT,K,rig,prop,np,json,sha256
from motion434_screen import fk
from motion742_check import linear
from motion462_verify import overlap
def run():
    raw,d,a=rig.read(rig.SRC/'amemori_sumiha.glb')
    assert sha256(raw).hexdigest()==rig.MODEL
    file=OUT/'body'/(K+'_133.npz')
    q=dict(np.load(file))
    mats,delta=fk(d,a,q)
    joints=[d['nodes'][i]['name']for i in d['skins'][0]['joints']]
    parents={child:n['name']for n in d['nodes']for child in n.get('children',[])}
    xs=[];js=[];ws=[];fs=[];labels=[];groups=[];ids=[];off=0
    for i,n in enumerate(d['nodes']):
        g=parents.get(i,'')[:2]
        if g not in ('01','02','03','12')or 'mesh' not in n:continue
        assert n['skin']==0
        for sub in d['meshes'][n['mesh']]['primitives']:
            x,j,w=[a(sub['attributes'][r])for r in ('POSITION','JOINTS_0','WEIGHTS_0')]
            f=a(sub['indices']).reshape(-1,3).astype(np.int32)
            xs.append(x);js.append(j);ws.append(w);fs.append(f+off)
            labels.extend([n['name']]*len(x));groups.extend([g]*len(x));ids.extend([n['name']]*len(f));off+=len(x)
    names=np.array(labels);g=np.array(groups)
    mat=linear(joints,np.vstack(xs),np.vstack(js),np.vstack(ws))
    f=np.ascontiguousarray(np.vstack(fs),dtype=np.int32)
    V,C,F=prop.geometry()
    tubes=V[F]
    # The rear bore and all trim behind the front grip. Exact triangle tests within bounds.
    tubes=tubes[(tubes[:,:,1].max(1)>.08)&(tubes[:,:,2].min(1)<.15)]
    out={};crossings={};low=1.;low_i=-1
    masks={key:np.flatnonzero(g==key)for key in sorted(set(groups))}
    for i,(o,M)in enumerate(zip(q['origin'],q['rotation'])):
        world=mat@np.stack([delta[b][i,:3].T for b in joints]).reshape(-1,3)
        local=np.ascontiguousarray((world-o)@M,dtype=np.float64)
        radius=np.hypot(local[:,0],local[:,1]-.155)
        for key,idx in masks.items():
            shell=radius[idx]-.054
            band=np.hypot(radius[idx],np.maximum(0,local[idx,2]-.15))-.054
            j=np.argmin(band)
            if not key in out or band[j]*1000<out[key]['proxy_mm']:
                out[key]=dict(proxy_mm=float(band[j]*1000),frame=i,part=labels[idx[j]],local_m=local[idx[j]].tolist())
        # Nozzle projection through the pack at the discharge instant.
        if i==64:
            rear=np.flatnonzero(local[:,2]<-.36)
            low=float(radius[rear].min()-.054)if len(rear)else None
        points=f
        for k,(lo,hi)in enumerate(zip(tubes.min((0,1)),tubes.max((0,1)))):
            vals=local[points,k]
            points=points[(vals.min(1)<=hi)&(vals.max(1)>=lo)]
        if len(points):
            lo=local[points].min(1);hi=local[points].max(1)
            for chunk in np.array_split(tubes,30):
                part=points[((lo<=chunk.max((0,1)))&(hi>=chunk.min((0,1)))).all(1)]
                if len(part):
                    tri=chunk.reshape(-1,3)
                    result=overlap(local,part,names,(tri,None,np.arange(len(tri)).reshape(-1,3)))
                    if result:crossings.setdefault(i,[]).append(result)
    report=dict(source_sha256=sha256(file.read_bytes()).hexdigest(),head=out,behind_exit_clearance_m=low,
        samples=len(q['time']),collision_count=len(crossings),intersections=crossings)
    (OUT/'hair.json').write_text(json.dumps(report,indent=1,default=int))
    print(out,low,len(crossings),str(crossings)[:300])
if __name__=='__main__':run()
