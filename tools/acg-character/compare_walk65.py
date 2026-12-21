"""Compare walk cuts and swing from the same eight dress/phase samples."""
import csv,json,re,sys
from collections import Counter
from hashlib import sha256
from motion64 import BASE,dest as control
from watch_hang61 import ledger,check,roles

def rows(folder,role):
    file=folder/role/'rows.jsonl'
    if not file.exists():return
    for line in file.read_bytes().splitlines(keepends=True):
        if not line.endswith(b'\n'):continue
        row=json.loads(line)
        assert row['role']==role and row['clip']=='chr_walk'
        yield row

def compare(tag):
    if tag not in ('65a','65b','65d','65e','65f'):raise ValueError(tag)
    root=BASE/('hang61walk'+tag)
    check(control)
    src=ledger(control)
    pins=json.loads((control/'review/served.json').read_bytes())
    pins['studio.js']=sha256((root/'studio.js').read_bytes()).hexdigest()
    summary={}
    table=[]
    for role in roles:
        a,b=Counter(),Counter()
        receipt=json.loads((root/role/'served.json').read_bytes())
        assert len(receipt)==11 and role+'-astra_fit.glb' in receipt
        for filename,value in receipt.items():
            assert pins[filename]==value==sha256((root/filename.replace('-astra_fit','')).read_bytes()).hexdigest()
        seen=set()
        amplitudes={}
        for row in rows(root,role):
            assert row['style'] not in seen
            seen.add(row['style'])
            ref=src[role,row['style'],'chr_walk']
            assert row['peaks'].keys()==ref['peaks'].keys()
            diff=max(abs(v-ref['peaks'][k]) for k,v in row['peaks'].items())
            print(role,row['style'],'max angle change',round(diff,8))
            if diff>1e-6:raise ValueError('Swing drift '+role)
            amplitudes[row['style']]=row['peaks']
            assert len(row['fit'])==len(ref['fit'])==8
            for old,new in zip(ref['fit'],row['fit']):
                assert (old['mode'],old['i'])==(new['mode'],new['i'])
                for pair in sorted(old['hits'].keys()|new['hits'].keys()):
                    x,y=old['hits'].get(pair,0),new['hits'].get(pair,0)
                    table.append([role,row['style'],old['mode'],old['i'],pair,x,y,y-x])
                    key=re.sub(r'\.\d+|_\d+','','|'.join(t.split('/')[-1] for t in pair.split('|')))
                    a[key]+=x;b[key]+=y
        summary[role]={'peaks_radians':amplitudes,'pairs':{k:[a[k],b[k]] for k in sorted(a.keys()|b.keys())}}
        for title,delta in [('less',a-b),('more',b-a)]:
            print(title,' '.join(f'{k}:{a[k]}>{b[k]}' for k,v in delta.most_common(17)))
    if any(set(r['peaks_radians'])!={'original','alternate'} for r in summary.values()):
        raise ValueError('Incomplete walk playback')
    (root/'walk.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    with (root/'walk.csv').open('w',encoding='utf8',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(['role','style','pack','phase','pair','64a',tag,'change'])
        writer.writerows(table)

if __name__=='__main__':compare(sys.argv[1])
