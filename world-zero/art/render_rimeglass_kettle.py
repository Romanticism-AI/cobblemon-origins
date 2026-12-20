"""Matched stock-textured standing eyes of the glacial Rimeglass Kettle."""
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
 '01-east-moraine-crest':((-1680,-2255,-1556,-2148),(-1587,92,-2199),(-1630,71,-2175)),
 '02-glazed-scour':((-1684,-2262,-1564,-2144),(-1640,80,-2208),(-1608,67,-2196)),
 '03-covered-tread':((-1684,-2268,-1570,-2170),(-1645,76,-2193),(-1640,75,-2237)),
 '04-solid-ice-bed':((-1658,-2245,-1564,-2135),(-1608,65,-2200),(-1607,65.7,-2177)),
}
PARENT='a22a5e31abd3ba66beb77ebe8599490ccfb4de3c401cf4a65a57ecbb09891206'
SHA='dcc2ad04d20a5469435ea4e692f0c4dabe266127066f635f37e4afdc867676c4'

def render(parent,review,client,out,ice_only=False):
    h=sha256(parent.read_bytes()).hexdigest();assert h==PARENT and sha256(review.read_bytes()).hexdigest()==SHA
    out.mkdir();report={'nativeClient':False,'matchedEyes':True,'thinPlantsInPreview':'paired stock-cutout review cross planes, plain green reference tint','sourceSha256':h,
      'candidateSha256':sha256(review.read_bytes()).hexdigest(),'images':{}}
    with ZipFile(parent) as old,ZipFile(review) as new:
        row=json.loads(new.read('geometry-receipt.json'))['composition']['rimeglassKettle'];assert row['parent']==h
        stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt','packed_ice','blue_ice','snow'}
        stock.TOP['snow_block']=('snow','snow','snow')
        for label,(box,(x,fy,z),aim) in CAMERAS.items():
            if ice_only and label!='04-solid-ice-bed':continue
            before,after=part(old,box),part(new,box)
            assert before and after
            top=fy-1
            assert (x,top,z) in after and (x,fy,z) not in after and (x,fy+1,z) not in after
            original_stand=(x,top,z) in before and (x,fy,z) not in before and (x,fy+1,z) not in before
            feet=(x,top+1,z);eyes=(x+.5,top+2.62,z+.5)
            mesh.BOX=box;mesh.CENTER=(x,top,z)
            for variant,blocks in (('before',before),('after',after)):
                if label=='04-solid-ice-bed' and variant=='before':continue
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
                    'lookAt':aim,'crop':box,'nativeFaces':sum(facets.values()),'stockTextures':reference.texture_hashes|plant_textures,'beforeSameCameraWasNaturalStandingStance':original_stand}
    (out/'Rimeglass-Kettle-Eyes.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','review','client','out'):p.add_argument(k,type=Path)
    p.add_argument('--ice-only',action='store_true')
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
