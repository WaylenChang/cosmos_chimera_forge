"""Recompile the exact 812F grid with reusable cut data and same-frame matrix sharing."""

from pathlib import Path
import base64
import subprocess
from motion801_perf import BIN as SOURCE, FITTING
from motion794_stage import once

HERE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[2] / "motion813" / "kernel"
GRID = ROOT / "grid813.wasm"


def generate():
    src = SOURCE.with_suffix(".c").read_text("utf8")
    # Inline the two specific headers. Remaining includes resolve to the original source tree.
    for name in ("drape427.h", "drape426.h"):
        src = once(src, '#include "' + name + '"', (HERE / name).read_text("utf8"))
    a = src.index("static void loft426")
    b = src.index("static double vertical801")
    c = src.index("static void diffuse419")
    src = src[:a] + src[b:c] + src[a:b] + src[c:]
    src = once(
        src,
        "static void dimensions801(void){",
        """static double spread813[L],pathWeight813[2*L],rise813[41],rowLimit813[41],rowBlend813[41],area813[2*L];
static void dimensions801(void){
 for(int r=0;r<=40;r++){
  rise813[r]=smooth(.45,1,(double)(r*57)/(L-57));
  rowLimit813[r]=.005+.029*smooth(5,27,r);
  rowBlend813[r]=smooth(0,4,r);
 }""",
    )
    src = once(
        src,
        "  station801[i]=span[i]/span[i+(40-r)*57];",
        """  station801[i]=span[i]/span[i+(40-r)*57];
  if(i<L)spread813[i]=len(sub(rest[i],rest[i+L]));
  int col=i%57;
  pathWeight813[i]=.85*smooth(0,10,col)+.86*(1-smooth(0,10,col))*smooth(.36,.68,station801[i]);""",
    )
    src = once(src, "cut=len(sub(rest[i],rest[i+L]));", "cut=spread813[i];")
    src = once(
        src,
        "double open=.5*len(sub(rest[i],rest[i+L]));",
        "double open=.5*spread813[i];",
    )
    src = once(
        src,
        "double t=height[i]/max(1e-8,height[i]+height[i+57]);",
        "double t=vertical801[i];",
    )
    src = once(src, "double t=span[i]/span[end+f*L];", "double t=station801[i];")
    src = once(
        src,
        "double weight=.85*smooth(0,10,c)+.86*(1-smooth(0,10,c))*smooth(.36,.68,t);",
        "double weight=pathWeight813[i];",
    )
    src = once(src, "double u=(double)(i-a)/(L-57);", "int r=(i-a)/57;")
    src = once(src, "slide*smooth(.45,1,u)", "slide*rise813[r]")
    src = once(
        src, "double limit=.005+.029*smooth(5,27,r);", "double limit=rowLimit813[r];"
    )
    src = once(
        src, "smooth(0,.028,away)*smooth(0,4,r)", "smooth(0,.028,away)*rowBlend813[r]"
    )
    # along420 is populated during the first weave pass, after dimensions801.
    src = once(
        src,
        "double across=sqrt(max(0,width[i]*width[i]-cut*cut));",
        "double across=area813[i];",
    )
    src = once(
        src,
        " finish426();opening427",
        """ if(init)for(int i=0;i<2*L;i++)area813[i]=sqrt(max(0,width[i]*width[i]-along420[i]*along420[i]));
 finish426();opening427""",
    )
    src = once(
        src,
        " V d=sub(joints[k+1],joints[k]),v=sub(p,joints[k]);\n double t=max(0,min(1,dot(v,d)/max(1e-9,dot(d,d))));",
        " V d=shaft801[k],v=sub(p,joints[k]);\n double t=max(0,min(1,dot(v,d)/lengthSq801[k]));",
    )
    # A pair of skin vertices can share the same weighted frame and inverse.
    # Compare the full set of four stations and weights. The positions are always distinct.
    src = once(
        src,
        "static V transform(int index,int i){",
        """static inline int shared813(const Skin *s,const Skin *t){
 for(int j=0;j<4;j++)if(s->id[j]!=t->id[j]||s->w[j]!=t->w[j])return 0;
 return 1;
}
static inline V apply813(Frame m,int index,int i){
 P p=points[index];
 return original[i]=add(add(add(m.t,m.x,p.x),m.y,p.y),m.z,p.z);
}
static inline __attribute__((always_inline)) V weighted813(int index,int i,Frame *frame){""",
    )
    src = once(
        src,
        """ inverse[i]=(Inverse){a,b,c,1/det};
 P p=points[index];
 return original[i]=add(add(add(m.t,m.x,p.x),m.y,p.y),m.z,p.z);""",
        """ inverse[i]=(Inverse){a,b,c,1/det};
 *frame=m;
 return apply813(m,index,i);
}
static inline V transform(int index,int i){
 Frame t;
 return weighted813(index,i,&t);""",
    )
    k = src.index("void waist419(")
    src = src[:k] + once(
        src[k:],
        """  q[i]=transform(start+i,i);
  transform(start+n+i,n+i);""",
        """  Frame m;
  q[i]=weighted813(start+i,i,&m);
  if(shared813(skin+start+i,skin+start+n+i)){
   inverse[n+i]=inverse[i];
   apply813(m,start+n+i,n+i);
  }else transform(start+n+i,n+i);""",
    )
    # Length and order of all material passes are unchanged.
    return src


def compile_grid():
    ROOT.mkdir(exist_ok=True, parents=True)
    path = GRID.with_suffix(".c")
    path.write_text(generate(), "utf8")
    subprocess.run(
        [
            FITTING / "zig97/ziglang/zig.exe",
            "cc",
            "-target",
            "wasm32-freestanding",
            "-nostdlib",
            "-O3",
            "-msimd128",
            "-ffp-contract=off",
            "-fno-builtin",
            "-g0",
            "-I",
            FITTING / "kernels415",
            "-I",
            HERE,
            "-Wl,--no-entry,--export=silk419,--export=inward419,--export=waist419,--export=ptr415,--export=fit415,--export=normal415",
            "-o",
            GRID,
            path,
        ],
        check=True,
    )


def patch_grid(js):
    old, new = [base64.b64encode(k.read_bytes()).decode() for k in (SOURCE, GRID)]
    assert js.count(old) == 3
    return js.replace(old, new)


if __name__ == "__main__":
    compile_grid()
    print(GRID, GRID.stat().st_size)
