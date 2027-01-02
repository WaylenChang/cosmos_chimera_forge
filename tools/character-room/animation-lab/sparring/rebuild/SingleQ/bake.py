"""Single-hand mannequin studies. Run from any directory with bank and stem."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from poles import *
import contact
from pose import bind_hand, palm_offset, solve
from motion import ramp, peak, spin, blend, mix

D=OUT/'SingleQ'
STEMS='dual dagger_wand_1h sword_1h sword_shield_guard axe_1h'.split()
def name(s,b):return s+'_sq'+b
def pathq(s,b):return OUT/'B'/(name(s,b)+'.glb')
def capture(s):
    f=D/(s+'.json.gz')
    a=json.load(gzip.open(f))
    assert a['pins']==rig.BANK['pins']
    PROPS.update(a['geos'])
    return [c for c in a['clips'].values() if 'ranged' not in c['id']]
def side(k):return 1 if 'left' in k or 'shield' in k else -1
def length(k):
    return float(floats(PROPS[k]['vertices']).reshape(-1,3)[:,1].max())
def classify(s,k):
    if not k.startswith('atk_') or s=='axe_1h':return ''
    if 'rise' in k or k.endswith(('jump_backward','roll_backward')):return 'forward'
    if s in STEMS[:2] and any(a in k for a in ['sweep','front','jump','roll','dash']):return 'reverse'
    return ''
def retitle(label,kind):
    if kind=='forward':return label.replace('上撈','正手直刺')
    if kind=='reverse':
        for old,new in [('橫切連斬','反手連刺'),('交錯砍','反手交錯刺'),('橫掃','反手側刺'),('下劈','反手下刺'),('直劈','反手下刺'),('縱劈','反手下刺')]:
            label=label.replace(old,new)
    return label
def build(s,b):
    raw=capture(s)
    actor=next(a for a in rig.BANK['actors'] if a['stem']==s)
    slots={v:k for k,v in actor['ids'].items()}
    doc=Asset()
    idle=next(c for c in raw if c['id']==actor['ids']['idle'])
    for prop in sorted(idle['props'],key=lambda x:side(x['key'])):doc.add_prop(prop)
    # The compatibility meshes have distinct names. Verify before sharing a socket.
    byside={side(k):k for k in doc.props}
    parent=sha(D/(s+'.json.gz')) if b=='0' else sha(pathq(s,'0' if b=='D' else 'D'))
    meta=doc.doc['asset']['extras']=dict(stage='SQ'+b,stem=s,revision={'0':26,'D':27,'Q':28,'T':29,'U':30}[b],
        control=sha(OUT/'B'/(s+'.glb')),parent=parent,props=list(doc.props),pins=rig.BANK['pins'],
        rate=120,transitions={'ready':{'ready':[]}},combinations={})
    for c in raw:
        uid=c['id'];k=uid[4:].replace('_'+s,'');slot=slots.get(uid,k)
        assert uid in catalog['actions'] and uid in catalog['combo']
        p,r,it=rig.unpack(c)
        q=r@transpose(rig.BIND[:,:3,:3]);h=p[:,1].copy()
        origin=h[0]*[1,0,1];h-=origin
        n=(len(h)-1)*4+1;t=np.arange(n)/120;u=t/t[-1]
        items={}
        for key,v in it.items():
            dest=byside[side(key)]
            assert np.allclose(v[:,7],1) or (s=="sword_1h" and side(key)==1 and not v[:,7].any())
            assert PROPS[dest]['vertices']==PROPS[key]['vertices'],key
            H,Q,o,m=sample7((h,q,v[:,:3]-origin,matrix(v[:,3:7])),t*30)
            emit(items,dest,o,m,round(v[0,7]))
        h,q=H,Q
        kind=classify(s,k) if b!='0' else ''
        dual=s=='dual';shield=1 in byside and not dual and items[byside[1]][0,7]>0
        attack=k.startswith('atk_')
        multi=dual and ('melee' in k or 'dash' in k)
        lead=1 if k.endswith(('_l','_left')) else -1
        at=.755 if 'roll' in k else .65 if 'jump' in k else .59 if 'rise' in k else .48 if multi else .53
        wind=peak(u,at-.34,at-.18,at)
        hit=peak(u,at-.2,at,at+.23)
        guard=k.startswith('def_') or 'block' in k
        load=peak(u,.17,.45,.74) if guard else u*0
        if b!='0':
            if b in ('Q','T','U'):
                # Shift the pelvis against fixed donor ankle targets.
                feet=fk(q,h)
                slip=wind-.54*hit if attack else peak(u,.04,.41,.94) if guard or 'roll_backward' in k else u*0
                if dual:h+=col(-lead*.098*slip,-.054*abs(slip),-.043*slip)
                if shield:h+=col(.036*load,-.048*load,-.062*load)
                if kind:h+=col(0*hit,-.026*wind,.043*hit)
                for j in [7,30]:
                    root=fk(q,h)[:,j]
                    target=feet[:,j+2].copy()
                    if b=='U':
                        # Anchor sustained support only. Allow short toe-offs and landings.
                        verts=BODY['POSITION'][BODY['JOINTS_0'][:,0]==j+2]-POS[j+2]
                        sole=target[:,1]+(q[:,j+2,1]@verts.T).min(1)
                        low=sole<np.minimum(.032,.012+np.minimum(0,floor(q,feet)))
                        shift=np.zeros_like(target)
                        for i0,i1 in np.flatnonzero(np.diff(np.r_[False,low,False])).reshape(-1,2):
                            if i1-i0<7:continue
                            support=target[i0:i1]
                            offset=(np.median(support,axis=0)-support)*[1,0,1]
                            shift[i0:i1]=offset*np.minimum(1,.065/np.maximum(norm(offset),1e-6))[:,None]
                        target+=smooth(shift,3,axis=0,mode='nearest')
                    solve(q,j,root,target,feet[:,j+1]+mul(q[:,j],[0,0,.15]))
                turn=lead*(17*wind-13*hit) if kind else -12*load if shield else 14*slip if dual else u*0
                for j in range(2,7):
                    q[:,j]=spin(0,turn*min(1,(j-1)/3),0)@q[:,j]
                for j in [11,34]:q[:,j]=spin(0,turn,0)@q[:,j]
            h[:,1]+=np.maximum(0,.001-floor(q,fk(q,h)))
        turns={};tips={};beats={}
        for key,v in list(items.items()):
            sign=side(key);j=14 if sign==1 else 37
            o=v[:,:3];m=matrix(v[:,3:7]);p=fk(q,h)
            active=kind and (sign==lead or not dual or multi) and 'shield' not in key
            a=at+(.18 if multi and sign!=lead else 0)
            flip=u*0
            if b!='0' and v[0,7]>0:
                if active:
                    rev=kind=='reverse'
                    lateral='sweep' in k or 'dash' in k or k.endswith(('left','right'))
                    # Leave the airborne/rolling entry intact until the striking arm clears.
                    start=a-(.32 if 'roll' in k else .41)
                    end=min(.995,a+.39)
                    pose=ramp(u,start,start+.14)*(1-ramp(u,end-.14,end))
                    if rev:flip=ramp(u,start+.015,a-.135)*(1-ramp(u,a+.105,end-.012))
                    thrust=peak(u,a-.145,a,min(a+.22,.985))
                    draw=peak(u,start,a-.155,a)
                    x=sign*(.12+.17*draw-.15*thrust)
                    if not dual and k.endswith(('_l','left')):x+=.21*draw
                    height=(-.12+.21*draw+.08*thrust if lateral else -.105+.275*draw+.17*thrust) if rev else -.18+.13*thrust
                    target=p[:,j-2]+col(x,height,.32-.09*draw+.29*thrust)
                    pitch=(-53 if lateral else -37) if rev else 89
                    yaw=(26 if k.endswith(('_l','left')) else -26) if lateral and not dual else -sign*14
                    # The handle pivots about the palm normal while thumb and index retain it.
                    base=spin(20+(pitch-20)*thrust-20*draw,yaw*thrust,sign*(-14+13*thrust))
                    ref=np.array([[0.,sign,0],[0,0,1],[sign,0,0]])
                    hand=base@ref
                    native=grip_frame(sign,m[:,:,1],m[:,:,2])
                    if b in ('Q','T','U'):
                        # Use one hemisphere over the full ingress/egress, even near 180 degrees.
                        qa,qb=quat(native),quat(hand)
                        left=round((start+.07)*(n-1));right=round((end-.07)*(n-1))
                        for region,idx in [(u<a,left),(u>=a,right)]:
                            if np.dot(qa[idx],qb[idx])<0:qa[region]*=-1
                        hand=matrix(mix(qa,qb,pose))
                    else:hand=blend(native,hand,pose)
                    o=mix(o,target,pose)
                    o=bind_hand(q,p,j,sign,o,hand)
                    hinge=spin(0,sign*180*flip,0)
                    m=hand@hinge@ref.T
                    opening=np.sin(np.pi*flip)**2
                    old=q[:,j+1:j+16].copy()
                    fingers(q,j,sign,hand,opening*.88)
                    q[:,j+1:j+7]=old[:,:6]
                    beats[key]=round(a*(n-1))
                else:
                    if b=='U' and s=='sword_1h' and k=='wpn_block':
                        # The compatibility slot actually mounts a shield. Keep its inside lane clear.
                        if sign==-1:
                            m=spin(-19*load,-46*load,0)@m
                            o=o+col(-.075*load,.055*load,-.04*load)
                        else:
                            o=o+col(.115*load,.04*load,.07*load)
                    if 'shield' in key and b in ('Q','T','U'):
                        cover=load if guard else wind if attack else u*0
                        o=o+col(-.054*cover+.10*hit*bool(kind),.075*cover,.095*cover-.066*load)
                        m=spin(0,-11*cover,0)@m
                    if dual and kind:
                        o=mix(o,p[:,j-2]+col(.18*sign,-.09,.34),hit)
                        m=blend(m,spin(25+hit*9,sign*25,sign*-19),hit)
                    hand=grip_frame(sign,m[:,:,1],m[:,:,2])
                    o=bind_hand(q,p,j,sign,o,hand)
                if b in ('Q','T','U'):
                    # Preserve the relative handle pivot, filter arm winding separately
                    # from blade accents, then re-seat the tool on the actual FK palm.
                    local=transpose(hand)@m
                    for ix in (j-2,j-1,j):
                        turns0=quat(q[:,ix])
                        q[:,ix]=matrix(smooth(turns0,(4.8 if ix!=j else 2.7) if b=='U' else (3.5 if ix!=j else 2.3),axis=0,mode='nearest'))
                    if b in ('T','U'):
                        # A nearly straight elbow leaves axial rotation underdetermined.
                        # Parallel transport the twist, then ease toward the wrist over a longer interval.
                        for ix in (j-2,j-1):
                            frame=q[:,ix]
                            axis=frame[:,:,0]
                            guide=frame.copy()
                            for i,step in enumerate(aim(axis[:-1],axis[1:])):
                                guide[i+1]=step@guide[i]
                            a0=guide[:,:,1];a1=frame[:,:,1]
                            twist=np.unwrap(np.arctan2(dot(np.cross(a0,a1),axis),dot(a0,a1)))
                            q[:,ix]=R.from_rotvec(axis*smooth(twist,9,mode='nearest')[:,None]).as_matrix()@guide
                    correction=q[:,j]@transpose(hand)
                    q[:,j+1:j+16]=correction[:,None]@q[:,j+1:j+16]
                    o=fk(q,h)[:,j]+palm_offset(q[:,j],sign)
                    m=q[:,j]@local
                emit(items,key,o,m)
            turns[key]=flip.round(5).tolist()
            if 'shield' not in key:tips[key]=o+length(key)*m[:,:,1]
        if b in ('T','U'):
            contact.clear(q,fk(q,h),items)
            for key in tips:
                v=items[key]
                tips[key]=v[:,:3]+length(key)*matrix(v[:,3:7])[:,:,1]
        event={}
        if attack:
            key=byside[lead if dual else -1];tip=tips[key]
            score=tip[:,2]-h[:,2]*.5-.42*abs(tip[:,0])-.22*abs(tip[:,1]-1.1)
            tick=beats.get(key,int(np.argmax(np.where((u>.16)&(u<.88),score,-100))))
            event=dict(mode='melee',key=key,tick=tick,at=t[tick],times=t.tolist(),reach=float(tip[tick,2]),
                trajectory=tip.round(6).tolist(),base=items[key][:,:3].round(6).tolist(),accents=beats)
        title=c['label']
        if b=='U' and title==uid:title=actor['label']+('・相容格擋' if 'block' in k else '・相容待機')
        info=dict(id=uid,label=retitle(title,kind),route=k,source='828C',donors=[uid],frames=n,duration=t[-1],
            inputFrames=[0,c['frames']-1],mounted=[a['name'] for a in c['props']],grip=kind,turns=turns,
            event=event,hips=h.round(6).tolist(),delta=((h[-1]-h[0])*[1,0,1]).tolist(),travel=h[-1,2],
            start='ready',end='ready',note=uid+' · 828C / '+b)
        doc.take(slot,t,(fk(q,h),q),items,info)
    out=pathq(s,b)
    assert not out.exists(),out
    tmp=out.with_suffix('.partial');doc.save(tmp);tmp.rename(out)
    print(s,b,len(raw),sha(out),flush=True)
if __name__=='__main__':
    for s in sys.argv[2:] or STEMS:build(s,sys.argv[1])

