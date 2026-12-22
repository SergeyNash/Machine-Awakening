"""Generate eight city maps and 32 local maps sharing a single 4bpp atlas."""
from pathlib import Path
from struct import pack
from russian import check

ROOMS = [
 ('ПРОБУЖДЕНИЕ','ЗАЛ ПРИВОДОВ','РЕЛЕЙНАЯ','СБОРОЧНЫЙ КОНВЕЙЕР'),
 ('ПУСКОВАЯ','ТУРБИННЫЙ ЗАЛ','КОНТУР ОХЛАЖДЕНИЯ','ПОДВЕСНАЯ ЛИНИЯ'),
 ('ДОМНА','ЗАЛ РАЗЛИВА','ПРОКАТНЫЙ СТАН','ЯРУСЫ'),
 ('ДЕПО','СТРЕЛОЧНАЯ','МАГИСТРАЛЬ','ПУЛЬС'),
 ('ПЛОТИНА','НАСОСНАЯ','ШЛЮЗЫ','ВОДОСБРОС'),
 ('ОПТИЧЕСКИЙ ЦЕХ','ЗАЛ ЛУЧЕЙ','ОТРАЖАТЕЛИ','СВЕТОВОД'),
 ('ПОДСТАНЦИЯ','КАТУШКИ','РАЗРЯДНИКИ','ВЫСОКИЙ ВОЛЬТАЖ'),
 ('ВХОД В ЯДРО','СЕРДЦЕ МАШИНЫ','ГЕНЕРАТОР','ГЛАВНЫЙ ЛИФТ')]
RESULTS = [
 ('ПРЕСС ОТВЕТИЛ МАШЕ','ПРИВОДЫ ВРАЩАЮТ ВАЛ','РЕЛЕ ВКЛЮЧИЛИ КОНВЕЙЕР'),
 ('РЕАКТОР НАБИРАЕТ МОЩНОСТЬ','ТУРБИНЫ ГОНЯТ ВОДУ','ЛИНИЯ ПОЛУЧИЛА ТОК'),
 ('ПЕЧЬ СНОВА ГОРИТ','МЕТАЛЛ ПОШЁЛ ПО ЖЕЛОБАМ','ПОДЪЁМНИК ЗАРАБОТАЛ'),
 ('СОСТАВ ВЫШЕЛ ИЗ ДЕПО','СТРЕЛКИ ВСТАЛИ НА МЕСТО','ПО РЕЛЬСАМ ИДЁТ СИГНАЛ'),
 ('НАПОР ВОССТАНОВЛЕН','НАСОСЫ КАЧАЮТ ВОДУ','ШЛЮЗЫ ОТКРЫТЫ'),
 ('ПЕРВЫЙ ЛУЧ ВЕРНУЛСЯ','ЛУЧИ СОШЛИСЬ В ПРИЗМЕ','СВЕТ ДОШЁЛ ДО ШАХТЫ'),
 ('НАПРЯЖЕНИЕ РАСТЁТ','КАТУШКИ ЗАРЯЖЕНЫ','РАЗРЯД УШЁЛ В КАБЕЛЬ'),
 ('ЯДРО СЛЫШИТ ТВОЙ ТАКТ','ПУЛЬС СТАЛ РОВНЫМ','ЛИФТ ГОТОВ К ПОДЪЁМУ')]
