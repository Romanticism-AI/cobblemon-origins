from pathlib import Path
from argparse import ArgumentParser
from collections import Counter
from zipfile import ZipFile
from hashlib import sha256
import json,sys,bpy
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE),str(HERE.parent/'continental'),str(HERE.parent/'platform'),str(HERE.parent/'qa')]
import render_iceglass_lamp_house_eyes as lamp
from render_main_route_rock_relief_eyes import draw,mesh,stock,CLIENT,h
from offline_anvil import LAMP_ROOF_STATES,lamp_shape_properties
from macro_native_landmass_build import raw_states,records,region
OLD='acc26b5883ab073938966b62e6443ae4d3a773e0bcb2d17293fd9cd6af63bde1';NEW='7fa68850894d07093bd275c4842ba9dd2e83a494d2a0055b8649b759c1ea846a'
MODEL_PINS={'blockstates/dark_oak_stairs':'47ccdfa336b837d4e59ea75d80f264094c133e1981c9b9c5a2a9f7ec5fad6ab8','blockstates/spruce_stairs':'5a9883be55d784b71b85fc4782c3bc69634633c2f8e3e8d490bdc96a3a390dcb','blockstates/stone_brick_stairs':'effb2d6acdd74ef663fb34f1638763fdce3961eaf00be59936e76fef8b615011','blockstates/dark_oak_slab':'a1b45bc7f7c59924bfb1c7fee9e5f0f45f7aafa549c142d85781cd2a4a6c8a0d','blockstates/spruce_slab':'7ea4b492623eca71de079c65e809b72a3d5dd63d65613bfafe3fc2c428463c1b','models/block/stairs':'962dc154fd3337d6b7e165e2b734e171c4b3595c2b838a5da1e01f5bdcdcae3b','models/block/slab':'bd869ebe3ba380d46349e5c6e988b9b1ccf1ab25212ab1de66e2fdcc067edc1d','models/block/slab_top':'c02e81cd0b59698040db7a682d32d08ddeb0de64756e309d62ecfbda4af804f9'}
def native_shapes(archive,expected):
 out={};cache={}
 with ZipFile(archive) as a:
  for (x,y,z),key in LAMP_ROOF_STATES.items():
   cx,cz=x//16,z//16;n=region(cx,cz);i=cx%32+32*(cz%32)
   if (n,i) not in cache:cache[n,i]=raw_states(records(a.read(n))[i])
   s=cache[n,i].get((x%16,y,z%16));desired={'Name':key.split('[',1)[0],'Properties':lamp_shape_properties(key)}
   if expected:assert s==desired;out[x,y,z]=s
   else:assert s!=desired
 return out
def half_shapes(states):
 cells={}
 for (x,y,z),s in states.items():
  name=s['Name'].removeprefix('minecraft:');p=s['Properties'];isStair=name.endswith('_stairs');material=name.removesuffix('_stairs').removesuffix('_slab')+('_planks' if name.startswith(('spruce','dark_oak')) else 's')
  assert material in ('spruce_planks','dark_oak_planks','stone_bricks')
  for i in range(2):
   for j in range(2):
    for k in range(2):
     if isStair:
      low=0 if p['half']=='bottom' else 1;high={'east':i==1,'west':i==0,'south':k==1,'north':k==0}[p['facing']];active=j==low or high
     else:active=j==(0 if p['type']=='bottom' else 1)
     if active:cells[2*x+i,2*y+j,2*z+k]=material
 return cells
def shape_mesh(states,full,ref):
 half=half_shapes(states);verts=[];quads=[];faces=[];uvs=[];indices={};counts=Counter()
 for (x,y,z),material in sorted(half.items()):
  for (dx,dy,dz),corners in mesh.FACES:
   n=x+dx,y+dy,z+dz
   if n in half or tuple(v//2 for v in n) in full:continue
   q=[];uv=[];origin=corners[0];U=tuple(corners[1][k]-origin[k] for k in range(3));V=tuple(corners[3][k]-origin[k] for k in range(3));sub=(x%2,y%2,z%2)
   for a,b,c in corners:
    p=x+a,y+b,z+c
    if p not in indices:indices[p]=len(verts);verts.append(mesh.xyz(tuple(v/2 for v in p)))
    q.append(indices[p]);loc=((sub[0]+a)/2,(sub[1]+b)/2,(sub[2]+c)/2);delta=tuple(loc[k]-origin[k] for k in range(3));uv.append((sum(delta[k]*U[k] for k in range(3)),sum(delta[k]*V[k] for k in range(3))))
   quads.append(q);faces.append((material,dy));uvs.append(uv);counts[material]+=1
 m=bpy.data.meshes.new('Verified native partial block half-cell faces');m.from_pydata(verts,[],quads);m.update();ref.assign(m,faces);layer=m.uv_layers[-1].data
 for poly,uv in zip(m.polygons,uvs,strict=True):
  for i,p in zip(poly.loop_indices,uv,strict=True):layer[i].uv=p
 ob=bpy.data.objects.new('Native scoped stair/slab roof and cornice',m);bpy.context.collection.objects.link(ob)
 return counts,len(half)
def main(before,after,client,out):
 assert (h(before),h(after),h(client))==(OLD,NEW,CLIENT);out.mkdir();report={'schema':'origins/lamp-shaped-roof-native-stock-review/1','images':{},'nativeStockGeometryModelHashes':MODEL_PINS,'nativeClient':False,'visualApproval':False}
 with ZipFile(client) as a:
  for n,s in MODEL_PINS.items():assert sha256(a.read('assets/minecraft/'+n+'.json')).hexdigest()==s
 stock.DIRECT|={'spruce_planks','dark_oak_planks','stone_bricks'};original=mesh.create_mesh
 for name,(feet,aim) in lamp.CAMS.items():
  report['images'][name]={}
  for kind,arc in [('before',before),('after',after)]:
   states=native_shapes(arc,kind=='after');stats={}
   def render_mesh(blocks,ref):
    n=original(blocks,ref)
    if states:
     c,half=shape_mesh(states,blocks,ref);stats.update({'exactNativePartialShapeCount':len(states),'actualPartialHalfCells':half,'actualExposedPartialHalfFaces':sum(c.values())});n.update(c)
    return n
   mesh.create_mesh=render_mesh
   try:report['images'][name][kind]=draw(arc,client,out,kind,name,feet,aim)|stats
   finally:mesh.create_mesh=original
   (out/'Stock-Eyes.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
 p=ArgumentParser();[p.add_argument(k,type=Path) for k in ('before','after','client','out')];main(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
