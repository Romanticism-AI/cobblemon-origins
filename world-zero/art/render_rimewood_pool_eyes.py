"""Offline matched native dry-bank eyes; static official 1.21.1 water atlas frame.
No graphical client, actual water simulation or approval.
"""
from argparse import ArgumentParser
from hashlib import sha256
from math import radians
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,sys,bpy
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent/'continental'),str(HERE.parent/'platform')]
from render_windfold_grove_eyes import plant_mesh,mesh,stock
from galespine_lee_spall import payload,records
from offline_anvil import parse_chunk
BASE='6dfe3fce93b0a29e39cdff04049b9223f3463d0dbb255a720923a0099f0609ba'
SHA='e56e586c893360f3008653ddf42cd964f43aefd5d36e1dd6b3c5fc35c674388e'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
CAMERAS={'east-bank':((-1704,-1550,-1638,-1499),(-1663,99,-1528),(-1671,95.9,-1528)),
         'snow-landing':((-1704,-1550,-1638,-1499),(-1677,98,-1529),(-1669,95.9,-1528))}
def h(raw):return sha256(raw).hexdigest()
def read(z,box,wet):
    x0,z0,x1,z1=box;b={};cache={}
    for cz in range((z0-1)//16,(z1+1)//16+1):
        for cx in range((x0-1)//16,(x1+1)//16+1):
            n=f'region/r.{cx//32}.{cz//32}.mca'
            if n not in z.namelist():continue
            if n not in cache:cache[n]=records(z.read(n))
            packet=cache[n].get(cx%32+32*(cz%32))
            if packet is None:continue
            for (x,y,k),m in parse_chunk(payload(packet),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,
                        wetland_plants=True,cook_plants=True,commercial_shelf=True,
                        rimewood_pool_sources=wet and (cx,cz)==(-105,-96)).items():
                X,Z=cx*16+x,cz*16+k
                if x0-1<=X<=x1 and z0-1<=Z<=z1:b[X,y,Z]=m.removeprefix('minecraft:')
    return b
def water_surface(blocks,client):
    cells=sorted(p for p,m in blocks.items() if m=='water' and blocks.get((p[0],p[1]+1,p[2]))!='water')
    if not cells:return None
    assert len(cells)==54 and all(y==95 for x,y,z in cells)
    verts=[];faces=[]
    # Flat source surface preview at approximate nominal fluid height;
    # actual per-corner interpolation/weather/reflection/buoyancy is not simulated.
    for x,y,z in cells:
        y=y+8/9;i=len(verts);faces.append((i,i+1,i+2,i+3))
        verts.extend(mesh.xyz(p) for p in ((x,y,z),(x,y,z+1),(x+1,y,z+1),(x+1,y,z)))
    g=bpy.data.meshes.new('Actual source cell top planes: static source-water review')
    g.from_pydata(verts,[],faces);g.update()
    with ZipFile(client) as z,TemporaryDirectory(prefix='rimewood-stock-water-') as root:
        raw=z.read('assets/minecraft/textures/block/water_still.png');meta=z.read('assets/minecraft/textures/block/water_still.png.mcmeta')
        assert raw[16:24]==b'\x00\x00\x00\x10\x00\x00\x02\x00'
        path=Path(root)/'water_still.png';path.write_bytes(raw);im=bpy.data.images.load(str(path));im.pack()
    mat=bpy.data.materials.new('Unmodified official water animation atlas first frame, reference plains tint')
    mat.use_nodes=True;nodes=mat.node_tree.nodes;links=mat.node_tree.links
    shader=nodes.get('Principled BSDF');shader.inputs['Roughness'].default_value=.35
    tex=nodes.new('ShaderNodeTexImage');tex.image=im;tex.interpolation='Closest'
    mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
    mix.inputs[2].default_value=tuple(stock.linear(v/255) for v in (63,118,228))+(1,)
    links.new(tex.outputs['Color'],mix.inputs[1]);links.new(mix.outputs[0],shader.inputs['Base Color'])
    links.new(tex.outputs['Alpha'],shader.inputs['Alpha']);g.materials.append(mat)
    uv=g.uv_layers.new(name='Topmost 16x16 native atlas frame')
    for face in g.polygons:
        for idx,value in zip(face.loop_indices,((.001,31/32+.00005),(.001,.99995),(.999, .99995),(.999,31/32+.00005)),strict=True):uv.data[idx].uv=value
    ob=bpy.data.objects.new('Static coldwater source overlay',g);bpy.context.collection.objects.link(ob)
    return {'actualVisibleSourceColumns':54,'sourceTextureSha256':h(raw),'animationMetadataSha256':h(meta),'referencePlainsTintRGB':[63,118,228],'firstStaticFrameOnly':True}
def render(parent,candidate,client,out):
    assert(h(parent.read_bytes()),h(candidate.read_bytes()),h(client.read_bytes()))==(BASE,SHA,CLIENT)
    out.mkdir();report={'parent':BASE,'candidate':SHA,'clientTextureArchive':CLIENT,'nativeClient':False,'staticWaterSurfaceOnly':True,'visualApproval':False,'images':{}}
    stock.DIRECT|={'terracotta','calcite','cobblestone','polished_andesite','smooth_basalt','packed_ice','blue_ice','snow','granite','dark_oak_planks','yellow_terracotta','cyan_terracotta','tuff_bricks','polished_diorite','polished_tuff'}
    stock.TOP['snow_block']=('snow','snow','snow');stock.TOP['deepslate']=('deepslate','deepslate_top','deepslate_top')
    with ZipFile(parent) as old,ZipFile(candidate) as new:
        for label,(box,feet,aim) in CAMERAS.items():
            x,fy,z=feet;top=fy-1;mesh.BOX=box;mesh.CENTER=(x,top,z);eye=(x+.5,fy+1.62,z+.5)
            for name,archive in (('before',old),('after',new)):
                blocks=read(archive,box,name=='after');assert (x,top,z) in blocks and (x,fy,z) not in blocks and (x,fy+1,z) not in blocks
                bpy.ops.wm.read_factory_settings(use_empty=True);mesh.PALETTE.update({m:(.5,.5,.5) for m in stock.DIRECT|stock.TOP.keys()})
                reference=stock.StockBlockReview(client);facets=mesh.create_mesh({p:v for p,v in blocks.items() if v not in {'fern','short_grass','water'}},reference)
                flora=plant_mesh(blocks,client);water=water_surface(blocks,client);scene=bpy.context.scene
                scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=3
                scene.render.resolution_x=900;scene.render.resolution_y=560;scene.render.resolution_percentage=100
                scene.world=bpy.data.worlds.new('Cold Articuno daylight');scene.world.use_nodes=True
                bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.56,.68,.79,1);bg.inputs[1].default_value=.78
                sun=bpy.data.lights.new('side daylight','SUN');sun.energy=2.;sun.angle=radians(11)
                light=bpy.data.objects.new(sun.name,sun);bpy.context.collection.objects.link(light);light.location=mesh.xyz((x+35,top+70,z+14));mesh.aim(light,mesh.xyz((x,top,z)))
                cam=bpy.data.cameras.new('Standing native eye');cam.lens=18;cam.clip_end=350
                obj=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(obj);scene.camera=obj;obj.location=mesh.xyz(eye);mesh.aim(obj,mesh.xyz(aim))
                scene.view_settings.exposure=.55;n=label+'-'+name+'.png';p=out/n;scene.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True)
                report['images'][n]={'sha256':h(p.read_bytes()),'feet':feet,'eye':eye,'lookAt':aim,'nativeFaces':sum(facets.values()),'stockTextures':reference.texture_hashes|flora,'waterReview':water}
    (out/'Rimewood-Pool-Stock-Eyes.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','candidate','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
