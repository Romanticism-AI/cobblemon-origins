"""Legacy visual references only. Verify actual exported IDs and before pixels."""
from argparse import ArgumentParser
from hashlib import file_digest,sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
from PIL import Image,ImageDraw,ImageFont
from issued_material_sprite_batch import audit,png

ARCHIVE="052e38f4d8f70d00c3bd741a66bd48443c0a01f5656cd6820d3b7fe21a5e4c89"
NS="origins_archived_cave_ice_pool_review"
IDENTITIES={
 72:('Cavern Sail', 'Golbat', 'drop', 'wing', 'Bat_Wing'),
 371:('Borde de la capucha de Snorunt', 'Snorunt', 'drop', 'cloth', '-'),
 372:('Glacier Mask', 'Glalie', 'drop', 'crystal', '-'),
 451:('Snowdrop', 'Vanillite', 'drop', 'crystal', '-'),
 452:('Frost Spiral', 'Vanillish', 'drop', 'crystal', '-'),
 453:('Twin Icicle', 'Vanilluxe', 'drop', 'crystal', '-'),
 491:('Ice Filament', 'Snom', 'drop', 'wing', '-'),
 492:('Moonfrost Wing', 'Frosmoth', 'drop', 'wing', '-'),
 781:('Aleta de Dreepy', 'Dreepy', 'drop', 'scale', '-'),
 782:('Aleta cefálica de Drakloak', 'Drakloak', 'drop', 'scale', '-'),
 783:('Cresta de Dragapult', 'Dragapult', 'drop', 'scale', '-'),
 872:('Lily Canopy', 'Lombre', 'drop', 'leaf', '-'),
}
ENGLISH={
 72:'Cavern Sail',
 371:'Snorunt Hood Rim',
 372:'Glacier Mask',
 451:'Snowdrop',
 452:'Frost Spiral',
 453:'Twin Icicle',
 491:'Ice Filament',
 492:'Moonfrost Wing',
 781:'Dreepy Fin',
 782:'Drakloak Head Fin',
 783:'Dragapult Crest',
 872:'Lily Canopy',
}
# Independent hand-authored operations for the 16px and 32px grids.
DATA={
 72:(('#342b47', '#5d4c73', '#806f9b', '#ac93af', '#d7acc0'), 'P0:1,11 4,6 8,5 11,2 14,3 13,6 11,7 12,9 9,9 8,12 5,11 3,14;P1:2,11 5,7 8,6 11,3 13,4 12,6 10,7 11,8 8,8 7,11 5,10 3,13;P2:4,10 6,7 9,6 12,4 11,6 9,7 8,9 7,9 5,10;L3:5,9 7,8 9,6 11,5;L4:7,8 9,6;L1:6,8 7,10;L1:9,6 10,8', 'P0:2,23 7,13 14,10 22,5 26,3 30,6 28,10 24,13 26,17 21,16 18,17 16,23 12,22 9,20 6,26 3,29;P1:4,23 8,15 15,12 23,7 26,5 28,6 27,9 22,13 24,15 20,14 17,16 15,21 12,20 9,18 6,24 4,27;P2:7,21 11,15 16,13 23,9 27,6 25,9 21,12 18,13 15,18 14,20 11,18 9,17;L3:7,22 10,18 14,16 19,12 24,9;L4:13,17 15,16 18,13;L1:12,15 14,17 15,19;L1:17,13 19,15 21,15;L3:10,18 12,16 15,15'),
 371:(('#45383c', '#876752', '#b39a67', '#d3b575', '#efe19a'), 'P0:2,12 4,8 5,5 8,2 11,3 13,7 14,11 11,13 9,10 8,7 6,9 5,13 3,14;P1:3,12 5,8 6,5 8,3 10,4 12,7 13,11 11,12 10,10 9,7 8,6 6,8 5,11 4,13;P2:5,10 6,7 8,5 9,5 11,7 12,10 11,10 10,8 8,6 6,8;L3:6,7 8,5 10,6 12,9;L4:7,6 8,5', 'P0:3,25 7,18 9,12 14,7 18,3 23,6 27,12 29,19 29,23 25,27 21,25 19,20 17,14 13,16 10,22 8,28 5,29;P1:5,25 9,19 11,13 15,9 18,5 22,8 25,13 27,19 27,23 25,25 23,24 21,19 19,14 17,12 13,14 9,22 7,27 6,27;P2:9,23 12,16 14,12 17,9 20,10 23,13 25,19 24,22 22,18 20,14 17,11 14,13 12,17;L3:11,19 13,15 17,11 20,12 24,17;L4:13,15 15,13 17,11'),
 372:(('#33394b', '#667082', '#909aa4', '#c9d5d3', '#e5eee8'), 'P0:1,6 4,6 6,3 9,4 11,3 14,6 13,10 11,13 8,14 5,13 3,10;P1:2,6 5,7 6,4 9,5 11,4 13,6 12,10 10,12 8,13 5,12 4,9;P2:5,7 7,6 9,6 11,5 12,7 11,10 9,11 7,11 5,9;L3:5,8 7,9 8,10 10,9 12,7;L4:6,7 7,7 10,7 11,6;L0:5,8 7,9;L0:10,9 12,7;D4:7,8 10,8', 'P0:2,12 8,12 12,6 17,8 23,5 28,8 30,13 28,19 26,23 21,27 16,29 10,27 6,23 4,17;P1:4,13 9,14 13,8 18,10 23,7 27,10 28,13 26,19 24,22 20,25 16,27 11,25 8,22 6,17;P2:8,15 12,13 14,11 18,12 23,9 26,12 26,15 24,19 20,22 16,24 13,23 10,21;L3:10,17 14,19 16,20 19,19 22,17 25,14;L4:12,15 14,15 16,16 21,15 23,14;L0:10,16 13,18 15,18;L0:20,18 23,16 25,15;L3:12,15 14,16 15,17;L3:21,16 23,14;L1:16,22 19,22'),
 451:(('#304452', '#537785', '#87a9ae', '#b9d5d4', '#edeedc'), 'P0:4,9 3,7 5,6 5,4 7,4 9,2 10,4 13,5 12,8 10,10 10,12 8,14 6,12 6,10;P1:5,9 4,7 6,7 6,5 7,5 9,4 10,5 12,6 11,8 9,10 9,12 8,13 7,12 7,10;P2:6,7 7,6 8,6 9,5 11,6 10,8 8,9 7,8;L3:6,7 8,7 10,6;L4:7,7 9,6;L4:8,6 9,4;D3:9,9', 'P0:8,19 6,15 7,12 11,11 10,8 14,7 18,3 21,5 22,8 26,9 27,12 25,16 21,21 20,26 16,29 12,26 12,22;P1:9,18 8,15 9,13 13,12 12,9 15,9 18,5 20,6 20,9 25,11 25,13 23,16 19,20 18,25 16,27 14,25 14,21;P2:10,15 14,12 15,10 18,7 19,10 23,11 23,13 20,16 16,18 13,17;L3:11,15 14,15 17,13 19,11 21,12;L4:14,14 17,12 19,11;L4:16,11 18,9 19,8;L3:14,19 16,20 18,19;D4:21,13 16,15'),
 452:(('#374555', '#626f84', '#91a7b9', '#c0d4d8', '#edece6'), 'P0:3,5 6,2 10,2 13,4 14,7 11,9 7,8 6,9 8,10 11,10 10,13 6,14 3,12 2,9 4,7 3,6;P1:4,5 6,3 10,3 12,4 13,7 11,8 7,7 5,9 7,11 10,11 9,12 6,13 4,12 3,9 5,7 4,6;P2:5,5 7,4 10,4 12,5 12,6 10,7 7,6 5,7;L3:4,10 5,11 7,12 9,11;L4:6,5 8,4 10,4;L1:7,6 10,6;D4:11,5', 'P0:5,9 10,5 18,4 25,6 29,10 30,14 27,18 22,19 16,17 12,17 11,20 16,22 22,21 24,23 22,27 16,29 9,28 4,24 3,18 7,14 5,12;P1:7,9 11,7 18,6 24,8 27,11 28,14 26,16 22,17 16,15 11,15 9,20 15,24 22,23 22,25 21,26 15,27 9,26 6,23 5,18 9,14 7,11;P2:8,10 12,8 18,7 23,9 26,12 26,14 22,15 17,13 12,13 9,14;L3:6,20 9,23 14,25 19,25 22,24;L4:11,10 15,9 20,9 23,10;L1:11,14 15,14 20,15 25,14;L4:17,8 21,9 24,11'),
 453:(('#384657', '#648194', '#87adbd', '#b9d9dd', '#e4f1ec'), 'P0:1,4 4,2 8,2 10,4 13,3 14,5 13,9 11,14 8,12 8,8 6,8 5,12 3,14 2,9;P1:2,4 5,3 8,3 10,5 13,4 13,6 12,9 11,13 9,11 9,7 5,7 4,11 3,12 3,8;P2:3,5 6,4 8,4 10,6 12,5 12,7 11,9 11,11 10,10 10,7 7,6 5,6 4,8;L3:4,8 4,10 3,12;L4:10,7 11,9 11,11;L2:5,5 6,6;L4:4,8 4,10', 'P0:3,9 7,5 13,4 17,5 21,8 26,5 29,7 30,11 28,18 25,25 23,30 18,26 17,18 17,15 13,15 11,20 10,25 6,29 4,24 4,17;P1:5,9 8,7 13,6 17,7 21,10 26,7 28,9 28,11 26,18 23,27 21,26 19,24 19,18 19,14 13,13 12,15 9,21 9,25 7,27 6,23 6,17;P2:7,10 11,8 15,8 20,11 25,9 27,10 26,15 24,20 23,24 21,25 21,18 21,13 17,12 12,12 9,14;L3:8,16 8,21 7,24 7,26;L4:23,15 23,18 22,21 22,24;L2:10,10 13,11 16,11;L4:8,15 8,19 7,23;L3:22,12 24,11 26,10'),
 491:(('#344553', '#64798a', '#8babb0', '#b3d4d5', '#e2ede6'), 'P0:1,12 4,9 5,5 8,3 10,2 13,3 14,6 12,9 9,8 8,11 10,12 12,11 12,13 9,14 6,13 6,11 3,13;P1:2,12 5,10 6,6 8,4 10,3 13,4 13,6 12,8 9,7 7,11 8,13 10,13 11,12 11,13 9,13 7,12 7,10 3,12;P2:5,10 7,6 10,4 12,4 12,6 11,7 9,6 7,9;L3:5,10 7,8 9,6 11,5;L4:8,7 10,5;L3:7,9 9,8;D4:12,5', 'P0:3,24 8,19 10,13 13,9 18,5 23,4 27,5 30,9 29,13 25,17 21,16 19,14 16,17 14,22 18,25 22,25 26,23 27,25 24,28 19,29 13,27 11,24 11,21 7,25 3,28;P1:5,24 9,20 12,14 15,10 19,7 23,6 27,7 28,9 27,12 24,15 21,14 19,12 14,17 13,22 17,26 22,27 25,25 25,26 23,27 19,28 14,26 12,24 12,19 7,24 5,26;P2:9,21 13,15 16,11 20,8 24,7 27,8 27,10 25,13 23,13 20,11 16,14 13,18;L3:10,21 13,17 17,13 21,10 26,9;L4:17,13 20,11 23,9;L3:13,17 16,16 18,14 21,13;L4:23,8 25,8 26,9;D2:13,24'),
 492:(('#34314b', '#605e80', '#8f91ae', '#bac1ce', '#e4e5dc'), 'P0:2,12 4,8 6,7 8,4 11,2 14,3 14,6 13,9 11,10 12,12 10,14 7,13 6,11 4,13;P1:3,12 5,9 7,8 9,5 11,3 13,4 13,6 12,8 10,10 11,12 10,13 7,12 6,10 4,12;P2:5,10 7,8 9,6 12,4 13,4 12,7 10,9 8,10 10,12 8,11 6,10;L3:6,10 8,8 10,6 12,5;L4:8,9 9,7 11,6;L1:8,9 9,10;L1:10,6 11,7;D4:11,6', 'P0:3,24 7,17 12,14 17,9 22,5 26,3 30,5 30,10 28,15 25,18 22,19 25,23 25,26 22,28 18,29 13,27 10,23 7,26 4,28;P1:5,24 8,18 13,15 18,10 23,7 26,5 28,6 28,9 26,14 23,17 20,19 23,23 23,25 21,27 18,27 14,26 10,21 7,24 5,26;P2:7,22 11,18 16,14 21,10 26,7 28,7 26,11 24,14 21,16 17,19 19,22 22,25 19,26 15,24 13,21 10,21;L3:9,22 13,19 17,16 21,13 25,10;L4:14,18 16,15 19,13 23,11;L1:14,18 15,20 17,22 19,23;L1:19,14 21,16 23,16;L4:22,11 24,10 26,8'),
 781:(('#33434a', '#557a76', '#86a98c', '#b4c6a0', '#d5e1b8'), 'P0:2,12 4,8 6,7 8,3 11,2 13,4 12,7 14,8 12,11 9,12 7,14 5,13;P1:3,12 5,9 7,8 9,4 11,3 12,4 11,7 13,8 12,10 8,11 7,13 5,12;P2:5,11 7,9 9,6 11,4 11,6 10,8 12,8 11,10 8,10 7,12;L3:5,11 8,9 9,7 11,5;L4:8,9 10,7;L4:8,11 10,10;D2:11,5', 'P0:3,25 7,18 12,15 16,8 21,5 26,4 29,8 27,13 25,15 30,17 29,21 26,24 20,25 16,28 12,30 8,29;P1:5,25 8,20 13,17 17,10 22,7 26,6 27,8 25,13 22,15 27,17 28,18 27,21 24,23 19,23 15,27 12,28 8,27;P2:8,24 12,20 16,17 19,11 23,8 26,8 24,12 21,15 20,17 25,17 25,20 22,22 17,22 13,26 11,26;L3:8,25 12,22 16,19 20,14 24,10;L4:17,18 19,16 22,13;L4:18,22 21,21 25,19;L1:13,20 16,20 19,18'),
 782:(('#363c4d', '#5a6c83', '#8494a7', '#b4b2b0', '#d8d0af'), 'P0:1,7 4,4 7,3 10,4 14,3 14,7 11,10 8,11 6,14 4,12 4,9 2,10;P1:2,7 5,5 7,4 10,5 13,4 13,7 10,9 7,10 6,13 5,12 5,8 3,9;P2:4,7 7,5 10,6 12,5 12,7 10,8 8,9 7,10 6,11 6,8;L3:4,7 7,6 10,6 12,5;L4:7,7 9,7 11,6;L4:7,10 9,9 11,8', 'P0:2,14 7,9 13,6 19,7 23,8 29,5 30,8 30,13 28,17 22,21 17,22 13,25 11,29 8,26 7,21 8,18 4,21 2,18;P1:4,14 8,10 13,8 19,9 23,10 28,7 28,12 26,16 21,19 16,20 12,24 11,27 10,25 9,21 10,17 9,16 5,19 4,17;P2:6,14 11,11 14,10 19,11 23,12 27,10 26,13 23,16 19,18 15,18 12,21 11,24 11,21 12,16 9,15;L3:7,14 12,12 17,12 21,13 25,12;L4:12,13 16,13 19,14 21,13;L4:11,22 14,19 16,18 21,17;L1:15,15 20,15 25,13'),
 783:(('#3b3848', '#615b75', '#98a2a5', '#c1c3a3', '#f0d6aa'), 'P0:1,9 3,5 5,4 7,5 9,2 13,2 14,5 12,7 13,9 11,11 7,12 5,14 4,12 4,10 2,11;P1:2,9 4,6 5,5 7,6 10,3 13,3 13,5 11,7 12,9 10,10 7,11 5,13 5,11 6,9 3,10;P2:4,8 6,7 8,7 10,4 12,4 12,5 10,7 11,9 9,10 7,10 6,11 7,9;L3:5,8 8,8 10,6 12,5;L4:9,7 10,6;L4:9,9 11,9;D3:12,4', 'P0:2,19 5,12 9,8 13,9 16,12 21,5 25,3 29,5 30,8 28,12 25,14 28,16 28,20 25,23 19,24 14,25 10,28 8,29 6,25 9,20 6,21 3,23;P1:4,19 7,13 10,10 13,11 16,14 23,6 25,5 27,6 28,8 26,11 22,14 26,17 26,19 24,21 18,22 13,23 10,26 8,27 8,25 11,19 10,18 6,19 4,21;P2:6,18 9,14 12,13 16,16 21,11 25,7 27,8 25,11 21,14 24,17 24,19 20,21 16,21 12,23 10,25 11,22 13,18 10,17;L3:7,17 12,16 16,17 20,14 24,10 26,8;L4:17,16 20,14 23,11;L4:16,20 20,19 24,18;L3:23,11 25,10 27,8;L1:13,16 17,19 19,19'),
 872:(('#2d4136', '#4d6652', '#72936b', '#9bac77', '#ced29d'), 'P0:1,9 3,5 6,3 9,3 13,5 14,8 13,11 10,13 7,12 4,14 2,12;P1:2,9 4,6 7,4 9,4 12,6 13,8 12,11 10,12 7,11 4,13 3,12;P2:3,8 5,6 7,5 9,5 12,7 12,9 10,11 8,10 6,10 4,12;L3:4,8 6,7 9,7 12,8;L4:6,7 8,6 10,7;L2:6,9 7,10;L1:7,7 9,8', 'P0:3,18 6,11 11,7 16,6 22,7 27,10 30,15 30,19 27,24 22,27 17,27 14,25 10,28 6,29 4,26;P1:5,18 8,12 12,9 16,8 21,9 25,11 28,15 28,19 25,22 22,25 17,25 14,23 10,26 7,27 6,25;P2:7,17 10,13 14,10 18,10 22,11 26,14 26,17 25,20 21,23 17,23 14,21 11,22 8,25;L3:8,16 12,14 17,13 22,14 26,16;L4:12,15 15,14 17,13 21,14;L2:11,19 14,18 17,19 19,21;L1:17,13 20,16 23,17;L3:12,16 15,15 17,16'),
}

