"""Process full silent YouTube clips without touching picker or range storage."""
import json,sys,subprocess,hashlib
import cv2
import numpy as np
import capture,fill_details as fill,wholebody_trial as whole
from youtube_job import CACHE,JOB,HERE,key,read,put
fill.cv2=cv2
fill.np=np
fill.whole=whole
fill.JOB=JOB/'pre-details'
fill.JOB.mkdir(exist_ok=True)
net=None

def process(code,tick):
    global net
    k=key(code)
    path=CACHE/(k+'.json')
    tick('body',clip=code)
    capture.capture(k)
    data=json.loads(path.read_bytes())
    if not data.get('pose3d'):
        tick('depth',clip=code)
        subprocess.run([sys.argv[-1],'-B',str(HERE/'lift_pose.py'),k],check=True,timeout=2400)
        data=json.loads(path.read_bytes())
    samples=len(data['frames'])
    layer=data['pose3d']['layers']['A']
    if not (samples and samples==len(layer) and data['sha256']==hashlib.sha256((CACHE/(k+'.mp4')).read_bytes()).hexdigest()):
        raise ValueError('pose/timebase mismatch')
    record=dict(key=k,frames=samples,body=data['valid'],depth=sum(bool(p) for p in layer),duration=data['duration'])
    def publish():
        ready=read('ready.json')
        ready['@'+code]=record
        put('ready.json',ready)
    publish()
    if net is None:net=whole.load()
    def progress(i):tick('details',clip=code,frame=i,frames=samples)
    counts=fill.process(k,net,cv2.createLineSegmentDetector(cv2.LSD_REFINE_NONE),progress)
    record.update(counts)
    publish()
    if not all(record[x] for x in ('depth','body','weapon','hands')):
        raise ValueError('Missing estimates: '+str(record))
    return record
