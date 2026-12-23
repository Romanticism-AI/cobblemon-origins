"""Update exact prior industrial atlas with native Iceglass ravine and terrace,
and separate industrial rear architecture geometry.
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
BASE_HTML='0e477b8e235b48c74da343a4e87e27f28a18559e7e669f4553eb2fbfd91bd3fd'
BEFORE='e2c7b1f2c7a56ba54519541747c7ceca792c2deccade43251b57167df6c59f3f'
AFTER='59071a7ab035fc3bc0faaf327e692ed080007e3f0da135375c695fa050e76525'
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
def top(packet):
    r={}
    for (x,y,z),s in raw_states(packet).items():
        if s.get('Name')=='minecraft:air':continue
        key=x,z
        if key not in r or y>r[key][0]:r[key]=y,s
    return r
def review(before,after):
    out={};new_cols=Counter();regions=0;packets=0
    with ZipFile(before) as old,ZipFile(after) as new:
      a=json.loads(old.read('geometry-receipt.json'));b=json.loads(new.read('geometry-receipt.json'));m.need(set(a['regions'])==set(b['regions']),'actual native region roster')
      for name in sorted(a['regions']):
        if a['regions'][name]['sha256']==b['regions'][name]['sha256']:continue
        regions+=1;r0,r1=records(old.read(name)),records(new.read(name));m.need(r0.keys()==r1.keys(),'unexpected native chunk roster change')
        rx,rz=map(int,name[9:-4].split('.'))
        for i in sorted(r0):
          if r0[i]==r1[i]:continue
          packets+=1;x0,z0=(rx*32+i%32)*16,(rz*32+i//32)*16
          p,q=top(r0[i]),top(r1[i]);m.need(set(p)<=set(q),'native land column loss')
          for (x,z),state in q.items():
            if p.get((x,z))!=state:
              pos=x0+x,z0+z;out[pos]=(p.get((x,z)),state)
              if (x,z) not in p:new_cols['new']+=1
      m.need(new_cols['new']==305 and len(out)==356 and regions==3 and packets==12,'unexpected exact native terrace/depth delta')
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
        terrace=rec['iceglassSurveyTerrace'];site=terrace['site'];district=site['actualDistrict']
        m.need(terrace['runtimeActivated'] is False and site['newNativeBlocks']==1246 and len(district['actualNewDryStances'])==29,'wrong exact terrace geometry')
        data['access'].append(dict(name=site['name'],realm='articuno',feet=district['actualLookoutFeet'],category='landmark',detail=f"Survey terrace overlooking Iceglass Glacial Ravine. {district['actualDungeonToLookoutDrySteps']} reciprocal dry steps from Iceglass Relay; 29 actual new reachable stances. Visual and gameplay activation remain unapproved."))
        depth=rec['lateIndustrialDepth']
        m.need(depth['runtimeActivated'] is False and depth['actualNativeAddedBlocks']==237,'wrong industrial depth')
        for row in data['access']:
          if row['name'] in depth['sites']:
            item=depth['sites'][row['name']];row['detail']+=" "+item['narrativePurpose']+" Exact reciprocal approach retained."
        data['terraceDepthReview']={'geometry':AFTER,'addedRavineNativeColumns':305,'newTerraceStances':29,'industrialAddedBlocks':237,'runtimeActivated':False,'visualApproval':False}
    for key,a in images.items():tiles[key]['new']=m.png(a)
    data['counts']['new']['articuno']+=305
    data['sources']['new']=AFTER;data['lastNativeRouteDelta']={'changedTopColumns':len(delta),'newNativeColumns':305,'changedRegions':regions,'changedNativePackets':packets}
    raw=base.read_text();a='const DATA=';b=';\nconst Q=';prefix,tail=raw.split(a,1);_,suffix=tail.split(b,1)
    out.write_text(prefix+a+json.dumps(data,separators=(',',':')).replace('</','<\\/')+b+suffix)
    return {'geometry':AFTER,'nativeNewTopColumns':305,'allNativeTopColumns':sum(data['counts']['new'].values()),'changedNativeTop':len(delta),'changedRegions':regions,'changedPackets':packets,'runtimeActivated':False,'visualApproval':False,'populationAuthority':data['populationReview']['sourceGeometry']}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','before','after','client','out'):p.add_argument(n,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
