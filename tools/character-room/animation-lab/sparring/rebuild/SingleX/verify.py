"""Check the X ledger before freezing this review candidate."""
import csv,json
from base_x import *
def read(name):
    with (X/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def verify():
    stats=json.loads((X/'summary.json').read_bytes())
    for bank in ['X','edges']:
        r=stats[bank]
        assert r['cross']==r['lost']==0 and r['floorMM']>=0 and r['grip']<2
    strikes=[r for r in read('lanes.csv') if r['bank']=='X']
    cuts=[r for r in strikes if r['kind']=='cut']
    stabs=[r for r in strikes if r['kind']!='cut']
    assert len(stabs)==47 and len(cuts)==6
    for r in cuts:assert float(r['across'])<.003 and float(r['drop'])>1.7,r
    for r in stabs:
        assert float(r['feed'])>.24 and float(r['handFeed'])>.24,r
        assert float(r['minimumCos'])>.97 and float(r['lateral'])<.01 and float(r['withdrawal'])>.12,r
    old=read('seams-W.csv');new=read('seams.csv')
    assert len(old)==len(new)==4660
    for field in ['angularStep','root','wrist','tool']:
        assert max(float(r[field]) for r in new)<max(float(r[field]) for r in old)
    play=json.loads((X/'playback.json').read_bytes())
    for s in STEMS:
        bank=load(pathq(s,'X'))['asset']['extras']
        assert bank['parent']==sha(pathq(s,'W'))
        assert play[s][3]==sum(1+(e['frames']-1)*e['density'] for e in bank['edges'].values())
    print('Verified strikes, cuts, contact witnesses, velocity peaks and playback frame counts.')
if __name__=='__main__':verify()
