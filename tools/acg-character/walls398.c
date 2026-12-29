#include "surface392.c"
// Shell interiors read just their own face. The seam solve still needs both.
__attribute__((export_name("interior398")))
void interior398(int n,int f,int sign,int passes,double bound,int finish,int exact){
    if(n<2*W||n>W*H||n%W||(unsigned)f>1)__builtin_trap();
    inward[f]=sign;
    for(int pass=0;pass<passes;pass++)
        for(int i=W;i<n-W;i++)update333(pass%2?n-1-i:i,f,0,bound,finish,exact);
}
