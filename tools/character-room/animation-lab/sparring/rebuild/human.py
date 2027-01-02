"""Independent metric target. Only equipment geometry, joint naming and action IDs are shared with the old scene."""
from pathlib import Path
import numpy as np,struct,json,hashlib,gzip,base64,sys
from scipy.spatial.transform import Rotation as R,Slerp
from scipy.ndimage import gaussian_filter1d
from functools import lru_cache
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
OUT=ROOT/'.local/rebuild40'
SRC=OUT/'sources'
LEGACY=ROOT/'.local/sparring-0101'
bank=json.loads((LEGACY/'index.json').read_bytes())
BONES=bank['names'];PARENTS=bank['parents'];N=len(BONES)
actors=bank['actors']
assert N==53 and len(actors)==40
PROPS=json.loads(gzip.decompress((LEGACY/'props.json.gz').read_bytes()))

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def load(path):
    with path.open('rb') as f:
        hdr=f.read(20)
        assert hdr[:4]==b'glTF'
        return json.loads(f.read(struct.unpack_from('<I',hdr,12)[0]))
def readzip(name):
    return json.loads(gzip.decompress((OUT/(name+'.json.gz')).read_bytes()))
def floats(s):
    return np.frombuffer(base64.b64decode(s),'<f4')
def matrix(q):
    return R.from_quat(q.reshape(-1,4)).as_matrix().reshape(q.shape[:-1]+(3,3))
def quat(m):
    q=R.from_matrix(m.reshape(-1,3,3)).as_quat().reshape(m.shape[:-2]+(4,))
    if q.ndim>=2:
        signs=np.cumprod(np.where(np.sum(q[1:]*q[:-1],-1)<0,-1.,1.),axis=0)
        q[1:]*=signs[...,None]
    return q
def mul(a,v):
    return (a@np.asarray(v)[...,None])[...,0]
def trs(n):
    a=np.eye(4)
    a[:3,:3]=R.from_quat(n.get('rotation',[0,0,0,1])).as_matrix()
    a[:3,3]=n.get('translation',[0,0,0])
    return a

# Build the hierarchy in a neutral Cartesian T pose. The limb radii and body shell follow the lab's visual language.
def human():
    p=np.zeros((53,3))
    p[1:7,1]=[.853,.974,1.096,1.208,1.344,1.404]
    for j,s in ((7,1),(30,-1)):
        p[j:j+8]=np.array([[.088,.853,0],[.094,.477,.016],[.096,.140,0],[.096,.057,.08],
                             [.043,1.294,0],[.156,1.294,0],[.396,1.294,0],[.619,1.294,0]])*[s,1,1]
        for i in range(5):
            dz=[.031,.026,.009,-.009,-.026][i]
            steps=([.023,.042,.057] if i==0 else np.array([.057,.085,.104])*(.87 if i==4 else 1.))
            for f,u in enumerate(steps):
                p[j+8+3*i+f]=p[j+7]+[s*u,-.008 if i==0 else 0,dz]
    return p
