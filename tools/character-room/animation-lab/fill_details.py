"""Local-only noncommercial RTMW hand estimates and provisional 2D weapon axes."""
import hashlib,json,math,os,sys,time,traceback,subprocess
from pathlib import Path

HERE=Path(__file__).resolve().parent
CACHE=HERE.parents[2]/'.local/pose-lab'
JOB=CACHE/'detail-fill-1'
JOB.mkdir(exist_ok=True)
LIB=json.loads((HERE/'sources.json').read_bytes())
STATUS=JOB/'status.json'

def write(path,obj):
    tmp=path.with_suffix('.partial')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False,separators=(',',':')),encoding='utf8')
    os.replace(tmp,path)

def axes(gray,pts,scale,lsd):
    # Search line support near the grip. Do not treat the inferred axes as verified blades.
    h,w=gray.shape
    unit=min(1,540/h)
    image=cv2.resize(gray,None,fx=unit,fy=unit) if unit<1 else gray
    lines=lsd.detect(image)[0]
    if lines is None:return {}
    lines=lines.reshape(-1,2,2)/unit
    length=np.linalg.norm(lines[:,0]-lines[:,1],axis=1)
    lines=lines[(length>max(12,.135*scale))&(length<1.55*scale)]
    out={}
    if not len(lines):return out
    for j in (5,6):
        if pts[j,2]<.45:continue
        grip=pts[j,:2]*[w,h]
        dist=np.linalg.norm(lines-grip,axis=2)
        near=dist.min(axis=1)
        ends=lines[np.arange(len(lines)),dist.argmax(axis=1)]
        ray=ends-grip
        size=np.linalg.norm(ray,axis=1)
        offset=np.abs(ray[:,0]*(lines[:,0,1]-grip[1])-ray[:,1]*(lines[:,0,0]-grip[0]))/np.maximum(size,1)
        valid=(near<.17*scale)&(offset<.073*scale)&(size>.18*scale)
        if pts[j-2,2]>=.45:
            arm=pts[j-2,:2]*[w,h]-grip
            valid&=(ray@arm<.78*size*np.linalg.norm(arm))
        if valid.any():
            score=np.where(valid,(size-near-2*offset)/(1+near/scale*7),-1e6)
            k=score.argmax()
            out[j]=(np.round([grip/[w,h],ends[k]/[w,h]],5).tolist(),ray[k]/size[k])
    return out

def process(key,net,lsd,tick):
    path=CACHE/(key+'.json')
    raw=path.read_bytes()
    data=json.loads(raw)
    movie=CACHE/(key+'.mp4')
    if hashlib.sha256(movie.read_bytes()).hexdigest()!=data['sha256']:raise ValueError(key+' media hash')
    if data.get('autoDetailsV1') is not None:return counts(data)
    backup=JOB/(key+'.json')
    if not backup.exists():backup.write_bytes(raw)
    cap=cv2.VideoCapture(str(movie))
    details={};candidates=[];last=None
    try:
        for i,(ms,points) in enumerate(data['frames']):
            while cap.grab() and cap.get(cv2.CAP_PROP_POS_MSEC)<ms-2:pass
            ok,im=cap.retrieve()
            if not ok or abs(cap.get(cv2.CAP_PROP_POS_MSEC)-ms)>5:raise ValueError((key,i,ms))
            if i%20==0:tick(i)
            candidates.append({})
            h,w=im.shape[:2]
            pts=np.array(points)
            good=pts[pts[:,2]>=.45,:2] if len(pts) else []
            if len(good)>=4:
                lo,hi=np.min(good,axis=0),np.max(good,axis=0)
                scale=np.clip(max((hi-lo)*[w,h])*1.22,h*.22,h*1.2)
                centre=(lo+hi)*.5
                last=(*centre,scale/h,0)
            else:
                last=last or (.5,.55,.85,0)
                scale=last[2]*h
            body,hands=whole.infer(net,im,last,False)
            if len(pts)<7:pts=body
            else:
                pts=pts.copy()
                for j in (5,6):
                    if pts[j,2]<.45 and body[j,2]>.5:pts[j]=body[j]
            candidates[i]=axes(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),pts,scale,lsd)
            kept=[]
            for wrist,hand in hands.items():
                if np.linalg.norm((hand[0]-pts[wrist,:2])*[w,h])<.125*scale:
                    kept.append([wrist,hand.round(5).tolist()])
            if kept:details[str(i)]={'fingers':kept}
    finally:cap.release()
    for i,frame in enumerate(candidates):
        blades=[]
        for wrist,(axis,direction) in frame.items():
            if any(wrist in candidates[t] and direction@candidates[t][wrist][1]>.84
                   for t in (i-1,i+1) if 0<=t<len(candidates)):
                blades.append(axis)
        if blades:details.setdefault(str(i),{})['blades']=blades
    data['autoDetailsV1']=details
    if path.read_bytes()!=raw:raise ValueError('concurrent update '+key)
    write(path,data)
    result=json.loads(path.read_bytes())
    record=counts(result)
    result.pop('autoDetailsV1')
    if result!=json.loads(raw):raise ValueError('unexpected field change')
    return record

