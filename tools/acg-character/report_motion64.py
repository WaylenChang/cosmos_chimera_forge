"""Summarize pair counts, including newly introduced contacts, without treating joints as failures."""
from collections import Counter
from html import escape
import sys,time,traceback
from watch_motion64 import review,control,dest

def report(done):
    a,b=review.ledger(control),review.ledger(dest)
    rows=['<!doctype html><meta charset=utf-8><title>64a · Contact changes</title>',
          '' if done else '<meta http-equiv=refresh content=15>',
          '<style>body{font:16px system-ui;margin:3em;color:#203043}td,th{padding:.35em;border-bottom:1px solid #ddd;text-align:left}summary{padding:.6em;cursor:pointer}em{color:#a33120}b{color:#116359}</style>',
          '<h1>63c → 64a</h1>', f'<p>{len(a)} control · {len(b)} candidate · {len(a.keys() & b.keys())} paired of 18 · {time.ctime()}</p>',
          '<a href="status.html">Worker status and views</a><p>Triangle pairs summed over four poses per pack state. Includes assembly joints. Counts do not measure depth. Red indicates more cuts. Only changes are listed.</p>']
    for key in sorted(a.keys()&b.keys()):
        x,y=a[key],b[key]
        assert [(f['mode'],f['i']) for f in x['fit']]==[(f['mode'],f['i']) for f in y['fit']]
        def count(row):
            c=Counter()
            for f in row['fit']:
                for pair,n in f['hits'].items():c[f['mode'],pair]+=n
            return c
        old,new=count(x),count(y)
        changes=sorted((k for k in old.keys()|new.keys() if old[k]!=new[k]),key=lambda k:old[k]-new[k])
        rows.append('<details><summary>'+escape(' · '.join(key))+f' · {len(changes)} changes</summary>')
        rows.append('<p>Peak simulated degrees including hidden groups · '+escape(', '.join(f'{k} {v*57.29578:.2f}' for k,v in y['peaks'].items()))+'</p>')
        rows.append('<table><tr><th>Pack<th>Pair<th>63c<th>64a<th>Change</tr>')
        for k in changes:
            tag='em' if new[k]>old[k] else 'b'
            rows.append(f'<tr><td>{k[0]}<td>{escape(k[1])}<td>{old[k]}<td>{new[k]}<td><{tag}>{new[k]-old[k]:+}</{tag}></tr>')
        rows.append('</table></details>')
    tmp=dest/'changes.tmp'
    tmp.write_text('\n'.join(rows),encoding='utf8')
    tmp.replace(dest/'changes.html')

if __name__=='__main__':
    import ctypes
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.OpenProcess.restype=ctypes.c_void_p
    try:
        proc=kernel.OpenProcess(0x100000,False,int(sys.argv[1]))
        if not proc:raise ctypes.WinError(ctypes.get_last_error())
        while True:
            report(False)
            result=kernel.WaitForSingleObject(ctypes.c_void_p(proc),15000)
            if result==258:continue
            if result!=0:raise ctypes.WinError(ctypes.get_last_error())
            if (dest/'failure.log').exists():break
            if 'Sampling complete' not in (dest/'status.html').read_text(encoding='utf8'):
                raise RuntimeError('64a supervisor stopped unexpectedly. Check worker.pid before recovery.')
            report(True)
            break
    except BaseException:
        review.alert(traceback.format_exc())
        raise
