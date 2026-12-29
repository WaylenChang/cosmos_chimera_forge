"""Frame-local recovery for short aerial attacks with reviewed actor crops.

Crop keys give time in seconds, screen center x/y, height as a fraction of
frame height, and angle to turn the actor upright. Only the search window
is interpolated. All landmarks are estimated from the actual video frame.
"""
import json
import sys
import cv2
import numpy as np
from recover import CACHE, RTMPose, model, count

net = model('pose','rtmpose-m_simcc-body7_pt-body7_420e-256x192-e48f03d0_20230504',
    '5c0a4bf67953e6d2ac43ce15e77dc9d5d354ae18430a47d2c5963a7bc5683e3c',
    RTMPose,(192,256))

CROPS = {
    'zb1': [
        (0,.50,.64,.32,0),(1.78,.50,.64,.32,0),(2.36,.50,.65,.30,0),
        (2.8,.50,.64,.30,0),(3.85,.50,.64,.31,0)],
    'helm': [
        (0,.55,.66,.51,0),(.38,.53,.55,.39,0),(.72,.53,.47,.32,0),
        (1.05,.53,.42,.27,0),(1.38,.53,.36,.25,0),(1.75,.53,.35,.25,0),
        (2.09,.5,.43,.27,10),(2.4,.49,.61,.31,0),(2.8,.5,.67,.37,-24),
        (3.0,.35,.65,.42,-60),(3.22,.34,.65,.46,-28),(3.8,.45,.68,.47,-18)],
    'zk8': [
        (0,.47,.68,.34,0),(1.5,.47,.65,.34,0),(2.17,.47,.65,.34,0),
        (2.58,.48,.51,.34,0),(3.12,.48,.71,.32,0),(4.94,.48,.67,.32,0)],
    'nio2': [
        (.60,.40,.61,.62,-10),(.77,.46,.44,.60,-17),(.9,.52,.31,.57,-33),
        (1.04,.58,.3,.53,-60),(1.16,.6,.41,.67,-42),(1.27,.6,.55,.72,-28),
        (1.38,.61,.788,.46,42),(1.57,.60,.765,.44,40),(1.78,.56,.65,.63,5)],
    'm59_11': [
        (0,.47,.72,.29,0),(.6,.47,.68,.26,0),(.91,.47,.54,.26,0),
        (1.24,.49,.59,.25,0),(1.49,.49,.68,.23,0),(1.82,.49,.58,.22,0),
        (2.17,.52,.5,.22,-50),(2.5,.52,.52,.22,0),(2.78,.56,.57,.25,40),
        (3.01,.53,.69,.19,20),(3.31,.4,.76,.22,0),(3.59,.41,.79,.24,0)],
    'm59_6': [
        (0,.47,.72,.29,0),(.6,.47,.68,.26,0),(.91,.47,.54,.26,0),
        (1.24,.49,.59,.25,0),(1.49,.49,.68,.23,0),(1.82,.49,.58,.22,0),
        (2.17,.52,.5,.22,-50),(2.5,.52,.52,.22,0),(2.78,.56,.57,.25,40),
        (3.01,.53,.69,.19,20),(3.31,.4,.76,.22,0),(3.59,.41,.79,.24,0),
        (3.84,.54,.77,.24,0),(4.33,.55,.77,.24,5),(4.65,.51,.67,.22,0),
        (5.15,.53,.57,.23,15),(5.63,.54,.52,.2,0),(6.15,.51,.53,.21,0),
        (6.44,.53,.66,.23,25),(6.8,.48,.73,.2,5),(7.1,.42,.75,.23,-20)],
    'nio42': [
        (.27,.49,.61,.72,0),(.55,.41,.68,.59,-22),(.66,.40,.67,.56,-22),
        (.73,.39,.48,.63,-52),(.80,.38,.35,.58,-83),(.93,.38,.32,.54,-75),
        (1.03,.39,.36,.57,-64),(1.067,.38,.406,.65,-23),(1.10,.40,.5,.63,-28),(1.18,.42,.70,.52,0),
        (1.30,.42,.73,.52,-24),(1.85,.42,.72,.53,-23),(2.35,.46,.62,.62,0)],
    'nio5': [
        (.72,.49,.60,.54,0),(.98,.49,.33,.58,0),(1.17,.49,.19,.54,0),
        (1.3,.49,.15,.52,0),(1.53,.49,.16,.56,180),(1.74,.49,.32,.59,180),
        (1.91,.5,.50,.62,180),(2.12,.5,.67,.60,180),(2.2,.51,.69,.60,175),
        (2.33,.52,.70,.53,-35),(2.56,.53,.71,.55,15),(3.23,.54,.62,.56,0),
        (4.12,.54,.62,.56,0)],
    'nio0': [
        (.93,.49,.59,.62,0),(1.17,.50,.52,.61,0),(1.31,.50,.22,.57,0),
        (1.48,.5,.17,.56,0),(1.6,.49,.23,.60,0),(1.8,.49,.42,.62,5),
        (1.97,.5,.67,.58,-17),(2.13,.51,.68,.56,0)],
    'nio8': [
        (1.37,.42,.64,.64,-18),(1.70,.4,.64,.62,-15),(1.9,.39,.44,.62,0),
        (2.10,.39,.19,.58,0),(2.25,.4,.14,.51,0),(2.51,.44,.14,.63,0),
        (2.65,.42,.3,.63,-23),(2.76,.36,.67,.58,-32),(3.23,.36,.72,.60,-15)],
    'nio12': [
        (.75,.40,.65,.63,-35),(1.0,.42,.45,.61,0),(1.2,.43,.2,.57,0),
        (1.4,.44,.18,.58,0),(1.66,.46,.31,.63,0),(1.8,.48,.43,.68,0),
        (2.02,.48,.68,.61,0)],
    'nio11': [
        (1.07,.42,.6,.65,-20),(1.27,.41,.35,.61,0),(1.38,.41,.13,.56,-70),
        (1.55,.39,.13,.6,-130),(1.70,.35,.25,.62,-180),(1.82,.36,.67,.62,-290),
        (1.99,.40,.66,.61,-360),(2.29,.43,.63,.61,-360)]
}

