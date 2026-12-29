"""Manage silent local references independently of browser annotations."""
import ctypes, datetime, json, os, re, subprocess, sys, time, traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
CACHE=HERE.parents[2]/'.local/pose-lab'
JOB=CACHE/'youtube'
JOB.mkdir(exist_ok=True)
LINKS=dict(re.findall(r"link\('([^']+)','([^']+)'\)",(HERE/'matches.js').read_text(encoding='utf8')))
if len(LINKS)!=21:raise ValueError('Unexpected reference list')
def key(code):return 'yt_'+code.split('&')[0]
def put(file,obj):
    path=JOB/file
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
    for i in range(10):
        try:temp.replace(path);return
        except PermissionError:time.sleep(.15)
    temp.replace(path)
def read(file):
    path=JOB/file
    return json.loads(path.read_bytes()) if path.exists() else {}
def stamp():return datetime.datetime.now().isoformat(timespec='seconds')
def probe(path):
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height:format=duration','-of','json',str(path)],timeout=60))
    if [x['codec_type'] for x in info['streams']]!=['video']:raise ValueError('Expected just one silent video stream')
    return float(info['format']['duration'])
def download(code):
    vid=code.split('&')[0]
    dst=CACHE/(key(code)+'.mp4')
    if not dst.exists():
        folder=JOB/'hls'
        folder.mkdir(exist_ok=True)
        src=folder/(vid+'.mp4')
        if not src.exists():
            with (folder/(vid+'.log')).open('ab') as log:
                subprocess.run(['yt-dlp','--ignore-config','--no-update','--js-runtimes','node','--no-playlist',
                    '--socket-timeout','25','--retries','3','--abort-on-unavailable-fragments','--no-progress',
                    '--concurrent-fragments','3','-f','bv[protocol^=m3u8][height<=720][acodec=none][vcodec^=avc1]',
                    '--remux-video','mp4','-o',str(folder/'%(id)s.%(ext)s'),'https://www.youtube.com/watch?v='+vid],
                    stdout=log,stderr=subprocess.STDOUT,check=True,timeout=2700)
        duration=probe(src)
        if '&t=' in code and duration<758:raise ValueError('Missing time cue')
        tmp=JOB/(vid+'.cfr.mp4')
        subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-y','-i',str(src),'-map','0:v:0','-an','-vf','fps=30,scale=-2:min(720\\,ih)','-c:v','libx264','-pix_fmt','yuv420p','-threads','3','-preset','veryfast','-crf','18','-movflags','+faststart',str(tmp)],check=True,timeout=3600)
        if abs(probe(tmp)-duration)>.2:raise ValueError('Duration mismatch')
        tmp.replace(dst)
    return probe(dst)
def run(mode):
    name=mode+'.json'
    status=read(name)
    done=status.get('done',{})
    errors={}
    def tick(phase,**extra):
        put(name,dict(updated=stamp(),phase=phase,total=len(LINKS),done=done,errors=errors,**extra))
    tick('starting')
    if mode=='recognize':
        import youtube_pose
    pending=[k for k in LINKS if k not in done]
    while pending:
        if mode=='recognize':
            downloads=read('download.json')
            available=[c for c in pending if c in downloads.get('done',{})]
            if not available:
                if downloads.get('phase') in ['complete','partial','interrupted']:break
                tick('waiting');time.sleep(10);continue
            code=min(available,key=lambda c:downloads['done'][c])
        else:code=pending[0]
        pending.remove(code)
        tick(mode,clip=code)
        try:
            done[code]=download(code) if mode=='download' else youtube_pose.process(code,tick)
        except Exception:
            errors[code]=traceback.format_exc()
            print(errors[code],flush=True)
        tick('saved')
    tick('complete' if len(done)==len(LINKS) else 'partial')
def supervise(mode):
    name=mode+'.json'
    python=sys.executable if mode=='download' else str(CACHE/'env/Scripts/python.exe')
    worker=subprocess.Popen([python,'-B','-u',__file__,mode,'worker',sys.executable],creationflags=subprocess.CREATE_NO_WINDOW)
    put(mode+'-process.json',dict(supervisor=os.getpid(),worker=worker.pid))
    warned=False
    while True:
        time.sleep(6)
        data=read(name)
        exited=worker.poll() is not None
        if exited and (worker.returncode or data.get('phase') not in ['complete','partial']):
            data.update(phase='interrupted',exitCode=worker.returncode)
            put(name,data)
        stale=(JOB/name).exists() and time.time()-(JOB/name).stat().st_mtime>(5500 if mode=='download' else 900)
        if not warned and (data.get('errors') or data.get('phase') in ['partial','interrupted'] or stale):
            put(mode+'-alert.json',dict(time=stamp(),state=data))
            subprocess.Popen([sys.executable,'-B',__file__,mode,'alert'],creationflags=subprocess.CREATE_NO_WINDOW)
            warned=True
        if exited:break
if __name__=='__main__':
    mode=sys.argv[1]
    if sys.argv[-1]=='alert':ctypes.windll.user32.MessageBoxW(0,'YouTube '+mode+' 異常，請檢查 '+str(JOB/(mode+'.json')),'Animation Lab',0x40010)
    elif len(sys.argv)>2:run(mode)
    else:supervise(mode)
