"""Four exact historical workshop item icons: manually authored pixel geometry, no dispatch."""
import argparse
from dataclasses import asdict, dataclass
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from PIL import Image, ImageDraw, ImageFont

NS = "origins_issued_materials"


@dataclass(frozen=True)
class Identity:
    name: str
    carrier: str
    cmd: int
    use: str
    source: str


ITEMS = {
    "frostiron_ingot": Identity("Frostiron Ingot", "iron_ingot", 423214, "Cast cold-worked metal blank",
        "world-zero/profession_chains.py and the existing canonical workshop pack"),
    "stormfern_wrap": Identity("Stormfern Wrap", "paper", 423241, "Folded Stormfern cloth repair binding",
        "world-zero/profession_chains.json:stormfern_wrap"),
    "reedlock_poultice": Identity("Reedlock Poultice", "paper", 423242, "Prepared, sealed herb compress",
        "world-zero/profession_chains.json:reedlock_poultice"),
    "blackglass_rivet": Identity("Blackglass Rivet", "copper_ingot", 423243, "Forged headed copper pin",
        "world-zero/profession_chains.json:blackglass_rivet"),
}
PALETTES = {
    "frostiron_ingot": ("#242e41","#2e455b","#45647a","#628397","#82a3b0","#acc9cb","#d1e3dd"),
    "stormfern_wrap": ("#2c3530","#46504a","#73745c","#a39e79","#c1b68e","#dfd1ab","#fff0c8",
                       "#4b6c54","#6d9166","#99af76"),
    "reedlock_poultice": ("#252d24","#383f28","#535535","#77734a","#9c8754","#c8a96c","#f0d597",
                          "#4a6140","#68815a","#9da86b"),
    "blackglass_rivet": ("#2b2227","#463034","#693c35","#8f4e3a","#ad664c","#d58a5b","#efb178",
                        "#465b50","#63816b"),
}


def brush(key, size):
    image=Image.new("RGBA",(size,size))
    d=ImageDraw.Draw(image)
    palette=PALETTES[key]
    def shape(n,*points): d.polygon(points,fill=palette[n])
    def line(n,*points): d.line(points,fill=palette[n],width=1)
    def dot(n,*points):
        for point in points:d.point(point,fill=palette[n])
    return image,shape,line,dot


def ingot_16():
    im,p,l,d=brush("frostiron_ingot",16)
    p(0,(2,9),(5,5),(12,4),(14,7),(13,11),(5,12),(1,11))
    p(1,(2,9),(5,10),(13,9),(13,10),(5,11),(2,10))
    p(2,(5,10),(13,8),(13,10),(6,11))
    p(3,(3,8),(5,6),(12,5),(13,7),(11,8),(5,9))
    p(4,(3,8),(5,6),(12,5),(13,7),(8,8),(5,8))
    l(6,(5,6),(11,5));d(5,(4,7),(12,6),(6,9))
    return im


def wrap_16():
    im,p,l,d=brush("stormfern_wrap",16)
    p(0,(3,4),(7,3),(10,4),(11,6),(14,8),(14,12),(12,13),(8,11),(5,12),(2,10),(1,7))
    p(2,(2,7),(3,10),(5,11),(8,10),(12,12),(13,11),(10,9),(9,6),(6,4),(4,5))
    p(3,(7,6),(10,6),(13,8),(13,11),(11,11),(8,9))
    p(4,(7,4),(9,5),(10,6),(8,8),(5,10),(3,9),(2,7),(4,5))
    p(5,(3,5),(6,4),(7,5),(6,7),(4,8),(3,7))
    l(6,(3,5),(5,5));d(6,(3,6))
    p(1,(4,6),(5,6),(5,7),(4,7))
    l(7,(9,6),(8,8),(7,9));l(8,(10,6),(9,8),(8,9))
    l(5,(11,9),(13,10));d(4,(12,11))
    return im


def poultice_16():
    im,p,l,d=brush("reedlock_poultice",16)
    p(0,(6,2),(9,2),(9,4),(11,5),(13,8),(13,11),(10,13),(5,13),(2,11),(2,8),(4,5),(6,4))
    p(7,(4,7),(5,5),(7,5),(9,5),(11,7),(12,10),(10,12),(5,12),(3,10))
    p(2,(4,9),(7,10),(11,9),(11,11),(9,12),(5,12),(3,10))
    p(3,(4,8),(6,6),(9,6),(11,8),(10,10),(6,10),(4,9))
    p(8,(4,8),(5,7),(9,7),(10,8),(9,9),(5,9))
    l(4,(6,3),(8,3),(8,4));d(6,(6,3))
    l(5,(5,5),(10,5));d(6,(7,5));d(4,(11,7),(11,10),(5,11))
    return im


