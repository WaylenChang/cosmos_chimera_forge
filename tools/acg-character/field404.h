#include <wasm_simd128.h>

// Each adjacent pair is updated in binary64. Round once to the same
// field storage after each sample, before processing the next point.
static void rows404(float *field,int l,int top,int bottom,double u,double v,double r){
 v128_t xx[4];
 for(int j=0;j<4;j++){
  v128_t x=wasm_f64x2_make(l+2*j-u,l+2*j+1-u);
  xx[j]=wasm_f64x2_mul(x,x);
 }
 const v128_t rate=wasm_f64x2_splat(.00125),radius=wasm_f64x2_splat(r);
 for(int row=top;row<=bottom;row++){
  const double y=row-v;
  v128_t yy=wasm_f64x2_splat(y*y);
  for(int j=0;j<4;j++){
   float *dst=field+80*row+l+2*j;
   v128_t old=wasm_f64x2_promote_low_f32x4(wasm_v128_load64_zero(dst));
   v128_t val=wasm_f64x2_sub(radius,wasm_f64x2_mul(rate,wasm_f64x2_add(xx[j],yy)));
   v128_t high=wasm_v128_bitselect(val,old,wasm_f64x2_gt(val,old));
   wasm_v128_store64_lane(dst,wasm_f32x4_demote_f64x2_zero(high),0);
  }
 }
}
