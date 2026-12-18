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
NS="origins_archived_frost_mountain_review"
IDENTITIES={
 312:('Permafrost Ivory', 'Piloswine', 'drop', 'fang', '-'),
 313:('Glacier Fang', 'Mamoswine', 'drop', 'fang', '-'),
 331:('Ice Splinter', 'Bergmite', 'drop', 'crystal', '-'),
 332:('Shelf Ice', 'Avalugg', 'drop', 'crystal', '-'),
 341:('Bigotes de Spheal', 'Spheal', 'drop', 'fur', '-'),
 342:('Bigotes de Sealeo', 'Sealeo', 'drop', 'fur', '-'),
 343:('Colmillo de Walrein', 'Walrein', 'drop', 'fang', '-'),
 711:('Green Shale', 'Larvitar', 'drop', 'ore', '-'),
 712:('Esquirla de coraza de Pupitar', 'Pupitar', 'drop', 'shell', '-'),
}
ENGLISH={
 312:'Permafrost Ivory',
 313:'Glacier Fang',
 331:'Ice Splinter',
 332:'Shelf Ice',
 341:'Spheal Whiskers',
 342:'Sealeo Whiskers',
 343:'Walrein Fang',
 711:'Green Shale',
 712:'Pupitar Armor Shard',
}
# Independent hand-authored operations for the 16px and 32px grids.
DATA={
 312:(('#473b36', '#806a55', '#ad9070', '#d0b994', '#f1e2c3'), 'P0:1,10 4,11 7,10 9,7 9,4 12,2 14,5 13,9 10,12 6,14 3,13;P1:2,11 4,12 7,11 10,8 10,4 12,3 13,5 12,9 10,11 6,13 4,13;P2:5,12 8,11 11,8 11,5 12,4 12,7 11,10 8,12;L3:4,12 8,11 10,9;L4:11,6 12,4;L3:9,8 11,9;D3:10,5', 'P0:2,21 7,23 12,22 17,18 19,14 19,8 24,4 28,5 30,11 28,18 23,24 16,28 10,29 5,27;P1:4,23 8,25 13,24 18,20 21,15 21,9 25,6 27,7 28,11 26,18 22,23 15,26 10,27 6,26;P2:8,25 13,25 18,22 22,17 23,14 23,10 26,8 26,12 25,17 20,23 15,26;L3:7,25 13,24 18,21 22,16;L4:23,12 24,9 26,8;L2:20,13 23,14 26,13;L3:22,10 25,11 27,11'),
 313:(('#433743', '#746375', '#a296a3', '#c6babc', '#f2ddd0'), 'P0:3,14 5,10 5,7 7,3 10,1 13,2 14,5 14,7 12,8 10,11 7,13;P1:5,13 6,10 6,7 8,4 10,2 13,3 13,7 11,7 9,11 7,12;P2:7,11 7,7 9,4 11,3 12,4 11,7 9,9;L3:6,11 8,9 9,6;L4:9,5 11,3;L1:7,7 9,8;L3:12,4 10,6', 'P0:5,29 8,22 10,18 10,13 14,7 19,3 25,2 29,5 30,11 28,15 25,16 21,22 15,26 9,28;P1:7,28 10,22 12,18 12,13 15,9 20,5 25,4 28,6 28,11 27,14 24,15 20,21 14,25 10,26;P2:11,25 14,19 14,15 16,10 20,7 25,5 26,7 26,11 23,14 20,18 16,22;L3:12,23 16,19 17,16 20,14;L4:17,11 22,7 25,6;L1:13,15 17,16 19,17;L3:24,8 22,11 20,13'),
 331:(('#243e57', '#366680', '#5cacc4', '#91d0e2', '#e4f9ff'), 'P0:3,13 5,8 6,6 7,2 10,4 13,2 14,6 12,11 9,14;P1:4,12 6,8 7,6 8,4 10,6 12,4 13,6 11,10 9,13;P2:7,11 8,7 10,7 12,5 12,7 10,11 9,12;L3:5,11 8,9 10,7;L4:8,8 11,5;L4:7,10 9,8 10,6;D3:6,12', 'P0:5,26 9,19 12,12 13,5 17,2 21,9 27,4 29,5 30,11 27,18 23,24 18,29 11,29;P1:7,25 11,20 14,13 15,6 17,5 21,12 27,7 28,8 28,11 25,18 22,23 17,27 11,27;P2:13,24 16,18 17,13 20,14 26,9 26,12 23,18 18,23 16,26;L3:8,24 13,21 16,17 19,14;L4:16,19 19,14 23,12 25,9;L4:14,23 18,17 20,13;L2:14,15 15,17 15,19;D4:24,13 21,17'),
 332:(('#374550', '#596f78', '#80a9af', '#abcfd4', '#e7f5ed'), 'P0:1,6 5,4 10,4 13,3 14,6 13,11 9,13 4,12 2,10;P1:2,6 5,5 10,5 13,4 13,7 12,10 9,12 4,11 3,9;P2:3,6 6,5 10,6 13,5 12,8 8,9 4,8;L3:3,9 6,10 9,10 12,8;L4:5,6 9,6 12,5;L2:5,8 9,9 12,7;D4:7,6 11,5', 'P0:2,13 7,9 13,8 20,8 26,5 29,6 30,11 28,18 27,22 21,26 14,28 7,26 3,22;P1:4,13 8,10 13,10 20,10 26,7 28,8 28,12 26,18 25,21 20,24 14,26 8,24 5,21;P2:5,14 9,11 15,11 21,11 27,9 26,13 22,16 17,18 10,17 7,16;L3:5,20 9,21 13,23 20,21 25,18;L4:8,13 12,12 17,13 23,11 26,10;L2:8,16 12,18 18,18 25,15;L4:14,14 18,13 22,13;D3:15,23 22,21'),
 341:(('#433445', '#795865', '#b1868c', '#d3abab', '#f4d9ce'), 'P0:1,6 5,6 7,7 8,10 10,7 14,5 14,8 11,9 10,12 8,13 6,12 5,9 1,8;P1:2,7 5,7 7,8 8,11 10,9 12,7 13,7 13,8 10,10 9,12 7,12 6,10 5,8;P2:6,8 8,10 9,10 11,8 10,11 8,12;L3:2,7 5,7;L4:6,8 7,9;D4:3,7 12,7', 'P0:2,12 8,11 13,13 16,18 19,15 24,12 29,9 30,11 28,16 24,17 22,20 21,24 16,27 12,25 9,20 6,18 2,16;P1:4,13 8,13 12,15 16,21 20,17 25,13 28,12 27,15 23,17 20,21 19,24 16,25 13,23 11,19 7,16 4,16;P2:11,16 14,18 16,22 19,20 22,17 21,21 18,24 15,24;L3:4,14 8,14 12,16;L4:11,16 13,17 14,19;L4:21,17 25,14 27,13;D4:6,14 9,15'),
 342:(('#403033', '#73554a', '#ac846a', '#dcb493', '#f2d3af'), 'P0:2,12 3,8 5,7 6,4 8,3 10,4 11,7 13,8 14,12 12,14 11,11 9,10 8,8 7,10 5,11 4,14;P1:3,12 4,9 6,8 7,5 8,4 9,5 10,8 12,9 13,12 12,13 12,11 9,9 8,7 7,9 5,10 4,13;P2:6,8 7,6 8,5 9,6 10,8 9,8 8,7 7,8;L3:4,11 5,9 7,8;L4:7,6 8,5;L3:10,9 12,11', 'P0:3,25 5,19 9,16 11,10 14,6 17,5 21,8 23,15 27,17 30,24 29,28 26,29 24,23 20,21 17,17 15,20 10,22 8,27 5,29;P1:5,25 7,20 11,17 13,11 15,8 17,7 20,9 21,16 25,18 28,24 28,27 27,27 25,22 20,19 17,15 14,19 9,21 7,26 6,27;P2:11,17 14,12 16,9 18,9 20,13 20,16 18,15 17,13 15,14 14,17;L3:7,23 8,20 12,18 14,15;L4:15,12 16,10 18,10;L3:20,16 23,19 26,22;D4:14,12 20,15'),
 343:(('#4b4034', '#8a765c', '#b9a283', '#dcc8a4', '#f6ead0'), 'P0:4,3 7,1 11,2 14,4 13,7 10,9 9,12 7,14 6,12 7,9 6,7 4,6;P1:5,3 7,2 11,3 13,4 12,6 9,8 8,12 7,13 7,12 8,9 7,6 5,5;P2:7,4 10,3 12,4 11,6 9,7 8,11 8,8;L3:8,6 8,8 8,10;L4:9,4 11,4', 'P0:7,6 13,3 22,4 27,6 29,9 28,14 23,18 21,19 19,24 16,28 13,30 12,26 14,21 14,17 11,14 8,13;P1:9,7 13,5 21,6 26,8 27,10 26,13 22,17 19,19 17,24 14,28 14,26 16,21 16,17 13,13 10,12;P2:13,8 19,7 24,9 24,11 21,14 18,16 16,22 16,17 15,13;L3:15,14 17,16 17,19 16,22;L4:17,9 22,9 24,10'),
 711:(('#30392b', '#566044', '#7d8c58', '#abaf72', '#d1cd90'), 'P0:1,10 3,6 8,6 10,3 13,4 14,8 11,11 6,13 3,13;P1:2,10 4,7 9,7 10,4 12,5 13,8 10,10 6,12 4,12;P2:4,9 7,8 9,8 11,6 12,7 10,9 7,11 4,11;L3:4,10 7,10 9,9 11,7;L4:5,8 9,8;L1:3,10 6,11 8,10;D4:10,7', 'P0:2,20 7,12 16,12 20,7 26,7 29,10 30,16 27,19 23,22 15,26 8,28 4,27;P1:4,20 8,14 17,14 21,9 25,9 27,11 28,15 25,18 22,20 14,24 8,26 6,25;P2:7,19 11,16 18,16 22,11 25,11 26,13 24,16 20,18 14,22 10,24 7,23;L3:7,21 13,20 18,18 22,14 24,13;L4:9,16 13,16 17,15;L1:7,21 11,23 16,22 21,19;L3:12,18 17,18 20,16;D4:22,13'),
 712:(('#383740', '#645b70', '#8e7f99', '#b5a2ae', '#e0c7c6'), 'P0:4,14 2,11 4,7 7,6 8,2 10,4 12,2 14,4 13,8 12,11 8,13;P1:4,13 3,11 5,8 8,7 9,4 10,5 12,3 13,4 12,8 11,10 8,12;P2:5,12 5,9 8,8 10,6 12,5 12,7 10,10 8,11;L3:5,11 8,10 10,8 11,6;L4:7,9 9,8 10,7;L1:8,10 10,10;D4:10,8', 'P0:7,29 4,25 4,21 8,15 13,12 16,4 20,8 24,4 28,4 30,8 27,16 25,22 21,25 15,28;P1:8,27 6,24 6,21 9,17 15,13 17,7 20,10 25,6 28,6 28,8 25,16 23,21 19,24 14,26;P2:9,25 9,21 12,17 16,15 20,12 25,8 27,8 25,14 21,19 16,23 12,25;L3:10,23 15,21 19,18 23,13 24,11;L4:12,18 16,17 19,14 20,13;L1:12,23 15,24 20,20;L3:18,17 22,14 25,10;D4:13,21'),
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
    d.text((15,12),"ORIGINS | Archived frost and mountain fauna drops: matched before/after",font=h,fill="#edf3fb")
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
    with ZipFile(out/"ORIGINS-Archived-Frost-Mountain-Drops-Editable.zip","x") as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    (out/"Archived-Frost-Mountain-Drops-Before-After.png").write_bytes(png(sheet(before,art)))
    (out/"Identity.json").write_bytes(files["Identity.json"])

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ("archive","catalog","out"):p.add_argument(k,type=Path)
    a=p.parse_args();export(a.archive,a.catalog,a.out)
