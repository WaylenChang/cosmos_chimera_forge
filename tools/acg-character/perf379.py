"""Keep the current two-row normal stencil hot during membrane assembly."""
import perf329
import perf343
import perf370
import perf372
import perf377
from perf329 import here,release

room=release.BASE/'perf379'
port=19189


def generate():
    src=perf343.generate()
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('static void collect182(int i,int j,int k){',"""typedef struct { V raw; double len; } Face379;
static Face379 faces379[4*W];
static void collect182(int i,int j,int k,Face379 *record){""")
    change(' V n=normalized(cross(sub(p[j],p[i]),sub(p[k],p[i])));',""" V raw=cross(sub(p[j],p[i]),sub(p[k],p[i]));
 double len=length(raw);
 *record=(Face379){raw,len};
 V n=scale(raw,len?1/len:1);""")
    change("""static void normals182(void){
 for(int i=0;i<N;i++)field182[i]=(V){0};
 for(int i=W;i<N;i++)if(i%W){
  collect182(i-W-1,i-W,i);
  collect182(i-W-1,i,i-1);
 }
}""","""static void row379(int start){
 for(int i=start+1;i<start+W;i++){
  Face379 *f=faces379+2*(i%(2*W));
  collect182(i-W-1,i-W,i,f);
  collect182(i-W-1,i,i-1,f+1);
 }
}""")
    change('static double face182(int i,int j,int k,double rest){',
           'static double face182(int i,int j,int k,double rest,const Face379 *f){')
    change(' V u=sub(p[j],p[i]),v=sub(p[k],p[i]),n=cross(u,v);\n double l=length(n);',
           ' V u=sub(p[j],p[i]),v=sub(p[k],p[i]),n=f->raw;\n double l=f->len;')
    change('  normals182();double area=0;',"""  // Field contributions are still accumulated in Release triangle order.
  for(int i=0;i<N;i++)field182[i]=(V){0};
  double area=0;""")
    change('   const Cut343 *cut=&cuts343[side][i];',"""   // The final incident triangles for row r touch row r+1.
   // Points remain immutable until the entire force assembly completes.
   if(i%W==0&&i+W<N)row379(i+W);
   const Cut343 *cut=&cuts343[side][i];""")
    change('    area+=face182(i-W-1,i-W,i,cut->first)+face182(i-W-1,i,i-1,cut->second);',
           """    const Face379 *f=faces379+2*(i%(2*W));
    area+=face182(i-W-1,i-W,i,cut->first,f)+face182(i-W-1,i,i-1,cut->second,f+1);""")
    return src


def compile_cloth(room=room):
    path=room/'solver379.c'
    path.write_text(generate())
    return perf370.compile_cloth(room,perf372.panel,path)


def transform(source,binary):
    return perf377.transform(source,binary,room)


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
