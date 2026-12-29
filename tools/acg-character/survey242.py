"""Continuous material coverage of the dressed 242 room, including both straps."""
from cloth242 import room,digest,ROOT
from survey229 import probe as garment
from probe214 import change
from pathlib import Path
import json,os,subprocess,math
here=Path(__file__).parent
player='673f9feb87b56f3ee0b5bcd05fae3c1a79abfe9cb766c8023eb8ddfdfa57fed0'


def probe():
    code=garment()
    assert code==(room/'travel185.js').read_text()
    marker=' for(const [id,c] of clips.slice(first,last)){'
    code=change(code,marker,(here/'railsSurvey242.js').read_text()+marker)
    return change(code,'rows.push({t,fitMs,hits,assemblies,','rows.push({t,fitMs,hits,webbing:track242(),assemblies,')


def runner():
    code=change((room/'survey.cjs').read_text(),"'survey.js'","'coverage.js'")
    assert '19042/' in code
    return change(code,'},360000);','},1200000);')


def rails(data):
    expected={a+s for a in ['Shoulder strap','Strap pad','Strap leather'] for s in ('','.001')}
    for clip in data:
        for r in clip['rows']:
            d=r['webbing']
            assert len(d['anchors'])==2 and all(0<=v<1e-9 for v in d['anchors'])
            assert len(d['shifts'])==2 and all(0<=v<=4.00001 for v in d['shifts'])
            assert set(d['readings'])==expected
            for lo,hi,travel in d['readings'].values():
                assert 0<=lo<=hi and travel>=0 and math.isfinite(hi+travel)
                if not r['t']:assert travel==0


def finish(data):
    original=json.loads((ROOT/'rain82cloth198/survey198/result.json').read_bytes())
    def schedule(clips):
        return [(c['id'],c['name'],c['duration'],[r['t'] for r in c['rows']]) for c in clips]
    if schedule(original)!=schedule(data):
        raise ValueError('Action roster or step history changed')
    rails(data)


def verify():
    assert digest(room/'studio.js')==player
    assert (room/'coverage.js').read_text()==probe() and (room/'coverage.cjs').read_text()==runner()
    path=room/'railsCheck242'
    for k in ['served.json','mount.json']:
        assert (path/k).read_bytes()==(room/'runOnly242'/k).read_bytes()
    data=json.loads((path/'result.json').read_bytes())
    rails(data)
    [clip]=data
    [before]=json.loads((room/'runOnly242/result.json').read_bytes())
    assert clip['id']==before['id'] and len(clip['rows'])==24
    for x,y in zip(before['rows'],clip['rows'],strict=True):
        for key in ['t','hits','walls','strain','panels','bottoms']:
            if x[key]!=y[key]:raise ValueError((key,x['t']))
        assert len(y['assemblies'])==7
    print('Verified 24 matched poses and six webbing meshes',flush=True)


def stage():
    (room/'coverage.js').write_bytes(probe().encode())
    (room/'coverage.cjs').write_bytes(runner().encode())
    code=change(runner()," const count=await ev('asset.actualClips.size');",""" const count=1;
 const check=await ev("[...asset.actualClips].findIndex(([,c])=>c.name==='chr_run')");
 if(check<0)throw Error('Missing run');""")
    code=change(code,'for(let i=0;i<count;i+=step){','for(const i of [check]){')
    path=room/'railsCheck242.cjs'
    path.write_bytes(code.encode())
    try:
        subprocess.run(['node',path,'detail'],env={**os.environ,'CONTINUOUS':'1','OUT':'railsCheck242'},check=True)
    finally:
        path.unlink(missing_ok=True)
    verify()


if __name__=='__main__':
    stage()
