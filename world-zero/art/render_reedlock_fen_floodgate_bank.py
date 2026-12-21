"""Matched stock-textured standing eyes of the Reedlock Fen floodgate bank."""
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
 '01-north-signed-road':((1170,405,1300,500),(1205,68,425),(1243.5,72.5,450.5)),
 '02-south-signed-road':((1170,405,1300,500),(1187,67,460),(1243.5,72.5,450.5)),
 '03-original-bank-observer':((1170,405,1300,500),(1227,63,440),(1243.5,71.5,450.5)),
 '04-candidate-habitat-observer':((1170,405,1300,500),(1250,65,456),(1257.5,65.65,460.5)),
 '05-candidate-shelter-approach':((1170,405,1300,500),(1249,65,450),(1243.5,69.5,450.5)),
 '06-candidate-dry-underpass':((1170,405,1300,500),(1236,63,455),(1236.5,64.2,450.5)),
}

PARENT='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
SHA='9b580347b744c28c5c33d4201fe62603a29fb53141564143bec85c927e7947c8'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'

def render(parent,review,client,out,only=None,variant_only=None):
    h=sha256(parent.read_bytes()).hexdigest();assert h==PARENT and sha256(review.read_bytes()).hexdigest()==SHA and sha256(client.read_bytes()).hexdigest()==CLIENT
    out.mkdir();report={'nativeClient':False,'matchedStandingEyes':True,'thinPlantsInPreview':'paired stock-cutout review cross planes, plain green reference tint','sourceSha256':h,
      'candidateSha256':sha256(review.read_bytes()).hexdigest(),'images':{}}
    with ZipFile(parent) as old,ZipFile(review) as new:
        row=json.loads(new.read('geometry-receipt.json'))['composition']['reedlockFenFloodgateBank'];assert row['source']==h
        stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt','packed_ice','blue_ice','snow','granite','dark_oak_planks','yellow_terracotta','cyan_terracotta','tuff_bricks','polished_diorite','moss_block','clay','stone_bricks'}
        stock.TOP['snow_block']=('snow','snow','snow')
        stock.TOP['deepslate']=('deepslate','deepslate_top','deepslate_top')
        for label,(box,(x,fy,z),aim) in CAMERAS.items():
            if only and only!=label:continue
            small=(x-1,z-1,x+2,z+2)
            before=part(old,small);after=part(new,small)
            assert after and (before or label in ('04-candidate-habitat-observer','05-candidate-shelter-approach','06-candidate-dry-underpass') and variant_only=='after')
            top=fy-1
            assert (x,top,z) in after and (x,fy,z) not in after and (x,fy+1,z) not in after
            original_stand=(x,top,z) in before and (x,fy,z) not in before and (x,fy+1,z) not in before
            assert original_stand or label in ('04-candidate-habitat-observer','05-candidate-shelter-approach','06-candidate-dry-underpass') and variant_only=='after'
            feet=(x,top+1,z);eyes=(x+.5,top+2.62,z+.5)
            mesh.BOX=box;mesh.CENTER=(x,top,z)
            for variant,archive in (('before',old),('after',new)):
                if variant_only and variant!=variant_only:continue
                blocks=part(archive,box);assert blocks
                bpy.ops.wm.read_factory_settings(use_empty=True)
                mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()})
                reference=stock.StockBlockReview(client)
                facets=mesh.create_mesh({p:v for p,v in blocks.items() if v not in {'fern','short_grass'}},reference)
                plant_textures=plant_mesh(blocks,client)
                scene=bpy.context.scene
                scene.render.engine='CYCLES';scene.cycles.samples=14;scene.cycles.use_denoising=False
                scene.render.threads_mode='FIXED';scene.render.threads=3
                scene.render.resolution_x=900;scene.render.resolution_y=560;scene.render.resolution_percentage=100
                scene.world=bpy.data.worlds.new('Zapdos floodplain daylight');scene.world.use_nodes=True
                bg=scene.world.node_tree.nodes.get('Background')
                bg.inputs[0].default_value=(.62,.74,.78,1);bg.inputs[1].default_value=.78
                sun=bpy.data.lights.new('Court side light','SUN');sun.energy=2.;sun.angle=radians(11)
                light=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(light)
                light.location=mesh.xyz((x+35,top+70,z+14));mesh.aim(light,mesh.xyz((x,top,z)))
                cam=bpy.data.cameras.new('Official standing eye offset');cam.lens=18;cam.clip_end=350
                c=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(c);scene.camera=c
                c.location=mesh.xyz(eyes);mesh.aim(c,mesh.xyz(aim))
                scene.view_settings.exposure=.55
                name=label+'-'+variant+'.png';p=out/name;scene.render.filepath=str(p.resolve())
                bpy.ops.render.render(write_still=True)
                del blocks
                report['images'][name]={'sha256':sha256(p.read_bytes()).hexdigest(),'feet':feet,'eyes':eyes,
                    'lookAt':aim,'crop':box,'nativeFaces':sum(facets.values()),'stockTextures':reference.texture_hashes|plant_textures,'beforeSameCameraWasNaturalStandingStance':original_stand}
    (out/'Reedlock-Fen-Floodgate-Eyes.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','review','client','out'):p.add_argument(k,type=Path)
    p.add_argument('--only',choices=sorted(CAMERAS))
    p.add_argument('--variant-only',choices=('before','after'))
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
