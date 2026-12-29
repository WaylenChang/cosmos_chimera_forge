#include "surface392.c"

// Keep the same determinant, accumulation and inverse order as frames357.
void pack400(int n){
    if(n<1||n>4096)__builtin_trap();
    for(int i=0;i<n;i++)
        for(int j=0;j<9;j++)inv384[i][j]=frames354[i].inverse[j];
}