def estimate(frame,x,y,height,angle):
    h,w = frame.shape[:2]
    # Normalize a 3:4 patch with 25% margin, then invert this exact map.
    matrix = cv2.getRotationMatrix2D((x*w,y*h),angle,256/(height*h*1.25))
    matrix[:,2] += np.array([96-x*w,128-y*h])
    patch = cv2.warpAffine(frame,matrix,(192,256),flags=cv2.INTER_LINEAR)
    patch = cv2.convertScaleAbs(patch,alpha=1.5)
    xy,score = net(patch,[[19.2,25.6,172.8,230.4]])
    xy = cv2.transform(xy,cv2.invertAffineTransform(matrix))[0]
    pts = []
    for i,((u,v),s) in enumerate(zip(xy,score[0])):
        if 0<i<5:
            continue
        inside = 0<=u<w and 0<=v<h
        confidence = min(1,float(s)*1.5) if inside else 0
        pts.append([round(float(u/w),4),round(float(v/h),4),round(confidence,2)])
    return pts

def refine(key):
    target = CACHE/(key+'.json')
    data = json.loads(target.read_bytes())
    if data.get('cropPass'):
        return
    original = [[ms,pts] for ms,pts in data['frames']]
    box = np.array(CROPS[key])
    cap = cv2.VideoCapture(str(CACHE/(key+'.mp4')))
    step = max(1,round(cap.get(cv2.CAP_PROP_FPS)/15))
    used = []
    for i,(at,points) in enumerate(data['frames']):
        for _ in range(step if i else 1):
            if not cap.grab():
                raise ValueError('decode failed')
        t = at/1000
        if not box[0,0]<=t<=box[-1,0]:
            continue
        ok,im = cap.retrieve()
        if not ok or abs(cap.get(cv2.CAP_PROP_POS_MSEC)-at)>2:
            raise ValueError((key,at))
        x,y,size,angle = [np.interp(t,box[:,0],col) for col in box.T[1:]]
        # Keep the old estimate only if it follows the reviewed subject.
        center = [p for p in points[1:3]+points[7:9] if p[2]>=.45]
        if len(center)<2 or abs(np.mean([p[1] for p in center])-y)>.23*size or abs(np.mean([p[0] for p in center])-x)>.15*size:
            points = []
        if key=='nio42' and 1.05<t<1.11:
            # The whole-frame pass inverted the hips while the feet were dropping.
            points = []
        if key.startswith('m59_') or key=='zb1':
            # The full-frame detector follows the mount or monster in this shot.
            points = []
        if key=='zk8' and count(points)>=8:
            continue
        best = estimate(im,x,y,size,angle)
        if count(best)<9 and not key.startswith('m59_'):
            alternatives = [estimate(im,x,y,size*1.12,angle+da) for da in (-16,16)]
            if key=='nio42' and t>1.16:
                alternatives.extend(estimate(im,x,.68,.60,a) for a in (0,-8,8))
            best = max([best]+alternatives,key=lambda p:(count(p),sum(v[2] for v in p)))
        if count(best)>=count(points) and count(best)>=5:
            data['frames'][i][1] = best
            used.append(i)
        else:
            data['frames'][i][1] = points
    cap.release()
    if key.startswith('m59_'):
        data['sceneFrames'] = original
    data['cropPass'] = used
    old = data['valid']
    data['valid'] = sum(count(p)>=8 for t,p in data['frames'])
    print(key,old,data['valid'],len(data['frames']),len(used),flush=True)
    temp=target.with_suffix('.focus.json')
    temp.write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
    temp.replace(target)

if __name__=='__main__':
    for name in sys.argv[1:] or CROPS:
        refine(name)
