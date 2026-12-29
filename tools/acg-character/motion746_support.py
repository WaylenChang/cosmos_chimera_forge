"""Physical sole support on the 428 fitting mesh and independent side review."""
from motion746_advance import *
from motion742_check import linear
from motion434_screen import skin_mesh,fk
import motion430_skin as render
from PIL import Image,ImageDraw
def run():
    raw,d,a=read(SRC/'amemori_sumiha.glb')
    assert sha256(raw).hexdigest()==MODEL
    names,x,n,col,f,j,w=skin_mesh(d,a)
    mat=linear(names,x,j,w)
    sole=[(x[:,1]<.025)&(s*x[:,0]>0) for s in (1,-1)]
    sets=[mat[v] for v in sole]
    result={}
    render.W=render.H=252
    draw=render.renderer()
    sheet=Image.new('RGB',(7*render.W,4*render.H))
    for row,k in enumerate(EVENT):
        path=max((DEST/'body').glob(f'{k}_*.npz'),key=lambda f:f.stat().st_size)
        q=dict(np.load(path))
        m,delta=fk(d,a,q)
        count=len(q['time'])
        ev=EVENT[k]
        frames=[0,5,ev-4,ev,ev+3,ev+9,int((count-1)/4)]
        if k==I:frames=[0,9,18,27,36,45,59]
        y=[]
        pos=[]
        for i in range(count):
            mats=np.stack([delta[b][i,:3].T for b in names]).reshape(-1,3)
            points=[s@mats for s in sets]
            y.append([s[:,1].min()for s in points])
            pos.append([s.mean(0)for s in points])
            if i%4 or (i//4) not in frames:continue
            body=mat@mats
            p,c,g=compact(k)
            v=np.vstack([body,p@q['rotation'][i].T+q['origin'][i]])
            colors=np.vstack([col,255*c.clip(0,1)**.45])
            tris=np.ascontiguousarray(np.vstack([f,g+len(body)]),np.int32)
            a0,b0,c0=v[tris].transpose(1,0,2)
            norm=render.unit(np.stack([np.bincount(tris.ravel(),np.repeat(axis,3),minlength=len(v))for axis in np.cross(b0-a0,c0-a0).T],axis=1))
            tile=render.tile(draw,v,norm,(None,tris,colors),[.17,0,.99],[-.99,.05,.17],[0,.95,.46],2.3)
            dc=ImageDraw.Draw(tile)
            dc.text((5,6),f"{k[22:]} {i//4}",fill='white')
            sheet.paste(tile,(frames.index(i//4)*render.W,row*render.H))
        y=np.array(y);pos=np.array(pos)
        planted=y<.00001
        same=planted[1:]&planted[:-1]
        displacement=np.linalg.norm(np.diff(pos,axis=0),axis=2)
        stats=dict(min_floor_mm=float(1000*y.min()),peak_lowest_mm=float(1000*y.min(1).max()),
            peak_planted_step_mm=float(1000*displacement[same].max()),
            peak_sole_y_mm=(1000*y.max(0)).tolist(),samples_no_sole=int((~planted.any(1)).sum()),
            maximum_advance_m=(pos[:,:,2].max(0)-pos[0,:,2]).tolist(),return_mm=(1000*np.linalg.norm(pos[-1]-pos[0],axis=1)).tolist())
        result[k]=stats
        print(k,stats,flush=True)
        assert stats["samples_no_sole"]==0 and stats["peak_planted_step_mm"]<.01
    sheet.save(DEST/'profile.png')
    (DEST/'feet.json').write_text(json.dumps(result,indent=1))
if __name__=='__main__':run()
