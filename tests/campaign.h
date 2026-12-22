// One boot and one SRAM image. Only the original three rooms of each
// later world use boundary fixtures. Play all extensions via controller.
#include "mill.h"
#include "shaft.h"
#include "beatway.h"
#include "routes.h"
static void finishCampaign(unsigned char *ram){
    unsigned char *save=retro_get_memory_data(RETRO_MEMORY_SAVE_RAM);
    int room=symbol("room"),x=symbol("x"),cam=symbol("camera");
    for(int w=1;w<=7;w++){
        assert(save[2]==w && ram[room]==1+w*3);
        keys=0;
        for(int part=1;part<=2;part++){
            ram[x]=ram[cam]=0;
            ram[x+1]=ram[cam+1]=2;
            for(int j=0;j<35;j++)retro_run();
            assert(ram[room]==1+w*3+part);
        }
        ram[symbol("configured")]=1;ram[x]=174;ram[x+1]=1;
        ram[cam]=0;ram[cam+1]=1;
        for(int j=0;j<40;j++){keys=j==2?2:0;retro_run();}
        assert(ram[symbol("nodes")]==w+1);
        ram[symbol("puzzle")]=ram[symbol("volley")]=ram[symbol("recovery")]=0;
        ram[symbol("doorOpen")]=1;
        ram[x]=216;ram[x+1]=1;
        runWings(ram,w);
        fprintf(stderr,"w%d save%d bank%d nodes%d room%d\n",w,save[2],ram[symbol("bank")],ram[symbol("nodes")],ram[room]);
        assert(save[2]==w+1);
        if(w==1)crossMill(ram,1);
        if(w==2)crossShaft(ram,1);
        if(w==3)crossBeatway(ram,1);
    }
    assert(ram[room]==25);
    uint16_t sum=0x4d41;
    for(int i=0;i<67;i++)sum=sum*33+save[i];
    assert(sum==(save[67]+256*save[68]));
    retro_reset();
    for(int j=0;j<320;j++){keys=(j==180||j==230)?8:0;retro_run();}
    assert(save[2]==8 && ram[room]==22 && !ram[symbol("cinema")]);
    assert(!memcmp(save+3,ram+symbol("mix"),56));
    puts("PASS all campaign transitions and final SRAM");
}
