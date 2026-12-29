"""Verify the final world-space waistband against the skinned reference cut."""
from report292 import clips,read,norm,np,measure,geometry
from cloth300 import room,base,digest


def check(folder,ref,clip):
    d=read(folder,clip)
    b=read(ref,clip)
    assert d['served']['studio.js']==digest(folder/'studio.js')
    assert b['cuts']==d['cuts'] and b['summary']==d['summary']
    assert b['served']['amemori_sumiha-astra_fit.glb']==d['served']['amemori_sumiha-astra_fit.glb']
    for s,orig in zip(d['results'],b['results'],strict=True):
        assert s['pins'].keys()==s['walls'].keys()==d['cuts'].keys()
        drifts=[]
        new=removed=turns=0
        for k,info in d['cuts'].items():
            w=info['width']
            v=np.array(s['walls'][k])
            assert len(s['pins'][k])==w
            drifts.append((float(norm(v[:w]-s['pins'][k]).max()*1000),k))
            cur=geometry(info,v)[1]
            old=geometry(info,orig['walls'][k])[1]
            new+=sum(cur&~old)
            removed+=sum(old&~cur)
            a=np.diff(v[:len(v)//2].reshape(-1,w,3),axis=0)
            turns+=((a[1:]*a[:-1]).sum(axis=-1)<0).sum()
        print(clip,s['j'],np.round(measure(d,s),4),'turns',turns,'new',new,'removed',removed,'drift mm',sorted(drifts,reverse=True)[:2])


if __name__=='__main__':
    for clip in clips:check(room,base,clip)
