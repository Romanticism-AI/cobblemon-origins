"""Hand-pixeled inventory reviews for three existing workshop gear identities."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
from zipfile import ZipFile

from PIL import Image, ImageDraw
from inventory_material_sprites import json_bytes, png, safe_add, verify_underlays
from starter_tool_sprites import ToolRoute

SHIELD_PACK="e4d65e54211d9b298a379e18b6cc27da8e19895b748e005b07defec6aa59190a"
ROUTES={
    "stillwing_repair_kit":ToolRoute("Stillwing Repair Kit","origins_stillwing","paper",423212),
    "moraine_pick":ToolRoute("Moraine Pick","origins_frostpine","stone_pickaxe",423215),
    "cistern_buckler":ToolRoute("Cistern Buckler","origins_cistern","shield",423279),
}
PALETTE={
    "stillwing_repair_kit":{"o":"#29232a","d":"#523b36","w":"#856447","h":"#aa8058",
        "a":"#c4a07a","p":"#ead1a1","t":"#568178","g":"#91ae97"},
    "moraine_pick":{"o":"#232535","d":"#463d42","w":"#805c43","h":"#ae8257","s":"#475773",
        "i":"#6c8fa5","c":"#96c0cb","p":"#d4eee7","b":"#b79265"},
    "cistern_buckler":{"o":"#22242f","d":"#35394c","s":"#4e6674","n":"#768b93",
        "c":"#80513d","h":"#be7750","g":"#dda578","t":"#4f7a75","p":"#89a399"},
}


def artwork(key,size):
    colors=PALETTE[key]
    im=Image.new("RGBA",(16,16));d=ImageDraw.Draw(im)
    def p(c,pts): d.polygon(pts,fill=colors[c])
    def l(c,pts): d.line(pts,fill=colors[c],width=1)
    def dot(c,x,y):d.point((x,y),fill=colors[c])
    if key=="stillwing_repair_kit":
        p("o",[(2,7),(4,4),(9,4),(11,3),(13,4),(14,7),(14,11),(12,13),(3,13),(1,11)])
        p("w",[(2,8),(4,6),(8,6),(11,4),(13,5),(13,10),(12,12),(4,12),(2,11)])
        p("h",[(2,7),(4,5),(6,5),(8,6),(11,4),(13,5),(12,7),(9,8),(4,8),(3,10)])
        p("a",[(3,7),(5,5),(7,6),(8,7),(5,8),(4,8)])
        p("p",[(10,5),(11,4),(13,5),(12,6),(10,7),(9,7)])
        p("d",[(6,6),(7,5),(8,6),(9,9),(9,11),(8,12),(7,11),(7,8)])
        p("t",[(7,8),(9,8),(10,9),(10,10),(8,10),(7,10)])
        l("g",[(8,8),(9,8),(9,9)])
        l("d",[(3,11),(5,12),(7,12)])
        dot("h",12,9)
    elif key=="moraine_pick":
        p("o",[(3,12),(7,7),(6,6),(4,6),(1,9),(1,6),(3,3),(6,2),(10,2),(12,3),
               (14,5),(14,7),(12,7),(10,6),(9,8),(5,13),(4,14),(2,14)])
        p("w",[(3,12),(8,7),(9,7),(8,9),(4,13),(3,13)])
        l("h",[(3,12),(5,10),(7,8)])
        p("s",[(2,7),(3,4),(6,3),(10,3),(12,4),(13,5),(13,6),(11,5),(8,5),(6,5),(4,6)])
        p("i",[(2,7),(3,5),(6,3),(8,3),(8,4),(6,4),(4,5),(3,7)])
        p("c",[(2,7),(3,6),(4,5),(6,4),(7,4),(5,5),(4,6),(3,8)])
        l("p",[(3,6),(5,4),(7,3)])
        l("c",[(10,3),(12,4),(13,5)])
        p("b",[(7,5),(9,5),(10,6),(9,7),(8,8),(7,7)])
        dot("p",8,6)
    else:
        p("o",[(4,2),(10,1),(13,3),(14,5),(14,8),(12,12),(9,14),(6,14),(3,12),(1,8),(1,5)])
        p("c",[(4,3),(10,2),(12,3),(13,5),(13,8),(12,10),(10,12),(8,13),(6,13),(4,12),(2,8),(2,5)])
        p("d",[(5,4),(9,3),(11,4),(12,6),(12,8),(10,11),(8,12),(6,12),(4,10),(3,7),(3,5)])
        p("s",[(5,4),(9,3),(11,4),(10,6),(8,7),(6,7),(4,8),(3,7),(3,6)])
        l("h",[(3,4),(5,3),(8,2),(10,2)])
        l("h",[(2,7),(3,9),(4,10)])
        l("t",[(7,12),(9,11),(10,10)])
        p("t",[(7,6),(9,6),(10,7),(9,9),(7,9),(6,8),(6,7)])
        l("p",[(7,7),(8,6),(9,7)])
        dot("g",4,3);dot("g",8,2);dot("g",11,11)
    if size==16:
        return im
    if size!=32:
        raise ValueError("Expected native inventory size 16 or 32")
    out=im.resize((32,32),Image.Resampling.NEAREST)
    features={
        "stillwing_repair_kit":((7,13,"p"),(10,15,"p"),(20,10,"p"),(17,18,"g"),(5,20,"h"),(24,22,"a")),
        "moraine_pick":((11,9,"p"),(12,8,"p"),(7,13,"c"),(18,6,"c"),(24,10,"p"),(15,13,"p"),(9,23,"h")),
        "cistern_buckler":((9,6,"g"),(14,7,"n"),(22,9,"n"),(17,13,"p"),(15,16,"p"),(7,19,"h"),(16,24,"t")),
    }
    for x,y,col in features[key]:
        if not out.getpixel((x,y))[3]:
            raise ValueError(f"Paired 32-pixel detail escaped native silhouette: {key}")
        rgb=colors[col][1:]
        out.putpixel((x,y),tuple(int(rgb[j:j+2],16) for j in (0,2,4))+(255,))
    return out


def shield_check(path):
    if sha256(path.read_bytes()).hexdigest()!=SHIELD_PACK:
        raise ValueError("Expected exact reviewed private 423279 shield art pack")
    with ZipFile(path) as old:
        model=json.loads(old.read('assets/minecraft/models/item/shield.json'))
        root=ROUTES["cistern_buckler"]
        result={r["model"] for r in model["overrides"]
                if r["predicate"].get("custom_model_data")==root.cmd}
        if result!={f"{root.namespace}:item/cistern_buckler",f"{root.namespace}:item/cistern_buckler_blocking"}:
            raise ValueError("Unknown Cistern carrier owner")


def export(dest,underlays,shield):
    verify_underlays(underlays,{k:r for k,r in ROUTES.items() if k!="cistern_buckler"})
    shield_check(shield)
    manifest={}
    with ZipFile(dest,"x") as out:
        for key,route in ROUTES.items():
            data={size:png(artwork(key,size)) for size in (16,32)}
            for size,raw in data.items():
                safe_add(out,f"Sprites{size}/{key}.png",raw)
            manifest[key]={"name":route.name,"carrier":f"minecraft:{route.carrier}",
                "cmd":route.cmd,"preserved_role_id":key,
                **{f"sha256_{size}":sha256(raw).hexdigest() for size,raw in data.items()}}
        safe_add(out,"ORIGINS-Workshop-Gear-Icon-Proof.json",json_bytes({"items":manifest,
            "no_mount_no_binding":True,"no_changes_to_gameplay":True,"client_graphics_verified":False}))


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    cli.add_argument("--underlay",type=Path,action="append",required=True)
    cli.add_argument("--shield",type=Path,required=True)
    a=cli.parse_args()
    export(a.output,a.underlay,a.shield)
