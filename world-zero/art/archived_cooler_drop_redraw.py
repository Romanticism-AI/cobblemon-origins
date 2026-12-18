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
NS="origins_archived_cooler_review"
IDENTITIES={
 81:("Cuerno frontal de Seel","Seel","drop","horn","-"),
 82:("Aleta caudal de Dewgong","Dewgong","drop","scale","-"),
 241:("Piel en espiral de Poliwag","Poliwag","drop","scale","-"),
 242:("Disco ventral de Poliwhirl","Poliwhirl","drop","scale","-"),
 243:("Fibra ventral de Poliwrath","Poliwrath","drop","scale","-"),
 311:("Snowroot Tusk","Swinub","drop","fang","-"),
 391:("Owl Feather","Hoothoot","drop","feather","Owl_Feather"),
 392:("Nightwatch Plume","Noctowl","drop","feather","Owl_Feather"),
}
ENGLISH={81:"Seel Forehead Horn",82:"Dewgong Tail Fin",241:"Poliwag Spiral Hide",
         242:"Poliwhirl Belly Disc",243:"Poliwrath Belly Fibers",311:"Snowroot Tusk",
         391:"Owl Feather",392:"Nightwatch Plume"}
# Hand-authored, independent coordinate palettes for both pixel grids.
DATA={
81:(("#27323c","#4b5e69","#728693","#a2b1b4","#c3cfc8","#dce1ce","#f9ecd4"),
"P0:2,12 5,8 8,6 11,3 13,1 14,2 13,6 11,9 9,11 6,13 4,14;P2:3,12 6,8 9,6 11,4 13,2 13,5 11,8 9,10 6,12 4,13;P4:5,11 7,8 10,6 12,3 13,2 12,5 10,7 8,9 6,11;L6:8,8 10,6 12,4 13,2;L3:4,12 7,11 9,9;D5:8,8 6,10",
"P0:3,25 6,21 10,17 15,13 19,9 23,6 28,2 29,4 28,9 25,14 22,19 17,23 11,27 5,29;P2:5,25 8,21 11,18 16,14 20,10 23,7 28,4 27,8 24,13 21,18 16,22 11,26 6,28;P3:7,25 10,21 14,17 19,13 24,8 27,5 26,9 23,13 20,16 16,20 11,24;P4:10,22 13,18 18,14 22,10 26,6 25,9 22,13 18,16 14,20;L6:13,19 17,15 20,12 24,9 27,5;L5:8,24 11,21 14,19;L2:7,26 11,25 15,22 18,20;D5:17,18 21,14"),
82:(("#283341","#3d576d","#588293","#82a5aa","#a5bec0","#c0d2cb","#e4e5cf"),
"P0:1,4 3,3 6,3 8,6 10,4 13,3 14,4 13,7 11,9 9,10 8,13 6,14 5,12 6,9 3,7;P2:2,4 5,4 8,7 10,5 13,4 12,7 10,9 8,9 7,12 6,13 6,11 7,9 5,8 3,6;P3:3,4 5,4 8,7 11,5 13,4 12,6 10,7 9,9 7,9 5,7;L5:3,5 5,5 7,7;L6:10,6 12,5;L4:7,9 6,12;D6:8,8",
"P0:2,9 5,6 11,6 15,10 17,13 21,9 27,6 29,7 29,10 27,15 24,18 20,20 17,21 16,24 14,28 11,29 9,27 10,24 12,20 10,18 6,16 4,13;P2:3,9 6,7 10,7 14,11 17,14 22,10 27,7 28,8 28,10 26,14 23,17 19,19 16,20 15,24 13,27 11,28 10,27 11,24 13,20 10,17 7,15 5,12;P3:5,9 8,8 11,9 16,14 18,15 21,12 27,8 27,10 25,13 22,15 18,18 15,20 12,19 9,15 7,13;L5:6,10 9,9 12,12 16,15;L6:22,12 25,10 27,9;L4:15,19 14,23 12,26;D6:18,15 13,14"),
241:(("#2e3a46","#425e70","#547e91","#7c9ea5","#abc4bb","#d0d6ba","#f4e9c8"),
"P0:1,7 3,5 3,2 5,2 7,4 9,3 11,3 13,6 14,9 12,12 9,12 7,14 4,13 3,11 2,11;P2:2,7 4,5 6,5 7,3 9,4 11,4 12,6 13,9 11,11 9,11 7,13 5,12 4,10 3,10;P3:4,6 7,4 10,4 12,6 12,9 10,11 7,12 5,10;L6:5,8 6,6 9,6 10,7 10,9 8,10 7,9 7,8 8,8;L4:3,8 4,6 6,5;L3:4,3 5,3 6,4;D3:6,11 10,10",
"P0:2,14 6,9 6,5 9,3 12,4 15,7 18,4 21,6 25,6 28,11 29,17 27,22 24,23 20,26 15,28 9,27 6,24 4,24 3,20;P2:3,14 7,10 10,10 14,5 17,4 21,7 24,7 27,11 28,16 26,21 23,22 20,25 15,27 10,26 7,23 5,23 4,19;P3:6,13 10,11 13,8 17,6 21,8 24,9 26,13 27,17 25,20 21,21 19,24 15,25 11,23 8,21 7,18;L4:6,14 10,11 13,9 16,8;L3:7,7 9,5 12,6 14,8;L6:9,16 10,13 13,11 17,11 21,12 23,15 22,18 19,20 16,21 13,20 12,18 13,16 16,15 18,16 18,17 16,18;L1:6,19 9,22 11,23;D5:9,15 22,15"),
242:(("#29323a","#474e52","#747e78","#a7a589","#c3ba9e","#d9ceb4","#f3e0b9","#476673"),
"P0:2,5 5,3 10,3 13,5 14,8 13,11 10,13 5,13 2,11 1,8;P1:2,7 4,5 6,4 10,4 13,6 13,9 12,11 9,12 5,12 3,11;P4:3,7 5,5 7,4 10,5 12,6 12,9 10,11 6,11 3,10;L6:4,7 6,5 9,5 11,7;L7:5,8 7,6 10,7 10,9 8,10 6,9 6,8 8,8;D2:11,10 4,9",
"P0:3,10 8,6 13,4 21,4 26,7 29,12 30,17 28,22 24,26 18,28 12,28 6,26 3,22 1,17;P1:4,11 9,7 14,5 21,5 25,8 28,13 29,17 27,21 23,25 18,27 12,27 7,25 4,21 2,17;P4:5,11 10,7 15,6 21,6 25,9 28,14 28,17 25,22 20,25 13,26 7,24 4,21 3,17;P5:6,11 10,8 16,7 21,7 25,10 27,14 27,17 24,21 20,23 13,24 8,22 5,20 4,17;L6:6,12 10,8 15,7 20,7 24,9;L7:8,15 10,12 15,10 20,11 23,14 23,17 21,20 17,21 13,20 10,18 10,16 13,14 16,14 19,15 19,17 17,18 15,17;L3:8,22 13,24 18,24 22,22;D2:5,19 24,19"),
243:(("#263a45","#314f5b","#48717c","#679a9e","#8bb9ab","#c2cead","#e5dbb7"),
"P0:1,9 3,6 8,4 11,2 14,3 13,6 13,8 11,10 11,12 6,13 3,14 1,12;P1:2,9 4,7 8,5 11,3 13,3 12,6 12,8 10,10 10,11 6,12 3,13 2,12;L3:2,10 5,8 9,5 12,4;L5:3,9 6,7 10,5 13,3;L2:3,11 7,9 10,7 12,6;L4:2,12 6,11 9,9 12,8;L6:3,12 6,11 9,10 10,9;D4:5,9 7,8",
"P0:2,20 6,15 11,12 17,10 22,6 27,3 29,5 27,10 28,13 26,17 23,19 22,23 17,24 12,27 7,28 4,29 2,26;P1:3,20 7,16 11,13 17,11 23,7 27,4 28,5 26,10 27,13 25,16 22,19 21,22 16,23 12,26 7,27 4,28 3,26;L3:3,21 8,17 12,15 16,13 20,10 24,8 27,5;L5:5,19 9,16 13,13 18,12 22,9 27,5;L3:4,23 8,21 13,18 17,16 21,13 25,11;L4:4,25 8,23 13,20 17,19 22,16 26,14;L6:6,25 10,23 15,21 19,19 23,17;L4:6,27 11,25 15,23 20,21 22,19;D3:13,16 18,18"),
311:(("#332d29","#625248","#887866","#b49c78","#d8be91","#f0d6a4","#fde7be"),
"P0:2,3 5,2 8,3 9,6 8,9 9,10 11,10 13,8 14,9 13,12 11,14 8,14 5,12 3,9 2,7;P2:3,4 5,3 7,4 8,6 7,9 8,11 10,12 12,10 13,10 12,12 11,13 8,13 5,11 4,8;P4:3,4 5,3 7,4 7,6 6,9 7,11 9,12 11,12 12,11 11,13 8,13 6,11 5,9 5,6;L6:4,4 5,4 6,5 6,7;L5:7,11 9,12 11,12;D1:6,5 4,7",
"P0:4,6 8,3 13,3 17,6 18,11 16,16 16,19 19,22 22,22 26,19 29,17 30,19 28,24 24,28 19,29 13,28 8,24 5,19 4,13;P2:5,6 9,4 13,4 16,7 17,11 15,16 15,19 18,23 22,23 27,20 29,18 29,20 27,24 23,27 18,28 13,27 9,23 6,18 5,13;P4:6,6 9,5 13,5 15,7 16,11 14,15 14,19 17,23 20,25 23,25 27,22 25,26 22,27 17,27 12,24 9,20 8,16 9,12 8,9;L6:7,6 10,5 13,6 15,8 15,11;L5:13,16 13,19 16,23 18,24 22,25;L3:11,21 14,24 18,26;D2:9,14 10,12"),
391:(("#342c2d","#51423e","#765f4b","#967e61","#b8a27a","#dac49a","#f0dcb0"),
"P0:2,13 5,10 5,7 7,4 10,2 13,2 14,4 13,7 11,10 8,11 5,12 3,14;P2:4,12 6,10 6,7 8,4 10,3 12,3 13,4 12,7 10,9 7,10;P4:7,7 8,5 10,4 12,3 12,5 11,7 9,9 7,9;L1:7,6 9,6 11,7 12,6;L2:6,8 8,8 10,9;L6:3,13 6,10 8,8 11,5;D5:11,4 9,5",
"P0:4,27 8,22 9,17 12,11 15,7 21,4 26,4 29,7 29,11 26,17 22,21 16,24 11,25 7,28 5,29;P2:5,27 9,22 10,17 13,11 16,8 21,5 26,5 28,7 28,11 25,16 21,20 16,23 11,24 7,27;P4:11,17 13,12 17,8 21,6 25,6 27,8 27,10 25,14 21,18 16,22 12,22;L1:13,13 18,13 22,15 25,15;L2:13,14 17,14 21,16 24,16;L1:12,17 17,17 20,19 22,19;L2:12,18 16,18 19,20 21,20;L5:17,9 21,7 25,7;L6:5,27 9,23 14,19 18,15 22,10 25,8;D5:18,11 23,9"),
392:(("#262735","#41435a","#5b5e77","#827b91","#aa96a2","#c7abac","#eed2b8"),
"P0:1,13 5,10 6,6 8,4 11,4 13,1 14,2 14,6 12,9 10,9 8,12 5,12 3,14;P2:3,12 6,10 7,6 9,5 11,5 13,2 13,5 11,8 9,8 8,11 5,11;P3:7,8 8,6 10,6 12,5 13,3 12,7 10,8 8,10;L5:8,7 10,6 12,5;L6:2,13 5,11 8,9 11,6;D4:11,7 8,8",
"P0:2,27 7,23 12,18 13,12 16,8 20,7 23,7 26,3 29,2 29,8 28,12 25,16 22,17 20,19 16,20 13,24 9,25 6,28 3,29;P2:3,27 8,23 13,19 14,12 16,9 20,8 23,8 27,4 28,3 28,8 27,12 24,15 21,16 19,18 15,19 12,23 9,24 6,27;P3:12,18 15,13 17,10 21,10 23,9 27,5 27,8 26,11 23,14 19,16 16,17 14,19;L5:16,12 20,11 23,10 26,7;L4:14,15 18,14 22,13;L6:4,27 8,24 13,20 17,16 21,13 25,9;L1:19,18 22,16 24,14;D5:18,11 23,10")}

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
    d.text((15,12),"ORIGINS | Archived cooler family drops: matched before/after",font=h,fill="#edf3fb")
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
    with ZipFile(out/"ORIGINS-Archived-Cooler-Family-Drops-Editable.zip","x") as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    (out/"Archived-Cooler-Drops-Before-After.png").write_bytes(png(sheet(before,art)))
    (out/"Identity.json").write_bytes(files["Identity.json"])

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ("archive","catalog","out"):p.add_argument(k,type=Path)
    a=p.parse_args();export(a.archive,a.catalog,a.out)
