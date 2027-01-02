"""Verify K against J, including frozen contacts, seams and served bytes."""
from common_k import *
def audit(stem):
    w=config(stem);dest=path(stem,'K');orig=OUT/'B'/(w.name+'.glb')
    with urlopen('http://127.0.0.1:19831/B/'+dest.name,timeout=30) as req:
        assert hashlib.sha256(req.read()).hexdigest()==sha(dest)
    doc=load(dest);tags=doc['asset']['extras']
    assert tags['motionParent']==sha(orig) and tags['revision']==24 and tags['combinations']==w.links
    meta={a['name']:a['extras'] for a in doc['animations']}
    assert set(meta)==set(w.entries)
    cache={k:dict(before=b) for k,b in w.parent.items()}
    data={};poses={};seams=[];velocities=[];baseline=[]
    for i,(k,e) in enumerate(meta.items()):
        x,old=read(w,k);y,_=read(w,k,True)
        for field in ('id','route','entry','start','end','attack','target'):
            assert old.get(field)==e.get(field),(k,field)
        if k in cache:
            before=cache[k]['before']
            f=footprint(*dense(x)[:2])
        else:before,f=measure(w,x,old)
        after,g=measure(w,y,e)
        def travel(a,b,mask='actualMm'):return max(v[mask] for v in slip(a,b).values())
        after['slip']=travel(g,g);before['slip']=travel(f,f)
        assert before['samples']==after['samples']
        after['fixedSlip']=travel(g,f,'fixedMm')
        after['support']=slip(g,f)
        data[k]=dict(before=before,after=after,route=e['route'],kind='combo' if e.get('combo') else 'stance' if e.get('transition') else 'public')
        if not e.get('transition'):
            poses[k]=y
            if e['event']:
                assert e['event']['tick']==old['event']['tick']
                assert norm(np.array(e['event']['trajectory'])-w.tip(y,e['event'].get('face',1))).max()<.00001
        if e.get('combo'):
            a,b=e['attack'],e['target'];s,t=e['depart'],e['resume']
            assert s>=max(meta[a].get('beats') or [meta[a]['event']['tick']])+1
            assert t<min(meta[b].get('beats') or [meta[b]['event']['tick']])
            l=poses[a];r=poses[b]
            seams.extend([(gap(part(y,slice(0,2)),part(l,slice(s,s+2)),0),k,'exit'),
                      (gap(part(y,slice(-2,None)),part(r,slice(t-1,t+1)),e['delta']),k,'entry')])
            def join_speed(first,mid,last,a,b):
                v1=np.diff(w.tip(first),axis=0)*120
                v2=np.diff(w.tip(mid),axis=0)*120
                v3=np.diff(w.tip(last),axis=0)*120
                return [norm(v2[0]-v1[a-1]),norm(v3[b]-v2[-1])]
            new=join_speed(l,y,r,s,t)
            prev=join_speed(read(w,a)[0],x,read(w,b)[0],old['depart'],old['resume'])
            velocities.extend(new);baseline.extend(prev)
            data[k].update(oldEdge=prev,newEdge=new,depart=s,resume=t)
        if i%45==0:print(stem,'readback',i,len(meta),flush=True)
    ports={}
    for k,y in poses.items():
        e=meta[k]
        for tick,port in [(0,'start'),(-1,'end')]:
            base=part(move(y,-y[0][tick]*Z),tick)
            ref=ports.setdefault(e[port],base)
            seams.append((gap(base,ref,0),k,port))
        if e.get('entry'):
            id,off,stop=e['entry'];n=stop*4+1
            reference=part(read(w,k)[0],slice(0,n)) if w.sword else part(poses[w.byid[id]],slice(off*4,off*4+n))
            if w.sword:
                # K repairs root spikes inside four inherited roll entries.
                # Their clocks and first and last two poses stay exact.
                for a in (0,n-2):
                    seams.append((gap(part(y,slice(a,a+2)),part(reference,slice(a,a+2)),0),k,'sword entry port'))
            else:seams.append((gap(part(y,slice(0,n)),reference,0),k,'prefix'))
    for k,e in meta.items():
        if e.get('transition') and not e.get('combo'):
            y,_=read(w,k,True)
            for tick,port in [(0,'start'),(-1,'end')]:
                seams.append((gap(part(move(y,-y[0][tick]*Z),tick),ports[e[port]],0),k,port))
    whole=w.roles[WH]
    for r,a,b in meta[whole]['phases']:
        piece=poses[w.roles[r]];section=part(poses[whole],slice(a,b+1))
        seams.append((gap(section,piece,section[0][0]-piece[0][0]),r,'phase'))
    phases={}
    for version in ('before','after'):
        results=[]
        for a,b in [(START,LOOP),(LOOP,LOOP),(LOOP,FINISH),(START,FINISH)]:
            left,right=(data[w.roles[r]][version] for r in (a,b))
            results.append([norm(np.array(left['last'])-right['first']),norm(np.array(left['endOmega'])-right['startOmega']),norm(np.array(left['last'])),norm(np.array(right['first']))])
        phases[version]=results
    worst=max(seams)
    result=dict(stem=stem,parent=w.name,hash=sha(dest),oldHash=sha(orig),cases=data,seam=worst,phase=phases,edge=[np.mean(baseline),np.mean(velocities)],
        public=len(poses),orders=sum('tick' in c['event'] for c in meta.values())**2)
    dump(ROOT_K/(stem+'.json'),result)
    print(stem,worst,phases['after'],flush=True)
    assert worst[0]<.00001,worst
if __name__=='__main__':audit(sys.argv[1])
