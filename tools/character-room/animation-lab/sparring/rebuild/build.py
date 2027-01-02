"""Bake independent KayKit-driven A. B reads verified A tracks and applies a subsequent edit pass."""
from mount import *
import math
def getbase(i,role):
    f=families[i];duration=cycle(i,role)
    n=round(duration*48)+1
    t=np.linspace(0,duration,n);u=t/duration
    q,h,a,trip=stance(i,role,u)
    p=fk(q,h)
    low=floor(q,p)
    if role=='run':
        h[:,1]+=np.clip(.003-low,-.04,.09)
    else:
        h[:,1]+=np.maximum(0,.002-low)
    items,grip,working,mode,at,tip,base=project(i,role,u,q,h,a)
    p=fk(q,h)
    if role=='follow':at=.30+.70*at
    if mode=='throw' and role in ('attack','follow'):
        at=u[np.argmax(tip[:,2]-.25*np.abs(tip[:,0]))]
    event={}
    if role in ('attack','follow'):
        j=int(round(at*(n-1)))
        event=dict(mode=mode,key=working,tick=j,trajectory=tip,base=base if base is not None else tip)
    return t,p,q,items,event,float(grip)
def pack(version):
    if version=='B':
        from refine import edited,approved
        approved()
    rows=[]
    folder=OUT/version;folder.mkdir(exist_ok=True)
    for i,actor in enumerate(actors):
        f=families[i];stem=actor['stem']
        doc=Asset();clips={}
        for role,label in zip(ids,labels):
            if version=='A':t,p,q,items,e,err=getbase(i,role)
            else:t,p,q,items,e,err=edited(i,role)
            for k in items:doc.add_prop(dict(key=k,name=k.split('-')[0]))
            assert np.isfinite(p).all() and np.all(np.diff(t)>0)
            if e:
                j=e['tick'];tip=e['trajectory']
                e.update(at=float(t[j]),times=t.round(7).tolist(),reach=4.5 if e['mode']=='shot' else round(float(tip[j,2]),5))
                e['base']=e['base'].round(6).tolist()
                e['trajectory']=tip.round(6).tolist()
            src=schedule(i,role);action=actor['ids'][role]
            note='KayKit　'+' + '.join(src)+'　·　'+('A 重定向' if version=='A' else 'B 重新調整支撐與發力')
            meta=dict(id=action,label=actor['label']+'・'+label,source='KayKit CC0',donors=src,
                      joints='metric-53',note=note,frames=len(t),duration=float(t[-1]),hips=p[:,1].round(6).tolist(),
                      floorMin=float(floor(q,p).min()),gripError=err,event=e,travel=float(p[-1,1,2]))
            assert np.isfinite(q).all()
            if role=='idle':members=set(items)
            assert members==set(items),(stem,role)
            doc.take(role,t,(p,q),items,meta);clips[role]=meta
        doc.doc['asset']['extras']=dict(bank=version,stem=stem,source='KayKit Rig_Medium CC0',props=list(doc.props),basis='m +Y up +Z facing',
            pins={group:pins[group] for group in sorted(set(source[k][0] for m in clips.values() for k in m['donors']))})
        file=folder/(stem+'.glb')
        tmp=file.with_suffix('.partial');doc.save(tmp);tmp.replace(file)
        record=dict(stem=stem,label=actor['label'],sha256=sha(file),clips=clips,family=f)
        if version=='B':record['parent']=sha(OUT/'A'/file.name)
        rows.append(record)
        print(version,i+1,stem,'max grip mm',round(1000*max(c['gripError'] for c in clips.values()),3),flush=True)
    data=dict(rows=rows,joints=BONES,parents=PARENTS,pins=pins,version=version)
    tmp=folder/'manifest.partial';tmp.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False),encoding='utf8');tmp.replace(folder/'manifest.json')
if __name__=='__main__':pack(sys.argv[1])