def generate(tile,palette,font,zones):
    atlas={}; asm=[]; header=[]
    def asset(name,data):
        assert len(data)<32768
        Path('build/'+name+'.bin').write_bytes(data)
        asm.append(f'.section "{name}" superfree\n{name}:\n.incbin "build/{name}.bin"\n.ends')
        header.append(f'extern u8 {name};')
    def stamp(rows):
        pattern=bytes(tile(rows))
        return atlas.setdefault(pattern,len(atlas))
    def icon(*rows):return stamp(rows)
    void=stamp(['11111111']*8)
    rail=icon('11411411','11311311','11311311','11444411','11222211','11311311','11311311','11311311')
    pipe=icon('11111111','11111111','44444444','33333333','22222222','11111111','11111111','11111111')
    bolt=icon('11111111','11444411','14333341','14355341','14355341','14333341','11444411','11111111')
    robot=icon('11444411','14555541','14111141','14511541','11444411','34333343','11344311','13311331')
    roofs=icon('11141111','11131111','12222221','12323221','12222221','12323221','12222221','13333331')
    def place(x,y,t,k=0): grid[y*32+x]=t|((4+k)<<10)
    def text(x,y,s,k=0):
        check(s,32-x)
        for i,ch in enumerate(s):
            if ch!=' ':
                place(x+i,y,stamp(['11111111']+['1'+''.join('5' if n&(16>>b) else '1' for b in range(5))+'11' for n in bytes.fromhex(font[ch])]+['11111111']),k)
    def center(y,s,k=0):text((32-len(s))//2,y,s,k)
    def rule(y,k=0):
        for x in range(1,31):place(x,y,pipe,k)
    def mechanism(x,y,kind,k):
        # Four tile-wide machinery bays. Each symbol is assembled from 2x2 tiles.
        for j in range(2):
            a=(kind+j)%8
            rows=[]
            for v in range(16):
                row=''
                for u in range(16):
                    d=(u-7)**2+(v-7)**2
                    c=2 if u in (0,15) or v in (0,15) else 1
                    if a==0 and (30<d<51 or d<9):c=4
                    if a==1 and (u in (3,7,11) and 2<v<13 or v in (4,10) and 2<u<12):c=3
                    if a==2 and 3<u<12 and 2<v<14 and (v>9 or u in (5,10)):c=4
                    if a==3 and 3<v<12 and 1<u<14:c=4 if v in (5,6) and u%4 else 3
                    if a==4 and v>=7+abs(u%8-4):c=4 if v<10 else 2
                    if a==5 and abs(u-7)+abs(v-7) in (3,6):c=4
                    if a==6 and u in (7-v//3,11-v//3) and 1<v<14:c=4
                    if a==7 and (d<16 or 29<d<42 or u==7 or v==7):c=4
                    row+=str(c)
                rows.append(row)
            for dy in (0,1):
                for dx in (0,1):
                    place(x+2*j+dx,y+dy,stamp([r[8*dx:8*dx+8] for r in rows[8*dy:8*dy+8]]),k)
    brace=icon('31111113','13111131','11311311','11133111','11133111','11311311','13111131','31111113')
    strut=icon('12343211','12343211','12343211','13444311','12343211','12343211','12343211','12343211')
    arrow=icon('11111111','11141111','11444111','14141411','11141111','11141111','11141111','11111111')
    for world in range(8):
        pages=bytearray()
        for room in range(-1,4):
            grid=[void|(4<<10)]*1024
            if room<0:
                center(1,'ВОЗВРАЩАЕМ СВЕТ В ГОРОД',2)
                for x in range(1,31):
                    place(x,3,roofs)
                    if (x*7)%11<5:place(x,2,roofs)
                place(16,5,arrow,1)
                center(4,'ПОВЕРХНОСТЬ')
                for i,name in enumerate(zones):
                    y=20-2*i;k=1 if i<world else 2 if i==world else 0
                    text(3,y,str(i+1)+' '+name,k)
                    for x in range(14,29):place(x,y,pipe,k)
                    place(16,y,robot if i==world else bolt,k)
                    place(16,y+1,rail,k)
                    mechanism(20,y,i,k);mechanism(25,y,i,k)
                center(23,'НИЖНЯЯ СТАНЦИЯ',1)
            else:
                center(1,'МИР '+str(world+1)+'/8   '+zones[world],2)
                rule(3,1)
                for i,name in enumerate(ROOMS[world]):
                    y=17-i*4;k=1 if i<room else 2 if i==room else 0
                    for j in range(4):place(3,y+j,rail,k)
                    place(3,y,robot if i==room else bolt,k)
                    text(5,y,name,k)
                    for x in range(5,23):place(x,y+1,pipe,k)
                    for dx in (1,29):
                        place(dx,y-1,brace,k);place(dx,y,strut,k);place(dx,y+1,brace,k)
                    for dx in range(23,29):place(dx,y-1,pipe,k)
                    for dx in (23,28):
                        place(dx,y,strut,k);place(dx,y+1,strut,k)
                    mechanism(24,y,(world+i)%8,k)
                    for dx in range(23,29):place(dx,y+2,pipe,k)
                    place(3,y+2,arrow,k)
                center(2,'SELECT  ОТКРЫТЬ КАРТУ')
                center(22,RESULTS[world][room-1] if room else 'ВОССТАНОВИ ЧЕТЫРЕ УЧАСТКА',1)
            rule(24)
            center(26,'L R  СМЕНА КАРТЫ   B  ДАЛЬШЕ',2)
            pages.extend(pack('<1024H',*grid))
        asset('navPage'+str(world),pages)
    detail=bytearray()
    for i in range(12):
        grid=[void|(4<<10)]*1024
        center(0,'СЕКЦИЯ '+str(i+1)+'/12',2)
        detail.extend(pack('<32H',*grid[:32]))
    asset('navDetails',detail)
    assert len(atlas)<=256,len(atlas)
    pal=b''.join(palette([tuple(v>>3 for v in bytes.fromhex(h)) for h in ('000000 071323 '+s).split()]) for s in
        ('122642 294264 526d88 95abc1','073338 087167 1dd7bc a6fff3','562425 a34f1b ffaa23 fff2ae'))
    asset('navTiles',pal+b''.join(atlas))
    header+=['static u8 *navData(u16 w){switch(w){']+[f'case {i}:return &navPage{i};' for i in range(8)]+['}return &navPage0;}',
             f'#define NAV_BYTES {len(atlas)*32}',f'#define NAV_BOT {robot}',f'#define NAV_RAIL {rail}',f'#define NAV_BOLT {bolt}']
    with open('build/maps.inc','a') as out: print(*asm,sep='\n',file=out)
    with open('build/level.h','a') as out: print(*header,sep='\n',file=out)