def rivet_16():
    im,p,l,d=brush("blackglass_rivet",16)
    p(0,(2,11),(8,5),(8,3),(10,2),(13,2),(14,4),(13,7),(11,8),(5,13),(2,13))
    p(1,(3,11),(9,6),(11,7),(4,12),(3,12))
    p(3,(4,11),(8,6),(10,7),(5,12),(3,12))
    l(5,(4,10),(8,6));d(4,(3,11))
    p(2,(9,4),(10,3),(13,3),(13,5),(11,7),(9,7))
    p(4,(9,4),(10,3),(13,3),(13,4),(11,5),(9,5))
    l(6,(10,3),(12,3));d(5,(9,4),(12,6));d(7,(10,5),(11,6))
    return im


def ingot_32():
    im,p,l,d=brush("frostiron_ingot",32)
    p(0,(4,18),(10,10),(25,8),(29,14),(27,22),(11,25),(3,22))
    p(1,(4,19),(10,20),(26,16),(27,15),(27,21),(11,24),(4,21))
    p(2,(10,21),(25,18),(27,17),(26,20),(11,23),(8,22))
    p(3,(5,17),(10,11),(25,9),(28,14),(24,17),(11,20))
    p(4,(7,16),(11,12),(24,10),(26,14),(23,16),(12,18),(9,18))
    p(5,(10,13),(12,11),(24,10),(22,12),(12,15))
    l(6,(11,11),(22,10));l(5,(8,14),(6,16));l(4,(12,20),(23,18))
    l(2,(13,17),(17,16),(19,16));l(1,(6,21),(9,22))
    d(6,(25,11),(9,13));d(4,(25,20),(25,16));d(3,(14,22),(18,21))
    return im


def wrap_32():
    im,p,l,d=brush("stormfern_wrap",32)
    p(0,(4,9),(9,7),(15,6),(20,8),(22,12),(26,14),(29,18),(28,24),(24,26),(20,24),
        (17,22),(11,24),(5,21),(3,17),(2,13))
    p(2,(3,13),(5,18),(7,21),(11,23),(15,21),(19,21),(24,25),(27,23),(27,20),(24,17),(20,14),
        (17,9),(14,7),(9,8),(5,10))
    p(3,(16,14),(21,12),(25,15),(28,18),(27,22),(24,24),(22,21),(17,19))
    p(4,(5,11),(11,8),(16,8),(20,10),(20,13),(17,17),(13,20),(9,21),(6,18),(4,15))
    p(5,(5,11),(10,9),(15,9),(16,11),(13,15),(9,17),(6,16),(4,13))
    p(2,(7,12),(10,11),(12,11),(13,13),(11,15),(8,15),(6,14))
    p(1,(8,12),(10,12),(11,13),(10,14),(8,14))
    l(6,(6,11),(9,9),(13,9));l(4,(7,16),(10,17),(13,15))
    p(7,(20,10),(22,12),(20,15),(18,19),(15,21),(13,21),(15,19),(16,16))
    l(9,(20,12),(19,14),(18,16),(16,19));l(8,(21,13),(20,15),(19,17))
    l(5,(22,16),(25,18),(27,19));l(4,(21,19),(24,21),(25,23))
    l(2,(25,23),(26,22));d(5,(7,18),(12,21),(23,18))
    return im


def poultice_32():
    im,p,l,d=brush("reedlock_poultice",32)
    p(0,(12,4),(17,3),(20,5),(19,8),(21,9),(25,13),(27,18),(26,23),(22,26),(16,28),
        (9,27),(5,24),(4,20),(5,15),(8,11),(12,9),(11,7))
    p(2,(6,15),(9,12),(13,10),(19,10),(24,14),(26,18),(25,22),(21,25),(15,27),(9,26),(6,23),(5,20))
    p(7,(6,16),(8,13),(12,11),(20,11),(24,15),(25,19),(22,24),(17,25),(10,25),(7,23),(6,20))
    p(3,(7,17),(11,14),(17,12),(21,13),(24,17),(22,21),(20,23),(13,23),(9,21))
    p(8,(8,17),(11,15),(16,14),(21,14),(23,17),(20,19),(17,20),(11,20),(9,19))
    p(4,(12,6),(14,5),(17,4),(19,5),(18,8),(14,8))
    l(6,(13,6),(16,5));l(5,(12,9),(16,9),(20,8));l(4,(11,10),(19,10),(21,9))
    l(5,(20,9),(21,12));l(1,(20,22),(17,24),(11,24));l(9,(9,17),(11,16),(14,16))
    l(3,(6,19),(8,21),(9,23));d(5,(13,8),(14,11),(9,14));d(4,(21,13),(24,17),(19,23))
    return im


