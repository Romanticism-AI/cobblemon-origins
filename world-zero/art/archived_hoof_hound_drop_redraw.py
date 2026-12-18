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
NS="origins_archived_hoof_hound_review"
IDENTITIES={
 181:('Ember Ruff', 'Growlithe', 'drop', 'fur', '-'),
 182:('Sunmane Lock', 'Arcanine', 'drop', 'fur', '-'),
 281:('Ponyta Ember Hoof', 'Ponyta', 'drop', 'hoof', 'Fire_Horse_Foot'),
 282:('Cuerno de Rapidash', 'Rapidash', 'drop', 'horn', '-'),
 292:('Ninefold Tassel', 'Ninetales', 'drop', 'tail', '-'),
 551:('Apéndice de Riolu', 'Riolu', 'drop', 'fur', '-'),
 552:('Púa pectoral de Lucario', 'Lucario', 'drop', 'horn', '-'),
 721:('Ridge Horn', 'Rhyhorn', 'drop', 'fang', '-'),
 722:('Spiral Drill', 'Rhydon', 'drop', 'fang', '-'),
 723:('Rampart Horn', 'Rhyperior', 'drop', 'fang', '-'),
 761:('Ash Tooth', 'Houndour', 'drop', 'fang', '-'),
 762:('Inferno Horn', 'Houndoom', 'drop', 'fang', '-'),
}
ENGLISH={
 181:'Ember Ruff',
 182:'Sunmane Lock',
 281:'Ponyta Ember Hoof',
 282:'Rapidash Horn',
 292:'Ninefold Tassel',
 551:'Riolu Sensory Appendage',
 552:'Lucario Chest Spike',
 721:'Ridge Horn',
 722:'Spiral Drill',
 723:'Rampart Horn',
 761:'Ash Tooth',
 762:'Inferno Horn',
}
# Independent hand-authored operations for the 16px and 32px grids.
DATA={
 181:(('#523b31', '#925f43', '#bd8a5e', '#e4b479', '#f6d69f'), 'P0:1,7 4,4 6,5 9,3 10,5 13,4 14,7 12,10 13,11 9,14 7,12 4,13 4,11 2,11;P1:2,7 4,5 6,6 9,4 10,6 13,5 13,7 11,10 12,11 9,13 7,11 5,12 5,10 3,10;P2:4,7 7,6 9,5 10,7 12,6 11,9 9,11 7,10 5,11;L3:4,8 7,7 9,7 10,6;L4:6,8 8,7;L2:5,9 6,10;L3:8,9 10,8', 'P0:2,15 7,8 12,10 19,5 22,9 27,6 30,12 29,17 25,21 27,24 21,29 17,28 14,24 9,28 7,23 4,24 2,20;P1:4,15 8,10 13,12 18,7 21,11 27,8 28,12 27,16 23,21 25,24 21,27 17,26 14,22 10,26 8,21 5,22 4,20;P2:6,15 9,12 13,14 18,9 21,13 26,10 27,13 23,18 19,23 16,22 13,19 10,23 8,19;L3:7,16 11,14 14,15 18,13 19,11;L4:11,16 15,14 17,13;L2:8,18 11,20 12,22;L1:14,17 17,19 18,21;L3:19,17 22,15 24,12'),
 182:(('#503b2b', '#8f6443', '#c0925e', '#e5bc82', '#f8deb0'), 'P0:2,13 4,8 7,6 7,3 10,2 13,3 14,6 12,9 10,9 9,12 7,14 5,12;P1:3,12 5,8 8,7 8,4 10,3 13,4 13,6 11,8 9,8 8,12 7,13 5,11;P2:5,10 8,8 9,5 11,4 12,5 11,7 9,8 8,10 7,11;L3:6,10 9,7 11,5;L4:10,5 11,4;L1:7,9 8,10;D3:12,5', 'P0:3,27 7,18 13,14 14,8 17,5 24,3 28,5 30,10 28,15 24,18 21,18 19,23 16,28 13,30 9,26 6,29;P1:5,26 9,18 15,15 16,9 18,7 24,5 27,7 28,10 26,14 23,16 20,16 17,23 15,27 13,28 10,24 7,27;P2:8,24 11,19 17,16 18,10 21,8 25,7 27,9 25,13 21,15 18,18 16,24 13,26 11,23;L3:10,23 15,19 18,14 20,10 24,8;L4:20,11 22,9 24,8;L1:12,21 14,22 14,24;L2:17,16 20,16 24,13;L3:20,13 22,12 25,10'),
 281:(('#483430', '#724d3d', '#9e6950', '#c79263', '#e9bb81'), 'P0:2,9 3,5 7,4 9,2 13,3 14,6 13,10 11,13 7,14 3,13;P1:3,9 4,6 7,5 9,3 12,4 13,6 12,10 10,12 7,13 4,12;P2:4,8 5,6 8,6 10,4 12,5 12,7 10,9 8,10 5,10;L3:5,8 8,8 10,7 12,5;L4:7,7 9,6;L1:4,11 7,12 11,11;D4:10,6', 'P0:3,19 5,12 10,10 15,9 20,5 26,5 29,8 30,13 29,19 25,25 21,28 13,29 6,27 4,24;P1:5,19 7,13 11,12 16,11 21,7 26,7 28,9 28,13 27,19 23,24 20,26 13,27 7,25 6,23;P2:7,17 10,13 16,12 21,9 25,8 27,10 27,13 24,16 20,19 16,21 10,22 7,21;L3:9,17 14,17 18,16 23,13 26,10;L4:13,14 16,14 20,12;L1:7,23 12,24 18,23 23,21;L2:14,19 16,20 21,17;L4:18,14 20,13 23,11'),
 282:(('#4b3b3a', '#846655', '#b39072', '#ddba89', '#f5dcb0'), 'P0:2,13 3,9 6,6 8,6 9,3 12,3 14,1 14,5 11,8 10,11 7,13 4,14;P1:3,13 4,9 7,7 9,7 10,4 12,4 13,3 13,5 10,8 9,11 7,12 4,13;P2:5,11 7,8 9,8 10,6 12,5 11,7 9,9 8,11;L3:5,12 7,10 9,9 11,6;L4:10,7 12,5', 'P0:4,27 6,21 10,15 15,13 17,9 21,8 23,5 29,2 30,6 27,11 23,14 22,18 18,23 13,26 8,29 5,29;P1:6,27 8,21 12,16 16,15 19,10 23,9 25,6 28,4 28,6 26,10 21,14 20,18 16,23 12,24 8,27;P2:8,25 11,21 13,17 17,17 20,12 23,11 27,7 25,10 20,15 19,18 15,22 12,23;L3:9,25 13,22 17,19 20,15 23,12 27,8;L4:20,14 22,12 25,10'),
 292:(('#574034', '#9a704e', '#cfa171', '#e5bc8b', '#f8dbad'), 'P0:1,11 3,7 6,6 8,2 11,2 10,5 13,4 14,6 12,9 14,9 13,12 10,14 6,13 4,12 2,14;P1:2,11 4,8 7,7 9,3 10,3 9,6 12,5 13,6 11,9 13,10 12,11 10,13 7,12 4,11 2,13;P2:4,10 7,8 9,6 12,6 11,8 9,9 11,10 12,10 10,12 7,11;L3:6,10 9,8 11,7;L4:7,9 9,8;L1:7,11 9,11 10,10;D4:10,7', 'P0:2,23 6,16 12,13 16,7 21,3 24,3 23,7 21,10 27,8 30,10 29,14 26,18 30,19 29,23 25,27 20,29 13,28 8,25 4,29 2,27;P1:4,23 8,17 13,15 17,8 21,5 22,5 21,8 18,12 22,13 27,10 28,11 27,14 23,18 25,20 28,20 27,23 24,25 20,27 14,26 8,23 4,27;P2:7,22 12,18 16,15 19,10 20,8 20,12 17,15 22,15 26,12 24,16 20,19 22,22 25,21 22,24 19,25 14,24;L3:8,22 14,20 19,18 22,16 25,13;L4:15,20 19,18 20,17;L1:11,22 15,23 19,23 22,21;L3:15,20 19,21 23,19 25,17;L4:16,18 20,17 22,15'),
 551:(('#2c3244', '#415777', '#677fa0', '#89a8ba', '#d0d6d4'), 'P0:2,10 4,7 7,6 9,2 12,3 14,6 13,9 10,12 7,13 4,14 2,13;P1:3,10 5,8 8,7 9,4 12,4 13,6 12,9 10,11 7,12 4,13 3,12;P2:5,10 8,8 10,5 12,5 12,7 10,9 7,11 5,12;L3:5,11 8,10 10,8 11,6;L4:10,7 11,6', 'P0:4,21 7,16 13,13 17,8 19,4 23,4 27,6 29,10 29,15 26,20 21,24 14,26 8,29 4,28 3,25;P1:6,21 8,18 14,15 19,9 20,6 23,6 25,7 27,10 27,15 24,19 20,22 13,24 8,27 6,26 5,25;P2:8,21 11,18 16,15 20,10 22,7 25,8 26,11 25,15 22,18 18,21 12,23 8,25;L3:9,23 14,21 18,18 22,15 24,11;L4:22,11 23,9 24,9'),
 552:(('#3a3940', '#717078', '#a7a5aa', '#cfcbca', '#f4e7d3'), 'P0:2,12 7,5 11,1 14,5 12,8 9,13 7,14 4,13;P1:4,12 8,6 11,3 13,5 11,8 8,12 7,13;P2:5,11 8,7 11,4 11,7 9,10 7,12;L3:7,11 9,8 11,5;L4:8,10 10,7', 'P0:3,26 8,19 15,10 23,2 27,4 30,9 27,14 23,20 19,25 14,29 8,30 4,29;P1:5,26 10,19 17,10 23,5 26,6 28,9 25,14 21,19 17,25 13,27 8,28 6,27;P2:8,25 13,19 18,12 23,7 25,8 24,12 20,18 16,23 12,26 9,26;L3:10,25 15,21 20,15 23,11;L4:18,17 21,13 23,10'),
 721:(('#413d36', '#6f624e', '#a08b6e', '#c2aa83', '#e0cba2'), 'P0:2,12 4,8 8,5 9,2 12,3 14,5 13,9 10,12 6,14 3,14;P1:3,12 5,8 9,6 10,4 12,4 13,5 12,8 10,11 6,13 4,13;P2:4,11 7,8 10,6 11,5 12,5 11,8 9,10 6,12;L3:5,11 8,9 10,7 12,5;L4:8,9 10,7;L1:7,10 9,10 10,9;D3:10,7', 'P0:3,26 6,18 12,13 17,10 19,5 23,4 28,7 30,11 28,17 24,22 19,26 13,29 6,29;P1:5,26 8,19 14,14 19,11 20,7 23,6 27,9 28,11 26,17 22,21 18,24 13,27 7,27;P2:7,24 11,19 16,15 21,12 22,8 25,9 26,11 24,16 20,20 16,23 12,25;L3:8,24 12,21 16,18 20,15 23,11 24,9;L4:17,17 20,14 22,12;L1:13,19 14,21 17,22 20,20;L2:17,15 19,17 22,17;L4:21,13 23,11'),
 722:(('#3d3b39', '#68635c', '#9a8c7e', '#c5b19a', '#e5d9bd'), 'P0:2,11 3,8 5,8 6,5 8,5 9,3 11,3 14,1 14,5 12,7 12,9 10,9 9,12 7,12 5,14 3,13;P1:3,11 4,9 6,9 7,6 9,6 10,4 12,4 13,3 13,5 11,7 11,8 9,8 8,11 6,11 5,13 4,12;P2:4,11 6,10 8,9 9,7 11,6 12,5 11,7 10,7 8,10 6,11 5,12;L3:5,11 6,9 7,10 8,9 9,7 10,8 12,5;L4:9,7 10,6;L0:8,8 9,9;L1:5,10 6,11', 'P0:3,24 5,19 8,17 11,17 12,13 16,12 17,10 21,9 22,6 26,5 30,2 30,7 28,12 26,13 25,17 22,17 21,21 17,22 15,25 12,25 9,29 5,28;P1:5,24 7,20 9,19 12,19 14,14 17,14 19,11 22,11 24,7 27,7 28,5 28,8 26,11 24,12 23,15 20,16 19,20 16,20 14,23 11,23 8,27 6,26;P2:7,24 10,21 13,20 15,17 19,15 21,12 24,11 26,8 25,11 23,13 22,15 19,16 17,19 14,20 12,22 9,25;L3:8,25 10,22 12,23 15,18 17,19 20,14 22,15 25,10 27,8;L4:16,17 18,15 20,13;L0:11,20 13,22;L1:15,16 18,18;L0:20,12 22,14;L2:23,9 25,10'),
 723:(('#463e37', '#756251', '#a08369', '#c5a387', '#e5c49e'), 'P0:2,7 4,3 7,4 10,2 13,4 14,7 12,9 12,12 9,14 4,13 2,11;P1:3,7 5,4 7,5 10,3 12,5 13,7 11,9 11,11 9,13 4,12 3,10;P2:4,7 7,6 10,4 12,6 11,8 9,9 8,11 5,11 4,10;L3:5,8 8,7 11,6;L4:8,7 10,6;L1:6,10 8,11 10,9;D4:11,6', 'P0:3,15 7,7 10,5 16,8 21,3 26,4 30,10 30,15 27,19 26,23 22,27 16,29 9,28 4,24;P1:5,15 8,9 11,7 16,10 22,5 25,6 28,10 28,15 25,18 24,22 21,25 16,27 10,26 6,23;P2:7,15 11,10 16,13 21,7 25,8 27,11 26,14 23,16 21,21 18,24 12,25 8,22;L3:8,17 12,15 16,16 20,13 24,10;L4:17,14 21,11 23,10;L1:10,16 13,19 17,20 21,18;L2:11,22 15,24 19,23 21,21;L4:20,12 23,10 25,11'),
 761:(('#443437', '#775a53', '#a88a74', '#d0b99a', '#f3dcc0'), 'P0:3,4 6,2 10,3 13,5 14,8 12,11 9,14 8,12 9,9 7,8 4,9 2,7;P1:4,4 6,3 10,4 12,6 13,8 11,11 9,13 9,12 10,9 8,7 5,8 3,7;P2:4,5 7,4 10,5 12,7 12,8 10,10 10,8 7,6 5,7;L3:5,5 7,5 10,6 11,7;L4:8,5 10,6;L0:4,5 5,7;D2:6,4', 'P0:5,8 11,4 18,5 24,7 28,11 30,16 28,20 24,24 18,29 16,28 16,24 19,20 19,17 15,16 11,17 8,18 4,15;P1:7,8 12,6 18,7 23,9 27,13 28,16 26,19 23,22 18,27 18,24 21,21 21,17 18,15 14,14 9,16 6,14;P2:8,9 13,7 18,8 23,10 26,14 26,17 24,19 21,21 22,17 21,15 16,13 11,14 8,13;L3:9,10 14,10 18,11 23,14;L4:16,10 19,11 21,12;L0:8,9 10,11 10,14;L1:12,9 14,12 15,14;L3:21,14 25,16 24,18'),
 762:(('#3c3036', '#694c48', '#99725c', '#c59b71', '#e9c892'), 'P0:1,6 3,3 7,2 11,3 13,6 14,9 13,12 11,14 11,11 10,9 7,9 5,11 3,10;P1:2,6 4,4 7,3 11,4 12,6 13,9 12,12 12,11 11,8 7,8 5,10 4,9;P2:3,6 5,5 7,4 10,5 11,6 12,9 10,7 7,7 5,8;L3:4,6 7,5 10,6 11,7;L4:7,5 8,5;L3:6,6 9,6 11,7;D4:10,6', 'P0:2,12 6,7 12,4 20,5 25,8 29,14 30,20 28,26 24,30 24,25 23,21 20,18 15,17 12,18 9,22 5,21 3,18;P1:4,12 8,8 12,6 19,7 24,10 27,15 28,20 26,25 26,24 25,20 21,16 15,15 11,16 8,20 6,19 5,17;P2:6,12 9,9 13,8 18,8 23,11 25,15 26,19 23,17 20,14 15,13 11,14 8,17 7,16;L3:7,13 11,10 15,10 20,11 23,14 25,17;L4:13,10 16,10 19,11;L3:11,12 15,11 20,12 23,14 25,17;L2:22,16 24,19 26,22;D4:19,12 23,14'),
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
    d.text((15,12),"ORIGINS | Archived hoof and hound fauna drops: matched before/after",font=h,fill="#edf3fb")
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
    with ZipFile(out/"ORIGINS-Archived-Hoof-Hound-Drops-Editable.zip","x") as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    (out/"Archived-Hoof-Hound-Drops-Before-After.png").write_bytes(png(sheet(before,art)))
    (out/"Identity.json").write_bytes(files["Identity.json"])

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ("archive","catalog","out"):p.add_argument(k,type=Path)
    a=p.parse_args();export(a.archive,a.catalog,a.out)
