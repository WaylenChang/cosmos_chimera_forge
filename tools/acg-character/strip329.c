// Release 326 strip291. Keep the JS operation order, including each normalization.
typedef struct { double x,y,z; } V;
static inline V add(V a,V b){return (V){a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V sub(V a,V b){return (V){a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V mul(V a,double k){return (V){a.x*k,a.y*k,a.z*k};}
static inline double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline double length(V a){return __builtin_sqrt(dot(a,a));}
static inline V unit(V a){double l=length(a);return mul(a,l?1/l:1);}
static inline V resize(V a,double k){return mul(unit(a),k);}
#define MAX 8192
typedef struct {V pos,prev;double pitch,len;} Point;
static Point row[MAX];
static V axis[MAX],shift[MAX],left[MAX],right[MAX];
static double sums[2*MAX+1],inv[MAX],lambda[MAX],off[MAX];
int capacity(void){return MAX;}
Point *buffer(void){return row;}
static int next(int i,int n){return i+1==n?0:i+1;}
static void move(int i,V s){
    Point *p=row+i;
    p->pos=add(resize(add(sub(p->pos,p->prev),s),p->pitch),p->prev);
}
void solve(int count,int closed,int passes,double scale){
    if(count<1||count>MAX)__builtin_trap();
    int n=count-1;
    if(scale>0){
        for(int i=0;i<2*count;i++)sums[i+1]=sums[i]+row[(i+1)%count].len;
        for(int stride=16;stride>=2;stride/=2){
            if(stride>=count)continue;
            int stop=closed?count:count-stride;
            for(int pass=0;pass<4;pass++){
                for(int i=0;i<count;i++){
                    axis[i]=unit(sub(row[i].pos,row[i].prev));
                    shift[i]=(V){0,0,0};
                }
                for(int i=0;i<stop;i++){
                    int j=i+stride;
                    if(j>=count)j-=count;
                    double limit=sums[i+stride]-sums[i];
                    V d=sub(row[j].pos,row[i].pos);
                    double l=length(d);
                    if(l<=limit||l<1e-9)continue;
                    d=mul(d,1/l);
                    V a=add(d,mul(axis[i],-dot(axis[i],d)));
                    V b=add(d,mul(axis[j],-dot(axis[j],d)));
                    double step=.42*(l-limit)/(.15+dot(a,a)+dot(b,b));
                    shift[i]=add(shift[i],mul(a,step));
                    shift[j]=add(shift[j],mul(b,-step));
                }
                for(int i=0;i<count;i++){
                    V s=shift[i];
                    if(dot(s,s)<1e-20)continue;
                    double l=length(s),limit=.2*row[i].pitch;
                    move(i,mul(mul(mul(s,1/l),limit<l?limit:l),scale));
                }
            }
        }
    }
    for(int pass=0;pass<passes;pass++){
        int start=closed?(pass*37)%count:0;
        double peak=0;
        for(int i=0;i<count;i++)axis[i]=unit(sub(row[i].pos,row[i].prev));
        for(int r=0,i=start;r<n;r++,i=next(i,count)){
            int j=next(i,count);
            V d=sub(row[j].pos,row[i].pos);
            double l=length(d);
            d=mul(d,1/(l+1e-12));
            V a=left[r]=add(mul(d,-1),mul(axis[i],dot(axis[i],d)));
            V b=right[r]=add(d,mul(axis[j],-dot(axis[j],d)));
            double error=row[j].len-l;
            if(__builtin_fabs(error)>peak)peak=__builtin_fabs(error);
            double diagonal=dot(a,a)+dot(b,b)+.15;
            off[r]=r?dot(a,right[r-1]):0;
            inv[r]=1/(diagonal-(r?off[r]*off[r]*inv[r-1]:0));
            lambda[r]=(error-(r?off[r]*lambda[r-1]:0))*inv[r];
        }
        if(peak<.00001)break;
#ifdef FUSED386
        // The open chain starts at 'start' even for a closed strip. Its right
        // endpoint has no other contributions after this back substitution.
        V carry={0,0,0},zero={0,0,0};
        for(int r=n-1;r>=0;r--){
            int i=start+r;
            if(i>=count)i-=count;
            int j=next(i,count);
            if(r<n-1)lambda[r]-=off[r+1]*inv[r]*lambda[r+1];
            V step=mul(add(carry,mul(right[r],lambda[r])),.76);
            carry=add(zero,mul(left[r],lambda[r]));
            double pitch=row[j].pitch;
            if(dot(step,step)>.09*pitch*pitch)step=resize(step,.3*pitch);
            move(j,step);
        }
        V step=mul(carry,.76);
        double pitch=row[start].pitch;
        if(dot(step,step)>.09*pitch*pitch)step=resize(step,.3*pitch);
        move(start,step);
#else
        for(int i=0;i<count;i++)shift[i]=(V){0,0,0};
        for(int r=n-1;r>=0;r--){
            int i=start+r;
            if(i>=count)i-=count;
            int j=next(i,count);
            if(r<n-1)lambda[r]-=off[r+1]*inv[r]*lambda[r+1];
            shift[i]=add(shift[i],mul(left[r],lambda[r]));
            shift[j]=add(shift[j],mul(right[r],lambda[r]));
        }
        for(int i=0;i<count;i++){
            V s=mul(shift[i],.76);
            double pitch=row[i].pitch;
            if(dot(s,s)>.09*pitch*pitch)s=resize(s,.3*pitch);
            move(i,s);
        }
#endif
    }
}
