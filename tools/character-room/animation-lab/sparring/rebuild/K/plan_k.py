"""List the exact focused player targets in the order of the J issue ledger."""
from pathlib import Path
import csv,json,struct
D=Path(__file__).resolve().parents[6]/'.local/rebuild40/poles/K'
def read(f):return json.loads(f.read_bytes())
def rows(f):
    with f.open(encoding='utf-8-sig') as fp:return list(csv.DictReader(fp))
def make():
    J=D.parent/'J';entries={}
    for f in (D.parents[1]/'B').glob('*_pJ.glb'):
        with f.open('rb') as fp:
            fp.seek(12);n,_=struct.unpack('<II',fp.read(8));d=json.loads(fp.read(n))
        entries[f.stem[:-3]]={v['name']:v['extras'] for v in d['animations']}
    cases=[r for r in rows(J/'review.csv') if 'arm third difference' in r['notes']]+rows(J/'remaining-vs-H.csv')
    plan=[]
    from common_k import config,spikes,read as pose,np
    cache={}
    for i,row in enumerate(cases):
        stem=row['stem'];k=row['name'];clips=entries[stem];e=clips[k];foot=i>=32
        route=clips[e['attack']]['route'] if e.get('combo') else e['route']
        queue=clips[e['target']]['route'] if e.get('combo') else ''
        tick=(63 if k.endswith('__rise') else 61 if stem=='scythe' else 50) if foot else read(J/(stem+'.json'))['cases'][k]['after']['armAt']
        offset=e.get('depart',0) if queue else 0
        if not foot:
            if stem not in cache:cache[stem]=config(stem)
            g=spikes(pose(cache[stem],k)[0])
            tick=int(g.max(1).argmax())+1
        focus='feet' if foot else 'hands'
        preset='back' if stem=='axe_hammer_2h' else 'oblique'
        url='http://127.0.0.1:19831/compare?view=linkK&repeat=0&rate=0.5&weapon='+stem+'&role='+route
        if queue:url+='&queue='+queue
        url+='&preset='+preset+'&focus='+focus+'&zoom=1.32'
        plan.append(dict(i=i+1,stem=stem,name=k,route=route,queue=queue,frames=e['frames'],tick=tick,offset=offset,focus=focus,preset=preset,url=url))
    assert len(plan)==36
    (D/'plan.json').write_text(json.dumps(plan,indent=1))
if __name__=='__main__':make()
