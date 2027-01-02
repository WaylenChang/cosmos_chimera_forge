"""Write K only. Unedited clips, protected strike windows and cut samples retain J tracks."""
from solver_k import *
from support_k import refit_support
from readback import PARENTS,N
import struct
def binary_patch(w,changes):
    src=path(w.stem,'J');dest=path(w.stem,'K')
    doc=load(src);orig=src.read_bytes()
    off=28+struct.unpack_from('<I',orig,12)[0]
    body=bytearray(orig[off:]);tail=bytearray()
    def array(i):
        a=doc['accessors'][i];buf=doc['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and not a.get('byteOffset',0)
        return np.frombuffer(body,'<f4',buf['byteLength']//4,buf['byteOffset']).reshape(a['count'],-1)
    from collections import Counter
    freq=Counter(s['output'] for a in doc['animations'] for s in a['samplers'])
    for a in doc['animations']:
        k=a['name'];e=a['extras'];e['revision']=24
        if k not in changes:continue
        x,y=changes[k]
        edit=np.zeros(size(x),bool)
        for v,u in zip(x,y):edit|=np.max(abs(v-u).reshape(len(edit),-1),axis=1)>1e-10
        h,q,o,m=y
        if not edit.any():continue
        assert not edit[:2].any() and not edit[-2:].any()
        for t in beats(e):assert not edit[max(0,t-8):t+9].any(),(w.stem,k,t)
        def update(channel,v):
            sample=a['samplers'][channel['sampler']]
            accessor=sample['output'];old=array(accessor)
            if v.ndim==3:
                v=quat(v);v*=np.where(dot(v,old)<0,-1.,1.)[:,None]
            if abs(v-old).max()<1.25e-7:return
            assert len(old)==len(v),(k,channel,len(old))
            if freq[accessor]>1:
                # The writer interns equal tracks across aliases. Use a new
                # accessor for each edited instance and leave the source intact.
                desc=copy.deepcopy(doc['accessors'][accessor])
                buf=copy.deepcopy(doc['bufferViews'][desc['bufferView']])
                buf['byteOffset']=len(body)+len(tail)
                desc['bufferView']=len(doc['bufferViews']);doc['bufferViews'].append(buf)
                accessor=len(doc['accessors']);doc['accessors'].append(desc)
                sample['output']=accessor
                old=old.copy();old[edit]=v[edit]
                tail.extend(old.astype('<f4').tobytes())
            else:old[edit]=v[edit]
            for tag,func in [('min',np.min),('max',np.max)]:
                if tag in doc['accessors'][accessor]:doc['accessors'][accessor][tag]=func(old,axis=0).tolist()
        for channel in a['channels']:
            j=channel['target']['node'];mode=channel['target']['path']
            if j==1 and mode=='translation':update(channel,h)
            if j<N and mode=='rotation' and j>0:update(channel,transpose(q[:,PARENTS[j]])@q[:,j])
            if j==N+1 and mode=='translation':update(channel,o)
            if j==N+1 and mode=='rotation':update(channel,m)
        temp=Asset();temp.add_prop(w.prop)
        old=copy.deepcopy(e);store(temp,w,k,y,e);e['revision']=24
        def preserve(src,dst):
            for key,val in src.items():
                if isinstance(val,list) and len(val)==len(edit):
                    for i in np.flatnonzero(~edit):dst[key][i]=val[i]
        preserve(old,e);preserve(old['event'],e['event'])
    doc['asset']['extras']=w.tags
    doc['buffers'][0]['byteLength']=len(body)+len(tail)
    b=json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
    b+=b' '*(-len(b)%4)
    glb=struct.pack('<4sIII4s',b'glTF',2,28+len(b)+len(body)+len(tail),len(b),b'JSON')+b+struct.pack('<I4s',len(body)+len(tail),b'BIN\0')+body+tail
    if dest.exists():
        meta=load(dest)['asset']['extras']
        assert meta['stage']=='K' and meta['motionParent']==sha(src)
        backup=ROOT_K/(sha(dest)[:16]+'-'+dest.name)
        if not backup.exists():backup.write_bytes(dest.read_bytes())
    tmp=dest.with_suffix('.partial');tmp.write_bytes(glb)
    assert len(load(tmp)['animations'])==len(doc['animations'])
    tmp.replace(dest)
    print('K export',dest.name,sha(dest),flush=True)

def build(stem):
    w=config(stem);locks=ports(w);changes={};log={}
    def one(k):
        if k in changes:return changes[k][1]
        x,e=read(w,k);z=copy7(x)
        if e.get('entry') and not w.sword:
            parent,a,n=e['entry'];src=w.byid[parent]
            if src in w.arms:
                old,new=changes[src] if src in changes else (read(w,src)[0],one(src))
                for v,p,r in zip(z,old,new):
                    sl=slice(4*a,4*(a+n)+1)
                    v[:4*n+1]+=r[sl]-p[sl]
        if k in w.arms:
            y,record=repair(w,z,e,k,locks[k])
            y,plantlog=refit_support(w,x,y,k,e,locks[k])
            record.extend(plantlog)
            print(stem,k,'arm',round(spikes(x).max(),2),round(spikes(y).max(),2),record,flush=True)
        else:
            y,record=feet_fix(w,z,k,locks[k])
            print(stem,k,'foot',np.round(scorefeet(y),3),flush=True)
        assert all(np.max(abs(a[locks[k]]-b[locks[k]]))<2e-7 for a,b in zip(y,x)) or e.get('entry')
        changes[k]=(x,y);log[k]=dict(record=record,edited=np.flatnonzero(np.logical_or.reduce([np.max(abs(u-v).reshape(size(x),-1),axis=1)>1e-10 for u,v in zip(x,y)])).tolist())
        return y
    for k in w.arms+w.slides:
        if k==w.roles[WH]:
            x=read(w,k)[0];changes[k]=(x,x);log[k]=dict(edited=[],record=[])
        else:one(k)
    w.tags['directionK']=dict(parent=w.name,description='Local root support, elbow and recovery repair. Frozen strike windows.',changed=[k for k,r in log.items() if r['edited']])
    dump(ROOT_K/(stem+'-solve.json'),log)
    binary_patch(w,changes)
if __name__=='__main__':build(sys.argv[1])
