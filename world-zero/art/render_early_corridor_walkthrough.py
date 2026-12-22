"""Actual early candidate dry eye walkthrough (no predecessor footing there)."""
from argparse import ArgumentParser
from hashlib import sha256
from math import radians
from pathlib import Path
from zipfile import ZipFile
import json,sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_broad_corridor_eyes import read,mesh,stock,plant_mesh,CLIENT
from verify_early_corridor_landforms import FULL
EYES={'articuno':(-1525,83,-638),'zapdos':(1186,67,533),'moltres':(-1736,73,1067)}
TARGETS={'articuno':(-1490,97,-685),'zapdos':(1240,66,560),'moltres':(-1710,89,1090)}
def h(v):return sha256(v).hexdigest()
def render(candidate,client,out):
    assert(h(candidate.read_bytes()),h(client.read_bytes()))==(FULL,CLIENT);out.mkdir();report={'candidate':FULL,'clientTextureArchive':CLIENT,'nativeClient':False,'visualApproval':False,'images':{}}
    stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt','packed_ice','blue_ice','snow','granite','dark_oak_planks','yellow_terracotta','cyan_terracotta','tuff_bricks','polished_diorite','polished_tuff','blackstone','coarse_dirt','mud','clay','tuff','andesite','orange_terracotta','brown_terracotta','light_gray_terracotta','stone_bricks','diorite'}
    stock.TOP['snow_block']=('snow','snow','snow');stock.TOP['deepslate']=('deepslate','deepslate_top','deepslate_top')
    with ZipFile(candidate) as arc:
        for r,(x,fy,z) in EYES.items():
            box=(x-105,z-105,x+105,z+105);aim=TARGETS[r];top=fy-1;eye=x+.5,fy+1.62,z+.5;mesh.BOX=box;mesh.CENTER=(x,top,z);blocks=read(arc,box)
            assert(x,top,z) in blocks and (x,fy,z) not in blocks and (x,fy+1,z) not in blocks
            bpy.ops.wm.read_factory_settings(use_empty=True);mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()});reference=stock.StockBlockReview(client)
            facets=mesh.create_mesh({p:v for p,v in blocks.items() if v not in {'fern','short_grass','water'}},reference);flora=plant_mesh(blocks,client);scene=bpy.context.scene
            scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=3;scene.render.resolution_x=750;scene.render.resolution_y=460;scene.render.resolution_percentage=100
            scene.world=bpy.data.worlds.new('Neutral daylight');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.56,.68,.79,1);bg.inputs[1].default_value=.78
            sun=bpy.data.lights.new('side daylight','SUN');sun.energy=2.;sun.angle=radians(11);light=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(light);light.location=mesh.xyz((x+35,top+70,z+14));mesh.aim(light,mesh.xyz((x,top,z)))
            cam=bpy.data.cameras.new('Standing actual new dry eye');cam.lens=18;cam.clip_end=350;obj=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(obj);scene.camera=obj;obj.location=mesh.xyz(eye);mesh.aim(obj,mesh.xyz(aim));scene.view_settings.exposure=.55
            p=out/(r+'-walkthrough.png');scene.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True);report['images'][p.name]={'sha256':h(p.read_bytes()),'feet':(x,fy,z),'eye':eye,'lookAt':aim,'nativeFaces':sum(facets.values()),'stockTextures':reference.texture_hashes|flora}
    (out/'Early-Corridor-Walkthrough.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('candidate','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