POS=human()
BIND=np.tile(np.eye(4),(53,1,1));BIND[:,:3,3]=POS
LOCAL=BIND.copy();LOCAL[1:,:3,3]-=POS[PARENTS[1:]]
# Fit longitudinal muscle sections rather than stretching a single capsule over each limb.
# Each shell has one rigid bone owner. The small dark ball joints remain visible through flexion.
def suit():
    xyz=[]; triangles=[]; owners=[]; colors=[]
    pearl=(.59,.68,.82); charcoal=(.036,.059,.082); pad=(.10,.17,.22)
    accent=(.07,.82,.69); glass=(.007,.021,.036); light=(.42,1,.86)
    def profile(b,a,end,radii,colour,sides=12,up=(0,0,1)):
        a=np.array(a);axis=np.array(end)-a
        y=axis/np.linalg.norm(axis)
        x=np.cross(y,up)
        if np.linalg.norm(x)<.02:x=np.cross(y,[1,0,0])
        x/=np.linalg.norm(x);z=np.cross(x,y)
        start=len(xyz)
        for j,ring in enumerate(radii):
            u,w,d,*off=ring
            for k in range(sides):
                t=k*2*np.pi/sides
                xyz.append(a+u*axis+w*np.cos(t)*x+(d*np.sin(t)+(off[0] if off else 0))*z)
                owners.append(b);colors.append(colour)
                if j:
                    m=start+(j-1)*sides+k;n=start+(j-1)*sides+(k+1)%sides
                    triangles.extend([(m,m+sides,n),(n,m+sides,n+sides)])
        for j in range(1,sides-1):
            endi=len(xyz)-sides
            triangles.extend([(start,start+j,start+j+1),(endi,endi+j+1,endi+j)])
    def oval(b,c,w,h,d,color,sides=10):
        profile(b,np.array(c)-[0,h,0],np.array(c)+[0,h,0],
                [((1-np.cos(t))*.5,w*np.sin(t),d*np.sin(t)) for t in np.linspace(.08,np.pi-.08,7)],color,sides)
    def chest(i,y0,y1,rings,color):
        profile(i,(0,y0,0),(0,y1,0),rings,color,20)
    chest(1,.766,.939,[(0,.067,.051),(.35,.139,.103),(.74,.147,.106),(1,.108,.084)],pad)
    chest(1,.889,.932,[(0,.14,.105),(1,.128,.096)],accent)
    chest(2,.919,1.085,[(0,.110,.084),(.4,.10,.078),(1,.125,.084)],charcoal)
    chest(3,1.004,1.17,[(0,.105,.084),(.38,.124,.091),(.9,.15,.099),(1,.143,.095)],pearl)
    chest(4,1.106,1.343,[(0,.126,.088),(.41,.156,.106,.008),(.76,.168,.097,.006),(.91,.132,.077),(1,.061,.059)],pearl)
    chest(4,1.148,1.182,[(0,.143,.103,.006),(1,.153,.112,.006)],accent)
    oval(4,[0,1.251,.103],.037,.037,.014,pad)
    oval(4,[0,1.251,.115],.018,.018,.007,accent)
    oval(5,[0,1.375,0],.054,.088,.056,charcoal)
    chest(6,1.389,1.617,[(0,.039,.042,.031),(.16,.07,.076,.014),(.46,.09,.097,.002),(.72,.086,.095,-.002),(.89,.07,.077,-.003),(1,.027,.037,-.004)],pearl)
    oval(6,[0,1.504,.068],.085,.051,.04,glass,16)
    oval(6,[0,1.51,.105],.051,.006,.006,light)
    for b,sign in [(7,1),(30,-1)]:
        for i,r in [(b,.070),(b+1,.056),(b+2,.044),(b+5,.062),(b+6,.041),(b+7,.032)]:
            oval(i,POS[i],r,r,r,charcoal)
        oval(6,[sign*.087,1.502,0],.012,.029,.028,pad)
        oval(6,[sign*.096,1.502,0],.006,.019,.018,accent)
        for i,r,w,c in [(b,.078,.052,pearl),(b+1,.061,.035,pearl),(b+5,.052,.034,pearl),(b+6,.045,.027,pearl)]:
            profile(i,POS[i],POS[i+1],[(.04,r*.78,r*.76),(.22,r,r*1.07),(.45,r*.97,r*1.04),(.79,w*1.08,w*1.15),(.94,w,w)],c)
            profile(i,POS[i],POS[i+1],[(.74,w*1.25,w*1.31),(.82,w*1.16,w*1.21)],accent if i in [b,b+6] else pad)
        oval(b+1,POS[b+1]+[0,0,.043],.047,.055,.021,pad)
        oval(b+5,POS[b+5]+[.029*sign,0,0],.070,.068,.065,accent)
        x=POS[b+2,0]
        profile(b+2,(x,.005,-.054),(x,.005,.089),[(0,.042,.044,.048),(.52,.051,.07,.071),(1,.052,.034,.042)],pad,12,up=(0,1,0))
        oval(b+3,[x,.041,.125],.054,.04,.082,pearl)
        oval(b+7,POS[b+7]+[sign*.037,0,0],.046,.024,.04,pad)
        for j in range(b+8,b+23):
            to=POS[j+1] if (j-b-8)%3!=2 else POS[j]+(POS[j]-POS[j-1])*.82
            profile(j,POS[j],to,[(-.04,.008,.009),(.7,.008,.008),(1.04,.006,.006)],charcoal,6)
    v=np.array(xyz);ix=np.array(triangles)
    normals=np.zeros_like(v)
    m=np.cross(v[ix[:,1]]-v[ix[:,0]],v[ix[:,2]]-v[ix[:,0]])
    for i in range(3): np.add.at(normals,ix[:,i],m)
    normals/=np.maximum(1e-10,np.linalg.norm(normals,axis=1))[:,None]
    joints=np.zeros((len(v),4),dtype='<u2');joints[:,0]=owners
    weights=np.zeros((len(v),4));weights[:,0]=1
    return dict(POSITION=v,NORMAL=normals,COLOR_0=np.array(colors),JOINTS_0=joints,WEIGHTS_0=weights),ix.ravel()
