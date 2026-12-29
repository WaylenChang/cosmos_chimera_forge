// Within shell(), only directions can change. A failed search remains final
// until its center or a neighbor changes. Shared seams are visited only
// after both interiors, always via face 0. They start pending independently.
static unsigned char pending390[2][W*H];
static unsigned skips390;
unsigned skipped390(void){return skips390;}
static void reset390(int n){
    for(int f=0;f<2;f++)for(int i=0;i<n;i++)pending390[f][i]=1;
}
static void mark390(int f,int i){
    pending390[f][i]=1;
    for(int j=0;j<6;j++){
        int k=i-ring[j];
        if((unsigned)k<W*H)pending390[f][k]=1;
    }
}
