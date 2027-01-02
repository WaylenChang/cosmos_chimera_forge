"""G source import. Preserve channel times, handedness and original file identities."""
from pathlib import Path
import sys, xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from poles_e_sources import *
G=WORKP/'G'
SRC=G/'sources'
LICENSE='https://creativecommons.org/licenses/by-sa/3.0/'
CREDIT='Wildfire Games (http://www.wildfiregames.com/), 0 A.D. biped motion, adapted for a local study under '+LICENSE
URL='https://github.com/0ad/0ad/blob/master/binaries/data/mods/public/art/animation/biped/infantry/'
NODES={1:'hip',2:'spine',3:'spine1',4:'chest',5:'neck',6:'head'}
for start,s in [(7,'L'),(30,'R')]:
    NODES.update({i+start:j+'_'+s for i,j in enumerate(['thigh','leg','foot','foot','shoulder','arm','forearm','hand'])})
AD={**{'pike'+str(i):'attack_melee_0'+str(i) for i in range(1,4)},
    **{'standard'+str(i):'carnyx_attack_melee_0'+str(i) for i in range(1,5)},
    'pikeIdle':'idle_ready_01','flagIdle':'carnyx_idle_ready_01','pikeWalk':'walk_ready','flagJog':'carnyx_jog_ready'}
@lru_cache(None)
def decode(key):
    f=SRC/(AD[key]+'.dae')
    tree=ET.parse(f)
    for n in tree.iter():n.tag=n.tag.split('}')[-1]
    assert tree.find('.//up_axis').text=='Z_UP'
    frames={}
    for a in tree.findall('.//animation'):
        ch=a.find('channel')
        if ch is None or not ch.get('target').endswith('/transform'):continue
        name=ch.get('target').split('/')[0]
        values={x.get('id'):np.fromstring(x.find('float_array').text,sep=' ') for x in a.findall('source') if x.find('float_array') is not None}
        io={x.get('semantic'):values[x.get('source')[1:]] for x in a.findall('sampler/input') if x.get('semantic') in ['INPUT','OUTPUT']}
        if name=='Biped':action=a.get('id')[6:-10]
        assert name not in frames and np.all(np.diff(io['INPUT'])>0)
        frames[name]=(io['INPUT'],io['OUTPUT'].reshape(-1,4,4))
    base=tree.find('.//visual_scene/node[@id="Biped"]')
    grid=frames['Biped_hip'][0]
    globalM={}
    def walk(n,mat):
        id=n.get('id')
        if id!='Biped' and n.get('name') not in NODES.values():return
        assert np.allclose(grid,frames[id][0])
        mat=mat@frames[id][1]
        globalM[n.get('name')]=mat
        for child in n.findall('node'):walk(child,mat)
    walk(base,np.eye(4))
    p=np.zeros((len(grid),53,3))
    for j,name in NODES.items():p[:,j]=globalM[name][:,:3,3]@np.array([[1,0,0],[0,0,-1],[0,1,0]])
    length=sum(np.median(norm(p[:,i]-p[:,i+1])) for i in [7,8])
    p*=sum(norm(POS[i]-POS[i+1]) for i in [7,8])/length
    meta=dict(name=action,key=key,file=f.name,sha256=sha(f),seconds=float(grid[-1]),license='CC-BY-SA-3.0',pack='0 A.D.',credit=CREDIT,
              url=URL+('standard_bearer/' if 'carnyx' in f.name else 'pikeman/')+f.name)
    return grid,p,meta

def body_frame(p,left,right,lower,upper):
    x=unit(p[:,left]-p[:,right]);z=unit(np.cross(x,p[:,upper]-p[:,lower]))
    return np.stack([x,np.cross(z,x),z],2)
def sample_ad(key,u):
    grid,p,meta=decode(key)
    a=np.stack([np.interp(u*grid[-1],grid,r) for r in p.reshape(len(p),-1).T],1).reshape(len(u),53,3)
    s=np.diag([-1.,1.,1.])
    a=a[:,MIRROR]@s
    h=a[:,1].copy()
    a-=h[:,None]
    hip=body_frame(a,7,30,1,3);chest=body_frame(a,12,35,2,5)
    result={1:hip,2:blend(hip,chest,np.full(len(u),.43)),3:blend(hip,chest,np.full(len(u),.76)),4:chest}
    for i in (12,13,35,36,7,8,30,31):
        ref=hip if i in (7,8,30,31) else chest
        result[i]=aim(mul(ref,unit(POS[i+1]-POS[i])),unit(a[:,i+1]-a[:,i]))@ref
    return h-h[:1],a,result
if __name__=='__main__':
    for key in AD:
        grid,p,meta=decode(key)
        a=(p-p[:,1:2])
        d=a[:,14]-a[:,37]
        z=a[:,[14,37],2].mean(1)
        print(key,meta['name'],round(grid[-1],2),'peak',round(grid[z.argmax()]/grid[-1],3),'reach',z.min().round(2),z.max().round(2),'spacing',norm(d).min().round(2),norm(d).max().round(2),'axis',d[z.argmax()].round(2))
    print('hand positions',a[0,[14,37]],'stance',a[0,[7,30,9,32]])

