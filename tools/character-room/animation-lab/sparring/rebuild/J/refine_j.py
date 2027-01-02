"""Refine sharp turns on the checked J prototype. Keep I's exact public cuts."""
from arc_j import *
from clearance_j import correct,weight,palm,steer
import csv

def check_clear(w,z,k,locked,stats):
    if not stats['crossings']:return z
    if not w.spin:return None
    # Route the working head away from the leading forearm in the follow-through.
    events=collisions(w,z)
    if len(events)!=1:return None
    (tag,ticks),=events.items()
    if 'Arm' not in tag:return None
    if tag=='RightLowerArm/head':
        env=weight(min(ticks)*.5,max(ticks)*.5,locked,size(z),22)
        for amount in (.065,-.065,.14,-.14,.24,-.24):
            y=copy7(z);bend(y,37,env*amount)
            if not collisions(w,y):return y
        return None
    if 'Left' not in tag:return None
    env=weight(min(ticks)*.5,max(ticks)*.5,locked,size(z),22)
    for d,turn in [(-.018,0),(0,.18),(.023,0),(0,-.17)]:
        y=palm(w,z,env,d,turn,0)
        if y is not None and not collisions(w,y):return y
    for theta,offset in [(.06,.32),(.09,.2),(.13,.2),(.21,.135)]:
        y=steer(w,z,env,theta,offset,round((min(ticks)+max(ticks))*.25))
        if y is not None and not collisions(w,y):return y
    return None

def unwind_port(x,sigma,index=14):
    y=copy7(x);p=points(x);j=index
    u=unit(p[:,j]-p[:,j-2])
    a=winding(u,project(p[:,j-1]-p[:,j-2],u))
    swing=a[20:]-a[:-20];i=np.argmax(abs(swing))
    t=np.arange(size(y))
    env=(np.exp(-((t-i)/12)**2)-np.exp(-((t-i-20)/12)**2))*quint((t-1)/12)*quint((t[-1]-t-1)/12)
    bend(y,j,sigma*np.sign(swing[i])*env)
    return y

def refine(w,k,x,e,r,locked):
    def cost(y,s):
        return 15*high(y)+s['step']*1.4+max(0,s['step']-12)*2+max(0,s['elbow']-126)*.65+s['armJerkMm']*.75+s['tipStep']*1.8
    score=cost(x,r);best=x;record=None
    combo=e.get('combo');before=high(x)
    if w.sword:choices=[('elbow',3.2),('elbow',5.)]
    elif combo:choices=[('coupled',4.5),('coupled',6.5),('hand',3.)]
    else:choices=[('coupled',2.45),('coupled',3.35),('hand',3.),('hand',5.8)]
    if combo and r['elbow']>140:choices+=[('plane',d) for d in (.15,.26,.38,.48)]
    if k.endswith('_roll_backward') and not combo and w.family=='hammer':choices.append(('hand',8.))
    if k.endswith('__roll_backward') and combo and 'dash' in k:choices.append(('coupled',8.))
    for mode,sigma in choices:
        z=take(w,x,locked,sigma,mode) if mode!='plane' else unwind_port(x,sigma)
        if z is None:continue
        test,_=measure(w,z,e)
        if test['crossings']:
            z=check_clear(w,z,k,locked,test)
            if z is None:continue
            test,_=measure(w,z,e)
        if test['crossings'] or test['floorMm']<min(.12,r['floorMm']-.06):continue
        if high(z)>before+.025 or test['armJerkMm']>r['armJerkMm']+.45:continue
        if test['elbow']>max(126,r['elbow']+.35) or test['step']>max(10,r['step']+.25):continue
        if test['nativeGripMm']>max(r['nativeGripMm']+.01,.15) or test['halfGripMm']>max(.45,r['halfGripMm']+.075):continue
        if test['tipStep']>r['tipStep']+.12:continue
        if not w.sword:
            g=grips(z,w)[:,:,1]
            old=grips(x,w)[:,:,1]
            if g[:,0].min()<min(old[:,0].min()-.001,w.ends[0]+.039):continue
            if (g[:,1]-g[:,0]).min()<min((old[:,1]-old[:,0]).min()-.001,.08):continue
        if any(np.max(abs(a[locked]-b[locked]))>1e-6 for a,b in zip(z,x)):continue
        d=norm(w.tip(z)-w.tip(x))
        if d.max()>(.105 if combo else .077):continue
        if e['event']:
            beats=e.get('beats') or [e['event']['tick']]
            if d[beats].max()>.033:continue
            if test['angle']<r['angle']-3.5:continue
            v=np.array(r['velocityAt']);v2=np.array(test['velocityAt'])
            if norm(v-v2)>max(.45,norm(v)*.16):continue
            if w.family=='spear' and v[2]>0 and v2[2]<=0:continue
        value=cost(z,test)
        if value<score-.45:
            score=value;best=z;record=[mode,sigma,float(d.max()),float(high(z)-before)]
    return best,record

def main(stem):
    w=config(stem);dest=path(stem,'J');digest=sha(dest)
    raw=ROOT_J/'prototype';raw.mkdir(exist_ok=True)
    f=ROOT_J/(stem+'.json')
    data=json.loads(f.read_bytes())
    assert data['hash']==digest and data['oldHash']==sha(path(stem,'I'))
    if not (raw/f.name).exists():(raw/f.name).write_bytes(f.read_bytes())
    assert json.loads((raw/f.name).read_bytes())['hash']==digest
    prev=load(dest);meta={a['name']:a['extras'] for a in prev['animations']}
    doc=Asset();doc.add_prop(w.prop);doc.doc['asset']['extras']=prev['asset']['extras']
    doc.doc['asset']['extras']['directionJ'].update(prototype=digest,passName='local arm arcs')
    w.entries=meta;w.templates={r:meta[k] for r,k in w.roles.items()}
    locked=pins(w)
    shots={};log={};whole=w.roles[WH]
    def one(k):
        if k in shots:return shots[k]
        x,e=read(w,k,True);r=data['cases'][k]['after']
        if r['step']>13 or r['elbow']>135 or r['armJerkMm']>14 or high(x)>1.18:
            z,rec=refine(w,k,x,e,r,locked[k])
            if rec:
                log[k]=rec
                print(stem,k,rec,flush=True)
                x=z
        return x
    for k in w.roles.values():
        if k!=whole:shots[k]=one(k)
    combine_phases(w,shots)
    for i,(k,e) in enumerate(meta.items()):
        x=one(k)
        store(doc,w,k,x,e);e['revision']=23
        if i%100==0:print(stem,i,len(log),flush=True)
    if not (raw/dest.name).exists():(raw/dest.name).write_bytes(dest.read_bytes())
    assert sha(raw/dest.name)==digest
    dump(ROOT_J/(stem+'-arc.json'),dict(prototype=digest,changed=log))
    w.save(doc,'J') if not w.sword else save_sword(doc,dest)
if __name__=='__main__':main(sys.argv[1])
