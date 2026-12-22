"""Offline stock-texture eye views of native custom macro ground ecological vegetation pockets."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from hashlib import sha256
from math import radians
import json,sys,bpy
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'continental'),str(HERE.parent/'platform'),str(HERE.parent/'qa')]
from render_windfold_grove_eyes import mesh,stock,plant_mesh
from galespine_lee_spall import payload,records
from offline_anvil import parse_chunk
FULL='3b428215d34a536361104fa59670115265d1e26c3139850e605e005e490d1afe'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
SITES=('Scoria Oasis Fringe','Reedglass Underbough','Willowreed Rotwood Fringe')
def h(raw):return sha256(raw).hexdigest()
def render(candidate,client,out):
    assert(h(candidate.read_bytes()),h(client.read_bytes()))==(FULL,CLIENT);out.mkdir();report={'archive':FULL,'stockClient':CLIENT,'nativeClient':False,'visualApproval':False,'images':{}}
    stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt','packed_ice','blue_ice','granite','blackstone','clay','tuff','andesite','polished_tuff','oak_leaves','acacia_leaves','copper_block','stone_bricks','tuff_bricks','dark_oak_planks','yellow_terracotta'};stock.TOP['snow_block']=('snow','snow','snow')
    for m in ('oak_log','acacia_log'):stock.TOP[m]=(m,m+'_top',m+'_top')
    with ZipFile(candidate) as z:
        r=json.loads(z.read('geometry-receipt.json'))['composition']['macroGroundEcologyGardens']
        for name in SITES:
            g=r['sites'][name];cx,cz=g['centerXZ'];v=g;rx,ry,rz=v['bed'];box=(cx-19,cz-19,cx+20,cz+20);cells={}
            for x0 in range(box[0]//16,box[2]//16+1):
                for z0 in range(box[1]//16,box[3]//16+1):
                    n=f'region/r.{x0//32}.{z0//32}.mca'
                    if n not in z.namelist():continue
                    p=records(z.read(n)).get(x0%32+32*(z0%32))
                    if p is None:continue
                    for (x,y,q),m in parse_chunk(payload(p),x0,z0,extra_dry={'moss_block'},macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,wetland_plants=True,cook_plants=True).items():
                        X,Z=x0*16+x,z0*16+q
                        if box[0]<=X<=box[2] and box[1]<=Z<=box[3]:cells[X,y,Z]=m.removeprefix('minecraft:')
            x,y,z0=v['observer'];feet=(x,y,z0);assert (x,y-1,z0) in cells and (x,y,z0) not in cells and (x,y+1,z0) not in cells
            xx,zz=cx,cz+10
            ground=[yy for (a,yy,b),kind in cells.items() if (a,b)==(xx,zz) and not kind.endswith('_leaves')]
            if ground:
                yy=max(ground)+1
                if (xx,yy,zz) not in cells and (xx,yy+1,zz) not in cells:x,y,z0=xx,yy,zz;feet=(x,y,z0)
            aim=(cx,ry+1,cz);eye=(x+.5,y+1.62,z0+.5)
            bpy.ops.wm.read_factory_settings(use_empty=True);mesh.BOX=box;mesh.CENTER=(x,y-1,z0);mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()});reference=stock.StockBlockReview(client);facets=mesh.create_mesh({p:v for p,v in cells.items() if v not in ('water','fern','short_grass','brown_mushroom')},reference);plants=plant_mesh(cells,client)
            for kind,tint in [('oak_leaves',(.32,.58,.12,1)),('acacia_leaves',(.46,.53,.19,1))]:
                mat=bpy.data.materials.get('Stock block '+kind)
                if mat is None:continue
                nodes=mat.node_tree.nodes;links=mat.node_tree.links;tex=next(v for v in nodes if v.type=='TEX_IMAGE');shader=nodes.get('Principled BSDF');mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=tint;links.new(tex.outputs['Color'],mix.inputs[1]);links.new(mix.outputs[0],shader.inputs['Base Color']);links.new(tex.outputs['Alpha'],shader.inputs['Alpha'])
            scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=3;scene.render.resolution_x=780;scene.render.resolution_y=460;scene.render.resolution_percentage=100
            scene.world=bpy.data.worlds.new('Offline daylight');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.56,.68,.79,1);bg.inputs[1].default_value=.78
            sun=bpy.data.lights.new('Side daylight','SUN');sun.energy=2;sun.angle=radians(11);light=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(light);light.location=mesh.xyz((x+24,y+70,z0+15));mesh.aim(light,mesh.xyz((x,y,z0)))
            cam=bpy.data.cameras.new('Standing native eye');cam.lens=21;obj=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(obj);scene.camera=obj;obj.location=mesh.xyz(eye);mesh.aim(obj,mesh.xyz(aim));scene.view_settings.exposure=.55
            p=out/(name.lower().replace(' ','-')+'.png');scene.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True);report['images'][name]={'sha256':h(p.read_bytes()),'actualFeet':feet,'aim':aim,'actualNativeFaces':sum(facets.values()),'textures':reference.texture_hashes|plants}
    (out/'Macro-Ground-Gardens-Stock-Eyes.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('candidate','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
