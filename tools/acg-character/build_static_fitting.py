"""Build an isolated fitting prototype from a sealed static GLB and existing motion data."""
import json, struct, hashlib, copy, re, sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[2]
art=root/'Art/_incoming/astraArt18'
from fitting_wardrobe import owner, LABELS, SKIN, add_options
from rain_retarget import RainRig, PROFILES, CAT, ROEN_HEAD_DROP
from fitting_digits import bind as bind_digits
donor=art.parent/'current/pass40b/amemori_sumiha/candidate/chr_protagonist_amemori_sumiha.glb'
def read(p):
    with p.open('rb') as f:
        f.seek(12)
        size,kind=struct.unpack('<II',f.read(8))
        assert kind==0x4e4f534a
        doc=json.loads(f.read(size))
        f.read(8)
        return doc,f.read()

def build(role):
    if role not in {'roen','yeh_chengxi','amemori_sumiha'}:raise ValueError(role)
    src=art/role/'final.glb'
    expected=json.loads((art/(role+'.seal.json')).read_text())
    required = [Path(role)/name for name in ('final.glb','final.blend','beauty.png')]
    if any(hashlib.sha256((art/k).read_bytes()).hexdigest()!=expected.get(str(k)) for k in required):
        raise ValueError('unsealed source')
    g,b=read(src)
    receipt=dict(sha256='7cd0e9d95fffd29073aeb459dd1f48e943ed93a86cbf7e315e4b6e711817e8a8')
    if hashlib.sha256(donor.read_bytes()).hexdigest()!=receipt['sha256']:
        raise ValueError('Amemori Profile hash mismatch')
    d,db=read(donor)
    rig=RainRig(d,db,role)
    rig.plan.clear()  # Preserve synchronized helper tracks.
    shoulder,arm_y,elbow_x,wrist_x,_,hip_y,knee_y,ankle_y,_,head_y=PROFILES[role]
    data=bytearray(b)
    def add(raw,meta):
        data.extend(bytes(-len(data)%4))
        view=len(g['bufferViews'])
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(raw)))
        data.extend(raw)
        g['accessors'].append(dict(meta,bufferView=view,byteOffset=0))
        return len(g['accessors'])-1
    def array(a,typ):
        return add(a.tobytes(),dict(componentType=5126,type=typ,count=len(a)))
    cache={}
    def transfer(i):
        if i not in cache:
            a=d['accessors'][i]
            v=d['bufferViews'][a['bufferView']]
            assert not v.get('byteStride') and not a.get('byteOffset')
            p=v.get('byteOffset',0)
            cache[i]=add(db[p:p+v['byteLength']],a)
        return cache[i]
    skin=copy.deepcopy(d['skins'][0])
    joints=skin['joints']
    lookup={d['nodes'][i]['name']:k for k,i in enumerate(joints)}
    nodes=g['nodes']
    mapping={n:len(nodes)+k for k,n in enumerate(joints)}
    for i in joints:
        n=copy.deepcopy(d['nodes'][i])
        if 'children' in n:n['children']=[mapping[j] for j in n['children'] if j in mapping]
        nodes.append(n)
    skin['joints']=list(mapping.values())
    skin['inverseBindMatrices']=array(rig.ibm,'MAT4')
    g['skins']=[skin]
    g['scenes'][0]['nodes'].append(mapping[joints[0]])
    g['animations']=[]
    for clip in d['animations']:
        if not clip['name'].startswith('chr_'):continue
        channels=[];samplers=[]
        if clip['name'] in rig.plan:
            times,tracks=rig.motion(clip['name'])
            timer=add(times.tobytes(),dict(type='SCALAR',componentType=5126,count=len(times),min=[0],max=[float(times[-1])]))
            for i,path,values in tracks:
                assert np.isfinite(values).all()
                channels.append(dict(sampler=len(samplers),target=dict(node=mapping[i],path=path)))
                samplers.append(dict(input=timer,output=array(values,'VEC4' if path=='rotation' else 'VEC3')))
            g['animations'].append(dict(name=clip['name'],channels=channels,samplers=samplers))
            continue
        for c in clip['channels']:
            t=c['target']
            if t['node'] not in mapping or t['path']=='weights':continue
            channels.append(dict(sampler=len(samplers),target=dict(t,node=mapping[t['node']])))
            s=clip['samplers'][c['sampler']]
            output=transfer(s['output'])
            if t['path']=='translation' and t['node'] in rig.shift:
                a=g['accessors'][output]
                off=g['bufferViews'][a['bufferView']]['byteOffset']
                v=np.frombuffer(data,'<f4',a['count']*3,off).reshape(-1,3).copy()
                if s.get('interpolation')=='CUBICSPLINE':v[1::3]+=rig.shift[t['node']]
                else:v+=rig.shift[t['node']]
                output=array(v,'VEC3')
            samplers.append(dict(s,input=transfer(s['input']),output=output))
        if channels:g['animations'].append(dict(name=clip['name'],channels=channels,samplers=samplers))
    def weights(p,name,layer,group=None,slot=None):
        x,y,z=p.T
        a=abs(x)
        def ramp(v,l,h):
            t=np.clip((v-l)/(h-l),0,1)
            return t*t*(3-2*t)
        w=np.zeros((len(x),len(joints)),np.float32)
        def put(b,v):w[:,lookup[b]]=v
        if layer=='hair' or layer=='face':
            put('Head',1)
        else:
            leg=1-ramp(y,hip_y-.08,hip_y+.055)
            if y.mean()>.56 and re.search('pouch|compass|netting|mug|tile|puzzle|belt|case|charm|rucksack|pack|strap|bag',name,re.I):leg=leg*0
            arm=ramp(a,shoulder-.025,shoulder+.05)*ramp(y,1.11,1.25)*(1-ramp(y,1.39,1.46))
            if name=='Surface':
                # Blend the deltoid into the clavicle while the arm lowers.
                arm=ramp(a,shoulder-.060,shoulder+.065)*ramp(y,arm_y-.121,arm_y-.031)*(1-ramp(y,arm_y+.055,arm_y+.095))
                # Transition farther down the inner thigh. A lateral mask alone
                # pulls adjacent vertices toward opposite hips during deep flexion.
                lateral=np.minimum(a,.150)
                # At the midline the pelvis alone carries the continuous skin.
                distance=np.clip((hip_y-.086+.98*lateral-y)/(.168+.38*lateral),0,1)
                # Let distal skin follow the femur sooner, reducing leverage
                # on the inner thigh while the leg is folded against the torso.
                leg=distance*(2-distance)
            if re.search('pack|strap|bag|rucksack|pouch|hood|collar',name,re.I):arm=arm*0
            if role=='amemori_sumiha' and group in {'07','08','09','12','13'}:
                arm=arm*0
                leg=leg*0
            if role=='amemori_sumiha' and group=='05':
                arm=ramp(a,.122,.198)
                leg=leg*0
            if slot in ('middle','inner','outer'):
                # Distinguish a hanging sleeve from the torso even below the armpit.
                sleeve = group=='05' or name in ('Balloon sleeve','Cuff facing','Cuff stay','Rib knit',
                    'Puffed cotton','Arm patch','Cuff lining','Cuff seam','Turnback','Patch','Service stripe')
                arm = ramp(a,shoulder-.046,shoulder+.058) if sleeve else np.zeros_like(a)
                leg = np.zeros_like(a)
            if slot=='bottoms':
                arm=np.zeros_like(a)
                # No left/right discontinuity along the shared crotch or skirt panel.
                leg=(1-ramp(y,hip_y-.165,hip_y+.072))*ramp(a,.0,.098)
                if group in ('08','09'):
                    # Share the same gradual hem response across pleats and piping.
                    leg=(1-ramp(y,hip_y-.235,hip_y+.082))*ramp(a,0,.185)*.68
                split_leg = name in ('Bermudas','Trouser leg','Turn-up','Cuffed hem','Utility strap',
                    'Thigh harness','Thigh buckle','Hip pocket','Pouch mount','Pocket binding','Pocket flap',
                    'Map flap','Map wallet','Map tape','Map keeper','Patch pocket','Pressed seam','Fold',
                    'Bellows','Storm flap','Flap shadow','Utility tape','Piping','Insert','Marker','Snap')
                if split_leg:
                    leg=1-ramp(y,hip_y-.175,hip_y+.057)
            for full,sign in [('Left',x>=0),('Right',x<0)]:
                ankle=ramp(y,ankle_y-.05,ankle_y+.05)
                knee=ramp(y,knee_y-.075,knee_y+.075)
                elbow=ramp(a,elbow_x-.06,elbow_x+.06)
                wrist=ramp(a,wrist_x-.038,wrist_x+.022)
                if name=='Surface':
                    wrist=ramp(a,wrist_x-.052,wrist_x+.038)
                    knee=ramp(y,knee_y-.094,knee_y+.094)
                if slot=='bottoms' and split_leg:
                    sign=(x.mean()>=0) if full=='Left' else (x.mean()<0)
                put(full+'UpperLeg',sign*leg*knee)
                put(full+'LowerLeg',sign*leg*(ankle-knee))
                put(full+'Foot',sign*leg*(1-ankle))
                put(full+'UpperArm',sign*arm*(1-elbow))
                put(full+'LowerArm',sign*arm*(elbow-wrist))
                put(full+'Hand',sign*arm*wrist)
            torso=1-arm-leg
            spine=ramp(y,.94,1.075)
            chest=ramp(y,1.075,1.20)
            head=ramp(y,head_y-.075,head_y+.005)
            put('Hips',torso*(1-spine))
            put('Spine',torso*(spine-chest))
            upper=ramp(y,1.20,1.265)
            put('Chest',torso*(chest-upper))
            neck=0
            if name=='Surface':
                # Keep facial features rigid and distribute flexion along the neck.
                chin=face_points[:,1].min()
                if role=='roen':
                    # Split the chest-to-neck and neck-to-jaw transitions.
                    # A single rising column pulls the outer trapezius into head rotation.
                    column=1-ramp(a,.010,.155)
                    jaw=ramp(y,arm_y+.044,chin)
                    head=column*jaw+(1-column)*ramp(y,arm_y+.070,chin)
                    neck=column*(ramp(y,arm_y-.060,arm_y+.075)-jaw)
                else:
                    neck_column=1-ramp(a,.018,shoulder+.005)*(1-ramp(y,arm_y+.040,chin))
                    head=neck_column*ramp(y,arm_y+.010,chin)
                    neck=neck_column*ramp(y,arm_y-.021,chin-.019)*(1-head)
            if role=='roen' and name=='Neck':
                # Match the continuous surface at the clavicle and under the jaw.
                head=ramp(y,arm_y+.016,head_y)
                neck=ramp(y,arm_y-.050,arm_y+.075)*(1-head)
            if role=='roen' and slot in ('middle','outer'):
                # Shoulder-supported cloth and headphone shells must not follow the jaw.
                head=np.zeros_like(y)
                if name in ('Collar','Jersey'):
                    neck=.62*ramp(y,arm_y+.012,arm_y+.074)
                elif name in ('Monitor','Headband'):
                    # Give every part the same neck/chest blend to keep the assembly together.
                    neck=np.full_like(y,.75)
            put('Neck',torso*neck)
            put('UpperChest',torso*(upper-head-neck))
            put('Head',torso*head)
        if slot=='middle' and group=='05':
            # The loose panel hangs from the upper arm, not the spine or elbow.
            w.fill(0)
            side='Left' if x.mean()>=0 else 'Right'
            arm=ramp(a,.072,.171)
            put(side+'UpperArm',arm)
            put('UpperChest',1-arm)
        if slot=='pack':
            # A loaded pack has one rigid frame. Never split its hardware across limbs.
            w.fill(0)
            put('Chest',.55)
            put('UpperChest',.45)
        if slot=='hands':
            w.fill(0)
            side='Left' if x.mean()>=0 else 'Right'
            wrist=ramp(a,wrist_x-.045,wrist_x+.035)
            if name.startswith(('Watch','Bracelet','Time','Terminal','Glass','OLED')):
                wrist=np.zeros_like(a)
            put(side+'LowerArm',1-wrist)
            put(side+'Hand',wrist)
        if slot=='footwear':
            w.fill(0)
            side='Left' if x.mean()>=0 else 'Right'
            shin=ramp(y,ankle_y-.016,ankle_y+.092)
            put(side+'LowerLeg',shin)
            put(side+'Foot',1-shin)
        # Blend donor shoulder stations into the recipient deltoid.
        if name=='Surface' or slot in ('inner','middle','outer'):
            for side,sign,start in [('Left',1,264),('Right',-1,260)]:
                u,c=lookup[side+'UpperArm'],lookup['UpperChest']
                rows=np.flatnonzero((x*sign>0)&(w[:,u]>0)&(w[:,c]>0))
                local=a[rows]-shoulder+.1194
                # Reserve one slot for the neck at the base of the trapezius.
                # A hard influence cutoff here creates a seam in deep flexion.
                top=arm_y+.010 if name=='Surface' else head_y-.075
                mix=.72*w[rows,u]*w[rows,c]*ramp(local,.086,.128)*(1-ramp(local,.151,.181))
                mix*=ramp(y[rows],1.265,1.31)*(1-ramp(y[rows],top-.041,top))
                w[rows]*=(1-mix[:,None])
                w[rows,lookup[side+'ShoulderSection'+str(start+1)]]=mix
        bind_digits(w,lookup,p,name,role,wrist_x,arm_y)
        idx=np.argsort(-w,axis=1)[:,:4].copy().astype('<u2')
        vals=np.take_along_axis(w,idx,axis=1)
        assert np.allclose(vals.sum(1),1) and np.min(vals)>=-1e-6
        return add(idx.tobytes(),dict(componentType=5123,type='VEC4',count=len(idx))),array(vals,'VEC4')
    def points(attr):
        a=g['accessors'][attr['POSITION']]
        v=g['bufferViews'][a['bufferView']]
        assert not v.get('byteStride') and a['componentType']==5126
        return np.frombuffer(b,'<f4',3*a['count'],v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
    def face_targets(p,mesh,pr,body=False):
        # Warp all facial layers in the same coordinates to keep linework on the face.
        u,v,t=p.T
        eye=1.518 if role=='yeh_chengxi' else 1.511 if role=='amemori_sumiha' else 1.56-ROEN_HEAD_DROP
        mask=np.exp(-((v-eye)/.060)**2)*np.clip((t+.01)/.06,0,1)
        lower=np.exp(-((v-eye+.067)/.046)**2)
        if body:
            gate=np.clip((v-face_points[:,1].min()+.025)/.025,0,1)
            lower*=gate
            mask*=gate
        zero=np.zeros_like(u)
        deltas=[(u*.09*lower,zero,zero),(u*.075*mask,zero,zero),(zero,(v-eye)*.16*mask,zero)]
        mesh['extras']=dict(targetNames=['JawWidth','EyeSpacing','EyeHeight'])
        mesh['weights']=[0,0,0]
        pr['targets']=[]
        for dxyz in deltas:
            a=np.stack(dxyz,axis=1).astype('<f4')
            pr['targets'].append(dict(POSITION=add(a.tobytes(),dict(componentType=5126,type='VEC3',count=len(a),min=a.min(0).tolist(),max=a.max(0).tolist()))))
    group_by_node={i:parent['name'][:2] for parent in nodes if 'children' in parent for i in parent['children']}
    travel_materials={}
    for node_index,n in enumerate(nodes[:len(nodes)-len(joints)]):
        group=group_by_node.get(node_index)
        if 'mesh' not in n:continue
        name=n['name'].split('.')[0]
        mesh=g['meshes'][n['mesh']]
        n['skin']=0
        offset=np.array(n.pop('translation',[0,0,0]))
        if role=='yeh_chengxi':offset[2]+=.75
        if 'rotation' in n or 'scale' in n or 'matrix' in n:raise ValueError(name)
        for pr in mesh['primitives']:
            attr=pr['attributes']
            p=(points(attr)+offset).astype('<f4')
            p*=dict(roen=1.065,yeh_chengxi=1.06,amemori_sumiha=1.07)[role]
            x,y,z=p.mean(0)
            hair=bool(re.search('^Lock|^Nape|Silk glint|^Flare|^Lustre|^Tress|Hair|Fringe|Bangs|Ponytail',name,re.I))
            layer='hair' if hair and y>1.35 else 'face' if y>1.45 and abs(x)<.18 else 'clothes'
            if role=='amemori_sumiha' and group in ('01','02','03'):
                layer='hair' if group=='02' else 'face'
            slot=owner(role,group,name,x,y,layer)
            if role=='roen':
                if name=='Neck':
                    # Extend the base inside the collar and keep the upper end inside the skull.
                    p[:,1]=np.interp(p[:,1],[1.416,1.544],[arm_y+.023,head_y+.052])
                elif name in ('Monitor','Headband'):
                    # Translate the assembled headphones together around the collar.
                    p[:,1]-=.014
                    p[:,2]+=.022
                    if name=='Headband':
                        back=np.clip((.065-p[:,2])/.100,0,1)
                        p[:,2]-=.037*back
                        p[:,0]*=1+.135*back
                elif name in ('Collar','Jersey'):
                    rise=np.clip((p[:,1]-1.365)/.069,0,1)
                    rise*=rise*(3-2*rise)
                    p[:,1]-=.017*rise
                    p[:,0]*=1+.065*rise
                    p[:,2]*=1+.053*rise
                    if name=='Jersey':
                        p[:,1]+=.006*np.clip((abs(p[:,0])-.060)/.042,0,1)*np.clip((p[:,1]-1.30)/.075,0,1)
                elif name in ('Hood','Hood binding','Hood stitch'):
                    rise=np.clip((p[:,1]-1.335)/.146,0,1)
                    rise*=rise*(3-2*rise)
                    # Keep the rear fold above the pack while lowering the opening.
                    front=np.clip((p[:,2]+.120)/.130,0,1)
                    rise*=front*front*(3-2*front)
                    p[:,1]-=.022*rise
                    p[:,0]*=1+.055*rise
                    p[:,2]-=.009*rise
                    # Recess the rear lip where the occiput passes during running.
                    p[:,2]-=.010*np.clip((p[:,1]-1.420)/.055,0,1)*np.clip(-p[:,2]/.065,0,1)
                    # Route the front edge under the shoulder strap.
                    p[:,2]-=.013*np.clip((p[:,2]-.075)/.035,0,1)*np.clip((abs(p[:,0])-.056)/.037,0,1)
                elif not slot and (layer in ('face','hair') or name=='Crown'):
                    p[:,1]-=ROEN_HEAD_DROP
            if slot in ('middle','outer') and name in ('Jersey','Kosode','Windbreaker','Underlayer'):
                # Keep shoulders and neckline anchored while grading chest ease.
                ease=np.exp(-((p[:,1]-1.225)/.105)**2)
                p[:,0]*=1+.052*ease
                p[:,2]*=1+.072*ease
            if slot=='pack':
                # Offset the rear shell continuously through its straps.
                rear=.039 if role=='roen' else .027
                p[:,2]-=rear*np.clip((-p[:,2]-.022)/.104,0,1)
                p[:,2]+=.009*np.clip((p[:,2]-.052)/.066,0,1)
                if role=='yeh_chengxi':
                    # Clear the folded sailor collar and belt without splitting
                    # the sliders from the two harness runs.
                    lateral=np.clip((np.abs(p[:,0])-.041)/.05,0,1)
                    high=np.clip((p[:,1]-1.16)/.14,0,1)
                    front=np.clip((p[:,2]+.04)/.15,0,1)
                    p[:,0]+=np.sign(p[:,0])*lateral*(.015+.009*high*front)
                    p[:,2]+=.022*high*front
            if role=='roen' and name=='Knuckle':
                # A fingerless glove cannot have a solid disk across its opening.
                src=g['accessors'][pr['indices']]
                view=g['bufferViews'][src['bufferView']]
                dtype={5123:'<u2',5125:'<u4'}[src['componentType']]
                faces=np.frombuffer(b,dtype,src['count'],view.get('byteOffset',0)+src.get('byteOffset',0)).reshape(-1,3)
                cap=np.all(abs(p[faces,0])>abs(p[:,0]).max()-.0001,axis=1)
                if not 0<cap.sum()<len(faces):raise ValueError('Expected a flat glove opening')
                kept=faces[~cap]
                pr['indices']=add(kept.tobytes(),dict(componentType=src['componentType'],type='SCALAR',count=kept.size))
            if role=='roen' and name=='Thenar':
                p[:,1]=arm_y+(p[:,1]-arm_y)*1.14
                p[:,2]*=1.14
            if role=='amemori_sumiha' and name in ('Fingerless glove','Knuckle','Thumb gusset'):
                p[:,1]=arm_y+(p[:,1]-arm_y)*1.16
                p[:,2]*=1.15
            if name in SKIN or name in ('Dimple','Collarbone'):
                layer='body'
            if name=='Crown':
                layer='hair'
            n['extras']=dict(reviewLayer='clothes' if slot else 'body' if layer=='face' else layer)
            if slot:
                n['extras'].update(wardrobeLabel=LABELS[slot],reviewGarment={
                    'inner':'tunic','middle':'tunic','outer':'stole','hat':'crown','ear':'crown',
                    'hands':'arms','bottoms':'skirt' if role=='amemori_sumiha' else 'trousers',
                    'footwear':'sandals','pack':'girdle'}[slot])
                if slot in ('hat','ear'):
                    layer='face'
            attr['POSITION']=add(p.tobytes(),dict(componentType=5126,type='VEC3',count=len(p),min=p.min(0).tolist(),max=p.max(0).tolist()))
            attr['JOINTS_0'],attr['WEIGHTS_0']=weights(p,name,layer,group,slot)
            if role=='amemori_sumiha' and group=='05':
                # The viewer resolves gravity in upper-arm bind space per pose.
                fall=np.maximum(1.255-p[:,1],0)
                mesh['extras']=dict(targetNames=['DrapeX','DrapeY','DrapeZ'])
                mesh['weights']=[0,0,0]
                n['extras']['drapeSide']='L' if x>0 else 'R'
                pr['targets']=[]
                for axis in np.eye(3,dtype='<f4'):
                    a=fall[:,None]*axis
                    pr['targets'].append(dict(POSITION=add(a.tobytes(),dict(componentType=5126,type='VEC3',count=len(a),min=a.min(0).tolist(),max=a.max(0).tolist()))))
            if layer=='face' and not slot and group!='03':
                face_targets(p,mesh,pr)
                if name.startswith(('Porcelain','Sumiha | sculpted')):
                    face_points=p
                    n['extras']['fittingOnlyLayer']='dressed'
        if slot:
            alt=copy.deepcopy(mesh)
            for pr in alt['primitives']:
                # Shape every attached part in the same bind-space coordinates.
                attr=pr['attributes']
                if slot in ('bottoms','pack','middle','outer'):
                    acc=g['accessors'][attr['POSITION']]
                    start=g['bufferViews'][acc['bufferView']]['byteOffset']
                    coords=np.frombuffer(data,'<f4',3*acc['count'],start).reshape(-1,3).copy()
                    u,v,t=coords.T
                    if slot=='bottoms':
                        hem=.080 if role=='amemori_sumiha' else .042
                        v-=hem*np.clip((.995-v)/.19,0,1)
                        u*=1+.065*np.clip((.96-v)/.20,0,1)
                    elif slot=='pack':
                        t+=.18*np.maximum(-t-.135,0)
                    else:
                        v-=.036*np.clip((1.24-v)/.16,0,1)
                        u*=1+.045*np.clip((1.24-v)/.16,0,1)
                    attr['POSITION']=add(coords.tobytes(),dict(componentType=5126,type='VEC3',
                        count=len(coords),min=coords.min(0).tolist(),max=coords.max(0).tolist()))
                    attr['JOINTS_0'],attr['WEIGHTS_0']=weights(coords,name,layer,group,slot)
                original=pr['material']
                if original in travel_materials:
                    pr['material']=travel_materials[original]
                    continue
                mat=copy.deepcopy(g['materials'][original])
                pbr=mat.setdefault('pbrMetallicRoughness',{})
                rgb=pbr.get('baseColorFactor',[1,1,1,1])[:3]
                light=max(rgb)
                tint=[.12,.62,.66] if max(rgb)-min(rgb)<.19 else [1,.48,.12]
                pbr['baseColorFactor']=[.013+c*(.07+.87*light) for c in tint]+[1]
                mat.pop('emissiveFactor',None)
                pr['material']=len(g['materials'])
                travel_materials[original]=pr['material']
                g['materials'].append(mat)
            n['extras'].update(wardrobeSlot=slot,wardrobeMeshes=[n['mesh'],len(g['meshes'])])
            g['meshes'].append(alt)
    from fitting_surface import attach_surface
    attach_surface(g,role,PROFILES[role],add,array,weights,face_points,face_targets)
    add_options(g,role,add,array,weights)
    # Two independent frame profiles use the original room's interchangeable mesh contract.
    def glasses(square):
        vertices=[];normals=[];indices=[]
        def tube(path,r,closed=False):
            path=np.array(path)
            start=len(vertices)
            for i,v in enumerate(path):
                axis=path[(i+1)%len(path)]-path[i-1] if closed else path[-1]-path[0]
                axis/=np.linalg.norm(axis)
                u=np.cross(axis,[0,0,1] if closed else [0,1,0])
                u/=np.linalg.norm(u)
                for t in np.arange(8)*np.pi/4:
                    normal=u*np.cos(t)+np.cross(axis,u)*np.sin(t)
                    vertices.append(v+r*normal);normals.append(normal)
            for i in range(len(path) if closed else len(path)-1):
                for j in range(8):
                    a=start+8*i
                    c=start+8*((i+1)%len(path))
                    k=(j+1)%8
                    indices.extend([a+j,a+k,c+j,c+j,a+k,c+k])
        x,y,z=frame
        for s in (-1,1):
            ring=[]
            def profile(v):return np.sign(v)*abs(v)**(.55 if square else 1)
            for t in np.arange(64)*np.pi/32:
                ring.append((s*x+.031*profile(np.cos(t)),y+(.020 if square else .026)*profile(np.sin(t)),z))
            tube(ring,.0022,True)
            tube([(s*(x+.031),y+.006,z),(s*.092,y+.009,-.016)],.002)
        tube([(-x+.03,y+.005,z),(x-.03,y+.005,z)],.0019)
        p=np.asarray(vertices,dtype='<f4')
        jp,wp=weights(p,'Frames','face')
        pos=add(p.tobytes(),dict(componentType=5126,type='VEC3',count=len(p),min=p.min(0).tolist(),max=p.max(0).tolist()))
        idx=add(np.array(indices,dtype='<u2').tobytes(),dict(componentType=5123,type='SCALAR',count=len(indices)))
        color=[.085,.031,.024,1] if square else [.74,.36,.09,1]
        mat=len(g['materials'])
        g['materials'].append(dict(doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=color,metallicFactor=.45,roughnessFactor=.34)))
        attrs=dict(POSITION=pos,NORMAL=array(np.asarray(normals,dtype='<f4'),'VEC3'),JOINTS_0=jp,WEIGHTS_0=wp)
        g['meshes'].append(dict(primitives=[dict(attributes=attrs,indices=idx,material=mat)]))
        return len(g['meshes'])-1
    frame={'roen':(.037,1.562-ROEN_HEAD_DROP,.108),'yeh_chengxi':(.042,1.518,.135),'amemori_sumiha':(.04,1.511,.115)}[role]
    pair=[glasses(False),glasses(True)]
    g['scenes'][0]['nodes'].append(len(nodes))
    nodes.append(dict(name='Studio frames',extras=dict(reviewLayer='clothes',wardrobeSlot='studio_frames',wardrobeLabel='眼鏡',wardrobeDefault='off',wardrobeMeshes=pair,wardrobeSkin=0)))
    data.extend(bytes(-len(data)%4))
    g['buffers'][0]['byteLength']=len(data)
    g['asset']['extras']=dict(rig='amemori-40b',sha256=receipt['sha256'],
        profile=role,defaultMotion='Amemori 40b',maleRetarget=rig.ledger,
        attribution=CAT['source'],experimental=True)
    g['scenes'][0].setdefault('extras',{}).update(rainProfile=role,rigRevision='40b',articulatedDigits=True,maleClips=list(rig.ledger))
    if role=='amemori_sumiha':
        g['scenes'][0]['extras']['onePieceStyle']={'slot':'middle','style':'alternate'}
    desc=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode()
    desc+=b' '*(-len(desc)%4)
    out=art/'fitting'
    out.mkdir(exist_ok=True)
    path=out/(role+'.glb')
    path.with_suffix('.tmp').write_bytes(struct.pack('<4s4I',b'glTF',2,len(desc)+len(data)+28,len(desc),0x4e4f534a)+desc+struct.pack('<II',len(data),0x004e4942)+data)
    path.with_suffix('.tmp').replace(path)
    print(role,len(g['animations']),len(joints),path.stat().st_size)
if __name__=='__main__':
    for r in sys.argv[1:]:build(r)

