"""Reviewed visible blade axes, shield spans and hand landmarks in 828C references."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[2]/'.local/pose-lab'
# These measurements use the central crop [100:300,45:205] of a 400 x 225 projection.
# Each record is a visible grip-to-tip axis or shield top-to-bottom span.
# Leave the unobservable tip or shield out during occlusion and specular flares.
BLADES = {
    'nio42': {
        7: [(62,83,5,116)], 9: [(55,123,17,159)], 10: [(64,88,0,159)],
        11: [(64,59,19,139)], 13: [(42,79,20,50)], 14: [(42,74,26,65)],
        16: [(32,63,1,97)], 17: [(94,63,36,125)],
        19: [(37,105,0,99),(84,49,127,81)], 20: [(38,108,0,99),(82,49,126,75)],
        21: [(38,110,0,100),(87,61,127,74)], 22: [(36,116,0,105),(90,59,127,68)],
        23: [(36,117,0,107),(93,60,130,72)], 24: [(37,116,0,104),(100,62,132,74)],
        25: [(33,117,0,102)], 26: [(32,113,0,96)]
    },
    'e28': {
        4:[(113,119,169,92)],5:[(117,116,174,99)],6:[(117,116,173,98)],
        7:[(119,117,173,97)],8:[(120,117,164,101)],9:[(121,118,163,102)],
        10:[(121,119,161,105)],11:[(121,119,158,106)],12:[(122,119,157,108)],
        13:[(122,119,157,108)],14:[(122,119,162,103)],15:[(121,119,162,101)],
        16:[(121,118,163,98)],17:[(120,116,168,96)],18:[(121,111,164,95)],
        19:[(127,112,145,104)],20:[(129,115,143,108)],
        51:[(114,120,166,97)],52:[(115,116,175,99)],53:[(116,116,174,99)],
        54:[(118,117,174,98)],55:[(120,118,164,101)],56:[(120,119,163,101)],
        57:[(120,119,161,105)],58:[(121,119,158,106)],59:[(121,120,158,108)],
        60:[(122,119,158,108)],61:[(122,119,162,103)],62:[(121,119,162,101)],
        63:[(120,118,164,98)],64:[(120,115,169,96)],65:[(122,111,164,95)]
    }
}
SHIELDS = {
    1:(79,69,70,110),2:(86,71,69,108),3:(102,68,119,86),
    9:(87,66,81,96),10:(85,66,81,97),11:(83,67,81,97),12:(83,67,81,97),
    13:(83,67,81,98),14:(89,65,80,100),15:(92,61,79,101),16:(90,60,75,98),
    17:(91,58,75,97),18:(86,58,72,98),19:(81,65,71,105),20:(78,75,74,111),
    21:(75,82,76,121),22:(70,84,73,127),23:(69,85,72,132),36:(70,84,72,128),
    39:(76,84,74,128),42:(72,86,69,130),45:(69,85,69,130),
    46:(69,85,70,130),47:(72,74,74,115),48:(78,68,71,114),49:(87,70,74,113),
    50:(102,65,121,88),**{i:(69,84,70,131) for i in range(24,36)},
    **{i:(69,84,70,131) for i in range(70,79)}
}
for i in range(9,23):
    SHIELDS[i+47]=SHIELDS[i]
HANDS = {'e1':[34],'e7':[93],'e24':[32],'e33':[146],'e37':[30],
         'nio31':[26,27,34,40],'nio23':[23],'nio25':[40],'dd11':[16],'zk8':[41],'night1':[56]}


def axis(coords):
    a,b,c,d=coords
    return [[(a+100)/400,(b+45)/225],[(c+100)/400,(d+45)/225]]


def extend_hands(key,data,parts):
    """Trace nearby visible joints only while they round-trip to the reviewed image."""
    import cv2
    import numpy as np
    cap=cv2.VideoCapture(str(CACHE/(key+'.mp4')))
    frames=data['frames']
    seeds=[int(i) for i,p in parts.items() if p.get('fingers')]
    needed={j for i in seeds for j in range(max(i-6,0), min(i+7,len(frames)))}
    grays={}
    for i,(ms,_) in enumerate(frames):
        if not needed:
            break
        while cap.grab() and cap.get(cv2.CAP_PROP_POS_MSEC)<ms-2:
            pass
        if i in needed:
            ok,image=cap.retrieve()
            if not ok or abs(cap.get(cv2.CAP_PROP_POS_MSEC)-ms)>3:
                raise ValueError((key,i))
            grays[i]=cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)
            needed.remove(i)
    cap.release()
    for i in seeds:
        size=np.array(grays[i].shape[::-1],dtype=np.float32)
        wrist,hand=parts[str(i)]['fingers'][0]
        seed=np.array(hand,dtype=np.float32)*size
        spread=np.linalg.norm(seed[9]-seed[0])
        for direction in (-1,1):
            points=seed
            for step in range(1,7):
                j=i+step*direction
                if j not in grays or j in seeds:
                    break
                body=frames[j][1]
                if len(body)<=wrist or body[wrist][2]<.45:
                    break
                last=grays[j-direction]
                nxt,ok,err=cv2.calcOpticalFlowPyrLK(last,grays[j],points,None,winSize=(13,13),maxLevel=3)
                back,valid,_=cv2.calcOpticalFlowPyrLK(grays[j],last,nxt,None,winSize=(13,13),maxLevel=3)
                if not (ok.all() and valid.all()) or np.max(np.linalg.norm(back-points,axis=1))>1.7 or np.median(err)>15:
                    break
                if np.linalg.norm(nxt[0]-np.array(body[wrist][:2])*size)>max(20,spread*1.45):
                    break
                if np.max(np.abs(np.linalg.norm(nxt-nxt[0],axis=1)-np.linalg.norm(seed-seed[0],axis=1)))>spread*.36:
                    break
                if (nxt<0).any() or (nxt>=size).any():
                    break
                if str(j) not in parts or parts[str(j)].get('steps',7)>step:
                    parts[str(j)]={'fingers':[[wrist,(nxt/size).round(5).tolist()]],'steps':step}
                points=nxt


def apply(key, data):
    parts = {}
    for i,lines in BLADES.get(key,{}).items():
        parts.setdefault(str(i),{})['blades'] = [axis(line) for line in lines]
    if key=='e28':
        for i,line in SHIELDS.items():
            parts.setdefault(str(i),{})['shield'] = axis(line)
    for i in HANDS.get(key,[]):
        if str(i) in data.get('hands',{}):
            parts.setdefault(str(i),{})['fingers'] = data['hands'][str(i)]
    if key in HANDS:
        extend_hands(key,data,parts)
    for i in parts:
        assert int(i)<len(data['frames'])
    data['details']=parts


if __name__=='__main__':
    for key in set(HANDS)|set(BLADES):
        path=CACHE/(key+'.json')
        data=json.loads(path.read_bytes())
        apply(key,data)
        print(key,len(data['details']))
        tmp=path.with_suffix('.detail.tmp')
        tmp.write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
        tmp.replace(path)
