"""Four manually authored pixel silhouettes, no pack mounting or route override."""
import argparse,json
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw,ImageFont
from issued_material_sprite_batch import Identity,audit,png
NS="origins_workshop_redraw"
ITEMS={
 "frostiron_ore":Identity("Frostiron Ore","raw_iron",423213,"Rough iron seams in dark host rock","articuno/build_frostpine_art.py"),
 "frostiron_brace":Identity("Frostiron Brace","iron_ingot",423240,"Rigid riveted angle brace","regional/build_moraine_field_art.py"),
 "cistern_fitting":Identity("Cistern Fitting","copper_ingot",423244,"Copper plumbing elbow with two open collars","art/cistern_fitting.py"),
 "meltwater_cake":Identity("Meltwater Trail Cake","bread",423245,"Browned grain cake with cut crumb","regional/build_moraine_field_art.py")}
ROUTES={
 "frostiron_ore":["origins_frostpine:item/frostiron_ore"],
 "frostiron_brace":["origins_moraine_art:item/frostiron_brace","origins_frostiron_brace:item/frostiron_brace"],
 "cistern_fitting":["origins_cistern_fitting:item/cistern_fitting","origins_cistern_fitting:item/cistern_fitting_icon"],
 "meltwater_cake":["origins_moraine_art:item/meltwater_cake"]}
