"""Check both cuff edges in world space and collect the existing camera images."""
import argparse
import base64
import json
from hashlib import sha256
from math import isfinite
from resume_amemori import ROOT as BASE, CLIPS, check_climb

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("control")
parser.add_argument("dense")
parser.add_argument("contacts")
args=parser.parse_args()
room=BASE/'rain82climb87'

def load(folder, key='result'):
    return json.loads((room/folder/(key+'.json')).read_bytes())

pins=load(args.dense,'served')
if pins!=load(args.contacts,'served'):
    raise ValueError('Different candidate receipts')
for key,value in pins.items():
    if sha256((room/key.replace('-astra_fit','')).read_bytes()).hexdigest()!=value:
        raise ValueError(key)
if pins['amemori_sumiha-astra_fit.glb']!=load(args.control,'served')['amemori_sumiha-astra_fit.glb']:
    raise ValueError('Changed model')
new=load(args.dense)
old=load(args.control)
check_climb(new['results'])
for clip in CLIPS:
    rows=[r for r in new['results'] if r['name']==clip]
    for side in ('Left','Right'):
        values=[v for r in rows for v in r['values'] if v['side']==side]
        ends=[v['columns'][-1] for v in values]
        print(clip,side,len(rows),'min drop mm',round(min(c['drop'] for c in ends)*1000,2),
              'min forearm axis distance mm',round(min(v['armDistance'] for v in values)*1000,2))
    for label,data in [('86',old),('87',new)]:
        for angle,image in zip(['front','back','side'],data['pictures'][clip+'0'],strict=True):
            dest=room/args.dense/f'{clip}_{label}_{angle}.jpg'
            dest.write_bytes(base64.b64decode(image.split(',')[1],validate=True))
