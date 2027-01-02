"""Validate the exported graph, the installed player, and per-strike evidence."""
from base_z import *
import csv
from urllib.request import urlopen
def rows(n):
    with (Z/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def receipt(n):return json.loads((Z/(n+'.json')).read_bytes())
def verify():
    stats=receipt('summary')
    for bank in ['Z','edges']:
        r=stats[bank]
        assert r['cross']==r['lost']==0 and r['floorMM']>=0 and r['grip']<2,r
    paths=rows('paths')
    assert len(paths)==7959 and sum(bool(r['early']) for r in paths)==2186
    assert len(rows('edges'))==2668 and len(rows('seams'))==5336
    assert len(rows('clips'))==199 and len(rows('balance'))==2867
    attacks=[r for r in rows('amplitude') if r['active']=='True']
    for row in attacks:
        assert float(row['contact'])>.9999,row
        if 'spin' in row['slot'] or 'flurry' in row['slot']:
            assert float(row['arc'])>.9999 and float(row['peak'])>.9999,row
    strokes=rows('strokes')
    assert len(strokes)==78
    before,after=[{(r['stem'],r['slot'],r['tool']):r for r in strokes if r['stage']==b} for b in 'YZ']
    for key,r in after.items():
        for field in ['launch','through','withdraw']:assert abs(float(r[field])-float(before[key][field]))<.0001,(key,field)
        assert float(r['backtrack'])==0
    for r in rows('lanes'):
        if r['kind']=='cut':assert float(r['across'])<.003 and float(r['drop'])>1.7
        else:assert float(r['feed'])>.24 and float(r['minimumCos'])>.97 and float(r['lateral'])<.01,r
    for r in rows('wheel'):
        if r['edge']=='False':assert float(r['bend'])<80 and float(r['axial'])<70,r
    for r in rows('grips'):
        assert float(r['leadMM'])>1 and float(r['duringMM'])>10 and float(r['afterMM'])>1,r
        assert abs(float(r['degrees'])-180)<.1 and 119<float(r['ms'])<126,r
    assert len(rows('shields'))==6
    for r in rows('shields'):assert float(r['facing'])>.95 and float(r['travel'])>.6
    playback=receipt('playback')
    assert playback['memory']==[['atk_rise','idle_forward','attack',1],['attack','idle','atk_rise',1],['attack','idle','atk_front',0],['atk_rise','idle_forward','atk_sneak_rise',0]]
    assert len(receipt('cycles'))==10 and len(receipt('legacy'))==3
    assert [33,35] in playback['banks']
    for s in STEMS:
        f=pathq(s,'Z');doc=load(f);meta=doc['asset']['extras']
        assert receipt(s)['sha']==sha(f)
        assert urlopen('http://127.0.0.1:19831/B/'+f.name).read()==f.read_bytes()
        assert meta['parent']==sha(pathq(s,'Y'))
        assert playback[s][3]==sum(1+(e['frames']-1)*e['density'] for e in meta['edges'].values())
        assert playback[s][4]==len(meta['edges'])
        if s=='dual':
            assert meta['edges']['sq_attack__atk_flurry']['resume']==28
            assert 'takeoff' in meta['edges']['sq_attack__atk_flurry_loop']
            assert 'touchdown' in meta['edges']['sq_atk_flurry_loop__attack']
    print('Verified',len(attacks),'working tracks, 39 dagger beats,',len(rows('grips')),'hand changes, 6 shield phases and',len(paths),'ordered paths.')
if __name__=='__main__':verify()
