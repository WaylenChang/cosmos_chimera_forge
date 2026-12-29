"""Cache cut lengths and double areas in the worker's own rest-pattern storage."""
import perf329
import perf342
from perf329 import here,release

room=release.BASE/'perf343'
port=19153


def generate():
    src=(release.DEST/'weave.c').read_text()
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('void pattern177(int panel){','''
typedef struct {double warp,weft,diag,other,first,second;} Cut343;
static Cut343 cuts343[2][N];
static double width343[2][H];
static void measure343(int f){
 V *q=pattern179[f];
 for(int r=0;r<H;r++){
  double width=0;
  for(int c=0;c<W;c++){
   int i=r*W+c;
   Cut343 *cut=&cuts343[f][i];
   if(r)cut->warp=length(sub(q[i],q[i-W]));
   if(c)width+=cut->weft=length(sub(q[i],q[i-1]));
   if(!r||!c)continue;
   cut->diag=length(sub(q[i],q[i-W-1]));
   cut->other=length(sub(q[i-1],q[i-W]));
   V a=q[i-W-1],b=sub(q[i],a);
   cut->first=length(cross(sub(q[i-W],a),b));
   cut->second=length(cross(b,sub(q[i-1],a)));
  }
  width343[f][r]=width;
 }
}
void pattern177(int panel){''')
    change('init179(panel);relax178(1);','init179(panel);measure343(panel);relax178(1);')
    change('link182(int i,int j,V *g,double w){','link182(int i,int j,V *g,double w,double rest){')
    change('V *p=data.p,*q=pattern179[side];','V *p=data.p;')
    change('double l=length(d),rest=length(sub(q[i],q[j]));','double l=length(d);')
    change('face182(int i,int j,int k){','face182(int i,int j,int k,double rest){')
    change('V *q=pattern179[side],*p=data.p;','V *p=data.p;')
    change('double rest=length(cross(sub(q[j],q[i]),sub(q[k],q[i]))),l=length(n);','double l=length(n);')
    change('   if(i>=W)col182','   const Cut343 *cut=&cuts343[side][i];\n   if(i>=W)col182')
    for args,name in [('i,i-W,warp182,1','warp'),('i,i-1,weft182,1','weft'),
                      ('i,i-W-1,0,.15','diag'),('i-1,i-W,0,.15','other')]:
        change('link182('+args+')','link182('+args+',cut->'+name+')')
    change('face182(i-W-1,i-W,i)+face182(i-W-1,i,i-1)',
           'face182(i-W-1,i-W,i,cut->first)+face182(i-W-1,i,i-1,cut->second)')
    change('double cut=0,l=0;','double cut=width343[side][r],l=0;')
    change('   cut+=length(sub(pattern179[side][i],pattern179[side][i-1]));','')
    return (here/'weave342.c').read_text().replace('#include "weave.c"',src)


def compile_cloth():
    path=room/'solver343.c'
    path.write_text(generate())
    return perf342.compile_cloth(room,path)


def transform(source,binary):
    return perf342.transform(source,binary,room)


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
