"""Build stand-alone A or B takes. The game preview only loads the selected two loadouts."""
from rig import *
from pack import donor, PIN, SOURCE
import sys
import re

def contact(stem,role,pos,props):
    # Pick an active interval on the physical tool, then test against the moving target at runtime.
    n=len(pos)
    if role not in ('attack','follow','jab','cross'):return {}
    start=round(n*(.29 if role=='follow' else .16))
    stop=round(n*.89)
    main=next((k for k in props if 'shield' not in k.lower()),None)
    special={'sickle_chain_throw':'weight','boomerang_throw':'boomerang','blowgun_shot':'dart','sling_whirl':'stone','harpoon_reel':'target'}
    if stem in special:main=next(k for k in props if special[stem] in k.lower())
    if stem in ['unarmed','sword_2h','axe_hammer_2h','axe_2h','spear_2h','banner_2h','staff_2h','scythe','dual','sword_shield_guard','sword_1h','axe_1h','dagger_wand_1h'] or stem in special:
        endpoints={};bases={}
        for k,m in props.items():
            if 'shield' in k.lower() or stem in special and k!=main:continue
            points=floats(PROPS[k]['vertices']).reshape(-1,3)
            axis=np.argmax(np.ptp(points,axis=0))
            ends=np.array([points[points[:,axis] <=points[:,axis].min()+.035].mean(0),
                           points[points[:,axis] >=points[:,axis].max()-.035].mean(0)])
            q=matrix(m[:,3:7])
            tips=q@ends.T+m[:,:3,None]
            side=int(np.argmax(np.max(tips[start:stop,2,:],0)))
            tip=tips[:,:,side]
            endpoints[k]=tip
            if stem not in special:bases[k]=tips[:,:,1-side]*.72+tip*.28
        if not endpoints:endpoints={'Left':pos[:,21],'Right':pos[:,44]}
        pts=np.stack(list(endpoints.values()),1)
        fit=pts[:,:,2]-np.abs(pts[:,:,0])*.7-np.abs(pts[:,:,1]-1.06)*.25
        i,j=np.unravel_index(np.argmax(fit[start:stop]),fit[start:stop].shape)
        i+=start
        mode='throw' if stem in special else 'melee'
        trajectory=pts[:,j]
        return dict(mode=mode,base=bases.get(list(endpoints)[j],trajectory).round(5).tolist(),key=list(endpoints)[j],tick=int(i),reach=round(float(trajectory[i,2]),4),trajectory=trajectory.round(5).tolist())
    if stem.endswith('_r'):main=next((k for k in props if 'right' in k.lower()),main)
    m=props[main];q=matrix(m[:,3:7])
    v=floats(PROPS[main]['vertices']).reshape(-1,3)
    axis=np.argmax(np.ptp(v,axis=0))
    tip=q@v[[v[:,axis].argmin(),v[:,axis].argmax()]].T+m[:,:3,None]
    trajectory=tip[:,:,int(np.argmax(tip[:,2].mean(axis=0)))]
    phase=.66 if role=='follow' else .53
    if stem.startswith('bow_'):phase=.74 if role=='follow' else .63
    i=round((n-1)*phase)
    return dict(mode='shot',key=main,tick=i,reach=4.5,trajectory=trajectory.round(5).tolist())

def align(pos,items,delta):
    pos[:,1:]+=delta[:,None]
    for v in items.values():v[:,:3]+=delta

def sole(pos,rot):
    # Support on the actual rigid foot and toe shells in the exported bind space.
    height=np.full(len(pos),np.inf)
    for j in (9,10,32,33):
        v=BODY['POSITION'][BODY['JOINTS_0'][:,0]==j]-POS[j]
        y=(rot[:,j,1]@BIND[j,:3,:3].T)@v.T
        height=np.minimum(height,pos[:,j,1]+y.min(1))
    return height

