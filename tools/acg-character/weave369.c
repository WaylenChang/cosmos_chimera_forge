#include "weave342.c"
// The shared hem owns both panels until it returns. solve182 reads only
// the selected panel, its pattern and pitch, plus private scratch.
__attribute__((export_name("hem369"))) void hem369(int mode){hem189(mode&1);}
__attribute__((export_name("panel369"))) void panel369(int f,int mode){
 if(f<0||f>1)__builtin_trap();
 side=f;
 solve182(mode&2);
 side=2;
}
