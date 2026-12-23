"""Update exact split-moraine atlas with native Ashen and Rushwater reserve terrain closures.
Population authority remains separately pinned to Woodland and OFF."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from base64 import b64decode
from io import BytesIO
from collections import Counter
import json,sys,numpy as np
from PIL import Image
import macro_landmass_atlas as m
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('qa','continental','platform')]
from galespine_lee_spall import records
from verify_leegrass_final_meadow import raw_states
from verify_signed_population_late_commercial_map import geom
BASE_HTML='00c1106eb06dde82ec701870ad675a9e59627b82e1711cebb35a9a083eae2dfd'
BEFORE='422979297de4a5b9033ef426e78f8fdb26d3f4b26614c767e3e01f407fcd9812'
AFTER='f25c35e3a352ef0ad64f97a2e0e7c4703b06da8f0d2e56dd562efa2349ed9fcb'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
def top(packet):
    r={}
    for (x,y,z),s in raw_states(packet).items():
        if s.get('Name')=='minecraft:air':continue
        key=x,z
        if key not in r or y>r[key][0]:r[key]=y,s
    return r
def review(before,after):
    out={};new_cols=Counter();regions=0;packets=0;newchunks=[]
    with ZipFile(before) as old,ZipFile(after) as new:
      a=json.loads(old.read('geometry-receipt.json'));b=json.loads(new.read('geometry-receipt.json'));m.need(set(a['regions'])==set(b['regions']),'actual native region roster')
      for name in sorted(a['regions']):
        if a['regions'][name]['sha256']==b['regions'][name]['sha256']:continue
        regions+=1;r0,r1=records(old.read(name)),records(new.read(name));m.need(r0.keys()<=r1.keys(),'prior native chunk loss')
        rx,rz=map(int,name[9:-4].split('.'))
        for i in sorted(r1):
          if i in r0 and r0[i]==r1[i]:continue
          if i not in r0:newchunks.append((rx*32+i%32,rz*32+i//32))
          packets+=1;x0,z0=(rx*32+i%32)*16,(rz*32+i//32)*16
          p,q=(top(r0[i]) if i in r0 else {}),top(r1[i]);m.need(set(p)<=set(q),'native land column loss')
          for (x,z),state in q.items():
            if p.get((x,z))!=state:
              pos=x0+x,z0+z;out[pos]=(p.get((x,z)),state)
              if (x,z) not in p:new_cols['new']+=1
      m.need(new_cols['new']==3077 and len(out)==3077 and regions==3 and packets==31 and sorted(newchunks)==[(65,40),(66,40)],'unexpected exact reserve native delta')
    return out,regions,packets
def build(base,before,after,client,out):
    for p,h in ((base,BASE_HTML),(before,BEFORE),(after,AFTER),(client,CLIENT)):m.atlas.verify(p,h)
    data=m.read_doc(base);m.need(data['sources']['new']==BEFORE and data['populationReview']['staticCandidates']==40 and data['populationReview']['held']==32,'wrong exact previous corrected map')
    delta,regions,packets=review(before,after);materials={s[1]['Name'] for _,s in delta.values()}
    saved_top,saved_tint=m.textures.TOP_NAMES,m.textures.TINT
    try:
        m.textures.TOP_NAMES={**saved_top,'water':'water_still','dark_oak_stairs':'dark_oak_planks','spruce_stairs':'spruce_planks','stone_brick_stairs':'stone_bricks','dark_oak_slab':'dark_oak_planks','spruce_slab':'spruce_planks','spruce_log':'spruce_log_top','oak_log':'oak_log_top','acacia_log':'acacia_log_top','birch_log':'birch_log_top','grass_block':'grass_block_top','podzol':'podzol_top'}
        m.textures.TINT={**saved_tint,'water':(.25,.58,.90),'spruce_leaves':(.46,.60,.43),'oak_leaves':(.54,.69,.37),'acacia_leaves':(.59,.66,.37),'birch_leaves':(.57,.70,.38)}
        stock=m.atlas.palette(client,materials)
    finally:m.textures.TOP_NAMES=saved_top;m.textures.TINT=saved_tint
    tiles={tuple(t['tile']):t for t in data['tiles']};images={}
    for t in tiles.values():
        if t.get('old')=='new':t['old']=t['new']
    with ZipFile(after) as archive:
        cell,_,_=geom(archive)
        # For each changed column, actual neighbor top height from the raw
        # native chunk, cached once per changed neighborhood (not synthetic).
        cache={}
        def actual_top(x,z):
            cx,cz=x//16,z//16;key=cx,cz
            if key not in cache:
                n=f'region/r.{cx//32}.{cz//32}.mca'
                if n not in archive.namelist():return None
                pp=records(archive.read(n)).get(cx%32+32*(cz%32))
                cache[key]=top(pp) if pp is not None else {}
            return cache[key].get((x%16,z%16))
        for (x,z),(old,now) in delta.items():
            key=x//512*512,z//512*512;m.need(key in tiles,'actual sidebank tile missing')
            if key not in images:images[key]=np.array(Image.open(BytesIO(b64decode(tiles[key]['new']))).convert('RGBA'))
            a=images[key];px,pz=x-key[0],z-key[1]
            m.need((a[pz,px,3]==255)==(old is not None),'prior actual atlas occupancy mismatch')
            Y,state=now;neighbor=lambda X,Z:(actual_top(X,Z) or (Y,None))[0]
            gx=(neighbor(x+1,z)-neighbor(x-1,z))*.5;gz=(neighbor(x,z+1)-neighbor(x,z-1))*.5
            shade=max(.57,min(1.25,.93+(-gx-gz)*.055));a[pz,px,:3]=np.clip(np.rint(np.array(stock[state['Name']])*shade),0,255);a[pz,px,3]=255
        rec=json.loads(archive.read('geometry-receipt.json'))['composition']
        ashen=rec['ashenCrownTripleFault'];rushwater=rec['rushwaterSiltHollow']
        m.need(ashen['runtimeActivated'] is False and rushwater['runtimeActivated'] is False and ashen['site']['actualNativeAddedBlocks']==45500 and rushwater['site']['actualNativeAddedBlocks']==26540,'wrong exact reserve terrain')
        for row in data['access']:
          if row['name']=='Ashen Crown':
            row['detail']+=" Triple Fault replaces 1,750 previously empty reserve columns, without creating new gameplay access."
          if row['name'] in ('Rushwater Flats','Rushwater Washlands'):
            row['detail']+=" Silt Hollow fills 1,327 signed reserve columns, with two exact new native terrain packets; no accessible water or resource authority."
        data['threeRealmTerrainReview']={'geometry':AFTER,'newMoltresColumns':1750,'newZapdosColumns':1327,'newNativeChunks':2,'allOldRoutesRetained':True,'runtimeActivated':False,'visualApproval':False}
    for key,a in images.items():tiles[key]['new']=m.png(a)
    data['counts']['new']['moltres']+=1750;data['counts']['new']['zapdos']+=1327
    data['sources']['new']=AFTER;data['lastNativeRouteDelta']={'changedTopColumns':len(delta),'newNativeColumns':3077,'changedRegions':regions,'changedNativePackets':packets}
    raw=base.read_text();a='const DATA=';b=';\nconst Q=';prefix,tail=raw.split(a,1);_,suffix=tail.split(b,1)
    out.write_text(prefix+a+json.dumps(data,separators=(',',':')).replace('</','<\\/')+b+suffix)
    return {'geometry':AFTER,'nativeNewTopColumns':3077,'allNativeTopColumns':sum(data['counts']['new'].values()),'changedNativeTop':len(delta),'changedRegions':regions,'changedPackets':packets,'runtimeActivated':False,'visualApproval':False,'populationAuthority':data['populationReview']['sourceGeometry']}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','before','after','client','out'):p.add_argument(n,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
