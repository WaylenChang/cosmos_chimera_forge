"""Smooth implicit fitting forms in the Profile bind pose, dimensions in mm."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage.measure import marching_cubes


def head_field(points, x, y, z):
    """Interpolate the sealed facial rings around their own depth centers."""
    heights, counts = np.unique(points[:,1], return_counts=True)
    rings = points.reshape(-1, counts.min(), 3)
    if np.any(np.ptp(rings[:,:,1], axis=1) > .001):
        raise ValueError('Expected level facial rings')
    rings = rings[::-1][np.unique(rings[::-1,0,1], return_index=True)[1]]
    rows = PchipInterpolator(heights, rings, axis=0)(np.clip(y.ravel(), *heights[[0,-1]]))
    out = np.empty((x.size, y.size, z.size), dtype='f')
    for j, row in enumerate(rows):
        a, b = row[:,0], row[:,2]
        center = (b.min()+b.max())/2
        dz = z.ravel()-center
        angle = np.arctan2(dz, x.ravel()[:,None])
        radius = np.interp(angle, np.arctan2(b-center,a), np.hypot(a,b-center), period=2*np.pi)
        out[:,j] = np.hypot(x.ravel()[:,None],dz)-radius
    return np.maximum(out,np.maximum(heights[0]-y,y-heights[-1]))


def surface(role, profile, face_points):
    shoulder, arm, elbow, wrist, hip, pelvis, knee, ankle, foot, head = np.array(profile)*1000
    # Estimated silhouettes, not canonical anthropometry.
    waist, rib, basin, depth, limb, chin_z = {
        'roen': (107, 139, 131, 87, 1.04, 0),
        'yeh_chengxi': (100, 119, 140, 82, .96, 42),
        'amemori_sumiha': (96, 116, 134, 80, .93, 0),
    }[role]
    step = 3.5
    origin = np.array([-700, -14, -154])
    x, y, z = [v.astype('f') for v in np.ogrid[-700:701:step, -14:1720:step, -154:198:step]]
    x = abs(x)
    field = np.full((x.size, y.size, z.size), 200, 'f')

    def merge(s, k, region):
        a = field[region]
        a[:] = np.minimum(a, s) - np.maximum(k-abs(a-s), 0)**2/(4*k)

    def sweep(axis, rows, blend):
        # Each section gives two center offsets and two radii.
        t, u, v = (y, x, z) if axis == 1 else (x, y, z)
        rows = np.array(rows)
        lo, hi = rows[0,0], rows[-1,0]
        part = [slice(None)]*3
        if axis == 1:
            part[1] = slice(int((lo+14)/step)-2, int((hi+14)/step)+3)
        else:
            part[0] = slice(int((700-hi)/step)-2, int((700+hi)/step)+3)
        part = tuple(part)
        t = t[part]
        a,b,r,h = PchipInterpolator(rows[:,0], rows[:,1:], axis=0)(np.clip(t,lo,hi)).astype('f').T.reshape(4,*t.shape)
        dist = (np.sqrt(((u-a)/r)**2+((v-b)/h)**2)-1)*np.minimum(r,h)
        merge(np.maximum(dist, np.maximum(lo-t,t-hi)),blend,part)

    def oval(center, radius, blend):
        part = tuple(slice(max(0,int((a-r-b-2*k)/step)),int((a+r-b+2*k)/step)+2)
                     for a,r,b,k in zip(center,radius,origin,[blend]*3))
        i,j,l = part
        s = sum(((v-a)/r)**2 for v,a,r in zip((x[i],y[:,j],z[:,:,l]),center,radius))
        merge((np.sqrt(s)-1)*min(radius),blend,part)
        # Reflect the positive half, including shapes crossing the midline.
        field[:200,j,l] = field[:200:-1,j,l]

    sweep(1, [
        (pelvis-73,0,0,6,6),(pelvis-48,0,0,86,57),(pelvis+24,0,-4,basin,depth+6),
        (pelvis+85,0,0,basin-10,depth),(1055,0,5,waist,depth-11),
        (1150,0,1,rib-8,depth),(arm-92,0,0,rib,depth+5),
        (arm-28,0,-4,shoulder-9,depth-8),(arm,0,-6,shoulder-14,63),
        *([(arm+45,0,-6,105,51),(arm+61,0,-5,74,44),(arm+77,0,-2,48,42)]
          if role=='roen' else [(arm+38,0,-5,101,48),(arm+70,0,0,45,41)]),
        (head+16,0,chin_z*.5,40,38),(head+53,0,chin_z*.7,5,5)],24)
    sweep(1, [
        (55,foot,-9,22,26),(ankle-24,foot,-5,30,34),(ankle+28,foot,-9,27,33),
        (337,(foot+hip)/2,-12,48*limb,58*limb),(knee-42,(foot+hip)/2,7,37,43),
        (knee,(foot+hip)/2,12,40,46),(knee+90,hip+8,9,51*limb,58*limb),
        (pelvis-155,hip,5,68*limb,78*limb),(pelvis-35,hip-12,0,74*limb,83*limb),
        (pelvis+20,hip-20,0,60,60),(pelvis+64,hip-24,0,8,8)],37)
    oval((62,pelvis-4,-45),(73,82,58),29)
    oval(((foot+hip)/2,knee,45),(29,35,17),14)
    oval((66,arm-85,-58),(54,79,25),22)
    oval((58,arm-101,66),(58,57,30 if role=='roen' else 40),25)
    sweep(0, [
        (shoulder-58,arm,0,8,8),(shoulder,arm-6,0,44*limb,48*limb),
        (shoulder+53,arm-6,0,39*limb,39*limb),(elbow-75,arm-6,2,37*limb,34*limb),
        (elbow,arm,0,29,28),(elbow+49,arm,3,32*limb,30*limb),
        (wrist-12,arm-4,0,19,23),(wrist+33,arm-6,0,18,36),(wrist+65,arm-6,0,14,34),
        (wrist+76,arm-6,0,7,26),(wrist+80,arm-6,0,2,4)],44)
    for i,length in enumerate([74,81,74,57]):
        zz = 27-18*i
        sweep(0,[(wrist+53,arm-6,zz,7,7),(wrist+81,arm-6,zz,8,8),
                 (wrist+length+59,arm-9,zz*1.16,6,6),(wrist+length+65,arm-10,zz*1.16,1,1)],5)
    sweep(0,[(wrist+10,arm-10,18,4,4),(wrist+37,arm-15,35,12,13),
             (wrist+78,arm-22,58,9,9),(wrist+87,arm-22,61,1,1)],9)
    oval((foot,45,-8),(35,45,46),21)
    oval((foot,54,33),(35,39,65),22)
    oval((foot,28,90),(47,28,47),18)
    for i in range(5):
        oval((foot-33+i*17,18,132-i*i*1.4),(10 if i==0 else 7.8,13-i,31-i*2),5)

    # Blend before polygonization so the jaw and neck share actual vertices.
    i = slice(160,241)
    j = slice(int((face_points[:,1].min()*1000-24)/step),None)
    merge(head_field(face_points*1000,x[i],y[:,j],z),12,(i,j,slice(None)))
    points, faces, _, _ = marching_cubes(field, 0, allow_degenerate=False)
    points = (points*step+origin)/1000
    edges = np.concatenate([faces[:,[i,(i+1)%3]] for i in range(3)])
    _, counts = np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    graph = coo_matrix((np.ones(len(edges)), edges.T),shape=(len(points),)*2).tocsr()
    if not np.all(counts==2) or connected_components(graph,directed=False)[0]!=1:
        raise ValueError('Open, non-manifold or disconnected surface')
    degree = np.asarray(graph.sum(axis=1))
    for rate in [.5,-.48]*4:
        points += rate*((graph@points)/degree-points)
    if role=='yeh_chengxi':
        # The dressed palm is 24 mm forward of the forearm axis.
        t=np.clip((abs(points[:,0])-profile[3]+.090)/.120,0,1)
        points[:,2]+=.024*t*t*(3-2*t)
    a,b,c = points[faces].transpose(1,0,2)
    normals = np.cross(b-a,c-a)
    if (a*normals).sum()<0:
        faces = faces[:,::-1]
        normals *= -1
    smooth = np.zeros_like(points)
    for col in faces.T:
        np.add.at(smooth,col,normals)
    smooth /= np.linalg.norm(smooth,axis=1,keepdims=True)
    if not np.isfinite(smooth).all():
        raise ValueError('Invalid surface normal')
    return points.astype('<f4'), smooth.astype('<f4'), faces.astype('<u4')


def attach_surface(g, role, profile, add, array, weights, face_points, face_targets):
    nodes = g['nodes']
    from fitting_wardrobe import SKIN
    hidden = SKIN | {'Dimple','Collarbone'}
    for node in nodes:
        meta = node.get('extras',{})
        if meta.get('reviewLayer') not in ('body','hair'):
            continue
        label = node['name'].split('.')[0]
        if label == 'Neck':
            skin_material = g['meshes'][node['mesh']]['primitives'][0]['material']
        if label in hidden:
            meta['fittingOnlyLayer'] = 'dressed'
    xyz,normals,faces = surface(role,profile,face_points)
    pos = add(xyz.tobytes(),dict(componentType=5126,type='VEC3',count=len(xyz),
              min=xyz.min(0).tolist(),max=xyz.max(0).tolist()))
    indices = add(faces.tobytes(),dict(componentType=5125,type='SCALAR',count=faces.size))
    jp,wp = weights(xyz,'Surface','body')
    attrs = dict(POSITION=pos,NORMAL=array(normals,'VEC3'),JOINTS_0=jp,WEIGHTS_0=wp)
    g['scenes'][0]['nodes'].append(len(nodes))
    nodes.append(dict(name='Fitting surface',skin=0,mesh=len(g['meshes']),
                      extras=dict(reviewLayer='body',fittingOnlyLayer='body')))
    g['meshes'].append(dict(primitives=[dict(attributes=attrs,indices=indices,material=skin_material)]))
    mesh = g['meshes'][-1]
    face_targets(xyz,mesh,mesh['primitives'][0],body=True)
