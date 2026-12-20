"""Offline stock-textured standing-eye review, not a native client test."""
from hashlib import sha256
import json,sys
from pathlib import Path
from zipfile import ZipFile
from math import radians
import bpy
root=Path(__file__).resolve().parents[1]
if not bpy.app.background:raise SystemExit('Use standalone Blender in background')
base,candidate,client,out=map(Path,sys.argv[sys.argv.index('--')+1:])
out.mkdir(parents=True,exist_ok=False)
sys.path[:0]=[str(root/'art'),str(root),str(root/'continental'),str(root/'platform'),str(root/'qa')]
import render_driftglass as mesh
import stock_block_review as stock
from lower_articuno_saddle import flat,REGION,BASE,REGION_SHA,digest
mesh.BOX=(-960,-513,-520,-340);mesh.CENTER=(-750,96,-430)
stock.DIRECT|={'snow','packed_ice','calcite','clay'}
stock.TOP['snow_block']=('snow','snow','snow')
mesh.PALETTE.update({n:(.5,.5,.5) for n in stock.DIRECT|stock.TOP.keys()})
if digest(base.read_bytes())!=BASE:raise ValueError('wrong baseline for matched review')
with ZipFile(base) as z:
 raw=z.read(REGION)
 if digest(raw)!=REGION_SHA:raise ValueError('wrong old region')
 _,before=flat(raw)
with ZipFile(candidate) as z:
 proof=json.loads(z.read('proof.json'));raw=z.read(REGION)
 if digest(raw)!=proof['candidateRegion'] or proof['source']!=BASE:raise ValueError('wrong candidate')
 _,after=flat(raw)
if not all(after.get(k)==v for k,v in before.items()):raise ValueError('old terrain changed')
views={'road':((-688,101,-432),(-768,101,-425)),'east':((-784,94,-424),(-855,94,-461)),'interior':((-616,68,-496),(-690,68,-466))}
for label,blocks,eyes in (('before',before,['road','east']),('after',after,list(views))):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 review=stock.StockBlockReview(client);mesh.create_mesh(blocks,review)
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.cycles.use_denoising=False
 s.render.threads_mode='FIXED';s.render.threads=4;s.render.resolution_x=760;s.render.resolution_y=490;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.world=bpy.data.worlds.new('Alpine overcast');s.world.use_nodes=True
 bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.52,.63,.77,1);bg.inputs[1].default_value=.8
 sun=bpy.data.lights.new('Alpine light','SUN');sun.energy=2.;sun.angle=radians(12);ob=bpy.data.objects.new(sun.name,sun)
 ob.location=mesh.xyz((-650,182,-400));bpy.context.collection.objects.link(ob);mesh.aim(ob,mesh.xyz((-800,100,-460)))
 cam=bpy.data.cameras.new('Standing eyes');cam.lens=22;cam.clip_end=600;c=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(c);s.camera=c
 s.view_settings.view_transform='AgX';s.view_settings.exposure=.31
 for key in eyes:
  feet,aim=views[key];c.location=mesh.xyz((feet[0]+.5,feet[1]+1.62,feet[2]+.5));mesh.aim(c,mesh.xyz(aim))
  s.render.filepath=str(out/(key+'-'+label+'.png'));bpy.ops.render.render(write_still=True)
