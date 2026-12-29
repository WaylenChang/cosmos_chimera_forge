"""Publish additive review layers with invariant media and original keyframes."""
import json, os
from pathlib import Path
import lift_pose as model
import torch
torch.set_num_threads(2)
cache=model.CACHE
work=cache/'focused-two'
def read(path):return json.loads(path.read_bytes())
def publish(k):
    path=cache/(k+'.json')
    old=path.read_bytes()
    d=json.loads(old)
    orig=read(work/path.name)
    d.pop("focusRepair",None)
    assert d==orig
    details=read(work/(k+'-details.json'))
    assert details and all(0<=int(i)<len(d['frames']) for i in details)
    layer=dict(details=details)
    if k=='m68_8':
        frames=read(work/'body.json')['frames']
        assert [p[0] for p in d['frames']]==[p[0] for p in frames]
        # The long bow limbs resemble arms. Anchor the visible grip and
        # suppress implausible tool-tip wrists before lifting the body.
        for i,(_,pts) in enumerate(frames):
            if str(i) not in details:continue
            grip,tip=details[str(i)]['blades'][0]
            for j in (5,6):
                x,y,_=pts[j]
                if ((x-tip[0])*320)**2+((y-tip[1])*180)**2<18**2:
                    pts[j-2][2]=pts[j][2]=0
            wrist=min((5,6),key=lambda j:((pts[j][0]-grip[0])*320)**2+((pts[j][1]-grip[1])*180)**2)
            if pts[5][2]==0 and pts[6][2]>0:wrist=5
            if pts[6][2]==0 and pts[5][2]>0:wrist=6
            pts[wrist]=[*grip,1.]
        valid=sum(sum(v>=.45 for x,y,v in p)>=8 for t,p in frames)
        assert valid>0
        depth=model.lift(model.parameters(),frames,16/9)
        print('2D',valid,'3D',sum(bool(x) for x in depth),flush=True)
        assert any(depth)
        layer.update(frames=frames,depth=depth)
    d['focusRepair']=layer
    tmp=path.with_suffix('.focus.tmp')
    tmp.write_text(json.dumps(d,separators=(',',':'),allow_nan=False),encoding='utf8')
    assert path.read_bytes()==old
    os.replace(tmp,path)
    check=read(path)
    check.pop('focusRepair')
    assert check==orig
    print(k,len(details),'original preserved',flush=True)
for k in ['e34','m68_8']:publish(k)
