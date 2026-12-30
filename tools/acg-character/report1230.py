"""Rank continuous review evidence, without promoting any room."""
from collections import Counter
from statistics import median
from pathlib import Path
import json

from watch407 import write


def render(folder, rows):
    out = ['# Duo continuous review', '',
           'The run completed. The following are screening results for manual triage. '
           'No contact count is a verdict on appearance or acceptance. '
           'Live fit calls do not establish fixed-step physics.', '']
    put = out.append
    for role, name in [('roen', 'Roen'), ('yeh_chengxi', 'Yeh')]:
        put('## ' + name)
        put('')
        keys = [key for key in rows['live'] if key.startswith(role+'-')]
        live = [rows['live'][key] for key in keys]
        old = [rows['control'][key] for key in keys]
        put(f"Median FPS over {len(keys)} clips changed from {median(v['fps'] for v in old):.2f} "
            f"to {median(v['fps'] for v in live):.2f}. "
            f"{sum(v['pass'] for v in live)} current windows passed the draw and clock screen.")
        put('')
        put('| Motion | Before FPS | After FPS | P95 ms | Longest ms | Clock loss s | Fit resets | Long steps ≥100 ms |')
        put('|---|---:|---:|---:|---:|---:|---:|---:|')
        for key in sorted(keys, key=lambda k:rows['live'][k]['fps']):
            a,b = rows['control'][key],rows['live'][key]
            put(f"| {key.split('-')[-1]} | {a['fps']:.2f} | {b['fps']:.2f} | {b['p95']:.1f} | "
                f"{b['worst']:.1f} | {b['growth']:+.3f} | {b['replaced']} | {b['seatReset']} |")
        put('')
        for style in ['original','alternate']:
            put('### '+style.capitalize())
            put('')
            put('Ticks with a confirmed triangle intersection include embedded or intentionally touching surfaces. '
                'The bracket column sums unresolved tick counts across groups. Joint folds are separate.')
            put('')
            put('| Motion | Ticks | Body | Joint | Hands | Harness | Exposed skin | Brackets | Rail step mm |')
            put('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
            subset = {key:v for key,v in rows['contact'].items() if key.startswith(role+'-'+style+'-')}
            totals = {}
            for key,v in subset.items():
                url = '../'+folder.name+'-contact/'+key+'.json'
                groups = ['body','worn','web','surface']
                counts = [v[g]['ticks'] for g in groups]
                unresolved = sum(v[g]['brackets'] for g in groups)
                for g in groups:
                    totals.setdefault(g,Counter()).update({k:r['ticks'] for k,r in v[g]['pairs'].items()})
                put(f"| [{key.split('-')[-1]}]({url}) | {v['frames']} | {counts[0]} | {v['body']['local']} | "
                    f"{counts[1]} | {counts[2]} | {counts[3]} | {unresolved} | {v['rail_mm']:.2f} |")
            put('')
            for group,counter in totals.items():
                if counter:
                    put('Frequent '+group+' pairs include '+', '.join(
                        f"`{k}` ({n})" for k,n in counter.most_common(6))+'.')
                    put('')
    write(folder,'review.md','\n'.join(out))


if __name__=='__main__':
    import sys
    folder=Path(sys.argv[1])
    render(folder,json.loads((folder/'summary.json').read_bytes()))
