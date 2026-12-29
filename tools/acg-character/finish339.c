// Complete one independent panel between the shared ring and thigh contact.
#include "shell333.c"
static V cut339[MAX],steps339[MAX];
static double pitch339[MAX],outerWidth339[MAX],innerWidth339[MAX];
static int bad339[NF];
static void limit339(int n,int w,int paired){
    steps339[0]=(V){0,0,0};
    for(int r=0;r<n;r+=w){
        V sum={0,0,0};
        for(int j=1;j<w;j++){
            int i=r+j;
            double a=outerWidth339[i],h=innerWidth339[i];
            V u=sub(outer[i],outer[i-1]),v=paired?sub(lining[i],lining[i-1]):u;
            V d={0,0,0};
            for(int k=0;k<6;k++){
                double l=length(u);
                if(l>a){
                    double z=a/l-1;
                    d=add(d,mul(u,z));v=add(v,mul(u,z));u=mul(u,1+z);
                }
                if(!paired||length(v)<=h)break;
                double z=h/length(v)-1;
                d=add(d,mul(v,z));u=add(u,mul(v,z));v=mul(v,1+z);
            }
            steps339[j]=add(steps339[j-1],d);
            sum=add(sum,steps339[j]);
        }
        sum=mul(sum,1.0/w);
        for(int j=0;j<w;j++){
            V d=sub(steps339[j],sum);
            outer[r+j]=add(outer[r+j],d);
            if(paired)lining[r+j]=add(lining[r+j],d);
        }
    }
}
static void balance339(int n,int w){
    for(int i=1;i<n;i++)if(i%w){
        outerWidth339[i]=dist(cut339[i],cut339[i-1]);
        innerWidth339[i]=dist(pattern[i],pattern[i-1]);
    }
    for(int pass=0;pass<12;pass++){
        limit339(n,w,0);
        for(int k=w;k<n;k++){
            int i=pass%2?k:n-1-k+w;
            V d=sub(outer[i],outer[i-w]);
            double l=length(d);
            if(l<1e-10)continue;
            d=mul(d,(pitch339[i]/l-1)*(i<2*w?1:.5));
            outer[i]=add(outer[i],d);
            if(i>=2*w)outer[i-w]=sub(outer[i-w],d);
        }
    }
    limit339(n,w,0);
}
static double area339(int f){
    return tri[f].sign*dot(normal[f],face(lining,tri[f]));
}
// Preserve the fan traversal used when the index buffer was mounted.
// Repeated neighbours impose the same guard, so revisit them in-place.
static double before339[NF],height339[NF];
static void repair339(int n,int w){
    int count=0;
    for(int i=0;i<n;i++)for(int r=ends[i];r<ends[i+1];r++){
        int f=ids[r];
        if(tri[f].i==i&&area339(f)<0)bad339[count++]=f;
    }
    for(int pass=0;pass<8;pass++)for(int h=0;h<count;h++){
        int f=bad339[h];
        double prior=area339(f);
        if(prior>=0)continue;
        int vertices[3]={tri[f].i,tri[f].j,tri[f].k};
        V saved[3],gradients[3];
        double denom=0;
        for(int r=0;r<3;r++){
            int i=vertices[r],j=vertices[(r+1)%3],k=vertices[(r+2)%3];
            saved[r]=lining[i];
            if(i<w||gauge[i]<1e-9){gradients[r]=(V){0,0,0};continue;}
            V g=mul(cross(sub(lining[j],lining[k]),normal[f]),tri[f].sign);
            V u=unit(sub(lining[i],outer[i]));
            g=add(g,mul(u,-dot(g,u)));
            gradients[r]=g;denom+=dot(g,g);
            for(int m=ends[i];m<ends[i+1];m++){
                int t=ids[m];
                before339[t]=area339(t);height339[t]=zvalue(t);
            }
        }
        if(denom<1e-16)continue;
        int accepted=0;
        for(double step=1.12;step>.01;step*=.5){
            for(int r=0;r<3;r++){
                int i=vertices[r];
                if(dot(gradients[r],gradients[r])==0)continue;
                V axis=add(sub(saved[r],outer[i]),mul(gradients[r],-prior*step/denom));
                lining[i]=add(resize(axis,gauge[i]),outer[i]);
            }
            if(area339(f)<=prior+1e-13)continue;
            accepted=1;
            for(int r=0;r<3&&accepted;r++){
                int i=vertices[r];
                if(i<w||gauge[i]<1e-9)continue;
                for(int m=ends[i];m<ends[i+1];m++){
                    int t=ids[m];
                    if(area339(t)<min(0,before339[t])-1e-14||zvalue(t)<min(0,height339[t])-1e-10){
                        accepted=0;break;
                    }
                }
            }
            if(accepted)break;
        }
        if(!accepted)for(int r=0;r<3;r++)lining[vertices[r]]=saved[r];
    }
}
static double width339(int i,int l,int r){
    return sq(errorAt(i,l))+sq(errorAt(i,r));
}
static void tighten339(int n,int w,int faces){
    for(int i=0;i<w;i++)warp[i]=0;
    for(int i=w;i<n;i++)warp[i%w]+=errorAt(i,i-w);
    int needed=0;
    for(int i=0;i<w;i++)if(absd(warp[i])>.0001)needed=1;
    if(!needed)return;
    for(int f=0;f<faces;f++)mask[f]=-1;
    for(int i=0;i<n;i++)reference[i]=unit(sub(lining[i],outer[i]));
    for(int pass=0;pass<8;pass++)for(int j=w;j<n;j++){
        int i=pass%2?n+w-1-j:j,c=i%w;
        double res=warp[c];
        if(absd(res)<.00005||gauge[i]<1e-8)continue;
        int up=i-w,down=i+w<n?i+w:i,l=c?i-1:i,r=c<w-1?i+1:i;
        double original=span(i,up,down);
        V old=lining[i],best=old,norm=unit(sub(old,outer[i]));
        V axis=add(unit(sub(old,lining[up])),unit(sub(old,lining[down])));
        axis=add(axis,mul(norm,-dot(norm,axis)));
        if(dot(axis,axis)<1e-12)continue;
        axis=mul(unit(axis),res>0?-1:1);
        V side=cross(norm,axis);
        valid(i,1);
        double cost=res*res+.04*width339(i,l,r),remain=res;
        const double steps[]={.36,.12,.04,.012};
        const int angles[]={0,1,-1};
        for(int a=0;a<4;a++)for(int b=0;b<3;b++){
            double h=steps[a],angle=angles[b];
            V p=unit(add(add(norm,mul(axis,angle?h*.54:h)),mul(side,h*angle*.84)));
            if(dot(p,reference[i])<.7)continue;
            lining[i]=add(mul(p,gauge[i]),outer[i]);
            double next=res+span(i,up,down)-original;
            if(absd(next)>=absd(remain)-1e-9)continue;
            V delta=sub(lining[i],old);
            double score=next*next+.04*width339(i,l,r)+.01*dot(delta,delta);
            if(score>=cost-1e-13||!valid(i,0))continue;
            best=lining[i];cost=score;remain=next;
        }
        lining[i]=best;warp[c]=remain;
        for(int h=ends[i];h<ends[i+1];h++)mask[ids[h]]=-1;
    }
}
void *extra339(int k){
    if(k==0)return cut339;
    if(k==1)return pitch339;
    __builtin_trap();
}
void finish339(int n,int w,int faces,int give){
    if(n<1||n>MAX||w<1||n%w||faces<0||faces>NF)__builtin_trap();
    if(!give)balance339(n,w);
    for(int i=0;i<n;i++)lining[i]=add(outer[i],mul(guide[i],gauge[i]));
    panel(n,w,faces);
    repair339(n,w);
    tighten339(n,w,faces);
    if(!give)limit339(n,w,1);
}
