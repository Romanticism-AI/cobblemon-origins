"""Exact official hanging soul-lantern model and actual native OFF shelter."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from tempfile import TemporaryDirectory
from math import cos,sin,radians
import json,sys,bpy
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from render_frostpine_wayfarer_portico_eyes import states,shape_mesh,mesh,stock,CLIENT,h,draw,MODEL_PINS
from macro_native_landmass_build import raw_states,records,region
OLD='b2482e347ccbee2f95e45cd162cbd10f3ea1927d02f825196f29c47869e2bbbc'
NEW='944bd76c4f520956e5246fb8c21e53da8689826f1ac806e0a5de1f296b1cf3a0'
LANTERNS=((-1687,87,-661),(-1693,86,-660))
ASSETS={'blockstates/soul_lantern.json':'bbce291e25be77c1ff7cfcea4a545329e58087a8348f7dc5666b9fccc77e2c9b','models/block/soul_lantern_hanging.json':'11bb739808c76200f3d0d30aa08e3cc6083fa3355b236879facc9c9e8a869e28','models/block/template_hanging_lantern.json':'540b693043ff69acaa5b04b36dc0b887754f8e70bb85a44db95cb2f695c3e6f8','textures/block/soul_lantern.png':'180a213104e77bbfb1ae6f825dbd9ee7a3079050934112b09338e4417dd0b4d0'}
def verify_native(before,after):
    earlier=states(before,True);assert earlier.pop((-1687,88,-661))['Name']=='minecraft:dark_oak_slab'
    cache={}
    with ZipFile(after)as a:
        def get(p):
            x,y,z=p;cx,cz=x//16,z//16;n=region(cx,cz);i=cx%32+32*(cz%32)
            if(n,i)not in cache:cache[n,i]=raw_states(records(a.read(n))[i])
            return cache[n,i].get((x%16,y,z%16))
        for p,v in earlier.items():assert get(p)==v
        for x,y,z in LANTERNS:
            assert get((x,y,z))=={'Name':'minecraft:soul_lantern','Properties':{'hanging':'true','waterlogged':'false'}}
            assert get((x,y+1,z))=={'Name':'minecraft:dark_oak_planks'}
        assert all(get(p)['Name']!='minecraft:sea_lantern' for p in ((-1689,87,-660),(-1697,86,-660)))
    return earlier
def lantern_mesh(client):
    # Actual documented stock cube and crossed 45° chain planes, not a
    # full cube surrogate. Exact texture rectangle from official face UVs.
    with ZipFile(client)as a:
        for name,expected in ASSETS.items():assert sha256(a.read('assets/minecraft/'+name)).hexdigest()==expected
        raw=a.read('assets/minecraft/textures/block/soul_lantern.png');model=json.loads(a.read('assets/minecraft/models/block/template_hanging_lantern.json'))
        meta=a.read('assets/minecraft/textures/block/soul_lantern.png.mcmeta')
    assert raw[16:24]==b'\0\0\0\x10\0\0\x000' and len(model['elements'])==4
    named={(0,-1,0):'down',(0,1,0):'up',(0,0,-1):'north',(0,0,1):'south',(-1,0,0):'west',(1,0,0):'east'}
    vertices=[];polygons=[];uvs=[]
    for pos in LANTERNS:
        for element in model['elements']:
            lo=element['from'];hi=element['to'];rot=element.get('rotation')
            for normal,corners in mesh.FACES:
                face=element['faces'].get(named[normal])
                if face is None:continue
                pts=[]
                for corner in corners:
                    q=[hi[k]if corner[k]else lo[k]for k in range(3)]
                    if rot:
                        assert rot['axis']=='y'and rot['angle']==45
                        x,z=q[0]-8,q[2]-8;t=radians(45);q[0]=8+cos(t)*x+sin(t)*z;q[2]=8-sin(t)*x+cos(t)*z
                    pts.append(tuple(pos[k]+q[k]/16 for k in range(3)))
                polygon=tuple(range(len(vertices),len(vertices)+4));vertices.extend(mesh.xyz(v)for v in pts);polygons.append(polygon)
                u0,v0,u1,v1=face['uv']
                # Preserve official per-face UV bounds and exact first
                # animated frame in original 16x48 stock texture.
                uvs.append([(u0/16,1-v1/48),(u1/16,1-v1/48),(u1/16,1-v0/48),(u0/16,1-v0/48)])
    md=bpy.data.meshes.new('Exact native stock soul lantern model');md.from_pydata(vertices,[],polygons);md.update()
    material=bpy.data.materials.new('Official soul lantern animated frame 0');material.use_nodes=True
    nodes=material.node_tree.nodes;links=material.node_tree.links;shader=nodes.get('Principled BSDF')
    with TemporaryDirectory()as t:
        f=Path(t)/'soul_lantern.png';f.write_bytes(raw);im=bpy.data.images.load(str(f));im.pack()
    tex=nodes.new('ShaderNodeTexImage');tex.image=im;tex.interpolation='Closest'
    links.new(tex.outputs['Color'],shader.inputs['Base Color']);links.new(tex.outputs['Alpha'],shader.inputs['Alpha']);links.new(tex.outputs['Color'],shader.inputs['Emission Color']);shader.inputs['Emission Strength'].default_value=.65
    md.materials.append(material);uv=md.uv_layers.new(name='Actual stock model face UV rectangles')
    for poly,coords in zip(md.polygons,uvs,strict=True):
        for idx,p in zip(poly.loop_indices,coords,strict=True):uv.data[idx].uv=p
    obj=bpy.data.objects.new('Actual two native hanging soul lanterns',md);bpy.context.collection.objects.link(obj)
    # Approximate cold light distribution solely from the two actual
    # native lantern block centers; not native light-engine evidence.
    for x,y,z in LANTERNS:
        lamp=bpy.data.lights.new('Soul lantern cold light illustration','POINT');lamp.energy=55;lamp.color=(.42,.76,1.);lamp.shadow_soft_size=.22
        o=bpy.data.objects.new('Actual lantern placement illumination approximation',lamp);bpy.context.collection.objects.link(o);o.location=mesh.xyz((x+.5,y+.28,z+.5))
    return {'actualLanternNativeModelElementCount':8,'actualLanternNativeModelFaces':len(polygons),'stockAnimatedFrame':0,'nativeTextureTimelineSha256':sha256(meta).hexdigest(),'actualStockSoulLanternAssets':ASSETS}
def render(before,after,client,out):
    assert(h(before),h(after),h(client))==(OLD,NEW,CLIENT);out.mkdir();raw=verify_native(before,after)
    stock.DIRECT|={'spruce_planks','dark_oak_planks','stone_bricks'}
    original=mesh.create_mesh
    def samples(scene,*_):scene.cycles.samples=48;scene.cycles.use_denoising=False
    r={'schema':'origins/frostpine-native-soul-lantern-stock-model-review/1','archive':NEW,'nativeClient':False,'visualApproval':False,'lighting':'Illustrative Cycles light only from two actual native lamp positions; no Minecraft lighting observed. Exact stock lantern element geometry and UV extents (frame zero).','images':{}}
    for name,feet,aim,lens in [('Wayfarers Rest Soul Lantern Porch',(-1684,85,-660),(-1689,87,-661),19),('Wayfarers Rest Soul Lantern Hearth',(-1691,84,-659),(-1695,86,-661),17)]:
        stats={}
        def render_mesh(blocks,ref):
            bpy.app.handlers.render_pre.append(samples)
            counts=original(blocks,ref);c,half=shape_mesh(raw,blocks,ref);counts.update(c);stats.update(lantern_mesh(client));return counts
        mesh.create_mesh=render_mesh
        try:r['images'][name]=draw(after,client,out,'after',name,feet,aim,42,lens,plains_foliage_review=True)|stats
        finally:
            mesh.create_mesh=original
            if samples in bpy.app.handlers.render_pre:bpy.app.handlers.render_pre.remove(samples)
    (out/'Stock-Eyes.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('before','after','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
