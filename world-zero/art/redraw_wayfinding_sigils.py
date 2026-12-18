"""Six exact historic dungeon badges retold as silhouettes, not new items."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import sys

from PIL import Image,ImageDraw,ImageFont
from inventory_material_sprites import png,safe_add
from issued_material_sprite_batch import audit

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'regional'))
from build_milestone_art import sprite as old_mid
from build_capstone_art import sigil as old_final

PINS={
 'iceglass_relay':'8b831209f11ebd36433f8b37cc3cdda0f6020dc675268d81899a3ca96506ac01',
 'fulgar_runworks':'018566d2c05b35e05b8a7d87bb67e34e660886ef40d3c6e78b19c13ac3f947ee',
 'blackglass_hoist':'737a115d91b49908b26b8c873b18f224e849d46c2c6e6fe324cf1fbe9c263481',
 'whiteout_roost':'1a70fd2a01ccc1bf994197cd294543886e9e2f3de65d4d7f2ad3c8e23384fa22',
 'thunderhead_array':'351516c1c344fa99ec1342d40510b400f0a5d3939735924460b5033212cf3b4e',
 'ashen_crown':'e989a4e4783412f9cedee9ae78c46b81f65d803c549c5c6552248f5be1325bc3',
}
BY_REALM={
 'ice':('#263b53','#3f6179','#5788a1','#86bacc','#c3e5ec','#eaf6ed','#dec685'),
 'storm':('#243b37','#3a5b52','#5b7761','#88a271','#c6bb74','#f3dd8e','#fdf0ae'),
 'ash':('#392733','#59404b','#79514e','#a36c57','#d8916c','#f4ba8a','#ffddad'),
}
ART={
 'iceglass_relay':('ice',
 'P0:2,10 4,7 5,4 8,1 10,3 11,6 13,8 14,11 13,13 9,14 6,12 2,12;P2:3,10 5,7 6,4 8,2 10,5 10,8 12,9 13,11 12,12 9,13 6,11 3,11;P4:6,5 8,3 9,5 9,9 7,11 6,8;L5:7,5 8,4 8,7;L3:3,10 5,10 7,12 10,12 12,11',
 'P0:3,21 8,16 10,9 16,3 20,4 22,9 23,15 27,17 29,21 29,25 24,28 18,30 13,27 5,26;P2:4,21 9,17 11,10 16,4 19,5 21,10 22,16 26,18 28,22 28,24 23,27 18,29 13,26 6,25;P4:11,12 16,6 18,6 19,8 20,14 18,20 14,24 11,18;P3:16,10 18,8 19,13 17,19 14,22 13,20;L5:12,13 14,10 16,8 16,13 15,16;L3:6,22 10,21 14,25 18,26 24,25 27,22;D6:17,9 16,12'),
 'fulgar_runworks':('storm',
 'P0:1,11 3,9 3,5 5,4 6,6 7,6 8,2 10,1 11,3 11,7 12,7 13,5 14,6 14,12 11,14 3,14 1,13;P2:2,11 4,9 4,5 5,5 6,7 8,7 8,4 10,2 10,8 12,9 13,7 13,12 11,13 3,13;P3:3,11 5,10 8,10 10,9 12,10 12,12 10,12 4,12;L5:5,8 7,9 9,7 10,8;D6:5,8 9,5 12,10',
 'P0:2,23 6,19 6,10 10,8 12,12 14,13 16,5 21,2 24,6 24,15 26,15 28,11 30,13 30,24 26,29 19,30 6,30 2,27;P2:3,23 7,19 7,11 10,9 11,13 14,14 16,12 17,6 21,3 23,6 23,16 26,17 28,13 29,14 29,24 26,28 19,29 7,29 3,27;P3:6,23 9,21 9,16 12,17 16,19 19,15 20,8 21,7 21,18 24,20 27,19 28,20 28,23 23,26 18,27 7,27;L5:10,18 13,20 15,19 18,16 20,14 23,17 26,17;L4:7,24 12,24 18,22 22,23 26,22;D6:17,16 21,9 12,20 26,17'),
 'blackglass_hoist':('ash',
 'P0:1,10 4,8 5,4 7,2 9,2 11,5 11,8 14,10 14,13 11,14 3,14 1,13;P2:2,10 5,9 6,5 7,3 9,3 10,5 10,9 13,11 13,13 11,13 3,13 2,12;C:7,5 8,4 9,5 9,9 7,9;L4:5,9 6,10 9,10 10,9;L5:8,5 8,7;L3:3,12 5,11 8,12 11,11 12,12',
 'P0:3,22 7,19 10,17 10,10 13,5 17,3 20,4 23,8 24,13 24,17 28,19 30,23 30,27 23,29 9,30 4,28;P2:4,22 8,20 11,18 11,10 14,6 17,4 20,5 22,8 23,13 23,18 27,20 29,23 29,26 23,28 9,29 5,27;C:13,11 16,7 18,6 20,8 21,12 21,18 13,18;L4:6,23 12,21 15,22 20,22 23,20 27,22;L5:17,7 17,16 16,17 15,16;L3:8,25 13,25 18,26 24,24 27,24;L1:5,27 13,28 22,27;D6:17,9 16,16'),
 'whiteout_roost':('ice',
 'P0:1,10 2,6 4,3 6,3 6,6 7,6 8,3 11,1 13,3 14,7 13,11 10,13 7,14 3,13;P2:2,10 3,6 4,4 5,4 5,7 7,8 9,5 9,3 11,2 12,3 13,7 12,11 9,13 6,13 3,12;L5:2,8 4,5 5,5;L5:9,6 10,3 11,3 12,4;P1:3,10 6,9 10,9 12,10 10,12 6,13 4,12;P6:6,10 7,8 8,8 9,10 8,11 7,11;L3:4,11 7,12 10,11',
 'P0:2,22 4,14 7,9 10,6 13,7 12,12 15,13 18,10 20,4 24,2 28,5 29,12 30,17 28,23 24,27 17,30 10,28 5,26;P2:3,22 5,14 8,10 10,7 12,8 11,13 15,14 19,11 21,5 24,3 27,6 28,12 29,17 27,23 24,26 17,29 10,27 6,25;P4:5,15 8,11 10,8 11,9 8,15 6,17;P4:18,13 20,10 21,6 24,4 27,7 28,12 26,10 24,7 22,8 21,12;P1:7,22 12,19 18,18 24,19 27,22 23,25 16,28 11,26;P6:14,20 16,17 18,16 20,18 20,22 18,24 15,23;L5:16,19 17,17 18,17;L3:9,22 12,24 16,25 20,25 24,23;L3:8,25 12,27 17,28 23,26'),
 'thunderhead_array':('storm',
 'P0:1,8 3,7 5,8 6,9 6,3 7,1 8,2 8,8 10,6 12,4 14,5 14,8 13,10 11,12 9,12 8,14 6,14 5,12 2,11;P2:2,8 4,8 5,9 7,10 7,3 8,3 8,10 11,8 13,5 13,8 12,10 10,11 8,11 7,14 6,13 6,11 3,11;L5:2,9 5,10 8,10 11,8 13,6;D6:7,2 12,6;L3:6,12 8,12 9,11',
 'P0:2,17 5,15 9,16 12,18 14,19 14,7 16,3 19,2 20,5 19,8 19,18 22,16 25,11 27,7 29,8 30,14 28,19 24,23 18,25 17,30 12,30 11,26 6,24 3,21;P2:3,17 6,16 9,17 13,20 15,20 15,7 17,4 19,3 19,6 18,8 18,20 22,18 26,12 27,8 28,9 29,14 27,19 24,22 18,24 16,29 13,29 12,25 6,23 4,20;P3:5,18 8,18 12,21 16,22 20,20 25,16 28,12 28,15 25,20 20,22 16,24 9,23 6,21;L5:4,18 9,19 13,22 18,22 23,19 27,15 28,11;L4:15,24 16,26 15,28;L4:16,10 17,7 17,5;D6:18,4 27,11 13,22'),
 'ashen_crown':('ash',
 'P0:1,7 2,4 4,7 5,8 6,4 8,2 10,4 10,8 12,7 14,4 14,9 13,12 11,14 4,14 2,12;P2:2,7 3,7 5,9 6,8 7,5 8,3 9,5 9,9 12,8 13,7 13,10 12,12 10,13 5,13 3,12;L5:3,8 5,10 7,9 8,5 9,9 11,10 13,8;P1:4,12 6,11 9,11 12,12 10,13 6,13;D6:8,11 8,12',
 'P0:2,15 3,9 6,11 8,15 11,16 12,11 14,6 17,3 20,6 22,11 22,16 25,14 28,9 30,10 30,17 28,24 23,29 9,30 5,27 3,22;P2:3,15 4,10 6,12 8,16 12,17 13,11 15,7 17,4 19,7 21,12 21,17 25,15 28,11 29,11 29,17 27,24 23,28 9,29 6,26 4,22;P4:5,15 7,17 10,20 13,20 16,14 16,9 17,7 19,10 19,16 22,20 25,18 28,14 28,17 25,23 21,25 12,26 8,24 6,21;L5:6,16 8,18 12,21 15,17 16,11 17,8 19,12 19,17 22,21 26,18 28,14;P1:8,24 12,22 19,22 24,23 23,26 20,28 12,28 9,26;P6:14,24 17,21 20,24 17,27 15,26;L3:8,26 12,28 19,28 24,26;D6:17,11 25,19'),

}


def key_digest(im):
    return sha256(str(im.size).encode()+b'\0'+im.convert('RGBA').tobytes()).hexdigest()


def sprite(key,n):
    group,small,large=ART[key]
    im=Image.new('RGBA',(n,n));d=ImageDraw.Draw(im)
    for op in {16:small,32:large}[n].split(';'):
        cmd,nodes=op.split(':')
        p=[tuple(map(int,v.split(','))) for v in nodes.split()]
        if cmd=='C':d.polygon(p,fill=(0,0,0,0));continue
        {'P':d.polygon,'L':d.line,'D':d.point}[cmd[0]](p,fill=BY_REALM[group][int(cmd[1])])
    audit(im)
    return im


def export(outfile,preview):
    review=Image.new('RGB',(740,560),'#192535');d=ImageDraw.Draw(review)
    title=ImageFont.load_default(size=17);label=ImageFont.load_default(size=13)
    d.text((19,14),'ORIGINS | Dungeon wayfinding sigils',font=title,fill='#eee9d8')
    d.text((19,40),'Exact old glyphs and independent 16 / 32 px revisions, shown at actual size.',font=label,fill='#adbac2')
    files={};proof={}
    for i,key in enumerate(ART):
        old=(old_final if key in ('whiteout_roost','thunderhead_array','ashen_crown') else old_mid)(key)
        if key_digest(old)!=PINS[key]: raise ValueError('before badge does not match retained art: '+key)
        x=18+(i%3)*238;y=74+(i//3)*234
        d.rounded_rectangle((x,y,x+222,y+210),radius=6,fill='#2a3d51',outline='#566977')
        d.text((x+10,y+8),key.replace('_',' ').title(),fill='#f0e8cc',font=label)
        new={n:sprite(key,n) for n in (16,32)}
        digests={}
        for n,im in new.items():
            path=f'Badges{n}/{key}.png';raw=png(im);files[path]=raw;digests[path]=sha256(raw).hexdigest()
        proof[key]={'reference_rgba_sha256':PINS[key],'redraw':digests}
        for j,(bg,ink) in enumerate((('#172438','#e0e4dc'), ('#e1dfd2','#243847'))):
            Y=y+37+80*j
            d.rectangle((x+9,Y,x+213,Y+73),fill=bg)
            d.text((x+18,Y+5),'Before',fill=ink,font=label)
            d.text((x+121,Y+5),'After',fill=ink,font=label)
            for n,off in ((16,22),(32,58)):
                a=old.resize((n,n),Image.Resampling.NEAREST);b=new[n]
                review.paste(a,(x+off,Y+39-n//2),a)
                review.paste(b,(x+100+off,Y+39-n//2),b)
                d.text((x+off,Y+54),str(n),fill=ink,font=label)
                d.text((x+100+off,Y+54),str(n),fill=ink,font=label)
    with ZipFile(outfile,'x') as z:
        for n,raw in sorted(files.items()):safe_add(z,n,raw)
        safe_add(z,'Proof.json',json.dumps({'scope':'wayfinding not inventory','runtime_mounted':False,
                  'badge_count':len(ART),'items':proof},indent=2).encode()+b'\n')
    with preview.open('xb') as f:review.save(f,format='PNG')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('zip',type=Path);p.add_argument('preview',type=Path)
    args=p.parse_args();export(args.zip,args.preview)
