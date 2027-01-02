"""Validate the exported graph, the installed player, and per-strike evidence."""
from base_ad import *
import csv
from urllib.request import urlopen
def rows(n):
    with (AD/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def receipt(n):return json.loads((AD/(n+'.json')).read_bytes())
def verify():
    stats=receipt('summary')
    for bank in ['AD','edges']:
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
    before,after=[{(r['stem'],r['slot'],r['tool']):r for r in strokes if r['stage']==b} for b in ('AC','AD')]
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
    records=[r for r in rows('contact') if r['bank']=='AD']
    pivots=[r for r in records if r['motion']=='pivot']
    assert len(pivots)==len(rows('grips'))==955
    for r in records:
        assert int(r['under90'])==int(r['underTwo'])==0 and int(r['minDigits'])>=2,r
    momentum=[r for r in rows('momentum') if r['bank']=='AD']
    assert len(momentum)==9
    for r in momentum:
        if r['slot']=='atk_flurry_loop':
            assert np.cos(np.deg2rad(6))<float(r['minHorizontalX'])<np.cos(np.deg2rad(2)) and abs(float(r['rotationDeg'])-360)<.01
        elif r['slot']=='atk_charged_spin':
            # The pivot is now measured from the planted forefoot.
            assert float(r['maxPelvisOffsetMM'])<.05
            t=receipt(r['stem'])['AD'][r['slot']]
            assert t['slide']<12 and t['floorMM']>=0
        else:
            assert float(r['toolFacing'])>.98 and abs(float(r['rimOffsetXmm']))<75
            if r['slot'].endswith('loop'):assert float(r['minFacing'])>.98
            if r['slot'].endswith('finish'):assert float(r['shieldMPS'])>5 and float(r['pelvisForwardMPS'])>4
    assert len(rows('charge'))==12
    for r in rows('charge'):
        if r['bank']=='AD':
            assert float(r['nearFloorMM'])<12 and float(r['workingCos'])>.97
            if r['stem']=='axe_1h':assert abs(float(r['gripZmm']))<45
    axis=[r for r in rows('axis') if r['bank']=='AD' and r['action']=='atk_flurry_start' and int(r['tick'])<64 and float(r['soleMM'])<12]
    assert abs(float(axis[-1]['axisDeg']))<20 and float(axis[-1]['centerSpeedY'])>3
    leap=next(r for r in rows('jump') if r['bank']=='AD')
    v=lambda key:float(leap[key])
    assert v('lowKey')<v('liftKey')<v('horizontalKey')<=68
    assert v('rise')>.7 and v('compression')>.2 and v('freeKnee')>.18 and v('forwardBeforeLift')<.15
    assert abs(v('landing')-v('hit'))<=2 and .04<v('kneeY')<.14 and v('standHip')-v('lowHip')>.32
    assert 0<v('bladeY')<.2
    assert len(rows('queued-roll'))==824
    assert min(float(r['angularDPS']) for r in rows('queued-roll'))>300
    turns=[r for r in rows('winding') if r['bank']=='AD']
    assert len(turns)==37
    for r in turns:
        if 'spin' in r['slot']:assert 360<float(r['travel'])<460,r
        else:
            assert float(r['slowestDPS'])>(300 if r['part']!='chest' else 140),r
            if not r['slot'].endswith('finish'):assert abs(float(r['travel'])-360)<.01,r
    facts={(r['bank'],r['stem'],r['slot']):r for r in rows('findings')}
    assert len(facts)==16 and len(rows('mechanics'))==7888
    for stem in STEMS:
        slot='atk_spin' if stem=='dual' else 'atk_charged_spin'
        r=facts['AD',stem,slot]
        assert float(r['hipAdvance'])>360 and float(r['supportPeakMM'])<3
        assert float(r['peakLowerMM'])<3 and float(r['waistRange'])>40
        assert receipt(stem)['AD'][slot]['slide']<=receipt(stem)['AC'][slot]['slide']
    for part in ('start','loop','finish'):
        old,r=[facts[b,'dual','atk_flurry_'+part] for b in ('AC','AD')]
        if part=='start':
            assert float(r['backwardMM'])<.01 and float(r['minRise'])>2
            assert float(r['peakReverseL'])>float(old['peakReverseL'])
            assert float(r['armImpulse'])<float(old['armImpulse'])
        elif part=='loop':
            assert float(r['elbowRange'])>18 and float(r['kneeRange'])>26
            assert 0<float(r['minAxisError'])<2 and 3<float(r['maxAxisError'])<6
        else:
            assert float(r['absorption'])>.15 and abs(float(r['brake']))<.2
    pairs=rows('bridge-support')
    assert all(sum(float(r['ADmm']) for r in pairs if r['stem']==s)<sum(float(r['ACmm']) for r in pairs if r['stem']==s) for s in STEMS)
    assert max(float(r['deltaMM']) for r in pairs)<2
    L=np.array([float(r['estimatedL']) for r in rows('inertia') if r['bank']=='AD'])
    assert len(L)==64 and L.min()>0 and L.std()/L.mean()<.05
    assert len(rows('bridge-support'))==2668 and len(rows('pivot'))==955
    assert stats['slideIncreasesOver10']==0
    assert all(int(r['minDigits'])>=4 for r in pivots)
    assert all(float(r['inset'])>-1.5 for r in rows('pivot'))
    assert all(float(r['arc'])>.9999 and float(r['peak'])>.9999 for r in attacks)
    playback=receipt('playback')
    assert playback['memory']==[['atk_rise','idle_forward','attack',1],['attack','idle','atk_rise',1],['attack','idle','atk_front',0],['atk_rise','idle_forward','atk_sneak_rise',0]]
    assert len(receipt('cycles'))==15
    reloads=receipt('reload')
    assert len(reloads)==4
    assert {tuple(r['result'][2:]) for r in reloads}=={('1×','oblique'),('0.5×','side')}
    assert all(r['result'][0]==[[38,'SQAC'],[39,'SQAD']] and r['result'][1]>=4 for r in reloads)
    assert playback['duel'][-1][0]==['/B/dual_sqAD.glb','/B/sword_shield_guard_sqAD.glb']
    assert sha(AC/'SingleAC-verified.zip')=='24b7dc6d4b9235e29653988946ccfee7599dd3e3f6e727770d7f063e246246d8'
    for file in ['compare.js','versions.js']:
        assert sha(AD_DIR.parent/file)==sha(next(AD.glob('menu-*/'+file)))
    assert [37,38] in playback["banks"] and [33,35] in playback['banks'] and [38,39] in playback['banks']
    for s in STEMS:
        f=pathq(s,'AD');doc=load(f);meta=doc['asset']['extras']
        assert receipt(s)['sha']==sha(f)
        assert urlopen('http://127.0.0.1:19831/B/'+f.name).read()==f.read_bytes()
        assert meta['parent']==sha(pathq(s,'AC'))
        assert playback[s][3]==sum(1+(e['frames']-1)*e['density'] for e in meta['edges'].values())
        assert playback[s][4]==len(meta['edges'])
        if s=='dual':
            air=[v['extras']['label'] for v in doc['animations'] if v['name'].startswith('atk_flurry')]
            assert len(air)==4 and all('舞空迴旋斬' in label for label in air)
            assert meta['edges']['sq_attack__atk_flurry']['resume']==28
            assert 'takeoff' in meta['edges']['sq_attack__atk_flurry_loop']
            assert 'touchdown' in meta['edges']['sq_atk_flurry_loop__attack']
    print('Verified',len(attacks),'working tracks, 39 dagger beats,',len(rows('grips')),'hand changes, 6 shield phases and',len(paths),'ordered paths.')
if __name__=='__main__':verify()
