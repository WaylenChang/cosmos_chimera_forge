"""Compare input history and output against independent captures."""
from cloth173 import room
from review167 import load
import numpy as np


def compare(d,key,reference='surface'):
    trace=load(d/key,'result.json')[0]['rows']
    shots=load(d/reference,'result.json')['results']
    for record in shots:
        if not record['motion'].startswith('chr_run_'):
            continue
        k=int(record['motion'].split('_')[-1])
        a=next(m for m in record['material'] if m['side']=='Right')
        b=trace[k]['material']
        print(k,trace[k]['walls'][0]['areaPct'],{field:float(np.max(abs(np.array(a[field])-b[field]))) for field in ('joints','along','axis','pre','post','refs')})

if __name__=='__main__':
    compare(room,'trace174')
