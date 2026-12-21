"""Compare like-for-like visible triangle scans, support and simulation peaks."""
import csv,json,re,sys
from collections import Counter
from html import escape
from hashlib import sha256
from walk66 import BASE,source


roles=('amemori_sumiha','roen','yeh_chengxi')

def rows(root,role):
    path=root/role
    pins=json.loads((source/role/'served.json').read_bytes())
    pins['studio.js']=sha256((root/'studio.js').read_bytes()).hexdigest()
    assert json.loads((path/'served.json').read_bytes())==pins
    if (root/(role+'.err')).stat().st_size:raise ValueError(role+' playback error')
    if not (path/'rows.jsonl').exists():return {}
    result={}
    for line in (path/'rows.jsonl').read_bytes().splitlines(keepends=True):
        if not line.endswith(b'\n'):continue
        r=json.loads(line)
        assert r['role']==role and r['clip']=='chr_walk' and r['style'] not in result
        result[r['style']]=r
    return result

def gap(r):
    values=[s['boxes']['Utility strap'][0]-s['boxes']['Hip pocket'][3] for s in r['pocket']]
    assert len(values)==68
    return [round(min(values),2),round(max(values),2)]

def compare(tag):
    assert tag in ('66a','66b','66c','67a','67b','67c','67d')
    later=tag.startswith('67')
    label='66c' if later else '65f'
    control=BASE/('hang61walk66c' if later else 'hang61walk66base')
    dest=BASE/('hang61walk'+tag)
    summary={};table=[]
    support=dest/'support'
    mounts={}
    if (support/'rows.jsonl').is_file():
        assert (support/'served.json').read_bytes()==(dest/'amemori_sumiha/served.json').read_bytes()
        for line in (support/'rows.jsonl').read_bytes().splitlines():
            row=json.loads(line)
            counts=[t['hits'].get('bottoms/Hip pocket|bottoms/Utility strap',0) for t in row['fit']]
            assert len(counts)==68 and min(counts)>0
            mounts[row['style']]=counts
    for role in roles:
        a,b=Counter(),Counter()
        old,new=rows(control,role),rows(dest,role)
        data=summary[role]={'samples':{},'pairs':{}}
        for style,y in new.items():
            x=old[style]
            ref=rows(source,role)[style]
            assert len(x['fit'])==len(y['fit'])==8
            assert x['peaks']==ref['peaks']==y['peaks']
            print(role,style,len(y['peaks']),'matched peaks')
            detail=data['samples'][style]={'peaks':y['peaks']}
            if role=='amemori_sumiha':
                detail['gap_mm']=[gap(x),gap(y)]
                detail['mount_hits']=[t['hits'].get('bottoms/Hip pocket|bottoms/Utility strap',0) for t in y['fit']]
                if style in mounts:detail['mount_replay']=mounts[style]
                print(detail['gap_mm'],detail['mount_hits'])
            for f,g in zip(x['fit'],y['fit']):
                assert (f['mode'],f['i'])==(g['mode'],g['i'])
                for k in sorted(f['hits'].keys()|g['hits'].keys()):
                    u,v=f['hits'].get(k,0),g['hits'].get(k,0)
                    table.append([role,style,f['mode'],f['i'],k,u,v,v-u])
                    key=re.sub(r'\.\d+|_\d+','','|'.join(t.split('/')[-1] for t in k.split('|')))
                    a[key]+=u;b[key]+=v
        data['pairs']={k:[a[k],b[k]] for k in sorted(a.keys()|b.keys())}
        for c in (a-b,b-a):
            print(' '.join(f'{k}:{a[k]}>{b[k]}' for k,_ in c.most_common(16)))
    if not all(len(d['samples'])==2 for d in summary.values()):return
    with (dest/'walk.csv').open('w',newline='',encoding='utf8') as out:
        w=csv.writer(out);w.writerow(['role','style','pack','frame','pair',label,tag,'delta']);w.writerows(table)
    (dest/'walk.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    html=['''<!doctype html><meta charset=utf-8><title>Walk fitting</title>
    <style>body{font:16px system-ui;color:#183149;background:#eef2f4;max-width:1080px;margin:auto;padding:24px}section{background:white;padding:20px;margin:18px 0}table{width:100%;border-collapse:collapse}th,td{text-align:right;border-bottom:1px solid #ddd;padding:6px}td:first-child,th:first-child{text-align:left}img{width:24%}summary{cursor:pointer;padding:1em 0}em{color:#ad351e}b{color:#136249}</style>''',
    f'<h1>Walking · {label} → {tag}</h1><p>Six matched walk rows. Paired suspension peaks were unchanged. Four phases per pack state and style. Counts include sewn interfaces and assembly joints. They do not measure penetration depth.</p><a href="walk.csv">Phase ledger</a> · <a href="walk.json">Peaks and totals</a>']
    for role,d in summary.items():
        html.append('<section><h2>'+role+'</h2>')
        for style,info in d['samples'].items():
            html.append('<h3>'+style+'</h3>')
            if 'gap_mm' in info:
                html.append(f'<p>Thigh-axis lateral box gap in mm over 68 frames, {label} → {tag} · {info["gap_mm"]}. Negative values indicate overlapping projections. Pocket/strap triangle contacts at eight phases · {info["mount_hits"]}.</p>')
                if style in mounts:
                    html.append('<p>Independent replay · 68 of 68 frames in contact, including pack remount and cycle end.</p>')
                    for i in range(4):
                        link=f'support/amemori_sumiha-{style}-137-{i}.jpg'
                        html.append(f'<a href="{link}"><img src="{link}"></a>')
            if later and role=='yeh_chengxi':
                link=f'{role}/{role}-{style}-137-6.jpg'
                html.append(f'<a href="{link}"><img src="{link}"></a>')
            for root in [control,dest]:
                html.append('<div>'+(label if root==control else tag)+'</div>')
                for i in ([0,3,5,2] if role=='amemori_sumiha' else [0,3,4,2]):
                    link=f'../{root.name}/{role}/{role}-{style}-137-{i}.jpg'
                    assert (dest/link).is_file()
                    html.append(f'<a href="{link}"><img src="{link}"></a>')
        for sign,title in [(-1,'Fewer cuts'),(1,'More cuts'),(0,'Unchanged')]:
            html.append(f'<details {"open" if sign else ""}><summary>{title}</summary><table><tr><th>Meshes<th>{label}<th>{tag}<th>Change</tr>')
            for k,(u,v) in sorted(d['pairs'].items(),key=lambda t:-abs(t[1][0]-t[1][1])):
                if (v>u)-(v<u)!=sign:continue
                mark='em' if v>u else 'b'
                html.append(f'<tr><td>{escape(k)}<td>{u}<td>{v}<td><{mark}>{v-u:+}</{mark}></tr>')
            html.append('</table></details>')
        html.append('</section>')
    (dest/'index.html').write_text('\n'.join(html),encoding='utf8')

if __name__=='__main__':compare(sys.argv[1])
