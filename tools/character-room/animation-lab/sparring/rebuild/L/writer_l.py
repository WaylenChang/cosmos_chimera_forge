"""Write L only. Unedited clips, protected strike windows and cut samples retain K tracks."""
from common_l import *

from readback import PARENTS,N
import struct
def binary_patch(w,changes):
    src=path(w.stem,'K');dest=path(w.stem,'L')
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
        k=a['name'];e=a['extras'];e['revision']=25
        if k not in changes:continue
        x,y=changes[k]
        edit=np.zeros(size(x),bool)
        for v,u in zip(x,y):edit|=np.max(abs(v-u).reshape(len(edit),-1),axis=1)>1e-10
        h,q,o,m=y
        if not edit.any():continue
        assert not edit[:2].any() and not edit[-2:].any()
        for t in beats(e):assert not edit[max(0,t-1):t+2].any(),(w.stem,k,t)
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
            if j in (12,13,14,35,36,37) and mode=='rotation':update(channel,transpose(q[:,PARENTS[j]])@q[:,j])
            if j==N+1 and mode=='translation':update(channel,o)
            if j==N+1 and mode=='rotation':update(channel,m)
        temp=Asset();temp.add_prop(w.prop)
        old=copy.deepcopy(e);store(temp,w,k,y,e);e['revision']=25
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
        assert meta['stage']=='L' and meta['motionParent']==sha(src)
        backup=ROOT_L/(sha(dest)[:16]+'-'+dest.name)
        if not backup.exists():backup.write_bytes(dest.read_bytes())
    tmp=dest.with_suffix('.partial');tmp.write_bytes(glb)
    assert len(load(tmp)['animations'])==len(doc['animations'])
    tmp.replace(dest)
    print('L export',dest.name,sha(dest),flush=True)


