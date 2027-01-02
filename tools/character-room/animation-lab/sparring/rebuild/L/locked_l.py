"""Byte comparison on raw glTF inputs and outputs, including repeated tracks."""
from pathlib import Path
import struct,json,hashlib,numpy as np
R=Path(__file__).resolve().parents[6]
BASE=R/'.local/rebuild40';D=BASE/'poles/L'
def read(file):
    data=file.read_bytes();n=struct.unpack_from('<I',data,12)[0]
    assert len(data)==struct.unpack_from('<I',data,8)[0]
    obj=json.loads(data[20:20+n]);buf=memoryview(data)[28+n:]
    def track(i):
        acc=obj['accessors'][i];b=obj['bufferViews'][acc['bufferView']]
        a=b['byteOffset'];return np.frombuffer(buf[a:a+b['byteLength']],np.uint8).reshape(acc['count'],-1)
    return {v['name']:v for v in obj['animations']},track,hashlib.sha256(data).hexdigest(),obj['asset']['extras']
def run():
    report={}
    for file in sorted((BASE/'B').glob('*_pL.glb')):
        stem=file.stem[:-3];f=BASE/'B'/(stem+'_pK.glb')
        a,t,old,aa=read(f);b,u,new,bb=read(file)
        assert list(a)==list(b) and aa['combinations']==bb['combinations'] and aa['transitions']==bb['transitions']
        assert bb['motionParent']==old and bb['revision']==25
        log=json.loads((D/(stem+'-solve.json')).read_bytes())
        locked={k:np.zeros(v['extras']['frames'],bool) for k,v in a.items()}
        for k,c in a.items():
            h=locked[k];h[:2]=True;h[-2:]=True;e=c['extras']
            if e.get('entry') and stem=='sword_2h':
                end=4*e['entry'][2]+1;h[end-2:end+2]=True
            if e.get('combo'):
                i,j=e['depart'],e['resume']
                locked[e['attack']][i-1:i+2]=True
                locked[e['target']][j-1:j+2]=True
            if e['event']:
                for tick in e.get('beats') or [e['event']['tick']]:h[max(tick-3,0):tick+4]=True
        changes={};total=0
        for k,ac in a.items():
            bc=b[k];ea=ac['extras'];eb=bc['extras']
            for tag in ['id','route','frames','start','end','entry','delta','target','attack','depart','resume','beats','phases']:
                assert ea.get(tag)==eb.get(tag),(stem,k,tag)
            assert eb['revision']==25 and ac['channels']==bc['channels']
            if ea['event']:assert ea['event']['tick']==eb['event']['tick']
            editable=np.zeros(ea['frames'],bool)
            editable[log.get(k,{}).get('edited',[])]=True
            assert not np.any(editable&locked[k]),(stem,k)
            edited=np.zeros_like(editable)
            for entry in ac['channels']:
                i=entry['sampler'];s=ac['samplers'][i];q=bc['samplers'][i]
                assert np.array_equal(t(s['input']),u(q['input']))
                x=t(s['output']);y=u(q['output']);total+=1
                if np.array_equal(x,y):continue
                assert x.shape==y.shape and len(x)==len(editable)
                changed=(x!=y).any(1)
                assert not (changed&~editable).any(),(stem,k)
                edited|=changed
            if edited.any():changes[k]=np.flatnonzero(edited).tolist()
        report[stem]=dict(hash=new,parent=old,changes=changes,clips=len(a),channels=total)
        print(stem,len(a),total,len(changes),flush=True)
    assert len(report)==7
    (D/'locked.json').write_text(json.dumps(report,indent=1))
if __name__=='__main__':run()

