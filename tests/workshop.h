static void workshop(unsigned char *ram){
    int mode=symbol("course"),cx=symbol("x"),cy=symbol("y"),room=symbol("room");
    int recovery=symbol("recovery"),support=symbol("support"),done=symbol("clearTime");
    int pulse=symbol("pulse"),sub=symbol("frameInBeat"),mix=symbol("mix"),edit=symbol("editing");
    int started=0,back=0,seen=0,second=0,failed=0,fail=!!getenv("SHOP_FAIL");
    for(int n=0;n<4000;n++,frames++){
        int r=ram[room],x=ram[cx]+256*ram[cx+1],s=ram[support],y=(ram[cy]+256*ram[cy+1])/8;
        int m=ram[mode],t=26*(ram[pulse]&3)+ram[sub];
        keys=0;
        if(m==2)break;
        if(m<9 || r<4 || r>6 || ram[done]){retro_run();continue;}
        if(getenv("LOG") && n%5==0)fprintf(stderr,"%d %d %d %d %d %d %d %d\n",frames,m,r,x,y,t,ram[edit],ram[mix+(m==9?1:4)]);
        if(ram[recovery] && fail && r==4 && m==9 && x>=250 && x<280){
            failed=1;
            assert(ram[mix+1]==85);
            retro_run();
            continue;
        }
        if(ram[recovery]){fprintf(stderr,"hit %d %d %d %d\n",r,x,y,t);abort();}
        seen|=1<<(r-4+3*(m-9));
        keys=128;
        if(r==4){
            if(x==40 && !ram[mix+(m==9?1:4)]){
                static int seq[]={2,1,128,128,1,2,128,128,128,1,2};
                if(!started)started=n;
                int a=n-started;
                if(getenv("PANEL")){
                    // Audition toggle, discard one change and reopen with a clean draft.
                    if(a<36){
                        keys=a==0?2:a==4?1:a==8||a==12?512:a==16?256:0;
                        if(a==10)assert(ram[symbol("previewOff")]);
                        if(a==14)assert(!ram[symbol("previewOff")]);
                        if(a==20)assert(!ram[edit] && !ram[mix+(m==9?1:4)]);
                        retro_run();continue;
                    }
                    a-=36;
                    if(a==2)assert(ram[edit] && !ram[symbol("draft")]);
                }
                keys=a%12==0 && a/12<11?seq[a/12]:0;
                if(m==10 && a==60)keys=0;
                assert(a<200);
            }else started=0;
            if(x==236 && (!fail || failed))keys=129;
        }
        if(r==5 && m==9){
            if(x==56||x==104||x==268||(x==152&&!back))keys=129;
            if(x==200&&!back)back=1;
            if(back==1){if(x>152)keys=(x==200?65:64);else if(!s)keys=0;else back=2;}
        }
        if(r==5 && m==10){
            if(x==88 && !second)second=1;
            if(second==1){
                if(x>40) keys=x==88?65:64;
                else if(!s) keys=0;
                else second=2;
            }else if((x==40 && !second)||x==88||x==136||x==184)keys=129;
        }
        if(r==6){
            if(m==9 && x==32 && t!=0)keys=0;
            if(m==9 && (x==114||x==222))keys=129;
            if(x==296 && (ram[pulse]%8!=3 || ram[sub]!=0))keys=0;
        }
        retro_run();
    }
    assert(failed==fail && seen==63 && ram[mode]==2);
    unsigned char *save=retro_get_memory_data(RETRO_MEMORY_SAVE_RAM);
    assert(save[2]==1 && !memcmp(save+3,ram+mix,8));
    assert(ram[mix+1]==85 && ram[mix+4]==37 && !ram[mix+3] && !ram[mix+5]);
}
