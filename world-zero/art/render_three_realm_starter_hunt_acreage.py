"""Stock-textured matched old ties and candidate-only real dry hunt observers."""
from argparse import ArgumentParser
from hashlib import sha256
from math import radians
from pathlib import Path
from zipfile import ZipFile
import json,sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_windfold_grove_eyes import part,plant_mesh,mesh,stock
PARENT='4f14249ad37f16290b6871271f674c1b8540bbedb966e59f3a50ce34d43c18b8'
SHA='056d809995c00fcaee8ac32b305ee009255639e3af69a48b84d49e502faa57af'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
CAMERAS={
'articuno-old-tie':('articuno',(-1230,-512,-1125,-402),(-1213,109,-434),(-1180.5,110.,-432.5),False),
'articuno-geodude-observer':('articuno',(-1230,-512,-1125,-402),(-1202,110,-443),(-1195.5,110.5,-443.5),True),
'articuno-pidgey-cross-meadow':('articuno',(-1230,-512,-1125,-402),(-1170,110,-444),(-1188.5,110.5,-424.5),True),
'zapdos-old-tie':('zapdos',(772,384,852,440),(783,74,405),(815.5,75.,408.5),False),
'zapdos-geodude-observer':('zapdos',(772,384,852,440),(794,74,397),(801.5,74.5,397.5),True),
'zapdos-pidgey-cross-meadow':('zapdos',(772,384,852,440),(825,75,404),(809.5,74.5,420.5),True),
'moltres-old-tie':('moltres',(-841,655,-758,716),(-829,90,685),(-795.5,91.,685.5),False),
'moltres-geodude-observer':('moltres',(-841,655,-758,716),(-820,91,676),(-813.5,91.5,676.5),True),
'moltres-pidgey-cross-wash':('moltres',(-841,655,-758,716),(-787,92,678),(-805.5,91.,698.5),True),
}
def render(parent,review,client,out,only):
    assert sha256(parent.read_bytes()).hexdigest()==PARENT and sha256(review.read_bytes()).hexdigest()==SHA and sha256(client.read_bytes()).hexdigest()==CLIENT
    out.mkdir();report={'nativeClient':False,'sourceSha256':PARENT,'candidateSha256':SHA,'images':{}}
    with ZipFile(parent) as old,ZipFile(review) as new:
        receipt=json.loads(new.read('geometry-receipt.json'))['composition']['threeRealmStarterHuntAcreage']
        stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt','packed_ice','blue_ice','snow','granite','dark_oak_planks','yellow_terracotta','cyan_terracotta','tuff_bricks','polished_diorite','polished_tuff'}
        stock.TOP['snow_block']=('snow','snow','snow')
        stock.TOP['deepslate']=('deepslate','deepslate_top','deepslate_top')
        for label,(realm,box,feet,aim,candidateOnly) in CAMERAS.items():
            if only and label!=only:continue
            x,fy,z=feet;top=fy-1;small=(x-1,z-1,x+2,z+2)
            b,a=part(old,small),part(new,small)
            assert (x,top,z) in a and (x,fy,z) not in a and (x,fy+1,z) not in a
            oldStand=(x,top,z) in b and (x,fy,z) not in b and (x,fy+1,z) not in b
            assert oldStand!=candidateOnly
            if candidateOnly:assert any(tuple(r['observer'])==feet for r in receipt[realm]['beds'])
            else:assert tuple(receipt[realm]['oldTie'])==feet
            mesh.BOX=box;mesh.CENTER=(x,top,z);eyes=(x+.5,top+2.62,z+.5)
            for variant,archive in (('before',old),('after',new)):
                if candidateOnly and variant=='before':continue
                blocks=part(archive,box);assert blocks
                bpy.ops.wm.read_factory_settings(use_empty=True)
                mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()})
                reference=stock.StockBlockReview(client);facets=mesh.create_mesh({p:v for p,v in blocks.items() if v not in {'fern','short_grass'}},reference)
                plants=plant_mesh(blocks,client);scene=bpy.context.scene
                scene.render.engine='CYCLES';scene.cycles.samples=14;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=3
                scene.render.resolution_x=900;scene.render.resolution_y=560;scene.render.resolution_percentage=100
                scene.world=bpy.data.worlds.new(realm+' daylight');scene.world.use_nodes=True
                c={'articuno':(.56,.68,.79,1),'zapdos':(.53,.64,.76,1),'moltres':(.62,.63,.70,1)}[realm]
                bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=c;bg.inputs[1].default_value=.78
                sun=bpy.data.lights.new('side daylight','SUN');sun.energy=2.;sun.angle=radians(11)
                light=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(light)
                light.location=mesh.xyz((x+35,top+70,z+14));mesh.aim(light,mesh.xyz((x,top,z)))
                cam=bpy.data.cameras.new('Official standing eye offset');cam.lens=18;cam.clip_end=350
                obj=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(obj);scene.camera=obj
                obj.location=mesh.xyz(eyes);mesh.aim(obj,mesh.xyz(aim));scene.view_settings.exposure=.55
                n=label+'-'+variant+'.png';p=out/n;scene.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True)
                del blocks
                report['images'][n]={'sha256':sha256(p.read_bytes()).hexdigest(),'realm':realm,'feet':feet,'eyes':eyes,'lookAt':aim,'crop':box,'nativeFaces':sum(facets.values()),'stockTextures':reference.texture_hashes|plants,'beforeSameCameraWasNaturalStandingStance':oldStand}
    (out/'Starter-Hunt-Acreage-Eyes.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('parent','review','client','out'):p.add_argument(k,type=Path)
 p.add_argument('--only',choices=sorted(CAMERAS))
 render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