PRIOR_SHA256 = {
    "frostiron_ore": "0f179a470a853e7d3bebc77428fed0976edf924caa600b4dff91156e3f8b7b65",
    "frostiron_brace": "c842c431d57bbed97168b26e3b686bf075f3badaee8973726ed6e84efa661743",
    "meltwater_cake": "fcfe679eab3c84f33388b484b88558a5bb5a707e49dc2e16783131fe9bdc8888",
    "cistern_fitting": "f3b63ae81b2850ff2cd5fb5ceaca07c6b1182f514a2f9c5e336cb0dfdaf42426"
}
# Every vertex is authored on its own lattice. P = filled polygon; L = pixel
# line; D = pixel accents. Each image uses the same item's palette.
DATA={
"frostiron_ore":(
("#282937","#3d4351","#575f6c","#75818e","#46738c","#66a1b4","#a5ced0","#dae5d8"),
"P0:1,9 3,5 6,4 8,1 11,3 13,6 14,10 12,13 7,14 3,12;P1:2,9 4,6 7,5 10,11 12,13 7,13 3,11;P2:6,5 8,2 11,4 12,6 9,7 7,10 4,10 3,8;P3:8,3 10,4 10,5 8,6 7,5;P2:12,7 13,10 11,12 9,11;L4:4,8 6,7 7,7 8,6;L5:8,6 9,5 11,5;L4:7,11 9,10 10,8 12,8;L6:9,10 10,8 11,8;D7:10,8 7,6",
"P0:2,18 7,10 12,9 15,4 19,2 23,7 25,11 28,15 29,20 25,26 17,29 11,28 6,26;P1:3,17 7,12 12,10 15,17 19,18 25,26 17,28 12,27 7,24;P2:7,12 13,10 16,5 19,4 22,8 25,12 20,15 15,21 10,23 6,19;P3:12,11 15,8 17,5 20,5 22,8 20,12 15,14 10,16;P2:23,14 26,15 28,20 25,24 21,26 18,22;L4:6,17 10,16 13,13 17,12 21,9 24,10;L5:9,16 13,14 14,12 18,11 21,9;L6:14,12 17,12 20,10;L4:12,24 17,22 18,19 21,16 23,16 25,14;L5:16,23 18,20 21,18 23,18 25,16;L6:18,20 21,17 23,17;D7:17,12 22,17;D3:7,22 13,27 25,23"),
"frostiron_brace":(
("#293541","#344d5c","#4e6d80","#6c8998","#92aab2","#aebfc0","#d4ded6","#1c2a37"),
"P0:2,2 7,2 8,4 7,8 10,10 13,8 14,9 14,12 10,14 4,12 2,9;P1:3,8 6,8 9,11 13,9 13,11 10,13 5,11 3,10;P3:3,3 6,3 7,4 6,8 7,10 5,11 3,9;P4:4,3 6,3 6,6 5,9 4,9;L6:4,3 5,3;L5:3,4 3,7;P3:7,9 10,11 12,9 13,10 13,11 10,12 7,11;L5:7,9 9,10;D7:5,5 5,8 10,11 12,10",
"P0:4,3 14,4 16,7 13,17 17,20 21,21 26,17 29,18 29,24 21,29 11,27 6,23 4,18;P1:6,16 12,15 16,20 21,23 28,18 28,23 21,28 12,26 7,22;P3:5,4 13,5 15,7 12,15 13,18 17,21 13,25 8,22 6,19;P4:6,5 13,6 14,8 11,15 12,18 10,20 8,19 7,15;P4:15,21 21,23 27,19 28,20 26,23 21,26 16,25 13,24;L6:6,5 12,6;L5:7,8 7,13 8,17;L6:16,21 21,23 26,20;L2:13,26 20,27 26,24;P7:10,9 11,9 11,10 10,11 9,10;P7:9,14 10,14 10,16 9,16;L7:19,24 21,24;D7:24,23 25,22"),
"cistern_fitting":(
("#32252a","#51352d","#805041","#a97656","#c58e67","#e1b382","#ffcf99","#658274","#253034"),
"P0:1,4 4,2 8,3 11,5 13,6 14,9 13,12 11,13 8,11 8,8 6,7 3,8 1,6;P2:5,3 8,4 11,6 12,8 11,10 9,9 8,7 6,6;P4:5,3 8,4 11,6 11,8 10,7 8,6 6,5;P3:2,4 4,3 6,4 6,6 4,7 2,6;P8:2,5 4,4 5,5 4,6 3,6;L6:3,3 4,3;D5:2,4 6,4;P3:9,8 12,7 13,9 12,11 10,12 9,11;P8:10,9 12,8 12,10 11,11 10,11;L5:9,8 11,7;D7:7,6 11,8 9,10",
"P0:2,9 7,4 13,4 19,7 22,10 27,13 29,18 28,23 24,27 18,26 15,22 15,17 12,14 8,16 5,15 2,13;P2:10,5 15,6 20,9 24,12 26,17 25,20 22,22 19,21 16,18 15,15 12,12 9,8;P4:11,5 16,6 20,9 23,11 25,15 23,17 22,14 18,12 15,10 12,9;L6:13,6 16,7 19,9;L3:14,12 17,14 19,18;P3:3,9 7,6 10,5 13,7 14,10 12,13 8,15 5,14 3,12;P8:5,9 8,7 10,7 12,9 11,11 8,13 6,12 5,11;L6:5,8 8,6 10,6;L4:5,12 7,13 9,13;P3:16,17 20,14 25,14 28,17 27,22 24,25 20,25 17,23;P8:18,18 21,16 24,16 26,18 25,22 23,24 20,23 18,21;L6:17,17 21,15 24,15;L4:18,22 20,24 23,24;L7:15,10 16,10 19,12;D7:18,18 25,18 10,13"),
"meltwater_cake":(
("#39291f","#67432e","#936044","#b68350","#cf9f65","#e7bf82","#f9d8a0","#825c3a","#737b4a"),
"P0:1,9 4,5 9,3 12,4 14,7 14,10 11,12 4,13 1,12;P1:2,9 4,9 12,7 13,7 13,10 10,11 4,12 2,11;P4:2,9 4,6 10,4 12,5 13,7 11,8 4,10;P5:4,7 10,5 12,6 11,7 4,9 3,9;P2:4,10 12,8 13,9 10,10 4,12 2,11;L6:4,10 8,9 11,8;D5:3,11 8,10 10,9;D3:5,7 8,6 11,6;D8:7,10",
"P0:2,19 7,11 12,8 19,5 24,6 28,10 29,15 29,20 24,24 15,26 7,28 3,25;P1:3,19 7,19 16,16 24,14 28,14 28,20 23,23 14,25 7,27 4,24;P4:4,18 8,12 13,9 19,6 23,7 27,10 28,13 24,15 16,17 7,21;P5:6,17 10,12 15,10 20,7 24,8 26,11 25,13 18,15 10,18 6,19;L6:8,15 13,12 18,10 21,9;L3:23,9 25,10 26,12;P3:5,21 11,19 20,17 26,16 28,15 27,19 23,22 15,24 7,26 5,24;L6:6,22 12,20 18,19 24,17;L5:7,24 13,23 21,21 25,20;D7:8,22 12,22 17,20 20,20 23,19;D8:14,22 16,21 11,23;D3:11,14 16,12 21,10 23,12 18,13")}
def draw(key,n):
    if n not in (16,32): raise ValueError("exact 16/32 canvas required")
    palette,small,large=DATA[key]
    im=Image.new("RGBA",(n,n));d=ImageDraw.Draw(im)
    for op in (small if n==16 else large).split(";"):
        mode,points=op.split(":")
        coordinates=[tuple(map(int,c.split(","))) for c in points.split()]
        {"P":d.polygon,"L":d.line,"D":d.point}[mode[0]](coordinates,fill=palette[int(mode[1])])
    audit(im);return im

