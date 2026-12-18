"""Ownership of sealed Astra study parts. An accessory never owns another slot."""
LABELS = dict(inner='內層', middle='中層', outer='外層', bottoms='下身', hat='帽子',
              footwear='鞋襪', hands='手套與腕飾', ear='耳環', pack='背包')
SKIN = {'Leg','Calf','Forearm','Finger','Neck','Midriff','Patella','Thumb','Exposed fingertip','Nail','Arm'}


def owner(role, group, name, x, y, layer):
    if name in SKIN:
        return None
    if role == 'amemori_sumiha':
        if group in ('01','02'):
            return None
        if group == '03':
            return 'ear' if name in ('Piercing','Braided drop','Tip') else 'hat'
        if group == '10':
            return 'footwear' if name in ('Knee high','Ribbing','Sock quatrefoil') else 'bottoms'
        if group == '14':
            if name == 'Watch thread':
                return 'hands'
            return 'footwear' if y < .5 else 'pack'
        return {'04':'middle','05':'middle','06':'hands','07':'middle','08':'bottoms',
                '09':'bottoms','11':'footwear','12':'pack','13':'pack'}[group]
    if role == 'roen':
        if name in ('Monitor','Headband'):
            return 'outer'
        if layer != 'clothes' and name != 'Hood':
            return None
        if y < .45:
            return 'footwear'
        if abs(x)>.45 or name in ('Knuckle','Thenar','Glove','Wrist seal'):
            return 'hands'
        if name == 'Undershirt':
            return 'inner'
        if name in ('Jersey','Collar','Quarter cross','Flare'):
            return 'middle'
        if name == 'Lanyard':
            return 'pack' if abs(x)>.15 else 'bottoms'
        if name in ('Access card','Pass holder','Hologram','Belt','Belt tab','Keeper','Prong',
                    'Prong buckle','Slash pocket','Tool loop','Bermudas','Bellows','Patch pocket',
                    'Flap shadow','Storm flap','Turn-up','Pressed seam','Insert','Marker','Utility tape',
                    'Piping','Fold','Loop','Snap'):
            return 'bottoms'
        if name in ('Pack shell','Side saddle','Side pouch','Puzzle','Tile','Badge','Buckle',
                    'Cam buckle','Chassis','Compression strap','Display','Display bevel','Display trim',
                    'Flank','Flap','Grid','Handle','Harness pad','Organizer','Organizer flap','Rear flap',
                    'Reinforcement','Release','Shoulder harness','Slide','Strap','Tab','Tag','Tie',
                    'Top seam','Upper strap','Webbing','Zip','Aqua piping','Stop'):
            return 'pack'
        return 'outer'
    if y<.48:
        return 'footwear'
    if name in ('Cap band','Soft crown','Cockade','Gold rim','Dome','Specular','Polaris','Hair pin','Flare'):
        return 'hat'
    if name=='Ear stud':
        return 'ear'
    if name in ('Bow','Ribbon knot','Fold'):
        return 'hat'
    if name in ('Palm','Half glove','Thumb wrap','Wrap','Wrist guard','Wrist tie'):
        return 'hands'
    if layer!='clothes' or name in ('Collarbone','Dimple'):
        return None
    if name in ('Underlayer','Elastic'):
        return 'middle'
    if name in ('Shorts','Trouser leg','Fly','Cuffed hem','Utility belt','Grommet',
                'Loop','D ring','Inlay','Thigh harness','Thigh buckle','Pouch mount','Press stud',
                'Patch pocket','Map flap','Map keeper','Map tape','Map wallet','Case','Bail','Bezel',
                'Compass rose','Dial','Needle','Pivot','Wind rose') or (name=='Buckle' and y<1.08):
        return 'bottoms'
    if name in ('Blouse','Bib','Braid','Arm patch','Collar placket','Cuff lining','Cuff seam','Piping',
                'Pleat','Puffed cotton','Ribbon collar','Sailor lapel','Scarf','Scarf knot',
                'Scarf tail','Selvedge','Soutache','Turnback','Yoke'):
        return 'outer'
    return 'pack'


