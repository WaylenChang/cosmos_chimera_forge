"""Build silent reference pairs for the local 828C laboratory. No game rig data."""
import concurrent.futures
import hashlib
import json
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

import cv2
import mediapipe as mp
import requests

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[2] / '.local/pose-lab'
SOURCES = json.loads((HERE/'sources.json').read_bytes())
MODEL = CACHE/'pose.task'
VISION = mp.tasks.vision
local = threading.local()
cv2.setNumThreads(1)


def detector():
    if not hasattr(local, 'model'):
        opts = VISION.PoseLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL)),
            min_pose_detection_confidence=.28, min_pose_presence_confidence=.35,
            min_tracking_confidence=.4, running_mode=VISION.RunningMode.VIDEO)
        local.model = VISION.PoseLandmarker.create_from_options(opts)
    return local.model


def media(key):
    path = CACHE/(key+'.mp4')
    if not path.exists() or path.stat().st_size < 1024:
        url = SOURCES[key][2]
        if not url.startswith('https://img.gamewith.jp/common_movies/'):
            raise ValueError(url)
        response = requests.get(url, timeout=25, allow_redirects=False)
        response.raise_for_status()
        tmp = path.with_suffix('.tmp.mp4')
        # Keep only the video stream in the review cache.
        with tempfile.TemporaryDirectory(dir=CACHE) as temp:
            src = Path(temp)/'input.mp4'
            src.write_bytes(response.content)
            subprocess.run(['ffmpeg','-loglevel','error','-xerror','-y','-protocol_whitelist','file',
                        '-i',str(src),'-map','0:v:0','-an','-c:v','copy','-movflags',
                        '+faststart',str(tmp)], check=True, timeout=30)
        tmp.replace(path)
    return path


def capture(key):
    out = CACHE/(key+'.json')
    if out.exists() and (CACHE/(key+'.mp4')).exists() and 'v2' in json.loads(out.read_bytes()):
        return
    path = media(key)
    cap = cv2.VideoCapture(str(path))
    rate = cap.get(cv2.CAP_PROP_FPS)
    if not cap.isOpened() or not 1 <= rate <= 120:
        raise ValueError(path)
    frames = []
    previous = None
    jumps = []
    step = max(1, round(rate/15))
    model = detector()
    try:
        i = 0
        while cap.grab():
            i += 1
            if (i-1) % step:
                continue
            ok, frame = cap.retrieve()
            if not ok:
                raise RuntimeError('decode failed')
            at = round(cap.get(cv2.CAP_PROP_POS_MSEC))
            if frames and at <= frames[-1][0]:
                at = round((i-1)*1000/rate)
            thumb = cv2.resize(frame,(32,18))
            if previous is not None and cv2.absdiff(thumb, previous).mean() > 44:
                jumps.append(at)
            previous = thumb
            h,w = frame.shape[:2]
            # The player in the single-actor skill demos stays near the lower centre.
            x,y = (int(w*.28), int(h*.21)) if key.startswith('e') else (0,0)
            rgb = cv2.cvtColor(frame[y:,x:w-x], cv2.COLOR_BGR2RGB)
            result = model.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), at)
            pts = []
            if result.pose_landmarks:
                person = result.pose_landmarks[0]
                for n in (0,11,12,13,14,15,16,23,24,25,26,27,28,31,32):
                    p = person[n]
                    pts.append([round((p.x*(w-2*x)+x)/w,4), round((p.y*(h-y)+y)/h,4), round(p.visibility,2)])
            frames.append([at,pts])
        if not frames or abs(frames[-1][0]/1000 - i/rate) > .35:
            raise ValueError('incomplete video')
    finally:
        cap.release()
        model.close()
        del local.model
    valid = sum(sum(p[2] >= .45 for p in points) >= 8 for _,points in frames)
    data = dict(v2=True, frames=frames, jumps=jumps, valid=valid, duration=round(i/rate,3),
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    tmp = out.with_suffix('.tmp.json')
    tmp.write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
    tmp.replace(out)
    print(key,len(frames),valid,len(jumps),flush=True)


if __name__ == '__main__':
    CACHE.mkdir(parents=True,exist_ok=True)
    if not MODEL.exists():
        url = 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task'
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        MODEL.write_bytes(response.content)
    if hashlib.sha256(MODEL.read_bytes()).hexdigest() != '5134a3aad27a58b93da0088d431f366da362b44e3ccfbe3462b3827a839011b1':
        raise ValueError('Unexpected model')
    keys = sys.argv[1:] or list(SOURCES)
    errors = []
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        jobs = {pool.submit(capture,key):key for key in keys}
        for job in concurrent.futures.as_completed(jobs):
            if job.exception():
                errors.append(jobs[job])
                print('ERROR',jobs[job],job.exception(),flush=True)
    if errors:
        sys.exit('Failed: '+','.join(errors))