BODY,INDEX=suit()
class Asset:
    def __init__(self):
        self.bin=bytearray()
        self.doc={'asset':{'version':'2.0','generator':'Cosmos • Stride 53'},'scene':0,'scenes':[{'nodes':[0,N]}],
            'skins':[],'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],'animations':[],
            'materials':[{'name':name,'doubleSided':True,'pbrMetallicRoughness':{'metallicFactor':metal,'roughnessFactor':rough}}
                         for name,metal,rough in [('Porcelain',.16,.48),('Tools',.29,.48)]]}
        self.props={}
        self.cache={}
        self.doc['skins'].append({'joints':list(range(N)),'skeleton':0,'inverseBindMatrices':self.array(np.linalg.inv(BIND).transpose(0,2,1).reshape(N,16))})
        for i,key in enumerate(BONES):
            n={'name':key,'translation':LOCAL[i,:3,3].tolist(),'rotation':R.from_matrix(LOCAL[i,:3,:3]).as_quat().tolist()}
            self.doc['nodes'].append(n)
            if i:self.doc['nodes'][PARENTS[i]].setdefault('children',[]).append(i)
        self.doc['nodes'].append({'name':'Suit','mesh':self.mesh(BODY,INDEX,0),'skin':0})
    def array(self,a):
        a=np.asarray(a)
        if a.ndim==1:a=a[:,None]
        dtype='<u2' if a.dtype.kind in 'iu' else '<f4'
        if dtype=='<u2':assert 0<=a.min()<=a.max()<65536
        raw=a.astype(dtype).tobytes()
        key=(len(a),a.shape[1],dtype,raw)
        if key in self.cache:return self.cache[key]
        if not np.isfinite(a).all():raise ValueError('nonfinite accessor')
        i=len(self.doc['accessors'])
        self.doc['bufferViews'].append({'buffer':0,'byteOffset':len(self.bin),'byteLength':len(raw)})
        self.bin.extend(raw);self.bin.extend(bytes(-len(self.bin)%4))
        kind={1:'SCALAR',3:'VEC3',4:'VEC4',16:'MAT4'}[a.shape[1]]
        acc={'bufferView':i,'componentType':5123 if dtype=='<u2' else 5126,'count':len(a),'type':kind}
        if kind in ('SCALAR','VEC3'):
            acc.update(min=a.astype(dtype).min(0).tolist(),max=a.astype(dtype).max(0).tolist())
        self.doc['accessors'].append(acc);self.cache[key]=i
        return i
    def mesh(self,data,index,mat):
        self.doc['meshes'].append({'primitives':[{'attributes':{k:self.array(v) for k,v in data.items()},'indices':self.array(index),'material':mat}]})
        return len(self.doc['meshes'])-1
    def add_prop(self,part):
        key=part['key']
        if key in self.props:return
        g=PROPS[key];vertices=floats(g['vertices']).reshape(-1,3)
        index=np.frombuffer(base64.b64decode(g['index']),'<u4')
        assert index.max()<len(vertices)
        attr={'POSITION':vertices}
        if g['color']:attr['COLOR_0']=floats(g['color']).reshape(-1,3)
        node=len(self.doc['nodes'])
        self.doc['nodes'].append({'mesh':self.mesh(attr,index,1),'name':'Tool'+str(node)+'_'+part['name'],'scale':[0,0,0]})
        self.props[key]=node;self.doc['scenes'][0]['nodes'].append(node)
    def take(self,role,times,world,items,meta):
        anim={'name':role,'samplers':[],'channels':[],'extras':meta}
        self.doc['animations'].append(anim)
        def key(i,path,values):
            if np.max(np.abs(values-values[:1]))<1e-7:values=values[:1]
            anim['channels'].append({'target':{'node':i,'path':path},'sampler':len(anim['samplers'])})
            anim['samplers'].append({'input':self.array(times[:len(values)]),'output':self.array(values),'interpolation':'LINEAR'})
        pos,rot=world
        for i,p in enumerate(PARENTS):
            if p<0:lpos=pos[:,i];lrot=rot[:,i]
            else:
                inv=rot[:,p].transpose(0,2,1)
                lpos=mul(inv,pos[:,i]-pos[:,p]);lrot=inv@rot[:,i]
            key(i,'translation',lpos);key(i,'rotation',quat(lrot))
        for k,i in self.props.items():
            v=items.get(k)
            if v is None:key(i,'scale',np.zeros((1,3)));continue
            key(i,'translation',v[:,:3]);key(i,'rotation',quat(matrix(v[:,3:7])))
            key(i,'scale',v[:,7:10] if v.shape[1]==10 else np.tile(v[:,7:8],(1,3)))
        # A static aiming pose can compress every channel to one key.
        # Keep its original hold time on the root translation in that case.
        if all(self.doc['accessors'][s['input']]['count']==1 for s in anim['samplers']) and len(times)>1:
            anim['samplers'][0].update(input=self.array(times),output=self.array(pos[:,0]))
    def save(self,target):
        self.doc['buffers']=[{'byteLength':len(self.bin)}]
        b=json.dumps(self.doc,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
        b+=b' '*(-len(b)%4)
        target.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(b)+len(self.bin)+28,len(b),b'JSON')+b+struct.pack('<I4s',len(self.bin),b'BIN\x00')+self.bin)

def fk(rot,root):
    points=np.zeros(rot.shape[:2]+(3,))
    for i,p in enumerate(PARENTS):
        if p>=0:points[:,i]=points[:,p]+mul(rot[:,p],LOCAL[i,:3,3])
    points+=root[:,None]-points[:,1:2]
    points[:,0]=0
    return points

