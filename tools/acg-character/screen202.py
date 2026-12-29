"""Screen stricter contact acceptance on paired browser observations."""
from cloth199 import room as control
from cloth201 import room
from review192 import series
import json


def predict(key):
    chosen=[]
    for baseline,candidate in zip(series(control,key),series(room,key),strict=True):
        assert baseline['name']==candidate['name']
        moved=[]
        for step,(a,b) in enumerate(zip(baseline['rows'],candidate['rows'],strict=True)):
            for j in [0,2]:
                def pair(row):
                    return [max(map(abs,r[:2])) for r in row['strain'][j:j+2]]
                x,y=pair(a),pair(b)
                if x==y:continue
                assert not any(a['hits'][j:j+2])
                take=all(v<=u for u,v in zip(x,y))
                moved.append((step,j,take))
                chosen.append(dict(motion=baseline['name'],step=step,panel=j,stick=x,slide=y,take=take))
        print(baseline['name'],len(moved),'kept',[(i,j) for i,j,t in moved if t])
    return chosen


if __name__=='__main__':
    result=predict('challenge')+predict('faces')
    (room/'screen202.json').write_text(json.dumps(result,indent=2))
