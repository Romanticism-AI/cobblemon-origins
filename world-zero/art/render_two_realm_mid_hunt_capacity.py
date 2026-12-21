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
PARENT='40aa6f0c74f862fc140764db1f1c6b3a636c8398a0af2eff63b093b89c39efe0'
SHA='4518276a81a15d1e2618e22c081e871df8308c04a77d02eef5c419d86f4c819d'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
CAMERAS={
 'warmlee-charmander':('moltres',(-2095,1540,-2000,1632),(-2046,88,1595),(-2045.5,89.,1587.5),False),
 'warmlee-numel':('moltres',(-2115,1625,-2030,1725),(-2076,96,1669),(-2075.5,97.,1677.5),False),
 'fulgar-riolu':('zapdos',(2315,154,2395,235),(2358,112,190),(2358.5,112.,198.5),False),
 'galespine-shinx':('zapdos',(2240,-685,2325,-608),(2285,153,-645),(2277.5,153.,-645.5),False),
 'galespine-croagunk':('zapdos',(2070,-620,2155,-535),(2117,74,-576),(2109.5,73.,-576.5),False),
}
def render(parent,review,client,out,only):
    assert sha256(parent.read_bytes()).hexdigest()==PARENT and sha256(review.read_bytes()).hexdigest()==SHA and sha256(client.read_bytes()).hexdigest()==CLIENT
    out.mkdir();report={'nativeClient':False,'sourceSha256':PARENT,'candidateSha256':SHA,'images':{}}
    with ZipFile(parent) as old,ZipFile(review) as new:
        receipt=json.loads(new.read('geometry-receipt.json'))['composition']['twoRealmMidHuntCapacity']['groups']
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
    (out/'Two-Realm-Capacity-Eyes.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('parent','review','client','out'):p.add_argument(k,type=Path)
 p.add_argument('--only',choices=sorted(CAMERAS))
 render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