def draw(slot,n):
    pal,*grid=DATA[slot]
    dimg=Image.new("RGBA",(n,n));d=ImageDraw.Draw(dimg)
    for op in grid[{16:0,32:1}[n]].split(";"):
        mode,points=op.split(":")
        {"P":d.polygon,"L":d.line,"D":d.point}[mode[0]](
            [tuple(map(int,c.split(","))) for c in points.split()],fill=pal[int(mode[1])])
    audit(dimg);return dimg

def historic(pack,catalog):
    with pack.open("rb") as f:
        if file_digest(f,"sha256").hexdigest()!=ARCHIVE:raise ValueError("wrong retained ORIGINS-Models archive")
    data=catalog.read_bytes()
    if sha256(data).hexdigest()!="9f4efb71eee187c6d3c4e51e256f48434ee4fd1cdc73fac57f07f704cea19d4e":raise ValueError("wrong retained legacy catalogue")
    rows=json.loads(data)["items"]
    visuals={}
    with ZipFile(pack) as z:
        dispatch=json.loads(z.read("assets/minecraft/models/item/echo_shard.json"))["overrides"]
        for slot,(name,species,kind,shape,ref) in IDENTITIES.items():
            row=rows[str(slot)]
            claim=tuple(row.get(k) for k in ("name","species","kind","shape","ref","vanilla","cmd"))
            if claim!=(name,species,kind,shape,ref,"echo_shard",430000+slot):raise ValueError("wrong historical identity")
            model=f"origins_rpg:item/sprite/{slot}"
            exact=[r for r in dispatch if r["predicate"].get("custom_model_data")==430000+slot]
            if exact!=[{"model":model,"predicate":{"custom_model_data":430000+slot}}]:raise ValueError("wrong historical carrier route")
            if json.loads(z.read(f"assets/origins_rpg/models/item/sprite/{slot}.json"))["textures"]["layer0"]!=model:
                raise ValueError("wrong legacy sprite reference")
            member=f"assets/origins_rpg/textures/item/sprite/{slot}.png"
            raw=z.read(member)
            with Image.open(BytesIO(raw)) as im:visuals[slot]=(im.convert("RGBA"),member,sha256(raw).hexdigest())
    return visuals

