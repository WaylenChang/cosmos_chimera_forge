#include "ring355.c"
// Only the preconditioner and membrane relaxation separate by connected
// component. The last sweeps share a global peak and the original order.
int partial360(int count,int n,int passes){return coupledRows355(count,n,passes,1);}
void finish360(int count,int n){ordered332(count,n,0);}
