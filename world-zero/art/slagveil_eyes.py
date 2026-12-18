"""Blender true Anvil exposed surfaces at two signed eye-level stances."""
import sys,json,math
from pathlib import Path
from zipfile import ZipFile
W,src,out=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4])
sys.path[:0]=list(map(str,(W,W/'art',W/'platform',W/'continental',Path(__file__).parent)))
import bpy
import render_driftglass as mesh
from slagveil_ravine import REGION,read,pinned
with ZipFile(src) as z:
    proof=json.loads(z.read('Slagveil-Ravine-Proof.json'))
    _,b=read(pinned(z.read(REGION),proof['candidateRegion']))
mesh.CENTER=(-688,140,2220)
mesh.BOX=(-762,2153,-600,2281)
mesh.PALETTE.update({'basalt':(.15,.102,.086),'blackstone':(.08,.063,.071),
   'terracotta':(.43,.196,.105),'obsidian':(.095,.068,.13),'smooth_basalt':(.16,.108,.09),
   'tuff':(.25,.205,.17),'polished_tuff':(.33,.275,.21),'copper_block':(.62,.284,.11)})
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
ob.location=mesh.xyz((-785,210,2250));mesh.aim(ob,(0,0,0))
cam=bpy.data.cameras.new('Eye height / 67deg');cam.lens=27;cam.clip_end=260
ob=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(ob);s.camera=ob
views=dict(proof['sightlines'])
comparison='--bench-comparison' in sys.argv
for key,feet,t,leg in (
 ('prospect approach',(-699,132,2229),(-689,133,2219) if comparison else (-686,133,2218),2),
 ('rim over ash bed',(-716,158,2175),(-697,132,2202),3)):
    assert list(feet) in proof['trails'][leg]
    eye=tuple(q+o for q,o in zip(feet,(.5,1.62,.5)))
    first=mesh.ray(b,eye,tuple(q+.5 for q in t))
    expected=(-691,133,2221) if comparison and key=='prospect approach' and 'variantOf' not in proof else t
    assert first==expected,(key,first,expected)
    views[key]={'feet':feet,'eye':eye,'target':t,'material':b[first],'firstHit':first}
for key,info in views.items():
    if key in ('low prospect','upper ridge'): continue
    eye=info['eye'];aim=tuple(v+.5 for v in info['target'])
    assert mesh.ray(b,eye,aim)==tuple(info['firstHit'])
    ob.location=mesh.xyz(eye);mesh.aim(ob,mesh.xyz(aim))
    s.render.filepath=str((out/(key.replace(' ','-')+'.png')).resolve())
    bpy.ops.render.render(write_still=True)
(out/'Eye-Evidence.json').write_text(json.dumps({'region':proof['candidateRegion'],'nativeEyeStances':views,
    'exposedOneBlockFaces':dict(faces),'graphics':'Blender native faces with custom colors, no Minecraft client'},indent=2)+'\n')
