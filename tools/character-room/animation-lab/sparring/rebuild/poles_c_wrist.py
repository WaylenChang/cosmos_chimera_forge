"""Bounded second look at difficult C transitions. Keep the first complete readback."""
from poles_c import *
from poles_c_check import verify
import shutil

PREV=CROOT/'pre-wrist'

def curve(base,w,free,amount):
    # Fair palm azimuth and elbow direction independently of tool roll.
    x=copy7(base)
    p=points(x);h,q,o,m=x
    axis=m[:,:,1];st=grips(x,w)[:,:,1];chest=q[:,4]
    for i,(j,s) in enumerate(HANDS):
        origin=p[:,j-2];v=q[:,j,:,0]
        theta=np.unwrap(np.arctan2(dot(v,m[:,:,2]),dot(v,m[:,:,0])))
        v=rotate(axis,m[:,:,0],-mix(theta,filtered(theta,amount),free))
        wrist=wrist_rotation(v,axis)
        end=o+st[:,i,None]*axis-off(wrist,s,w.radius)
        line=unit(end-origin);d=norm(end-origin)
        span=(.24**2-.223**2+d*d)/(2*np.maximum(.001,d))
        a=unit(p[:,j]-origin)
        bend=project(p[:,j-1]-origin,a)
        local=mul(transpose(chest),bend)
        pole=project(mix(bend,mul(chest,filtered(local,amount)),free),line)
        elbow=origin+span[:,None]*line+np.sqrt(np.maximum(0,.24**2-span**2))[:,None]*pole
        for k,vector in [(j-2,elbow-origin),(j-1,end-elbow)]:
            guide=blend(q[:,k],chest@median_smooth(transpose(chest)@q[:,k],amount),free)
            q[:,k]=aim(s*guide[:,:,0],unit(vector))@guide
        digits(q,j,s,wrist,axis,w.radius)
    for a,b in zip(x,base):a[free==0]=b[free==0]
    return x

def balance(x,w,e):
    p=points(x);i=e['swingFirst']
    g=p[:,i];line=(g-p[:,41-i])*Z
    mass=shift_load(x,w)
    f=dot(mass-p[:,41-i],line)/np.maximum(.001,dot(line,line))
    return f[int((len(f)-1)*.14)]<.5<f[int((len(f)-1)*.565)]


# A full turn in a wrapped palm angle can reverse the wrist in the middle of a
# transition. Compare the two paths on the circle using exactly the same ends.
def unwrap_left(base,w,width,loop=True):
    x=copy7(base);p=points(x)
    h,q,o,m=base;axis=m[:,:,1];n=len(h)
    t=np.arange(n);free=window(t,1,11,n-12,n-2)
    j=14
    fore=unit(p[:,j]-p[:,j-1])
    v=q[:,j,:,0]
    angle=section(fore,v);at=angle.argmax()
    refDir=project(filtered(fore,4),axis)
    target=np.unwrap(np.arctan2(dot(np.cross(v,refDir),axis),dot(v,refDir)))
    target-=np.round(target[at]/(2*np.pi))*2*np.pi
    envelope=window(t,max(1,at-width*2),at-width*.55,at+width*.55,min(n-2,at+width*2))
    amount=free*envelope
    phase=np.unwrap(np.arctan2(dot(v,m[:,:,2]),dot(v,m[:,:,0])))
    step=np.sign(phase[min(n-1,at+12)]-phase[max(0,at-12)])
    a,b=max(2,at-width),min(n-3,at+width)
    if loop:phase-=step*2*np.pi*quint((t-a)/(b-a))
    phase=mix(phase,filtered(phase,5),amount)
    refreshed=rotate(axis,m[:,:,0],-phase)
    if not loop:refreshed=rotate(axis,v,filtered(target,2.5).clip(-2.6,2.6)*amount)
    x[1][:,j]=wrist_rotation(refreshed,axis)
    solve(x,base,w,amount,grips(base,w)[:,:,1],.52,.32,False)
    return x


