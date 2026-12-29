// Preserve the six ordered Gauss-Seidel passes. JS updates the moving
// supports between passes and owns all history and contact impulses.
#include "unfold347.c"
typedef struct {int a,b;double rest,gain;} Edge351;
static Edge351 edges351[4096];
static V nodes351[512];
void *waist351(int key){return key?(void *)edges351:(void *)nodes351;}
void project351(int count,int fixed,int total,int reverse){
    if(count<0||count>4096||total<1||total>512||fixed<0||fixed>total)__builtin_trap();
    for(int j=0;j<count;j++){
        Edge351 e=edges351[reverse?count-1-j:j];
        if((unsigned)e.a>=(unsigned)total||(unsigned)e.b>=(unsigned)total)__builtin_trap();
        V a=nodes351[e.a],b=nodes351[e.b],d=sub(b,a);
        double l=length(d);
        if(l<1e-9)continue;
        double amount=e.gain*(l-e.rest)/l;
        if(e.a>=fixed)nodes351[e.a]=add(a,mul(d,amount));
        if(e.b>=fixed)nodes351[e.b]=add(b,mul(d,-amount));
    }
}