def add_options(g, role, add, array, weights):
    """Fill empty slots with removable pieces. All dimensions are in bind space."""
    import numpy as np

    def rings(slot, profiles, color):
        vertices, triangles = [], []
        count = 48
        for profile in profiles:
            start = len(vertices)
            for row,(y,x,z,w,d) in enumerate(profile):
                for j in range(count):
                    angle = j*2*np.pi/count
                    vertices.append((x+w*np.sin(angle),y,z+d*np.cos(angle)))
                    if row:
                        a = start+(row-1)*count+j
                        b = start+(row-1)*count+(j+1)%count
                        triangles.extend([(a,b,a+count),(b,b+count,a+count)])
        v = np.asarray(vertices,dtype='<f4')
        if role=='roen' and slot in ('ear','hat'):
            from rain_retarget import ROEN_HEAD_DROP
            v[:,1]-=ROEN_HEAD_DROP
        f = np.asarray(triangles,dtype='<u4')
        a,b,c = v[f].transpose(1,0,2)
        normals = np.zeros_like(v)
        for col in f.T:
            np.add.at(normals,col,np.cross(b-a,c-a))
        normals /= np.linalg.norm(normals,axis=1,keepdims=True)
        pos = add(v.tobytes(),dict(componentType=5126,type='VEC3',count=len(v),
                  min=v.min(0).tolist(),max=v.max(0).tolist()))
        jp,wp = weights(v,'Vest','face' if slot in ('hat','ear') else 'clothes')
        attrs = dict(POSITION=pos,NORMAL=array(normals,'VEC3'),JOINTS_0=jp,WEIGHTS_0=wp)
        idx = add(f.tobytes(),dict(componentType=5125,type='SCALAR',count=f.size))
        material = len(g['materials'])
        g['materials'].append(dict(doubleSided=True,pbrMetallicRoughness=dict(
            baseColorFactor=color+[1],metallicFactor=.4 if slot=='ear' else 0,roughnessFactor=.63)))
        g['meshes'].append(dict(primitives=[dict(attributes=attrs,indices=idx,material=material)]))
        return len(g['meshes'])-1

    def option(slot, designs):
        pair = [rings(slot,*design) for design in designs]
        g['scenes'][0]['nodes'].append(len(g['nodes']))
        g['nodes'].append(dict(name='Studio '+slot,extras=dict(reviewLayer='clothes',
            wardrobeSlot=slot,wardrobeLabel=LABELS[slot],wardrobeDefault='off',
            wardrobeMeshes=pair,wardrobeSkin=0)))

    if role == 'roen':
        option('ear',[([[(1.523-h,x,.035,.001,.001),(1.530-h,x,.035,w,w),
                         (1.537,x,.035,.003,.003)] for x in [-.085,.085]],color)
                      for h,w,color in [(0,.007,[.08,.61,.76]),(.014,.009,[.95,.5,.13])]])
    if role != 'yeh_chengxi':
        top = 1.72 if role=='roen' else 1.694
        option('hat',[([[(top-.087,0,.008,.134,.145),(top-.078,0,.008,.135,.146),
                         (top-.064,0,0,.129,.143),(top-.022,0,0,.112,.119),
                         (top+lift,0,0,.066,.072),(top+lift+.007,0,0,.001,.001)]],color)
                      for lift,color in [(.012,[.03,.075,.13]),(.038,[.58,.11,.04])]])
    if role!='roen':
        yeh=role=='yeh_chengxi'
        option('inner',[([[(hem,0,.005,.114 if yeh else .107,.098 if yeh else .085),
                           (1.12,0,.004,.119 if yeh else .111,.095 if yeh else .086),
                           (1.19,0,.011,.13,.112),(1.24,0,.014,.133,.115),
                           (1.31,0,.006,.134,.096),(1.35,0,0,.105,.068),
                           (1.38,0,0,.049,.049)]],color)
                        for hem,color in [(1.01,[.026,.052,.083]),(1.095,[.23,.46,.47])]])
    if role=='amemori_sumiha':
        option('outer',[([[(hem,0,0,.227,.195),(1.25,0,0,.206,.182),
                           (1.33,0,0,.187,.147),(1.385,0,0,.078,.073)]],color)
                        for hem,color in [(1.17,[.18,.045,.105]),(1.09,[.025,.15,.16])]])
