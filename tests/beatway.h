static void crossBeatway(unsigned char *ram,int campaign){
    int mode=symbol("course"),cx=symbol("x"),cy=symbol("y"),room=symbol("room");
    int recovery=symbol("recovery"),support=symbol("support"),done=symbol("clearTime");
    int sub=symbol("frameInBeat"),beat=symbol("pulse"),tempo=symbol("period"),wall=symbol("strikes");
    int finish=0,seen=0;
    int prev=-1,oldp=0,oldlen=0,miss=0,failed=0;
    int fail=getenv("FAIL_BEAT")?atoi(getenv("FAIL_BEAT")):0;
    for(int n=0;n<2400;n++,frames++){
        int r=ram[room],x=ram[cx]+256*ram[cx+1],s=ram[support],y=(ram[cy]+256*ram[cy+1])/8;
        keys=0;
        if(!ram[mode] && finish)break;
        if(!ram[mode] || r<4){retro_run();continue;}
        assert(ram[mode]==(campaign?8:7));
        if(ram[done]) finish=1;
        if(finish){retro_run();continue;}
        int f=ram[sub],p=ram[beat]&3,t=p*26+f;
        if(getenv("TRACE") && n%5==0)fprintf(stderr,"%d %d %d %d %d %d %d %d\n",frames,r,x,y,s,t,ram[tempo],ram[wall]);
        if(ram[recovery]){
            if(ram[recovery]==24){
                fprintf(stderr,"contact %d %d %d %d\n",r,x,y,t);
                assert(fail && !failed && r==(fail<=2?4:fail==3?5:6));
                if(fail==1)assert(x<256);
                if(fail==2)assert(x>300);
                if(fail==3)assert(x>=102 && x<=124);
                if(fail==4)assert(x==92);
                failed=1;
            }
            prev=-1;retro_run();continue;
        }
        if(prev>=0 && oldlen && !(x==24 && f==25 && prev==25)){
            if(f!=(prev+1)%oldlen)fprintf(stderr,"clock %d %d %d %d %d %d\n",frames,r,x,f,prev,oldlen);assert(f==(prev+1)%oldlen);
            assert(p==((oldp+(!f))&3));
            if(f)assert(ram[tempo]==oldlen);
        }
        prev=f;oldp=p;oldlen=ram[tempo];
        int target=failed?0:fail;
        keys=128;
        if(r==4){
            if(x==92 && target!=1)keys=t==88?129:0;
            if(x==156)keys=t==32?129:0;
            if(x==220)keys=129;
            if(x==292 && t!=20)keys=0;
            if(x==322 && target!=2)keys=129;
            if(s && y==168)seen|=x<180?1:2;
        }
        if(r==5){
            if(x==80 && t!=(target==3?96:30))keys=0;
            if(y<95)seen|=4;
            if(x>=(getenv("AT_GATE")?400:384) && ram[wall]<2){
                keys=0;
                if(!miss && f==10){keys=getenv("ALT_BUTTON")?1:256;miss=1;}
                if(miss==1 && f==16){assert(!ram[wall]);miss=2;}
                if(miss==2 && f==(ram[wall]?1:23)) keys=getenv("ALT_BUTTON")?1:256;
            }
        }
        if(r==6){
            if(target==4 && x==92)keys=0;
            if(x==118 || x==300 || x==386)keys=129;
            if(ram[tempo]==20)seen|=8;
            if(ram[tempo]==16)seen|=16;
        }
        retro_run();
    }
    assert(finish && seen==31 && failed==!!fail && miss==2);
    keys=0;
    for(int n=0;n<32;n++,frames++)retro_run();
    assert(!ram[mode] && ram[room]==(campaign?13:0));
}
