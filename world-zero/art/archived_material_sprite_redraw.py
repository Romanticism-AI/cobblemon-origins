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
NS="origins_archived_material_review"
IDENTITIES={
 11:("Basalt Knuckle","Geodude","drop","ore","-"),
 21:("Rat Tail","Rattata","drop","tail","Rat_Tail"),
 31:("Dawn Quill","Pidgey","drop","feather","-"),
 61:("Squirtle Hull","Squirtle","drop","shell","Squirtle_Hull"),
 4000:("Copper",None,"node","ore",None),
 4003:("Oak",None,"node","wood",None),
 4006:("Flax",None,"node","leaf",None),
 4024:("Resina",None,"secondary","orb",None),
}
# Coordinates are authored separately for each lattice. Tiny structural
# material marks, not decoration. P polygons, L one-pixel strokes, D pixels.
DATA={
11:(("#22252a","#353942","#4d5660","#6c7178","#999a91","#b7ad96"),
 "P0:1,9 2,6 4,5 4,3 6,2 8,4 10,2 12,3 12,5 14,6 14,9 12,12 9,14 4,13 2,12;P1:2,9 4,7 7,5 9,7 12,8 13,9 11,11 8,13 4,12 3,11;P2:4,5 5,3 7,3 8,5 10,3 11,3 12,5 13,6 13,8 11,8 9,6 7,7 5,6 3,8 2,8;L4:5,4 6,3 7,4;L5:9,5 10,3 11,4;L3:9,7 10,8 12,8;L2:5,11 7,9 8,8;D4:3,7 12,6 5,9",
 "P0:2,21 4,13 8,11 9,7 13,4 16,5 18,8 21,4 24,5 26,8 26,11 29,13 29,17 26,23 20,27 12,29 6,27;P1:4,20 7,14 11,10 15,13 19,15 25,16 27,19 24,23 18,25 11,27 6,25;P2:7,14 11,7 14,5 17,8 21,5 25,9 28,14 25,16 19,16 15,12 11,15;P3:10,11 13,7 15,7 17,10 20,8 22,7 24,9 23,12 18,13 14,11;L5:11,8 14,6 16,8;L4:20,7 22,6 25,9;L3:4,16 7,13 10,13;L3:24,13 26,12 28,14;L3:13,14 17,16 21,17 24,17;L2:7,22 12,24 16,24;D4:9,17 10,18 18,23"),
21:(("#312535","#493348","#74475d","#9d647c","#c48390","#e1a4a2"),
 "P0:2,5 4,5 6,8 8,11 10,11 12,9 12,6 10,5 9,3 10,2 13,3 14,6 14,9 12,12 9,14 6,13 4,10 3,8;P2:3,6 5,8 7,11 9,12 12,10 13,7 12,5 11,4 12,4 13,5 13,9 11,12 9,13 6,12 4,9;L4:3,6 5,8 6,10 8,12 9,12 12,10 13,7;D5:3,6 7,11;D3:6,10 10,12 13,5",
 "P0:3,9 5,9 8,13 11,18 15,23 19,24 23,20 25,15 24,10 21,9 18,7 19,4 23,3 26,5 28,10 29,15 27,21 23,25 19,28 13,28 8,24 6,18 4,14;P2:4,10 7,15 11,21 15,25 19,26 24,22 27,16 27,11 25,7 22,5 20,6 23,7 26,11 26,16 24,20 19,25 14,24 10,20 7,15;L4:4,10 7,14 10,19 14,24 18,25 22,23 25,19 27,15 26,10;L5:5,11 8,16 10,19;D3:10,21 13,24 17,26 21,25 24,22 26,18 27,14 24,8"),
31:(("#322922","#654637","#986447","#c19062","#d9b278","#f0d8a0","#fdefc8"),
 "P0:2,13 3,10 6,7 6,4 10,2 14,1 14,5 12,8 11,11 8,12 5,12 3,14;P2:4,10 7,7 7,5 10,3 13,2 13,5 11,7 10,10 8,11 6,10;P3:7,5 10,3 13,2 12,5 10,6 9,8 7,7;L5:3,13 7,9 10,6 13,3;L4:8,7 9,5;D6:12,3 4,12;D1:10,9",
 "P0:3,26 6,20 11,15 11,10 15,6 22,4 29,2 28,9 24,15 22,21 16,25 11,25 6,28 3,29;P2:6,22 12,16 12,11 16,7 22,5 28,3 26,9 22,14 20,20 15,23 11,23;P3:13,11 16,8 22,6 27,4 26,7 22,10 20,13 17,15 14,15;P4:17,8 22,6 26,5 23,8 18,11;L5:4,27 8,23 12,20 16,16 21,11 26,6;L6:7,24 11,21 16,16 19,13;L1:15,20 19,19 21,17;L4:14,12 16,10 17,9;D5:18,8 23,6"),
61:(("#292923","#463b2f","#6d5140","#926445","#ba8655","#dfb87a","#f1d694","#9cbbab"),
 "P0:1,8 3,4 6,2 10,2 13,5 14,8 12,12 9,14 5,13 2,11;P5:2,8 4,5 7,3 10,3 12,6 13,8 11,11 9,13 5,12 3,10;P2:3,8 5,5 7,4 10,4 12,7 11,10 8,11 5,10;P4:5,6 7,5 9,5 10,7 9,9 7,10 5,8;L1:5,6 6,7 5,9;L1:9,5 8,7 10,8;L6:3,8 4,6;L7:4,11 6,12 9,13 11,11;D6:5,11 11,10",
 "P0:2,15 5,9 10,5 15,3 21,4 26,8 29,14 29,18 25,24 20,28 13,29 7,26 3,22;P5:3,15 6,10 11,6 15,4 20,5 25,9 28,15 28,18 24,23 19,27 13,28 8,25 4,21;P2:5,15 8,10 13,7 17,6 22,8 26,13 26,17 24,21 19,25 14,25 9,23 6,20;P4:9,13 13,10 18,9 22,12 23,16 20,21 15,23 10,20 8,17;L1:8,11 12,13 11,18 10,20;L1:17,7 17,10 16,14 20,16 24,16;L1:16,14 11,16;L1:20,16 18,20 19,24;L6:5,13 7,10 10,8;L6:11,26 14,27 17,26;L7:7,23 10,26 14,27 17,27 22,24;D3:14,12 12,20 23,19"),
4000:(("#2e2d2a","#4b4136","#6a4b38","#96634c","#bc7754","#e4a373","#678066","#93a680"),
 "P0:1,10 3,6 6,6 8,3 12,4 13,7 14,11 11,13 5,13;P1:2,10 4,7 6,7 9,4 12,5 13,8 13,11 10,12 4,12;P3:4,8 7,7 9,4 11,5 12,8 10,10 7,9 5,11 3,10;L5:4,9 6,8 8,7 9,5 11,5;L4:7,11 10,10 12,8;D6:3,10 6,10 12,9;D7:6,9 10,8",
 "P0:3,20 7,13 12,14 15,9 19,6 24,7 27,12 29,19 27,24 21,27 12,26 7,27 3,24;P1:4,20 8,14 12,15 16,10 19,7 24,8 26,12 28,19 26,23 21,26 13,25 7,26 4,23;P2:6,20 9,16 13,16 17,11 21,8 25,11 26,15 24,20 20,23 14,22 9,24;P3:8,20 11,18 15,16 18,12 20,9 24,9 25,12 25,15 23,17 18,17 14,20 10,22;L5:9,20 13,18 16,16 19,13 21,10 23,10;L4:10,22 13,21 16,20 19,18 23,16 25,13;L6:6,22 10,23 12,22;L6:23,19 25,18 26,16;D7:13,21 20,17 10,23"),
4003:(("#30251e","#4a3829","#684c37","#87674b","#a47b58","#c09b6a","#dfb989"),
 "P0:1,9 3,6 8,3 12,2 14,4 14,7 12,9 6,13 3,13 1,11;P2:2,9 4,7 9,4 12,3 13,4 13,7 11,8 5,12 3,12 2,11;P3:3,8 7,6 10,4 12,3 12,5 8,7 5,9 4,10;L1:6,10 9,8 12,7;P5:2,9 4,8 6,9 6,11 4,12 2,11;P6:3,9 4,9 5,10 4,11 3,11;D3:4,10",
 "P0:2,19 5,14 10,10 19,6 24,4 28,5 30,9 29,14 26,17 18,21 12,26 7,28 3,26;P2:3,19 6,15 10,11 19,7 24,5 27,6 29,9 28,14 25,16 17,21 11,25 7,27 4,25;P3:5,16 10,12 17,9 23,6 27,6 27,8 22,9 17,12 12,15 7,17;L4:7,15 13,12 19,9 24,7;L1:9,22 14,19 20,16 25,14 27,12;L1:12,24 19,20 24,17;P5:3,19 6,17 9,17 12,20 12,23 9,26 6,26 3,24;P6:4,19 7,18 9,19 11,21 10,24 8,25 6,24 4,22;L4:6,20 8,19 10,21 9,23 7,23 6,22;D3:8,21"),
4006:(("#2b3b37","#48634e","#65846a","#85a973","#b1ba80","#646c93","#8999bd","#ccd1e9"),
 "L0:3,13 8,8 11,4 13,2;L0:4,14 8,10 10,7 11,5;L0:2,12 5,9 6,6 8,3;L2:3,12 7,8 10,5 12,3;L3:4,13 8,10 11,6;L4:5,12 8,10 10,7;L3:3,12 5,9 7,5;P2:7,9 7,7 9,6 9,8;P5:10,4 11,2 13,2 14,3 13,5 11,5;D7:12,3;P6:7,3 8,2 9,3 8,4;D4:4,12 5,11",
 "L0:5,26 11,20 17,14 22,7 27,4;L0:6,28 12,22 17,18 22,11 23,8;L0:4,24 9,20 12,13 15,7 17,4;L2:5,25 10,20 15,14 21,9 26,5;L3:6,27 12,22 16,18 20,12 22,9;L3:5,24 9,19 12,13 15,7;P2:11,17 10,13 12,10 13,15;P3:16,16 18,12 22,11 20,15;P2:8,21 7,20 9,17 11,17;P5:21,7 23,4 27,3 29,5 29,7 26,10 23,10;P6:22,7 24,5 27,4 28,6 26,8 24,8;D7:25,5 27,6;P5:14,6 15,3 18,2 20,4 18,7 16,8;P6:15,5 16,4 18,3 18,5 17,7;D7:17,4;D4:6,25 8,24 11,21"),
4024:(("#402b24","#71432b","#986039","#c18641","#dea34c","#edc56e","#f8e4a0"),
 "P0:3,10 4,7 7,5 8,2 10,3 11,5 13,7 14,10 12,13 9,14 5,13;P2:4,10 5,7 8,5 9,3 10,4 11,6 13,8 13,10 11,12 8,13 5,12;P3:5,9 6,7 8,6 9,4 11,6 13,9 12,11 9,12 6,11;P4:6,8 8,7 9,5 10,6 9,9 7,10 6,10;L6:6,8 8,7 9,6;D5:11,10 9,11 5,11",
 "P0:5,21 6,16 10,12 14,9 17,3 20,4 22,6 23,11 27,15 29,20 27,24 22,28 16,29 10,27 6,25;P2:6,21 7,17 11,13 15,10 18,4 20,5 21,7 22,12 26,16 28,20 26,23 21,27 16,28 10,26 7,24;P3:7,20 9,16 13,13 16,10 18,6 20,6 21,10 23,14 26,17 27,20 25,23 21,25 16,26 11,24 8,22;P4:10,17 13,15 17,12 18,8 20,8 20,12 19,16 15,19 11,20 9,19;L6:10,16 14,13 17,11 18,8;L5:19,23 22,22 25,20;L2:9,23 13,25 17,26;D6:11,17 12,15;D5:14,22 21,20")}
