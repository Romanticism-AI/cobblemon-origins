"""Offline stock-textured native Redwash Flint Grotto entrance/interior inspection."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from hashlib import sha256
from math import radians
import json,sys,bpy
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'continental'),str(HERE.parent/'platform'),str(HERE.parent/'qa')]
from render_windfold_grove_eyes import mesh,stock
from galespine_lee_spall import payload,records
from offline_anvil import parse_chunk
FULL='ce79585055bbf9a38bdbc86e5892c24d544e080ae9f08ca893b88418e583b6f5'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
BOX=(-1422,530,-1378,568)
def h(raw):return sha256(raw).hexdigest()
def render(candidate,client,out):
    assert (h(candidate.read_bytes()),h(client.read_bytes()))==(FULL,CLIENT)
    stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt','packed_ice','blue_ice','granite','blackstone','clay','tuff','andesite','polished_tuff'};stock.TOP['snow_block']=('snow','snow','snow')
    out.mkdir();cells={}
    with ZipFile(candidate) as z:
        for cx in range(BOX[0]//16,BOX[2]//16+1):
            for cz in range(BOX[1]//16,BOX[3]//16+1):
                p=records(z.read(f'region/r.{cx//32}.{cz//32}.mca'))[cx%32+32*(cz%32)]
                for (x,y,q),m in parse_chunk(payload(p),cx,cz,extra_dry={'moss_block'}).items():
                    X,Z=cx*16+x,cz*16+q
                    if BOX[0]<=X<=BOX[2] and BOX[1]<=Z<=BOX[3]:cells[X,y,Z]=m.removeprefix('minecraft:')
    report={'archive':FULL,'stockClient':CLIENT,'nativeClient':False,'visualApproval':False,'images':{}}
    for label,feet,target,inspection in [('entrance',(-1391,123,548),(-1398,124,549),False),('interior',(-1398,123,549),(-1404,124,551),True),('retreat',(-1404,123,551),(-1391,124,548),True)]:
        x,y,z=feet;assert (x,y-1,z) in cells and (x,y,z) not in cells and (x,y+1,z) not in cells
        bpy.ops.wm.read_factory_settings(use_empty=True);mesh.BOX=BOX;mesh.CENTER=(x,y-1,z);mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()});reference=stock.StockBlockReview(client);facets=mesh.create_mesh(cells,reference);scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=3;scene.render.resolution_x=760;scene.render.resolution_y=460;scene.render.resolution_percentage=100
        scene.world=bpy.data.worlds.new('Offline daylight');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.55,.65,.78,1);bg.inputs[1].default_value=.7
        sun=bpy.data.lights.new('Side sunlight','SUN');sun.energy=2.;sun.angle=radians(12);light=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(light);light.location=mesh.xyz((x+25,y+70,z+15));mesh.aim(light,mesh.xyz((x,y,z)))
        eye=(x+.5,y+1.62,z+.5)
        if inspection:
            lamp=bpy.data.lights.new('Offline inspection lamp (not native)','POINT');lamp.energy=360;lamp.shadow_soft_size=.3;obj=bpy.data.objects.new(lamp.name,lamp);bpy.context.collection.objects.link(obj);obj.location=mesh.xyz((x+.4,y+1.40,z+.6))
        cam=bpy.data.cameras.new('Actual feet camera');cam.lens=20;obj=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(obj);scene.camera=obj;obj.location=mesh.xyz(eye);mesh.aim(obj,mesh.xyz(target));scene.view_settings.exposure=.55
        p=out/(label+'.png');scene.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True);report['images'][label]={'sha256':h(p.read_bytes()),'actualFeet':feet,'actualStockFaces':sum(facets.values()),'inspectionLampNotInWorld':inspection,'textures':reference.texture_hashes}
    (out/'Redwash-Flint-Grotto-Stock-Eyes.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('candidate','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
