"""Offline matched native road-level reviews; no client or visual approval."""
from argparse import ArgumentParser
from hashlib import sha256
from math import radians
from pathlib import Path
from zipfile import ZipFile
import json,sys,bpy
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/p) for p in ('','continental','platform','qa','zapdos','moltres')]+[str(HERE)]
from render_windfold_grove_eyes import plant_mesh,mesh,stock
from mid_corridor_landform_infill import BASE,SITES,opts,region
from galespine_lee_spall import payload,records
from offline_anvil import parse_chunk
from verify_broad_corridor_landforms import FULL
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
CAMERAS={'articuno':((-2080,-1430,-1915,-1280),(-1990,96,-1360)),
'zapdos':((2140,380,2310,525),(2200,94,448)),
'moltres':((-2210,1370,-2040,1520),(-2145,91,1444))}
def h(raw):return sha256(raw).hexdigest()
def read(z,box):
    x0,z0,x1,z1=box;b={};cache={}
    for cz in range((z0-1)//16,(z1+1)//16+1):
        for cx in range((x0-1)//16,(x1+1)//16+1):
            n=region(cx,cz)
            if n not in z.namelist():continue
            if n not in cache:cache[n]=records(z.read(n))
            packet=cache[n].get(cx%32+32*(cz%32))
            if packet is None:continue
            for (x,y,k),m in parse_chunk(payload(packet),cx,cz,**opts(cx,cz)).items():
                X,Z=cx*16+x,cz*16+k
                if x0-1<=X<=x1 and z0-1<=Z<=z1:b[X,y,Z]=m.removeprefix('minecraft:')
    return b
def render(parent,candidate,client,out,interior=False):
    assert(h(parent.read_bytes()),h(candidate.read_bytes()),h(client.read_bytes()))==(BASE,FULL,CLIENT)
    out.mkdir();report={'parent':BASE,'candidate':FULL,'clientTextureArchive':CLIENT,'nativeClient':False,'visualApproval':False,'images':{}}
    stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt','packed_ice','blue_ice','snow','granite','dark_oak_planks','yellow_terracotta','cyan_terracotta','tuff_bricks','polished_diorite','polished_tuff','blackstone','magma_block','coarse_dirt','mud','clay','tuff','ash','andesite','orange_terracotta','brown_terracotta','light_gray_terracotta'}-{'ash'}
    stock.TOP['snow_block']=('snow','snow','snow');stock.TOP['deepslate']=('deepslate','deepslate_top','deepslate_top')
    with ZipFile(parent) as old,ZipFile(candidate) as new:
        receipt=json.loads(new.read('geometry-receipt.json'))['composition']['midCorridorLandformInfill']['realms']
        for realm,(box,aim) in CAMERAS.items():
            feet=SITES[realm]['eye']
            variants=(('before',old),('after',new))
            if interior:
                destination={'articuno':'Glacial Runoff Meadow','zapdos':'Sedge Terrace','moltres':'Ash Scour Floor'}[realm]
                feet=tuple(receipt[realm]['broadDestinations'][destination]);X,Y,Z=feet
                aim={'articuno':(-1835,123,-1435),'zapdos':(2070,106,530),'moltres':(-2210,106,1535)}[realm]
                box=(X-120,Z-120,X+120,Z+120);variants=(('interior',new),)
            x,fy,z=feet;top=fy-1;mesh.BOX=box;mesh.CENTER=(x,top,z);eye=(x+.5,fy+1.62,z+.5)
            for name,archive in variants:
                blocks=read(archive,box);assert (x,top,z) in blocks and (x,fy,z) not in blocks and (x,fy+1,z) not in blocks
                bpy.ops.wm.read_factory_settings(use_empty=True);mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()})
                reference=stock.StockBlockReview(client);facets=mesh.create_mesh({p:v for p,v in blocks.items() if v not in {'fern','short_grass','water'}},reference)
                flora=plant_mesh(blocks,client);scene=bpy.context.scene
                scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=3
                scene.render.resolution_x=750;scene.render.resolution_y=460;scene.render.resolution_percentage=100
                scene.world=bpy.data.worlds.new('Neutral daylight');scene.world.use_nodes=True
                bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.56,.68,.79,1);bg.inputs[1].default_value=.78
                sun=bpy.data.lights.new('side daylight','SUN');sun.energy=2.;sun.angle=radians(11)
                light=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(light);light.location=mesh.xyz((x+35,top+70,z+14));mesh.aim(light,mesh.xyz((x,top,z)))
                cam=bpy.data.cameras.new('Standing native eye');cam.lens=18;cam.clip_end=350
                obj=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(obj);scene.camera=obj;obj.location=mesh.xyz(eye);mesh.aim(obj,mesh.xyz(aim))
                scene.view_settings.exposure=.55;n=realm+'-'+name+'.png';p=out/n;scene.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True)
                report['images'][n]={'sha256':h(p.read_bytes()),'feet':feet,'eye':eye,'lookAt':aim,'nativeFaces':sum(facets.values()),'stockTextures':reference.texture_hashes|flora}
    (out/'Broad-Corridor-Stock-Eyes.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','candidate','client','out'):p.add_argument(k,type=Path)
    p.add_argument('--interior',action='store_true')
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
