"""Exact native top-state delta for the first three new terrain basins.
No generated heightmap, no changed hunt/resource authority or live mount."""
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
from zipfile import ZipFile
from io import BytesIO
from base64 import b64decode
from functools import lru_cache
from collections import Counter
import json,numpy as np
from PIL import Image
import macro_landmass_atlas as m
from latest_three_realm_terrain_atlas import top,records
BASE='f4f253db9c96591aabfcc00c0f3db06e4246048c6cfceb8f20d0f8702b5d4f26'
PRE='e5494ae5ba44dad4bafcf77a896cf494a04aa126cee4f57f11e6bd153e1b707c'
AFTER='77760d5b5e7d943138bd4c8fbf4ce0c09d345f0e2f881beabc297555ccc5189e'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
W=Path(__file__).resolve().parents[1]
def h(p):return sha256(p.read_bytes()).hexdigest()
def need(v,msg):
 if not v:raise ValueError(msg)
def run(base,before,after,client,out):
 for p,q in ((base,BASE),(before,PRE),(after,AFTER),(client,CLIENT)):need(h(p)==q,'wrong exact source '+str(p))
 txt=base.read_text();prefix,tail=txt.split('const DATA=',1);raw,js=tail.split(';\nconst Q=',1);d=json.loads(raw)
 need(d['sources']['new']==PRE and d['populationReview']['staticCandidates']==40 and d['populationReview']['held']==32,'wrong atlas identity')
 tiles={tuple(t['tile']):t for t in d['tiles']};images={};delta={};regions=0;packets=0;newchunks=0
 with ZipFile(before) as a,ZipFile(after) as b:
  ma=json.loads(a.read('geometry-receipt.json'));mb=json.loads(b.read('geometry-receipt.json'))
  need(set(ma['regions'])<=set(mb['regions']),'prior native region removed')
  for name in sorted(mb['regions']):
   if name in ma['regions'] and ma['regions'][name]['sha256']==mb['regions'][name]['sha256']:continue
   regions+=1;ar=records(a.read(name)) if name in ma['regions'] else {};br=records(b.read(name));need(ar.keys()<=br.keys(),'prior native chunk removed')
   rx,rz=map(int,name[9:-4].split('.'))
   for i in sorted(br):
    if i in ar and ar[i]==br[i]:continue
    packets+=1;newchunks+=(i not in ar);p=top(ar[i]) if i in ar else {};q=top(br[i]);need(p.keys()<=q.keys(),'prior native column removed')
    x0,z0=(rx*32+i%32)*16,(rz*32+i//32)*16
    for (x,z),v in q.items():
     if p.get((x,z))!=v:delta[x0+x,z0+z]=(p.get((x,z)),v)
  additions=sum(v[0] is None for v in delta.values());need(additions==263093 and newchunks==865 and mb['terrain_chunks']==53687 and mb['dry_blocks']==161059531 and mb['source_water']==2283,'native new geometry census mismatch')
  composition=mb['composition'];counts={'zapdos':150537,'moltres':100843,'articuno':11713}
  for key,realm in (('stormcatchBasin','zapdos'),('kilnfallAshBasin','moltres'),('frostpineKettleCirque','articuno')):
   v=composition[key];need(v['realm'].lower()==realm and v.get('actualNativeNewTerrainColumns',v.get('actualNewTerrainColumns'))==counts[realm] and not v['nativeActivation'],'candidate authority/geometry drift')
  materials={v[1][1]['Name'] for v in delta.values()}
  st,si=m.textures.TOP_NAMES,m.textures.TINT
  try:
   m.textures.TOP_NAMES={**st,'water':'water_still','grass_block':'grass_block_top','podzol':'podzol_top','spruce_log':'spruce_log_top','oak_log':'oak_log_top','dark_oak_stairs':'dark_oak_planks','spruce_stairs':'spruce_planks','stone_brick_stairs':'stone_bricks','dark_oak_slab':'dark_oak_planks','spruce_slab':'spruce_planks'}
   m.textures.TINT={**si,'water':(.25,.58,.90),'spruce_leaves':(.46,.60,.43),'oak_leaves':(.54,.69,.37)}
   palette=m.atlas.palette(client,materials)
  finally:m.textures.TOP_NAMES=st;m.textures.TINT=si
  @lru_cache(8)
  def region(rx,rz):
   k=f'region/r.{rx}.{rz}.mca';return records(b.read(k)) if k in mb['regions'] else {}
  @lru_cache(2048)
  def chunk(cx,cz):
   packet=region(cx//32,cz//32).get(cx%32+(cz%32)*32)
   return top(packet) if packet else {}
  def actual(x,z):
   v=delta.get((x,z))
   return v[1] if v is not None else chunk(x//16,z//16).get((x%16,z%16))
  for t in tiles.values():
   if t.get('old')=='new':t['old']=t['new']
  for (x,z),(old,now) in delta.items():
   key=x//512*512,z//512*512
   if key not in tiles:tiles[key]={'tile':list(key),'new':m.png(np.zeros((512,512,4),dtype=np.uint8))}
   if key not in images:images[key]=np.array(Image.open(BytesIO(b64decode(tiles[key]['new']))).convert('RGBA'))
   mat=images[key];px,pz=x-key[0],z-key[1]
   need((mat[pz,px,3]==255)==(old is not None),'old top occupancy mismatch')
   y,state=now;neighbor=lambda X,Z:(actual(X,Z) or (y,None))[0]
   gx=(neighbor(x+1,z)-neighbor(x-1,z))*.5;gz=(neighbor(x,z+1)-neighbor(x,z-1))*.5
   shade=max(.57,min(1.25,.93+(-gx-gz)*.055))
   mat[pz,px,:3]=np.clip(np.rint(np.array(palette[state['Name']])*shade),0,255);mat[pz,px,3]=255
 for key,a in images.items():tiles[key]['new']=m.png(a)
 d['tiles']=list(tiles.values())
 for r,n in counts.items():d['counts']['new'][r]+=n
 need(sum(d['counts']['new'].values())==13422734,'actual total atlas column count mismatch')
 d['sources']['new']=AFTER;d['lastNativeRouteDelta']={'changedTopColumns':len(delta),'newNativeColumns':additions,'changedRegions':regions,'changedNativePackets':packets}
 d['nativeBasinReview']={'geometry':AFTER,'newColumns':counts,'nativeChunks':mb['terrain_chunks'],'nativeDryBlocks':mb['dry_blocks'],'visualApproval':False,'runtimeActivated':False,'untouchedHuntAuthority':d['populationReview']['sourceGeometry']}
 for realm,name,feet,note in (('zapdos','Stormcatch Basin',[1728,70,300],'Actual candidate gate, expanded marsh and basin; no active hunt or resource rates.'),('moltres','Kilnfall Ash Basin',[-1382,111,1910],'Actual candidate gate; volcanic strata and settling works revised. Visual hold.'),('articuno','Frostpine Kettle Cirque',[-1680,88,-690],'Native grove outlook; repaired void-facing rim, previous dry routes preserved. Visual hold.')):
  d['access'].append(dict(id=name.lower().replace(' ','_'),name=name,realm=realm,category='landmark',feet=feet,detail=note,newOnly=True))
 # Preserve all historical reference/comparison mechanics and 72 hunt points.
 prefix=prefix.replace('</title>',' | New native basins (OFF)</title>',1)
 out.write_text(prefix+'const DATA='+json.dumps(d,separators=(',',':')).replace('</','<\\/')+';\nconst Q='+js)
 return dict(geometry=AFTER,previousGeometry=PRE,newNativeColumns=additions,newByRealm=counts,changedTopColumns=len(delta),changedRegions=regions,changedPackets=packets,actualTopColumns=sum(d['counts']['new'].values()),nativeActivation=False,visualApproval=False,htmlSha256=h(out))
if __name__=='__main__':
 p=ArgumentParser()
 for n in ('base','before','after','client','out'):p.add_argument(n,type=Path)
 print(json.dumps(run(**vars(p.parse_args())),indent=2))
