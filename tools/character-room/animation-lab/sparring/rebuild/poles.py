"""Two-handed melee family, first pass. All poses start in the mounted 828C performance."""
from landing10 import *
from dataclasses import dataclass
from scipy.spatial import ConvexHull
from scipy.ndimage import gaussian_filter1d as smooth

WORKP = OUT / 'poles'
HANDS = [(14, 1), (37, -1)]
# Mass, head fraction, centre of head, working end in tool space, radius, travel grips, braking effort.
# The rest of each mass is a uniform shaft. The assumed head has finite axial and radial dimensions.
PROFILES = {
    'axe_hammer_2h': ('hammer', 5.6,.77,.745,[0,.736,.262],.0174,[-.277,.407],64),
    'axe_2h': ('axe',4.1,.65,.745,[0,.704,.281],.0174,[-.275,.404],58),
    'spear_2h': ('spear',2.15,.22,1.31,[0,1.562,0],.0161,[.355,.59],43),
    'banner_2h': ('banner',3.35,.39,1.03,[0,1.562,0],.0161,[.25,.488],45),
    'staff_2h': ('staff',2.35,.31,1.11,[0,1.224,0],.016,[.25,.487],41),
    'scythe': ('scythe',3.05,.46,1.28,[0,1.08,.504],.0174,[.51,.75],47)
}
RANGED = {'atk_line','atk_arc','atk_cone','atk_ranged'}
OVERRIDES = {'chr_atk_dash':'atk_dash','chr_atk_axe_hammer_2h_dash':'atk_dash_compat'}
def named(stem,stage):
    return stem+'_p'+stage
def path(stem,stage):
    return OUT/'B'/(named(stem,stage)+'.glb')
def dump(file,data):
    tmp=file.with_suffix('.pending')
    tmp.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=1),encoding='utf8')
    tmp.replace(file)

