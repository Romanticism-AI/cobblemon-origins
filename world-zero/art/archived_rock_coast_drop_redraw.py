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
NS="origins_archived_rock_coast_review"
IDENTITIES={
 261:('Brine Shell', 'Shellder', 'drop', 'shell', '-'),
 262:('Abyss Valve', 'Cloyster', 'drop', 'shell', '-'),
 381:('Shell Guard', 'Oshawott', 'drop', 'shell', '-'),
 382:('Twin Scallop', 'Dewott', 'drop', 'shell', '-'),
 383:('Imperial Nacre', 'Samurott', 'drop', 'shell', '-'),
 301:('Onix Tail', 'Onix', 'drop', 'tail', 'Onix_Tail'),
 521:('Iron Scute', 'Aron', 'drop', 'shell', '-'),
 821:('Stone Shingle', 'Dwebble', 'drop', 'ore', '-'),
 822:('Sediment Stack', 'Crustle', 'drop', 'ore', '-'),
}
ENGLISH={
 261:'Brine Shell',
 262:'Abyss Valve',
 381:'Shell Guard',
 382:'Twin Scallop',
 383:'Imperial Nacre',
 301:'Onix Tail',
 521:'Iron Scute',
 821:'Stone Shingle',
 822:'Sediment Stack',
}
# Separate manually authored polygon and highlight coordinates for each grid.
DATA={
 261:(('#302e49', '#555884', '#8a83b5', '#c8b4dc', '#f3dcdf'), 'P0:2,9 3,5 5,6 7,2 9,5 11,4 14,7 14,10 11,13 7,14 3,12;P1:3,9 4,6 6,7 7,4 9,7 11,5 13,7 13,10 10,12 7,13 4,11;P2:5,9 7,7 10,7 12,8 11,10 8,12;L3:4,10 7,10 10,8 12,8;L4:5,8 7,8 8,7', 'P0:3,18 6,10 10,12 15,3 19,10 24,7 29,13 30,19 27,24 21,27 14,29 7,27 4,23;P1:5,18 7,12 11,14 15,6 19,13 24,9 28,14 28,19 25,23 21,25 14,27 8,25 6,22;P2:8,18 12,14 15,12 18,15 23,12 27,15 25,19 20,22 14,25;L3:7,21 13,21 18,19 22,16 26,16;L4:10,17 14,17 17,15 19,15'),
 262:(('#292537', '#494260', '#76638e', '#a17fad', '#d7b8d3'), 'P0:2,10 1,7 4,6 3,3 7,4 9,1 10,5 14,4 13,8 14,11 11,12 10,14 6,13 3,14 4,11;P1:3,9 3,7 5,7 5,5 7,6 9,4 9,7 12,6 11,8 13,10 10,11 9,13 6,12 5,12 6,10;P2:6,8 9,7 11,8 10,10 8,11 6,10;L3:4,7 5,8 7,9 10,9;L4:7,8 8,8', 'P0:3,21 2,14 8,12 6,6 14,8 19,2 21,10 29,8 27,16 30,22 24,24 22,29 14,27 7,29 8,24;P1:5,20 4,15 10,14 9,9 15,11 18,6 19,13 26,10 24,17 28,21 23,22 21,27 14,25 10,27 11,23;P2:11,17 16,13 21,14 24,17 22,21 17,23 12,21;L3:8,15 12,17 15,19 20,20 24,18;L4:15,16 19,16 21,17'),
 381:(('#3d3730', '#887757', '#b79c70', '#dcc698', '#f5e9ce'), 'P0:6,2 10,3 13,6 14,9 11,13 8,14 4,12 2,9 3,6;P1:6,3 9,4 12,6 13,9 10,12 8,13 5,11 3,9 4,6;P2:6,4 9,5 11,7 11,9 8,12 5,10 4,8;L3:5,7 6,5 8,5 10,7 10,9 8,11;L4:6,7 7,6 9,7;L4:8,11 8,9 6,5;L3:8,11 10,8 10,6;L2:8,11 6,10 4,8', 'P0:12,3 17,4 23,8 27,13 29,19 25,24 20,28 15,29 9,26 5,22 3,17 6,10;P1:12,5 17,6 22,10 26,14 27,19 24,23 19,26 15,27 10,24 6,21 5,17 8,11;P2:13,7 18,8 22,12 24,17 23,21 18,25 14,24 9,21 7,17 10,13;L3:9,16 11,11 14,8 18,9 22,13 23,17 21,21 17,24;L4:12,13 14,10 17,10 20,12 21,15;L4:15,24 16,19 14,12 13,8;L3:15,24 20,18 21,13;L3:15,24 11,20 8,17;L4:19,22 23,18 24,15'),
 382:(('#43372b', '#947454', '#c3a374', '#e7cda0', '#f4ead6'), 'P0:1,7 2,4 5,3 7,5 8,8 10,6 13,7 14,9 13,12 10,14 7,13 6,10 4,11 2,9;P1:2,7 3,5 5,4 6,5 7,8 9,9 10,7 12,8 13,9 12,12 10,13 8,12 7,9 4,10 3,9;P2:3,7 4,5 5,5 6,8 4,9;L3:9,10 10,8 12,9 12,11 10,12;L4:4,6 5,6 10,9 11,9', 'P0:2,13 5,7 10,5 14,7 17,12 16,17 21,13 24,13 29,17 30,21 27,26 22,29 17,28 13,23 12,18 7,21 3,18;P1:4,13 6,9 10,7 13,9 15,12 14,16 17,19 20,16 24,15 28,18 28,21 25,25 22,27 18,26 15,23 14,17 8,19 5,17;P2:6,13 8,9 11,9 13,12 12,15 8,17 6,16;L3:17,21 20,17 23,16 26,18 26,21 22,25 19,24;L4:8,12 9,10 11,10 20,20 23,17 25,18'),
 383:(('#443a49', '#80768b', '#bcb0bb', '#e1d4cc', '#fcf2dc'), 'P0:2,8 4,5 4,3 7,4 9,1 11,4 13,4 14,8 13,12 10,14 6,13 3,11;P1:3,8 5,5 5,4 7,6 9,3 10,5 12,5 13,8 12,11 10,13 6,12 4,10;P2:5,7 8,6 9,4 10,7 12,7 11,10 9,12 6,11;L3:5,8 7,9 9,10 12,8;L4:8,8 9,7 10,8;L3:9,11 10,9 11,8;L4:8,8 9,7 9,5', 'P0:3,15 7,10 8,5 14,7 19,2 23,8 27,7 29,12 30,17 28,24 24,28 18,30 12,28 7,25 4,21;P1:5,15 9,10 10,7 15,9 19,5 22,10 26,9 27,13 28,17 26,23 23,26 18,28 13,26 8,23 6,20;P2:9,14 14,11 18,12 19,7 21,12 25,12 26,16 24,21 20,25 15,25 10,22;L3:9,17 13,18 17,21 22,19 26,15;L4:15,16 18,14 20,15 21,17;L4:16,14 18,12 19,9;L3:19,23 22,19 24,16;L2:11,20 14,22 18,23'),
 301:(('#3b3735', '#625e58', '#8b8172', '#b5ab91', '#e0d3b1'), 'P0:1,5 4,2 7,2 9,4 9,7 12,7 14,10 11,13 8,14 6,12 8,10 6,8 3,9 1,8;P1:2,5 4,3 7,3 8,4 8,7 10,8 12,8 13,10 10,12 8,13 7,12 9,10 7,8 6,7 3,8 2,7;P2:2,5 5,3 7,4 6,6 3,7;L3:8,8 10,8 12,9 11,10 9,10;L4:4,4 6,4;L0:5,7 7,6 8,6;L1:10,9 10,10 9,11;L4:12,9 11,9', 'P0:2,9 7,4 13,3 18,5 20,9 19,14 24,15 28,18 30,22 25,26 20,28 16,29 13,26 16,22 15,19 12,16 8,19 4,17 2,14;P1:4,10 8,5 13,5 17,7 18,10 17,15 23,16 27,19 28,22 24,25 19,27 16,27 15,26 18,22 17,18 12,14 8,17 5,16 4,13;P2:4,10 9,6 13,6 16,8 16,11 12,13 8,15 5,14;L3:17,16 22,17 26,19 25,22 21,24 18,24;L4:7,9 10,7 13,7;L0:9,15 12,12 15,11 17,11;L1:23,17 21,19 21,21 19,24;L3:24,20 26,20 27,21;L4:20,25 23,24'),
 521:(('#383842', '#605e68', '#969096', '#bab0a6', '#efdbc5'), 'P0:2,7 5,3 11,2 14,5 13,9 9,14 6,13 3,10;P1:3,7 6,4 11,3 13,5 12,9 9,13 7,12 4,10;P2:4,7 6,5 11,4 12,5 10,7 8,11 6,10;L3:5,7 7,6 11,5;L4:7,7 8,6 9,6;L1:9,8 10,10;L3:6,8 8,9;D4:7,8', 'P0:3,14 8,7 14,4 22,3 29,8 28,14 25,20 20,26 17,29 11,27 7,23 4,20;P1:5,14 9,8 15,6 22,5 27,9 26,14 23,19 19,25 17,27 12,25 8,22 6,19;P2:8,13 12,9 16,7 22,6 25,9 22,12 19,17 16,23 12,22 9,19;L3:10,13 14,11 18,10 23,8;L4:15,11 18,11 20,10;L1:16,13 18,15 19,18;L3:10,16 13,17 16,19;D4:12,15 14,14'),
 821:(('#3c3d39', '#61634f', '#8b896b', '#b4a87c', '#e0c68d'), 'P0:1,10 3,7 7,7 8,5 13,4 14,7 11,11 6,13 2,12;P1:2,10 4,8 8,8 9,6 13,5 13,7 10,10 6,12 3,11;P2:3,10 5,9 8,9 10,7 12,6 11,8 8,10 5,11;L3:4,10 7,10 9,9 10,8 12,7;L4:6,9 10,7', 'P0:2,20 6,14 13,14 17,10 26,8 29,9 30,14 26,19 22,22 13,26 6,27 3,25;P1:4,20 7,16 14,16 18,12 26,10 28,11 28,14 25,18 21,21 13,24 7,25 5,24;P2:6,20 9,18 15,17 19,13 26,11 27,12 25,15 21,18 16,21 10,23 7,23;L3:7,21 13,20 16,19 20,16 25,13;L4:10,19 14,18 19,15 23,13'),
 822:(('#473127', '#79503b', '#a47653', '#cb9a67', '#ecc78d'), 'P0:2,11 3,8 4,8 4,5 7,4 7,2 11,3 11,5 13,6 13,8 14,10 13,13 7,14 3,13;P1:3,11 4,9 5,9 5,6 8,5 8,3 10,4 10,5 12,7 12,9 13,10 12,12 7,13 4,12;P2:5,10 8,10 11,9 12,10 10,12 7,12 5,11;L3:5,8 7,8 10,7 11,8;L4:8,5 9,4 10,5', 'P0:3,22 5,16 8,15 8,10 14,8 15,4 21,3 24,6 23,10 27,12 26,17 29,20 29,24 24,27 15,29 8,28 4,26;P1:5,22 7,18 10,16 10,11 16,9 17,5 21,5 22,7 21,10 25,13 24,18 27,20 27,24 23,25 15,27 9,26 6,25;P2:7,22 12,21 16,22 23,20 26,21 25,24 17,26 12,25 8,25;L3:9,16 13,14 17,15 23,13 24,14;L4:15,10 18,8 21,7'),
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
    d.text((15,12),"ORIGINS | Archived rock-coast fauna drops: matched before/after",font=h,fill="#edf3fb")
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
    with ZipFile(out/"ORIGINS-Archived-Rock-Coast-Drops-Editable.zip","x") as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    (out/"Archived-Rock-Coast-Drops-Before-After.png").write_bytes(png(sheet(before,art)))
    (out/"Identity.json").write_bytes(files["Identity.json"])

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ("archive","catalog","out"):p.add_argument(k,type=Path)
    a=p.parse_args();export(a.archive,a.catalog,a.out)
