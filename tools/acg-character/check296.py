"""Measure local curvature, panel spacing and changes in the loaded pose."""
from report292 import clips,read,measure,join,np,norm
from cloth296 import room,base,digest

def compare(folder,reference,clip):
    first,last=(read(f,clip) for f in [reference,folder])
    assert last['served']['studio.js']==digest(folder/'studio.js')
    assert first['cuts']==last['cuts'] and first['summary']==last['summary']
    for d in (first,last):
        gaps=[join(d,p) for p in ('Red skirt','Over skirt')]
        for r,s in enumerate(d['results']):
            turns=0
            excursion=[]
            for k,info in d['cuts'].items():
                def panel(sample):
                    a=np.array(sample['walls'][k])
                    return a[:len(a)//2].reshape(-1,info['width'],3)
                p=panel(s)
                b=np.diff(p,axis=0)
                turns+=((b[1:]*b[:-1]).sum(axis=-1)<0).sum()
                delta=norm(p-panel(first['results'][r]))
                assert delta[0].max()<1e-6
                excursion.extend(delta[-1]*1000)
            gap=max(abs(rows[r][:,0]-ref[:,0]).max() for ref,rows in gaps)
            print(d['served']['studio.js'][:5],s['j'],turns,*np.round([gap,np.max(excursion),*measure(d,s)[1:]],3))

if __name__=='__main__':
    for clip in clips:
        print(clip)
        compare(room,base,clip)
