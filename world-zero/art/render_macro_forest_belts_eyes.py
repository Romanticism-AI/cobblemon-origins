"""Offline stock-texture eye views of native custom macro woodland stands."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from hashlib import sha256
from math import radians
import json,sys,bpy
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'continental'),str(HERE.parent/'platform'),str(HERE.parent/'qa')]
from render_windfold_grove_eyes import mesh,stock
from galespine_lee_spall import payload,records
from offline_anvil import parse_chunk
FULL='a9ec28ad36d98a1839e73c754c6046ab36180d7b0de70f6714b9332912a8ec31'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
SITES=('Lower Rimewood Forest','Galescar Broadleaf Belt','Blackglass Cinderwood')
def h(raw):return sha256(raw).hexdigest()
def render(candidate,client,out):
    assert(h(candidate.read_bytes()),h(client.read_bytes()))==(FULL,CLIENT);out.mkdir();report={'archive':FULL,'stockClient':CLIENT,'nativeClient':False,'visualApproval':False,'images':{}}
    stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt','packed_ice','blue_ice','granite','blackstone','clay','tuff','andesite','polished_tuff','oak_leaves','acacia_leaves'};stock.TOP['snow_block']=('snow','snow','snow')
    for m in ('oak_log','acacia_log'):stock.TOP[m]=(m,m+'_top',m+'_top')
    with ZipFile(candidate) as z:
        r=json.loads(z.read('geometry-receipt.json'))['composition']['macroForestBelts']
        for name in SITES:
            g=r['groves'][name];cx,cz=g['centerXZ'];roots=g['roots'];rx,ry,rz=min(roots,key=lambda p:(p[0]-cx)**2+(p[2]-cz)**2);box=(rx-42,rz-42,rx+43,rz+43);cells={}
            for x0 in range(box[0]//16,box[2]//16+1):
                for z0 in range(box[1]//16,box[3]//16+1):
                    n=f'region/r.{x0//32}.{z0//32}.mca'
                    if n not in z.namelist():continue
                    p=records(z.read(n)).get(x0%32+32*(z0%32))
                    if p is None:continue
                    for (x,y,q),m in parse_chunk(payload(p),x0,z0,extra_dry={'moss_block'},macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,wetland_plants=True,cook_plants=True).items():
                        X,Z=x0*16+x,z0*16+q
                        if box[0]<=X<=box[2] and box[1]<=Z<=box[3]:cells[X,y,Z]=m.removeprefix('minecraft:')
            ground={}
            for (x,y,z0),m in cells.items():
                if not(m.endswith('_log') or m.endswith('_leaves') or m=='water'):ground[x,z0]=max(ground.get((x,z0),-999),y)
            options=[]
            for (x,z0),y in ground.items():
                d=(x-rx)**2+(z0-rz)**2
                if 12**2<=d<=18**2 and (x,y+1,z0) not in cells and (x,y+2,z0) not in cells:options.append((abs(d-225)+abs(y-ry)*8,x,y+1,z0))
            _,x,y,z0=min(options);feet=(x,y,z0);aim=(rx,ry+4,rz);eye=(x+.5,y+1.62,z0+.5)
            bpy.ops.wm.read_factory_settings(use_empty=True);mesh.BOX=box;mesh.CENTER=(x,y-1,z0);mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()});reference=stock.StockBlockReview(client);facets=mesh.create_mesh({p:v for p,v in cells.items() if v!='water'},reference)
            for kind,tint in [('oak_leaves',(.32,.58,.12,1)),('acacia_leaves',(.46,.53,.19,1))]:
                mat=bpy.data.materials.get('Stock block '+kind)
                if mat is None:continue
                nodes=mat.node_tree.nodes;links=mat.node_tree.links;tex=next(v for v in nodes if v.type=='TEX_IMAGE');shader=nodes.get('Principled BSDF');mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=tint;links.new(tex.outputs['Color'],mix.inputs[1]);links.new(mix.outputs[0],shader.inputs['Base Color']);links.new(tex.outputs['Alpha'],shader.inputs['Alpha'])
            scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=3;scene.render.resolution_x=780;scene.render.resolution_y=460;scene.render.resolution_percentage=100
            scene.world=bpy.data.worlds.new('Offline daylight');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.56,.68,.79,1);bg.inputs[1].default_value=.78
            sun=bpy.data.lights.new('Side daylight','SUN');sun.energy=2;sun.angle=radians(11);light=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(light);light.location=mesh.xyz((x+24,y+70,z0+15));mesh.aim(light,mesh.xyz((x,y,z0)))
            cam=bpy.data.cameras.new('Standing native eye');cam.lens=21;obj=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(obj);scene.camera=obj;obj.location=mesh.xyz(eye);mesh.aim(obj,mesh.xyz(aim));scene.view_settings.exposure=.55
            p=out/(name.lower().replace(' ','-')+'.png');scene.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True);report['images'][name]={'sha256':h(p.read_bytes()),'actualFeet':feet,'aim':aim,'actualNativeFaces':sum(facets.values()),'textures':reference.texture_hashes}
    (out/'Macro-Forest-Belts-Stock-Eyes.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('candidate','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
