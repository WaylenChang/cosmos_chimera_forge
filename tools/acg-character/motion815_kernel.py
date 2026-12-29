"""815B. Traverse independent sleeve columns contiguously, retaining per-column order."""

from unittest.mock import patch
import base64
import motion813_kernel as compiler
import motion814_kernel as source
from motion807_stage import once

ROOT = source.ROOT.parents[1] / "motion815/kernel"
GRID = ROOT / "grid815.wasm"


def generate():
    s = source.GRID.with_suffix(".c").read_text("utf8")
    assert s == source.generate()
    # Horizontal neighbours are independent in balance. Accumulate each
    # column from the same row as before. Capture endpoints before any edit.
    start = s.index("static void balance419(void)")
    end = s.index("static void contact419(void){", start)
    s = (
        s[:start]
        + """static void balance419(void){
 double lengths[2][57]={{0}},gain[57],adjust[2][57];
 V start[57],end[57],root[57];
 for(int f=0;f<2;f++)for(int r=1;r<=40;r++){
  int row=f*L+57*r;
  for(int c=0;c<57;c++){
   int i=row+c;
   lengths[f][c]+=len(sub(q[i],q[i-57]));
  }
 }
 for(int c=0;c<57;c++){
  int tip=L-57+c;
  gain[c]=(span[tip]+span[tip+L])/max(.001,lengths[0][c]+lengths[1][c])-1;
  start[c]=q[c];end[c]=q[tip];root[c]=lerp416(start[c],end[c],.31);
  for(int f=0;f<2;f++){
   double correction=span[tip+f*L]/max(.001,lengths[f][c])-1;
   adjust[f][c]=min(.072,max(-.072,1.55*(correction-gain[c])));
  }
 }
 for(int f=0;f<2;f++)for(int r=0;r<=40;r++){
  int row=f*L+57*r;
  for(int c=0;c<57;c++){
   int i=row+c;
   V d=sub(q[i],lerp416(start[c],end[c],station801[i]));
   q[i]=add(add(q[i],sub(q[i],root[c]),gain[c]),d,adjust[f][c]);
  }
 }
}
"""
        + s[end:]
    )
    s = once(
        s,
        """  for(int j=0;j<2*L;j++){
   int i=pass%2?2*L-j-1:j;
   if(i%L>=57)edge(q+i-57,q+i,height[i],1.18,i%L<114);
  }""",
        """  for(int wall=0;wall<2;wall++){
   int a=(pass%2?1-wall:wall)*L;
   if(pass%2){
    for(int i=a+L-1;i>=a+114;i--)edge(q+i-57,q+i,height[i],1.18,0);
    for(int i=a+113;i>=a+57;i--)edge(q+i-57,q+i,height[i],1.18,1);
   }else{
    for(int i=a+57;i<a+114;i++)edge(q+i-57,q+i,height[i],1.18,1);
    for(int i=a+114;i<a+L;i++)edge(q+i-57,q+i,height[i],1.18,0);
   }
  }""",
    )
    s = once(
        s,
        """static void diffuse419(void){
 for(int i=0;i<2*L;i++){
  int c=i%57,r=(i%L)/57;""",
        """static void diffuse419(void){
 for(int row=0;row<82;row++)for(int c=0;c<57;c++){
  int i=row*57+c,r=row%41;""",
    )
    s = once(
        s,
        "static int nearArm424(",
        "static inline __attribute__((always_inline)) int nearArm424(",
    )
    s = once(
        s,
        "static void resolve425(",
        "static __attribute__((noinline)) void resolve425(",
    )
    return s


def install(js):
    before, after = [
        base64.b64encode(p.read_bytes()).decode() for p in (source.GRID, GRID)
    ]
    assert js.count(before) == 3
    return js.replace(before, after)


if __name__ == "__main__":
    body = generate()
    with patch.multiple(compiler, ROOT=ROOT, GRID=GRID, generate=lambda: body):
        compiler.compile_grid()
    print(GRID, GRID.stat().st_size)
