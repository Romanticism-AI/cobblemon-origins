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
NS="origins_archived_forest_review"
IDENTITIES={
 151:("Bulb","Bulbasaur","drop","bud","Bulb"),
 153:("Canopy Bloom","Venusaur","drop","bud","Bulb"),
 211:("Silk Vein","Caterpie","drop","wing","Butterfly_Wing"),
 212:("Chrysalis Film","Metapod","drop","wing","Butterfly_Wing"),
 213:("Butterfly Wing","Butterfree","drop","wing","Butterfly_Wing"),
 221:("Mushroom","Paras","drop","bud","Mushroom"),
 222:("Lámina de hongo de Parasect","Parasect","drop","leaf","-"),
 231:("Hoja de Oddish","Oddish","drop","leaf","-"),
 232:("Somber Petal","Gloom","drop","leaf","-"),
 691:("Espora de Shroomish","Shroomish","drop","orb","-"),
}
ENGLISH={151:"Bulb",153:"Canopy Bloom",211:"Silk Vein",212:"Chrysalis Film",
 213:"Butterfly Wing",221:"Mushroom",222:"Parasect Fungal Lamina",231:"Oddish Leaf",232:"Somber Petal",691:"Shroomish Spore"}
# These hand-authored operations describe different native grids. No resize
# or automatic recolor makes any after pixel. P polygon, L line, D point.
DATA={
151:(("#23352b","#375344","#527950","#70955d","#93b172","#bacc87","#d7db9f"),
"P0:2,8 4,6 6,5 6,2 8,1 10,3 10,5 12,6 14,9 13,12 10,14 6,14 3,12;P1:3,8 5,6 7,5 7,2 8,2 9,3 9,6 11,7 13,9 12,12 10,13 6,13 4,11;P3:4,8 6,6 7,5 7,3 8,2 9,4 8,6 11,7 12,9 11,11 8,12 5,11;P2:5,10 7,8 9,8 11,10 10,12 7,13;L5:5,8 6,7 8,6 8,3;L4:9,7 11,8 11,10;D6:6,8",
"P0:4,17 8,12 13,10 13,5 16,2 20,4 22,8 20,11 24,13 28,17 29,21 26,26 20,29 13,29 8,27 4,24 3,21;P1:5,17 9,13 14,11 14,5 16,3 20,5 21,8 19,11 23,14 27,17 28,21 25,25 20,28 13,28 8,26 5,23 4,21;P3:7,17 11,13 15,11 15,6 17,4 19,6 19,9 17,12 22,14 26,18 27,21 23,24 19,26 13,26 9,24 6,21;P2:8,21 12,17 15,16 19,16 23,19 24,22 20,26 14,27 10,25;L5:8,17 12,13 15,11 16,8 17,5;L4:18,12 21,14 23,17 24,20;L4:11,22 14,20 17,19;D6:10,16 16,8"),
153:(("#3b2838","#644052","#94566b","#bf7280","#df9b8e","#e9bc9a","#f0ce90","#879064"),
"P0:1,7 3,4 6,4 7,2 10,2 11,4 13,4 14,7 13,9 14,11 12,13 9,13 7,14 5,12 3,12 2,10;P3:2,7 4,5 6,5 8,3 10,3 11,5 13,5 13,7 12,8 13,10 12,12 9,12 7,13 5,11 3,11 3,9;P2:4,7 7,6 9,5 12,6 11,8 12,10 9,11 7,10 5,11 4,9;L5:3,6 5,6 7,7;L4:8,4 9,5 9,7;L5:12,6 11,7 10,8;P6:6,8 8,7 10,8 9,9 7,10;D7:7,12",
"P0:2,14 5,9 11,8 14,3 20,3 23,8 27,9 29,13 28,17 30,22 25,27 20,26 15,29 11,25 6,26 3,22 4,18;P3:3,14 6,10 12,9 15,4 20,4 22,9 27,10 28,13 27,17 29,22 25,26 20,25 15,28 11,24 7,25 4,22 5,18;P2:6,14 10,11 15,11 18,8 22,11 25,12 25,15 23,17 26,21 23,24 19,23 15,25 12,22 8,23 6,21 8,17;L5:6,12 10,12 13,14;L4:15,6 18,6 19,10 18,13;L5:26,12 22,13 20,15;L4:24,22 21,21 18,18;L4:12,23 13,20 15,18;P6:13,15 16,13 19,14 21,16 19,19 15,20 12,18;D7:16,16 19,16 15,18"),
211:(("#3b3932","#595f50","#768071","#9aa991","#baccb0","#e0dfbf","#f4e6cb"),
"P0:1,10 3,7 6,6 7,3 9,2 12,3 14,5 14,7 12,9 9,8 7,9 9,11 12,10 12,12 8,14 5,12 3,13 1,12;P2:2,10 4,8 6,7 8,4 9,3 12,4 13,5 13,7 11,8 9,7 6,9 7,11 9,12 11,11 11,12 8,13 5,11 3,12;L5:2,10 5,8 7,7 9,4 11,4 13,5;L6:9,5 9,7 11,8 13,6;L4:5,9 6,11 8,12 10,12;D6:4,9",
"P0:2,21 6,15 12,13 15,8 17,5 21,3 27,5 30,9 29,13 26,17 22,17 20,15 15,17 12,20 16,23 21,23 25,21 27,23 24,27 18,29 12,26 9,24 6,27 3,26;P2:3,21 7,16 13,14 16,9 18,6 21,4 26,6 29,9 28,13 25,16 22,16 20,14 15,16 11,20 15,24 21,24 25,22 26,23 23,26 18,28 13,25 9,23 6,26 4,25;L5:3,21 7,17 13,15 16,11 18,7 21,5 26,7 29,9;L6:18,8 19,12 22,15 26,14 28,11;L4:10,21 13,24 17,26 22,25 25,23;L3:7,22 8,21 11,18;D6:7,18 16,11"),
212:(("#2f3b2e","#475847","#687b5f","#899474","#a6aa80","#c7bf91","#e2cea1"),
"P0:3,12 2,8 4,5 7,4 10,2 13,2 14,5 12,8 11,11 7,13 5,14;P2:4,12 3,8 5,6 7,5 10,3 13,3 13,5 11,7 10,10 7,12 5,13;P3:4,10 4,8 6,6 8,5 11,3 13,3 12,5 10,7 9,9 6,11;L5:5,8 7,6 10,4 12,3;L1:4,10 7,9 8,7 11,7;L4:6,11 8,10 10,9;D6:7,6",
"P0:5,25 3,20 4,14 8,10 13,9 19,5 24,3 29,4 30,8 27,13 24,16 22,22 17,26 11,29 7,28;P2:6,25 4,20 5,14 9,11 14,10 20,6 24,4 28,5 29,8 26,12 23,15 21,21 17,25 11,28 8,27;P3:7,22 6,19 7,15 11,12 16,11 20,8 25,5 28,5 28,8 25,11 21,14 20,18 16,22 12,24 9,24;L5:8,16 12,13 17,11 21,8 25,6 27,6;L1:7,21 11,20 14,18 16,15 20,14 24,12;L4:10,24 14,23 18,20 20,17;L4:8,18 12,17 15,15;D6:15,12 24,8"),
213:(("#2e2c40","#50517a","#797da1","#a1a5bb","#c7c1cc","#e6d7cf","#f2e6da","#735e89"),
"P0:2,11 3,7 7,5 10,2 13,2 14,4 13,8 11,9 13,11 11,13 8,14 6,12 4,14 2,13;P2:3,11 4,8 8,6 10,3 13,3 13,4 12,7 10,9 12,11 11,12 8,13 6,11 4,13 3,12;P4:4,10 5,8 8,7 10,4 12,3 12,5 11,7 9,9 10,10 11,11 8,12 6,10;L1:5,10 7,9 9,7 11,6;L7:7,10 9,10 10,11;L6:6,8 8,6 11,4;D5:9,8",
"P0:3,22 5,16 11,12 16,8 20,4 25,3 29,4 30,7 29,13 25,17 22,18 25,21 26,24 23,27 18,29 14,27 11,24 8,26 5,28 2,26;P2:4,22 6,17 12,13 17,9 21,5 25,4 28,5 29,7 28,13 24,16 21,18 24,22 25,24 22,26 18,28 14,26 11,23 8,25 5,27 3,26;P4:6,21 8,17 13,14 18,9 21,6 26,5 28,6 27,10 25,13 22,16 18,19 21,21 23,24 20,26 17,26 14,23 11,21 8,23;L1:8,21 12,18 16,15 19,12 23,10 26,8;L1:14,17 16,13 18,10;L7:12,22 16,21 20,22 22,24;L6:10,16 14,13 18,9 23,6;D5:21,12 19,24"),
221:(("#392d24","#6a4736","#99563e","#b66e4d","#d08d58","#e9b27a","#f4d69f"),
"P0:1,8 3,4 6,2 10,2 13,4 14,7 14,9 11,11 9,11 10,13 8,14 5,14 4,12 5,10 2,10;P2:2,8 4,5 6,3 10,3 12,5 13,7 13,9 10,10 8,10 9,13 8,13 5,13 5,12 6,10 3,9;P3:3,7 5,4 7,3 9,3 12,5 13,7 12,8 9,9 5,9 3,8;P6:6,10 8,10 8,12 9,13 6,13 5,12;L5:4,6 6,4 8,4 10,4;D4:10,5 6,7",
"P0:2,16 5,10 10,5 15,3 21,3 26,6 29,10 30,15 29,18 24,21 20,21 20,23 22,27 19,29 13,29 9,28 8,25 11,21 6,21 2,19;P2:3,16 6,11 11,6 15,4 21,4 25,7 28,11 29,15 28,18 23,20 19,20 19,23 21,27 19,28 13,28 10,27 9,25 12,21 6,20 3,18;P3:4,15 7,10 12,6 17,4 21,5 25,7 27,11 28,15 26,17 21,18 16,19 10,18 6,17;P4:6,14 9,10 13,7 18,6 23,7 26,9 27,13 24,15 18,16 12,16 8,15;P6:13,20 18,20 18,23 19,25 19,27 13,27 11,26 12,24;L5:7,13 11,9 15,7 19,7 23,8;L1:6,18 11,19 16,19 23,18;D5:11,13 22,12"),
222:(("#3b2d28","#624638","#896350","#aa8063","#c99e7b","#e2ba93","#edcfa9"),
"P0:1,11 4,7 9,4 13,3 14,5 14,8 12,10 8,12 5,14 2,13;P2:2,11 5,8 9,5 13,4 13,6 13,8 11,10 8,11 5,13 3,12;P4:3,11 6,8 9,6 13,5 13,7 11,8 8,10 5,12;L6:3,11 6,8 9,6 13,5;L1:4,12 5,11 5,10;L1:6,12 7,11 7,9;L1:9,11 10,10 10,8;L1:12,9 12,7;D5:8,8 11,7",
"P0:2,23 6,17 12,12 20,8 26,6 29,7 30,11 29,16 25,21 20,23 14,26 8,29 4,28;P2:3,23 7,18 13,13 21,9 26,7 28,8 29,11 28,16 24,20 20,22 13,25 8,28 5,27;P4:4,23 8,18 14,13 21,10 26,8 28,9 28,11 26,14 22,17 16,20 11,23 8,25;L6:4,23 9,18 14,14 21,10 27,9;L1:6,26 9,23 9,20;L1:10,26 13,23 13,18;L1:14,24 16,21 16,16;L1:18,23 20,20 20,14;L1:22,21 24,18 24,13;L3:25,18 27,15 27,12;D5:15,16 24,12"),
231:(("#253328","#3d5140","#54714c","#73945d","#8eaf69","#b4c783","#d1d59b"),
"P0:1,13 4,9 5,5 8,3 11,2 14,2 14,6 12,9 10,11 6,12 3,14;P2:2,13 5,9 6,5 8,4 11,3 13,3 13,6 11,9 9,10 6,11 3,13;P3:6,9 6,6 9,4 12,3 13,3 12,6 10,8 8,10;L5:4,12 7,9 9,7 12,4;L4:8,8 8,6;L4:10,7 11,7;D6:9,6",
"P0:2,27 7,21 9,17 10,12 15,8 20,5 27,4 29,3 30,5 29,10 26,15 22,20 17,23 11,24 6,28 3,29;P2:3,27 8,22 10,17 11,12 16,9 21,6 27,5 29,4 29,6 28,10 25,15 21,19 17,22 11,23 6,27;P3:10,19 12,13 16,10 22,7 28,5 28,8 25,13 21,17 16,21 12,22;L5:5,26 9,22 13,19 17,15 21,11 27,6;L4:15,18 16,14 16,12;L4:19,14 23,13 25,11;L4:12,20 13,17;D6:18,14 25,8"),
232:(("#362c39","#513850","#73516b","#98637a","#ba818f","#d29fa9","#e9bdad"),
"P0:1,10 4,7 5,4 8,2 12,2 14,4 14,7 12,10 9,12 5,14 2,13;P2:2,10 5,7 6,4 8,3 12,3 13,4 13,7 11,10 8,12 5,13 3,12;P3:4,10 6,7 7,4 10,3 12,4 13,5 12,8 10,10 7,11 5,12;P4:6,9 8,6 10,4 12,4 12,6 11,8 9,9 7,10;L5:6,10 8,8 10,6 12,5;L1:3,12 6,12 8,11;D6:10,5",
"P0:2,21 7,16 9,9 14,6 19,3 25,3 29,7 30,12 28,17 24,21 19,25 11,29 6,28 3,26;P2:3,21 8,16 10,10 15,7 20,4 25,4 28,7 29,12 27,16 23,20 19,24 11,28 6,27 4,25;P3:6,22 10,16 12,11 17,8 21,5 25,5 28,8 28,12 25,16 21,19 17,23 11,25 7,25;P4:9,20 13,15 15,11 20,8 24,6 26,7 27,9 25,13 22,15 17,19 13,22 10,23;L5:9,22 14,18 18,14 22,10 26,8;L1:5,25 10,26 15,24 19,22;D6:21,10 25,8"),
691:(("#34352a","#54523b","#7c7149","#a28d5d","#c3aa6f","#ddc68b","#f4d99f","#777c51"),
"P0:1,10 3,7 5,7 6,4 8,3 10,4 11,6 13,6 14,8 13,11 11,13 8,13 6,14 3,13;P2:2,10 4,8 6,8 7,5 8,4 10,5 10,7 12,7 13,8 12,10 10,12 8,12 6,13 4,12;P4:3,10 4,9 6,9 7,10 7,12 5,12 4,11;P5:7,6 8,5 9,5 10,7 9,8 7,8;P3:9,10 10,8 12,8 12,10 11,11 9,11;D6:4,9 8,5 11,8;D7:8,11 5,11",
"P0:2,21 6,16 10,15 11,10 14,6 19,5 23,7 25,12 28,13 30,17 29,22 25,25 21,28 15,27 11,29 7,28 3,25;P2:3,21 7,17 11,16 12,11 15,7 19,6 22,8 24,13 27,14 29,17 28,22 24,24 21,27 15,26 11,28 7,27 4,25;P4:5,21 8,18 11,18 14,20 14,24 12,26 8,26 5,24;P5:13,12 15,8 19,7 22,9 23,13 21,16 16,16 13,14;P3:16,21 18,17 22,15 26,15 28,17 27,21 23,24 19,25 16,23;L6:7,20 9,19 11,19;L6:16,10 18,8 20,8;L5:19,18 22,16 25,16;D7:9,23 19,13 23,21 15,23")}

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
    d.text((15,12),"ORIGINS | Archived forest-family drops: matched before/after",font=h,fill="#edf3fb")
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
    with ZipFile(out/"ORIGINS-Archived-Forest-Drops-Editable.zip","x") as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    (out/"Archived-Forest-Drops-Before-After.png").write_bytes(png(sheet(before,art)))
    (out/"Identity.json").write_bytes(files["Identity.json"])

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ("archive","catalog","out"):p.add_argument(k,type=Path)
    a=p.parse_args();export(a.archive,a.catalog,a.out)