def rivet_32():
    im,p,l,d=brush("blackglass_rivet",32)
    p(0,(4,23),(16,11),(17,7),(21,4),(26,4),(29,7),(28,11),(24,15),(20,17),(9,27),(5,27),(3,25))
    p(1,(5,23),(17,12),(20,13),(21,15),(10,25),(6,26),(4,25))
    p(3,(5,23),(18,12),(20,14),(9,24),(6,25),(5,24))
    p(2,(17,8),(20,5),(26,5),(28,7),(28,10),(24,14),(21,16),(18,14),(17,12))
    p(4,(18,8),(21,6),(26,5),(28,7),(26,10),(22,12),(19,11))
    p(5,(20,7),(23,6),(26,6),(26,7),(23,9),(21,9),(20,8))
    l(6,(21,6),(25,6));l(5,(7,22),(16,14));l(2,(8,24),(16,16))
    l(7,(20,11),(22,12),(24,11));d(8,(21,11),(24,10));d(5,(5,23),(8,22),(25,12))
    d(4,(4,25),(7,24),(22,14))
    return im


DRAW = {
    "frostiron_ingot": (ingot_16, ingot_32),
    "stormfern_wrap": (wrap_16, wrap_32),
    "reedlock_poultice": (poultice_16, poultice_32),
    "blackglass_rivet": (rivet_16, rivet_32),
}


def png(image):
    buf=BytesIO()
    image.save(buf,format="PNG",compress_level=9)
    return buf.getvalue()


def audit(image):
    x,y=image.size
    a=image.getchannel("A")
    l,t,r,b=a.getbbox()
    if a.getextrema()!=(0,255) or set(a.getdata())!={0,255} or not (l>=1 and t>=1 and r<=x-1 and b<=y-1):
        raise ValueError("expected binary alpha and minimum one-pixel transparent border")


def contact(art):
    image=Image.new("RGB",(736,274),"#1a222d")
    d=ImageDraw.Draw(image)
    font=ImageFont.load_default(size=12); title=ImageFont.load_default(size=16)
    d.text((16,12),"ORIGINS | Workshop material silhouettes",font=title,fill="#edf5fb")
    d.text((16,35),"Original pixels at 1x · dark and pale inventory checks",font=font,fill="#b9cbd8")
    for x,(key,(sm,lg)) in enumerate(art.items()):
        left=12+180*x
        d.rounded_rectangle((left,57,left+174,256),radius=8,fill="#273444",outline="#445568")
        d.text((left+9,67),ITEMS[key].name,font=font,fill="#edf5fb")
        d.text((left+9,83),str(ITEMS[key].cmd),font=font,fill="#a9bed0")
        for j,(bg,caption) in enumerate((("#142031","Dark"),("#e2e0d3","Pale"))):
            y=108+65*j
            d.rectangle((left+8,y,left+165,y+60),fill=bg)
            d.text((left+13,y+5),caption,font=font,fill="#a7bbce" if j==0 else "#38475a")
            image.paste(sm,(left+50,y+19),sm)
            image.paste(lg,(left+103,y+12),lg)
            d.text((left+48,y+41),"16",font=font,fill="#a7bbce" if j==0 else "#38475a")
            d.text((left+112,y+45),"32",font=font,fill="#a7bbce" if j==0 else "#38475a")
    return image


def export(out):
    out.mkdir(parents=True,exist_ok=False)
    art={k:tuple(draw() for draw in funcs) for k,funcs in DRAW.items()}
    entries={}
    evidence={}
    for k,(small,large) in art.items():
        audit(small);audit(large)
        model=f"assets/{NS}/models/item/{k}.json"
        path=f"assets/{NS}/textures/item/{k}.png"
        edit=f"editable/{k}_32.png"
        entries[model]=json.dumps({"parent":"minecraft:item/generated","textures":{
            "layer0":f"{NS}:item/{k}"}},separators=(",",":")).encode()
        entries[path]=png(small)
        entries[edit]=png(large)
        evidence[k]={**asdict(ITEMS[k]),"native16":path,"editable32":edit,"model":model,
                     "native16_sha256":sha256(entries[path]).hexdigest(),
                     "editable32_sha256":sha256(entries[edit]).hexdigest()}
    data={"schema":"origins/issued-workshop-material-art/1","items":evidence,
        "default_active":False,"namespace_only":True,"carrier_overrides":False,
        "art_real_minecraft_client_verified":False}
    entries["Identity.json"]=json.dumps(data,indent=2,sort_keys=True).encode()+b"\n"
    with ZipFile(out/"ORIGINS-Issued-Workshop-Materials-Visual-Candidate.zip","x") as z:
        for path,body in sorted(entries.items()):
            z.writestr(ZipInfo(path,(2026,1,1,0,0,0)),body,ZIP_DEFLATED,compresslevel=9)
    (out/"Workshop-Materials-True-Size.png").write_bytes(png(contact(art)))
    (out/"Identity.json").write_bytes(entries["Identity.json"])
    return data


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out",type=Path)
    print(json.dumps(export(cli.parse_args().out),indent=2))
