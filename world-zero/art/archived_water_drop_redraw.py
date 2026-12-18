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
NS="origins_archived_water_review"
IDENTITIES={
 41:("Pico de Psyduck","Psyduck","drop","horn","-"),
 42:("Rubí frontal de Golduck","Golduck","drop","crystal","-"),
 251:("Escama de Magikarp","Magikarp","drop","scale","-"),
 252:("Gyarados Tail","Gyarados","drop","scale","Gyarados_Tail"),
 501:("Veil Thread","Frillish","drop","cloth","-"),
 502:("Royal Shroud","Jellicent","drop","cloth","-"),
 871:("Pond Leaf","Lotad","drop","leaf","-"),
 873:("Festival Frond","Ludicolo","drop","leaf","-"),
}
ENGLISH={41:"Psyduck Bill",42:"Golduck Forehead Ruby",251:"Magikarp Scale",252:"Gyarados Tail",
         501:"Veil Thread",502:"Royal Shroud",871:"Pond Leaf",873:"Festival Frond"}
# P = filled pixel polygon, L = one-pixel line, D = discrete accents.
# Both lattices have separately authored coordinates.
DATA={
41:(("#362e28","#5a4940","#907659","#af986d","#c9b17d","#e3cb95","#f5dda8"),
"P0:1,8 3,6 6,6 9,3 12,3 14,6 14,8 11,10 8,11 5,13 2,12;P2:2,8 4,7 6,7 9,4 12,4 13,6 13,8 10,10 7,10 5,12 2,11;P4:3,8 6,8 8,6 10,4 12,4 13,6 12,8 9,9 6,9 4,10 2,10;L5:4,8 6,8 8,7 10,5 12,5;L1:3,10 7,10 9,9 12,8;D6:4,8 11,5;D2:10,6 11,6",
"P0:2,17 5,13 11,13 16,9 19,6 24,5 28,8 30,12 29,16 25,20 18,21 14,24 8,27 4,26 2,23;P2:3,17 6,14 11,14 17,10 20,7 24,6 27,9 29,12 28,16 24,19 18,20 13,23 8,26 5,25 3,23;P4:4,17 7,15 12,15 17,11 20,8 24,7 27,9 28,12 26,15 23,17 18,18 13,19 8,21 4,21;P5:6,17 10,16 14,15 17,13 21,9 24,8 26,10 25,12 21,15 16,16 11,18 7,19;L6:7,16 11,16 15,14 19,12 22,9 24,9;L1:5,21 10,21 16,19 22,18 26,16;L3:6,24 10,24 14,22;D2:22,11 23,11"),
42:(("#3a2231","#68293e","#9a3651","#bf5066","#da6c79","#f0989a","#ffd0b8"),
"P0:3,6 7,2 10,2 13,5 14,8 11,12 8,14 5,12 2,9;P1:4,6 7,3 10,3 12,5 13,8 10,11 8,13 6,11 3,9;P3:4,6 7,3 10,3 12,5 11,8 8,10 5,9;P4:6,5 8,4 10,4 11,6 9,8 6,8 5,7;L6:6,5 8,4 10,4;L2:8,10 9,11 11,9;D5:5,7 11,5",
"P0:4,12 10,6 15,3 22,4 27,8 29,14 28,19 22,25 17,29 11,27 7,23 3,18;P1:5,12 11,7 15,4 21,5 26,9 28,14 27,19 21,24 17,28 11,26 7,22 4,18;P3:6,12 12,8 16,5 21,6 25,9 26,13 23,18 18,22 12,21 8,18;P4:8,12 13,9 17,7 21,7 24,10 24,13 21,16 16,18 11,17 8,15;L6:9,12 14,9 17,7 21,7;L2:16,22 18,25 22,22 26,18;L5:11,16 13,17 16,17;D5:23,11 18,8"),
251:(("#392a2a","#65423b","#8f5341","#b97050","#d99863","#efb880","#f5dca6"),
"P0:1,8 4,4 7,3 10,3 13,5 14,8 12,11 7,13 4,12 2,11;P2:2,8 5,5 7,4 10,4 12,5 13,8 11,10 7,12 4,11;P3:3,8 5,6 8,5 10,5 12,6 12,8 10,9 7,10 4,10;L5:4,8 6,6 9,5 11,6;L4:5,10 8,10 11,9;L1:6,11 8,11 11,10;D6:6,6 10,5",
"P0:2,16 7,9 13,6 20,5 25,7 29,11 30,16 27,21 22,24 15,27 9,26 4,23;P2:3,16 8,10 13,7 20,6 24,8 28,12 29,16 26,20 21,23 15,26 9,25 5,22;P3:5,16 9,11 15,8 20,7 24,9 27,13 27,16 24,19 19,21 14,23 9,23 6,21;P4:7,15 11,11 16,9 20,8 24,10 25,13 24,16 19,18 14,20 10,20 7,19;L6:9,14 13,11 17,10 21,9 24,11;L5:8,20 12,21 17,20 23,17 25,15;L1:10,24 15,25 21,22 25,20;D6:16,10 22,10"),
252:(("#202d3e","#32495d","#4c6e82","#649ba4","#89bec1","#b2d6cf","#d5ddbd"),
"P0:2,13 3,9 6,8 8,5 10,2 14,1 13,5 11,7 13,10 14,12 10,12 7,11 5,13 3,14;P2:3,12 4,9 7,9 9,6 11,3 13,2 12,5 10,7 11,9 13,11 10,11 7,10 5,12;P3:7,9 9,6 11,4 12,3 11,5 10,7 11,10 9,10;L5:9,6 11,4 13,2;L4:8,9 10,9 12,11;L1:5,10 6,11 5,12;D6:10,6 7,9 6,10",
"P0:3,26 5,19 10,17 13,16 17,11 21,6 29,2 29,6 27,10 24,14 22,15 24,18 28,22 29,25 24,26 18,24 13,22 10,24 6,28 4,29;P2:4,26 6,20 11,18 14,17 18,12 22,7 28,4 28,6 26,10 23,13 21,15 23,19 27,23 28,24 24,25 18,23 13,21 9,24 6,27;P3:12,18 15,16 19,11 23,7 27,5 26,8 23,12 20,15 21,18 25,23 22,22 18,21 15,20;L5:17,14 20,10 23,7 28,4;L4:16,19 21,19 24,21 27,24;L1:7,21 10,22 9,24 6,26;L1:10,19 12,20 11,22;L4:6,23 8,21 9,21;D6:20,12 24,8 10,20 13,19"),
501:(("#292742","#3e3c62","#5f5d84","#8887a7","#acaec7","#d1d9dd","#f0e5e4"),
"P0:1,10 3,7 6,6 7,3 10,2 13,3 14,6 13,8 10,9 8,8 6,9 7,11 10,11 11,12 10,14 6,14 3,13;P2:2,10 4,8 7,7 8,4 10,3 13,4 13,6 12,7 10,8 8,7 5,9 6,12 9,12 10,13 6,13 3,12;L4:3,10 5,8 7,8 9,6 9,4 11,3 13,4;L5:9,5 10,7 12,7 13,6;L4:4,10 5,12 8,13;D6:3,10 10,4",
"P0:2,21 4,16 9,13 14,12 16,7 20,4 25,3 28,5 30,9 29,13 26,16 22,17 18,15 14,16 10,17 8,20 10,23 15,24 19,23 22,25 21,28 16,29 9,28 5,26;P2:3,21 5,17 9,14 14,13 17,8 20,5 25,4 27,6 29,9 28,13 25,15 22,16 18,14 14,15 10,16 7,20 9,24 15,25 19,24 21,25 20,27 16,28 9,27 6,25;L4:4,22 5,18 10,15 14,14 18,9 21,6 25,5 28,8;L5:18,10 19,13 22,15 26,13 28,10;L4:7,20 8,23 11,25 15,26 19,25;L6:6,18 10,16 13,15;D6:22,6 27,12"),
502:(("#292c44","#414762","#5d6784","#7c90a5","#a0b2bd","#c4ceca","#e5d5ae"),
"P0:2,5 5,3 8,2 11,3 14,5 14,8 12,9 12,11 10,13 8,12 6,14 4,12 3,13 2,10 1,8;P2:3,5 6,4 8,3 11,4 13,5 13,8 11,9 11,11 10,12 8,11 6,13 4,11 3,12 3,9 2,8;P3:3,6 6,4 8,4 11,4 13,6 12,8 10,8 8,9 6,8 4,8;L5:4,6 7,5 10,5 12,6;L4:5,8 5,10 6,12;L1:9,8 9,10 10,11;D6:6,5 8,4 10,5",
"P0:3,11 8,7 13,4 18,3 23,5 28,8 30,12 29,17 27,19 27,24 23,28 19,26 15,29 11,27 8,29 5,26 4,22 2,19 1,15;P2:4,11 9,8 14,5 18,4 23,6 27,9 29,12 28,16 26,18 26,23 23,27 19,25 15,28 11,26 8,28 6,25 5,21 3,18 2,15;P3:5,11 10,8 15,6 18,5 23,7 27,10 28,13 26,16 22,17 18,18 13,17 8,16 4,15;P4:6,11 11,9 16,7 20,7 24,8 27,11 26,13 22,14 18,15 13,14 8,14 5,13;L5:8,11 13,9 17,8 21,8 25,10;L4:8,17 9,21 10,24 9,27;L1:14,18 15,22 15,25;L4:20,18 21,21 23,25;D6:12,9 17,8 21,9"),
871:(("#223528","#355238","#527149","#749457","#92ac68","#adbd79","#d0c78b"),
"P0:1,8 3,5 6,3 10,3 13,5 14,8 13,11 10,13 6,13 3,12 1,10;P2:2,8 4,5 7,4 10,4 12,6 13,8 12,11 9,12 6,12 3,11 2,10;P3:3,8 5,6 7,5 10,5 12,7 12,9 10,11 6,11 4,10;P0:7,9 10,11 11,12 10,13 8,12 6,10;L5:4,7 6,6 8,6 10,7;L4:7,8 9,7 11,7;D6:7,8",
"P0:2,15 6,10 11,7 17,5 23,6 28,10 30,15 29,20 25,24 19,26 12,27 7,25 3,22 1,19;P2:3,15 7,11 12,8 17,6 23,7 27,11 29,15 28,19 24,23 19,25 12,26 7,24 4,21 2,19;P3:4,15 8,12 13,9 17,8 22,8 26,11 28,15 27,18 23,22 18,24 12,24 8,22 5,20;P0:15,17 19,19 22,22 25,24 22,26 18,24 15,21 13,18;L5:6,15 10,12 14,11 18,11 22,12;L4:14,16 18,14 23,13;L4:13,16 10,17 8,19;D6:14,16 15,15"),
873:(("#273628","#41513a","#637445","#8b9951","#afad59","#c5bd69","#e4cf8c"),
"P0:1,13 4,10 5,7 5,4 7,2 8,4 9,4 11,1 12,3 11,4 14,3 14,6 12,7 13,8 11,9 11,10 8,11 5,12 3,14;P2:2,13 4,11 6,9 6,4 7,3 9,4 11,2 11,4 13,4 13,6 11,8 10,9 8,10 5,11;P3:6,8 7,5 9,5 11,3 11,5 13,5 11,7 9,9 7,9;L5:3,12 6,10 8,8 11,5;L4:8,8 9,6 10,5;D6:7,4 11,4",
"P0:2,28 9,23 12,18 10,14 11,10 14,6 16,8 17,6 18,3 21,4 22,7 25,2 27,3 27,6 30,7 29,10 26,12 29,13 26,15 26,17 22,20 18,22 12,24 5,29;P2:3,28 10,23 13,18 11,14 12,10 15,7 17,7 19,4 21,5 22,8 25,3 26,4 26,7 29,8 28,10 26,13 25,16 21,19 17,21 11,24 5,28;P3:12,14 14,10 17,8 19,6 21,7 21,10 25,5 26,7 28,8 27,10 25,12 23,16 19,18 15,19 13,17;L5:5,27 10,23 14,20 18,16 22,12 26,8;L4:14,17 15,13 17,10;L4:18,16 21,15 24,13;L3:20,14 20,11 20,8;D6:16,9 24,8")}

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
    im=Image.new("RGB",(740,526),"#17212e");d=ImageDraw.Draw(im)
    f=ImageFont.load_default(size=12);h=ImageFont.load_default(size=16)
    d.text((15,12),"ORIGINS | Archived water and bog drops: matched before/after",font=h,fill="#edf3fb")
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
    with ZipFile(out/"ORIGINS-Archived-Water-Bog-Drops-Editable.zip","x") as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    (out/"Archived-Water-Bog-Drops-Before-After.png").write_bytes(png(sheet(before,art)))
    (out/"Identity.json").write_bytes(files["Identity.json"])

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ("archive","catalog","out"):p.add_argument(k,type=Path)
    a=p.parse_args();export(a.archive,a.catalog,a.out)
