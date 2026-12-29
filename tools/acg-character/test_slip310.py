"""Guard the multi-motion sleeve comparison against misleading pass counts."""
from copy import deepcopy
from slip310 import baseline,compare,candidate
import subprocess

if __name__=='__main__':
    clips=baseline()
    assert sum(len(c['rows']) for c in clips)==233
    for c in clips:
        result=compare(c,c)
        assert not result['new'] and not result['changed']
    a=clips[0]
    b=deepcopy(a)
    row=b['rows'][2]
    row['walls'][0]['reversed']+=1
    row['panels'][0][4]+=.005
    row['strain'][0][1]+=3
    result=compare(a,b)
    assert result['changed']==1
    assert {'reversed','gauge','stretch'}<={x[2] for x in result['new']}
    for key in ('waist','t','bottoms','assemblies'):
        b=deepcopy(a)
        b['rows'][2][key]=None
        try:compare(a,b)
        except ValueError:pass
        else:raise AssertionError(key)
    src=candidate()
    block=src[src.index(' function contact201()'):src.index(' let recover206=false;')]
    assert 'slip201=.5;' in block and not any(x in block for x in ('chr_','.clip','.motion'))
    subprocess.run(['node','--check','--input-type=module'],input=src.encode(),check=True)
    print('All 233 control poses, regression detection, independent garment guards and syntax passed.')
