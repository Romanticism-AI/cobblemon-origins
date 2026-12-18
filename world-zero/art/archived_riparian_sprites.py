"""Additional exact archived riparian material visuals; no active item mounting."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
from zipfile import ZipFile

from PIL import Image, ImageDraw
from archived_material_sprite_redraw import ARCHIVE, historic, sheet, png, audit
from inventory_material_sprites import safe_add

ROWS={
    4009:("Alga de ribera",None,"node","leaf",None),
    4010:("Nácar de remanso",None,"node","shell",None),
    4011:("Seda de corriente",None,"node","cloth",None),
    4023:("Sal de veta",None,"secondary","crystal",None),
}
LABEL={4009:"Riverweed",4010:"Backwater Nacre",4011:"Current Silk",4023:"Vein Salt"}
DATA={
4009:(("#213638","#355760","#438379","#5da696","#93c4ab","#aad6c4"),
 "P0:2,13 3,10 5,9 4,7 3,5 3,3 5,2 6,3 5,5 6,7 8,8 9,6 9,3 11,1 13,2 12,4 12,7 10,9 11,10 14,8 14,10 12,12 8,12 6,14 4,14;P1:3,13 5,10 7,10 6,8 5,6 4,5 4,3 5,3 4,5 5,7 8,9 10,7 10,4 11,2 12,2 11,4 11,7 9,10 11,11 13,10 12,11 8,11 6,13;L3:4,12 7,10 9,9 10,7 11,4 12,2;L2:4,4 5,7 7,8;L4:9,11 12,11;D5:10,6 4,12",
 "P0:4,28 6,22 11,19 8,15 6,11 6,6 10,3 13,5 11,9 11,13 15,16 18,17 20,13 19,7 23,2 28,3 26,8 26,13 23,18 21,20 24,20 28,17 30,19 28,23 24,25 18,24 14,27 10,29 5,30;P1:5,27 7,23 12,20 14,20 10,16 8,11 8,7 10,4 12,5 10,10 10,14 14,17 19,19 21,14 20,8 24,4 27,4 25,7 25,13 22,18 20,21 24,22 28,19 28,21 24,24 18,23 14,25 10,27;L3:7,26 11,24 15,21 18,21 21,18 24,13 24,8 25,5;L3:9,8 9,13 11,16 15,19;L4:19,22 24,22 27,20;L5:24,7 25,5;D4:12,23 23,15 11,16 5,26"),
4010:(("#302e38","#51555d","#778385","#a5ada1","#c2cbb4","#e9e6ce","#a9bfc1","#6d7e67"),
 "P0:1,9 3,6 6,4 9,2 12,3 14,5 14,8 13,10 11,13 7,14 3,13;P1:2,10 4,8 8,8 12,5 13,6 13,8 11,11 7,13 4,12;P3:2,9 4,6 7,5 9,3 12,4 13,5 12,8 10,10 6,10 4,11;P4:4,7 7,5 9,3 11,4 12,5 10,8 8,9 6,8 4,9;P6:6,8 9,7 11,5 11,7 9,9 7,9;L5:5,7 7,6 9,4 11,5;L7:6,11 9,11 11,9;D5:9,6",
 "P0:2,19 5,13 10,10 15,7 19,3 24,4 29,8 30,14 28,20 24,25 18,28 11,30 6,27 3,24;P1:4,21 7,17 12,18 17,17 23,13 28,10 29,14 27,19 24,23 18,27 11,28 7,26;P3:3,19 6,14 11,11 16,8 19,4 24,5 28,8 28,11 26,16 22,20 17,21 13,22 8,23 5,22;P4:6,17 10,13 15,10 19,6 23,7 26,9 26,12 23,16 20,18 15,19 11,18 8,20;P6:11,18 15,15 19,13 23,10 25,10 23,14 20,17 15,19;L5:7,16 10,14 14,12 18,8 21,7 24,9;L5:10,14 14,13 16,12;L7:10,25 15,26 20,24 23,22;D5:23,9 19,14 15,13;L2:23,21 26,18"),
4011:(("#3a2634","#63404a","#875557","#b6756e","#d3947b","#e8b58e","#f1cdb0"),
 "P0:1,9 3,6 5,5 9,5 12,6 14,8 13,11 12,12 12,14 10,14 9,12 7,12 6,14 3,14 3,12 1,11;P1:2,10 4,8 8,8 11,9 13,8 13,10 12,11 11,11 11,13 10,13 9,11 7,11 5,12 4,13 4,11;P3:2,8 4,6 6,6 10,6 12,7 13,8 11,9 9,9 7,8 4,8 3,10 2,10;L5:3,8 5,7 8,7 11,8 13,8;L4:4,10 7,9 10,10 12,10;D6:6,7 11,8;D4:10,12",
 "P0:2,19 4,14 8,11 13,9 19,10 24,11 29,15 30,19 27,23 26,25 26,29 23,30 20,27 19,24 14,24 10,27 8,30 5,29 6,24 3,23;P1:3,20 6,17 11,16 16,16 21,17 26,18 29,17 29,20 26,23 24,24 25,28 23,28 21,26 20,23 15,22 12,24 8,28 6,28 8,23 4,23;P3:3,18 5,15 9,13 14,11 19,11 24,13 28,15 29,17 26,18 22,18 17,17 13,16 9,17 6,18 4,21 3,21;P4:5,16 9,14 13,13 18,13 23,14 27,16 25,17 20,17 15,15 11,15 8,16;L6:5,17 9,15 13,14 17,14 20,15;L5:11,19 16,18 20,19 24,20 27,19;D6:22,15 26,16 14,14;L3:10,23 13,21 17,21;L4:22,24 23,27"),
4023:(("#2b2c3e","#515367","#818293","#a5a4b2","#c8c5d2","#e5dde7","#f5edeb"),
 "P0:1,11 2,7 4,6 6,3 8,4 10,2 12,4 12,7 14,8 14,11 12,13 7,14 4,13;P1:2,10 4,8 6,8 8,7 11,7 13,9 13,11 11,12 7,13 4,12;P3:3,8 5,7 6,4 8,5 8,8 6,10 4,9;P4:7,7 9,5 10,3 11,4 11,7 9,9 8,9;P3:10,10 12,8 13,9 13,11 11,12;L6:5,7 6,5 7,5;L6:9,6 10,4;L5:10,10 12,9;D4:6,11 3,11",
 "P0:2,23 4,17 8,13 12,7 16,8 19,4 23,5 26,9 25,14 28,17 30,22 27,26 22,28 15,29 8,28 4,26;P1:4,23 6,17 10,15 15,15 19,14 25,16 27,20 28,22 26,25 22,27 15,28 8,27 5,25;P3:6,17 9,14 11,9 14,8 17,11 17,15 15,18 10,21 7,19;P4:16,14 17,9 20,5 23,6 25,9 24,13 20,17 17,17;P3:21,21 24,17 27,19 28,21 27,24 23,25 20,24;P4:7,22 9,21 12,22 13,24 10,26 7,25;L6:10,14 12,10 14,9;L6:18,13 20,9 22,6;L5:21,21 24,19 26,20;L5:7,23 9,22 11,23;D5:13,16 20,14 25,21"),
}


def pixel(code,n):
    pal,*grams=DATA[code]
    im=Image.new("RGBA",(n,n))
    d=ImageDraw.Draw(im)
    for op in grams[{16:0,32:1}[n]].split(";"):
        lead,points=op.split(":")
        {"P":d.polygon,"L":d.line,"D":d.point}[lead[0]](
            [tuple(map(int,val.split(","))) for val in points.split()],fill=pal[int(lead[1])])
    audit(im)
    return im


def export(archive,catalog,output,preview):
    prior=historic(archive,catalog,ROWS)
    after={c:tuple(pixel(c,n) for n in (16,32)) for c in ROWS}
    desc={}
    with ZipFile(output,'x') as z:
        for code,imgs in after.items():
            versions={}
            for n,im in zip((16,32),imgs,strict=True):
                member=f'Editable{n}/{code}.png'
                raw=png(im);safe_add(z,member,raw)
                versions[member]=sha256(raw).hexdigest()
            desc[code]={"review_label_en":LABEL[code],"historical_name_unmodified":ROWS[code][0],
                "legacy_cmd":430000+code,"legacy_texture":prior[code][1],"legacy_sha256":prior[code][2],
                "candidate_pngs":versions}
        safe_add(z,"Proof.json",json.dumps({"scope":"archived riparian and secondary materials only",
            "archive_sha256":ARCHIVE,"current_source_or_gameplay_attested":False,"mountable":False,
            "items":desc},sort_keys=True,indent=2).encode()+b'\n')
    with preview.open("xb") as f:
        sheet(prior,after,{i:(LABEL[i],) for i in ROWS}).save(f,format="PNG")


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ("archive","catalog","output","preview"):
        p.add_argument(k,type=Path)
    a=p.parse_args()
    export(a.archive,a.catalog,a.output,a.preview)
