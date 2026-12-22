"""Each line is one wing. Each triple is a 512 px bay in traversal order."""
from beatway import steps
from pathlib import Path
from navigation import ROOMS
from struct import pack

# rotor, arc, piston, trolley, tide, prism, discharge, core, gap, spring, twin rotor
KINDS='GEHTWLDCPSR'
WORLDS=[
    ('РЕАКТОР',0x49,['EGP PEH GSE','HET ERP SHE']),
    ('ЛИТЕЙНАЯ',0x92,['GHP PHS THG','HSR EHP HTE']),
    ('РАЗГОН',0x55,['TGP SHT PTR','TET HTS RPT']),
    ('ПРИЛИВЫ',0x89,['WGP PWT GHW','WES RWP WTH','TWW SWR EWH']),
    ('ПРИЗМА',0x24,['LPG GLH LTS','PLR WLE HLP','LSW TLL RHL']),
    ('ВСПЛЕСК',0x52,['GDP DTH PED','DLS WDR TDP','DHD RDE SLD']),
    ('ЯДРО',0x95,['CGP SCT HPC','CLW DCH TCE','CRD WLC ECS'])]
REPORTS = (
    "В ОКНЕ ВНИЗУ ГОРИТ СВЕТ",
    "ПО ТРУБАМ СНОВА СТУЧАТ",
    "ПОЕЗД ПРИБЫЛ НА СТАНЦИЮ",
    "ВОДА УШЛА ИЗ ШАХТЫ",
    "В КАБИНЕ ЗАГОРЕЛСЯ СВЕТ",
    "ЛИФТ ПОЛУЧИЛ ТОК",
    "ЛИФТ ПОДНИМАЕТСЯ",
)

def generate(layout,write,Room,asm,header):
    rows=[]; pattern=[]; centers=[]; world=[]; ends=[]; starts=[]; tones=[]
    for w,(name,mask,wings) in enumerate(WORLDS,1):
        starts.append(11+len(rows))
        for wing,bays in enumerate(wings):
            idx=len(rows)
            key=f'path{idx}'
            data=bytearray()
            for i,bay in enumerate(bays.split()):
                cells=layout(Room('TUNNEL'),w*3+i+1,True)
                hud=[[95]*32 for _ in range(32)]
                write(hud,1,1,name,1)
                write(hud,10,1,str(4+wing*3+i)+"/12")
                steps(hud,write,8)
                write(hud,1,2,{'КОНТУР ОХЛАЖДЕНИЯ':'ОХЛАЖДЕНИЕ','ВЫСОКИЙ ВОЛЬТАЖ':'ВОЛЬТАЖ'}.get(ROOMS[w][wing+1],ROOMS[w][wing+1]),1)
                for j,k in enumerate(bay):
                    c=(104,240,376)[j]+8*((idx*3+i*2+j*4)%7-3)
                    centers.append(c)
                    pattern.append(KINDS.index(k))
                    if k in 'WP':
                        half=5 if k=='W' else 3
                        for y in range(24,28): cells[y][c//8-half:c//8+half]=[95]*(half*2)
                    if k in 'ELC':
                        cells[24][c//8]=4
                    if k=='S': write(cells,c//8-6,11,'ПРЫЖОК',1)
                if i==2:
                    write(cells,55,14,'ВЫХОД >',1)
                    for y in range(18,24): cells[y][58:63]=[6,8,8,8,6]
                    cells[17][58:63]=[9]*5
                data.extend(pack('<2048H',*(v for p in (0,32) for row in cells for v in row[p:p+32])))
                data.extend(pack('<1024H',*(v|0x2000 for row in hud for v in row)))
            hud=[[95]*32 for _ in range(32)]
            report=REPORTS[w-1] if wing==len(wings)-1 else 'ПУТЬ ПРОЙДЕН'
            write(hud,(32-len(report))//2,2,report,1)
            data.extend(pack('<1024H',*(v|0x2000 for row in hud for v in row)))
            assert len(data)==20480
            Path(f'build/{key}.bin').write_bytes(data)
            asm.append(f'.section "{key}" superfree\n{key}:\n.incbin "build/{key}.bin"\n.ends')
            header.append(f'extern u8 {key};')
            rows.append(f'case {idx}: return &{key};')
            world.append(w);tones.append(mask);ends.append(int(wing==len(wings)-1))
    assert len(set(b for _,_,ws in WORLDS for line in ws for b in line.split()))==54
    for name,values in [('pathWorld',world),('pathEnd',ends),('pathStart',starts),('pathMask',tones),('pathKind',pattern),('pathCenter',centers)]:
        header.append('static u16 '+name+'[]={'+','.join(map(str,values))+'};')
    header.extend(['static u8 *pathData(u16 id){ switch(id){',*rows,'} return &path0; }'])
