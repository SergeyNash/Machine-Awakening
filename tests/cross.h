// Controller only. Wait for the same phase regardless of door loading time.
// Never change RAM to skip a jump or to select a section.
static void crossTunnel(unsigned char *ram,int campaign){
    int mode=symbol("course"),cx=symbol("x"),room=symbol("room"),tick=symbol("tick");
    int recovery=symbol("recovery"),support=symbol("support"),done=symbol("clearTime");
    int ride=0,wait=0,seen=0,finish=0,started=0,failed=0;
    int fail=getenv("FAIL_AT")?atoi(getenv("FAIL_AT")):0;
    for(int n=0;n<2300;n++,frames++){
        int r=ram[room],x=ram[cx]+256*ram[cx+1],t=ram[tick],s=ram[support];
        if(!ram[mode] && finish)break;
        keys=0;
        if(!ram[mode] || r<4){retro_run();continue;}
        assert(ram[mode]==(campaign?2:1));
        if(ram[done]) finish=1;
        if(finish){retro_run();continue;}
        if(ram[recovery]){
            if(!fail || (failed && ram[recovery]==24)){
                fprintf(stderr,"unexpected hit: room %d x %d tick %d\n",r,x,t);
                abort();
            }
            assert(r==(fail<=3?4:fail<=6?5:6));
            if(!failed){
                static const int lo[]={0,95,215,360,26,182,350,112,310};
                static const int hi[]={0,145,265,410,154,282,449,244,425};
                assert(x>=lo[fail] && x<=hi[fail]);
                printf("Contact %d, x=%d, tick=%d\n",fail,x,t);
            }
            failed=1;
            wait=ride=started=0;
            retro_run();
            continue;
        }
        seen|=1<<(r-4);
        int target=failed?0:fail;
        keys=128;
        if(r==4){
            if(!started && t!=62)keys=0;
            else started=1;
            if((x==92 && target!=1)||(x==208 && target!=2))keys|=1;
            if(x==334 && t>28 && t<102 && target!=3)keys=0;
        }
        if(r==5){
            if(x==24 && t!=(target==4?46:0)) keys=0;
            if(x==176 && t!=140 && target!=5) keys=0;
            if(target==6 && x==366) keys=0;
        }
        if(r==6){
            if(x==94 && t!=145)keys=0;
            if(x==94 && t==145 && target!=7)keys|=1;
            if(s==3 && !ride){if(t<62)keys=0;else{keys|=1;ride=1;}}
            if(x>=276 && !wait){if(t!=138) keys=0;else wait=1;}
            if(x/2==139||x/2==167||x/2==198) keys|=1;
            if(target==8 && x==336) keys=0;
        }
        retro_run();
    }
    assert(finish && seen==7 && failed==!!fail);
    keys=0;
    for(int n=0;n<32;n++,frames++)retro_run();
    assert(!ram[mode] && ram[room]==(campaign?4:0));
}