class Weapon:
    def __init__(self,stem):
        self.stem=stem
        self.actor=next(x for x in rig.BANK['actors'] if x['stem']==stem)
        self.slots={v:k for k,v in self.actor['ids'].items()}
        self.family,self.kg,f,head,working,self.radius,self.hold,self.brake=PROFILES[stem]
        self.work=np.array(working)
        self.rows={};self.skip=[]
        self.captures={}
        for src in [stem]+(['axe_hammer_2h'] if stem=='axe_2h' else []):
            file=WORKP/(src+'.json.gz')
            data=json.loads(gzip.decompress(file.read_bytes()))
            assert data['pins']==rig.BANK['pins']
            self.captures[src]=sha(file)
            for id,exists,menu in data['extra']:
                c=data['clips'][id]
                assert exists and len(c['props'])==1 and id in catalog['combo'] and id in catalog['actions']
                prop=c['props'][0]
                owner=next(s for s,v in PROFILES.items() if prop['name'].endswith(v[0]))
                if menu:assert menu['stem']==owner
                if owner!=stem:continue
                name=OVERRIDES.get(id,id[4:].replace('_'+stem,'').replace('_'+src,''))
                if name in RANGED:self.skip.append(id);continue
                if name in self.rows:assert self.rows[name]==c
                self.rows[name]=c
                k=prop['key']
                if k in PROPS:assert data['geos'][k]['vertices']==PROPS[k]['vertices']
                PROPS[k]=data['geos'][k]
        self.prop=self.rows['adv_idle']['props'][0]
        self.key=self.prop['key']
        self.vertices=floats(PROPS[self.key]['vertices']).reshape(-1,3).astype(float)
        self.hull=self.vertices[ConvexHull(self.vertices).vertices]
        for c in self.rows.values():
            assert np.array_equal(floats(PROPS[c['props'][0]['key']]['vertices']),self.vertices.ravel())
        lo=self.vertices[:,1].min();mid=(lo+head)/2
        self.com=(1-f)*mid+f*head
        self.I=self.kg*((1-f)*((mid-self.hold[0])**2+(head-lo)**2/12)+f*((head-self.hold[0])**2+(.25**2+self.work[2]**2)/12))
        self.physics=dict(assumed=True,massKg=self.kg,headFraction=f,centreM=self.com,inertiaKgM2=self.I,
                          brakeNm=self.brake,workingPoint=working,travelGrip=self.hold,handleRadius=self.radius)
        assert set(self.slots)<=set(c['id'] for c in self.rows.values())
        self.attacks=[k for k in self.rows if k.startswith('atk_')]
        self.control=sha(OUT/'B'/(stem+'.glb'))
    def slot(self,k):
        id=self.rows[k]['id']
        return self.slots.get(id,id)
    def doc(self,stage,parent):
        doc=Asset()
        doc.add_prop(self.prop)
        doc.doc['asset']['extras']=dict(stem=self.stem,stage=stage,revision={'0':0,'A':11,'B':12}[stage],
            props=[self.key],control=self.control,rate=30 if stage=='0' else HZ,basis='m +Y up +Z facing',
            pins=rig.BANK['pins'],captures=self.captures,motionParent=parent,physics=self.physics,excluded=self.skip)
        return doc
    def source(self,k):
        p,r,it=rig.unpack(self.rows[k])
        q=r@transpose(rig.BIND[:,:3,:3])
        v=next(iter(it.values()))
        assert np.allclose(v[:,7],1)
        h=p[:,1].copy()
        return move((h,q,v[:,:3],matrix(v[:,3:7])),-h[0]*Z)
    def tip(self,x,sign=1):
        return x[2]+mul(x[3],self.work*[1,1,sign])
    def floor(self,x):
        return (x[3][:,1]@self.hull.T).min(1)+x[2][:,1]
    def mark(self,k,x):
        n=size(x);u=phase(n)
        h,q,o,m=x
        # Choose the moving forward pass, excluding recovery. A repeated thrust has multiple passes.
        tip=self.tip(x);v=np.gradient(tip,axis=0)*(n-1)
        center=.55
        if 'roll' in k:center=.71
        if 'jump' in k:center=.635
        if k.endswith('wind_start'):center=.80
        if k.endswith('wind_finish'):center=.38
        if k.endswith('wind_loop'):center=.50
        if k=='atk_whirlwind':center=.75
        if 'dash' in k:center=.515
        band=abs(u-center)<(.18 if n>40 else .22)
        merit=(tip-h)[:,2]-.55*abs((tip-h)[:,0])-.17*abs(tip[:,1]-.98)+.14*norm(v)/max(.01,norm(v).max())
        return int(np.where(band,merit,-100).argmax())
    def record(self,doc,k,x,**kw):
        h,q,o,m=x;n=len(h)
        public=k in self.rows
        meta=doc.doc['asset']['extras']
        rate=meta['rate'];t=np.arange(n)/rate
        evt={}
        if k in self.attacks:
            j=kw.pop('marker',self.mark(k,x))
            side=1
            if self.family in ('hammer','axe'):
                side=1 if np.dot(m[j,:,2],self.tip(x)[j+1]-self.tip(x)[j-1])>=0 else -1
            tip=self.tip(x,side)
            evt=dict(mode='melee',key=self.key,tick=j,at=float(t[j]),times=t.tolist(),reach=float(tip[j,2]),face=side,
                     trajectory=tip.tolist(),base=(o+(.4 if self.family in ('hammer','axe') else .75)*m[:,:,1]).tolist())
        id=self.rows[k]['id'] if public else k
        label=self.rows[k]['label'] if public else kw.pop('label')
        if label==id:label=self.actor['label']+('・舊制格擋' if 'block' in k else '・舊制待機')
        delta=kw.pop('delta',(h[-1]-h[0])*Z)
        info=dict(id=id,route=k,label=label,donors=[id] if public else [],source='828C' if public else 'authored',
                  frames=n,duration=float(t[-1]),hips=h.tolist(),event=evt,delta=delta.tolist(),travel=float(delta[2]),
                  revision=meta['revision'],support='handle',transition=not public,**kw)
        items={};emit(items,self.key,o,m)
        doc.take(self.slot(k) if public else k,t,(points(x),q),items,info)
        return info
    def save(self,doc,stage):
        file=path(self.stem,stage);tmp=file.with_suffix('.partial')
        doc.save(tmp)
        assert len(load(tmp)['animations'])==len(doc.doc['animations'])
        tmp.replace(file)
        print('Saved',file.name,len(doc.doc['animations']),sha(file),flush=True)

def off(frame,s,rad):
    return mul(frame,[s*.052,-(.021+rad),0])
