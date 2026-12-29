"""Compare gaps at corresponding selvages and changes in triangle orientation."""
from compare289 import read,room,study,norm,np,summarize
from cloth290 import room as trial


def join(data,part):
    names=[k for k,v in data['cuts'].items() if v['part']==part]
    q=np.array([data['cuts'][k]['rest'] for k in names]).reshape(len(names),2,-1,15,3)
    dif=norm(q[:,None,0,:,-1,:]-q[None,:,0,:,0,:]).mean(axis=2)
    indices=dif.argmin(axis=1)
    assert len(set(indices))==len(names)
    def spans(p):
        return 1000*norm(p[:,:,:,-1]-p[indices,:,:,0])
    return spans(q),[spans(np.array([s['walls'][k] for k in names]).reshape(q.shape)) for s in data['results']]


def inspect(folder,clip='chr_run'):
    inspect_data(read(folder,clip),folder.name[-3:])

def inspect_data(data,label):
    for part in ['Red skirt','Over skirt']:
        ref,rows=join(data,part)
        print(label,part,'max spacing',np.round([r[:,0].max() for r in rows],2),
              'max error',np.round([abs(r-ref).max() for r in rows],2))
    for s in data['results']:
        thin=rev=opp=0
        for name,v in s['walls'].items():
            p=np.array(v).reshape(2,-1,3)
            tri=np.array(data['cuts'][name]['indices']).reshape(-1,3)
            i,j,k=tri[tri.max(axis=1)<p.shape[1]].T
            n=np.cross(p[:,j]-p[:,i],p[:,k]-p[:,i])
            gap=p[1]-p[0]
            g=gap[i]+gap[j]+gap[k]
            z=(g*n[0]).sum(axis=1)/(norm(n[0])*(norm(gap[i])+norm(gap[j])+norm(gap[k]))+1.e-16)
            cut=np.array(data['cuts'][name]['rest']).reshape(p.shape)
            d=cut[1]-cut[0]
            z*=np.sign(((d[i]+d[j]+d[k])*np.cross(cut[0,j]-cut[0,i],cut[0,k]-cut[0,i])).sum(axis=1))
            thin+=(z<.5).sum()
            rev+=(z<0).sum()
            opp+=((n[0]*n[1]).sum(axis=1)<0).sum()
        print(s['j'],thin,rev,opp)


if __name__=='__main__':
    for f in [room,study,trial]:inspect(f)
    summarize(trial)
