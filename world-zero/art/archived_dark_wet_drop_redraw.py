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
NS="origins_archived_dark_wet_review"
IDENTITIES={
 22:('Incisivo de Raticate', 'Raticate', 'drop', 'fang', '-'),
 171:('Snake Tail', 'Ekans', 'drop', 'tail', 'Snake_Tail'),
 172:('Cobra Coil', 'Arbok', 'drop', 'tail', 'Snake_Tail'),
 361:('Mist Tuft', 'Zorua', 'drop', 'fur', '-'),
 362:('Mirage Mane', 'Zoroark', 'drop', 'fur', '-'),
 411:('Flotador cervical', 'Buizel', 'drop', 'scale', '-'),
 412:('Flotador dorsal de Floatzel', 'Floatzel', 'drop', 'scale', '-'),
 571:('Venom Pearl', 'Croagunk', 'drop', 'orb', '-'),
 572:('Saco gular de Toxicroak', 'Toxicroak', 'drop', 'orb', '-'),
}
ENGLISH={
 22:'Raticate Incisor',
 171:'Snake Tail',
 172:'Cobra Coil',
 361:'Mist Tuft',
 362:'Mirage Mane',
 411:'Buizel Neck Float',
 412:'Floatzel Dorsal Float',
 571:'Venom Pearl',
 572:'Toxicroak Throat Sac',
}
# Independently drawn native pixel coordinate paths.
DATA={
 22:(('#4e3a36', '#886941', '#b89764', '#e2bf83', '#f8dda3'), 'P0:3,5 7,2 12,2 14,5 13,8 10,9 8,11 7,14 4,14 3,11 4,8;P1:4,5 7,3 12,3 13,5 12,7 10,8 7,11 6,13 5,13 4,11 5,8;P2:5,6 8,4 12,4 12,6 8,8 6,11 5,11;L3:6,6 9,5 11,5;L4:6,7 7,6', 'P0:5,11 9,7 16,3 25,3 28,5 29,10 27,15 22,17 17,20 15,24 14,29 8,30 5,27 4,23 7,17;P1:7,11 10,8 17,5 24,5 27,7 27,11 25,14 21,15 15,19 13,24 12,27 9,28 7,26 6,23 9,17;P2:9,12 15,8 21,7 25,7 25,11 22,13 18,14 13,18 10,22 9,25 8,24 10,17;L3:11,12 15,10 19,9 24,9;L4:12,13 15,11 17,11'),
 171:(('#462c51', '#70436c', '#a07499', '#c894a8', '#e6bbbe'), 'P0:1,5 4,3 8,3 12,4 14,7 13,10 10,11 8,13 5,14 3,13 5,12 7,10 10,8 10,7 8,6 4,7 1,7;P1:2,5 5,4 8,4 12,5 13,7 12,9 10,10 8,12 5,13 7,11 9,9 11,8 11,7 9,5 5,6 2,6;P2:3,5 8,4 11,5 12,6 10,6 8,5 5,6;L3:9,11 12,8 12,7;L4:4,5 6,5;L3:3,5 3,6;L4:5,4 5,6;L1:10,9 11,10', 'P0:2,10 6,7 13,5 20,6 26,8 29,11 30,15 28,19 24,22 19,23 15,26 10,29 6,29 5,27 10,24 14,19 20,17 23,14 22,12 17,11 10,12 6,14 2,14;P1:4,10 8,8 14,7 20,8 25,9 28,12 28,15 26,18 23,20 18,21 14,25 10,27 8,27 11,25 15,21 21,18 24,15 24,12 22,10 17,9 10,10 6,12 4,12;P2:6,10 12,8 17,8 23,9 26,11 24,12 21,10 17,10 10,11;L3:17,22 20,20 25,17 26,14;L4:8,10 13,9 16,9;L4:6,9 7,12;L3:9,8 10,10 10,11;L1:20,18 22,20;L1:14,22 16,23'),
 172:(('#403036', '#684a52', '#96646a', '#c69175', '#ecc29b'), 'P0:2,9 3,5 7,2 11,2 14,5 14,10 11,13 5,14 2,12;P1:3,9 4,5 7,3 11,3 13,5 13,10 10,12 6,13 3,12;P2:5,8 6,5 8,4 11,4 12,6 12,9 10,10 7,10;L3:7,7 8,6 10,6 11,7;L4:8,8 9,8 10,7;L0:4,10 7,11 10,11 12,9;L1:6,7 9,6 11,7;L4:9,7 10,8', 'P0:3,19 4,12 9,7 14,4 22,3 27,6 30,11 30,18 27,23 22,26 13,29 7,28 3,25;P1:5,19 6,13 10,8 15,6 21,5 26,8 28,12 28,18 25,22 21,24 13,27 8,26 5,24;P2:8,16 9,12 14,8 20,7 24,9 26,12 25,17 22,20 17,22 12,22 9,20;L3:12,16 14,13 18,11 22,11 24,13;L4:15,17 18,16 21,14;L0:7,20 10,22 15,23 21,22 25,19 26,15;L1:10,15 12,13 17,11 21,12 23,14 22,17 18,19 15,19;L4:16,15 19,14 21,15;L3:9,23 13,24 18,24'),
 361:(('#2e2936', '#4b4751', '#736a77', '#9e8794', '#dcac9d'), 'P0:1,11 4,8 6,8 5,5 8,3 10,5 14,2 13,7 11,8 13,10 10,13 6,14 3,13;P1:2,11 5,9 7,9 6,6 8,4 10,6 13,4 12,7 10,8 12,10 10,12 6,13 4,12;P2:5,11 8,9 7,6 8,5 10,7 12,5 11,7 9,8 10,10 9,11 7,12;L3:6,11 8,10 9,8 11,7;L4:9,7 11,6;L3:7,10 7,11;L4:11,6 12,5', 'P0:2,23 7,17 12,16 9,11 12,8 16,6 20,9 27,4 30,3 28,12 24,15 22,16 25,19 26,22 23,25 19,27 11,29 6,27;P1:4,23 8,18 13,18 14,16 11,11 13,9 16,8 20,11 27,6 28,6 26,12 23,14 20,16 23,20 24,22 22,24 18,25 11,27 7,26;P2:7,23 12,21 16,18 15,14 13,11 16,10 19,13 22,11 26,8 24,12 20,14 18,17 20,20 18,23 12,25;L3:10,23 15,21 18,18 17,14 15,12;L4:20,14 23,12 25,10;L2:10,23 15,23 19,20;L4:21,12 23,11 25,8'),
 362:(('#3b2c37', '#654254', '#995868', '#c87576', '#e9aa93'), 'P0:1,11 3,8 6,8 8,5 13,1 14,4 13,7 14,9 12,12 9,14 8,12 5,14 5,12 2,13;P1:2,11 4,9 7,9 9,6 13,3 13,5 12,7 13,9 11,11 9,12 8,11 6,12 6,11 3,12;P2:4,11 7,10 8,8 10,6 13,4 12,7 11,8 12,9 10,11 8,10 7,11;L3:6,11 9,9 10,7 12,6;L4:11,6 12,5;L1:9,11 10,8;L4:9,8 11,7', 'P0:2,23 6,17 12,16 16,10 23,5 28,2 30,7 29,13 27,16 29,19 26,24 20,29 17,26 12,29 10,26 5,28 3,26;P1:4,23 7,19 13,18 17,12 24,7 27,5 28,7 27,13 25,16 27,19 25,23 20,27 17,24 12,27 11,24 5,26 4,25;P2:7,23 12,21 16,18 20,12 24,9 27,7 26,12 23,16 24,18 22,22 19,23 16,22 12,24;L3:10,23 15,21 19,16 22,13 25,11;L4:22,12 24,10 26,9;L1:17,24 18,20 22,16;L3:11,24 15,22 17,20;L4:21,14 24,11'),
 411:(('#513727', '#966134', '#c18a4c', '#e8b460', '#ffe1a0'), 'P0:2,6 6,3 9,3 12,5 14,9 13,12 10,14 7,13 6,10 8,9 10,10 11,9 10,6 7,5 5,7 4,10 1,9;P1:3,6 6,4 9,4 11,6 13,9 12,12 10,13 8,12 7,10 8,10 10,11 12,9 11,6 9,5 6,5 4,7 3,9 2,8;P2:4,6 6,5 9,5 11,7 10,6 7,6 5,7;L3:8,12 10,12 12,10;L4:5,6 6,5 8,5;L2:9,12 10,11;D4:11,7 6,5', 'P0:3,12 8,8 13,6 19,6 24,9 28,14 30,19 28,25 23,29 17,28 12,24 12,20 16,18 21,21 23,19 22,15 19,12 14,11 9,14 8,19 4,21 2,18;P1:5,13 10,9 14,8 19,8 23,11 26,15 28,19 26,24 22,27 17,26 14,23 14,20 16,20 21,23 25,19 24,15 20,10 14,9 9,12 7,15 6,19 4,18;P2:7,13 11,10 15,9 19,9 22,12 21,11 15,10 11,12 9,15;L3:15,23 18,25 22,25 26,21;L4:10,11 14,9 17,9;L2:18,24 19,23 20,22;L3:21,12 23,14 25,15;D4:8,13 14,10'),
 412:(('#59392a', '#965735', '#c78d4e', '#eabb6c', '#f9e3a9'), 'P0:1,10 3,6 7,5 10,3 13,5 14,8 13,10 9,13 5,13 2,12;P1:2,10 4,7 7,6 10,4 12,5 13,8 12,10 9,12 5,12 3,11;P2:3,9 5,7 8,7 10,5 12,6 12,8 10,9 7,9 5,10;L3:4,10 7,10 10,9 12,8;L4:5,8 8,7 10,6;L1:7,10 8,11 10,11;D4:6,8', 'P0:2,21 5,15 9,12 15,11 20,7 24,7 28,9 30,14 29,19 26,22 21,24 16,27 10,28 5,26;P1:4,21 6,16 10,14 16,13 20,9 24,9 27,11 28,14 27,18 24,21 20,22 15,25 10,26 6,24;P2:6,19 9,16 13,15 17,15 21,11 24,10 27,12 26,16 22,18 18,19 13,20 9,21;L3:8,21 13,21 18,20 23,18 26,17;L4:10,18 14,16 18,16 21,13 24,12;L1:12,22 16,23 21,21 24,19;L3:12,19 17,18 20,17;D4:11,17 24,13'),
 571:(('#313e38', '#53644c', '#7c8252', '#a8ab6a', '#ecdea6'), 'P0:3,8 5,5 7,4 8,2 10,3 12,6 14,8 13,11 10,13 7,13 4,11;P1:4,8 6,6 8,5 8,3 10,4 11,6 13,8 12,11 10,12 7,12 5,10;P2:5,8 7,6 9,5 11,7 12,8 11,10 9,11 6,10;L3:6,8 8,6 10,7;L4:7,8 8,7;D4:8,7;D3:10,9 7,10', 'P0:5,17 9,11 14,9 16,3 20,4 23,9 25,13 29,16 30,20 27,24 23,27 17,29 11,27 7,24;P1:7,17 10,12 16,11 17,5 19,6 21,10 23,14 27,17 28,20 25,23 22,25 17,27 12,25 9,23;P2:10,17 13,13 17,12 18,8 20,11 21,15 25,17 26,20 23,23 18,25 13,23 10,21;L3:11,18 14,15 18,14 20,15;L4:14,17 17,15 18,16;L3:12,21 16,22 20,21;D4:15,17 17,16;D2:21,19 20,23 14,21'),
 572:(('#483538', '#7b454b', '#af6367', '#d89280', '#f2c1a2'), 'P0:6,2 10,3 10,6 13,8 14,11 11,14 6,14 3,12 2,9 4,6 6,5;P1:7,3 9,4 9,6 12,8 13,11 10,13 6,13 4,11 3,9 5,7 7,6;P2:5,8 7,6 9,7 11,9 12,11 10,12 6,12 5,11;L3:5,9 7,8 10,8 11,10;L4:6,9 8,8;L1:5,11 7,12 10,12;D4:7,8', 'P0:12,3 19,5 21,8 20,12 26,16 29,20 30,24 27,27 22,29 13,30 7,28 3,23 3,19 6,14 11,11 12,7;P1:14,5 18,6 19,8 18,13 24,17 27,21 28,23 25,26 21,27 13,28 8,26 5,22 5,19 8,15 13,12 14,8;P2:9,17 14,13 17,13 22,17 25,21 25,24 21,26 14,27 9,25 8,22;L3:8,19 12,17 16,16 20,17 23,19;L4:12,19 15,18 17,17;L1:9,23 12,25 17,25 22,23;L3:10,20 14,19 19,19 22,20;L4:13,18 16,17'),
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
    d.text((15,12),"ORIGINS | Archived dark lanes and river-edge fauna drops: matched before/after",font=h,fill="#edf3fb")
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
    with ZipFile(out/"ORIGINS-Archived-Dark-Wet-Drops-Editable.zip","x") as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    (out/"Archived-Dark-Wet-Drops-Before-After.png").write_bytes(png(sheet(before,art)))
    (out/"Identity.json").write_bytes(files["Identity.json"])

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ("archive","catalog","out"):p.add_argument(k,type=Path)
    a=p.parse_args();export(a.archive,a.catalog,a.out)
