"""Higher-sample OFF visual review; exact geometry, illustrative lamp spread."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,sys,bpy
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from render_frostpine_wayfarer_portico_eyes import *
def render_hero(archive,client,out):
    assert(h(archive),h(client))==(NEW,CLIENT);out.mkdir()
    from hashlib import sha256
    with ZipFile(client)as a:
        for n,s in MODEL_PINS.items():assert sha256(a.read('assets/minecraft/'+n+'.json')).hexdigest()==s
    stock.DIRECT|={'spruce_planks','dark_oak_planks','stone_bricks','sea_lantern'}
    original=mesh.create_mesh;raw=states(archive,True)
    # The original renderer controls sample settings; this local review
    # only improves offline estimation noise, not native world state.
    def high_samples(scene,*_):
        scene.cycles.samples=64;scene.cycles.use_denoising=False
    def render_mesh(blocks,ref):
        # The source renderer resets factory settings before each mesh,
        # so register this per-view after that reset.
        bpy.app.handlers.render_pre.append(high_samples)
        counts=original(blocks,ref);c,half=shape_mesh(raw,blocks,ref);counts.update(c)
        assert len(raw)==113 and half==616
        for p in ((-1689,87,-660),(-1697,86,-660)):assert blocks[p]=='sea_lantern'
        for m in bpy.data.materials:
            if m.name.startswith('Stock block sea_lantern'):
                tex=next(v for v in m.node_tree.nodes if v.type=='TEX_IMAGE');shader=m.node_tree.nodes.get('Principled BSDF')
                m.node_tree.links.new(tex.outputs['Color'],shader.inputs['Emission Color']);shader.inputs['Emission Strength'].default_value=3.
        # Explicit approximate light spread from actual sea-lantern
        # room-facing surfaces. Not a claim of Minecraft light-levels.
        for label,worldface in [('Entry cold crystal',(-1689.05,87.5,-659.5)),('Rear cold crystal',(-1695.95,86.5,-659.5))]:
            lamp=bpy.data.lights.new(label,'POINT');lamp.energy=95;lamp.color=(.63,.88,1.);lamp.shadow_soft_size=.4
            obj=bpy.data.objects.new(label,lamp);bpy.context.collection.objects.link(obj);obj.location=mesh.xyz(worldface)
        return counts
    mesh.create_mesh=render_mesh
    try:
        r={'schema':'origins/frostpine-wayfarer-portico-detailed-visual-review/1','archive':NEW,'nativeClient':False,'visualApproval':False,'geometry':'Exact full and113 independent native partial block states; official stock textures.','sampling':'64 Cycles samples; OpenImageDenoise unavailable.','lighting':'Illustrative spread from two actual placed sea-lantern blocks using textured emission and two explicitly approximated room-facing point lights; not a Minecraft client or native lighting observation.','images':{}}
        for name,feet,aim,lens in [('Wayfarers Rest Trailward Detail',(-1680,85,-655),(-1693,88,-660),21),('Wayfarers Rest Hearth Detail',(-1691,84,-659),(-1697,86,-661),17)]:
            r['images'][name]=draw(archive,client,out,'after',name,feet,aim,42,lens,allow_sea_lantern_frame=True,plains_foliage_review=True)
        (out/'Stock-Eyes.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
    finally:
        mesh.create_mesh=original
        if high_samples in bpy.app.handlers.render_pre:bpy.app.handlers.render_pre.remove(high_samples)
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('archive','client','out'):p.add_argument(k,type=Path)
    render_hero(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