def polish(stem,role,t,pos,rot,items,event):
    # Keep the planted side, local rotations, fingers and weapon registration together.
    a=np.arange(len(t));delta=np.zeros((len(t),3));floor=sole(pos,rot)
    delta[:,1]=gaussian_filter1d(np.clip(.004-floor,-.065,.085),1.1)
    if role=='evade':delta[:,1]*=np.clip((.12-floor)*12,0,1)
    # Respect raised feet and roll arcs. Correct short excursions missed by smoothing.
    delta[:,1]*=np.clip((.085-floor)*25,0,1)
    delta[:,1]=np.maximum(.0015-floor,delta[:,1])
    if role=='follow' and np.ptp(pos[:,1,2])<.15:
        u=np.clip(a/(len(t)-1)/.55,0,1)
        delta[:,2]+=.82*u*u*(3-2*u)
    align(pos,items,delta)
    if event:
        # Retime the impulse, not the return. Preserve key order and all contacts.
        i=event['tick']
        h=np.exp(-((a[1:]-i)/max(2,len(t)*.10))**2)
        weights=1+.10*np.exp(-((a[1:]-i*.36)/max(2,i*.25))**2)-.35*h
        if event['mode']=='shot':weights=.6+.4*weights
        t=np.r_[0.,np.cumsum(np.diff(t)*weights)]
        t*=((len(a)-1)/30)/t[-1]
    return t

def build(version):
    library=donor()
    folder=OUT/version;folder.mkdir(exist_ok=True)
    rows=[]
    if version=='B':
        baseline=json.loads((OUT/'A/manifest.json').read_bytes())
        assert baseline['pins']==BANK['pins'] and len(baseline['rows'])==40
    for a in BANK['actors']:
        stem=a['stem'];source=readzip(stem);doc=Asset()
        assert sha(OUT/(stem+'.json.gz'))==a['digest']
        if version=='B':
            assert sha(OUT/'A'/(stem+'.glb'))==baseline['rows'][len(rows)]['sha256']
        for row in source.values():
            for item in row['props']:doc.add_prop(item)
        clips={}
        def add(role,t,pos,rot,items,meta):
            start=pos[0,1,2]
            align(pos,items,np.tile([0.,0.,-start],(len(t),1)))
            event=contact(stem,role,pos,items)
            before=sole(pos,rot)
            if version=='B':
                t=polish(stem,role,t,pos,rot,items,event)
                event=contact(stem,role,pos,items)
            if event:event.update(at=float(t[event['tick']]),times=t.round(6).tolist())
            assert np.all(np.diff(t)>0) and np.isfinite(pos).all()
            meta.update(hips=pos[:,1].round(5).tolist(),frames=len(t),duration=float(t[-1]),travel=round(float(pos[-1,1,2]),5),
                        floorMin=float(sole(pos,rot).min()),floorBefore=float(before.min()),event=event)
            doc.take(role,t,(pos,rot),items,meta)
            clips[role]=meta
        for role,row in source.items():
            pos,rot,items=unpack(row)
            add(role,np.arange(len(pos))/30,pos,rot,items,
                dict(id=row['id'],label=row['label'],source='828C',fullTake=a['digest']))
        if stem=='unarmed':
            for role,name in [('jab','Punch_Jab'),('cross','Punch_Cross')]:
                t,pos,rot=library(name)
                add(role,t,pos,rot,{},dict(id=name,label='刺拳' if role=='jab' else '後手直拳',source='Quaternius CC0',fullTake=PIN))
        doc.doc['asset']['extras']={'version':version,'loadout':stem,'sha256':a['digest'],'basis':'Y up, +Z forward, m'}
        target=folder/(stem+'.glb');doc.save(target)
        rows.append(dict(stem=stem,label=a['label'],sha256=sha(target),clips=clips))
        print(version,len(rows),stem,round(clips['attack']['event']['reach'],2),round(clips['follow']['event']['reach'],2),flush=True)
    record=dict(rows=rows,pins=BANK['pins'],joints=BONES,parents=PARENTS,version=version,
                license={'url':SOURCE,'sha256':PIN,'name':'Quaternius Universal Animation Library • CC0','clips':['Punch_Jab','Punch_Cross']})
    (folder/'manifest.json').write_text(json.dumps(record,ensure_ascii=False,allow_nan=False),encoding='utf8')

if __name__=='__main__':build('B' if '--refine' in sys.argv else 'A')

