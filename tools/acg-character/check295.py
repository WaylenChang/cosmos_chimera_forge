"""Check the local lining correction on mounted meshes, triangle by triangle."""
from cloth295 import room,base,digest
from report292 import clips,read,geometry,measure,np

def verify(clip):
    old,new=(read(folder,clip) for folder in (base,room))
    for folder,data in [(base,old),(room,new)]:
        assert data['served']['studio.js']==digest(folder/'studio.js')
    assert old['summary']==new['summary'] and old['cuts']==new['cuts']
    for prior,after in zip(old['results'],new['results'],strict=True):
        assert prior['j']==after['j']
        for name,info in old['cuts'].items():
            a,b=(np.array(s['walls'][name]) for s in (prior,after))
            n=len(a)//2
            assert np.array_equal(a[:n],b[:n]),(clip,name,'outer drift')
            before=geometry(info,a)
            corrected=geometry(info,b)
            for j in [1,2]:
                assert not (corrected[j]&~before[j]).any(),(clip,name,'newly reversed or opposed')
        u,v=(np.array(measure(data,s)) for data,s in [(old,prior),(new,after)])
        assert (v[:5]<=u[:5]+.001).all(),(clip,prior['j'],v-u)
        print(clip,prior['j'],int(u[6]),int(v[6]),int(v[7]),int(v[8]))

if __name__=='__main__':
    for clip in clips:verify(clip)
