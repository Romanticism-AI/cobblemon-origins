"""Matched stock-textured standing eyes of the dry Cinderwake Scar."""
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
 '01-ash-head':((-640,2175,-551,2264),48,(-581,128,2227)),
 '02-cut-and-fins':((-575,2185,-460,2262),142,(-512,135,2228)),
 '03-cinderwake-split':((-537,2181,-423,2256),188,(-492,137,2231)),
}
PARENT='a22a5e31abd3ba66beb77ebe8599490ccfb4de3c401cf4a65a57ecbb09891206'
SHA='37c9f154cfb1b89068d0d8f95743dbb23b6fecdbe5aa62457be13eb6c8d9c171'

def render(parent,review,client,out):
    h=sha256(parent.read_bytes()).hexdigest();assert h==PARENT and sha256(review.read_bytes()).hexdigest()==SHA
    out.mkdir();report={'nativeClient':False,'matchedEyes':True,'thinPlantsInPreview':'paired stock-cutout review cross planes, plain green reference tint','sourceSha256':h,
      'candidateSha256':sha256(review.read_bytes()).hexdigest(),'images':{}}
    with ZipFile(parent) as old,ZipFile(review) as new:
        row=json.loads(new.read('geometry-receipt.json'))['composition']['cinderwakeScar'];assert row['parent']==h
        stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt'}
        for label,(box,index,aim) in CAMERAS.items():
            x,fy,z=row['trailFeet'][index]
            before,after=part(old,box),part(new,box)
            assert before and after
            top=max(y for X,y,Z in before if (X,Z)==(x,z))
            assert fy==top+1 and (x,fy,z) not in after and (x,fy+1,z) not in after
            feet=(x,top+1,z);eyes=(x+.5,top+2.62,z+.5)
            mesh.BOX=box;mesh.CENTER=(x,top,z)
            for variant,blocks in (('before',before),('after',after)):
                bpy.ops.wm.read_factory_settings(use_empty=True)
                mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()})
                reference=stock.StockBlockReview(client)
                facets=mesh.create_mesh({p:v for p,v in blocks.items() if v not in {'fern','short_grass'}},reference)
                plant_textures=plant_mesh(blocks,client)
                scene=bpy.context.scene
                scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=False
                scene.render.threads_mode='FIXED';scene.render.threads=4
                scene.render.resolution_x=780;scene.render.resolution_y=480;scene.render.resolution_percentage=100
                scene.world=bpy.data.worlds.new('Cold hill overcast');scene.world.use_nodes=True
                bg=scene.world.node_tree.nodes.get('Background')
                bg.inputs[0].default_value=(.52,.66,.83,1);bg.inputs[1].default_value=.78
                sun=bpy.data.lights.new('Ridge side light','SUN');sun.energy=2.;sun.angle=radians(11)
                light=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(light)
                light.location=mesh.xyz((x-10,top+70,z+35));mesh.aim(light,mesh.xyz((x,top,z)))
                cam=bpy.data.cameras.new('Official standing eye offset');cam.lens=25;cam.clip_end=350
                c=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(c);scene.camera=c
                c.location=mesh.xyz(eyes);mesh.aim(c,mesh.xyz(aim))
                name=label+'-'+variant+'.png';p=out/name;scene.render.filepath=str(p.resolve())
                bpy.ops.render.render(write_still=True)
                report['images'][name]={'sha256':sha256(p.read_bytes()).hexdigest(),'feet':feet,'eyes':eyes,
                    'lookAt':aim,'crop':box,'nativeFaces':sum(facets.values()),'stockTextures':reference.texture_hashes|plant_textures}
    (out/'Cinderwake-Scar-Eyes.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','review','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
