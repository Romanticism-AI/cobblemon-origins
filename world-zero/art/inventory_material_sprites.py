"""Hand-pixeled harvest sprites, with native-scale originals and controlled alias reuse."""
from argparse import ArgumentParser
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image, ImageColor


@dataclass(frozen=True)
class Sprite:
    name: str
    namespace: str
    carrier: str
    cmd: int
    palette: dict[str, str]
    grid: str
    fine: tuple[tuple[int, int, str], ...]


MATERIALS = {
    "frostpine_timber": Sprite(
        "Frostpine Timber", "origins_stillwing", "stick", 423211,
        {"o":"#211f29", "b":"#48404a", "w":"#805c49", "g":"#aa7954",
         "h":"#c69666", "p":"#e1b981", "i":"#e1eee3", "s":"#8bb3bb", "d":"#3e6371"},
        """
        ................
        ................
        ..........o.....
        ........ooiooo..
        .......osiiisgo.
        .....ogwshhhhgo.
        ...ogwwhddgggwo.
        ..ogwhhgggghwwo.
        .oppphggghhbbwo.
        .opggpghhwbwoo..
        .opggphwbbwo....
        .ohppphbwoo.....
        .oohphbwo.......
        ...oohoo........
        ....o...........
        ................
        """,
        ((5, 19, 'h'), (7, 19, 'p'), (11, 14, 'h'), (15, 13, 'p'), (17, 9, 'i'), (21, 9, 's'), (24, 11, 'p'), (24, 15, 'g'), (16, 20, 'g'))
    ),
    "stormfern_fiber": Sprite(
        "Stormfern Fiber", "origins_regional", "string", 423231,
        {"o":"#1a2931", "d":"#284342", "t":"#47756c", "g":"#6c9780", "l":"#a5bc95",
         "b":"#795637", "h":"#b78c52", "s":"#d7af67", "p":"#f1d793"},
        """
        ................
        ................
        ...ooooo......o.
        ..oollgo....ggo.
        .oggggggo..glto.
        ..ogooto..glgto.
        ..oggooo.glgto..
        ...oggt..ggto...
        ....tdtttgdoo...
        ......tthtto....
        ......pppss.....
        .....hhhhso.....
        ...ohbhosho.....
        ...ohoo.sbo.....
        ...ooo..oo......
        ................
        """,
        ((9, 7, 'l'), (13, 9, 'g'), (9, 13, 'l'), (13, 15, 'g'), (23, 9, 'l'), (25, 7, 'l'), (14, 20, 'p'), (17, 21, 's'), (18, 25, 'p'), (9, 25, 's'))
    ),
    "blackglass_copper": Sprite(
        "Blackglass Copper", "origins_regional", "raw_copper", 423233,
        {"o":"#241c2a","v":"#44364d","q":"#59516b","n":"#777891",
         "b":"#65404a","c":"#a55743","a":"#d78055","p":"#f7b176","t":"#80a696"},
        """
        ................
        ................
        ........o.......
        ......ooqo...o..
        ....ooonnqooov..
        ....oqnqqvvvnvo.
        ...oqnqqqvccvqo.
        ...oqqvvcpabqqo.
        ..oqqqvvpaatqqo.
        ..ovqbbpactqnoo.
        .ovcbppabbqnqo..
        .oocaacbbqqqo...
        ..ovvvvqqqoo....
        ..oooovoqoo.....
        .........o......
        ................
        """,
        ((13, 11, 'n'), (15, 10, 'n'), (17, 10, 'q'), (20, 13, 'p'), (19, 15, 'p'), (13, 19, 'p'), (24, 14, 'q'), (12, 23, 'b'), (15, 24, 'q'))
    ),
}


def rgba(s):
    return ImageColor.getrgb(s)+(255,)


def render_grid(entry: Sprite, size: int=32) -> Image.Image:
    key=entry.name
    rows=[row.strip() for row in entry.grid.strip().splitlines()]
    if len(rows)!=16 or any(len(row)!=16 for row in rows):
        raise ValueError(f"Each native pixel row must contain sixteen characters: {key}")
    flat=[(0,0,0,0) if k=="." else rgba(entry.palette[k]) for row in rows for k in row]
    original=Image.new("RGBA",(16,16))
    original.putdata(flat)
    if size==16:
        return original
    if size!=32:
        raise ValueError("Only inventory-native sizes 16 and 32 are supported")
    drawn=original.resize((32,32),Image.Resampling.NEAREST)
    for x,y,c in entry.fine:
        if drawn.getpixel((x,y))[3]!=255:
            raise ValueError(f"Fine details must not create stray edge pixels: {key} {x,y}")
        drawn.putpixel((x,y),rgba(entry.palette[c]))
    return drawn


