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
NS="origins_archived_spectral_cave_review"
IDENTITIES={
 441:('Perla del cuello de Misdreavus', 'Misdreavus', 'drop', 'orb', '-'),
 442:('Cristal pectoral de Mismagius', 'Mismagius', 'drop', 'crystal', '-'),
 461:('Spectral Wick', 'Litwick', 'drop', 'flame', '-'),
 462:('Wandering Lantern', 'Lampent', 'drop', 'flame', '-'),
 463:('Brasa espectral', 'Chandelure', 'drop', 'flame', '-'),
 641:('Mist Marble', 'Gastly', 'drop', 'orb', '-'),
 642:('Phantom Eye', 'Haunter', 'drop', 'orb', '-'),
 643:('Colmillo de Gengar', 'Gengar', 'drop', 'fang', '-'),
 651:('Tattered Gauze', 'Duskull', 'drop', 'cloth', '-'),
}
ENGLISH={
 441:'Misdreavus Neck Pearl',
 442:'Mismagius Chest Crystal',
 461:'Spectral Wick',
 462:'Wandering Lantern',
 463:'Spectral Ember',
 641:'Mist Marble',
 642:'Phantom Eye',
 643:'Gengar Fang',
 651:'Tattered Gauze',
}
# Independent hand-authored operations for the 16px and 32px grids.
DATA={
 441:(('#442c44', '#824760', '#b77082', '#e797a0', '#f8d5cb'), 'P0:5,5 8,3 12,4 14,7 13,11 9,13 5,12 3,9;P1:6,5 8,4 11,5 13,7 12,11 9,12 6,11 4,9;P2:6,6 8,5 11,6 12,8 10,10 7,10 5,8;L3:6,7 8,6 10,6;L4:7,7 8,6', 'P0:10,9 16,6 23,7 27,10 30,16 29,21 25,26 18,28 11,26 7,22 5,16;P1:11,10 16,8 23,9 26,12 28,16 27,21 24,24 18,26 12,24 9,21 7,16;P2:11,13 16,9 22,10 25,13 26,17 23,21 18,23 13,21 10,17;L3:11,15 15,12 18,11 21,12;L4:13,15 16,13 18,13'),
 442:(('#36263d', '#683a5e', '#a25c7d', '#dc839c', '#f5bdbc'), 'P0:2,5 6,3 8,2 12,3 14,6 11,10 8,14 6,13 4,9;P1:3,5 6,4 8,3 11,4 13,6 10,10 8,13 7,12 5,9;P2:4,5 8,4 9,6 8,9 8,12 6,9;L3:4,6 8,6 11,4;L4:7,6 8,5', 'P0:3,12 9,7 16,3 23,4 28,6 30,12 25,19 21,23 17,29 13,27 9,20;P1:5,12 10,8 16,5 23,6 27,8 28,12 24,18 20,22 17,27 14,25 10,19;P2:6,12 11,9 16,6 20,9 19,15 18,20 17,25 14,22 11,18;L3:7,12 12,13 18,12 22,9 26,8;L4:13,12 16,9 18,9'),
 461:(('#352b3e', '#574861', '#827094', '#a994b4', '#e0c8d8'), 'P0:2,12 4,8 7,8 9,6 9,3 11,2 13,4 13,6 11,8 11,10 8,13 4,14;P1:3,12 5,9 8,9 10,7 10,4 11,3 12,4 12,6 10,8 10,10 7,12 4,13;P2:4,12 6,10 8,10 10,8 9,10 7,12;L3:8,9 10,7 11,5;L4:11,4 11,5;L2:10,4 10,2 11,1;D4:11,2', 'P0:3,25 6,20 10,17 15,17 19,13 19,7 21,3 25,2 28,5 29,10 27,14 24,17 23,21 18,26 12,29 6,29;P1:5,25 7,21 11,19 16,19 21,14 21,8 23,5 25,4 27,6 27,10 25,14 22,17 21,21 17,24 11,27 7,27;P2:7,25 10,22 14,22 17,20 21,17 20,21 16,24 12,26;L3:14,21 18,19 22,15 24,12 24,8;L4:24,6 25,5 25,7;L2:22,7 22,5 23,3;D4:24,4 25,3;D3:23,5'),
 462:(('#302c45', '#55506b', '#93819d', '#c4a4c6', '#f4dcdf'), 'P0:3,5 6,3 6,1 10,1 10,3 13,5 12,7 10,8 11,10 10,13 8,14 5,13 4,11 6,8 4,7;P1:4,5 7,4 7,2 9,2 9,4 12,5 11,6 9,8 10,10 9,12 8,13 5,12 5,11 7,8 5,6;P2:6,10 8,8 9,10 8,12 6,12;L3:5,5 7,5 9,5 11,5;L4:7,10 8,9;P3:7,9 9,9 9,11 7,12 6,11;L4:7,10 8,9;D0:8,12', 'P0:6,10 12,5 12,2 20,2 21,6 26,8 29,11 26,15 22,16 21,18 23,22 22,26 17,29 11,28 8,26 8,21 12,17 8,15;P1:8,11 13,7 14,4 19,4 19,7 24,9 27,11 25,13 21,14 19,18 21,22 20,25 17,27 12,26 10,25 10,21 14,17 10,14;P2:12,22 15,18 17,17 19,20 19,23 17,25 13,25;L3:10,11 15,10 19,10 24,11;L4:15,21 17,19 17,22;P3:13,22 16,18 19,20 19,23 17,25 13,25;L4:15,23 16,21 17,20;L2:12,22 12,24;L0:16,24 16,26;D4:18,22'),
 463:(('#372742', '#654279', '#a76ca6', '#e5a9d2', '#fae4f1'), 'P0:1,10 4,7 4,4 7,5 8,2 10,1 11,4 10,7 13,5 14,8 13,12 10,14 5,13;P1:2,10 5,8 5,6 7,7 9,4 10,3 10,5 9,8 12,7 13,7 13,9 12,11 10,13 5,12;P2:5,10 7,8 9,8 10,9 12,8 11,11 9,12 6,12;L3:5,11 8,10 10,11 12,9;L4:8,10 9,9', 'P0:2,21 8,16 8,12 6,8 12,9 15,13 17,9 18,5 22,2 24,6 23,12 22,15 27,12 29,13 30,18 28,24 24,28 19,30 11,29 6,26;P1:4,21 10,17 10,12 9,10 12,11 15,15 18,12 20,6 22,5 22,8 21,13 20,17 25,16 27,14 28,17 28,20 26,23 23,26 19,28 12,27 7,25;P2:10,22 13,18 17,17 19,20 23,20 26,17 26,21 23,24 20,26 14,26;L3:10,23 14,22 17,20 20,23 24,22 26,19;L4:14,22 17,19 18,21'),
 641:(('#332e43', '#5c576e', '#88859b', '#aeb2bb', '#e7dce0'), 'P0:1,11 3,8 5,8 4,5 6,3 10,3 12,5 12,7 14,9 13,12 11,14 7,13 3,14;P1:2,11 4,9 6,9 5,6 7,4 10,4 11,5 11,8 13,10 12,12 10,13 7,12 4,13;P2:6,8 6,6 8,5 10,5 11,7 10,10 8,11 6,10;L3:4,11 6,10 8,11 11,12;L4:8,6 9,6;L2:7,9 9,8 10,6;D3:8,8', 'P0:2,23 7,17 10,16 7,12 9,7 14,5 20,5 25,9 26,14 28,17 30,21 28,26 24,29 18,28 14,26 10,29 5,29;P1:4,23 8,19 12,17 9,12 11,8 15,7 20,7 23,10 24,15 27,18 28,21 26,25 23,27 18,26 14,24 10,27 6,27;P2:12,14 12,11 15,8 19,8 22,10 22,15 20,20 16,22 13,20 11,17;L3:7,24 11,22 15,22 20,24 24,24;L4:15,11 17,10 19,11;L2:13,18 16,15 19,14 21,12;L3:14,18 17,17 20,15'),
 642:(('#41283c', '#744254', '#a77481', '#db9aa0', '#f5d6c6'), 'P0:1,8 5,5 8,3 11,5 14,7 13,9 10,11 7,13 4,11;P1:2,8 5,6 8,4 11,6 13,7 12,9 9,10 7,12 5,10;P2:4,8 7,6 9,5 12,7 10,9 7,10 5,9;L3:7,7 8,6 9,7 9,9 8,10 7,9 7,7;L4:9,7 9,8;L0:8,7 8,9;D4:9,7', 'P0:2,16 7,12 13,8 17,6 22,8 25,11 30,13 29,17 24,20 21,24 15,27 10,25 6,21;P1:4,16 8,13 14,10 17,8 21,10 25,13 28,14 27,17 23,19 19,23 15,25 11,23 8,20;P2:7,16 12,12 17,10 21,11 24,14 25,15 22,18 18,21 15,23 11,21;L3:15,14 17,12 19,14 20,17 18,20 16,21 14,19 14,16 15,14;L4:19,14 20,15 19,16;L0:17,14 17,19;L0:18,15 18,18;D4:19,15 18,14'),
 643:(('#3d2b49', '#65486c', '#a7849d', '#d8b7c4', '#fae5dc'), 'P0:2,4 6,2 10,2 13,4 14,7 12,11 9,14 7,14 8,10 8,8 5,7 3,6;P1:3,4 6,3 10,3 12,4 13,7 11,11 9,13 8,13 9,10 9,7 5,6;P2:5,4 9,3 11,4 12,6 11,9 10,11 10,7 8,5;L3:6,4 9,4 11,5;L4:8,4 10,4', 'P0:3,7 9,4 17,3 23,4 28,7 30,13 28,19 25,24 20,28 15,30 14,28 16,24 17,19 17,16 12,15 6,12;P1:5,7 10,6 17,5 23,6 27,8 28,13 26,19 24,23 19,27 16,28 18,24 19,19 19,15 13,13 7,10;P2:8,8 13,6 18,6 23,7 26,9 26,13 24,17 23,20 20,23 21,19 21,14 17,11 12,10;L3:10,8 15,7 19,7 23,9 25,11;L4:17,8 20,8 22,9'),
 651:(('#3d4140', '#686d63', '#92978a', '#b6b9a4', '#dad8bd'), 'P0:2,4 6,3 10,5 13,3 14,5 13,9 12,13 10,11 8,14 6,11 3,12 4,9 2,7;P1:3,5 6,4 10,6 13,4 13,6 12,9 11,11 10,10 8,12 6,10 4,11 5,9 3,7;P2:4,5 6,5 9,7 12,6 11,8 9,9 8,10 6,8 4,7;L3:4,6 6,6 9,7 12,6;L4:5,6 7,6;L1:7,8 7,10;D1:11,8', 'P0:3,8 8,6 14,7 20,10 26,5 29,6 30,10 28,17 26,24 24,28 21,25 20,22 16,29 13,27 11,23 5,26 6,21 7,18 3,15;P1:5,9 9,8 14,9 20,12 26,7 28,8 28,10 26,17 25,23 24,25 22,23 20,20 16,27 14,25 12,21 7,23 8,20 9,17 5,14;P2:7,10 10,9 15,11 20,13 26,9 25,14 22,17 19,17 16,22 14,19 11,17 9,14;L3:7,12 12,11 17,14 21,14 25,11;L4:9,12 12,12 15,13;L1:15,14 16,16 16,19;L2:19,15 21,17 21,19;D1:11,14 23,15'),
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
    d.text((15,12),"ORIGINS | Archived spectral cave fauna drops: matched before/after",font=h,fill="#edf3fb")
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
    with ZipFile(out/"ORIGINS-Archived-Spectral-Cave-Drops-Editable.zip","x") as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    (out/"Archived-Spectral-Cave-Drops-Before-After.png").write_bytes(png(sheet(before,art)))
    (out/"Identity.json").write_bytes(files["Identity.json"])

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ("archive","catalog","out"):p.add_argument(k,type=Path)
    a=p.parse_args();export(a.archive,a.catalog,a.out)
