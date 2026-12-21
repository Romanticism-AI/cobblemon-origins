"""Matched stock-textured late native observer comparisons."""
from argparse import ArgumentParser
from hashlib import sha256
from math import radians
from pathlib import Path
from zipfile import ZipFile
import json,sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_windfold_grove_eyes import part,plant_mesh,mesh,stock
PARENT='6b8338a06a30753c0ad74610ad7afe3e2839d79b03b6d24e013ec9bc77c69b44'
SHA='3c8d901c3c45a84b3dc85eed9d75e48393153c425db2da2b8d1e697e6a7806c0'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
CAMERAS={
 'needlewind-sneasel':('articuno',(-1515,-1975,-1442,-1910),(-1470,132,-1932),(-1462.5,132.,-1932.5),False),
 'calcite-snorunt':('articuno',(-1055,-2525,-950,-2430),(-998,159,-2480),(-1005.5,159.,-2480.5),False),
 'galespine-shinx':('zapdos',(2200,-655,2310,-545),(2270,148,-603),(2262.5,148.,-603.5),False),
 'thunderhead-rookidee':('zapdos',(2035,-1065,2145,-955),(2083,140,-1011),(2091.5,140.,-1011.5),False),
 'embercrust-gible':('moltres',(-685,2165,-580,2270),(-625,127,2217),(-632.5,127.,2217.5),False),
 'ashen-rhyhorn':('moltres',(-5,2085,110,2195),(56,158,2139),(48.5,158.,2139.5),False),
}
def render(parent,review,client,out,only):
    assert sha256(parent.read_bytes()).hexdigest()==PARENT and sha256(review.read_bytes()).hexdigest()==SHA and sha256(client.read_bytes()).hexdigest()==CLIENT
    out.mkdir();report={'nativeClient':False,'sourceSha256':PARENT,'candidateSha256':SHA,'images':{}}
    with ZipFile(parent) as old,ZipFile(review) as new:
        receipt=json.loads(new.read('geometry-receipt.json'))['composition']['threeRealmLateHuntTerraces']['groups']
        stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt','packed_ice','blue_ice','snow','granite','dark_oak_planks','yellow_terracotta','cyan_terracotta','tuff_bricks','polished_diorite','polished_tuff','diorite','deepslate_bricks','deepslate_tiles','obsidian','stone_bricks','cracked_stone_bricks','yellow_terracotta','red_terracotta','orange_terracotta','gray_terracotta','white_terracotta','red_sandstone','red_sand','sandstone'}
        stock.TOP['snow_block']=('snow','snow','snow')
        stock.TOP['deepslate']=('deepslate','deepslate_top','deepslate_top')
        for label,(realm,box,feet,aim,candidateOnly) in CAMERAS.items():
            if only and label!=only:continue
            x,fy,z=feet;top=fy-1;small=(x-1,z-1,x+2,z+2)
            b,a=part(old,small),part(new,small)
            assert (x,top,z) in a and (x,fy,z) not in a and (x,fy+1,z) not in a
            oldStand=(x,top,z) in b and (x,fy,z) not in b and (x,fy+1,z) not in b
            assert oldStand!=candidateOnly
            assert any(tuple(r['observer'])==feet for g in receipt.values() for r in g['beds'])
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
    (out/'Late-Hunt-Terraces-Eyes.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('parent','review','client','out'):p.add_argument(k,type=Path)
 p.add_argument('--only',choices=sorted(CAMERAS))
 render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
