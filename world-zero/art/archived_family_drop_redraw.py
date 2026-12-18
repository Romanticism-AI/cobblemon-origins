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
NS="origins_archived_drop_review"
IDENTITIES={
 12:("Rolling Geode","Graveler","drop","ore","-"),
 13:("Fault Core","Golem","drop","ore","-"),
 32:("Crest Pennant","Pidgeotto","drop","feather","-"),
 33:("Gale Pinion","Pidgeot","drop","feather","-"),
 62:("Tideguard Shell","Wartortle","drop","shell","Squirtle_Hull"),
 63:("Placas del caparazón","Blastoise","drop","shell","-"),
 71:("Bat Wing","Zubat","drop","wing","Bat_Wing"),
 121:("Bee Sting","Weedle","drop","fang","Bee_Sting"),
}
# Separate authored polygons and pixel accents by canvas. P polygon, L
# one-pixel stroke, D point. The numbers address each material palette.
DATA={
12:(("#232835","#3a4350","#5b6269","#847b72","#a69784","#624e79","#926fa5","#c2a3c4","#ebd9cf"),
"P0:1,7 3,4 6,2 10,2 13,5 14,8 13,11 10,13 7,14 3,12 1,10;P2:2,7 4,4 7,3 10,3 12,5 13,8 12,11 9,13 5,12 2,10;P3:4,5 7,3 10,3 12,5 12,8 10,11 7,12 4,10 3,7;P1:5,6 8,4 10,5 11,7 10,10 7,11 5,9;P5:5,7 8,5 10,6 10,9 8,10 6,9;P6:6,8 7,6 8,8 9,6 10,8 8,10;D8:7,6 9,6;L4:4,5 6,4 8,4",
"P0:2,14 5,8 10,5 16,2 22,4 27,8 29,14 29,19 25,25 20,28 13,29 7,26 3,22;P2:3,14 6,9 11,6 16,3 22,5 26,9 28,14 28,19 24,24 19,27 13,28 7,25 4,21;P3:6,13 9,8 16,5 22,6 26,11 27,16 24,21 20,25 14,26 8,22 5,18;P1:8,13 12,9 16,7 21,8 25,12 25,17 22,22 17,24 12,23 8,20 7,16;P5:9,15 12,11 16,10 22,11 24,15 22,20 17,22 12,21 9,19;P6:10,17 12,13 14,12 16,17 18,11 20,13 21,17 23,15 21,20 17,22 12,21;L7:11,16 13,13 14,15;L7:17,16 18,12 19,14;L4:6,13 9,9 15,6 19,6;D8:13,13 18,12 22,16"),
13:(("#2b2927","#453b36","#655345","#89674c","#a98159","#be9765","#e0b979","#efd7a5"),
"P0:1,9 4,6 5,3 8,1 10,3 11,6 14,8 13,11 10,12 8,14 4,12 2,12;P1:2,9 5,7 6,4 8,2 10,4 10,7 13,8 12,10 9,11 8,13 4,11 3,11;P3:4,8 6,5 8,3 9,5 9,8 12,8 10,10 8,11 6,10 4,10;P4:5,8 7,6 8,4 9,6 8,8 10,9 8,10 7,9;L6:7,8 8,6 8,5;L5:5,9 7,9 8,10 10,9;D7:8,6",
"P0:2,19 8,13 9,7 16,2 21,5 24,11 24,14 29,17 27,22 22,23 17,29 10,27 7,24 3,24;P1:4,19 9,14 11,8 16,3 21,6 23,11 23,15 28,18 26,21 22,22 17,28 11,26 7,23 4,23;P2:6,19 11,15 12,9 16,6 20,7 22,12 21,15 25,18 21,21 16,25 12,24 8,21;P3:8,19 14,14 14,10 17,6 20,9 19,14 22,17 24,17 21,20 16,23 14,21 11,21;P5:12,18 15,14 16,10 18,8 19,11 18,15 21,18 18,20 16,21 14,19;L7:16,14 17,11 18,9;L5:9,19 13,19 16,21 19,19 22,18;L2:12,23 15,24 18,24;D6:16,16 21,17"),
32:(("#322526","#693b38","#93504a","#ba6458","#d87b63","#eda175","#f4c59b","#ecd3aa"),
"P0:1,13 5,9 4,6 6,2 8,3 8,6 10,5 12,1 14,3 14,6 12,9 9,11 6,11 3,14;P2:3,12 6,9 5,6 6,3 7,4 7,7 10,6 12,2 13,3 13,6 11,8 9,10 6,10;P3:6,8 6,4 7,5 7,7 9,7 11,5 12,3 13,4 12,6 10,8 7,9;L5:10,7 12,5 12,3;L7:2,13 5,11 7,9 9,8;D6:6,4 12,4",
"P0:2,27 7,22 11,17 8,13 8,9 11,4 15,3 16,6 15,11 17,13 21,11 24,5 27,2 29,5 29,10 27,15 23,19 18,22 12,24 8,26 5,29;P2:4,27 8,23 12,18 9,13 9,9 12,5 14,4 15,6 14,11 17,14 21,12 24,7 27,4 28,6 28,10 26,15 23,18 17,22 12,23 8,25;P3:11,13 10,10 12,6 14,5 13,9 14,13 17,16 21,14 24,10 27,5 27,9 25,14 22,17 18,19 14,21 12,18;P4:12,12 11,10 12,7 13,6 13,10 15,14 17,16 20,15 24,11 26,7 26,10 23,14 20,17 17,18 15,18;L5:20,16 24,12 26,8;L6:9,23 13,20 16,17 20,16 24,12;L7:4,27 9,23 13,20 16,17;D6:12,7 25,10"),
33:(("#26303b","#414954","#5f6c77","#849098","#a9b3ae","#ced3c4","#e8e6cd","#f7efcf"),
"P0:1,13 7,8 9,4 12,2 14,1 14,5 12,8 10,10 8,10 6,13 3,14;P2:3,12 7,9 9,5 12,3 13,2 13,5 11,8 9,9 7,10 6,12;P4:8,8 10,5 12,3 13,3 12,6 10,8;L5:8,9 10,7 12,4;L7:3,13 6,11 9,9 11,6;D6:9,6 11,4;D1:11,8",
"P0:2,28 6,24 10,20 14,16 15,12 19,8 23,5 29,2 29,7 27,11 26,14 23,17 21,19 17,20 14,24 10,25 6,28 3,29;P2:4,27 8,23 12,20 15,16 16,12 19,9 24,5 28,3 28,7 26,11 25,13 22,17 20,18 16,19 13,23 9,24;P4:13,18 16,14 18,11 23,7 27,4 27,7 25,10 22,13 20,15 17,17;P5:17,13 19,11 23,7 27,5 26,7 22,11 19,13;L6:13,20 17,17 21,13 25,9 27,6;L7:4,27 8,24 12,21 17,17 20,15;L2:20,13 21,11;D1:24,15 21,17"),
62:(("#283232","#38454a","#526374","#718695","#9badad","#c7c8ae","#e2d6af","#7d6b53","#a78c63"),
"P0:2,5 5,3 8,2 11,3 13,5 14,8 12,11 8,14 5,12 2,9;P4:3,5 6,3 8,3 11,4 12,6 13,8 11,11 8,13 5,11 3,9;P2:4,5 7,4 9,4 11,5 12,7 11,10 8,11 5,10 4,8;P8:6,6 8,5 10,6 11,7 10,9 8,10 6,9 5,7;L7:8,5 8,7 10,8;L7:6,7 8,7 8,10;L6:3,6 4,5 5,5;D5:10,11 8,12",
"P0:3,10 8,6 15,3 21,4 26,7 29,13 28,18 24,23 17,29 11,27 6,23 3,18;P4:4,10 9,7 15,4 21,5 25,8 28,13 27,18 23,22 17,28 11,26 7,22 4,17;P2:6,11 10,8 15,6 20,7 24,10 26,14 24,19 20,23 17,25 11,23 8,20 6,16;P8:9,12 13,9 17,8 22,10 24,14 22,19 18,23 14,22 10,19 8,15;L7:13,8 14,12 17,14 21,13 23,11;L7:17,14 17,19 18,23;L7:10,16 14,15 17,14;L6:6,10 9,8 12,7;L5:19,26 23,22 26,18;D3:12,23 7,17"),
63:(("#2c2b28","#493e33","#6d5140","#8b6850","#b0916d","#cfb787","#e7cf9d","#737979"),
"P0:1,9 3,6 6,5 8,2 11,2 13,4 14,7 13,10 10,13 7,14 4,12 2,12;P2:2,9 5,7 7,6 9,3 11,3 13,5 13,7 12,10 9,12 7,13 4,11 3,11;P4:7,5 9,3 11,3 13,5 12,7 9,8 7,7;P3:3,9 5,7 7,7 9,9 8,11 6,12 4,11;L6:8,5 10,4 11,4;L5:4,9 6,8 7,8;L1:8,7 10,6 12,7;L1:4,10 6,10 8,9;D7:10,10 12,8",
"P0:2,19 5,14 11,11 15,6 20,3 25,4 28,8 29,13 27,18 25,23 20,27 13,29 9,26 5,26 2,24;P2:3,19 6,15 11,12 15,7 20,4 24,5 27,8 28,13 26,18 24,22 20,26 13,28 9,25 5,25 3,23;P4:12,12 16,7 20,5 24,5 27,9 27,12 24,15 19,18 14,16 11,14;P3:4,20 7,16 12,14 17,16 20,20 18,24 14,27 9,25 5,24;P4:6,19 8,17 12,16 16,17 17,19 15,22 11,23 8,22;L6:15,10 18,7 21,6 24,7;L5:8,19 11,17 14,18;L7:20,22 24,19 26,16;L1:16,15 19,17 22,17;L2:14,13 18,10 22,10 25,12 23,15;L1:8,21 10,19 14,19 16,21 14,24;D5:24,11 12,23"),
71:(("#261e31","#493352","#715069","#966d89","#b28aa0","#c5a1aa","#e8bfbb"),
"P0:1,6 4,4 7,5 9,3 14,2 13,5 14,7 12,7 11,9 9,8 8,11 6,10 4,13 3,11 3,8;P1:2,6 4,5 7,6 10,4 13,3 12,5 13,6 11,7 10,8 9,7 8,10 6,9 4,11 4,8;P2:4,6 7,6 9,5 11,5 10,7 8,8 6,8 4,10;L4:2,6 4,5 7,6 10,4 13,3;L3:5,7 4,10;L3:7,7 8,9;D6:4,5 12,3",
"P0:2,12 7,8 11,7 15,9 20,5 28,3 29,5 26,10 28,13 24,13 22,18 19,16 16,22 13,20 10,25 7,23 4,26 4,21 5,17;P1:3,12 8,9 11,8 15,10 20,6 27,4 28,5 25,10 27,12 23,12 22,16 19,15 16,20 13,19 10,23 7,22 5,24 5,20 6,16;P2:6,12 10,10 15,11 20,8 25,7 23,11 20,13 17,15 14,18 11,17 8,21 6,21 7,17;L4:3,12 8,9 11,8 15,10 20,6 27,4;L3:8,11 7,16 6,21;L3:12,11 13,15 13,18;L3:17,10 18,13 19,15;L3:22,8 23,10 23,12;D6:9,9 25,5"),
121:(("#322929","#5e4235","#895a3e","#b58352","#dca76b","#f2c98e","#f9e0af"),
"P0:2,13 5,10 6,7 9,5 9,3 11,1 13,1 14,3 14,5 12,6 10,8 9,10 6,12 3,14;P2:3,13 6,10 7,7 10,5 11,2 12,2 13,3 13,5 11,6 10,8 8,10;P4:5,11 8,8 9,6 11,4 12,2 13,3 12,4 11,6 9,8 8,10;L6:9,6 11,4 12,2;L5:10,3 11,2 13,2;L1:10,5 12,5 13,4;L3:6,10 7,8;D5:9,8",
"P0:3,27 9,21 12,17 13,13 18,10 20,7 22,3 26,2 29,5 29,9 26,11 24,11 21,15 17,19 13,24 8,27 4,29;P2:4,27 10,21 13,18 14,14 19,11 21,7 23,4 26,3 28,5 28,9 25,10 23,11 20,15 16,19 12,24 7,27;P4:8,24 13,20 16,15 19,13 22,9 23,5 26,4 27,5 25,8 23,9 21,13 17,17 14,21 11,23;L6:17,14 20,11 22,8 24,5 26,4;L3:11,21 13,18 14,16;L3:16,19 18,17 20,14;D5:23,8 26,6")}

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
    d.text((15,12),"ORIGINS | Archived family drops: matched before/after",font=h,fill="#edf3fb")
    d.text((15,36),"Exact original pixels, nearest sampled at 16/32 | Separate native redraws at 1x",font=f,fill="#b7c9d9")
    for idx,(slot,pair) in enumerate(after.items()):
        x=12+181*(idx%4);y0=58+230*(idx//4)
        d.rounded_rectangle((x,y0,x+172,y0+214),radius=6,fill="#293749",outline="#4a5d73")
        d.text((x+8,y0+9),IDENTITIES[slot][0],font=ImageFont.truetype("DejaVuSans.ttf",11),fill="#edf3fb")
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
        manifest[code]={"name":name,"species":species,"kind":kind,"shape":shape,"carrier":"echo_shard",
                        "cmd":430000+code,"historical_reference_label":ref,"prior_texture":before[code][1],
                        "prior_png_sha256":before[code][2],"review_model":model,"native16":lo,"editable32":hi}
    files["Identity.json"]=json.dumps({"scope":"historical-only","archive_sha256":ARCHIVE,"items":manifest,
        "changes_active_pack":False,"mounted":False,"current_issuance_attested":False,
        "external_stock_import_in_new_drawings":False},indent=2,sort_keys=True).encode()+b"\n"
    with ZipFile(out/"ORIGINS-Archived-Family-Drops-Batch-Two-Editable.zip","x") as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    (out/"Archived-Family-Drops-Before-After.png").write_bytes(png(sheet(before,art)))
    (out/"Identity.json").write_bytes(files["Identity.json"])

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ("archive","catalog","out"):p.add_argument(k,type=Path)
    a=p.parse_args();export(a.archive,a.catalog,a.out)
