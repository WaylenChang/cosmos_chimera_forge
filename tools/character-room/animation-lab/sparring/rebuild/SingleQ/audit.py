"""Read back native and midpoint local glTF channels. All distances in metres."""
from bake import *
from urllib.request import urlopen
def dense(x):
    y=np.empty((2*len(x)-1,*x.shape[1:]))
    y[::2]=x;y[1::2]=(x[1:]+x[:-1])/2
    return y
def analyze(s,bk='V'):
    capture(s)
    file=pathq(s,bk)
    for b in '0DQTU'+bk:
        f=pathq(s,b)
        assert urlopen('http://127.0.0.1:19831/B/'+f.name).read()==f.read_bytes()
    data,blob,offset=filedata('B',name(s,bk))
    def channel(i):
        a=data['accessors'][i];view=data['bufferViews'][a['bufferView']]
        return np.frombuffer(blob,'<f4',view['byteLength']//4,offset+view['byteOffset']).astype(float).reshape(a['count'],-1)
    report=[]
    for a in data['animations']:
        c=a['extras'];n=c['frames'];tracks={}
        for r in a['channels']:
            key=r['target']['path'];samp=a['samplers'][r['sampler']]
            x=channel(samp['output'])
            assert len(x) in (1,n) and np.isfinite(x).all()
            assert np.allclose(channel(samp['input']).ravel(),np.arange(len(x))/120)
            x=dense(np.broadcast_to(x,(n,x.shape[1])))
            tracks[r['target']['node'],key]=matrix(x) if key=='rotation' else x
        p=np.empty((2*n-1,N,3));q=np.empty((*p.shape,3));row=dict(id=c['id'],slot=a['name'],count=len(p),kind=c['grip'],inputs=c['inputFrames'],mounted=c['mounted'])
        for j,parent in enumerate(PARENTS):
            x=tracks[j,'translation'];m=tracks[j,'rotation']
            if parent==-1:p[:,j]=x;q[:,j]=m
            else:p[:,j]=p[:,parent]+mul(q[:,parent],x);q[:,j]=q[:,parent]@m
            if j in (13,14,36,37):
                angle=np.rad2deg(R.from_matrix(m[2:]@transpose(m[:-2])).magnitude())
                row[BONES[j]]=[round(float(angle.max()),3),angle.argmax().item()/2]
        props=[];row['gripMM']=0;row['clash']=0;row['slipMM']=0
        for j in (9,32):
            verts=BODY['POSITION'][BODY['JOINTS_0'][:,0]==j]-POS[j]
            sole=p[:,j,1]+(q[:,j,1]@verts.T).min(1)
            mask=(sole[:-2]<.012)&(sole[2:]<.012)
            stride=norm((p[2:,j]-p[:-2,j])[:,[0,2]])
            row['slipMM']=max(row['slipMM'],round(1000*float(stride[mask].max(initial=0)),3))
        for ix,key in enumerate(data['asset']['extras']['props'],54):
            if not tracks[ix,'scale'].any():continue
            o=tracks[ix,'translation'];m=tracks[ix,'rotation'];sign=side(key);j=14 if sign==1 else 37
            err=norm(o-p[:,j]-palm_offset(q[:,j],sign))
            row['gripMM']=max(row['gripMM'],round(1000*float(err.max()),4))
            props.append(list(contact.bounds(key,o,m)))
            if c['event'].get('key')==key:
                tick=c['event']['tick']*2;tip=o+length(key)*m[:,:,1]
                assert np.max(abs(tip[::2]-c['event']['trajectory']))<.00001
                row['axis']=m[tick,:,1].round(4).tolist()
                row['tipAccel']=round(float(norm(np.diff(tip[::2],2,axis=0)).max()*1000),2)
                row['tick']=tick/2
        if len(props)==2:row['clash']=int(contact.check(*props).sum())
        report.append(row)
    dump(D/(s+'-'+bk+'-audit.json'),dict(file=file.name,sha=sha(file),rows=report))
    print(s,len(report),sum(r['count'] for r in report),max(r['gripMM'] for r in report),sum(r['clash'] for r in report))
if __name__=='__main__':analyze(*sys.argv[1:])
