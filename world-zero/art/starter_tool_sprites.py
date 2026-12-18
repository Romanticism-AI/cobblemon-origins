"""Three hand-pixeled starter-tool review icons; the held 3D models stay intact."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageDraw

from inventory_material_sprites import png, json_bytes, safe_add, verify_underlays

IDS={
    'stillwing_hand_axe':('Stillwing Hand Axe','origins_stillwing','wooden_axe',423210),
    'stormkeeper_shears':('Stormkeeper Shears','origins_regional','shears',423230),
    'ashford_pick':('Ashford Pick','origins_regional','wooden_pickaxe',423232),
}
PALETTES={
    'stillwing_hand_axe':{'o':'#202231','b':'#503d3d','w':'#84614a','h':'#ba8c56',
                          's':'#3f596a','g':'#587e8b','i':'#8db4bf','f':'#c8e0dc','v':'#4a766a'},
    'stormkeeper_shears':{'o':'#202934','d':'#314b4e','g':'#52786f','i':'#85a598',
                         'p':'#c3cfb0','b':'#5a4539','c':'#958059','y':'#cab98a'},
    'ashford_pick':{'o':'#241f2d','b':'#44343d','w':'#7d5141','h':'#ac7950','s':'#4d4a62',
                    'g':'#75758b','l':'#a9a5b0','c':'#b66544','f':'#eaa575'},
}


class ToolRoute:
    def __init__(self,name,namespace,carrier,cmd):
        self.name,self.namespace,self.carrier,self.cmd=name,namespace,carrier,cmd


def art16(key):
    colors=PALETTES[key]
    im=Image.new('RGBA',(16,16))
    d=ImageDraw.Draw(im)
    p=lambda col,pts:d.polygon(tuple(pts),fill=colors[col])
    l=lambda col,pts:d.line(tuple(pts),fill=colors[col],width=1)
    point=lambda col,x,y:d.point((x,y),fill=colors[col])
    if key=='stillwing_hand_axe':
        p('o',[(2,12),(7,7),(7,5),(9,4),(11,2),(13,1),(14,3),(14,9),(13,11),(11,11),(9,8),(4,14),(2,14)])
        p('w',[(3,12),(8,7),(9,8),(4,13),(3,13)])
        l('h',[(3,12),(6,9),(8,7)])
        l('b',[(3,13),(4,13),(5,12)])
        p('v',[(6,8),(8,6),(9,7),(7,9)])
        p('s',[(8,5),(10,4),(13,2),(13,9),(12,10),(10,9),(9,8),(9,7),(8,7)])
        p('g',[(9,5),(11,4),(13,2),(13,7),(12,8),(10,7),(9,6)])
        p('i',[(12,4),(13,3),(13,9),(12,10),(11,9),(12,8)])
        l('f',[(13,3),(13,6),(12,8),(12,9)])
        point('f',10,4)
        point('h',6,9)
    elif key=='stormkeeper_shears':
        p('o',[(2,10),(4,9),(6,10),(7,8),(6,6),(8,3),(11,1),(11,4),(9,7),(10,8),
               (13,7),(14,6),(14,9),(11,11),(10,11),(11,13),(10,14),(7,14),(6,12),
               (5,14),(2,14),(1,12)])
        p('g',[(2,11),(4,10),(5,11),(5,12),(4,13),(2,13)])
        p('g',[(7,11),(8,10),(9,11),(10,13),(7,13)])
        p('i',[(7,6),(8,4),(10,2),(10,4),(9,5),(8,7)])
        p('g',[(9,9),(12,8),(13,7),(13,9),(11,10),(9,10)])
        p('b',[(6,9),(7,7),(9,8),(10,9),(9,11),(7,11),(6,10)])
        point('c',8,9)
        point('y',8,8)
        l('p',[(8,4),(10,2)])
        l('i',[(10,9),(12,8)])
        for xy in [(3,12),(4,12),(8,12)]:
            d.point(xy,fill=(0,0,0,0))
    elif key=='ashford_pick':
        p('o',[(2,12),(7,6),(5,5),(2,7),(1,7),(2,5),(4,3),(8,2),(11,3),(13,4),(14,6),(14,8),
               (12,7),(10,6),(9,8),(4,14),(2,14)])
        p('w',[(3,12),(7,7),(9,7),(8,9),(4,13),(3,13)])
        l('h',[(3,12),(6,9),(8,7)])
        p('s',[(2,6),(4,4),(8,3),(11,4),(13,5),(13,7),(12,6),(10,5),(7,5),(4,5)])
        l('g',[(3,5),(5,4),(8,3),(11,4),(13,5)])
        l('l',[(6,4),(8,3),(10,3)])
        p('c',[(7,5),(9,5),(10,6),(9,8),(8,7),(7,7)])
        l('f',[(8,5),(9,6)])
        point('b',3,13)
    else:
        raise KeyError(key)
    return im


def art32(key):
    im=art16(key).resize((32,32),Image.Resampling.NEAREST)
    clusters={
        'stillwing_hand_axe':[(19,10,'i'),(21,9,'f'),(24,9,'f'),(24,13,'i'),(10,22,'h'),(8,25,'h')],
        'stormkeeper_shears':[(17,9,'p'),(19,7,'p'),(18,17,'y'),(25,17,'i'),(7,21,'i'),(19,26,'i')],
        'ashford_pick':[(9,9,'g'),(17,7,'l'),(22,8,'g'),(26,10,'l'),(16,11,'f'),(9,24,'h')],
    }
    for x,y,col in clusters[key]:
        if not im.getpixel((x,y))[3]:
            raise ValueError(f"Fine pixels outside reviewed opaque silhouette: {key} {x,y}")
        im.putpixel((x,y),rgb_swatch(col,key))
    return im


def rgb_swatch(col,key):
    hexcode=PALETTES[key][col][1:]
    return tuple(int(hexcode[x:x+2],16) for x in (0,2,4))+(255,)


def export_review(dest,underlays):
    routes={key:ToolRoute(*v) for key,v in IDS.items()}
    verify_underlays(underlays,routes)
    manifest={}
    with ZipFile(dest,'x') as z:
        for key,item in routes.items():
            small=png(art16(key)); main=png(art32(key))
            safe_add(z,f'Sprites32/{key}.png',main)
            safe_add(z,f'Silhouettes16/{key}.png',small)
            manifest[key]={'name':item.name,'carrier':f'minecraft:{item.carrier}','cmd':item.cmd,
                'original_texture_alias':f'{item.namespace}:item/{key}',
                'native_16_sha256':sha256(small).hexdigest(),'redrawn_32_sha256':sha256(main).hexdigest()}
        safe_add(z,'ORIGINS-Tool-Sprite-Proof.json',json_bytes({"items":manifest,
            "contains_no_pack_or_models":True,"held_assets_changed":False,
            "current_flat_dispatch_verified":False,"native_client_graphics_verified":False}))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--underlay',type=Path,action='append',required=True)
    a=p.parse_args()
    export_review(a.output,a.underlay)
