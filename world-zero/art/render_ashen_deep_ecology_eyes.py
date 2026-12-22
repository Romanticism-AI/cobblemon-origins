"""Offline native Ashen deep cave stock eye inspection; no native flight."""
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
from verify_early_nursery_world_combined import nursery_opts
FULL='8fff88301c74eedfb6d8386ec92e5dd63e080c39b172af67d9fd5d861245d316'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
def h(raw):return sha256(raw).hexdigest()
def render(candidate,client,out):
 assert(h(candidate.read_bytes()),h(client.read_bytes()))==(FULL,CLIENT);out.mkdir();report={'archive':FULL,'stockClient':CLIENT,'nativeClient':False,'visualApproval':False,'images':{}}
 stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt','packed_ice','blue_ice','granite','blackstone','clay','tuff','andesite','polished_tuff','oak_leaves','acacia_leaves','stone_bricks','tuff_bricks','deepslate_bricks','cobbled_deepslate','polished_granite','polished_diorite','diorite','obsidian','copper_block','sea_lantern'}
 stock.TOP['snow_block']=('snow','snow','snow')
 for m in ('oak_log','acacia_log'):stock.TOP[m]=(m,m+'_top',m+'_top')
 with ZipFile(candidate) as z:
  r=json.loads(z.read('geometry-receipt.json'))['composition']['ashenCrownDeepEcology']['sites']
  for name,s in r.items():
   cx,cz=s['center'];BOX=(cx-25,cz-25,cx+25,cz+25);cells={}
   for x0 in range(BOX[0]//16,BOX[2]//16+1):
    for z0 in range(BOX[1]//16,BOX[3]//16+1):
     n=f'region/r.{x0//32}.{z0//32}.mca';p=records(z.read(n)).get(x0%32+32*(z0%32))
     if p is None:continue
     for (x,y,q),m in parse_chunk(payload(p),x0,z0,**dict(nursery_opts(x0,z0),macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True)).items():
      X,Z=x0*16+x,z0*16+q
      if BOX[0]<=X<=BOX[2] and BOX[1]<=Z<=BOX[3]:cells[X,y,Z]=m.removeprefix('minecraft:')
   for label,feet,aim,inspection in [('mouth',s['exitFeet'],s['observerFeet'],False),('inside',s['observerFeet'],s['bedFeet'],True)]:
    x,y,z0=feet;assert (x,y-1,z0) in cells and (x,y,z0) not in cells and (x,y+1,z0) not in cells
    target=(aim[0],aim[1]+1,aim[2]);eye=(x+.5,y+1.62,z0+.5);bpy.ops.wm.read_factory_settings(use_empty=True);mesh.BOX=BOX;mesh.CENTER=(x,y-1,z0);mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()});reference=stock.StockBlockReview(client);facets=mesh.create_mesh({p:v for p,v in cells.items() if v!='water'},reference)
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=3;scene.render.resolution_x=760;scene.render.resolution_y=460;scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new('Offline day');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.52,.63,.78,1);bg.inputs[1].default_value=.78
    sun=bpy.data.lights.new('Side sunlight','SUN');sun.energy=2.;sun.angle=radians(11);light=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(light);light.location=mesh.xyz((x+25,y+70,z0+15));mesh.aim(light,mesh.xyz((x,y,z0)))
    if inspection:
     lamp=bpy.data.lights.new('Offline inspection lamp, not native','POINT');lamp.energy=320;lamp.shadow_soft_size=.35;obj=bpy.data.objects.new(lamp.name,lamp);bpy.context.collection.objects.link(obj);obj.location=mesh.xyz((x+.4,y+1.35,z0+.6))
    cam=bpy.data.cameras.new('Actual foot camera');cam.lens=20;obj=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(obj);scene.camera=obj;obj.location=mesh.xyz(eye);mesh.aim(obj,mesh.xyz(target));scene.view_settings.exposure=.55
    p=out/(name.lower().replace(' ','-')+'-'+label+'.png');scene.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True);report['images'][p.name]={'sha256':h(p.read_bytes()),'actualFeet':feet,'actualNativeFaces':sum(facets.values()),'inspectionLampNotInWorld':inspection,'textures':reference.texture_hashes}
 (out/'Ashen-Deep-Ecology-Stock-Eyes.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('candidate','client','out'):p.add_argument(k,type=Path)
 render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
