"""Exact scoped native before/after architectural stock eyes with labeled lighting approximation."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,sys,bpy
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from render_frostpine_wayfarer_shaped_roof import shape_mesh,MODEL_PINS,mesh,stock,CLIENT,h,draw,native_shapes as v8_native
from macro_native_landmass_build import raw_states,records,region
OLD='6b8149d0382586fbd392cab60fe0f0d648957a2cccdfb365f2f14da8bb8e528a'
NEW='b2482e347ccbee2f95e45cd162cbd10f3ea1927d02f825196f29c47869e2bbbc'
def states(archive,latest):
    if not latest:return v8_native(archive,True)
    desired={}
    for u in range(-5,6):
        for v in range(-4,5):
            if u in(-5,-4)and v in(-3,-2,-1):continue
            mat='dark_oak'if abs(u)==5 or abs(v)==4 else'spruce'
            desired[-1693+u,91-abs(v),-660+v]={'Name':'minecraft:'+mat+('_slab'if v==0 else'_stairs'),'Properties':{'type':'bottom','waterlogged':'false'}if v==0 else{'facing':'south'if v<0 else'north','half':'bottom','shape':'straight','waterlogged':'false'}}
    def slab(p,mat,kind):desired[p]={'Name':'minecraft:'+mat+'_slab','Properties':{'type':kind,'waterlogged':'false'}}
    for u in(-2,-1,0):slab((-1693+u,84,-662),'dark_oak','bottom')
    for u in(0,1,2,3):slab((-1693+u,84,-658),'dark_oak','bottom')
    slab((-1696,85,-660),'spruce','top')
    for u in(6,7):
        for v in range(-2,3):slab((-1693+u,88,-660+v),'dark_oak','bottom')
    for y in(85,87):slab((-1696,y,-658),'spruce','top')
    assert len(desired)==113;cache={}
    with ZipFile(archive)as a:
        for (x,y,z),v in desired.items():
            cx,cz=x//16,z//16;n=region(cx,cz);idx=cx%32+32*(cz%32)
            if(n,idx)not in cache:cache[n,idx]=raw_states(records(a.read(n))[idx])
            assert cache[n,idx].get((x%16,y,z%16))==v
        for x,y,z in ((-1689,87,-660),(-1697,86,-660)):
            cx,cz=x//16,z//16;n=region(cx,cz);idx=cx%32+32*(cz%32)
            if(n,idx)not in cache:cache[n,idx]=raw_states(records(a.read(n))[idx])
            assert cache[n,idx].get((x%16,y,z%16))=={'Name':'minecraft:sea_lantern'}
    return desired
def render(before,after,client,out):
    assert(h(before),h(after),h(client))==(OLD,NEW,CLIENT);out.mkdir()
    from hashlib import sha256
    with ZipFile(client)as a:
        for n,s in MODEL_PINS.items():assert sha256(a.read('assets/minecraft/'+n+'.json')).hexdigest()==s
    stock.DIRECT|={'spruce_planks','dark_oak_planks','stone_bricks','sea_lantern'}
    original=mesh.create_mesh;r={'schema':'origins/frostpine-wayfarer-portico-stock-eyes/1','before':OLD,'archive':NEW,'nativeClient':False,'visualApproval':False,'nativeStockGeometryModelHashes':MODEL_PINS,'lighting':'Stock sea-lantern texture emission strength 3 in offline Blender from two actual placed native blocks; illustration, not a Minecraft light-engine observation.','images':{}}
    for name,feet,aim,lens in [
        ('Wayfarers Rest Trailward',(-1680,85,-655),(-1693,88,-660),21),
        ('Wayfarers Rest Entrance',(-1684,85,-660),(-1691,87,-660),19),
        ('Wayfarers Rest Hearth',(-1691,84,-659),(-1697,86,-661),17),
        ('Wayfarers Rest Rear Chimney',(-1702,84,-664),(-1695,88,-662),20),
    ]:
        r['images'][name]={}
        for kind,arc in [('before',before),('after',after)]:
            raw=states(arc,kind=='after');stats={}
            def render_mesh(blocks,ref):
                counts=original(blocks,ref)
                c,half=shape_mesh(raw,blocks,ref);counts.update(c)
                stats.update({'actualNativePartialShapeCount':len(raw),'actualPartialHalfCells':half,'actualPartialExposedFaces':sum(c.values())})
                if kind=='after':
                    assert sum(v=='sea_lantern' and p in ((-1689,87,-660),(-1697,86,-660))for p,v in blocks.items())==2
                    found=0
                    for m in bpy.data.materials:
                        if m.name.startswith('Stock block sea_lantern'):
                            tex=next(v for v in m.node_tree.nodes if v.type=='TEX_IMAGE');shader=m.node_tree.nodes.get('Principled BSDF')
                            m.node_tree.links.new(tex.outputs['Color'],shader.inputs['Emission Color']);shader.inputs['Emission Strength'].default_value=3.;found+=1
                    assert found;stats['actualLampBlocksIllustrativelyEmissive']=2
                return counts
            mesh.create_mesh=render_mesh
            try:r['images'][name][kind]=draw(arc,client,out,kind,name,feet,aim,42,lens,allow_sea_lantern_frame=True,plains_foliage_review=True)|stats
            finally:mesh.create_mesh=original
        (out/'Stock-Eyes.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('before','after','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
