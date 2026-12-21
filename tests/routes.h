// The caller positions the player at the previous exit. From here on,
// inspect the running game and submit controller input only.
static void runWings(unsigned char *ram,int w){
    int mode=symbol("course"),cx=symbol("x"),r=symbol("room"),tick=symbol("tick");
    int kind=symbol("pathKind"),center=symbol("pathCenter"),base=symbol("baseHazard");
    int pulse=symbol("pulse"),sub=symbol("frameInBeat"),mask=symbol("pathMask");
    int support=symbol("support"),death=symbol("recovery"),film=symbol("cinema"),clear=symbol("clearTime");
    int seen=0,start=w<=3?2*w-2:6+(w-4)*3,total=w<=3?6:9;
    int began=0,cinema=0;
    for(int n=0;n<9000;n++,frames++){
        int id=ram[mode]-11,x=ram[cx]+256*ram[cx+1],t=ram[tick],b=ram[base];
        keys=0;
        if(ram[film])cinema++;
        if(id<0 && began && !ram[film])break;
        if(id<0 || ram[film] || ram[clear] || ram[r]<4 || ram[r]>6 || b/9!=id){
            retro_run();continue;
        }
        began=1;
        assert(id>=start && id<start+total/3);
        seen|=1<<(b/3-3*start);
        int p=ram[pulse]&7,f=ram[sub],s=ram[support],m=ram[mask+2*id];
        if(getenv("LOG") && n%10==0)fprintf(stderr,"%d %d %d %d %d %d %d\n",n,id,b,x,t,p,f);
        if(ram[death]){
            fprintf(stderr,"hit w%d id%d b%d x%d t%d p%d f%d\n",w,id,b,x,t,p,f);
            abort();
        }
        keys=128;
        if(w==1 && b==3 && x==400)keys=129;
        if(w==1 && b==6)assert(ram[symbol("pickups")]&1);
        for(int i=b;i<b+3;i++){
            int k=ram[kind+i*2],c=ram[center+i*2]+256*ram[center+i*2+1],d=c-x;
            if((k==0||k==10||k==8) && d==38)keys=129;
            if(k==3 && d==44)keys=t==29?129:0;
            if(k==2 && d==48 && t!=137)keys=0;
            if(k==4 && d==52)keys=129;
            if(k==4 && s==2 && d>-20 && d<24)keys=129;
            if(k==6 && d==38)keys=129;
            if((k==1||k==5||k==7) && d==(w==3?32:48) &&
               (f || (m&(1<<p)) || (w!=3 && (m&(1<<((p+1)&7)))))) keys=0;
        }
        retro_run();
    }
    fprintf(stderr,"world %d seen %x frames %d film %d\n",w,seen,frames,cinema);
    assert(seen==(1<<total)-1 && ram[mode]==(w<=3?2+w*2:0));
    if(w%2)assert(cinema>=416);
    for(int i=0;i<5;i++)retro_run();
}