def draw(slot,n):
    pal,*grid=DATA[slot]
    dimg=Image.new("RGBA",(n,n));d=ImageDraw.Draw(dimg)
    for op in grid[{16:0,32:1}[n]].split(";"):
        mode,points=op.split(":")
        {"P":d.polygon,"L":d.line,"D":d.point}[mode[0]](
            [tuple(map(int,c.split(","))) for c in points.split()],fill=pal[int(mode[1])])
    audit(dimg);return dimg

def historic(pack,catalog,identities=IDENTITIES):
    with pack.open("rb") as f:
        if file_digest(f,"sha256").hexdigest()!=ARCHIVE:raise ValueError("wrong retained ORIGINS-Models archive")
    data=catalog.read_bytes()
    if sha256(data).hexdigest()!="9f4efb71eee187c6d3c4e51e256f48434ee4fd1cdc73fac57f07f704cea19d4e":raise ValueError("wrong retained legacy catalogue")
    rows=json.loads(data)["items"]
    visuals={}
    with ZipFile(pack) as z:
        dispatch=json.loads(z.read("assets/minecraft/models/item/echo_shard.json"))["overrides"]
        for slot,(name,species,kind,shape,ref) in identities.items():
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

def sheet(prior,after,identities=IDENTITIES):
    im=Image.new("RGB",(740,526),"#17212e");d=ImageDraw.Draw(im)
    f=ImageFont.load_default(size=12);h=ImageFont.load_default(size=16)
    d.text((15,12),"ORIGINS | Archived materials: matched before/after",font=h,fill="#edf3fb")
    d.text((15,36),"Exact original pixels, nearest sampled at 16/32 | Separate native redraws at 1x",font=f,fill="#b7c9d9")
    for idx,(slot,pair) in enumerate(after.items()):
        x=12+181*(idx%4);y0=58+230*(idx//4)
        d.rounded_rectangle((x,y0,x+172,y0+214),radius=6,fill="#293749",outline="#4a5d73")
        d.text((x+8,y0+9),identities[slot][0],font=f,fill="#edf3fb")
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
    with ZipFile(out/"ORIGINS-Archived-Materials-Batch-One-Editable.zip","x") as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    (out/"Archived-Materials-Before-After.png").write_bytes(png(sheet(before,art)))
    (out/"Identity.json").write_bytes(files["Identity.json"])

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ("archive","catalog","out"):p.add_argument(k,type=Path)
    a=p.parse_args();export(a.archive,a.catalog,a.out)
