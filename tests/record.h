#define main sync_test
#include "sync.c"
#undef main
static FILE *movie,*audio;
static void capture(const void *p,unsigned w,unsigned h,size_t pitch){
    if(movie && p && frames>=140){
        assert(w==256 && h==224 && fmt==RETRO_PIXEL_FORMAT_RGB565);
        for(unsigned i=0;i<h;i++) fwrite((char*)p+i*pitch,2,w,movie);
    }
}
static size_t sound(const int16_t *d,size_t n){
    if(audio && frames>=140) fwrite(d,4,n,audio);
    return batch(d,n);
}
static int symbol(char *name){
    FILE *f=fopen("machine-awakening.sym","r");
    char line[256],label[128]; unsigned addr;
    assert(f);
    while(fgets(line,sizeof line,f))
        if(sscanf(line,"%x tccs_src/main.asm_%127s",&addr,label)==2 && !strcmp(label,name)){
            fclose(f);return addr-0x7e0000;
        }
    abort();
}
