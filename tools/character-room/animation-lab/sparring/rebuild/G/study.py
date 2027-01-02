"""Only write the sibling prototype O and G. The previous archives stay immutable."""
from assembly import *
import re
def labels(w,e):
    if w.family in ('staff','scythe'):
        e['label']=e['label'].replace('旋風斬旋轉','狂野亂舞循環').replace('旋風斬','狂野亂舞')
    if w.family=='banner':e['label']=e['label'].replace('軍旗・衝刺橫掃','軍旗・衝刺送旗')
def emit_action(doc,w,k,e,x,op,stage):
    labels(w,e)
    put(doc,w,k,e,x,op,stage)
    if e['transition']:return
    a=doc.doc['animations'][-1]['extras'];v=e['motion']['video']
    if e['event'] and w.family=='staff' and e['method']=='seal':
        p=points(x);a['event']['palmAxis']=unit(p[:,37]-p[:,36]).tolist()
    if v:
        mid=v['clock'][e['event'].get('tick',len(op)//2)]
        a['videoCue']=[v['clip'],max(0.,mid-.54),mid,mid+.72]
    elif 'whirlwind' in e['route']:
        a['videoCue']={'spear':['nio40',.24,1.42,3.31],'banner':['nio40',.24,1.42,3.31],
            'staff':['takeSweep',0,.64,1.5],'scythe':['e36',.94,1.83,2.7]}[w.family]
    elif not e['event']:a['videoCue']=None
def build(stem,stage):
    assert stage in ('O','G') and stem in FAMILIES
    quality=stage=='G'
    w,parts=setup(stem);links,contract=template(w)
    w.palm=palm;w.landing=landing;w.finish=finish;w.unwind=unwind;w.reroute=reroute
    parent=sha(path(stem,'O')) if quality else None
    if quality:
        verified=json.loads((G/'draftG.json').read_bytes())[stem]
        assert verified['revision']==19 and verified['digest']==parent
    doc=w.doc('B',parent)
    tags=doc.doc['asset']['extras']
    tags.update(**contract,stage=stage,revision=REV[stage],clockContract=sha(path(stem,'D')),
        performance='Independent sources and authored prop, local review',attribution=CREDIT if w.family in ('spear','banner') else 'Mesh2Motion CC0')
    shots,raw=public(w,quality)
    print(stem,stage,'public',len(shots),flush=True)
    for k,x in shots.items():emit_action(doc,w,w.slot(k),w.templates[k],x,raw[k][5],stage)
    if not quality:
        tags.update(transitions={p:{q:[] for q in PORTS} for p in PORTS},combinations={})
    else:
        roles={w.slot(k):k for k in shots}
        for ix,(k,e) in enumerate(links.items()):
            x,op=connect(w,e,shots,raw,roles)
            wrists(x)
            x=transfer(w,parts,k,x,op)
            emit_action(doc,w,k,e,x,op,stage)
            if ix%40==0:print(stem,ix,k,flush=True)
    if path(stem,stage).exists():
        old=path(stem,stage);trial=G/('trial-'+sha(old)[:14]+'-'+old.name)
        if not trial.exists():trial.write_bytes(old.read_bytes())
    w.save(doc,stage)
if __name__=='__main__':
    job,stem=sys.argv[1:]
    if job=='audit':
        from audit_g import verify
        verify(stem)
    else:build(stem,{'draft':'O','refine':'G'}[job])