def polish_link(w,parts,base,row,e,retwist=False):
    old=motion_cost(base)
    n=size(base);t=np.arange(n)
    free=quint(np.minimum(t-1,n-2-t)/min(10,n*.14))
    slew=window(t,1,8,n-9,n-2)
    gr=row['midGripMm'];hits=row['crossingSamples']
    first,last=row['loadProjection'];hold=first<.5<last
    best=None;best_gain=.2
    def assess(z,method):
        nonlocal best_gain,best
        if norm(grips(z,w)[:,:,[0,2]]).max()>.000006:return
        arm=motion_cost(z)
        if np.any(arm>np.maximum([95 if retwist else 91,18,20,76],old*[1,1.04,1.03,1.04]+.02)):
            # For a severe inversion, compare the actual displacement of the elbow
            # as well as its bend plane when the arm passes close to extension.
            if not (old[0]>127 and arm[0]<97 and old[2]>53 and arm[2]<31 and arm[1]<26 and arm[3]<84):return
        if hold and not balance(z,w,e):return
        c,g,f,d,y=check(w,z,parts)
        if c>hits or g>max(1.36,gr+.015) or f<-.001 or y<min(row['minBodyMm'],0)-.01:return
        score=(hits-c)*1.25+4*(gr-g)+np.dot(np.maximum(old,[64,10,9,45])-np.maximum(arm,[64,10,9,45]),[.22,.1,.17,.055])
        if score>best_gain:
            best_gain=score
            best=(z,dict(method=method,contacts=c,midGrip=g,arm=arm.tolist(),floor=f))
    if retwist:
        if row['wristDeg'][0]>110:
            for width in (15,10,21):
                for loop in (True,False):
                    z=unwrap_left(base,w,width,loop)
                    assess(z,'unwrap')
                    assess(curve(z,w,slew,2.7),'unwrap-curve')
                    if w.family=='banner':
                        pivot(z,w,free)
                        assess(curve(z,w,slew,2.7),'unwrap-pivot')
        if gr>3.6:
            for style in (0,1):
                z=adjust(base,w,free,style,True)
                assess(z,'reseat')
                assess(curve(z,w,slew,2.1),'reseat-curve')
        return best
    assess(curve(base,w,slew,2.25),'curve')
    for style in [0,1,2]:
        if best and best[1]['contacts']==0 and best[1]['midGrip']<1.3 and best[1]['arm'][0]<100:break
        if style==0:z=adjust(base,w,free,0,True)
        if style==1:z=carried(base,w,free,0)
        if style==2:z=adjust(base,w,free,1,True)
        tag=['redirect','carry2','tuck'][style]
        assess(z,tag)
        assess(curve(z,w,slew,2.3),tag+'-curve')
        if style==1 and old[0]>115:assess(adjust(z,w,free,0,True),'carry-seat')
    return best

def refine_links(stem,retwist=False):
    snapshot=CROOT/'pre-twist' if retwist else PREV
    snapshot.mkdir(exist_ok=True)
    w,parts=setup(stem)
    bank=path(stem,'C')
    for file in [bank,CROOT/(stem+'-edits.json'),CROOT/(stem+'-audit.json')]:
        if not (snapshot/file.name).exists():shutil.copyfile(file,snapshot/file.name)
    before=json.loads((snapshot/(stem+'-audit.json')).read_bytes())
    assert sha(snapshot/bank.name)==before['hashes']['C']
    prior=json.loads((WORKP/(stem+'-audit.json')).read_bytes())
    edits=json.loads((snapshot/(stem+'-edits.json')).read_bytes())
    doc=w.doc('B',prior['hashes']['B'])
    source=load(snapshot/bank.name)
    doc.doc['asset']=source['asset']
    doc.doc['asset']['extras']['twistParent' if retwist else 'wristParent']=before['hashes']['C']
    accepted={}
    for idx,animation in enumerate(source['animations']):
        entry=animation['extras'];k=animation['name']
        times,p,q,it,_=get(snapshot.relative_to(OUT).as_posix(),named(stem,'C'),k)
        prop=it[w.key];x=p[:,1],q,prop[:,:3],matrix(prop[:,3:7])
        if entry['transition']:
            r=before['transitions'][k];b=prior['transitions'][k]
            first,last=b['loadProjection'];a,z=r['loadProjection']
            if not retwist and first<.5<last and not a<.5<z:
                # Keep B's weight transfer where a small arm change cost the receiving step.
                if b['crossingSamples']==r['crossingSamples'] and b['midGripMm']<2.1 and max(b['wristDeg'])<99:
                    x,_=read_stage(w,'B',k)
                    r=b;edits.pop(k,None)
            eligible=max(r['wristDeg'])>112 or r['midGripMm']>2.55 or r['crossingSamples']>=7 or max(r['elbowStepDeg'])>13
            if retwist:eligible=max(r['wristDeg'])>120 or r['midGripMm']>3.6
            if eligible:
                result=polish_link(w,parts,x,r,entry,retwist)
                if result:
                    x,info=result
                    edits[k]=accepted[k]=info
        items={};emit(items,w.key,x[2],x[3])
        doc.take(k,times,(points(x),x[1]),items,entry)
        if idx%50==0:print(stem,'wrist',idx,len(accepted),flush=True)
    w.save(doc,'C')
    dump(CROOT/(stem+'-edits.json'),edits)
    dump(CROOT/(stem+('-twist.json' if retwist else '-wrists.json')),accepted)
    filedata.cache_clear()
    verify(stem)
    if retwist:
        final=json.loads((CROOT/(stem+'-audit.json')).read_bytes())
        for k,row in final['transitions'].items():
            parent=before['transitions'][k]
            assert row['crossingSamples']<=parent['crossingSamples'],k
            if k not in accepted:
                assert abs(row['midGripMm']-parent['midGripMm'])<.001,k
                assert np.max(abs(np.array(row['wristDeg'])-parent['wristDeg']))<.005,k

if __name__=='__main__':refine_links(sys.argv[1],'twist' in sys.argv)
