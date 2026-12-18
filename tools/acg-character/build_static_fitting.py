"""Build an isolated fitting prototype from a sealed static GLB and existing motion data."""
import json, struct, hashlib, copy, re, sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[2]
art=root/'Art/_incoming/astraArt18'
from rain_retarget import RainRig, PROFILES, CAT
donor=art.parent/'rain-dec15-profile/chr_protagonist_amemori_sumiha/candidate/chr_protagonist_amemori_sumiha.glb'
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
    if hashlib.sha256(src.read_bytes()).hexdigest()!=expected[str(src.relative_to(art))]:
        raise ValueError('unsealed source')
    g,b=read(src)
    receipt=json.loads((art/'amemori_sumiha-old.json').read_bytes())
    if hashlib.sha256(donor.read_bytes()).hexdigest()!=receipt['sha256']:
        raise ValueError('Amemori Profile hash mismatch')
    d,db=read(donor)
    rig=RainRig(d,db,role)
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
    def weights(p,name,layer,group=None):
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
            if re.search('pack|strap|bag|rucksack|pouch|hood|collar',name,re.I):arm=arm*0
            if role=='amemori_sumiha' and group in {'07','08','09','12','13'}:
                arm=arm*0
                leg=leg*0
            if role=='amemori_sumiha' and group=='05':
                arm=ramp(a,.122,.198)
                leg=leg*0
            for full,sign in [('Left',x>=0),('Right',x<0)]:
                ankle=ramp(y,ankle_y-.05,ankle_y+.05)
                knee=ramp(y,knee_y-.075,knee_y+.075)
                elbow=ramp(a,elbow_x-.06,elbow_x+.06)
                wrist=ramp(a,wrist_x-.038,wrist_x+.022)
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
            put('UpperChest',torso*(upper-head))
            put('Head',torso*head)
        idx=np.argsort(-w,axis=1)[:,:4].copy().astype('u1')
        vals=np.take_along_axis(w,idx,axis=1)
        assert np.allclose(vals.sum(1),1) and np.min(vals)>=-1e-6
        return add(idx.tobytes(),dict(componentType=5121,type='VEC4',count=len(idx))),array(vals,'VEC4')
    def points(attr):
        a=g['accessors'][attr['POSITION']]
        v=g['bufferViews'][a['bufferView']]
        assert not v.get('byteStride') and a['componentType']==5126
        return np.frombuffer(b,'<f4',3*a['count'],v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
    group_by_node={i:parent['name'][:2] for parent in nodes if 'children' in parent for i in parent['children']}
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
            skinpart=bool(re.search('^Leg$|^Calf|^Forearm|^Finger|^Neck|^Palm|^Midriff|^Patella|^Thumb|^Knuckle|^Exposed|^Nail',name))
            slot=None
            if role=='roen':
                if name in ['Monitor','Headband']:slot='headphones'
                if name in ['Puzzle','Tile'] or (name=='Lanyard' and abs(x)>.15):slot='charm'
            elif role=='yeh_chengxi':
                if name in ['Polaris','Hair pin','Flare']:slot='hairpin'
                if name in ['Wrist tie','Wrist guard','Wrap']:slot='watch'
            elif role=='amemori_sumiha':
                if name in ['Bracelet','Bracelet silk','Watch case','Watch LCD','Time glyph','Watch thread']:slot='watch'
                if name in ['Enamel foundation','Triangular barrette','Citrus stone','Barrette clip']:slot='hairpin'
            n['extras']=dict(reviewLayer='clothes' if slot else 'body' if layer=='face' or skinpart else layer)
            attr['POSITION']=add(p.tobytes(),dict(componentType=5126,type='VEC3',count=len(p),min=p.min(0).tolist(),max=p.max(0).tolist()))
            attr['JOINTS_0'],attr['WEIGHTS_0']=weights(p,name,layer,group)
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
                # Warp all facial layers in the same coordinates to keep linework on the face.
                u,v,t=p.T
                eye=1.518 if role=='yeh_chengxi' else 1.511 if role=='amemori_sumiha' else 1.56
                mask=np.exp(-((v-eye)/.060)**2)*np.clip((t+.01)/.06,0,1)
                lower=np.exp(-((v-eye+.067)/.046)**2)
                zero=np.zeros_like(u)
                deltas=[(u*.09*lower,zero,zero),(u*.075*mask,zero,zero),(zero,(v-eye)*.16*mask,zero)]
                mesh['extras']=dict(targetNames=['JawWidth','EyeSpacing','EyeHeight'])
                mesh['weights']=[0,0,0]
                pr['targets']=[]
                for dxyz in deltas:
                    a=np.stack(dxyz,axis=1).astype('<f4')
                    pr['targets'].append(dict(POSITION=add(a.tobytes(),dict(componentType=5126,type='VEC3',count=len(a),min=a.min(0).tolist(),max=a.max(0).tolist()))))
        if slot:
            alt=copy.deepcopy(mesh)
            for pr in alt['primitives']:
                mat=copy.deepcopy(g['materials'][pr['material']])
                mat.setdefault('pbrMetallicRoughness',{})['baseColorFactor']=[.10,.47,.55,1] if pr['material']%2 else [.84,.49,.15,1]
                mat.pop('emissiveFactor',None)
                pr['material']=len(g['materials'])
                g['materials'].append(mat)
            n['extras'].update(wardrobeSlot=slot,wardrobeMeshes=[n['mesh'],len(g['meshes'])])
            g['meshes'].append(alt)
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
    frame={'roen':(.037,1.562,.108),'yeh_chengxi':(.042,1.518,.135),'amemori_sumiha':(.04,1.511,.115)}[role]
    pair=[glasses(False),glasses(True)]
    g['scenes'][0]['nodes'].append(len(nodes))
    nodes.append(dict(name='Studio frames',extras=dict(reviewLayer='clothes',wardrobeSlot='studio_frames',wardrobeLabel='眼鏡',wardrobeDefault='off',wardrobeMeshes=pair,wardrobeSkin=0)))
    data.extend(bytes(-len(data)%4))
    g['buffers'][0]['byteLength']=len(data)
    g['asset']['extras']=dict(rig='20261215-amemori-profile',sha256=receipt['sha256'],
        profile=role,defaultMotion='Amemori Profile',maleRetarget=rig.ledger,
        attribution=CAT['source'],experimental=True)
    g['scenes'][0].setdefault('extras',{}).update(rainProfile=role,maleClips=list(rig.ledger))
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

