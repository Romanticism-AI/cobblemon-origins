"""Unchanged Java model witness renders; no actual game equip or viewport."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json,sys
import bpy
world,archive,registry,out=map(Path,sys.argv[sys.argv.index('--')+1:])
sys.path[:0]=[str(Path(__file__).parent),str(world/'art')]
from signature_carry_sprites import ITEMS,baselines
from render_topknot_pendant import geometry,aim,area

if not bpy.app.background:raise SystemExit('Dedicated background only')
out.mkdir()
old=baselines(world,archive,registry)
note={'purpose':'Compare exact unchanged released art geometry with new inventory PNG forms; not Minecraft or equipped pose','items':{}}
with TemporaryDirectory(prefix='carry-exact-render-') as tmp:
    for _,_,_,name,_,mod,_,alias in ITEMS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        item=old[mod];model=item['referenceModel']
        if any('rotation' in el for el in model['elements']):
            raise ValueError('Per-part rotations require exact dedicated Blender mapping')
        f=Path(tmp)/(mod+'.png');f.write_bytes(item['referenceAtlas'])
        mat=bpy.data.materials.new('Unchanged per-face UV atlas')
        mat.use_nodes=True
        tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex.interpolation='Closest';tex.image=bpy.data.images.load(str(f))
        bsdf=mat.node_tree.nodes.get('Principled BSDF');bsdf.inputs['Roughness'].default_value=.9
        mat.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
        geometry(model,mat)
        s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=22;s.cycles.use_denoising=False
        s.render.threads_mode='FIXED';s.render.threads=3
        s.render.resolution_x=340;s.render.resolution_y=320;s.render.resolution_percentage=100
        s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True
        s.world=bpy.data.worlds.new('Neutral review');s.world.use_nodes=True
        s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.35
        area((-5,-7,8),1080,(1,.92,.82),5);area((5,6,5),950,(.76,.85,1),4)
        cam=bpy.data.cameras.new('Neutral model comparison');cam.type='ORTHO';cam.ortho_scale=7.1
        pos=bpy.data.objects.new('Model camera',cam);bpy.context.collection.objects.link(pos);s.camera=pos
        lower,upper=item['existingModelBounds']
        x,y,z=[(a+b)/2 for a,b in zip(lower,upper,strict=True)]
        center=((x-8)/4,(z-8)/4,(y-8.5)/4)
        pos.location=tuple(a+b for a,b in zip(center,(-4,-13,4),strict=True))
        aim(pos,center)
        dest=out/(mod+'.png')
        s.render.filepath=str(dest.resolve());bpy.ops.render.render(write_still=True)
        note['items'][mod]={'item':name,'model':alias,'model_sha256':item['existingModelSha256'],
              'displayContexts':item['existingDisplayContexts'],'image_sha256':sha256(dest.read_bytes()).hexdigest()}
(out/'Exact-Model-Witness.json').write_text(json.dumps(note,indent=2)+'\n')
