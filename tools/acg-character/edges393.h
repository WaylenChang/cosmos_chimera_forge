// Rebuild at each panel entry, before either ten-pass smoothing sweep.
// Pattern coordinates do not change during the two sweeps.
static double vertical393[MAX],horizontal393[MAX];
static void measure393(int n,int w){
    for(int i=w;i<n;i++){
        vertical393[i]=dist(pattern[i],pattern[i-w]);
        if(i%w)horizontal393[i]=dist(pattern[i],pattern[i-1]);
    }
}
static inline V neighbor393(V sum,V p,int j,double gain,double rest){
    V edge=sub(lining[j],p);
    double len=length(edge);
    if(len<1e-9)return sum;
    return add(sum,mul(edge,gain*(len-rest)/len));
}
static inline void point393(int n,int w,int i,int c,V *direction){
    if(gauge[i]<1e-8)return;
    V p=lining[i],a=unit(sub(p,outer[i])),d={0,0,0};
    // For a one-column piece the original side test rejects all four edges.
    if(w>1){
        d=neighbor393(d,p,i-w,.85,vertical393[i]);
        if(i+w<n)d=neighbor393(d,p,i+w,.85,vertical393[i+w]);
        if(c)d=neighbor393(d,p,i-1,.12,horizontal393[i]);
        if(c+1<w)d=neighbor393(d,p,i+1,.12,horizontal393[i+1]);
    }
    d=mul(add(d,mul(a,-dot(a,d))),.45);
    V adj=unit(add(mul(a,gauge[i]),d));
    if(dot(adj,direction[i])>.9)lining[i]=add(outer[i],mul(adj,gauge[i]));
}
static void smooth(int n,int w,V *direction){
    for(int pair=0;pair<5;pair++){
        for(int r=w;r<n;r+=w)for(int c=0;c<w;c++)point393(n,w,r+c,c,direction);
        for(int r=n-w;r>=w;r-=w)for(int c=w-1;c>=0;c--)point393(n,w,r+c,c,direction);
    }
}