def grips(x,w):
    h,q,o,m=x;p=points(x)
    return np.stack([mul(transpose(m),p[:,j]+off(q[:,j],s,w.radius)-o) for j,s in HANDS],1)
def digits(q,j,s,wrist,axis,rad):
    q[:,j]=wrist
    for finger in range(5):
        a=j+1+3*finger
        v=mul(wrist,POS[a]-POS[j])-off(wrist,s,rad)
        for k in range(a,a+3):
            flat=v-dot(v,axis)[:,None]*axis
            radial=unit(flat)
            tangent=np.cross(radial,axis)*(-s if finger==0 else s)
            ratio=np.minimum(1.,(rad+.0075)/np.maximum(1e-7,norm(flat)))
            d=tangent*ratio[:,None]-radial*np.sqrt(1-ratio**2)[:,None]
            d=unit(d+(.22 if finger==0 else .04*(2-finger))*axis)
            q[:,k]=basis(d*s,np.cross(axis,d*s))
            if k<a+2:v+=mul(q[:,k],POS[k+1]-POS[k])

def seat(x,w,stations,refine=False,polish=False):
    h,q,o,m=x;p=points(x);axis=m[:,:,1]
    # Keep the two thumb directions and transport each palm about the shaft independently.
    hands=[]
    for i,(j,s) in enumerate(HANDS):
        fore=unit(p[:,j]-p[:,j-1])
        palm=q[:,j,:,0]
        v=unit(palm-dot(palm,axis)[:,None]*axis)
        if refine:
            f=unit(fore-dot(fore,axis)[:,None]*axis)*s
            angle=np.arctan2(dot(np.cross(v,f),axis),dot(v,f))
            # Short, bounded swivel. The forearm absorbs the remainder.
            v=mul(R.from_rotvec(axis*np.clip(smooth(angle,3)*.62,-.93,.93)[:,None]).as_matrix(),v)
        if polish:
            # Transport a continuous palm roll in tool coordinates, even as the shaft crosses vertical.
            theta=np.unwrap(np.arctan2(dot(v,m[:,:,2]),dot(v,m[:,:,0])))
            u=phase(len(h))
            edge=window(np.arange(len(h)),1,9,len(h)-10,len(h)-2)
            theta=mix(theta,smooth(theta,3.4),edge)
            v=m[:,:,0]*np.cos(theta)[:,None]+m[:,:,2]*np.sin(theta)[:,None]
        wrist=np.stack([v,np.cross(axis,v),axis],axis=2)
        hands.append((j,s,wrist,stations[:,i,None]*axis-off(wrist,s,w.radius)))
    for _ in range(12):
        for j,s,r,d in hands:
            v=o+d-p[:,j-2]
            o-=unit(v)*np.maximum(0,norm(v)-.451)[:,None]
    for j,s,r,d in hands:
        base=p[:,j-2];goal=o+d;u=unit(goal-base);dist=norm(goal-base)
        if np.max(dist)>.462:raise ValueError(('unreachable',dist.max()))
        span=(.24**2-.223**2+dist**2)/(2*dist)
        pole=p[:,j-1]-base
        guide=s*q[:,4,:,0]*.72-q[:,4,:,1]*.68
        if refine:
            # Screen the complete shaft along candidate elbow paths with a continuous pole cost.
            pole=unit(pole-u*dot(pole,u)[:,None])+.64*guide
        else:pole=unit(pole-u*dot(pole,u)[:,None])+.26*guide
        pole=unit(pole-u*dot(pole,u)[:,None])
        if polish:
            old=p[:,j-1]-base
            old=unit(old-u*dot(old,u)[:,None])
            hint=unit(guide-u*dot(guide,u)[:,None])
            # Preserve the moving pole through near extension. Unwrap in shoulder coordinates.
            angle=np.unwrap(np.arctan2(dot(u,np.cross(hint,old)),dot(hint,old)))
            def around(a):return mul(R.from_rotvec(u*a[:,None]).as_matrix(),hint)
            guidePole=around(smooth(angle,3.1))
            best=elbow(guidePole,u,span,base,goal,r,o,axis,s,q,p,w)
            diff=np.arctan2(dot(u,np.cross(guidePole,best)),dot(guidePole,best))
            pole=around(mix(angle,smooth(angle,3.1)+smooth(diff,2.5),edge))
        if refine:
            pole=elbow(pole,u,span,base,goal,r,o,axis,s,q,p,w)
        bend=base+span[:,None]*u+np.sqrt(np.maximum(0,.24**2-span**2))[:,None]*pole
        upper=unit(bend-base);lower=unit(goal-bend)
        q[:,j-2]=basis(s*upper,s*unit(np.cross(lower,upper)))
        q[:,j-1]=aim(r[:,:,0]*s,lower)@r
        digits(q,j,s,r,axis,w.radius)
    return x

