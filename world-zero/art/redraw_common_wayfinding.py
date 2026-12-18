"""Exact common signs and historical quality badge art; not a runtime binding."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import json

from PIL import Image, ImageDraw, ImageFont
from inventory_material_sprites import png,safe_add
from issued_material_sprite_batch import audit
from redraw_wayfinding_sigils import key_digest
from build_waycraft_art import icon as original

PINS={
 'common_dungeon':'627a6b427c40d3c17c1676b35c204da7cb092ee0d464571f1eb56788c150d126',
 'common_resource':'39f55ead8719a5083d857208c4db7491ccc8780e9c03826ca4df3263c24cff3c',
 'common_route':'622967e41a5ee5b7fda7f9619786ab296153561cce928c7ff915b97a610138d7',
 'common_sanctuary':'7f45030de510130a181c9dc2d06c99224cc8c4f42bc46eba920cbd512dcd5380',
 'common_station':'694f559415bb3f018c792c7509b8d91ef19e89474d979c35e5b17d1a998458cd',
 'quality_i':'90bc5a1f6cb713ed71b5362ece2df832b682c005a7c3004d70e8efa55ea666ed',
 'quality_ii':'0fb132880c311e2452581b2ed5268631a4193743e8e0a29e8e4171e8199ea54a',
 'quality_iii':'86f8fa41cbd1b2f42f1354f8ccfc11592bb32e20ca40bc71fb018516205699e1',
}
CMD={'quality_i':423236,'quality_ii':423237,'quality_iii':423238}
PALETTES={
 'portal':('#293044','#455264','#687786','#919a91','#bdc8bf','#e0e6c9','#daa961'),
 'resource':('#293931','#486055','#6e8665','#9ba56c','#c0bb73','#e3d488','#f7ecc1'),
 'path':('#32302b','#514b39','#77715a','#a59a6f','#d1b671','#f4d793','#f8edbc'),
 'forge':('#382a31','#58404a','#7e5955','#a9735d','#d39a6c','#ebbe83','#f6daa7'),
 'opal':('#292e48','#3f4965','#5b628c','#8394af','#a9c6cc','#d3dfd7','#f0dca9'),
}
ART={
 'common_dungeon':('portal',
 'P0:2,13 2,5 4,5 4,3 6,3 7,1 9,1 10,3 12,3 12,5 14,5 14,13 11,14 5,14;P2:3,12 3,6 5,5 5,4 7,3 8,2 9,3 11,4 11,5 13,6 13,12 11,13 5,13;C:6,12 6,7 8,5 10,7 10,12;L4:4,6 6,4 8,3 10,4 12,6;D6:8,3 4,11 12,11;L1:5,13 11,13',
 'P0:3,28 3,11 8,11 8,7 12,7 15,3 19,3 22,7 26,7 26,11 29,11 30,28 23,30 9,30;P2:4,27 4,12 9,12 9,8 13,8 16,4 18,4 21,8 25,8 25,12 28,12 29,27 23,29 9,29;P3:6,25 6,13 11,12 11,10 14,8 17,6 20,8 23,10 23,12 27,14 27,25 22,28 10,28;C:11,26 11,16 13,13 17,10 20,12 23,16 23,26;L4:8,14 12,11 16,7 18,7 22,10 26,14;L1:6,26 12,28 24,28 27,26;L1:8,18 10,18;L1:25,20 27,20;D6:17,6 8,24 25,24'),
 'common_resource':('resource',
 'P0:1,10 3,7 5,8 5,4 8,2 10,4 10,7 12,5 14,7 14,10 12,13 9,14 4,14 2,12;P2:2,10 3,8 6,9 6,4 8,3 9,4 9,8 12,6 13,7 13,10 11,12 9,13 4,13;P4:6,4 8,3 9,5 8,8 7,9;P5:10,8 12,6 13,8 12,10 10,11;L4:3,9 5,10 6,12;L1:6,12 9,13 11,12;D6:8,4 12,7',
 'P0:2,21 5,16 9,15 11,17 11,9 15,4 19,3 22,6 23,11 21,15 25,12 28,13 30,17 30,22 26,27 21,29 12,30 6,28 3,25;P2:3,21 6,17 9,16 12,18 12,10 16,5 19,4 21,6 22,11 20,16 25,13 28,14 29,17 29,22 25,26 21,28 12,29 6,27 4,24;P4:13,11 16,6 19,5 21,8 19,14 17,19 15,17;P3:13,15 16,16 18,14 17,20 15,22 13,20;P5:20,18 25,14 28,16 27,20 24,23 21,24;P3:5,22 8,18 11,20 14,24 12,27 7,26;L6:15,10 17,6 19,6;L6:23,17 26,15 27,16;L1:7,27 13,28 21,26 25,25;L4:7,20 9,20 11,23'),
 'common_route':('path',
 'P0:1,12 3,9 6,8 6,6 4,6 4,3 7,3 9,1 11,2 14,6 14,8 11,11 8,11 6,13 3,14;P2:2,12 4,10 7,8 7,5 5,5 5,4 7,4 9,2 11,3 13,6 13,8 11,10 8,10 6,12 3,13;P4:3,12 5,10 8,8 9,5 7,5 9,3 12,6 13,7 11,9 9,9 7,11 5,12;L6:4,11 6,10 8,8 9,6;L5:9,4 11,5 12,7',
 'P0:2,26 5,20 10,18 13,15 14,12 9,12 8,9 10,6 16,6 19,3 23,4 27,8 30,12 30,16 26,20 22,23 17,22 13,24 11,27 6,30;P2:3,26 6,21 11,19 14,16 15,11 10,11 9,9 10,7 16,7 20,4 22,5 26,9 29,13 29,16 25,19 22,22 17,21 13,23 10,27 6,29;P4:5,26 8,22 13,20 16,16 18,10 13,9 17,8 20,6 23,7 27,11 28,14 25,17 22,20 18,19 15,21 11,25 7,27;L6:7,25 10,23 14,21 17,17 19,13;L5:20,7 23,9 26,12 27,14;L1:7,28 12,25 15,23 19,21 23,21 26,19;D5:13,20 23,17'),
 'common_sanctuary':('opal',
 'P0:1,4 3,2 6,4 8,1 10,3 13,2 14,4 13,7 11,9 11,12 8,14 5,12 5,9 2,7;P2:2,4 3,3 6,5 8,2 10,4 13,3 13,5 12,7 10,8 10,11 8,13 6,11 6,8 3,7;P4:3,4 6,6 8,3 10,5 12,4 11,6 8,8 5,7;P1:6,8 8,7 10,8 9,11 8,12 7,11;P6:7,9 8,8 9,9 8,11;L5:3,4 5,5 6,5;L5:10,5 12,4',
 'P0:2,9 5,4 8,5 13,8 16,4 19,2 22,6 25,5 29,4 30,9 28,14 23,17 23,23 21,27 17,30 12,26 10,23 10,18 5,15;P2:3,9 5,5 8,6 13,9 17,5 19,3 22,7 25,6 28,5 29,9 27,13 22,16 22,22 20,26 17,29 13,25 11,22 11,17 5,14;P4:5,8 8,7 13,10 17,7 19,5 23,9 27,7 27,10 24,13 20,14 17,17 12,14 8,13;P1:11,17 16,15 21,15 22,17 20,23 17,27 14,24;P6:14,19 16,17 18,17 20,19 18,23 17,24 15,22;L5:6,8 9,8 12,10;L5:20,7 23,10 26,8;L3:12,23 16,26 18,27;D5:17,18'),
 'common_station':('forge',
 'P0:1,6 4,6 4,4 8,4 9,2 12,2 14,4 14,9 12,9 12,12 11,14 8,14 7,11 5,11 5,13 2,14 1,13;P2:2,6 5,6 5,5 8,5 10,3 12,3 13,4 13,8 11,8 11,12 10,13 8,13 8,10 4,10 4,12 2,13;P4:3,7 6,7 8,6 10,4 12,4 12,7 10,8 7,8 5,9 3,9;L6:4,7 6,7 9,6 11,4;L1:8,11 10,11 11,10;D3:3,11 10,12',
 'P0:2,13 8,13 8,8 15,8 19,4 24,3 28,5 30,9 30,17 26,19 25,26 22,30 16,29 14,24 10,24 9,28 4,30 2,28;P2:3,13 9,14 9,9 15,9 19,5 24,4 27,6 29,9 29,16 25,18 24,25 22,29 17,28 15,23 9,23 8,27 4,29 3,27;P4:5,15 11,15 11,11 16,11 21,6 24,5 27,8 28,12 26,15 23,17 17,17 14,20 7,20 5,19;P3:6,21 15,21 18,19 24,18 24,21 19,23 15,22 9,24 7,26 4,27;L6:7,15 12,15 13,12 17,12 21,9 23,7 25,7;L1:16,23 18,26 22,27 23,24;L5:8,19 12,19 15,17 20,16 25,15;D5:26,10 7,18'),
 'quality_i':('path',
 'P0:2,6 5,4 8,2 12,4 14,7 13,11 10,13 5,13 2,11;P2:3,6 6,5 8,3 12,5 13,7 12,11 10,12 5,12 3,11;P3:4,7 7,6 9,5 11,6 12,8 11,10 9,11 5,11 4,10;L6:8,6 8,10;D5:7,6 9,10',
 'P0:3,12 9,8 16,3 23,5 28,9 30,15 28,23 22,27 11,28 5,25 2,20;P2:4,12 10,9 16,4 22,6 27,10 29,16 27,22 21,26 11,27 6,24 3,20;P3:7,14 12,12 16,8 21,9 25,13 26,17 24,21 20,23 12,24 8,22 6,19;P1:9,14 15,11 20,11 24,15 24,19 21,21 13,22 9,20;P6:14,12 18,12 18,19 20,20 20,22 12,22 12,20 14,19;L4:9,11 13,9 16,6 20,7;L4:7,22 12,25 20,24 25,22;D5:16,12 16,20'),
 'quality_ii':('resource',
 'P0:1,9 4,5 7,4 10,2 13,4 14,7 13,11 10,14 5,13 2,12;P2:2,9 5,6 8,5 10,3 12,4 13,7 12,11 10,13 5,12 3,11;P3:4,9 6,7 9,6 10,5 12,6 12,8 10,11 8,12 5,11;L6:6,9 6,11;L6:9,7 9,10;D5:5,8 10,6',
 'P0:2,19 6,12 10,8 15,7 21,3 27,5 30,11 30,17 26,24 21,29 11,28 5,25;P2:3,19 7,13 11,9 16,8 21,4 26,6 29,11 29,17 25,24 21,28 11,27 6,24;P3:6,19 10,13 15,11 19,9 23,7 26,8 28,12 27,17 23,23 20,25 12,24 8,22;P1:9,18 12,14 17,13 21,10 25,11 26,14 24,18 21,22 15,23 11,21;P6:13,15 15,15 15,21 13,22;P6:18,13 20,11 20,19 18,21;L4:7,21 11,24 16,25 21,25 25,22;L5:9,14 12,11 17,10 21,7;D5:14,16 19,14'),
 'quality_iii':('opal',
 'P0:1,9 2,4 5,5 6,2 8,1 10,4 13,2 14,5 14,10 11,13 8,14 4,13 2,12;P2:2,9 3,5 5,6 7,3 8,2 10,5 13,3 13,6 13,9 11,12 8,13 4,12 3,11;P3:4,8 6,7 8,4 10,6 12,5 12,9 10,11 8,12 5,11;L6:5,9 5,10;L6:8,7 8,11;L6:11,7 11,10;D5:8,5 12,6',
 'P0:2,20 3,10 5,7 10,11 13,7 17,2 21,6 22,10 27,5 30,8 30,19 26,25 19,30 10,29 5,26;P2:3,20 4,10 5,8 10,12 13,8 17,3 20,6 22,12 27,6 29,8 29,19 25,25 19,29 10,28 6,25;P3:6,19 6,12 10,15 14,11 17,6 19,9 21,14 26,9 27,12 27,18 24,22 18,26 11,25 8,23;P1:8,19 11,16 15,15 18,12 22,16 25,14 25,18 22,22 18,24 12,23 9,22;P6:11,18 13,17 13,22 11,21;P6:16,15 18,13 18,23 16,23;P6:21,17 23,15 23,20 21,22;L5:7,13 11,14 14,10 17,6 19,9;L5:22,14 26,10;L4:8,23 12,26 18,27 24,23'),
}


def icon(key,n):
    palette,small,large=ART[key]
    im=Image.new('RGBA',(n,n));d=ImageDraw.Draw(im)
    for op in {16:small,32:large}[n].split(';'):
        token,pairs=op.split(':')
        p=[tuple(map(int,v.split(','))) for v in pairs.split()]
        if token=='C':d.polygon(p,fill=(0,0,0,0));continue
        {'P':d.polygon,'L':d.line,'D':d.point}[token[0]](p,fill=PALETTES[palette][int(token[1])])
    audit(im)
    return im


def export(output,sheet):
    board=Image.new('RGB',(950,495),'#182431');d=ImageDraw.Draw(board)
    big=ImageFont.load_default(size=18);font=ImageFont.load_default(size=13)
    d.text((19,13),'ORIGINS | Common wayfinding and quality badges',font=big,fill='#e9e2d2')
    d.text((19,38),'Exact archived originals and separate native 16 / 32 px artwork. No runtime bindings.',font=font,fill='#bdcdd2')
    assets={};review={}
    for i,id_ in enumerate(ART):
        old=original(id_)
        if key_digest(old)!=PINS[id_]:raise ValueError('Exact original does not match inventory art audit: '+id_)
        x=15+231*(i%4);y=63+209*(i//4)
        d.rounded_rectangle((x,y,x+218,y+198),radius=7,fill='#2a3a4d',outline='#506978')
        name=id_.replace('_',' ').title().replace(' Ii',' II').replace(' IIi',' III')
        d.text((x+11,y+10),name,font=font,fill='#efecdb')
        proof={'name':name,'prior_rgba_sha256':PINS[id_],'historical_quality_code':CMD.get(id_),'native':{}}
        for n in (16,32):
            new=icon(id_,n);raw=png(new);key=f'Wayfinding{n}/{id_}.png'
            assets[key]=raw;proof['native'][key]=sha256(raw).hexdigest()
            for j,(bg,ink) in enumerate((('#163049','#e3e6da'),('#e8e2d1','#244054'))):
                Y=y+34+75*j
                d.rectangle((x+9,Y,x+210,Y+71),fill=bg)
                d.text((x+16,Y+4),'Before',fill=ink,font=font)
                d.text((x+115,Y+4),'After',fill=ink,font=font)
                off=25 if n==16 else 56
                previous=old.resize((n,n),Image.Resampling.NEAREST)
                board.paste(previous,(x+off,Y+39-n//2),previous)
                board.paste(new,(x+99+off,Y+39-n//2),new)
                d.text((x+off,Y+54),str(n),fill=ink,font=font)
                d.text((x+100+off,Y+54),str(n),fill=ink,font=font)
        review[id_]=proof
    assets['Proof.json']=json.dumps({'scope':'common wayfinding, not new items','runtime_mounted':False,
        'badge_count':len(review),'items':review},indent=2).encode()+b'\n'
    with ZipFile(output,'x') as z:
        for k,b in sorted(assets.items()):safe_add(z,k,b)
    with sheet.open('xb') as f:board.save(f,format='PNG')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('output',type=Path);p.add_argument('sheet',type=Path)
    a=p.parse_args(); export(a.output,a.sheet)
