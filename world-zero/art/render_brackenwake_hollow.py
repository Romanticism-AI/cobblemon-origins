"""Matched stock-textured standing eyes of the Cindervein Scree native mineral fan."""
from argparse import ArgumentParser
from hashlib import sha256
from math import radians
import json
from pathlib import Path
import sys
from zipfile import ZipFile
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_windfold_grove_eyes import part,plant_mesh,mesh,stock

CAMERAS={
 '01-trade-rise':((2284,728,2392,855),(2296,98,804),(2329.5,103.5,800.5)),
 '02-old-rim':((2284,728,2392,855),(2305,99,792),(2331.5,102.5,800.5)),
 '03-bed-watch':((2284,728,2392,855),(2328,96,804),(2334.5,95.78,811.5)),
 '04-upper-shoulder':((2284,728,2392,855),(2323,105,819),(2338,98,817)),
}
PARENT='d91bfa61150d6d390eda8f228207c7bc9e2f52163c6bc4ae28cb57081019e8af'
SHA='f49abd8264f41a5d0f6e20348f17cb49e0b44d90d709b2a270da0278f517d91c'

def render(parent,review,client,out,only=None,variant_only=None):
    h=sha256(parent.read_bytes()).hexdigest();assert h==PARENT and sha256(review.read_bytes()).hexdigest()==SHA
    out.mkdir();report={'nativeClient':False,'matchedOldRidgeEyes':True,'thinPlantsInPreview':'paired stock-cutout review cross planes, plain green reference tint','sourceSha256':h,
      'candidateSha256':sha256(review.read_bytes()).hexdigest(),'images':{}}
    with ZipFile(parent) as old,ZipFile(review) as new:
        row=json.loads(new.read('geometry-receipt.json'))['composition']['brackenwakeHollow'];assert row['parent']==h
        stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt','packed_ice','blue_ice','snow','granite','yellow_terracotta','moss_block','clay'}
        stock.TOP['snow_block']=('snow','snow','snow')
        for label,(box,(x,fy,z),aim) in CAMERAS.items():
            if only and only!=label:continue
            small=(x-1,z-1,x+2,z+2)
            before=part(old,small);after=part(new,small)
            assert after
            top=fy-1
            assert (x,top,z) in after and (x,fy,z) not in after and (x,fy+1,z) not in after
            original_stand=(x,top,z) in before and (x,fy,z) not in before and (x,fy+1,z) not in before
            feet=(x,top+1,z);eyes=(x+.5,top+2.62,z+.5)
            mesh.BOX=box;mesh.CENTER=(x,top,z)
            for variant,archive in (('before',old),('after',new)):
                if variant_only and variant!=variant_only:continue
                if label not in ('01-trade-rise','02-old-rim') and variant=='before':continue
                blocks=part(archive,box);assert blocks
                bpy.ops.wm.read_factory_settings(use_empty=True)
                mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()})
                reference=stock.StockBlockReview(client)
                facets=mesh.create_mesh({p:v for p,v in blocks.items() if v not in {'fern','short_grass'}},reference)
                plant_textures=plant_mesh(blocks,client)
                scene=bpy.context.scene
                scene.render.engine='CYCLES';scene.cycles.samples=10;scene.cycles.use_denoising=False
                scene.render.threads_mode='FIXED';scene.render.threads=2
                scene.render.resolution_x=880;scene.render.resolution_y=530;scene.render.resolution_percentage=100
                scene.world=bpy.data.worlds.new('Zapdos overcast');scene.world.use_nodes=True
                bg=scene.world.node_tree.nodes.get('Background')
                bg.inputs[0].default_value=(.59,.68,.74,1);bg.inputs[1].default_value=.78
                sun=bpy.data.lights.new('Ridge side light','SUN');sun.energy=2.;sun.angle=radians(11)
                light=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(light)
                light.location=mesh.xyz((x+55,top+60,z+16));mesh.aim(light,mesh.xyz((x,top,z)))
                cam=bpy.data.cameras.new('Official standing eye offset');cam.lens=21;cam.clip_end=350
                c=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(c);scene.camera=c
                c.location=mesh.xyz(eyes);mesh.aim(c,mesh.xyz(aim))
                name=label+'-'+variant+'.png';p=out/name;scene.render.filepath=str(p.resolve())
                bpy.ops.render.render(write_still=True)
                del blocks
                report['images'][name]={'sha256':sha256(p.read_bytes()).hexdigest(),'feet':feet,'eyes':eyes,
                    'lookAt':aim,'crop':box,'nativeFaces':sum(facets.values()),'stockTextures':reference.texture_hashes|plant_textures,'beforeSameCameraWasNaturalStandingStance':original_stand}
    (out/'Brackenwake-Hollow-Eyes.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','review','client','out'):p.add_argument(k,type=Path)
    p.add_argument('--only',choices=sorted(CAMERAS))
    p.add_argument('--variant-only',choices=('before','after'))
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
