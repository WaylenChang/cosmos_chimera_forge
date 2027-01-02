"""Recheck the review bundle, compare H anchors and report regressions separately."""
from report_i import *
from collections import Counter

def main():
    with zipfile.ZipFile(DIR/'I-review.zip') as archive:
        for name in archive.namelist():
            f=(ROOT/name).resolve()
            assert f.is_relative_to(ROOT) and f.read_bytes()==archive.read(name),name
        print('I package matches',len(archive.namelist()),'files')
    with zipfile.ZipFile(DIR.parent/'H/H-review.zip') as archive:
        for name in archive.namelist():
            f=(ROOT/name).resolve()
            assert f.is_relative_to(ROOT)
            if f.name in ('compare.js','versions.js','check_g.py','check_poles_handoff.py') and '/before/' not in name:
                f=DIR/'before'/f.name
            assert archive.read(name)==f.read_bytes(),name
    print('H archive matches including prior menu bytes')
    for name in ['compare.js','versions.js']:
        assert (HERE.parent/name).read_bytes()==urlopen(url+name).read(),name
    report=read(DIR/'summary.json')
    assert report['paths']==10971 and len(read(DIR/'replay-links.json'))==15
    for label,r in report['stats'].items():
        print(label,r['count'],r['samples'],r['contacts'],r['worse'])
        print({field:tuple(round(z,3) for z in values) for field,values in r['change'].items() if field!='cost'})
    for stem in STEMS:
        result=read(DIR/(stem+'.json'))
        parent=BASE/'B'/(stem+'_pH.glb')
        f=BASE/'B'/(stem+'_pI.glb')
        assert result['hash']==sha(f.read_bytes())==sha(urlopen(url+'B/'+f.name).read())
        assert result['oldHash']==sha(parent.read_bytes())
        a,b=meta(parent),meta(f)
        assert b['asset']['extras']['motionParent']==result['oldHash']
        assert b['asset']['extras']['revision']==22
        old={e['name']:e['extras'] for e in a['animations']}
        cur={e['name']:e['extras'] for e in b['animations']}
        assert set(old)==set(cur)
        for k,e in cur.items():
            for tag in ['id','route','frames','start','end','entry','delta','target','attack','depart','resume','beats','phases']:
                assert old[k].get(tag)==e.get(tag),(stem,k,tag)
            assert e['revision']==22
        if stem in ('scythe','staff_2h'):
            clip=next(e for e in cur.values() if e['route']=='atk_whirlwind')
            assert len(clip['beats'])==9
            for dv,dw,vin,vout in result['phase']['after']:
                assert vin>1 and vout>1 and dv<.12 and dw<.001
        c=result['cases']
        print(stem,'samples with contact',sum(q['after']['crossings'] for q in c.values()),'peak wrist and elbow',
              *[round(max(q['after'][k] for q in c.values()),2) for k in ('step','elbow')],
              'minimum prop and sole',*[round(min(q['after'][k] for q in c.values()),2) for k in ('floorMm','soleMm')])
        if stem=='spear_2h':
            for k,r in c.items():
                if r['kind']!='public' or 'angle' not in r['after']:continue
                if not ('sweep' in r['route'] or r['route']=='atk_whirlwind'):
                    assert r['after']['velocityAt'][2]>0,r['route']
                print(r['route'],[round(r[v]['angle'],1) for v in ('before','after')],
                  [round(r[v]['drawMm']) for v in ('before','after')],round(r['after']['velocityAt'][2],3))
    print('I revision, clocks and routes verified.')
if __name__=='__main__':main()

