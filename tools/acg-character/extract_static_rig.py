"""Export only reachable static GLB data and a separate action contract."""
from pathlib import Path
import json,struct,hashlib,sys
def pad(x,c=b'\0'):return x+c*(-len(x)%4)
def extract(src,out):
 raw=src.read_bytes()
 if len(raw)<28 or struct.unpack_from('<4sII',raw)!=(b'glTF',2,len(raw)):
  raise ValueError(f'{src} is not a complete GLB 2.0')
 n=struct.unpack_from('<I',raw,12)[0]
 g=json.loads(raw[20:20+n])
 if g.get('extensionsUsed') or len(g['buffers'])!=1 or 'uri' in g['buffers'][0]:
  raise ValueError('Expected one embedded buffer without extensions')
 if raw[16:20]!=b'JSON' or raw[24+n:28+n]!=b'BIN\0' or len(raw)-28-n<g['buffers'][0]['byteLength']:
  raise ValueError('Invalid or truncated GLB chunks')
 binary=raw[28+n:]
 old=g.pop('animations')
 extras=g['asset']['extras']
 actions=[dict(name=c['name'],loop=c['name'] in extras['cyclicClips']) for c in old]
 events={c['name']:c['extras']['authored_events'] for c in old if c.get('extras',{}).get('authored_events')}
 extras.pop('fabricBake16',None)
 refs=[]
 for mesh in g['meshes']:
  for p in mesh['primitives']:
   if 'indices'in p:refs.append((p,'indices'))
   for attrs in [p['attributes'],*p.get('targets',[])]:
    refs.extend((attrs,k)for k in attrs)
 refs.extend((s,'inverseBindMatrices')for s in g['skins']if 'inverseBindMatrices'in s)
 keep=sorted({o[k]for o,k in refs})
 remap={v:i for i,v in enumerate(keep)}
 for o,k in refs:o[k]=remap[o[k]]
 original=g['accessors']
 g['accessors']=[g['accessors'][i]for i in keep]
 views=[*g['accessors'],*g.get('images',[])]
 views=[v for v in views if 'bufferView'in v]+[a['sparse'][k]for a in g['accessors']if 'sparse'in a for k in ('indices','values')]
 order=sorted({v['bufferView']for v in views})
 # Even unused bytes of a shared buffer view could retain motion data.
 for clip in old:
  for sampler in clip['samplers']:
   for attr in ('input','output'):
    a=original[sampler[attr]]
    if 'sparse' in a or a.get('bufferView') in order:
     raise ValueError('Isolate sparse or shared animation data before extracting this rig')
 mapping={v:i for i,v in enumerate(order)}
 for v in views:v['bufferView']=mapping[v['bufferView']]
 g['bufferViews']=[g['bufferViews'][i]for i in order]
 buf=bytearray()
 for v in g['bufferViews']:
  pos=v.get('byteOffset',0)
  if pos<0 or pos+v['byteLength']>len(binary):raise ValueError('Buffer view out of bounds')
  v['byteOffset']=len(buf)
  buf.extend(pad(binary[pos:pos+v['byteLength']]))
 g['buffers']=[dict(byteLength=len(buf))]
 js=pad(json.dumps(g,ensure_ascii=False,separators=(',',':')).encode(),b' ')
 result=struct.pack('<4s4I',b'glTF',2,28+len(js)+len(buf),len(js),0x4e4f534a)+js+struct.pack('<II',len(buf),0x004e4942)+buf
 (out/src.name).write_bytes(result)
 return actions,events,dict(name=src.name,source=hashlib.sha256(raw).hexdigest(),static=hashlib.sha256(result).hexdigest(),animations=0,views=len(order),bytes=len(buf))
if __name__=='__main__':
 src,out=map(Path,sys.argv[1:])
 if not src.is_dir() or not any(src.glob('*.glb')):raise ValueError('Missing source GLBs')
 if any((out.parent/(n+'.json')).exists() for n in ('actions','static-proof','events-review')):
  raise FileExistsError('Choose a new work directory to preserve previous evidence')
 out.mkdir(exist_ok=False,parents=True)
 records=[]
 for f in sorted(src.glob('*.glb')):
  a,e,m=extract(f,out)
  if records and (a!=actions or e!=events):raise ValueError('Inconsistent LOD action contracts')
  actions,events=a,e
  records.append(m)
 assert records
 for name,obj in [('actions',actions),('static-proof',records),('events-review',events)]:
  (out.parent/(name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')
 print(len(actions),len(events),records)

