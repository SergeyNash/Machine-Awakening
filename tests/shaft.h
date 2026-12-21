static void crossShaft(unsigned char *ram,int campaign){
    int mode=symbol("course"),cx=symbol("x"),cy=symbol("y"),room=symbol("room");
    int recovery=symbol("recovery"),support=symbol("support"),done=symbol("clearTime");
    int rise=symbol("rise"),secret=symbol("secrets"),mark=symbol("marked");
    int reverse=!!getenv("REVERSE"),edge=5,returning=0,cam=symbol("camera"),prev=-1,oldRise=0;
    int low=!!getenv("LOW"),finish=0,back=0,max=0,failed=0,fail=!!getenv("FALL");
    for(int n=0;n<2000;n++,frames++){
        int r=ram[room],x=ram[cx]+256*ram[cx+1],s=ram[support],y=(ram[cy]+256*ram[cy+1])/8;
        keys=0;
        if(!ram[mode] && finish)break;
        if(!ram[mode] || r<4){retro_run();continue;}
        assert(ram[mode]==(campaign?6:5));
        if(ram[done]){
            assert(ram[secret]==(low?0:3) && ram[mark]==5);
            finish=1;
        }
        if(finish){retro_run();continue;}
        if(getenv("TRACE") && n%5==0)fprintf(stderr,"%d %d %d %d %d %d %d\n",frames,r,x,y,s,ram[secret],ram[rise]);
        if(ram[rise]>max)max=ram[rise];
        if(ram[recovery]){
            if(!fail || r!=6 || failed==2){fprintf(stderr,"hit %d %d %d\n",r,x,y);abort();}
            failed=1;retro_run();continue;
        }
        if(failed==1){assert(x==256 && ram[secret]==(low?0:3));failed=2;}
        keys=128;
        if(reverse){
            int scroll=(r-4)*512+(short)(ram[cam]+256*ram[cam+1]);
            if(prev>=0)assert(abs(scroll-prev)<=5 && abs(ram[rise]-oldRise)<=2);
            prev=scroll;oldRise=ram[rise];
            if(edge<=6 && r==edge && x==20)returning=1;
            if(returning && r==edge-1 && x==490){returning=0;edge++;}
            if(returning){keys=64;retro_run();continue;}
        }
        if(r==4 && !low){
            if(x==56||x==104||(x==152&&!back))keys|=1;
            if(x==200&&!back){keys=65;back=1;}
            if(back==1){if(x>152)keys=(x==200?65:64);else if(!s)keys=0;else back=2;}
            if(x==312)keys|=1;
        }
        if(r==4 && low && (x==104||x==192||x==320))keys|=1;
        if(r==5 && (x==56||x==104||x==152||x==200))keys|=1;
        if(r==6 && !low && (x==40||x==88||x==136||x==184||x==240))keys|=1;
        if(r==6 && low && (x==128||x==188||x==284||x==370))keys|=1;
        if(fail && !failed && r==6 && x>=284)keys=x==320?0:128;
        if(failed==2 && x==284)keys=129;
        if(failed==2 && x==370)keys=129;
        retro_run();
    }
    assert((!reverse || edge==7) && finish && max==32 && !!failed==fail);
    keys=0;
    for(int n=0;n<32;n++,frames++)retro_run();
    assert(!ram[mode] && ram[room]==(campaign?10:0));
}
