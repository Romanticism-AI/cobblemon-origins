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
PARENT='ac0923d79a4c1f5af1019da5c9eaa17c25b360495bae960803ae9f9122048787'
SHA='6b8338a06a30753c0ad74610ad7afe3e2839d79b03b6d24e013ec9bc77c69b44'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
CAMERAS={
'articuno-old-tie':('articuno',(-1708,-1575,-1630,-1474),(-1671,98,-1561),(-1671.5,100.,-1520.5),False),
'articuno-abra-observer':('articuno',(-1708,-1575,-1630,-1474),(-1684,99,-1549),(-1684.5,99.5,-1541.5),True),
'articuno-snom-cross-rimewood':('articuno',(-1708,-1575,-1630,-1474),(-1683,102,-1509),(-1655.5,101.5,-1525.5),True),
'zapdos-old-tie':('zapdos',(1922,914,1998,1015),(1959,92,927),(1959.5,94.,966.5),False),
'zapdos-budew-observer':('zapdos',(1922,914,1998,1015),(1947,92,939),(1947.5,92.5,947.5),True),
'zapdos-mareep-cross-commons':('zapdos',(1922,914,1998,1015),(1947,96,978),(1974.5,92.,985.5),True),
'moltres-old-tie':('moltres',(-2047,1612,-1945,1686),(-2031,75,1648),(-1988.5,78.,1648.5),False),
'moltres-ekans-observer':('moltres',(-2047,1612,-1945,1686),(-2015,75,1662),(-2006.5,75.5,1662.5),True),
'moltres-nacli-cross-cinderwood':('moltres',(-2047,1612,-1945,1686),(-1979,81,1660),(-1973.5,75.5,1633.5),True),
}
def render(parent,review,client,out,only):
    assert sha256(parent.read_bytes()).hexdigest()==PARENT and sha256(review.read_bytes()).hexdigest()==SHA and sha256(client.read_bytes()).hexdigest()==CLIENT
    out.mkdir();report={'nativeClient':False,'sourceSha256':PARENT,'candidateSha256':SHA,'images':{}}
    with ZipFile(parent) as old,ZipFile(review) as new:
        receipt=json.loads(new.read('geometry-receipt.json'))['composition']['threeRealmMidHuntLandforms']['realms']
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
    (out/'Mid-Hunt-Landforms-Eyes.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('parent','review','client','out'):p.add_argument(k,type=Path)
 p.add_argument('--only',choices=sorted(CAMERAS))
 render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
