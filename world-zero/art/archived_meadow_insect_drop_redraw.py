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
NS="origins_archived_meadow_insect_review"
IDENTITIES={
 122:('Amber Needle', 'Kakuna', 'drop', 'fang', 'Bee_Sting'),
 123:('Royal Lance Tip', 'Beedrill', 'drop', 'fang', 'Bee_Sting'),
 561:('Scythe', 'Scyther', 'drop', 'fang', 'Scythe'),
 562:('Scizor Claw', 'Scizor', 'drop', 'fang', 'Scizor_Claw'),
 581:('Pelusa de Joltik', 'Joltik', 'drop', 'fur', '-'),
 582:('Seda conductora', 'Galvantula', 'drop', 'cloth', '-'),
 621:('Stitch Leaf', 'Sewaddle', 'drop', 'leaf', '-'),
 622:('Swaddle Wrap', 'Swadloon', 'drop', 'leaf', '-'),
 623:('Hoja del brazo de Leavanny', 'Leavanny', 'drop', 'leaf', '-'),
}
ENGLISH={
 122:'Amber Needle',
 123:'Royal Lance Tip',
 561:'Scythe',
 562:'Scizor Claw',
 581:'Joltik Fuzz',
 582:'Conductive Silk',
 621:'Stitch Leaf',
 622:'Swaddle Wrap',
 623:'Leavanny Arm Leaf',
}
# Independent hand-authored operations for the 16px and 32px grids.
DATA={
 122:(('#473626', '#82603a', '#b38749', '#e6b94e', '#f7dd85'), 'P0:1,14 4,9 8,5 9,2 12,1 14,3 14,5 11,7 8,11 4,14;P1:3,13 5,9 9,6 10,3 12,2 13,3 13,5 10,7 7,11;P2:5,11 8,8 10,6 11,4 12,3 13,4 11,6 8,9;L3:6,10 9,7 11,5;L4:11,4 12,3', 'P0:2,29 6,23 10,18 16,13 19,8 20,4 25,2 28,3 30,7 29,11 24,15 20,18 14,24 7,28;P1:4,28 8,23 12,18 17,14 21,8 22,5 25,4 27,5 28,7 27,11 23,13 19,17 13,23 8,26;P2:8,25 13,20 17,16 21,12 23,7 25,5 27,6 26,9 23,12 19,15 14,21;L3:10,23 15,19 19,15 22,11 24,7;L4:24,7 25,6 26,6'),
 123:(('#3e3833', '#807058', '#b0a17b', '#d8c9a2', '#f6ecd8'), 'P0:1,13 5,9 5,7 9,4 10,2 14,1 14,5 11,9 8,10 4,14;P1:3,12 6,9 6,7 10,5 11,3 13,2 13,5 10,8 8,9 4,13;P2:5,11 8,8 9,6 11,5 13,3 12,5 10,7 8,9;L3:6,10 9,8 10,7 13,3;L4:11,5 12,4;L1:9,6 10,7;L3:7,9 8,10', 'P0:2,27 7,22 11,18 11,14 17,11 20,7 22,4 29,2 30,6 28,12 24,16 22,20 16,21 10,25 6,29;P1:4,27 9,22 13,19 13,15 18,12 22,8 23,5 28,4 28,7 26,12 22,16 21,18 15,20 9,24 6,27;P2:8,25 12,21 16,17 18,14 22,11 28,5 26,10 23,14 20,17 15,19;L3:10,23 15,20 19,16 22,14 26,9 28,5;L4:23,11 25,9 27,6;L1:17,13 18,14 20,15 21,16;L4:22,13 23,12'),
 561:(('#353931', '#646d54', '#979a6e', '#c2bc8c', '#e7deb3'), 'P0:1,10 4,12 7,11 9,9 9,6 8,5 9,2 12,2 14,5 13,10 10,13 6,14 3,13;P1:2,11 4,13 7,12 10,9 10,6 9,4 10,3 12,3 13,5 12,10 9,12 6,13;P2:5,13 8,12 11,9 11,6 10,4 12,4 12,7 11,10 9,12;L3:6,13 9,12 11,10 12,8;L4:11,5 12,5', 'P0:2,20 7,24 12,23 18,20 21,16 21,11 18,8 19,4 23,3 28,6 30,11 28,19 24,24 18,27 11,29 6,27 3,24;P1:4,22 8,25 13,25 19,22 23,16 23,11 20,7 21,5 24,5 27,8 28,11 26,19 22,23 17,26 11,27 7,26;P2:10,27 15,25 21,22 24,18 25,12 22,7 24,6 26,9 27,11 25,17 22,21 18,24;L3:11,27 17,25 22,22 25,18 26,13;L4:24,8 25,9 26,11'),
 562:(('#482c35', '#7f4147', '#b35e5a', '#dd8c77', '#f7c39e'), 'P0:2,4 6,2 9,4 9,7 6,8 6,10 9,9 11,5 13,7 14,10 12,13 8,14 4,12 2,9;P1:3,4 6,3 8,4 8,6 5,7 5,10 7,11 10,10 11,7 12,8 13,10 11,12 8,13 4,11 3,8;P2:3,5 6,4 7,5 5,6 4,8 5,11 7,12 10,11 12,9 12,11 9,12 6,12;L3:4,6 6,5 7,5;L4:8,12 10,11;L1:6,11 8,12;D4:11,9', 'P0:3,9 7,5 13,3 18,5 19,9 19,13 16,17 12,17 12,20 15,22 20,20 23,15 25,9 28,13 30,18 29,23 25,27 18,29 12,28 7,25 4,21 2,15;P1:5,9 8,7 13,5 16,7 17,9 17,13 15,15 11,15 10,18 11,21 15,24 21,22 24,17 25,12 27,15 28,18 27,23 24,25 18,27 12,26 8,24 5,20 4,15;P2:5,11 8,8 13,7 15,8 16,11 13,13 10,13 8,16 9,21 13,25 18,26 23,24 26,20 26,17 27,19 26,23 23,25 18,26 12,25 7,21 5,16;L3:7,12 9,10 12,9 14,9;L4:15,25 19,25 22,24;L1:10,19 10,23 13,26;L4:23,22 25,20;L1:8,9 10,11 11,13'),
 581:(('#594739', '#947042', '#c59854', '#e4c179', '#f4dfa6'), 'P0:2,11 1,8 3,7 3,4 6,5 8,2 10,5 13,4 12,7 14,9 13,12 10,12 9,14 6,12 3,13;P1:3,10 2,8 4,8 4,6 6,7 8,4 9,6 12,5 11,8 13,9 12,11 10,11 9,13 6,11 4,12;P2:4,9 6,8 8,6 9,7 11,7 10,9 12,10 10,10 9,11 7,10 5,11;L3:4,9 6,9 8,7 10,7;L4:7,8 8,7 9,8;L3:5,10 4,9;D3:10,8', 'P0:4,24 3,18 2,16 7,13 6,8 11,9 14,10 17,4 20,5 21,10 27,8 28,11 25,15 29,17 30,21 27,25 23,25 20,29 15,27 12,24 7,28;P1:6,23 5,17 9,15 8,10 13,12 15,12 17,7 19,7 20,12 25,10 26,11 23,16 28,18 28,21 26,23 22,23 19,27 15,25 13,22 8,26;P2:8,21 10,16 11,13 15,15 17,10 19,9 20,14 23,13 22,17 26,19 25,21 21,21 19,24 16,22 13,20 10,23;L3:9,19 12,18 14,18 17,14 19,13 20,15 23,15;L4:14,18 17,15 19,14;L3:10,18 9,16;L3:18,21 20,18 22,18;D4:16,17 22,18'),
 582:(('#4a4235', '#7b7154', '#a59d7b', '#d0c499', '#f3e8b7'), 'P0:1,11 3,8 6,8 8,5 11,3 14,4 14,7 12,10 9,11 7,13 4,12 2,14;P1:2,11 4,9 7,9 9,6 11,4 13,5 13,7 11,9 9,10 7,12 4,11;P2:4,10 7,10 9,8 11,5 12,5 12,7 10,9 8,11 7,11;L3:3,11 6,10 8,10 10,8 11,6 12,6;L4:6,10 8,9 10,8;L1:5,11 8,11 10,9 12,8;D4:12,6', 'P0:2,22 6,16 12,16 17,11 21,7 26,6 30,9 30,14 26,19 23,22 18,22 14,26 9,25 5,29 2,28;P1:4,22 7,18 13,18 18,13 23,9 26,8 28,10 28,14 25,18 22,20 17,21 14,24 9,23 5,27 4,27;P2:6,22 9,20 14,20 19,15 23,12 26,10 27,11 27,13 24,17 22,17 18,20 14,23 10,22;L3:5,24 9,21 14,21 19,18 23,15 25,12 27,11;L4:11,21 15,20 18,18 21,16 24,13;L1:7,23 11,23 15,22 18,20 22,17 25,16;L4:9,20 13,20 17,17 20,14 24,11;L3:20,19 25,16 27,13 27,11'),
 621:(('#313a2e', '#506747', '#77915c', '#a5af68', '#d7d395'), 'P0:1,12 4,8 4,5 7,3 11,3 13,2 14,5 12,9 10,11 6,11 3,14;P1:2,12 5,8 5,5 7,4 11,4 13,3 13,5 11,9 9,10 6,10 3,13;P2:5,8 7,5 10,5 12,4 11,7 9,9 7,10;L3:3,12 6,9 8,7 11,5;L4:7,8 8,7;L1:7,8 7,6;L3:9,7 11,7', 'P0:2,25 8,18 8,12 12,8 16,6 23,6 28,3 30,6 29,11 25,17 22,22 16,24 12,23 7,28 3,29;P1:4,25 10,19 10,12 13,10 16,8 23,8 28,5 28,10 24,16 20,21 16,22 12,21 6,27;P2:10,18 12,13 15,10 22,10 27,7 26,11 22,16 19,20 15,21;L3:6,25 11,20 15,16 19,13 25,10;L4:13,18 15,16 20,12;L1:12,18 12,14 14,12;L3:18,15 22,14 25,14;L1:16,20 17,18 17,16'),
 622:(('#384232', '#5d714c', '#879a62', '#afb678', '#d4c895'), 'P0:2,9 3,5 6,2 10,3 13,6 14,9 12,12 9,14 5,13 3,11;P1:3,9 4,6 6,3 10,4 12,6 13,9 11,12 9,13 6,12 4,11;P2:4,8 6,5 10,5 12,7 12,9 10,11 8,12 6,11;L3:5,7 7,6 9,7 9,9 7,10;L4:6,8 7,7 8,7;L1:5,9 7,11 10,11;L4:8,8 9,8', 'P0:3,18 6,10 12,5 16,4 22,6 27,10 30,17 28,23 24,27 18,29 11,28 6,25 4,22;P1:5,18 8,11 13,7 16,6 21,8 26,12 28,17 26,22 22,25 18,27 12,26 8,24 6,22;P2:7,17 10,12 14,9 18,9 22,11 25,14 26,17 24,21 20,24 15,25 11,23 8,21;L3:9,15 12,13 16,12 20,14 20,18 17,21 14,22 11,21;L4:12,15 15,14 17,14;L1:8,18 10,20 14,22 19,22 24,20;L3:13,14 16,14 19,16 18,18 16,19;L4:15,17 17,17'),
 623:(('#303b30', '#44654e', '#6a9461', '#a4ae6e', '#d7ce8e'), 'P0:1,14 4,10 5,7 7,7 8,4 11,4 14,1 14,5 12,7 12,9 9,11 7,11 4,14;P1:3,13 5,10 6,8 8,8 9,5 11,5 13,3 13,5 11,7 11,9 9,10 7,10 4,13;P2:5,11 8,9 9,7 11,6 13,4 12,6 10,8 9,9 7,10;L3:5,11 8,9 10,7 12,5;L4:10,7 11,6;L2:8,9 8,8;L1:10,8 11,8', 'P0:2,29 7,24 10,18 14,17 15,13 19,12 20,8 24,8 29,2 30,7 28,12 26,15 26,19 21,22 17,22 16,25 10,27 6,30;P1:4,28 9,24 12,19 15,19 17,14 20,14 22,10 24,10 28,5 28,8 26,12 24,15 24,18 20,20 16,20 15,23 10,25 6,28;P2:8,26 13,22 17,19 19,16 23,13 27,8 26,11 24,14 22,17 19,19 16,19 12,23;L3:9,25 14,22 18,18 21,15 25,12;L4:19,18 22,15 24,13;L1:15,20 14,19 12,20;L1:20,16 23,16;L3:18,20 21,18 23,18'),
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
    d.text((15,12),"ORIGINS | Archived meadow insects drops: matched before/after",font=h,fill="#edf3fb")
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
    with ZipFile(out/"ORIGINS-Archived-Meadow-Insect-Drops-Editable.zip","x") as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    (out/"Archived-Meadow-Insect-Drops-Before-After.png").write_bytes(png(sheet(before,art)))
    (out/"Identity.json").write_bytes(files["Identity.json"])

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ("archive","catalog","out"):p.add_argument(k,type=Path)
    a=p.parse_args();export(a.archive,a.catalog,a.out)
