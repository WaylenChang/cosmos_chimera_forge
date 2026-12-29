"""Avoid repeated column residuals without fusing the other membrane sweeps."""
import perf329
import perf379
import perf389
import perf392
from perf329 import release

room=release.BASE/'perf403'
port=19213


def generate():
    src=perf379.generate()
    start=src.index('    double error=col182[c];',src.index('static void solve182('))
    end=src.index('   }',start)
    release.require(src[start:end].count('project182(')==1,'Unexpected warp projection')
    return src[:start]+"""    // Unbound columns never use the separate tape response.
    if(c<tape){
     project182(W+c,N-W,W,warp182,col182[c],1);
     continue;
    }
    double error=col182[c],den=1e-12;
    for(int i=W+c;i<N-W;i+=W){
     error-=dot(warp182[i],delta[i]);
     den+=dot(warp182[i],warp182[i]);
    }
    V *dir=error<=0?warp182:tmp;
    double step=error<=0?clamp(error/den,-.05,.05):clamp(error/work[c],0,.05);
    for(int i=W+c;i<N-W;i+=W)delta[i]=add(delta[i],scale(dir[i],step));
"""+src[end:]


if __name__=='__main__':
    perf329.build(room,port,lambda src,binary:perf392.transform(src,binary,room),
                  lambda:perf389.compile_cloth(room,perf392.panel,generate))
