"""Supervise the 61c review and publish paired evidence for the existing local room."""
import ctypes, hashlib, html, json, os, subprocess, sys, time, traceback
from collections import Counter
from pathlib import Path

base=Path(__file__).resolve().parents[2]/'Art/_incoming/astraArt18/fitting'
variant=sys.argv[1] if __name__=='__main__' and len(sys.argv)>1 else 'hang61c'
if variant not in ('hang61c','hang61d'):raise ValueError(variant)
root=base/variant
roles=['amemori_sumiha','roen','yeh_chengxi']
if variant=='hang61d':roles=['roen']
expected={(r,s,c) for r in roles for s in ['original','alternate'] for c in ['chr_idle','chr_walk','chr_run']}

def ledger(directory):
    path=directory/'review/rows.jsonl'
    rows={}
    if not path.exists():return rows
    for raw in path.read_bytes().splitlines(keepends=True):
        if not raw.endswith(b'\n'):continue
        row=json.loads(raw)
        key=(row['role'],row['style'],row['clip'])
        if key[0] not in roles:continue
        if key not in expected or key in rows or len(row['fit'])!=8:raise ValueError(key)
        for mode in ('off','on'):
            samples=[f for f in row['fit'] if f['mode']==mode]
            if len(set(f['i'] for f in samples))!=4 or not samples[0]['info']:raise ValueError(key)
        rows[key]=row
    return rows

def check(directory):
    receipt=json.loads((directory/'review/served.json').read_bytes())
    if len(receipt)!=(13 if directory.name=='hang61a' else 10+len(roles)):raise ValueError('Missing served input')
    for name,digest in receipt.items():
        file=name.replace('-astra_fit','')
        if hashlib.sha256((directory/file).read_bytes()).hexdigest()!=digest:raise ValueError(name)
        if file!='studio.js' and (directory/file).read_bytes()!=(base/'hang61a'/file).read_bytes():raise ValueError(file)

def publish(status,before,after):
    esc=html.escape
    parts=['<!doctype html><meta charset=utf-8>','<meta http-equiv=refresh content=15>' if status=='Running' else '',
     '<title>Hanging accessories 61c</title><style>body{font:16px system-ui;background:#f7f6ef;color:#18293a;max-width:1150px;margin:auto;padding:30px}summary{cursor:pointer;padding:10px}td,th{border-bottom:1px solid #ccc;padding:5px;text-align:left}b{color:#126660}em{color:#b83425}</style>',
     '<h1>Hanging accessories · 61c</h1>',f'<b>{esc(status)} · {time.strftime("%Y-%m-%d %H:%M:%S")}</b>',
     f'<p>Control {len(before)}/{len(expected)} · Candidate {len(after)}/{len(expected)}</p>',
     '<p>Four poses per pack state. Numbers count sampled poses with triangle cuts. Includes intentional mounts and internal joints. No penetration depth or visual acceptance.</p>']
    for key in sorted(expected):
        title=esc(' · '.join(key))
        if key not in after or key not in before:
            parts.append('<p>'+title+' · pending comparison</p>');continue
        a,b=before[key],after[key]
        if [(f['mode'],f['i']) for f in a['fit']]!=[(f['mode'],f['i']) for f in b['fit']]:raise ValueError(key)
        def counts(row):
            return Counter((f['mode'],pair) for f in row['fit'] for pair in f['hits'])
        x,y=counts(a),counts(b)
        changed=sum(x[k]!=y[k] for k in x.keys()|y.keys())
        parts.append(f'<details><summary>{title} · {changed} changed pairs</summary>')
        for i in range(3):parts.append(f'<img width=280 src="review/{b["key"]}-{i}.jpg">')
        parts.append('<table><tr><th>Pack<th>Meshes<th>Control<th>61c</tr>')
        for k in sorted(x.keys()|y.keys(),key=lambda k:(x[k]-y[k],k)):
            mark='em' if y[k]>x[k] else 'b' if y[k]<x[k] else 'span'
            parts.append(f'<tr><td>{k[0]}<td>{esc(k[1])}<td>{x[k]}<td><{mark}>{y[k]}</{mark}></tr>')
        parts.append('</table></details>')
    path=root/'status.html'
    tmp=path.with_suffix('.tmp')
    tmp.write_text('\n'.join(parts).replace('61c',variant[-3:]),encoding='utf8')
    tmp.replace(path)

def alert(message):
    (root/'failure.log').write_text(message,encoding='utf8')
    ctypes.windll.user32.MessageBoxW(None,message[-700:],f'Hanging accessories {variant} stopped',0x10010)

def supervise():
    if (root/'review').exists():raise FileExistsError('Use a fresh review directory')
    with (root/'worker.log').open('x') as log:
        proc=subprocess.Popen(['node',str(root/'audit.cjs'),'detail',*roles],env=dict(os.environ,OUT='review'),stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        (root/'worker.pid').write_text(str(proc.pid))
        last=None
        while True:
            before,after=ledger(base/'hang61a'),ledger(root)
            progress=len(before),len(after)
            if progress!=last:
                last=progress;stamp=time.monotonic()
            if time.monotonic()-stamp>360:raise TimeoutError('No new rows for six minutes. Check worker.pid and worker.log before restarting.')
            code=proc.poll()
            if code is not None and (code or set(after)!=expected):raise RuntimeError(f'Worker exited {code}. See {root}/worker.log')
            if code==0 and set(before)==expected:
                check(base/'hang61a');check(root)
                if variant=='hang61d':
                    for key in expected:
                        for f,g in zip(before[key]['fit'],after[key]['fit']):
                            cups=lambda s:{k:v for k,v in s['hits'].items() if k.startswith('outer/Monitor') and 'Fitting surface' in k}
                            if cups(f)!=cups(g):raise ValueError('Unexpected earcup/body change')
                publish('Sampling complete',before,after);return
            publish('Running',before,after)
            time.sleep(8)

if __name__=='__main__':
    try:supervise()
    except Exception:
        message=traceback.format_exc()
        try:publish('Stopped · see failure.log',ledger(base/'hang61a'),ledger(root))
        finally:alert(message)
        raise

