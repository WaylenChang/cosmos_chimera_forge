// The seam lies inside the inflated arm proxy. Carry its local allowance
// into the first bend instead of projecting the next yarn to full padding.
static void shoulder428(void){
 // A buried anchor has no safe radial direction for fitting a closer arc.
 // Fade back to the existing contact solution within the arm core.
 V axis428=unit(sub(joints[1],joints[0])),pin=sub(q[0],joints[0]);
 double fit=smooth(.020,.027,len(add(pin,axis428,-dot(pin,axis428))));
 if(fit<=0)return;
 V prior[2][23][21];
 if(fit<1)for(int f=0;f<2;f++)for(int r=0;r<23;r++)for(int c=1;c<21;c++)
  prior[f][r][c]=q[f*L+r*57+c];
 for(int f=0;f<2;f++)for(int r=0;r<23;r++){
  int i=f*L+r*57;
  V a=q[i],b=q[i+16],axis=sub(joints[1],joints[0]);
  V d=sub(a,joints[0]);
  double u=min(1,max(0,dot(d,axis)/max(1e-9,dot(axis,axis))));
  double inset=max(0,.073-len(add(d,axis,-u)));
  V tangent=sub(q[i+17],q[i+15]);
  double weight=1-smooth(14,23,r);
  for(int c=1;c<16;c++){
   double t=c/16.;
   // Quadratic shoulder roll with a common tangent at the free end.
   V curve=add(lerp416(a,b,t*(2-t)),tangent,-8*t*(1-t));
   V x=lerp416(q[i+c],curve,weight);
   arm(&x,0,.013-inset*weight*(1-smooth(0,10,c)));
   arm(&x,1,.013);
   q[i+c]=x;
  }
 }
 // Average across the joined front/back crown, never across the pins.
 for(int pass=0;pass<5;pass++)for(int c=1;c<21;c++){
  V line[13];
  for(int j=-6;j<=6;j++)line[j+6]=q[(j<0?L-57*j:57*j)+c];
  for(int j=-5;j<=5;j++){
   int i=(j<0?L-57*j:57*j)+c;
   double gain=.64*(1-smooth(1,6,j<0?-j:j))*(1-smooth(12,21,c));
   q[i]=lerp416(line[j+6],lerp416(line[j+5],line[j+7],.5),gain);
   arm(q+i,1,.013);
   if(!j)q[L+c]=q[i];
  }
 }
 if(fit<1)for(int f=0;f<2;f++)for(int r=0;r<23;r++)for(int c=1;c<21;c++){
  int i=f*L+r*57+c;
  q[i]=lerp416(prior[f][r][c],q[i],fit);
 }
 seam416();
 pin423();
}
