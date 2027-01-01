"""Apply Quaternius CC0 local actions through the donor T pose, retaining the target bone lengths."""
from rig import *

SOURCE='https://raw.githubusercontent.com/call-me-sensei-app/toonlab/2e354c52e5539e33fb3d8f339645b47e1ac937ca/public/characters/mannequin.glb'
PIN='37925f7d8278d5a73eb1da2db140164cf8d1969ad84952f209161e883246dbee'
def donor():
    fn=OUT/'ual.glb'
    if sha(fn)!=PIN:raise ValueError('CC0 pack changed')
    g=load(fn);raw=fn.read_bytes();offset=28+struct.unpack_from('<I',raw,12)[0]
    nodes=g['nodes'];ids={n['name']:i for i,n in enumerate(nodes)}
    parent={j:k for k,n in enumerate(nodes) for j in n.get('children',[])}
    labels=['root','DEF-hips','DEF-spine.001','DEF-spine.002','DEF-spine.003','DEF-neck','DEF-head']
    for side in 'LR':
        labels+=['DEF-'+b+'.'+side for b in ['thigh','shin','foot','toe','shoulder','upper_arm','forearm','hand']]
        labels+=['DEF-'+d+'.0'+str(j)+'.'+side for d in ['thumb','f_index','f_middle','f_ring','f_pinky'] for j in [1,2,3]]
    def read(idx):
        a=g['accessors'][idx];b=g['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and 'byteStride' not in b
        width={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
        return np.frombuffer(raw,'<f',count=a['count']*width,offset=offset+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,width)
    def world(name):
        a=next(a for a in g['animations'] if a['name']==name)
        clock=read(a['samplers'][0]['input'])[:,0]
        local=np.tile(np.array([trs(n) for n in nodes]),(len(clock),1,1,1))
        for ch in a['channels']:
            n,path=ch['target']['node'],ch['target']['path']
            s=a['samplers'][ch['sampler']];v=read(s['output'])
            assert np.allclose(read(s['input'])[:,0],clock)
            if path=='rotation':local[:,n,:3,:3]=matrix(v)
            if path=='translation':local[:,n,:3,3]=v
        def rec(j):
            return rec(parent[j])@local[:,j] if j in parent else local[:,j]
        return clock-clock[0],np.stack([rec(ids[n]) for n in labels],axis=1)
    ref=world('A_TPose')[1][0]
    left=ref[14,:3,3]-ref[37,:3,3];up=ref[6,:3,3]-ref[1,:3,3]
    x=left/np.linalg.norm(left);z=np.cross(x,up);z/=np.linalg.norm(z)
    mapping=np.array([x,np.cross(z,x),z])
    def retarget(key):
        t,w=world(key)
        rot=mapping@w[:,:,:3,:3]@ref[:,:3,:3].transpose(0,2,1)@mapping.T@BIND[:,:3,:3]
        root=POS[1]+mul(mapping,w[:,1,:3,3]-ref[1,:3,3])*np.linalg.norm(POS[6]-POS[1])/np.linalg.norm(up)
        pos=fk(rot,root)
        if key not in ('Punch_Jab','Punch_Cross'):
            # Keep donor height for air, roll and water moves.
            return t,pos,rot
        height=np.min(pos[:,[10,33],1],axis=1)
        pos[:,1:,1]+=gaussian_filter1d(.057-height,1)[:,None]
        return t,pos,rot
    return retarget

