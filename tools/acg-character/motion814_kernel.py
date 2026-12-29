"""Hoist cut-only work out of the live solver. Keep its evaluation order and precision."""

import base64
from unittest.mock import patch
import motion813_kernel as previous
from motion807_stage import once

original = previous.generate
ROOT = previous.ROOT.parents[1] / "motion814" / "kernel"
GRID = ROOT / "grid814.wasm"


def generate():
    s = previous.GRID.with_suffix(".c").read_text("utf8")
    assert s == original()
    s = once(
        s, '#include "drape425.h"', (previous.HERE / "drape425.h").read_text("utf8")
    )
    s = once(
        s, '#include "drape424.h"', (previous.HERE / "drape424.h").read_text("utf8")
    )
    # Values are per-instance. The cut is immutable until the next init.
    s = once(
        s,
        '#include "soft423.h"',
        """#include "soft423.h"
static double gain814[L],target814[L],loft814[L],soft814[L],along814[2*L],clamp814[2*L];
static double crown814[33][26],blend814[57],slide814[57],arc814[57],width814[57];
static void cut814(void){
 for(int c=0;c<57;c++){
  blend814[c]=smooth(0,16,c);
  slide814[c]=smooth(18,40,c);
  arc814[c]=smooth(18,49,c);
  width814[c]=smooth(18,46,c);
  for(int r=0;r<41;r++){
   int i=r*57+c;
   if(c<26&&r<33)crown814[r][c]=(1-smooth(15,33,r))*(1-smooth(0,26,c));
   gain814[i]=.62*smooth(.10,.28,span[i])*smooth(0,30,c);
   if(r>=10&&c>0)target814[i]=.88*span[i]/span[L-57+c];
   loft814[i]=smooth(16,32,c)*smooth(8,20,r);
   soft814[i]=1-(1-smooth(0,4,c))*(1-smooth(15,19,r));
   for(int j=i;j<=i+L;j+=L){
    along814[j]=span[j+(r<40?57:0)]-span[j-(r>0?57:0)];
    clamp814[j]=1.24*width[j];
   }
  }
 }
}""",
    )
    for before, after in [
        ("if(init)dimensions801();", "if(init){dimensions801();cut814();}"),
        ("delta,strength*(1-smooth(0,26,c))", "delta,crown814[r][c]"),
        ("double gain=.62*smooth(.10,.28,span[i])*weight;", "double gain=gain814[i];"),
        (
            "add(guide[i],drift,.88*span[i]/span[L-57+c])",
            "add(guide[i],drift,target814[i])",
        ),
        ("double w=smooth(16,32,c)*smooth(8,20,r);", "double w=loft814[i];"),
        ("double ratio=(span[i+hi]-span[i-lo])/l;", "double ratio=along814[i]/l;"),
        ("copy[0],sum,smooth(0,16,c)", "copy[0],sum,blend814[c]"),
        (
            "rowBlend813[r]*(1-(1-smooth(0,4,i%57))*(1-smooth(15,19,r)))",
            "rowBlend813[r]*soft814[i%L]",
        ),
        ("double blend=smooth(18,49,c);", "double blend=arc814[c];"),
        ("max(-.086,err))*smooth(18,40,c)", "max(-.086,err))*slide814[c]"),
        (".21*smooth(18,46,c)*smooth(15,36,r)", ".21*width814[c]*smooth(15,36,r)"),
        (
            "static void bridge425(",
            "static inline __attribute__((always_inline)) void bridge425(",
        ),
        (
            "static void edge(",
            "static inline __attribute__((always_inline)) void edge(",
        ),
        (
            "static void strip(",
            "static inline __attribute__((always_inline)) void strip(",
        ),
        (
            "maxLength=give*width[offset+i]",
            "maxLength=(give==1.24&&offset==0&&i<2*L)?clamp814[i]:give*width[offset+i]",
        ),
    ]:
        s = once(s, before, after)
    s = once(
        s,
        "static inline __attribute__((always_inline)) void strip(",
        "static double clamp814[2*L];\nstatic inline __attribute__((always_inline)) void strip(",
    )
    return s.replace(",clamp814[2*L];", ";")


def install(js):
    old, new = [
        base64.b64encode(p.read_bytes()).decode() for p in (previous.GRID, GRID)
    ]
    assert js.count(old) == 3
    return js.replace(old, new)


if __name__ == "__main__":
    source = generate()
    with patch.multiple(previous, ROOT=ROOT, GRID=GRID, generate=lambda: source):
        previous.compile_grid()
    print(GRID, GRID.stat().st_size)
