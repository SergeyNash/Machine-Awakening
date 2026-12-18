"""SERVICE foreground. Palette 7 reserves entries 1 and 2 for beat indicators."""
STEEL = [
    (1,2,4), (6,8,10), (6,8,10), (1,2,5),
    (2,4,8), (3,6,11), (4,8,15), (6,11,19),
    (8,14,22), (12,18,26), (18,23,29), (26,30,31),
    (8,31,29), (22,10,3), (31,17,3), (31,26,12),
]


def fit(cells, room, art):
    def metal(pattern):
        return art(pattern.split()) | (7 << 10)

    labels = [(x,y,v) for y,row in enumerate(cells) for x,v in enumerate(row)
              if 16 <= v <= 93]
    flip = 0x4000
    beam = metal('44444444 33333333 88888888 65555555 65555555 65555555 54444444 33333333')
    plate = metal('33333333 89999998 76555555 65b84445 65864445 65555555 55444444 33333333')
    gusset = metal('77777777 65444444 65555555 76555555 87655555 38765555 03876555 00387655')
    diagonal = metal('00000387 00003876 00038765 00387653 03876530 38765300 87653000 76530000')
    truss = metal('33000033 65300376 36533765 03657653 00376530 03765653 37653665 76530365')
    edge = metal('33333333 99999999 77777777 54444444 33333333 00000000 00000000 00000000')
    cap = metal('33333333 89999999 75555555 65b74455 65754455 65555555 54444444 33333333')
    leg = metal('34766554 34766554 34766554 34766554 34766554 34766554 34766554 34766554')
    base = metal('33333333 89999999 76555555 65a74455 65754455 65444444 54333333 33333333')
    foot = metal('34766554 34766554 34766554 34766554 38888888 36555555 34444444 33333333')
    rail = metal('aaaaaaaa 77777777 55555555 33333333 66666666 55555555 44444444 33333333')
    seam = metal('aaaaaa93 77777763 55555543 33333333 66666653 55555543 44444433 33333333')
    pipe = metal('33333333 55555555 88888888 66666666 55555555 44444444 33333333 44444444')
    joint = metal('33888733 55666555 88655588 66655566 55555455 44544444 33444433 44333344')
    duct = metal('44444444 33333333 66666666 44444444 33333333 33333333 55555555 44444444')
    rib = metal('37654333 37654333 37654333 37654333 37654333 37654333 37654333 37654333')
    warning = metal('33ff3333 3ee33333 ee33333e e33333ee 33333ee3 3333ee33 333ee333 33dd3333')
    # A sagging cable joins the two knees of each overhead truss.
    wire = []
    for k in range(6):
        lines = [['0']*8 for _ in range(8)]
        for col in range(8):
            row = round(5*(1-(1-(k*8+col)/47)**2))
            lines[row][col]='5'
            lines[row+1][col]='3'
            lines[row+2][col]='3'
        wire.append(metal(' '.join(map(''.join,lines))))
    socket = metal('99999999 76555554 76544554 76544554 76544554 76544554 86555554 33333333')
    ram = metal('34698a86 34698a86 34698a86 34698a86 34698a86 34698a86 34698a86 34698a86')
    band = metal('33333333 89999999 76555666 65a74555 65754555 65555555 54444444 33333333')
    flange = metal('77777777 55555555 75555555 37555555 03755555 00375555 00037777 00003333')
    # Do not overwrite any route labels, pits, collision markers or fans.
    for x in range(64):
        q=x%16
        cells[4][x]=plate if q in (0,15,7,8) else beam
        cells[5][x]=truss if q not in (0,15) else leg
        cells[6][x]=edge
        if q in (0,15):
            mirror=flip if q==15 else 0
            for y in range(6,24):
                if y>=15 and room.left<=8*x<room.right: continue
                if (cells[y][x] & 1023) < 102 and y>=8: continue
                cells[y][x]=({6:cap,7:cap,12:base,20:base,23:foot}.get(y,leg))|mirror
        if q in (1,14):
            mirror=flip if q==14 else 0
            cells[7][x]=gusset|mirror
            cells[8][x]=diagonal|mirror
            cells[9][x]=95
        if q in (2,13): cells[8][x]=95
        if 2<=q<=13 and cells[9][x]==95:
            cells[9][x]=wire[min(q-2,13-q)] | (flip if q>7 else 0)
        if room.left<=8*x<room.right: continue
        if cells[24][x] in (0,4,9) or cells[24][x]<102: continue
        cells[24][x]=seam if q%4==3 else rail
        if cells[25][x] not in (4,252,253):
            cells[25][x]=joint if q%5==1 else pipe
        if cells[26][x] not in (254,255):
            cells[26][x]=rib if q in (0,15) else duct
        cells[27][x]=rib if q in (0,15) else pipe
    if room.name == "SIGNAL":
        # Recessed signal trunk, clear of the press warning lights.
        run = metal('00000000 00000000 33333333 88888888 44444444 33333333 00000000 00000000')
        riser = metal('00384300 '*8)
        elbow = metal('00000000 00000000 00033333 00388888 00384444 00384333 00384300 00384300')
        clamp = metal('00000000 00333300 33888733 88566588 44455444 33344333 00333300 00000000')
        cells[16][6]=elbow
        for x in range(7,19):
            cells[16][x]=clamp if x in (9,14,17) else run
        cells[16][19]=elbow|0xc000
        for y in range(17,21): cells[y][6]=riser
        for y in range(9,16): cells[y][19]=riser
        cells[8][19]=elbow
        cells[8][20]=run
    for center in (room.press,room.second):
        if not center: continue
        m=center//8
        cells[4][m-3:m+3]=[plate,beam,cap,cap|flip,beam,plate|flip]
        for y in (5,6,7):
            cells[y][m-3:m+3]=[socket if y<7 else flange,socket,ram,ram|flip,socket|flip,socket|flip if y<7 else flange|flip]
        cells[8][m-2:m+2]=[flange,band,band|flip,flange|flip]
        cells[9][m-1:m+1]=[ram,ram|flip]
        half=2 if not room.second else 3
        cells[25][m-half:m+half]=[warning]*(half*2)

    # A hanging inspection lamp once per screen, smaller amber work lights
    # in the alternating bays. Leave the press sockets and pit edges intact.
    hood = metal('00033333 00398666 03876555 38766666 34444444 38999999 003ccccc 000ccccc')
    tube = metal('33333333 55555555 44444444 66666666 33333333 99999999 cccccccc bbbbbbbb')
    chain = metal('55555555 33333333 00000373 00000363 00000373 00000363 00003777 00037777')
    amber = metal('33333333 76555555 65444444 3ddddddd 3effffff 3eeeeeee 033ddddd 00000000')
    small = metal('33333333 76555555 5ddd4444 5efe4444 5ded4444 54444444 43333333 33333333')
    strip = metal('cccccccc 88888888 55555555 33333333 66666666 55555555 44444444 33333333')
    collar = metal('99999999 76555554 76544554 76ed4554 76fe4554 76ed4554 86555554 33333333')
    reflector = metal('33333333 75555555 65dddddd 55deeeee 54dddddd 54444444 43333333 33333333')
    warm = metal('00033333 003dddd6 03ded565 03dd5555 03444444 00333333 00000000 00000000')
    inlay = metal('44444444 33333333 66666666 4dddddd4 3eeeeee3 33333333 55555555 44444444')
    rimlight = metal('33333333 89999999 76555555 6deeeedd 65dddd55 65555555 54444444 33333333')
    for m in (8,40):
        cells[6][m-1:m+1]=[chain,chain|flip]
        cells[7][m-3:m+3]=[95,hood,tube,tube|flip,hood|flip,95]
        for x in range(m-3,m+3):
            if cells[24][x]==rail: cells[24][x]=strip
    for m in (24,56):
        if not any(c and abs(c//8-m)<5 for c in (room.press,room.second)):
            cells[7][m-3:m+3]=[95,warm,amber,amber|flip,warm|flip,95]
            cells[6][m-1:m+1]=[reflector,reflector|flip]
    for m in range(16,64,16):
        if cells[6][m]==cap: cells[6][m]=small
        if cells[6][m-1]==cap|flip: cells[6][m-1]=small|flip
    for center in (room.press,room.second):
        if center:
            m=center//8
            cells[5][m-3]=rimlight
            cells[5][m+2]=rimlight|flip
            for u in (m-2,m+1):
                if cells[26][u]==duct: cells[26][u]=inlay
            cells[6][m-2]=collar
            cells[6][m+1]=collar|flip

    # Match the valve sprite origins in atmosphere().
    grate = metal('aaaaaaaa 78787878 53535353 73737373 53535353 73737373 53535353 33333333')
    cells[24][{'SIGNAL':31,'TRANSFER':10,'COUNTER':43}[room.name]]=grate
    for x,y,v in labels:
        cells[y][x]=v


def press(tile):
    # Preserve the stripe phase and the silhouette used by the collision tests.
    head = ['1111111111111111','4554444444444554','3222222222222223',
            '25b1113333111b52','2321112222111232','1111111111111111']
    for row in range(6):
        head.append(''.join(('8' if row else 'e') if (x+row)%8<4 else '1'
                            for x in range(16)))
    head += ['1111111111111111','3454444444444543','2222222222222222','1111111111111111']
    stem = ['11b2345432b32421']*12 + ['1112222222222111','1444444444444441',
                                        '1322223333222231','1111111111111111']
    return b''.join(tile([line[x:x+8] for line in sprite[y:y+8]])
                    for y in (0,8) for sprite in (head,stem) for x in (0,8))


def signal(tile, palette):
    """Two 16px sprites, a hot center and a smaller trail."""
    colors = [(0,0,0),(1,9,13),(2,19,21),(3,31,26),(31,31,31)]
    data = palette(colors)
    for y0 in (0,8):
        for size in (5,3):
            rows = []
            for y in range(y0,y0+8):
                row = ''
                for x in range(16):
                    d = abs(x-7)+abs(y-7)
                    c = min(4,max(0,size+1-d))
                    if size==5 and d<=7 and (x==7 or y==7):
                        c = max(c,2)
                    row += str(c)
                rows.append(row)
            for x in (0,8):
                data += tile([row[x:x+8] for row in rows])
    return data
