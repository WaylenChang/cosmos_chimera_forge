"""Register both pre-rebuild banks. Never open a prior take as motion input."""
from human import *
from kay import pins,origin
def verify():
    lock=OUT/'legacy.json'
    sums={}
    for version in ('A','B'):
        man=LEGACY/version/'manifest.json'
        data=json.loads(man.read_bytes())
        sums[version+'/manifest.json']=sha(man)
        for row in data['rows']:
            name=version+'/'+row['stem']+'.glb'
            sums[name]=sha(LEGACY/name)
            assert sums[name]==row['sha256']
    assert len(sums)==82
    if lock.exists():assert sums==json.loads(lock.read_bytes())
    else:lock.write_text(json.dumps(sums,indent=2),encoding='utf8')
    print('Pinned or rechecked both original banks',len(sums),sha(lock))
if __name__=='__main__':
    verify()
    (OUT/'sources.json').write_text(json.dumps({g:dict(url=origin+g+'.glb',sha256=pin,author='Kay Lousberg',license='CC0') for g,pin in pins.items()},indent=2))