def counts(data):
    a=data['autoDetailsV1']
    return dict(frames=len(data['frames']),weapon=sum(bool(v.get('blades')) for v in a.values()),
                hands=sum(bool(v.get('fingers')) for v in a.values()))

def run():
    global cv2,np,whole
    import cv2,numpy as np,wholebody_trial as whole
    cv2.setNumThreads(1)
    net=whole.load()
    lsd=cv2.createLineSegmentDetector(cv2.LSD_REFINE_NONE)
    results={};errors={};start=time.time()
    def tick(frame):
        write(STATUS,dict(state='running',clip=key,frame=frame,done=len(results),total=len(LIB),
              elapsed=round(time.time()-start),updated=time.strftime('%F %T'),errors=errors))
    for key in LIB:
        tick(0)
        try:results[key]=process(key,net,lsd,tick)
        except Exception:
            errors[key]=traceback.format_exc()
            print(errors[key],flush=True)
            if len(errors)>=3:raise
        write(JOB/'results.json',results)
    write(STATUS,dict(state='failed' if errors else 'complete',done=len(results),total=len(LIB),
        elapsed=round(time.time()-start),errors=errors,updated=time.strftime('%F %T')))
    if errors:sys.exit(1)

def supervise():
    import ctypes
    def alert(reason):
        (JOB/'alert.txt').write_text(reason,encoding='utf8')
        subprocess.Popen([sys.executable,'-B',__file__,'alert'],creationflags=subprocess.CREATE_NO_WINDOW)
    if sys.argv[-1]=='alert':
        ctypes.windll.user32.MessageBoxW(0,'動畫實驗室辨識異常，請檢查 '+str(STATUS),'Animation lab',0x40010)
        return
    worker=subprocess.Popen([sys.executable,'-B','-u',__file__,'worker'],creationflags=subprocess.CREATE_NO_WINDOW)
    write(JOB/'process.json',dict(supervisor=os.getpid(),worker=worker.pid))
    t=time.time();warned=False
    while worker.poll() is None:
        time.sleep(5)
        if STATUS.exists():
            t=STATUS.stat().st_mtime
            if json.loads(STATUS.read_bytes()).get('errors') and not warned:
                alert('Clip failed; see status.json');warned=True
        if time.time()-t>300 and not warned:
            alert('Heartbeat stopped');warned=True
    if worker.returncode or not STATUS.exists() or json.loads(STATUS.read_bytes())['state']!='complete':
        write(STATUS,dict(state='interrupted',code=worker.returncode,previous=json.loads(STATUS.read_bytes()) if STATUS.exists() else None))
        if not warned:alert('Worker stopped unexpectedly')

if __name__=='__main__':
    if sys.argv[-1]=='worker':run()
    else:supervise()