def compare(before,after):
    im=Image.new("RGB",(740,294),"#182230");d=ImageDraw.Draw(im)
    f=ImageFont.load_default(size=12);title=ImageFont.load_default(size=16)
    d.text((14,12),"ORIGINS | Workshop material redraws",font=title,fill="#eef6ff")
    d.text((14,36),"Before: exact old pixels, nearest sample | After: separately drawn 16 and 32",font=f,fill="#b8cad7")
    for j,(key,pair) in enumerate(after.items()):
        x=12+181*j;i=ITEMS[key]
        d.rounded_rectangle((x,58,x+172,281),radius=7,fill="#29384a",outline="#4e5c6c")
        d.text((x+8,70),i.name,font=f,fill="#edf5fc")
        d.text((x+8,88),str(i.cmd),font=f,fill="#b8cad7")
        for row,(bg,text) in enumerate((("#172132","#d6e3f0"),("#e3dfd2","#243646"))):
            y=108+81*row
            d.rectangle((x+7,y,x+165,y+74),fill=bg)
            d.text((x+15,y+5),"Before",font=f,fill=text)
            d.text((x+94,y+5),"After",font=f,fill=text)
            for n,px,prev in ((16,15,True),(32,40,True),(16,94,False),(32,120,False)):
                sprite=before[key].resize((n,n),Image.Resampling.NEAREST) if prev else pair[(n-16)//16]
                im.paste(sprite,(x+px,y+38-n//2),sprite)
                d.text((x+px+2,y+57),str(n),font=f,fill=text)
    return im

def export(out,before):
    originals={}
    for key in ITEMS:
        path=before/(key+".png")
        if sha256(path.read_bytes()).hexdigest()!=PRIOR_SHA256[key]:
            raise ValueError("wrong historical source sprite: "+key)
        with Image.open(path) as src:originals[key]=src.convert("RGBA")
    out.mkdir(parents=True,exist_ok=False)
    art={k:tuple(draw(k,n) for n in (16,32)) for k in ITEMS};rows={};files={}
    for k,(sm,lg) in art.items():
        path=f"assets/{NS}/textures/item/{k}.png";editable=f"editable/{k}_32.png"
        model=f"assets/{NS}/models/item/{k}.json"
        files[path],files[editable]=png(sm),png(lg)
        files[model]=json.dumps({"parent":"minecraft:item/generated","textures":{"layer0":f"{NS}:item/{k}"}},separators=(",",":")).encode()
        rows[k]={**asdict(ITEMS[k]),"existing_routes_untouched":ROUTES[k],"prior_png_sha256":sha256((before/(k+".png")).read_bytes()).hexdigest(),
                 "candidate_model":model,"native16":path,"editable32":editable}
    files["Identity.json"]=json.dumps({"schema":"origins/workshop-pixel-redraw/1","default_active":False,
        "pack_mount":False,"existing_dispatch_untouched":True,"client_verified":False,"items":rows},indent=2,sort_keys=True).encode()+b"\n"
    with ZipFile(out/"ORIGINS-Workshop-Batch-Two-Editable.zip","x") as z:
        for path,body in sorted(files.items()):
            z.writestr(ZipInfo(path,(2026,1,1,0,0,0)),body,ZIP_DEFLATED,compresslevel=9)
    (out/"Workshop-Batch-Two-Before-After.png").write_bytes(png(compare(originals,art)))
    (out/"Identity.json").write_bytes(files["Identity.json"])

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("before",type=Path);cli.add_argument("output",type=Path)
    a=cli.parse_args();export(a.output,a.before)
