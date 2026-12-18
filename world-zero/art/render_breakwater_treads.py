"""Render the exact Breakwater Treads Java model and UVs in isolated Blender."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import sys
import os

import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
if os.environ.get("ORIGINS_BLENDER_HELPERS"):sys.path.insert(0,os.environ["ORIGINS_BLENDER_HELPERS"])
from render_lullaby_microphone import geometry,aim,area


def run(package,out):
    if not bpy.app.background:
        raise RuntimeError('Render in isolated Blender --background, never in an open user scene')
    prefix='assets/origins_breakwater'
    with ZipFile(package) as z:
        identity=json.loads(z.read('Art-Proof.json'))
        assert identity['schema']=='origins/breakwater-treads-art/1' and identity['slot']=='Feet' and identity['binding'] is None
        model=z.read(prefix+'/models/item/breakwater_treads.json')
        texture=z.read(prefix+'/textures/item/breakwater_treads.png')
    out.mkdir()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with TemporaryDirectory() as p:
        p=Path(p)/'atlas.png';p.write_bytes(texture)
        m=bpy.data.materials.new('Waxed canvas · ochre tread · native pixel atlas')
        m.use_nodes=True
        tex=m.node_tree.nodes.new('ShaderNodeTexImage')
        tex.interpolation='Closest';tex.image=bpy.data.images.load(str(p))
        bsdf=m.node_tree.nodes.get('Principled BSDF')
        bsdf.inputs['Roughness'].default_value=.78
        m.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
        geometry(json.loads(model),m)
        bpy.context.collection.objects[-1].name='Breakwater Treads · exact item cubes'
        scene=bpy.context.scene
        scene.world=bpy.data.worlds.new('Quiet studio')
        scene.world.use_nodes=True
        scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.32
        scene.render.engine='CYCLES'
        scene.cycles.samples=24
        scene.cycles.use_denoising=False
        scene.cycles.device='CPU'
        scene.render.threads_mode='FIXED';scene.render.threads=2
        scene.render.resolution_x=480;scene.render.resolution_y=500
        scene.render.image_settings.file_format='PNG'
        scene.render.image_settings.color_mode='RGBA'
        scene.render.film_transparent=True
        cam=bpy.data.cameras.new('Shield walkthrough')
        cam.type='ORTHO';cam.ortho_scale=4.55
        ob=bpy.data.objects.new('Object comparison camera',cam)
        bpy.context.collection.objects.link(ob);scene.camera=ob
        area((-4,-8,7),860,(1.,.94,.84),5)
        area((5,7,4),880,(.82,.9,1.),5)
        area((3,-4,-6),570,(.85,.91,1.),4)
        for name,point in (('front',(-7,-12,9)),('heel',(7,11,8)),('sole',(5,-5,-13))):
            ob.location=point;aim(ob,(0,0,-.48))
            scene.render.filepath=str((out/(name+'.png')).resolve())
            bpy.ops.render.render(write_still=True)
    report=dict(schema='origins/breakwater-treads-blender/1',candidateSha256=sha256(package.read_bytes()).hexdigest(),
                modelSha256=sha256(model).hexdigest(),textureSha256=sha256(texture).hexdigest(),
                views={n:sha256((out/(n+'.png')).read_bytes()).hexdigest() for n in ('front','heel','sole')},
                minecraftScreenshot=False,nativeItemSwitchVerified=False)
    (out/'Review-Proof.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    run(*map(Path,sys.argv[sys.argv.index('--')+1:]))
