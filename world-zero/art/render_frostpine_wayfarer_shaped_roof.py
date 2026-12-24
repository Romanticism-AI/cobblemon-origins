"""Exact scoped Wayfarer native partial roof visual comparison, OFF."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'continental'),str(HERE.parent/'platform'),str(HERE.parent/'qa')]
from render_main_route_rock_relief_eyes import stock as canonical_stock
canonical_reader=canonical_stock.verified_pngs
from render_iceglass_lamp_shaped_roof import shape_mesh,MODEL_PINS,mesh,stock,CLIENT,h,draw
# Older Lamp review had a local two-argument override; retain the current
# exact canonical verified-stock reader for this independent view.
stock.verified_pngs=canonical_reader
from macro_native_landmass_build import raw_states,records,region
from offline_anvil import lamp_shape_properties
OLD='3a6233531c29778a57119169b3b6aaa2b14f95638524ac0ebdb48da7e8e31859'
NEW='6b8149d0382586fbd392cab60fe0f0d648957a2cccdfb365f2f14da8bb8e528a'
def native_shapes(archive,expected):
    out={};cache={}
    with ZipFile(archive)as a:
        # Independently define intended exact block positions and native
        # state properties; don't use the authoring function output.
        for u in range(-5,6):
            for v in range(-4,5):
                x,z=-1693+u,-660+v;y=91-abs(v);cx,cz=x//16,z//16;n=region(cx,cz);i=cx%32+32*(cz%32)
                if(n,i)not in cache:cache[n,i]=raw_states(records(a.read(n))[i])
                current=cache[n,i].get((x%16,y,z%16));mat='dark_oak'if abs(u)==5 or abs(v)==4 else'spruce'
                desired={'Name':'minecraft:'+mat+('_slab'if v==0 else'_stairs'),'Properties':{'type':'bottom','waterlogged':'false'} if v==0 else {'half':'bottom','facing':'south'if v<0 else'north','shape':'straight','waterlogged':'false'}}
                if expected:assert current==desired;out[x,y,z]=current
                else:assert current!=desired
    return out

def render(before,after,client,out):
    assert(h(before),h(after),h(client))==(OLD,NEW,CLIENT);out.mkdir()
    from hashlib import sha256
    with ZipFile(client)as a:
        for n,s in MODEL_PINS.items():assert sha256(a.read('assets/minecraft/'+n+'.json')).hexdigest()==s
    stock.DIRECT|={'spruce_planks','dark_oak_planks','stone_bricks'}
    original=mesh.create_mesh;r={'schema':'origins/frostpine-wayfarer-native-shaped-roof-stock-eyes/1','nativeClient':False,'visualApproval':False,'before':OLD,'archive':NEW,'nativeStockGeometryModelHashes':MODEL_PINS,'images':{}}
    for name,feet,aim,lens in [('Wayfarers Rest Trailward',(-1680,85,-655),(-1693,88,-660),21),('Wayfarers Rest Entrance',(-1684,85,-660),(-1693,87,-660),19)]:
        r['images'][name]={}
        for kind,arc in [('before',before),('after',after)]:
            states=native_shapes(arc,kind=='after');stats={}
            def render_mesh(blocks,ref):
                counts=original(blocks,ref)
                if states:
                    c,half=shape_mesh(states,blocks,ref);stats.update({'exactNativePartialShapeCount':len(states),'actualPartialHalfCells':half,'actualPartialExposedFaces':sum(c.values())});counts.update(c)
                return counts
            mesh.create_mesh=render_mesh
            try:r['images'][name][kind]=draw(arc,client,out,kind,name,feet,aim,42,lens,plains_foliage_review=True)|stats
            finally:mesh.create_mesh=original
    (out/'Stock-Eyes.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('before','after','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