def sheet(prior,after):
    im=Image.new("RGB",(740,58+230*((len(after)+3)//4)+8),"#17212e");d=ImageDraw.Draw(im)
    f=ImageFont.load_default(size=12);h=ImageFont.load_default(size=16)
    d.text((15,12),"ORIGINS | Archived cave, ice, and pool fauna drops: matched before/after",font=h,fill="#edf3fb")
    d.text((15,36),"Exact original pixels, nearest sampled at 16/32 | Separate native redraws at 1x",font=f,fill="#b7c9d9")
    for idx,(slot,pair) in enumerate(after.items()):
        x=12+181*(idx%4);y0=58+230*(idx//4)
        d.rounded_rectangle((x,y0,x+172,y0+214),radius=6,fill="#293749",outline="#4a5d73")
        d.text((x+8,y0+9),ENGLISH[slot],font=f,fill="#edf3fb")
        d.text((x+8,y0+26),str(430000+slot),font=f,fill="#b7c9d9")
        for j,(bg,color) in enumerate((("#162236","#e2edf5"),("#e2ddd0","#294151"))):
            y=y0+44+80*j
            d.rectangle((x+7,y,x+165,y+74),fill=bg)
            d.text((x+14,y+5),"Before",font=f,fill=color);d.text((x+94,y+5),"After",font=f,fill=color)
            for n,px,old in ((16,14,True),(32,42,True),(16,94,False),(32,120,False)):
                pic=prior[slot][0].resize((n,n),Image.Resampling.NEAREST) if old else pair[(n-16)//16]
                im.paste(pic,(x+px,y+37-n//2),pic)
                d.text((x+px+2,y+57),str(n),font=f,fill=color)
    return im

def export(archive,catalog,out):
    before=historic(archive,catalog)
    art={key:tuple(draw(key,n) for n in (16,32)) for key in IDENTITIES}
    out.mkdir(parents=True,exist_ok=False)
    files={}; manifest={}
    for code,(a,b) in art.items():
        model=f"assets/{NS}/models/item/{code}.json"
        lo=f"assets/{NS}/textures/item/{code}.png";hi=f"editable/{code}_32.png"
        files[model]=json.dumps({"parent":"minecraft:item/generated","textures":{"layer0":f"{NS}:item/{code}"}},separators=(",",":")).encode()
        files[lo],files[hi]=png(a),png(b)
        name,species,kind,shape,ref=IDENTITIES[code]
        manifest[code]={"name":name,"english_review_label":ENGLISH[code],"species":species,"kind":kind,"shape":shape,"carrier":"echo_shard",
                        "cmd":430000+code,"historical_reference_label":ref,"prior_texture":before[code][1],
                        "prior_png_sha256":before[code][2],"review_model":model,"native16":lo,"editable32":hi}
    files["Identity.json"]=json.dumps({"scope":"historical-only","archive_sha256":ARCHIVE,"items":manifest,
        "changes_active_pack":False,"mounted":False,"current_issuance_attested":False,
        "external_stock_import_in_new_drawings":False},indent=2,sort_keys=True).encode()+b"\n"
    with ZipFile(out/"ORIGINS-Archived-Cave-Ice-Pool-Drops-Editable.zip","x") as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    (out/"Archived-Cave-Ice-Pool-Drops-Before-After.png").write_bytes(png(sheet(before,art)))
    (out/"Identity.json").write_bytes(files["Identity.json"])

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ("archive","catalog","out"):p.add_argument(k,type=Path)
    a=p.parse_args();export(a.archive,a.catalog,a.out)
