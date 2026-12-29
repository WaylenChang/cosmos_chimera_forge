"""Rebuild local binaries from the archived 414 kernels using the fitting toolchain."""
import math
from pathlib import Path
import subprocess

from stage414 import release

HERE=Path(__file__).resolve().parent

def compile_local():
    dest=release.BASE/'kernels415'
    dest.mkdir(exist_ok=True)
    zig=release.BASE/'zig97/ziglang/zig.exe'
    # All reachable components are finite garment distances in metres. The
    # roots cannot overflow at human scale. Keep the original angle function.
    contact=(HERE/'contact362.c').read_text()
    contact=contact[:contact.index('IMPORT362(hypot2)')]+"""
static double hypot2(double x,double y){return __builtin_sqrt(x*x+y*y);}
static double hypot3(double x,double y,double z){return __builtin_sqrt(x*x+y*y+z*z);}
"""+contact[contact.index('IMPORT362(angle)'):]
    # Keep all six spring projections. Apply normal contact on alternate passes.
    contact=contact.replace('if(gap)slide362', 'if(gap&&(pass&1))slide362')
    path=dest/'contact415.c'
    path.write_text(contact)
    subprocess.run([zig,'cc','-target','wasm32-freestanding','-nostdlib','-O3','-ffp-contract=off',
                    '-fno-builtin','-I',HERE,'-Wl,--no-entry,--export=waist351,--export=project362,--export=buffer362',
                    '-o',dest/'contact415.wasm',path],check=True)
    print(release.digest(dest/'contact415.wasm'))
    # Use the original quaternion and deformation equations. Keep trig within
    # the Wasm call for the known bounded inputs rather than per-vertex imports.
    batch=(HERE/'batch98.c').read_text()
    table=','.join(float.hex(math.tanh(i/32)) for i in range(321))
    functions="""
static double tanh98(double x){
 if(abs(x)>10)__builtin_trap();
 static const double ref[321]={TABLE};
 int i=(int)(abs(x)*32+.5);
 double t=abs(x)-i/32.,u=t*t;
 double r=t*(1+u*(-1./3+u*(2./15+u*(-17./315+u*(62./2835)))));
 double value=(ref[i]+r)/(1+ref[i]*r);
 return x<0?-value:value;
}
static double sin98(double x){
 // Quaternion interpolation takes the short arc, hence 0 <= x <= pi/2.
 double u=x*x;
 double r=1./51090942171709440000.;
 r=-1./121645100408832000.+u*r;
 r=1./355687428096000.+u*r;
 r=-1./1307674368000.+u*r;
 r=1./6227020800.+u*r;
 r=-1./39916800.+u*r;
 r=1./362880.+u*r;
 r=-1./5040.+u*r;
 r=1./120.+u*r;
 return x*(1+u*(-1./6+u*r));
}
""".replace('TABLE',table)
    batch=batch[:batch.index('__attribute__')]+functions+batch[batch.index('__attribute__',batch.index('double sin98')):]
    batch=batch.replace('double h=sqrt(s),angle=atan98(h,b.w),f=sin98(t*angle)/h;',"""
 static double previous=-1,angle=0;
 double h=sqrt(s);
 if(previous!=b.w){angle=atan98(h,b.w);previous=b.w;}
 double f=sin98(t*angle)/h;""")
    src=(HERE/'body103.c').read_text().replace('#include "batch101.c"',
        (HERE/'batch101.c').read_text().replace('#include "batch98.c"',batch))
    c=dest/'body415.c'
    c.write_text(src)
    flags='--no-entry,--import-memory,--shared-memory,--initial-memory=33554432,--max-memory=33554432,--export=__stack_pointer,--export=body103'
    subprocess.run([zig,'cc','-target','wasm32-freestanding','-nostdlib','-O3','-ffp-contract=off',
                    '-matomics','-mbulk-memory','-I',HERE,'-Wl,'+flags,'-o',dest/'body415.wasm',c],check=True)
    print(release.digest(dest/'body415.wasm'))
    compile_grid()

def compile_grid():
    dest=release.BASE/'kernels415'
    dest.mkdir(exist_ok=True)
    zig=release.BASE/'zig97/ziglang/zig.exe'
    source=(HERE/'batch98.c').read_text()
    source=source[source.index("static void fit("):source.index("void work(")]
    source=source.replace("pass<9","pass<4").replace("smooth(","ramp(")
    (dest/'fit415.h').write_text(source)

    subprocess.run([zig,'cc','-target','wasm32-freestanding','-nostdlib','-O3','-ffp-contract=off',
                    '-fno-builtin','-Wl,--no-entry,--export=silk415,--export=waist415,--export=ptr415,--export=fit415,--export=normal415','-I',dest,
                    '-o',dest/'grid415.wasm',HERE/'grid415.c'],check=True)
    print(release.digest(dest/'grid415.wasm'))

if __name__=='__main__':
    compile_local()
