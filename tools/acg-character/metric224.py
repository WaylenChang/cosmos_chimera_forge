"""Cache the invariant material metric and the projection denominators, retaining reduction order."""
from cloth223 import room
from cloth199 import embed_kernel
from probe214 import change
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess


def optimize(code):
    code=change(code,'static void init179(int panel){','''// Values from the original cut. Refresh on every pattern upload.
typedef struct {double row,diagonal,opposite,first,second;} Metric224;
static Metric224 metric224[2][N];
static void init179(int panel){''')
    code=change(code,'  pattern179[panel][i]=data.p[i];','''  pattern179[panel][i]=data.p[i];
  V *p=data.p;
  Metric224 *m=&metric224[panel][i];
  if(i%W)m->row=length(sub(p[i],p[i-1]));
  if(i>=W&&i%W){
   V a=sub(p[i-W],p[i-W-1]),b=sub(p[i],p[i-W-1]),c=sub(p[i-1],p[i-W-1]);
   m->diagonal=length(b);
   m->opposite=length(sub(p[i-1],p[i-W]));
   m->first=length(cross(a,b));m->second=length(cross(b,c));
  }''')
    for a,b in [
        ('static double link182(int i,int j,V *g,double w){\n V *p=data.p,*q=pattern179[side];','static double link182(int i,int j,V *g,double w,double rest){\n V *p=data.p;'),
        ('double l=length(d),rest=length(sub(q[i],q[j]));','double l=length(d);'),
        ('static double face182(int i,int j,int k){\n V *q=pattern179[side],*p=data.p;', 'static double face182(int i,int j,int k,double rest){\n V *p=data.p;'),
        ('double rest=length(cross(sub(q[j],q[i]),sub(q[k],q[i]))),l=length(n);','double l=length(n);'),
        ('if(i>=W)col182[i%W]+=link182(i,i-W,warp182,1);','Metric224 *m=&metric224[side][i];\n   if(i>=W)col182[i%W]+=link182(i,i-W,warp182,1,pitch179[side][i]);'),
        ('link182(i,i-1,weft182,1);','link182(i,i-1,weft182,1,m->row);'),
        ('link182(i,i-W-1,0,.15);link182(i-1,i-W,0,.15);','link182(i,i-W-1,0,.15,m->diagonal);link182(i-1,i-W,0,.15,m->opposite);'),
        ('area+=face182(i-W-1,i-W,i)+face182(i-W-1,i,i-1);','area+=face182(i-W-1,i-W,i,m->first)+face182(i-W-1,i,i-1,m->second);'),
        ('static void project182(int i,int end,int stride,V *field,double error,double gain){\n double den=1e-12;', '''static void project182(int i,int end,int stride,V *field,double error,double gain,double *norm,int sweep){
 double den=sweep?*norm:1e-12;'''),
        ('  den+=dot(field[k],field[k]);\n }\n double mult=', '  if(!sweep)den+=dot(field[k],field[k]);\n }\n if(!sweep)*norm=den;\n double mult='),
        ('  for(int sweep=0;sweep<3;sweep++){\n   project182(W,N-W,1,grad,.35*area,.9);','  double gnorm,wnorm[H],cnorm[W];\n  for(int sweep=0;sweep<3;sweep++){\n   project182(W,N-W,1,grad,.35*area,.9,&gnorm,sweep);'),
        ('weft182,.14*row182[r],.85);','weft182,.14*row182[r],.85,&wnorm[r],sweep);'),
        ('warp182,col182[c],1);','warp182,col182[c],1,&cnorm[c],sweep);')
    ]:
        code=change(code,a,b)
    return code


def compile_player(tmp):
    code=embed_kernel(room,tmp,(room/'studio.js').read_text(encoding='utf8'),optimize((room/'weave.c').read_text()))
    (tmp/'studio.js').write_bytes(code.encode())
    return code


if __name__=='__main__':
    with TemporaryDirectory(dir=room) as path:
        compile_player(Path(path))
        subprocess.run(['node',Path(__file__).with_name('test_coupled182.cjs'),path],check=True)
