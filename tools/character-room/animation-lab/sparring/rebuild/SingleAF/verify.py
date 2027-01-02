"""Validate the exported graph, the installed player, and per-strike evidence."""
from base_af import *
import csv
from urllib.request import urlopen
def rows(n):
    with (AF/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def receipt(n):return json.loads((AF/(n+'.json')).read_bytes())
def verify():
    stats=receipt('summary')
    for bank in ['AF','edges']:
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
    before,after=[{(r['stem'],r['slot'],r['tool']):r for r in strokes if r['stage']==b} for b in ('AD','AF')]
    for key,r in after.items():
        for field in ['launch','through','withdraw']:assert abs(float(r[field])-float(before[key][field]))<.0001,(key,field)
        assert float(r['backtrack'])==0
    for r in rows('lanes'):
        if r['kind']=='cut':assert float(r['across'])<.003 and float(r['drop'])>1.7
        else:assert float(r['feed'])>.24 and float(r['minimumCos'])>.97 and float(r['lateral'])<.01,r
    for r in rows('amplitude'):
        if 'spin' in r['slot'] or 'flurry' in r['slot']:
            assert min(float(r[field]) for field in ('contact','arc','span','peak'))>.9999,r
    for r in rows('wheel'):
        if r['edge']=='False':assert float(r['bend'])<80 and float(r['axial'])<70,r
    for r in rows('grips'):
        assert float(r['leadMM'])>1 and float(r['duringMM'])>10 and float(r['afterMM'])>1,r
        assert abs(float(r['degrees'])-180)<.1 and 119<float(r['ms'])<126,r
    assert len(rows('shields'))==6
    for r in rows('shields'):assert float(r['facing'])>.95 and float(r['travel'])>.6
    records=[r for r in rows('contact') if r['bank']=='AF']
    pivots=[r for r in records if r['motion']=='pivot']
    assert len(pivots)==len(rows('grips'))==955
    for r in records:
        assert int(r['under90'])==int(r['underTwo'])==0 and int(r['minDigits'])>=2,r
    momentum=[r for r in rows('momentum') if r['bank']=='AF']
    assert len(momentum)==9
    for r in momentum:
        if r['slot']=='atk_flurry_loop':
            assert np.cos(np.deg2rad(10))<float(r['minHorizontalX'])<np.cos(np.deg2rad(6)) and abs(float(r['rotationDeg'])-360)<.01
        elif r['slot']=='atk_charged_spin':
            # The pivot is now measured from the planted forefoot.
            assert float(r['maxPelvisOffsetMM'])<.05
            t=receipt(r['stem'])['AF'][r['slot']]
            assert t['slide']<12 and t['floorMM']>=0
        else:
            assert float(r['toolFacing'])>.98 and abs(float(r['rimOffsetXmm']))<75
            if r['slot'].endswith('loop'):assert float(r['minFacing'])>.98
            if r['slot'].endswith('finish'):assert float(r['shieldMPS'])>5 and float(r['pelvisForwardMPS'])>4
    assert len(rows('charge'))==12
    for r in rows('charge'):
        if r['bank']=='AF':
            assert float(r['nearFloorMM'])<12 and float(r['workingCos'])>.97
            if r['stem']=='axe_1h':assert abs(float(r['gripZmm']))<45
    axis=[r for r in rows('axis') if r['bank']=='AF' and r['action']=='atk_flurry_start' and int(r['tick'])<64 and float(r['soleMM'])<12]
    assert abs(float(axis[-1]['axisDeg']))<20 and float(axis[-1]['centerSpeedY'])>3
    leap=next(r for r in rows('jump') if r['bank']=='AF')
    v=lambda key:float(leap[key])
    assert v('lowKey')<v('liftKey')<v('horizontalKey')<=68
    assert v('rise')>.7 and v('compression')>.2 and v('freeKnee')>.18 and v('forwardBeforeLift')<.15
    assert abs(v('landing')-v('hit'))<=2 and .04<v('kneeY')<.14 and v('standHip')-v('lowHip')>.32
    assert 0<v('bladeY')<.2
    assert len(rows('queued-roll'))==824
    assert min(float(r['angularDPS']) for r in rows('queued-roll'))>300
    turns=[r for r in rows('winding') if r['bank']=='AF']
    assert len(turns)==37
    for r in turns:
        if 'spin' in r['slot']:
            if r['part'] in ('chest','pelvis'):continue
            assert 360<float(r['travel'])<380 and float(r['slowestDPS'])>300,r
        else:
            assert float(r['slowestDPS'])>(300 if r['part']!='chest' else 140),r
            if not r['slot'].endswith('finish'):assert abs(float(r['travel'])-360)<.01,r
    cuts=rows('level')
    assert len(cuts)==12 and len(rows('horizontal'))==12*137
    assert len(receipt('circles'))==5
    for r in cuts:
        if r['bank']!='AF':continue
        assert float(r['first'])==int(r['hit'])-20 and float(r['last'])==int(r['hit'])+48
        for field in ['tipTravel','axisTravel','hiltTravel','fixedTravel']:assert 360<float(r[field])<380,r
        for field in ['axisMinDPS','tipMinDPS','hiltMinDPS','fixedMinDPS']:assert float(r[field])>300,r
        old=next(v for v in cuts if v['bank']=='AD' and v['tool']==r['tool'])
        assert abs(float(r['tipHeightMM'])-float(old['tipHeightMM']))<.3,r
        assert abs(float(r['maxPitch'])-float(old['maxPitch']))<.03,r
        for field in ['arcM','peakMPS','hitMPS','minRadius']:assert float(r[field])>float(old[field]),r
    poses=[r for r in rows('pose-control') if r['bank']=='AF']
    assert len(poses)==6
    for r in poses:
        assert float(r['maxCoreMM'])<.001 and float(r['coreRotationError'])<1.e-6,r
        assert float(r['heightKeyMM'])<.001 and float(r['heightHalfMM'])<.3,r
        assert float(r['pitchDeg'])<.04 and float(r['gripHeightMM'])<.001,r
        assert float(r['elbowHeightMM'])<.15,r
    controls={r['bank']:r for r in rows('balance-control')}
    for field in ['minTilt','maxTilt','rmsTilt','pathDeg']:
        low,mid,high=[float(controls[b][field]) for b in ('AD','AF','AE')]
        assert low<mid<high,(field,low,mid,high)
    for field in ['kneeL','kneeR','elbowL','elbowR']:
        assert float(controls['AF'][field])>.95*float(controls['AE'][field])
    assert float(controls['AF']['maxCenterMM'])<.25
    facts={(r['bank'],r['stem'],r['slot']):r for r in rows('findings')}
    assert len(facts)==16 and len(rows('mechanics'))==7888
    for stem in STEMS:
        slot='atk_spin' if stem=='dual' else 'atk_charged_spin'
        r=facts['AF',stem,slot]
        assert float(r['hipAdvance'])>360 and float(r['supportPeakMM'])<3
        assert float(r['peakLowerMM'])<3 and float(r['waistRange'])>40
        assert receipt(stem)['AF'][slot]['slide']<=receipt(stem)['AD'][slot]['slide']+.001
    for part in ('start','loop','finish'):
        old,r=[facts[b,'dual','atk_flurry_'+part] for b in ('AD','AF')]
        if part=='start':
            assert float(r['backwardMM'])<.01 and float(r['minRise'])>2
            assert float(r['peakReverseL'])>float(old['peakReverseL'])
            assert float(r['armImpulse'])<float(old['armImpulse'])
        elif part=='loop':
            assert float(r['elbowRange'])>35 and float(r['kneeRange'])>50
            assert 2<float(r['minAxisError'])<5 and 6<float(r['maxAxisError'])<10
            assert abs(float(r['precession'])+360)<.01 and float(r['direction'])<0
        else:
            assert float(r['absorption'])>.15 and abs(float(r['brake']))<.2
    pairs=rows('bridge-support')
    # Preserve planted steps. Allow at most 0.01 mm additional travel per bridge.
    assert max(float(r['deltaMM']) for r in pairs)<.01
    L=np.array([float(r['estimatedL']) for r in rows('inertia') if r['bank']=='AF'])
    assert len(L)==64 and L.min()>0 and L.std()/L.mean()<.05
    assert len(rows('bridge-support'))==2668 and len(rows('pivot'))==955
    assert stats['slideIncreasesOver10']==0
    assert all(int(r['minDigits'])>=4 for r in pivots)
    assert all(float(r['inset'])>-1.5 for r in rows('pivot'))
    assert all(float(r['arc'])>.9999 and float(r['peak'])>.9999 for r in attacks)
    playback=receipt('playback')
    assert playback['memory']==[['atk_rise','idle_forward','attack',1],['attack','idle','atk_rise',1],['attack','idle','atk_front',0],['atk_rise','idle_forward','atk_sneak_rise',0]]
    assert len(receipt('cycles'))==15
    air=receipt('air')
    assert len(air)==6
    for row in air[-2:]:
        a,b=row['result'][1]
        assert a>0 and abs(a-b)<1.e-6
    reloads=receipt('reload')
    assert len(reloads)==8
    assert {tuple(r['result'][2:]) for r in reloads}=={('1×','oblique'),('0.5×','side')}
    assert all(r['result'][0]==[[39,'SQAD'] if 'view=linkAF' in r['url'] else [40,'SQAE'],[41,'SQAF']] and r['result'][1]>=4 for r in reloads)
    assert playback['duel'][-1][0]==['/B/dual_sqAF.glb','/B/sword_shield_guard_sqAF.glb']
    assert sha(AD/'SingleAD-verified.zip')=='218cc849b242372ac0be63a29e77b4ed604cf3d3b98c8da2773f6ce0935d90b9'
    assert sha(OUT/'SingleAE/SingleAE-verified.zip')=='cc5857b1b897cb1a1a22923ceac374369193c5239395ff45f4aa5c5fa2cba7bd'
    menu=AF/('menu-'+sha(AF_DIR.parent/'compare.js')[:12]+'-'+sha(AF_DIR.parent/'versions.js')[:12])
    for file in ['compare.js','versions.js']:
        assert sha(AF_DIR.parent/file)==sha(menu/file)
        assert urlopen('http://127.0.0.1:19831/'+file).read()==(menu/file).read_bytes()
    assert [38,39] in playback["banks"] and [33,35] in playback['banks'] and [39,41] in playback['banks'] and [40,41] in playback['banks']
    for s in STEMS:
        f=pathq(s,'AF');doc=load(f);meta=doc['asset']['extras']
        assert receipt(s)['sha']==sha(f)
        assert urlopen('http://127.0.0.1:19831/B/'+f.name).read()==f.read_bytes()
        assert meta['parent']==sha(pathq(s,'AD'))
        control=load(pathq(s,'AD'))
        base=control['asset']['extras']
        assert base['combinations']==meta['combinations'] and base['props']==meta['props']
        assert base['edges'].keys()==meta['edges'].keys()
        for key,link in meta['edges'].items():
            previous=base['edges'][key]
            for col in ('first','last','depart','resume','frames','density','mode','swaps'):
                assert previous[col]==link[col],(s,key,col)
        assert [v['name'] for v in control['animations']]==[v['name'] for v in doc['animations']]
        for old,new in zip(control['animations'],doc['animations']):
            if not any(token in old['name'] for token in ('spin','flurry')):assert old==new
            if 'spin' in old['name']:
                e=new['extras']
                assert e['level']==[e['event']['tick']-20,e['event']['tick']+48]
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
