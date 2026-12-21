static void crossMill(unsigned char *ram,int campaign){
    int mode=symbol("course"),cx=symbol("x"),cy=symbol("y"),room=symbol("room"),tick=symbol("tick");
    int recovery=symbol("recovery"),support=symbol("support"),done=symbol("clearTime");
    int rides=0,finish=0,cycle=0;
    int fail=getenv("MILL_FAIL")?atoi(getenv("MILL_FAIL")):0, failed=0;
    for(int n=0;n<3500;n++,frames++){
        int r=ram[room],x=ram[cx]+256*ram[cx+1],t=ram[tick],s=ram[support];
        keys=0;
        if(!ram[mode] && finish)break;
        if(!ram[mode] || r<4){retro_run();continue;}
        assert(ram[mode]==(campaign?4:3));
        if(ram[done]) finish=1;
        if(finish){retro_run();continue;}
        int y=(ram[cy]+256*ram[cy+1])/8;
        if(getenv("TRACE") && n%5==0)fprintf(stderr,"%d %d %d %d %d %d\n",frames,r,x,y,t,s);
        if(ram[recovery]){
            if(ram[recovery]==24){
                assert(fail && !failed);
                assert(r==(fail==4?5:4));
                if(fail==1)assert(x>50 && x<80);
                if(fail==2)assert(x>=125 && x<280);
                if(fail>=3)assert(x>350 && x<400);
                printf("Contact %d x=%d tick=%d\n",fail,x,t);
                failed=1;
                cycle=0;
            }
            retro_run();
            continue;
        }
        int target=failed?0:fail;
        keys=128;
        if(r==4 && x==40 && target!=1)keys|=1;
        if(r==4 && x==104){if(t!=116)keys=0;else keys|=1;}
        if(r==4 && x==128 && !s)keys=0;
        if(r==4 && s==2){rides|=1;if(t<70)keys=0;}
        if(r==5 && x==110){if(t)keys=0;else keys|=1;}
        if(r==5 && s==3)rides|=2;
        if(r<6 && x==332){
            if(t==40)cycle=r;
            if(t!=110 || cycle!=r)keys=0;
        }
        if(r==6 && x==96){if(t!=122)keys=0;else keys|=1;}
        if(r==6 && x==136 && !s)keys=0;
        if(r==6 && s==2){rides|=4;if(t<65 || t>80)keys=0;else keys|=1;}
        if(r==6 && x>320 && y<88)rides|=8;
        if(target==2 && x>=104)keys=128;
        if(((target==3 && r==4)||(target==4 && r==5)) && x==332 && t==40)keys=128;
        retro_run();
    }
    assert(finish && rides==15 && failed==!!fail);
    keys=0;
    for(int n=0;n<32;n++,frames++)retro_run();
    assert(!ram[mode] && ram[room]==(campaign?7:0));
}
