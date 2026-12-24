"""Refresh exact existing native top-state atlas with subsequent Frostpine
changes. Retains original historical comparison, hunt authority (OFF), occupied
column counts and English labels. Native partial roof blocks are shown as
their top material, not exaggerated into a client-visual approval.
"""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from io import BytesIO
from functools import lru_cache
from base64 import b64decode
from collections import Counter
import json,numpy as np
from PIL import Image
from latest_native_basins_atlas import h,need,CLIENT,m,top,records
BASE='13156e45aeb748fce0add79f0b8a80dd75eee6d4c57052f5f593eb8419af0132'
PRE='77760d5b5e7d943138bd4c8fbf4ce0c09d345f0e2f881beabc297555ccc5189e'
AFTER='6b8149d0382586fbd392cab60fe0f0d648957a2cccdfb365f2f14da8bb8e528a'
def run(base,before,after,client,out):
 for p,q in ((base,BASE),(before,PRE),(after,AFTER),(client,CLIENT)):need(h(p)==q,'wrong exact source '+str(p))
 txt=base.read_text();prefix,tail=txt.split('const DATA=',1);raw,js=tail.split(';\nconst Q=',1);d=json.loads(raw)
 need(d['sources']['new']==PRE and d['nativeBasinReview']['geometry']==PRE and sum(d['counts']['new'].values())==13422734,'wrong exact predecessor atlas')
 tiles={tuple(t['tile']):t for t in d['tiles']};delta={}
 with ZipFile(before)as a,ZipFile(after)as b:
  ma=json.loads(a.read('geometry-receipt.json'));mb=json.loads(b.read('geometry-receipt.json'))
  need(set(ma['regions'])==set(mb['regions']) and mb['terrain_chunks']==ma['terrain_chunks']==53687 and mb['source_water']==ma['source_water']==2283,'prior native region/chunk/water altered')
  regions=packets=0
  for k in sorted(mb['regions']):
   if ma['regions'][k]['sha256']==mb['regions'][k]['sha256']:continue
   regions+=1;ar=records(a.read(k));br=records(b.read(k));need(ar.keys()==br.keys(),'new/removed native chunk')
   rx,rz=map(int,k[9:-4].split('.'))
   for i in sorted(br):
    if ar[i]==br[i]:continue
    packets+=1;p,q=top(ar[i]),top(br[i]);need(p.keys()==q.keys(),'occupied native top column drift')
    x0,z0=(rx*32+i%32)*16,(rz*32+i//32)*16
    for (x,z),v in q.items():
     if p[x,z]!=v:delta[x0+x,z0+z]=(p[x,z],v)
  need(regions>0 and packets>0 and len(delta)>0 and mb['dry_blocks']==161095337,'exact Wayfarer source census mismatch')
  @lru_cache(8)
  def region(rx,rz):
   k=f'region/r.{rx}.{rz}.mca';return records(b.read(k)) if k in mb['regions'] else {}
  @lru_cache(2048)
  def chunk(cx,cz):
   packet=region(cx//32,cz//32).get(cx%32+(cz%32)*32)
   return top(packet) if packet else {}
  def actual(x,z):return delta[(x,z)][1] if (x,z) in delta else chunk(x//16,z//16).get((x%16,z%16))
  repaint=set(delta)|{(x+dx,z+dz)for x,z in delta for dx,dz in ((1,0),(-1,0),(0,1),(0,-1))}
  states={k:v for k in sorted(repaint) if (v:=actual(*k)) is not None}
  materials={v[1]['Name'] for v in states.values()}
  st,si=m.textures.TOP_NAMES,m.textures.TINT
  try:
   m.textures.TOP_NAMES={**st,'water':'water_still','grass_block':'grass_block_top','podzol':'podzol_top','spruce_log':'spruce_log_top','oak_log':'oak_log_top','dark_oak_stairs':'dark_oak_planks','spruce_stairs':'spruce_planks','stone_brick_stairs':'stone_bricks','dark_oak_slab':'dark_oak_planks','spruce_slab':'spruce_planks','cobblestone_wall':'cobblestone','stone_brick_wall':'stone_bricks'}
   m.textures.TINT={**si,'water':(.25,.58,.90),'spruce_leaves':(.46,.60,.43),'oak_leaves':(.54,.69,.37)}
   palette=m.atlas.palette(client,materials)
  finally:m.textures.TOP_NAMES=st;m.textures.TINT=si
  images={}
  for key,v in states.items():
   x,z=key;t=x//512*512,z//512*512;need(t in tiles,'expected occupied atlas tile missing')
   if t not in images:images[t]=np.array(Image.open(BytesIO(b64decode(tiles[t]['new']))).convert('RGBA'))
   mat=images[t];px,pz=x-t[0],z-t[1];need(mat[pz,px,3]==255,'native existing occupancy altered')
   y,state=v;near=lambda X,Z:(actual(X,Z)or(y,None))[0];gx=(near(x+1,z)-near(x-1,z))*.5;gz=(near(x,z+1)-near(x,z-1))*.5;shade=max(.57,min(1.25,.93+(-gx-gz)*.055))
   mat[pz,px,:3]=np.clip(np.rint(np.array(palette[state['Name']])*shade),0,255)
  for k,v in images.items():tiles[k]['new']=m.png(v)
  d['tiles']=list(tiles.values());d['sources']['new']=AFTER;d['nativeBasinReview']['geometry']=AFTER;d['nativeBasinReview']['nativeDryBlocks']=mb['dry_blocks']
  d['lastNativeRouteDelta']={'changedTopColumns':len(delta),'newNativeColumns':0,'changedRegions':regions,'changedNativePackets':packets}
  d['frostpineWayfarerReview']={'geometry':AFTER,'source':PRE,'changedNativeTopColumns':len(delta),'reshadedNativeTopColumns':len(states),'nativeDryBlocks':mb['dry_blocks'],'untouchedHuntAuthority':d['populationReview']['sourceGeometry'],'visualApproval':False,'runtimeActivated':False}
  d['access'].append(dict(id='wayfarers_rest',name="Wayfarer's Rest",realm='articuno',category='landmark',feet=[-1688,84,-660],detail='Actual rooted timber shelter with hand-authored stair/slab roof, 44 dry steps from south gate. Interior and in-client visual review pending.',newOnly=True))
  for marker in d['access']:
   if marker.get('id')=='frostpine_kettle_cirque':marker['detail']='Expanded glacial rib profiles, wind-scoured trail and rooted spruce; old routes and physical gate contacts remain exact. Visual review pending.'
  prefix=prefix.replace('New native basins (OFF)','Native basins + Wayfarer’s Rest (OFF)',1)
  out.write_text(prefix+'const DATA='+json.dumps(d,separators=(',',':')).replace('</','<\\/')+';\nconst Q='+js)
  return dict(geometry=AFTER,previousGeometry=PRE,exactTopDelta=len(delta),reshadedColumns=len(states),physicalTopCount=sum(d['counts']['new'].values()),changedRegions=regions,changedPackets=packets,visualApproval=False,runtimeActivated=False,htmlSha256=h(out))
if __name__=='__main__':
 p=ArgumentParser()
 for n in ('base','before','after','client','out'):p.add_argument(n,type=Path)
 print(json.dumps(run(**vars(p.parse_args())),indent=2))
