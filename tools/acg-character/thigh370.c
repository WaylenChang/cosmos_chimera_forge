// The selected body has 53,304 triangles with a dominant upper leg influence.
// Use a separate instance so sleeve workers keep their original capacity.
static double min(double a,double b){return a<b?a:b;}
static double max(double a,double b){return a>b?a:b;}
#define LIMIT365 65536
#include "arm365.c"
int limit370(void){return ARM365;}
