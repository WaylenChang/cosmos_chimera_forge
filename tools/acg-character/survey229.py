"""Full mounted survey with post-skin accessory measurements and continuous hand/arm history."""
from cloth229 import room,base,digest
from pathlib import Path
from probe214 import change
import json,os,subprocess,sys

here=Path(__file__).parent
player='8a96f1303a3f51c17353a26f9aa3dd69e510046f4b47736b89981bed1f5fcc75'


def probe():
    code=(base/'travel185.js').read_text()
    assert 'const hits=contacts(panels);' in code and 'travel,count' in code
    sample=(here/'accessory228.js').read_text().split('   results.push(')[0]
    sample+="""
   const assemblies={};
   for(const [key,g] of Object.entries(groups)){
    const list=meshes.filter(m=>m.group===key);
    if(!list.length||!Number.isFinite(g.arc)||Math.abs(g.arc-g.length)>1e-8)throw Error('Invalid textile '+key);
    const peak=k=>Math.max(...list.map(m=>m[k]))*1000;
    assemblies[key]=[peak('maxStretch'),peak('maxShrink'),peak('peak'),Math.abs(g.arc-g.length)*1000];
   }
   if(Object.keys(assemblies).length!==7)throw Error('Missing textile assembly');
"""
    return change(code,'   rows.push({t,fitMs,hits,',sample+'   rows.push({t,fitMs,hits,assemblies,')


def stage():
    runner=change((room/'survey.cjs').read_text(),"'survey.js'","'coverage.js'")
    assert '19029/' in runner
    (room/'coverage.js').write_bytes(probe().encode())
    (room/'coverage.cjs').write_bytes(runner.encode())


def roll():
    code=(room/'coverage.cjs').read_text()
    code=change(code," const count=await ev('asset.actualClips.size');",""" const count=1;
 const roll=await ev("[...asset.actualClips].findIndex(([,c])=>c.name==='chr_roll_dodge_backward')");
 if(roll<0)throw Error('Missing roll');""")
    code=change(code,'for(let i=0;i<count;i+=step){','for(const i of [roll]){')
    path=room/'roll229.cjs'
    path.write_bytes(code.encode())
    try:
        subprocess.run(['node',path,'detail'],env={**os.environ,'CONTINUOUS':'1','OUT':'roll229'},check=True)
    finally:
        path.unlink(missing_ok=True)
    confirm()


def confirm():
    path=room/'roll229'
    [clip]=json.loads((path/'result.json').read_bytes())
    original=next(x for x in json.loads((base/'challenge/result.json').read_bytes()) if x['name']==clip['name'])
    assert len(clip['rows'])==20
    for i,(r,s) in enumerate(zip(clip['rows'],original['rows'],strict=True)):
        for k in ('t','panels','strain','hits','walls','bottoms'):
            if r[k]!=s[k]:raise ValueError((i,k))
        assert len(r['assemblies'])==7
    print('All 20 backward roll frames match 223 for both sleeves and waist')


def verify():
    if digest(room/'studio.js')!=player or (room/'coverage.js').read_text()!=probe():
        raise ValueError('Survey player or probe drift')
    job=room/'roll229'
    for k in ['served.json','mount.json']:
        data=json.loads((job/k).read_bytes())
        if k=='served.json':
            assert data['studio.js']==player and data['amemori_sumiha-astra_fit.glb']==digest(base/'amemori_sumiha.glb')
        else:assert data==json.loads((base/'challenge'/k).read_bytes())
    confirm()


if __name__=='__main__':
    stage()
    roll()
    verify()