def elbow(pole,u,span,base,goal,r,o,axis,s,q,p,w):
    angles=np.linspace(-1.67,1.67,19)
    directions=pole[:,None]*np.cos(angles)[None,:,None]+np.cross(u,pole)[:,None]*np.sin(angles)[None,:,None]
    bend=(base+span[:,None]*u)[:,None]+np.sqrt(np.maximum(0,.24**2-span**2))[:,None,None]*directions
    fore=unit(goal[:,None]-bend)
    cost=.26*angles**2+1-dot(fore,r[:,None,:,0]*s)
    cost+=4*np.maximum(0,dot(directions,q[:,None,4,:,1])+.04)**2
    cost+=4*np.maximum(0,-s*dot(directions,q[:,None,4,:,0]))**2
    for a in (.25,.5,.75,1):
        pt=mix(goal[:,None],bend,np.full(len(q),a))
        d=pt-o[:,None];z=dot(d,axis[:,None]).clip(w.vertices[:,1].min(),w.vertices[:,1].max())
        cost+=8500*np.maximum(0,.073-norm(d-z[:,:,None]*axis[:,None]))**2
        for i in (8,31,6):cost+=2200*np.maximum(0,.138-norm(pt-p[:,None,i]))**2
    scores=cost[0];hist=[];penalty=6*(angles[:,None]-angles)**2
    for row in cost[1:]:
        trial=scores[:,None]+penalty
        hist.append(trial.argmin(0));scores=trial.min(0)+row
    ix=[scores.argmin()]
    for a in hist[::-1]:ix.append(a[ix[-1]])
    vals=smooth(angles[ix[::-1]],2.4)
    return pole*np.cos(vals[:,None])+np.cross(u,pole)*np.sin(vals[:,None])

def prototype(stem):
    w=Weapon(stem)
    ctrl=w.doc('0',w.captures)
    for k in w.rows:w.record(ctrl,k,w.source(k))
    w.save(ctrl,'0')
    doc=w.doc('A',sha(path(stem,'0')))
    for k in w.rows:
        raw=w.source(k);t=np.arange((size(raw)-1)*4+1)/4
        x=sample7(raw,t)
        h,q,o,m=x
        # Derive moving hand stations from the original actor before changing bone lengths.
        p,_,_=rig.unpack(w.rows[k])
        g=np.stack([dot(p[:,j]-raw[2]-p[0,1]*Z,raw[3][:,:,1]) for j,s in HANDS],1)
        g+=np.stack([dot(off(raw[1][:,j],s,w.radius),raw[3][:,:,1]) for j,s in HANDS],1)
        st=interpolate(t,g)
        st[:,0]=np.clip(st[:,0],w.vertices[:,1].min()+.064,w.hold[1]-.115)
        st[:,1]=np.clip(st[:,1],st[:,0]+.115,w.hold[1]+.01)
        dy=np.clip(.003-floor(q,points(x)),-.021,.09)
        h[:,1]+=dy;o[:,1]+=dy
        x=seat(x,w,st)
        w.record(doc,k,x)
    w.save(doc,'A')
    reopened={}
    for k,c in w.rows.items():
        t,p,q,it,meta=get('B',named(stem,'A'),w.slot(k))
        a=it[w.key]
        x=(p[:,1],q,a[:,:3],matrix(a[:,3:7]))
        grip=grips(x,w)
        error=float(norm(grip[:,:,[0,2]]).max()*1000)
        assert error<.05 and len(t)==4*(c['frames']-1)+1 and meta['id']==c['id'],(k,error)
        reopened[k]=dict(id=c['id'],slot=w.slot(k),frames=len(t),gripMm=error)
    dump(WORKP/(stem+'-A.json'),dict(sha256=sha(path(stem,'A')),takes=reopened))
if __name__=='__main__':
    prototype(sys.argv[1])
