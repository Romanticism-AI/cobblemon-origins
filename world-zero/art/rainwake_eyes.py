"""Blender true Anvil exposed surfaces at two signed eye-level stances."""
import sys,json,math
from pathlib import Path
from zipfile import ZipFile
W,src,out=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4])
sys.path[:0]=list(map(str,(W,W/'art',W/'platform',W/'continental',Path(__file__).parent)))
import bpy
import render_driftglass as mesh
from rainwake_scarp import REGION,read,pinned
with ZipFile(src) as z:
    proof=json.loads(z.read('Rainwake-Scarp-Proof.json'))
    _,b=read(pinned(z.read(REGION),proof['candidateRegion']))
mesh.CENTER=(2380,125,-264)
mesh.BOX=(2319,-324,2455,-203)
mesh.PALETTE.update({'basalt':(.15,.102,.086),'blackstone':(.08,.063,.071),
   'terracotta':(.43,.196,.105),'obsidian':(.095,.068,.13),'smooth_basalt':(.16,.108,.09),
   'moss_block':(.16,.31,.075),'tuff':(.25,.205,.17),'polished_tuff':(.33,.275,.21),'copper_block':(.62,.284,.11)})
out.mkdir()
bpy.ops.wm.read_factory_settings(use_empty=True)
faces=mesh.create_mesh(b)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False
s.render.threads_mode='FIXED';s.render.threads=4
s.render.resolution_x=850;s.render.resolution_y=495;s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('Dry overcast sky');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.36,.40,.48,1);bg.inputs[1].default_value=.62
sun=bpy.data.lights.new('Slanting daylight','SUN');sun.energy=3.2;sun.angle=math.radians(7)
ob=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(ob)
ob.location=mesh.xyz((2290,180,-310));mesh.aim(ob,(0,0,0))
cam=bpy.data.cameras.new('Eye height / 67deg');cam.lens=25;cam.clip_end=260
ob=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(ob);s.camera=ob
views={name:{**v,'firstHit':v['firstVisibleBlock']} for name,v in proof['eyeWitnesses'].items()}
# Stand on the low route and look slightly up the gully: the viewer sees the
# same moss witness without aiming down so sharply that sky and slope vanish.
for key,info in views.items():
    eye=info['eye'];aim=tuple(v+.5 for v in info['target'])
    assert mesh.ray(b,eye,aim)==tuple(info['firstHit'])
    ob.location=mesh.xyz(eye);mesh.aim(ob,mesh.xyz(aim if key!='sheltered swale' else (2377.5,119.5,-267.5)))
    s.render.filepath=str((out/(key.replace(' ','-')+'.png')).resolve())
    bpy.ops.render.render(write_still=True)
(out/'Eye-Evidence.json').write_text(json.dumps({'region':proof['candidateRegion'],'nativeEyeStances':views,'lowCompositionAim':(2377.5,119.5,-267.5),
    'exposedOneBlockFaces':dict(faces),'graphics':'Blender native faces with custom colors, no Minecraft client'},indent=2)+'\n')