def sprite(key: str, size: int=32) -> Image.Image:
    return render_grid(MATERIALS[key],size)

def png(im: Image.Image) -> bytes:
    f=BytesIO()
    im.save(f,format="PNG")
    return f.getvalue()


def json_bytes(obj) -> bytes:
    return json.dumps(obj,sort_keys=True,indent=2).encode()+b"\n"


def safe_add(z: ZipFile,name: str,raw: bytes) -> None:
    row=ZipInfo(name,date_time=(2026,1,1,0,0,0))
    row.compress_type=ZIP_DEFLATED
    z.writestr(row,raw)


def verify_underlays(paths: list[Path], entries=MATERIALS) -> None:
    if not paths:
        raise ValueError("Pass the exact current resource-pack stack, lowest priority first")
    roots={}
    wanted={f"assets/minecraft/models/item/{s.carrier}.json" for s in entries.values()}
    for key,s in entries.items():
        wanted.add(f"assets/{s.namespace}/models/item/{key}.json")
    for path in paths:
        with ZipFile(path) as z:
            members=z.namelist()
            if len(set(members))!=len(members):
                raise ValueError("Duplicate pack members")
            for key in wanted.intersection(members):
                info=z.getinfo(key)
                if info.file_size>100000:
                    raise ValueError("Unexpected model size")
                roots[key]=json.loads(z.read(info))
    for key,item in entries.items():
        path=f"assets/minecraft/models/item/{item.carrier}.json"
        alias=f"{item.namespace}:item/{key}"
        model=f"assets/{item.namespace}/models/item/{key}.json"
        root=roots.get(path)
        if not isinstance(root,dict) or not roots.get(model,{}).get("elements"):
            raise ValueError(f"Required actual model route missing: {key}")
        row=root.get("overrides",[])
        if not row or any(set(o["predicate"])!={"custom_model_data"} for o in row):
            raise ValueError(f"Unsupported predicates on reviewed carrier: {key}")
        numeric=[o["predicate"]["custom_model_data"] for o in row]
        if any(type(v) is not int for v in numeric) or numeric!=sorted(set(numeric)):
            raise ValueError(f"Unordered or colliding CMD thresholds: {key}")
        choose=lambda v: next((o["model"] for o in reversed(row)
            if v>=o["predicate"]["custom_model_data"]), None)
        if item.cmd not in numeric or choose(item.cmd)!=alias or any(
            choose(item.cmd+n)==alias for n in (-1,1)):
            raise ValueError(f"Underlay does not isolate known item: {key}")


def export(dest: Path, underlays: list[Path]) -> None:
    verify_underlays(underlays)
    contents={}
    evidence={}
    for key,entry in MATERIALS.items():
        old_ns=entry.namespace
        texture=f"assets/{old_ns}/textures/item/{key}.png"
        model=f"assets/{old_ns}/models/item/{key}.json"
        contents[texture]=png(sprite(key))
        contents[model]=json_bytes({"parent":"minecraft:item/generated",
            "textures":{"layer0":f"{old_ns}:item/{key}"},"gui_light":"front"})
        evidence[key]={"name":entry.name,"carrier":f"minecraft:{entry.carrier}",
            "cmd":entry.cmd,"model_alias":f"{old_ns}:item/{key}",
            "native_16_sha256":sha256(png(sprite(key,16))).hexdigest(),
            "texture_32_sha256":sha256(contents[texture]).hexdigest()}
    contents["pack.mcmeta"]=json_bytes({"pack":{"pack_format":34,
        "description":"ORIGINS Optional Harvest Sprites — above the exact resource art underlay"}})
    with ZipFile(dest,"x") as z:
        for n,p in sorted(contents.items()):
            safe_add(z,n,p)
        safe_add(z,"ORIGINS-Harvest-Sprite-Proof.json",json_bytes({"items":evidence,
            "only_same_namespaced_model_refs":True,"reviewed_underlay_routes":True,"overrides_vanilla":False,
            "alters_runtime":False,"native_client_graphics_verified":False}))


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    cli.add_argument("--underlay",type=Path,action="append",required=True)
    a=cli.parse_args()
    export(a.output,a.underlay)
